"""Main entry point and game loop for Crater Runner.

This file sits in the project root (required by `pygbag` for web builds) and
ties all of the game's parts together:
  - Owns the current `scroll_speed`, `score` and `lives`, and reads player controls
    (Arrow keys, WASD, Space, M to mute, and mouse click / touch fallback).
  - Switches between four game states: START -> PLAYING -> LIFE_LOST -> ... -> GAME_OVER.
  - Checks for crashes, checkpoints, and plays sound effects for game events.
  - Runs an async 60 FPS loop with `await asyncio.sleep(0)` every frame so the
    game runs smoothly both on desktop and in a web browser.
"""

import asyncio
import sys
import pygame

from src import settings
from src import hud
from src.checkpoints import CheckpointTracker
from src.enemies import EnemyManager
from src.rover import Rover
from src.sounds import SoundBank
from src.terrain import Terrain
from src.weapons import Weapons

# Simple plain-English names for the screens of the game.
STATE_START = "start"
STATE_PLAYING = "playing"
STATE_LIFE_LOST = "life_lost"   # Short pause after a crash while lives remain
STATE_GAME_OVER = "game_over"


def update_scroll_speed(current_speed, time_step, pressed_keys):
    """Smoothly adjust scroll speed: Right/D boosts, Left/A brakes, neither eases back to cruising."""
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
    small_font = pygame.font.Font(None, 22)

    terrain, rover, enemies, weapons = Terrain(), Rover(), EnemyManager(), Weapons()
    checkpoints, sounds = CheckpointTracker(), SoundBank()
    scroll_speed = settings.SCROLL_SPEED_NORMAL
    score, lives = 0, settings.ROVER_STARTING_LIVES
    game_state, state_timer = STATE_START, 0.0
    banner_name, banner_timer = "", 0.0
    is_running = True

    # These two helper functions live inside main() so they can change main()'s variables.
    # The word `nonlocal` tells Python "I mean main()'s variable, not a new one of my own".
    def start_new_game():
        """Reset everything for a brand-new game (3 lives, score 0, first checkpoint)."""
        nonlocal terrain, scroll_speed, score, lives, game_state
        rover.reset()
        enemies.reset()
        weapons.reset()
        checkpoints.reset()
        terrain = Terrain()
        scroll_speed = settings.SCROLL_SPEED_NORMAL
        score = 0
        lives = settings.ROVER_STARTING_LIVES
        game_state = STATE_PLAYING

    def respawn():
        """Put the rover back on cleared ground after losing a life; distance and score are kept."""
        nonlocal scroll_speed, game_state
        rover.reset()
        enemies.reset()
        weapons.reset()
        terrain.clear_runway(settings.RESPAWN_CLEAR_DISTANCE)
        scroll_speed = settings.SCROLL_SPEED_NORMAL
        game_state = STATE_PLAYING

    while is_running:
        # Cap time_step at 0.05s so a brief browser lag spike never breaks physics.
        time_step = min(clock.tick(settings.FRAMES_PER_SECOND) / 1000.0, 0.05)
        state_timer += time_step
        banner_timer = max(0.0, banner_timer - time_step)
        can_restart = game_state == STATE_GAME_OVER and state_timer >= settings.GAME_OVER_INPUT_DELAY

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                is_running = False
            elif event.type == pygame.KEYDOWN:
                # Only allow Esc to close the window on desktop (in a browser it would freeze the canvas).
                if event.key == pygame.K_ESCAPE and sys.platform != "emscripten":
                    is_running = False
                elif event.key == pygame.K_m:
                    sounds.enabled = not sounds.enabled
                elif game_state == STATE_START:
                    sounds.unlock()  # Browsers only allow audio after the player presses something.
                    game_state = STATE_PLAYING
                elif game_state == STATE_PLAYING:
                    if event.key in (pygame.K_UP, pygame.K_w) and rover.jump():
                        sounds.play_jump()
                    elif event.key == pygame.K_SPACE and weapons.fire(rover):
                        sounds.play_fire()  # Fire on the press too, so a very quick tap still counts.
                elif can_restart and event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_UP, pygame.K_w):
                    start_new_game()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                # Mouse click / touch fallback: start, jump, or restart.
                if game_state == STATE_START:
                    sounds.unlock()
                    game_state = STATE_PLAYING
                elif game_state == STATE_PLAYING and rover.jump():
                    sounds.play_jump()
                elif can_restart:
                    start_new_game()

        if game_state == STATE_PLAYING:
            pressed_keys = pygame.key.get_pressed()
            scroll_speed = update_scroll_speed(scroll_speed, time_step, pressed_keys)
            # Holding Space keeps firing; the weapons' cooldown limits how fast.
            if pressed_keys[pygame.K_SPACE] and weapons.fire(rover):
                sounds.play_fire()

            explosions_before = len(enemies.explosions)
            terrain.update(time_step, scroll_speed)
            rover.update(time_step, scroll_speed, terrain)
            if rover.just_jumped:
                sounds.play_jump()  # A remembered (buffered) jump just happened.
            enemies.update(time_step, scroll_speed, terrain)
            # Weapons go before the crash check, so a last-moment shot still saves you.
            score += weapons.update(time_step, enemies)
            if len(enemies.explosions) > explosions_before:
                sounds.play_explosion()

            reached_name = checkpoints.update(terrain.distance_traveled)
            if reached_name is not None:
                score += settings.POINTS_PER_CHECKPOINT
                banner_name, banner_timer = reached_name, settings.CHECKPOINT_BANNER_SECONDS
                sounds.play_checkpoint()

            if not rover.is_crashed and rover_hit_a_hazard(rover, enemies):
                rover.is_crashed = True
            if rover.is_crashed:
                sounds.play_crash()
                lives -= 1
                game_state = STATE_LIFE_LOST if lives > 0 else STATE_GAME_OVER
                state_timer = 0.0

        elif game_state == STATE_LIFE_LOST and state_timer >= settings.RESPAWN_DELAY:
            respawn()

        # Draw every frame from back to front: world -> enemies -> rover -> shots -> HUD.
        terrain.draw(screen)
        enemies.draw(screen)
        rover.draw(screen)
        weapons.draw(screen)
        hud.draw_top_bar(screen, hud_font, small_font, score, checkpoints.next_name(), checkpoints.lap,
                         checkpoints.progress(terrain.distance_traveled), lives, not sounds.enabled)
        if banner_timer > 0.0:
            hud.draw_checkpoint_banner(screen, body_font, banner_name)

        if game_state != STATE_PLAYING:
            hud.draw_state_message(screen, title_font, body_font, game_state, lives, score,
                                   checkpoints.checkpoints_reached, can_restart)

        pygame.display.flip()

        # CRITICAL for pygbag: yield control back to the browser once per frame.
        await asyncio.sleep(0)

    pygame.quit()


if __name__ == "__main__":
    asyncio.run(main())
