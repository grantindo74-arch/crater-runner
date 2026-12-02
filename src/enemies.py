"""Enemies and hazards for Crater Runner: rocks, mines, UFOs, and falling bombs.

This module manages every threat the rover can shoot or dodge:
  - Surface rocks and blinking mines that scroll along the lunar ground
    (destroyed by the rover's forward laser).
  - Patrolling alien UFOs flying across the upper sky (destroyed by the
    rover's upward missile).
  - Falling UFO bombs that carve brand-new craters into the lunar terrain
    when they hit the ground.

main.py uses it like this every frame:
    enemies.update(time_step, scroll_speed, terrain)
    enemies.draw(screen)
And for weapons & collisions:
    points = enemies.check_laser_hit(laser_rect)
    points = enemies.check_missile_hit(missile_rect)
    hazards = enemies.get_rover_hazards()
"""

import math
import random
import pygame

from src import settings


class GroundHazard:
    """A surface rock or blinking mine sitting on the lunar ground."""

    def __init__(self, screen_x, hazard_type):
        self.screen_x = float(screen_x)
        self.hazard_type = hazard_type  # "rock" or "mine"
        self.radius = 13 if hazard_type == "rock" else 10
        self.ground_y = float(settings.GROUND_BASE_Y)
        self.blink_timer = 0.0

    def update(self, time_step, scroll_speed, terrain):
        """Scroll left with the ground and hug the lunar surface height."""
        self.screen_x -= scroll_speed * time_step
        self.ground_y = terrain.get_ground_height_at(self.screen_x)
        self.blink_timer += time_step

    def get_rect(self):
        """Return a pygame.Rect hitbox for laser and rover collisions."""
        size = self.radius * 2
        return pygame.Rect(
            int(self.screen_x - self.radius),
            int(self.ground_y - size),
            size,
            size,
        )

    def draw(self, screen):
        """Draw either a jagged gray moon boulder or a blinking red surface mine."""
        center_x = int(self.screen_x)
        bottom_y = int(self.ground_y)

        if self.hazard_type == "rock":
            # Five-sided polygon so the boulder looks rugged instead of a plain circle.
            rock_points = [
                (center_x - 14, bottom_y),
                (center_x - 11, bottom_y - 16),
                (center_x - 1, bottom_y - 24),
                (center_x + 11, bottom_y - 15),
                (center_x + 14, bottom_y),
            ]
            pygame.draw.polygon(screen, settings.COLOR_ROCK, rock_points)
            pygame.draw.polygon(screen, settings.COLOR_HUD_TEXT, rock_points, 1)
        else:
            # Dome-shaped surface mine with a pulsing warning beacon on top.
            mine_rect = pygame.Rect(center_x - 11, bottom_y - 14, 22, 16)
            pygame.draw.ellipse(screen, settings.COLOR_MINE, mine_rect)
            beacon_color = settings.COLOR_HUD_ACCENT if int(self.blink_timer * 6) % 2 == 0 else settings.COLOR_MINE
            pygame.draw.circle(screen, beacon_color, (center_x, bottom_y - 15), 4)


class UFO:
    """An alien saucer that patrols the upper sky and drops crater-carving bombs."""

    def __init__(self, start_x, base_y, horizontal_speed):
        self.screen_x = float(start_x)
        self.base_y = float(base_y)
        self.screen_y = float(base_y)
        self.horizontal_speed = float(horizontal_speed)
        self.flight_timer = random.uniform(0.0, 6.28)
        self.bomb_cooldown = random.uniform(1.0, 1.8)

    def update(self, time_step):
        """Glide across the sky in a lively wave; return a new Bomb when ready."""
        self.flight_timer += time_step
        self.screen_x += self.horizontal_speed * time_step
        # Sine wave bobbing makes the UFO feel lively and fun to track.
        self.screen_y = self.base_y + math.sin(self.flight_timer * 3.6) * 18.0

        # Bounce gently between the left and right edges of the sky so it patrols.
        if self.screen_x < 90:
            self.horizontal_speed = abs(self.horizontal_speed)
        elif self.screen_x > settings.SCREEN_WIDTH - 90:
            self.horizontal_speed = -abs(self.horizontal_speed)

        self.bomb_cooldown -= time_step
        if self.bomb_cooldown <= 0.0:
            # Drop bombs ahead of the rover so the player sees them fall and explode.
            if self.screen_x >= settings.ROVER_HOME_X + 200:
                self.bomb_cooldown = random.uniform(1.6, 2.8)
                return Bomb(self.screen_x, self.screen_y + 12)
        return None

    def get_rect(self):
        """Return a pygame.Rect hitbox for upward missile collisions."""
        return pygame.Rect(int(self.screen_x - 22), int(self.screen_y - 10), 44, 20)

    def draw(self, screen):
        """Draw a retro purple flying saucer with a glowing cyan dome."""
        cx = int(self.screen_x)
        cy = int(self.screen_y)
        dome_rect = pygame.Rect(cx - 11, cy - 12, 22, 14)
        hull_rect = pygame.Rect(cx - 22, cy - 5, 44, 12)
        pygame.draw.ellipse(screen, settings.COLOR_ROVER_COCKPIT, dome_rect)
        pygame.draw.ellipse(screen, settings.COLOR_UFO_BODY, hull_rect)
        # Three little saucer lights along the rim.
        for offset_x in (-12, 0, 12):
            pygame.draw.circle(screen, settings.COLOR_HUD_ACCENT, (cx + offset_x, cy + 1), 2)


