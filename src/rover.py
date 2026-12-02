"""The player's rover: driving, wheel bounce, jumping, crashing, and drawing.

The rover never moves forward through the world. Instead, the ground scrolls
past underneath it (that's terrain.py's job). The rover only:
  - slides a little left or right on screen when you brake or boost,
  - lets each wheel follow the bumps and dips of the ground,
  - jumps when asked, and falls back down with gravity,
  - notices when a wheel drops too deep into a crater (a crash).

main.py uses it like this every frame:
    rover.update(time_step, scroll_speed, terrain)
    rover.draw(screen)
and calls rover.jump() when the player presses Up / W.
"""

import pygame

from src import rover_drawing
from src import settings


class Wheel:
    """One wheel. Each wheel falls and lands on its own, which makes the rover
    rock and bounce naturally as different wheels hit bumps at different times."""

    def __init__(self, offset_from_center):
        # How far this wheel sits left (-) or right (+) of the rover's center.
        self.offset_from_center = offset_from_center
        # Height of the wheel's center on screen (bigger Y = lower on screen).
        self.center_y = settings.GROUND_BASE_Y - settings.ROVER_WHEEL_RADIUS
        # Vertical speed in pixels per second (negative = moving up).
        self.vertical_speed = 0.0
        self.is_touching_ground = True


