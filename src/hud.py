"""Heads-up display (HUD): the text and panels drawn on top of the game world.

Right now this is the top status bar (score, distance, speed) and the centered
message box used for the Start and Game Over screens. In Phase 3 it will grow
to show checkpoints and lives.
"""

import pygame

from src import settings


def draw_top_bar(screen, font, score, distance_traveled, scroll_speed):
    """Draw the dark bar across the top: score on the left, distance in the middle,
    speed on the right."""
    bar_rect = pygame.Rect(0, 0, settings.SCREEN_WIDTH, settings.HUD_BAR_HEIGHT)
    pygame.draw.rect(screen, settings.COLOR_HUD_PANEL, bar_rect)
    pygame.draw.line(screen, settings.COLOR_MOUNTAIN_OUTLINE,
                     (0, settings.HUD_BAR_HEIGHT), (settings.SCREEN_WIDTH, settings.HUD_BAR_HEIGHT), 2)

    # The world is measured in pixels; 10 pixels = 1 "meter" just to make the number friendlier.
    distance_meters = int(distance_traveled / 10)
    score_label = font.render(f"SCORE: {score}", True, settings.COLOR_HUD_TEXT)
    distance_label = font.render(f"DISTANCE: {distance_meters}m", True, settings.COLOR_HUD_TEXT)
    speed_label = font.render(f"SPEED: {int(scroll_speed)}", True, settings.COLOR_HUD_ACCENT)

    screen.blit(score_label, (16, 13))
    screen.blit(distance_label, ((settings.SCREEN_WIDTH - distance_label.get_width()) // 2, 13))
    screen.blit(speed_label, (settings.SCREEN_WIDTH - speed_label.get_width() - 16, 13))


def draw_centered_overlay(screen, title_font, body_font, title_text, lines):
    """Draw a semi-transparent retro arcade message box in the center of the screen."""
    box_width = 560
    box_height = 170
    box_left = (settings.SCREEN_WIDTH - box_width) // 2
    box_top = (settings.SCREEN_HEIGHT - box_height) // 2 - 15

    # A separate see-through surface (the 4th color number, 210, is the opacity)
    # so the lunar world still peeks through behind the box.
    overlay = pygame.Surface((box_width, box_height), pygame.SRCALPHA)
    overlay.fill((12, 14, 30, 210))
    screen.blit(overlay, (box_left, box_top))

    border_rect = pygame.Rect(box_left, box_top, box_width, box_height)
    pygame.draw.rect(screen, settings.COLOR_HUD_ACCENT, border_rect, 2, border_radius=8)

    title_surface = title_font.render(title_text, True, settings.COLOR_HUD_ACCENT)
    screen.blit(title_surface, ((settings.SCREEN_WIDTH - title_surface.get_width()) // 2, box_top + 22))

    line_y = box_top + 78
    for line_text in lines:
        line_surface = body_font.render(line_text, True, settings.COLOR_HUD_TEXT)
        screen.blit(line_surface, ((settings.SCREEN_WIDTH - line_surface.get_width()) // 2, line_y))
        line_y += 30
