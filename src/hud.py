"""Heads-up display (HUD): the text and panels drawn on top of the game world.

  - The top bar: score (left), next checkpoint with a progress bar (middle),
    lives as little rover icons (right).
  - A banner that pops up when a checkpoint is reached.
  - The centered message box used for the Start, Life Lost and Game Over screens.
"""

import pygame

from src import settings

PROGRESS_BAR_WIDTH = 200   # Width of the checkpoint progress bar in pixels
PROGRESS_BAR_HEIGHT = 8


def draw_top_bar(screen, font, small_font, score, checkpoint_name, lap, progress, lives, is_muted):
    """Draw the dark bar across the top of the screen."""
    bar_rect = pygame.Rect(0, 0, settings.SCREEN_WIDTH, settings.HUD_BAR_HEIGHT)
    pygame.draw.rect(screen, settings.COLOR_HUD_PANEL, bar_rect)
    pygame.draw.line(screen, settings.COLOR_MOUNTAIN_OUTLINE,
                     (0, settings.HUD_BAR_HEIGHT), (settings.SCREEN_WIDTH, settings.HUD_BAR_HEIGHT), 2)

    score_label = font.render(f"SCORE: {score}", True, settings.COLOR_HUD_TEXT)
    screen.blit(score_label, (16, 15))

    # Middle: "NEXT: Dust Basin" above a bar that fills up as you get closer.
    lap_text = f"  (LAP {lap})" if lap > 1 else ""
    next_label = small_font.render(f"NEXT: {checkpoint_name.upper()}{lap_text}", True, settings.COLOR_HUD_ACCENT)
    screen.blit(next_label, ((settings.SCREEN_WIDTH - next_label.get_width()) // 2, 8))
    bar_left = (settings.SCREEN_WIDTH - PROGRESS_BAR_WIDTH) // 2
    outline = pygame.Rect(bar_left, 28, PROGRESS_BAR_WIDTH, PROGRESS_BAR_HEIGHT)
    filled = pygame.Rect(bar_left, 28, int(PROGRESS_BAR_WIDTH * progress), PROGRESS_BAR_HEIGHT)
    pygame.draw.rect(screen, settings.COLOR_HUD_ACCENT, filled, border_radius=3)
    pygame.draw.rect(screen, settings.COLOR_MOUNTAIN_OUTLINE, outline, 1, border_radius=3)

    # Right: one small rover icon per life left, newest on the right.
    for life_number in range(lives):
        icon_right = settings.SCREEN_WIDTH - 16 - life_number * 34
        draw_life_icon(screen, icon_right - 26, 16)
    if is_muted:
        mute_label = small_font.render("MUTED (M)", True, settings.COLOR_STAR_DIM)
        screen.blit(mute_label, (settings.SCREEN_WIDTH - 16 - 3 * 34 - mute_label.get_width() - 8, 17))


def draw_life_icon(screen, left, top):
    """A tiny version of the rover: a pink deck, a cyan dome, and two wheels."""
    pygame.draw.ellipse(screen, settings.COLOR_ROVER_COCKPIT, (left + 12, top, 12, 10))
    pygame.draw.rect(screen, settings.COLOR_ROVER_BODY, (left, top + 5, 26, 7), border_radius=2)
    pygame.draw.circle(screen, settings.COLOR_ROVER_HUBCAP, (left + 5, top + 14), 3)
    pygame.draw.circle(screen, settings.COLOR_ROVER_HUBCAP, (left + 21, top + 14), 3)


def draw_state_message(screen, title_font, body_font, game_state, lives, score, checkpoints_reached, can_restart):
    """Pick the right message box for the Start, Life Lost and Game Over screens.
    game_state is one of main.py's state names: "start", "life_lost" or "game_over"."""
    if game_state == "start":
        draw_centered_overlay(screen, title_font, body_font, "CRATER RUNNER", [
            "Click or Press Any Key to Start",
            "A/D: Brake & Boost  |  W/Up or Click: Jump  |  Space: Fire  |  M: Mute",
        ])
    elif game_state == "life_lost":
        life_word = "LIFE" if lives == 1 else "LIVES"
        draw_centered_overlay(screen, title_font, body_font, "ROVER LOST!", [f"{lives} {life_word} LEFT", "Get ready..."])
    elif game_state == "game_over":
        prompt_line = "Click or Press Space / Enter to Drive Again" if can_restart else "..."
        draw_centered_overlay(screen, title_font, body_font, "GAME OVER", [
            f"Score: {score}   |   Checkpoints: {checkpoints_reached}", prompt_line])


def draw_checkpoint_banner(screen, font, checkpoint_name):
    """A gold banner under the top bar announcing the checkpoint just reached."""
    text = font.render(f"CHECKPOINT: {checkpoint_name.upper()}   +{settings.POINTS_PER_CHECKPOINT}", True, settings.COLOR_HUD_PANEL)
    banner = pygame.Rect(0, 0, text.get_width() + 32, text.get_height() + 14)
    banner.centerx = settings.SCREEN_WIDTH // 2
    banner.top = settings.HUD_BAR_HEIGHT + 14
    pygame.draw.rect(screen, settings.COLOR_HUD_ACCENT, banner, border_radius=6)
    screen.blit(text, (banner.left + 16, banner.top + 7))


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