class Rover:
    """The player's rover. See the file docstring for how main.py uses it."""

    def __init__(self):
        self.reset()

    def reset(self):
        """Put the rover back at its starting spot, ready to drive (used for a new life)."""
        self.screen_x = float(settings.ROVER_HOME_X)  # Center of the rover, left-right
        self.is_crashed = False
        self.wheel_spin_angle = 0.0   # How far the wheels have turned, in radians
        self.time_alive = 0.0         # Seconds since reset (used to blink the antenna light)
        self.jump_buffer_left = 0.0   # Seconds a too-early jump press is still remembered
        self.just_jumped = False      # True for one frame after a remembered jump happens

        # Spread the wheels evenly around the rover's center.
        # With 4 wheels and spacing 20 the offsets are -30, -10, +10, +30.
        self.wheels = []
        first_offset = -(settings.ROVER_WHEEL_COUNT - 1) * settings.ROVER_WHEEL_SPACING / 2
        for wheel_number in range(settings.ROVER_WHEEL_COUNT):
            offset = first_offset + wheel_number * settings.ROVER_WHEEL_SPACING
            self.wheels.append(Wheel(offset))

    def any_wheel_on_ground(self):
        """True if at least one wheel is touching the ground."""
        for wheel in self.wheels:
            if wheel.is_touching_ground:
                return True
        return False

    def jump(self):
        """Launch the rover upward, but only if at least one wheel is on the ground
        (so you can't jump again in mid-air). Returns True if the jump happened.
        A press while airborne is remembered for JUMP_BUFFER_SECONDS (see update)."""
        if self.is_crashed:
            return False
        if not self.any_wheel_on_ground():
            self.jump_buffer_left = settings.JUMP_BUFFER_SECONDS
            return False
        self.jump_buffer_left = 0.0
        # Give every wheel the same upward speed so the rover rises as one piece.
        for wheel in self.wheels:
            wheel.vertical_speed = settings.ROVER_JUMP_VELOCITY
            wheel.is_touching_ground = False
        return True

    def update(self, time_step, scroll_speed, terrain):
        """Move the rover forward in time by `time_step` seconds."""
        self.just_jumped = False
        if self.is_crashed:
            return  # A crashed rover stays put; main.py decides what happens next.
        self.time_alive += time_step
        # Only slide left/right while a wheel is on the ground. Sliding back in mid-air
        # would steal speed from the jump (e.g. 220 scroll - 90 slide = 130 over the ground)
        # and make the rover fall short of the far side of a crater.
        if self.any_wheel_on_ground():
            self.slide_toward_target_position(time_step, scroll_speed)

        # Wheels turn by (distance travelled / wheel radius) radians.
        # That's the rule that makes a rolling wheel look like it grips the ground.
        self.wheel_spin_angle += scroll_speed * time_step / settings.ROVER_WHEEL_RADIUS

        for wheel in self.wheels:
            self.move_wheel(wheel, time_step, terrain)
            if self.wheel_is_lost_in_crater(wheel, terrain):
                self.is_crashed = True

        # Jump buffer: if a jump was pressed a moment too early (mid-bounce),
        # do it now that a wheel is back on the ground. main.py checks just_jumped
        # to play the jump sound.
        self.jump_buffer_left = max(0.0, self.jump_buffer_left - time_step)
        if self.jump_buffer_left > 0.0 and self.any_wheel_on_ground():
            self.just_jumped = self.jump()

    def slide_toward_target_position(self, time_step, scroll_speed):
        """Braking lets the rover drift back toward ROVER_MIN_X; boosting pushes it
        forward toward ROVER_MAX_X. It slides there gently instead of jumping."""
        if scroll_speed < settings.SCROLL_SPEED_NORMAL:
            # How far from "cruising" toward "full brake" are we? (0.0 to 1.0)
            fraction = (settings.SCROLL_SPEED_NORMAL - scroll_speed) / (settings.SCROLL_SPEED_NORMAL - settings.SCROLL_SPEED_MIN)
            target_x = settings.ROVER_HOME_X - fraction * (settings.ROVER_HOME_X - settings.ROVER_MIN_X)
        else:
            fraction = (scroll_speed - settings.SCROLL_SPEED_NORMAL) / (settings.SCROLL_SPEED_MAX - settings.SCROLL_SPEED_NORMAL)
            target_x = settings.ROVER_HOME_X + fraction * (settings.ROVER_MAX_X - settings.ROVER_HOME_X)

        biggest_step = settings.ROVER_SHIFT_SPEED * time_step
        distance_to_target = target_x - self.screen_x
        if abs(distance_to_target) <= biggest_step:
            self.screen_x = target_x
        elif distance_to_target > 0:
            self.screen_x += biggest_step
        else:
            self.screen_x -= biggest_step

    def move_wheel(self, wheel, time_step, terrain):
        """Gravity pulls the wheel down until it meets the ground."""
        wheel_x = self.screen_x + wheel.offset_from_center
        # The lowest the wheel's center can go is one radius above the ground.
        resting_y = terrain.get_ground_height_at(wheel_x) - settings.ROVER_WHEEL_RADIUS

        # Gravity: speed grows every second, and position changes by speed.
        wheel.vertical_speed += settings.GRAVITY * time_step
        wheel.center_y += wheel.vertical_speed * time_step

        if wheel.center_y >= resting_y:
            # The wheel has reached (or gone into) the ground: put it on top.
            wheel.center_y = resting_y
            landing_speed = wheel.vertical_speed
            if landing_speed > settings.ROVER_BOUNCE_MIN_SPEED:
                # Hard landing: spring back up a little (negative = upward).
                wheel.vertical_speed = -landing_speed * settings.ROVER_WHEEL_BOUNCE
            else:
                wheel.vertical_speed = 0.0
            wheel.is_touching_ground = True
        else:
            # A tiny gap (under 2 pixels) still counts as touching, so rolling down
            # a gentle slope doesn't stop you from jumping.
            wheel.is_touching_ground = resting_y - wheel.center_y < 2

    def wheel_is_lost_in_crater(self, wheel, terrain):
        """A crash happens only when a wheel is over a crater AND has sunk deeper than
        CRATER_CRASH_DEPTH below the flat ground. Checking 'over a crater' first means
        an ordinary dip or hill can never count as a crash."""
        wheel_x = self.screen_x + wheel.offset_from_center
        if not terrain.is_point_in_crater(wheel_x):
            return False
        bottom_of_wheel = wheel.center_y + settings.ROVER_WHEEL_RADIUS
        return bottom_of_wheel > settings.GROUND_BASE_Y + settings.CRATER_CRASH_DEPTH

    def get_deck_bottom(self):
        """The chassis rides on the wheels: its bottom sits ROVER_RIDE_HEIGHT above
        the average height of all the wheel centers."""
        total_y = 0.0
        for wheel in self.wheels:
            total_y += wheel.center_y
        return total_y / len(self.wheels) - settings.ROVER_RIDE_HEIGHT

    def get_rect(self):
        """The rover's crash hitbox: from the top of the cabin dome down to the lowest
        tire, shrunk by ROVER_HITBOX_INSET on every side so a light graze doesn't count."""
        lowest_tire = 0.0
        for wheel in self.wheels:
            lowest_tire = max(lowest_tire, wheel.center_y + settings.ROVER_WHEEL_RADIUS)
        top = self.get_deck_bottom() - settings.ROVER_BODY_HEIGHT
        inset = settings.ROVER_HITBOX_INSET
        left = self.screen_x - settings.ROVER_BODY_WIDTH / 2 + inset
        return pygame.Rect(int(left), int(top + inset), settings.ROVER_BODY_WIDTH - 2 * inset, int(lowest_tire - top - 2 * inset))

    def draw(self, screen):
        """Paint the rover on screen. The drawing code lives in src/rover_drawing.py."""
        rover_drawing.draw_rover(self, screen)
