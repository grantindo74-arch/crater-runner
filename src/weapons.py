"""The rover's two weapons: a forward laser and an upward missile.

One press of Space fires BOTH at once:
  - the laser shoots straight ahead at wheel-hub height, low enough to hit
    rocks and mines sitting on the ground;
  - the missile shoots straight up from the cabin to hit UFOs (and bombs).

main.py uses it like this:
    weapons.fire(rover)                      # when Space is pressed
    points = weapons.update(time_step, enemies)   # every frame
    weapons.draw(screen)                     # every frame
    weapons.reset()                          # on a new run
"""

import pygame

from src import settings


class Shot:
    """One laser bolt or missile: where it is, which way it moves, and how far it has gone."""

    def __init__(self, x, y, speed_x, speed_y, width, height):
        self.x = float(x)
        self.y = float(y)
        self.speed_x = speed_x   # Pixels per second sideways (laser)
        self.speed_y = speed_y   # Pixels per second up/down (missile; negative = up)
        self.width = width
        self.height = height
        self.distance_flown = 0.0

    def move(self, time_step):
        """Move in a straight line and keep track of the total distance travelled."""
        step_x = self.speed_x * time_step
        step_y = self.speed_y * time_step
        self.x += step_x
        self.y += step_y
        self.distance_flown += abs(step_x) + abs(step_y)

    def get_rect(self):
        """A hitbox centred on the shot, used to check for hits."""
        return pygame.Rect(int(self.x - self.width / 2), int(self.y - self.height / 2), self.width, self.height)


class Weapons:
    """Keeps track of every shot in flight and the cooldown between shots."""

    def __init__(self):
        self.reset()

    def reset(self):
        """Remove all shots (used at the start of each run)."""
        self.lasers = []
        self.missiles = []
        self.cooldown_left = 0.0  # Seconds until the rover may fire again

    def fire(self, rover):
        """Launch one laser and one missile together, unless still cooling down.
        Returns True if a shot was actually fired (so main.py knows when to play a sound)."""
        if self.cooldown_left > 0.0 or rover.is_crashed:
            return False
        self.cooldown_left = settings.FIRE_COOLDOWN_SECONDS

        # Laser: from the rover's front bumper, at the height of the front wheel's hub.
        front_wheel = rover.wheels[-1]
        laser_start_x = rover.screen_x + settings.ROVER_BODY_WIDTH / 2
        self.lasers.append(Shot(laser_start_x, front_wheel.center_y, settings.LASER_SPEED, 0.0,
                                settings.LASER_LENGTH, settings.LASER_THICKNESS))

        # Missile: from the top of the cabin dome, which sits just right of the rover's center.
        rover_top = rover.get_rect().top
        missile_start_x = rover.screen_x + settings.ROVER_BODY_WIDTH * 0.2
        self.missiles.append(Shot(missile_start_x, rover_top, 0.0, -settings.MISSILE_SPEED,
                                  settings.MISSILE_WIDTH, settings.MISSILE_LENGTH))
        return True

    def update(self, time_step, enemies):
        """Move every shot, check for hits, and return the points earned this frame."""
        self.cooldown_left = max(0.0, self.cooldown_left - time_step)
        points_earned = 0

        kept_lasers = []
        for laser in self.lasers:
            laser.move(time_step)
            points = enemies.check_laser_hit(laser.get_rect())
            points_earned += points
            # A laser disappears when it hits something or flies past its range.
            if points == 0 and laser.distance_flown < settings.LASER_MAX_RANGE:
                kept_lasers.append(laser)
        self.lasers = kept_lasers

        kept_missiles = []
        for missile in self.missiles:
            missile.move(time_step)
            points = enemies.check_missile_hit(missile.get_rect())
            points_earned += points
            # A missile disappears when it hits something or reaches the top bar.
            if points == 0 and missile.y > settings.HUD_BAR_HEIGHT:
                kept_missiles.append(missile)
        self.missiles = kept_missiles

        return points_earned

    def draw(self, screen):
        """Draw lasers as glowing horizontal bolts and missiles as small upright rockets."""
        for laser in self.lasers:
            pygame.draw.rect(screen, settings.COLOR_LASER_BEAM, laser.get_rect(), border_radius=2)
        for missile in self.missiles:
            body = missile.get_rect()
            pygame.draw.rect(screen, settings.COLOR_MISSILE, body, border_radius=2)
            # A little orange exhaust flame under the missile.
            flame = pygame.Rect(body.left + 1, body.bottom, body.width - 2, 4)
            pygame.draw.rect(screen, settings.COLOR_UFO_BOMB, flame)
