"""Main entry point and game loop for Crater Runner.

This file sits in the project root (required by `pygbag` for web builds) and
ties all of the game's parts together:
  - Owns the current `scroll_speed` and `score`, and reads player controls
    (Arrow keys, WASD, Space, and mouse click / touch fallback).
  - Switches cleanly between three game states: START -> PLAYING -> GAME_OVER.
  - Checks whether the rover touched a rock, mine or bomb (a crash).
  - Runs an async 60 FPS loop with `await asyncio.sleep(0)` every frame so the
    game runs smoothly both on desktop and in a web browser.
"""

import asyncio
import sys
import pygame

from src import settings
from src import hud
from src.enemies import EnemyManager
from src.rover import Rover
from src.terrain import Terrain
from src.weapons import Weapons

# Simple plain-English names for the three screens of the game.
STATE_START = "start"
STATE_PLAYING = "playing"
STATE_GAME_OVER = "game_over"


def start_new_run(rover, enemies, weapons):
    """Reset everything for a fresh run. Returns new terrain, speed, state and score."""
    rover.reset()
    enemies.reset()
    weapons.reset()
    return Terrain(), settings.SCROLL_SPEED_NORMAL, STATE_PLAYING, 0


def update_scroll_speed(current_speed, time_step, pressed_keys):
    """Smoothly adjust scroll speed based on Left/Right or A/D input.

    Holding Right/D speeds up toward SCROLL_SPEED_MAX.
    Holding Left/A brakes toward SCROLL_SPEED_MIN.
    Releasing both gently eases back toward SCROLL_SPEED_NORMAL.
    """
    is_boosting = pressed_keys[pygame.K_RIGHT] or pressed_keys[pygame.K_d]
    is_braking = pressed_keys[pygame.K_LEFT] or pressed_keys[pygame.K_a]

    if is_boosting and not is_braking:
        target_speed = settings.SCROLL_SPEED_MAX
    elif is_braking and not is_boosting:
        target_speed = settings.SCROLL_SPEED_MIN
    else:
        target_speed = settings.SCROLL_SPEED_NORMAL

    # Move current_speed toward target_speed without overshooting it.
    max_change = settings.SCROLL_ACCELERATION * time_step
    difference = target_speed - current_speed
    if abs(difference) <= max_change:
        return target_speed
    if difference > 0:
        return current_speed + max_change
    return current_speed - max_change


def rover_hit_a_hazard(rover, enemies):
    """True if the rover's hitbox overlaps any rock, mine or falling bomb.
    collidelist() returns the index of the first overlapping rect, or -1 for none."""
    return rover.get_rect().collidelist(enemies.get_rover_hazards()) != -1


async def main():
    """Initialize Pygame and run the async 60 FPS game loop."""
    pygame.init()
    screen = pygame.display.set_mode((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))
    pygame.display.set_caption(settings.GAME_TITLE)
    clock = pygame.time.Clock()

    # Use Pygame's built-in default font (None) so it works reliably on desktop and web.
    title_font = pygame.font.Font(None, 46)
    body_font = pygame.font.Font(None, 26)
    hud_font = pygame.font.Font(None, 28)

    terrain = Terrain()
    rover = Rover()
    enemies = EnemyManager()
    weapons = Weapons()
    scroll_speed = settings.SCROLL_SPEED_NORMAL
    score = 0
    game_state = STATE_START
    game_over_timer = 0.0
    is_running = True

    while is_running:
        # Cap time_step at 0.05s so a brief browser lag spike never breaks physics.
        time_step = min(clock.tick(settings.FRAMES_PER_SECOND) / 1000.0, 0.05)

        if game_state == STATE_GAME_OVER:
            game_over_timer += time_step
        can_restart = game_over_timer >= settings.GAME_OVER_INPUT_DELAY

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                is_running = False

            elif event.type == pygame.KEYDOWN:
                # Only allow Esc to close the window on desktop (in a browser it would freeze the canvas).
                if event.key == pygame.K_ESCAPE and sys.platform != "emscripten":
                    is_running = False
                elif game_state == STATE_START:
                    game_state = STATE_PLAYING
                elif game_state == STATE_PLAYING:
                    if event.key in (pygame.K_UP, pygame.K_w):
                        rover.jump()
                    elif event.key == pygame.K_SPACE:
                        # Fire on the key press itself too, so a very quick tap between
                        # two frames still counts (holding Space is handled below).
                        weapons.fire(rover)
                elif game_state == STATE_GAME_OVER and can_restart:
                    if event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_UP, pygame.K_w):
                        terrain, scroll_speed, game_state, score = start_new_run(rover, enemies, weapons)

            elif event.type == pygame.MOUSEBUTTONDOWN:
                # Mouse click / touch fallback: start, jump, or restart.
                if game_state == STATE_START:
                    game_state = STATE_PLAYING
                elif game_state == STATE_PLAYING:
                    rover.jump()
                elif game_state == STATE_GAME_OVER and can_restart:
                    terrain, scroll_speed, game_state, score = start_new_run(rover, enemies, weapons)

        if game_state == STATE_PLAYING:
            pressed_keys = pygame.key.get_pressed()
            scroll_speed = update_scroll_speed(scroll_speed, time_step, pressed_keys)
            # Holding Space keeps firing; the weapons' cooldown limits how fast.
            if pressed_keys[pygame.K_SPACE]:
                weapons.fire(rover)

            terrain.update(time_step, scroll_speed)
            rover.update(time_step, scroll_speed, terrain)
            enemies.update(time_step, scroll_speed, terrain)
            # Weapons go before the crash check, so a last-moment shot still saves you.
            score += weapons.update(time_step, enemies)

            if not rover.is_crashed and rover_hit_a_hazard(rover, enemies):
                rover.is_crashed = True
            if rover.is_crashed:
                game_state = STATE_GAME_OVER
                game_over_timer = 0.0

        # Draw every frame from back to front: world -> enemies -> rover -> shots -> HUD.
        terrain.draw(screen)
        enemies.draw(screen)
        rover.draw(screen)
        weapons.draw(screen)
        hud.draw_top_bar(screen, hud_font, score, terrain.distance_traveled, scroll_speed)

        if game_state == STATE_START:
            hud.draw_centered_overlay(screen, title_font, body_font, "CRATER RUNNER", [
                "Click or Press Any Key to Start",
                "A/D: Brake & Boost  |  W/Up or Click: Jump  |  Space: Fire",
            ])
        elif game_state == STATE_GAME_OVER:
            distance_meters = int(terrain.distance_traveled / 10)
            prompt_line = "Click or Press Space / Enter to Drive Again" if can_restart else "..."
            hud.draw_centered_overlay(screen, title_font, body_font, "ROVER CRASHED!", [
                f"Score: {score}   |   Distance: {distance_meters}m",
                prompt_line,
            ])

        pygame.display.flip()

        # CRITICAL for pygbag: yield control back to the browser once per frame.
        await asyncio.sleep(0)

    pygame.quit()


if __name__ == "__main__":
    asyncio.run(main())