class Bomb:
    """A glowing orange bomb dropped by a UFO that carves a crater on impact."""

    def __init__(self, screen_x, screen_y):
        self.screen_x = float(screen_x)
        self.screen_y = float(screen_y)
        self.radius = 5

    def update(self, time_step):
        """Fall downward at UFO_BOMB_SPEED."""
        self.screen_y += settings.UFO_BOMB_SPEED * time_step

    def get_rect(self):
        """Return a pygame.Rect hitbox for rover or missile collisions."""
        size = self.radius * 2
        return pygame.Rect(int(self.screen_x - self.radius), int(self.screen_y - self.radius), size, size)

    def draw(self, screen):
        """Draw a glowing falling bomb."""
        pygame.draw.circle(screen, settings.COLOR_UFO_BOMB, (int(self.screen_x), int(self.screen_y)), self.radius)
        pygame.draw.circle(screen, settings.COLOR_HUD_ACCENT, (int(self.screen_x), int(self.screen_y)), 2)


class EnemyManager:
    """Spawns, updates, draws, and resolves hits for all enemies and hazards."""

    def __init__(self):
        self.reset()

    def reset(self):
        """Clear all active hazards, UFOs, bombs, and explosion bursts."""
        self.ground_hazards = []
        self.ufos = []
        self.bombs = []
        self.explosions = []  # Each item: {"x": float, "y": float, "timer": float}
        self.distance_since_last_hazard = 0.0
        self.next_hazard_gap = float(settings.ROCK_SPAWN_MIN_SPACING + 160)
        self.ufo_spawn_timer = 1.8

    def update(self, time_step, scroll_speed, terrain):
        """Move all enemies, spawn new ones safely, and carve craters when bombs land."""
        self._update_ground_hazards(time_step, scroll_speed, terrain)
        self._update_ufos_and_bombs(time_step, terrain)
        self._update_explosions(time_step)

    def _update_ground_hazards(self, time_step, scroll_speed, terrain):
        """Scroll rocks/mines and spawn new ones only on flat ground away from craters."""
        kept_hazards = []
        for hazard in self.ground_hazards:
            hazard.update(time_step, scroll_speed, terrain)
            if hazard.screen_x > -40:
                kept_hazards.append(hazard)
        self.ground_hazards = kept_hazards

        self.distance_since_last_hazard += scroll_speed * time_step
        if self.distance_since_last_hazard >= self.next_hazard_gap:
            spawn_x = float(settings.SCREEN_WIDTH + 30)
            # Check a small margin around spawn_x so a rock never spawns inside a crater.
            is_near_crater = (
                terrain.is_point_in_crater(spawn_x - 30)
                or terrain.is_point_in_crater(spawn_x)
                or terrain.is_point_in_crater(spawn_x + 30)
            )
            if not is_near_crater:
                hazard_type = random.choice(["rock", "rock", "mine"])
                self.ground_hazards.append(GroundHazard(spawn_x, hazard_type))
                self.distance_since_last_hazard = 0.0
                self.next_hazard_gap = float(settings.ROCK_SPAWN_MIN_SPACING + random.randint(60, 220))

    def _update_ufos_and_bombs(self, time_step, terrain):
        """Patrol UFOs (up to 2 at a time) and safely carve craters on bomb impact."""
        self.ufo_spawn_timer -= time_step
        if self.ufo_spawn_timer <= 0.0 and len(self.ufos) < 2:
            patrol_y = random.randint(settings.UFO_PATROL_MIN_Y, settings.UFO_PATROL_MAX_Y)
            speed = random.choice([-165.0, -145.0, -130.0])
            self.ufos.append(UFO(settings.SCREEN_WIDTH + 30, patrol_y, speed))
            self.ufo_spawn_timer = random.uniform(3.0, 5.0)

        for ufo in self.ufos:
            dropped_bomb = ufo.update(time_step)
            if dropped_bomb is not None:
                self.bombs.append(dropped_bomb)

        kept_bombs = []
        for bomb in self.bombs:
            bomb.update(time_step)
            ground_y = terrain.get_ground_height_at(bomb.screen_x)
            if bomb.screen_y >= ground_y:
                # Only carve a crater if it is far enough ahead of the rover AND
                # won't merge into an existing crater to form an unjumpable gap.
                if self._can_carve_fair_crater(bomb.screen_x, terrain):
                    terrain.carve_crater_at(bomb.screen_x, settings.BOMB_CRATER_WIDTH)
                self._spawn_explosion(bomb.screen_x, ground_y)
            else:
                kept_bombs.append(bomb)
        self.bombs = kept_bombs

    def _can_carve_fair_crater(self, impact_x, terrain):
        """Return True if carving a crater at impact_x leaves a fair, jumpable gap."""
        # Require at least 220 px ahead of the rover (~1 full second at cruise speed).
        if impact_x < settings.ROVER_HOME_X + 220:
            return False
        # Stay at least 130 px away from any existing crater so craters never merge
        # into an unjumpable mega-gap or force impossible back-to-back jumps.
        for offset in range(-130, 131, 20):
            if terrain.is_point_in_crater(impact_x + offset):
                return False
        return True

    def _update_explosions(self, time_step):
        """Count down short visual explosion rings and remove finished ones."""
        kept_explosions = []
        for burst in self.explosions:
            burst["timer"] -= time_step
            if burst["timer"] > 0.0:
                kept_explosions.append(burst)
        self.explosions = kept_explosions

    def _spawn_explosion(self, screen_x, screen_y):
        """Add a bright expanding explosion flash at (screen_x, screen_y)."""
        self.explosions.append({"x": float(screen_x), "y": float(screen_y), "timer": 0.45})

    def get_rover_hazards(self):
        """Return a list of pygame.Rect hitboxes that crash the rover on contact."""
        hitboxes = []
        for hazard in self.ground_hazards:
            hitboxes.append(hazard.get_rect())
        for bomb in self.bombs:
            hitboxes.append(bomb.get_rect())
        return hitboxes

    def check_laser_hit(self, laser_rect):
        """Check if a forward laser hits a rock or mine; return points earned (or 0)."""
        for index, hazard in enumerate(self.ground_hazards):
            if laser_rect.colliderect(hazard.get_rect()):
                self._spawn_explosion(hazard.screen_x, hazard.ground_y - hazard.radius)
                self.ground_hazards.pop(index)
                if hazard.hazard_type == "mine":
                    return settings.POINTS_PER_MINE
                return settings.POINTS_PER_ROCK
        return 0

    def check_missile_hit(self, missile_rect):
        """Check if an upward missile hits a UFO or falling bomb; return points (or 0)."""
        for index, ufo in enumerate(self.ufos):
            if missile_rect.colliderect(ufo.get_rect()):
                self._spawn_explosion(ufo.screen_x, ufo.screen_y)
                self.ufos.pop(index)
                return settings.POINTS_PER_UFO
        for index, bomb in enumerate(self.bombs):
            if missile_rect.colliderect(bomb.get_rect()):
                self._spawn_explosion(bomb.screen_x, bomb.screen_y)
                self.bombs.pop(index)
                return 50
        return 0

    def draw(self, screen):
        """Draw all rocks, mines, UFOs, falling bombs, and explosion bursts."""
        for hazard in self.ground_hazards:
            hazard.draw(screen)
        for ufo in self.ufos:
            ufo.draw(screen)
        for bomb in self.bombs:
            bomb.draw(screen)
        for burst in self.explosions:
            # Expand an outer orange blast ring and a bright gold core flash.
            progress = 1.0 - (burst["timer"] / 0.45)
            cx = int(burst["x"])
            cy = int(burst["y"])
            outer_radius = int(8 + progress * 30)
            pygame.draw.circle(screen, settings.COLOR_UFO_BOMB, (cx, cy), outer_radius, 3)
            if progress < 0.55:
                inner_radius = int((1.0 - progress / 0.55) * 14) + 2
                pygame.draw.circle(screen, settings.COLOR_HUD_ACCENT, (cx, cy), inner_radius)
