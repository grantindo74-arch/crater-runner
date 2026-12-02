"""Main entry point and game loop for Crater Runner.

This file sits in the project root (required by `pygbag` for web builds) and
ties all of the game's parts together:
  - Owns the current `scroll_speed` and reads player controls (Arrow keys, WASD,
    and mouse click / touch fallback).
  - Switches cleanly between three game states: START -> PLAYING -> GAME_OVER.
  - Runs an async 60 FPS loop with `await asyncio.sleep(0)` every frame so the
    game runs smoothly both on desktop and in a web browser.
"""

import asyncio
import sys
import pygame

from src import settings
from src.rover import Rover
from src.terrain import Terrain

# Simple plain-English names for the three screens of the game.
STATE_START = "start"
STATE_PLAYING = "playing"
STATE_GAME_OVER = "game_over"


def start_new_run(rover):
    """Create fresh terrain, reset the rover, and return starting values for a new run."""
    rover.reset()
    return Terrain(), settings.SCROLL_SPEED_NORMAL, STATE_PLAYING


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


def draw_top_bar(screen, font, distance_traveled, scroll_speed):
    """Draw a simple Phase 1 status bar showing distance and current speed."""
    bar_rect = pygame.Rect(0, 0, settings.SCREEN_WIDTH, settings.HUD_BAR_HEIGHT)
    pygame.draw.rect(screen, settings.COLOR_HUD_PANEL, bar_rect)
    pygame.draw.line(
        screen,
        settings.COLOR_MOUNTAIN_OUTLINE,
        (0, settings.HUD_BAR_HEIGHT),
        (settings.SCREEN_WIDTH, settings.HUD_BAR_HEIGHT),
        2,
    )

    distance_meters = int(distance_traveled / 10)
    left_label = font.render(f"DISTANCE: {distance_meters}m", True, settings.COLOR_HUD_TEXT)
    right_label = font.render(f"SPEED: {int(scroll_speed)}", True, settings.COLOR_HUD_ACCENT)
    screen.blit(left_label, (16, 13))
    screen.blit(right_label, (settings.SCREEN_WIDTH - right_label.get_width() - 16, 13))


def draw_centered_overlay(screen, title_font, body_font, title_text, lines):
    """Draw a semi-transparent retro arcade message box in the center of the screen."""
    box_width = 560
    box_height = 170
    box_left = (settings.SCREEN_WIDTH - box_width) // 2
    box_top = (settings.SCREEN_HEIGHT - box_height) // 2 - 15

    # Use a separate alpha surface so the lunar world still peeks through behind the box.
    overlay = pygame.Surface((box_width, box_height), pygame.SRCALPHA)
    overlay.fill((12, 14, 30, 210))
    screen.blit(overlay, (box_left, box_top))

    border_rect = pygame.Rect(box_left, box_top, box_width, box_height)
    pygame.draw.rect(screen, settings.COLOR_HUD_ACCENT, border_rect, 2, border_radius=8)

    title_surface = title_font.render(title_text, True, settings.COLOR_HUD_ACCENT)
    title_x = (settings.SCREEN_WIDTH - title_surface.get_width()) // 2
    screen.blit(title_surface, (title_x, box_top + 22))

    line_y = box_top + 78
    for line_text in lines:
        line_surface = body_font.render(line_text, True, settings.COLOR_HUD_TEXT)
        line_x = (settings.SCREEN_WIDTH - line_surface.get_width()) // 2
        screen.blit(line_surface, (line_x, line_y))
        line_y += 30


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
    scroll_speed = settings.SCROLL_SPEED_NORMAL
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
                elif game_state == STATE_GAME_OVER and can_restart:
                    if event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_UP, pygame.K_w):
                        terrain, scroll_speed, game_state = start_new_run(rover)

            elif event.type == pygame.MOUSEBUTTONDOWN:
                # Mouse click / touch fallback: start, jump, or restart.
                if game_state == STATE_START:
                    game_state = STATE_PLAYING
                elif game_state == STATE_PLAYING:
                    rover.jump()
                elif game_state == STATE_GAME_OVER and can_restart:
                    terrain, scroll_speed, game_state = start_new_run(rover)

        if game_state == STATE_PLAYING:
            pressed_keys = pygame.key.get_pressed()
            scroll_speed = update_scroll_speed(scroll_speed, time_step, pressed_keys)
            terrain.update(time_step, scroll_speed)
            rover.update(time_step, scroll_speed, terrain)
            if rover.is_crashed:
                game_state = STATE_GAME_OVER
                game_over_timer = 0.0

        # Draw every frame from back to front: terrain -> rover -> top bar -> overlays.
        terrain.draw(screen)
        rover.draw(screen)
        draw_top_bar(screen, hud_font, terrain.distance_traveled, scroll_speed)

        if game_state == STATE_START:
            draw_centered_overlay(
                screen,
                title_font,
                body_font,
                "CRATER RUNNER",
                [
                    "Click or Press Any Key to Start",
                    "A/D or Left/Right: Brake & Boost   |   W/Up or Click: Jump",
                ],
            )
        elif game_state == STATE_GAME_OVER:
            distance_meters = int(terrain.distance_traveled / 10)
            prompt_line = "Click or Press Space / Enter to Drive Again" if can_restart else "..."
            draw_centered_overlay(
                screen,
                title_font,
                body_font,
                "ROVER CRASHED!",
                [
                    f"Distance Traveled: {distance_meters}m",
                    prompt_line,
                ],
            )

        pygame.display.flip()

        # CRITICAL for pygbag: yield control back to the browser once per frame.
        await asyncio.sleep(0)

    pygame.quit()


if __name__ == "__main__":
    asyncio.run(main())
