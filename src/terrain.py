"""Scrolling lunar terrain and 3-layer parallax background for Crater Runner.

This module draws everything behind and underneath the moon rover:
1. Layer 1 (slowest): Distant stars and a ringed planet in deep space.
2. Layer 2 (medium): Jagged lunar mountains scrolling along the horizon.
3. Layer 3 (full speed): The foreground lunar crust with hills and craters.

It also provides simple helper methods (`get_ground_height_at`,
`is_point_in_crater`, and `carve_crater_at`) so the rover and enemies can
interact with the ground cleanly without knowing how the terrain is drawn.
"""

import math
import random
import pygame

from src import settings


class Terrain:
    """Manages the scrolling lunar surface, craters, and parallax sky layers."""

    def __init__(self):
        """Set up the starting flat runway, stars, and distant mountain peaks."""
        # Total horizontal distance scrolled so far (in pixels).
        self.distance_traveled = 0.0

        # Each crater is a simple dictionary: {"left_world_x": float, "width": float}.
        self.craters = []

        # Keep the first screen flat so the player has a safe runway at launch.
        self.next_crater_world_x = float(settings.SCREEN_WIDTH + 120)

        # Create a fixed set of background stars so they never flicker randomly.
        star_random = random.Random(42)
        self.stars = []
        for _ in range(55):
            star_x = star_random.randint(0, settings.SCREEN_WIDTH)
            star_y = star_random.randint(settings.HUD_BAR_HEIGHT + 8, settings.GROUND_BASE_Y - 70)
            star_size = star_random.choice([1, 1, 2])
            star_color = settings.COLOR_STAR_BRIGHT if star_size == 2 else settings.COLOR_STAR_DIM
            self.stars.append((star_x, star_y, star_size, star_color))

        # Pre-define one repeating tile of jagged mountain peaks (800 pixels wide).
        self.mountain_tile_width = settings.SCREEN_WIDTH
        self.mountain_peaks = [
            (0, 295), (70, 240), (140, 275), (220, 210),
            (310, 265), (390, 225), (470, 285), (560, 200),
            (650, 260), (730, 235), (800, 295),
        ]

    def update(self, time_step, scroll_speed):
        """Advance the scrolling world and spawn upcoming craters ahead.

        Args:
            time_step: Seconds elapsed since the previous frame.
            scroll_speed: Current horizontal ground speed in pixels per second.
        """
        self.distance_traveled += scroll_speed * time_step

        # Remove craters that have scrolled completely off the left side of the screen.
        left_cutoff = self.distance_traveled - 100.0
        kept_craters = []
        for crater in self.craters:
            crater_right = crater["left_world_x"] + crater["width"]
            if crater_right > left_cutoff:
                kept_craters.append(crater)
        self.craters = kept_craters

        # Spawn new craters ahead of the right edge of the screen.
        spawn_horizon = self.distance_traveled + settings.SCREEN_WIDTH + 200.0
        while self.next_crater_world_x < spawn_horizon:
            crater_width = random.randint(settings.CRATER_MIN_WIDTH, settings.CRATER_MAX_WIDTH)
            self.craters.append({
                "left_world_x": self.next_crater_world_x,
                "width": float(crater_width),
            })
            # Leave generous flat ground between natural craters so UFO bombs
            # have open space to carve fair, jumpable craters in between.
            extra_gap = random.randint(180, 340)
            self.next_crater_world_x += crater_width + settings.CRATER_MIN_SPACING + extra_gap

    def get_ground_height_at(self, screen_x):
        """Return the Y pixel position of the lunar ground at a given screen_x.

        In Pygame, Y increases downward — so a larger Y value means lower ground
        (for example, dipping down inside a crater).
        """
        world_x = self.distance_traveled + screen_x

        # Add a gentle rolling wave so the lunar surface has subtle hills (+/- 6 px).
        hill_offset = math.sin(world_x * 0.008) * 6.0
        ground_y = settings.GROUND_BASE_Y + hill_offset

        # Check if this horizontal spot falls inside any crater.
        deepest_dip = 0.0
        for crater in self.craters:
            left_x = crater["left_world_x"]
            width = crater["width"]
            if left_x <= world_x <= left_x + width:
                # Convert position inside the crater to a 0.0 -> 1.0 progress value.
                progress = (world_x - left_x) / width
                # 4 * p * (1 - p) creates a smooth U-shape: 0 at the rims, 1 at center.
                dip_ratio = 4.0 * progress * (1.0 - progress)
                crater_dip = dip_ratio * settings.CRATER_DEPTH
                if crater_dip > deepest_dip:
                    deepest_dip = crater_dip

        return ground_y + deepest_dip

    def is_point_in_crater(self, screen_x):
        """Return True if screen_x is directly over a crater opening."""
        world_x = self.distance_traveled + screen_x
        for crater in self.craters:
            left_x = crater["left_world_x"]
            right_x = left_x + crater["width"]
            if left_x <= world_x <= right_x:
                return True
        return False

    def carve_crater_at(self, screen_x, width=settings.BOMB_CRATER_WIDTH):
        """Blast a brand-new crater into the ground centered at screen_x.

        Used in Phase 2 when an alien UFO bomb misses the rover and hits the moon.
        """
        world_x = self.distance_traveled + screen_x
        self.craters.append({
            "left_world_x": world_x - (width / 2.0),
            "width": float(width),
        })

    def clear_runway(self, clear_until_screen_x):
        """Remove every crater that starts left of clear_until_screen_x.

        Used when the rover respawns after losing a life, so it never drops
        straight back into a hole. (Added by Claude Code for Phase 3 lives.)
        """
        clear_until_world_x = self.distance_traveled + clear_until_screen_x
        kept_craters = []
        for crater in self.craters:
            if crater["left_world_x"] >= clear_until_world_x:
                kept_craters.append(crater)
        self.craters = kept_craters

    def draw(self, screen):
        """Draw all three parallax layers from farthest (stars) to closest (ground)."""
        self._draw_sky_and_planet(screen)
        self._draw_mountains(screen)
        self._draw_lunar_ground(screen)

    def _draw_sky_and_planet(self, screen):
        """Layer 1 (0.1x scroll): Deep space sky, drifting stars, and ringed planet."""
        screen.fill(settings.COLOR_SPACE_SKY)

        star_offset = self.distance_traveled * settings.PARALLAX_STARS_FACTOR
        for base_x, star_y, star_size, star_color in self.stars:
            # Wrap each star around the screen width so the starfield never runs out.
            draw_x = int((base_x - star_offset) % settings.SCREEN_WIDTH)
            pygame.draw.circle(screen, star_color, (draw_x, star_y), star_size)

        # Draw a slow-moving ringed planet high in the sky.
        planet_x = int((620 - star_offset * 0.5) % (settings.SCREEN_WIDTH + 160)) - 80
        planet_y = settings.HUD_BAR_HEIGHT + 68
        ring_rect = pygame.Rect(planet_x - 42, planet_y - 8, 84, 16)
        pygame.draw.ellipse(screen, settings.COLOR_PLANET_RING, ring_rect, 2)
        pygame.draw.circle(screen, settings.COLOR_PLANET_BODY, (planet_x, planet_y), 22)
        # Draw the front half of the ring over the planet so it looks 3D.
        pygame.draw.arc(screen, settings.COLOR_PLANET_RING, ring_rect, math.pi, 2 * math.pi, 2)

    def _draw_mountains(self, screen):
        """Layer 2 (0.3x scroll): Repeating jagged lunar mountain silhouette."""
        mountain_offset = (self.distance_traveled * settings.PARALLAX_MOUNTAINS_FACTOR) % self.mountain_tile_width

        # Draw two copies side-by-side so the mountains wrap seamlessly across the screen.
        for tile_index in (0, 1):
            tile_start_x = (tile_index * self.mountain_tile_width) - mountain_offset
            ridge_points = []
            for peak_x, peak_y in self.mountain_peaks:
                ridge_points.append((tile_start_x + peak_x, peak_y))

            # Close the polygon along the bottom so we can fill it with mountain color.
            polygon_points = list(ridge_points)
            polygon_points.append((tile_start_x + self.mountain_tile_width, settings.SCREEN_HEIGHT))
            polygon_points.append((tile_start_x, settings.SCREEN_HEIGHT))

            pygame.draw.polygon(screen, settings.COLOR_MOUNTAIN_FAR, polygon_points)
            pygame.draw.lines(screen, settings.COLOR_MOUNTAIN_OUTLINE, False, ridge_points, 2)

    def _draw_lunar_ground(self, screen):
        """Layer 3 (1.0x scroll): Foreground lunar crust, soil, and crater shadows."""
        surface_points = []
        step_pixels = 4
        for screen_x in range(0, settings.SCREEN_WIDTH + step_pixels, step_pixels):
            ground_y = self.get_ground_height_at(screen_x)
            surface_points.append((screen_x, ground_y))

        # Fill the underground soil beneath the lunar surface contour.
        soil_polygon = list(surface_points)
        soil_polygon.append((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))
        soil_polygon.append((0, settings.SCREEN_HEIGHT))
        pygame.draw.polygon(screen, settings.COLOR_LUNAR_SOIL, soil_polygon)

        # Highlight each visible crater bowl with a dark shadow so hazards stand out.
        for crater in self.craters:
            left_screen_x = crater["left_world_x"] - self.distance_traveled
            right_screen_x = left_screen_x + crater["width"]
            if right_screen_x < 0 or left_screen_x > settings.SCREEN_WIDTH:
                continue

            bowl_points = []
            sample_count = 12
            for step in range(sample_count + 1):
                sample_x = left_screen_x + (crater["width"] * step / sample_count)
                sample_y = self.get_ground_height_at(sample_x)
                bowl_points.append((sample_x, sample_y))
            pygame.draw.polygon(screen, settings.COLOR_CRATER_SHADOW, bowl_points)

        # Draw the bright lunar crust edge across the top of the ground.
        pygame.draw.lines(screen, settings.COLOR_LUNAR_SURFACE, False, surface_points, 4)
