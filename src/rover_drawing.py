"""Drawing the player's rover (kept apart from rover.py so each file stays small).

rover.py handles how the rover moves; this file only paints it, every frame,
from the rover's current position, wheel heights and spin angle:
    draw_rover(rover, screen)   # called by Rover.draw(screen)
"""

import math

import pygame

from src import settings


def draw_rover(rover, screen):
    """Draw the rover: wheels first, then struts, deck, cabin dome, cargo pod and antenna."""
    deck_bottom = rover.get_deck_bottom()
    deck_height = settings.ROVER_BODY_HEIGHT // 2
    deck_left = rover.screen_x - settings.ROVER_BODY_WIDTH / 2
    body_color = settings.COLOR_ROVER_BODY
    if rover.is_crashed:
        body_color = make_darker(body_color, 0.5)

    for wheel in rover.wheels:
        wheel_center = (rover.screen_x + wheel.offset_from_center, wheel.center_y)
        # Suspension strut: a short line from the chassis down to the wheel hub.
        pygame.draw.line(screen, settings.COLOR_ROVER_HUBCAP, (wheel_center[0], deck_bottom), wheel_center, 2)
        draw_wheel(rover, screen, wheel_center)

    # Deck: the long flat base of the rover.
    deck = pygame.Rect(deck_left, deck_bottom - deck_height, settings.ROVER_BODY_WIDTH, deck_height)

    # Cabin dome on the front half (the rover faces right). We draw a whole
    # ellipse, then draw the deck on top of it so only the top half shows.
    dome = pygame.Rect(rover.screen_x - 2, deck.top - deck_height, settings.ROVER_BODY_WIDTH * 0.45, deck_height * 2)
    pygame.draw.ellipse(screen, settings.COLOR_ROVER_COCKPIT, dome)
    pygame.draw.rect(screen, body_color, deck, border_radius=4)

    # Cargo pod on the back half, a darker shade of the body color.
    pod = pygame.Rect(deck_left + 6, deck.top - 8, 22, 8)
    pygame.draw.rect(screen, make_darker(body_color, 0.7), pod, border_radius=2)

    # Antenna with a light that blinks once per second.
    antenna_base = (deck_left + 10, pod.top)
    antenna_tip = (deck_left + 6, pod.top - 14)
    pygame.draw.line(screen, settings.COLOR_ROVER_HUBCAP, antenna_base, antenna_tip, 2)
    if int(rover.time_alive * 2) % 2 == 0:
        pygame.draw.circle(screen, settings.COLOR_HUD_ACCENT, antenna_tip, 3)

    # Headlight at the front.
    pygame.draw.rect(screen, settings.COLOR_HUD_ACCENT, (deck.right - 4, deck.top + 2, 4, 4))

    if rover.is_crashed:
        draw_crash_burst(screen, (rover.screen_x, deck.top))

def draw_wheel(rover, screen, center):
    """A tire, a hubcap, and two spokes that turn as the rover rolls."""
    radius = settings.ROVER_WHEEL_RADIUS
    pygame.draw.circle(screen, settings.COLOR_ROVER_WHEEL, center, radius)
    # A thin light rim so the dark tires stand out against the dark mountains.
    pygame.draw.circle(screen, settings.COLOR_ROVER_HUBCAP, center, radius, 1)
    pygame.draw.circle(screen, settings.COLOR_ROVER_HUBCAP, center, radius // 3)
    # Each spoke runs through the center at the current spin angle.
    # cos and sin turn an angle into an (x, y) direction.
    for extra_angle in (0, math.pi / 2):
        angle = rover.wheel_spin_angle + extra_angle
        dx = math.cos(angle) * (radius - 2)
        dy = math.sin(angle) * (radius - 2)
        pygame.draw.line(screen, settings.COLOR_ROVER_HUBCAP, (center[0] - dx, center[1] - dy), (center[0] + dx, center[1] + dy), 1)

def draw_crash_burst(screen, center):
    """Eight orange lines shooting outward, like a little explosion."""
    for line_number in range(8):
        angle = line_number * math.pi / 4
        end_x = center[0] + math.cos(angle) * 22
        end_y = center[1] + math.sin(angle) * 22
        pygame.draw.line(screen, settings.COLOR_UFO_BOMB, center, (end_x, end_y), 3)


def make_darker(color, brightness):
    """Return a darker version of an (R, G, B) color. brightness 0.5 = half as bright."""
    red, green, blue = color
    return (int(red * brightness), int(green * brightness), int(blue * brightness))
