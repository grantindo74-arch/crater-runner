"""Checkpoints: named places along the route that reward the player for distance.

Every DISTANCE_PER_CHECKPOINT pixels the rover passes the next place in
CHECKPOINT_NAMES ("Basalt Ridge", "Dust Basin", ...). After the last name the
list starts again as Lap 2, Lap 3, and so on.

main.py uses it like this:
    reached_name = checkpoints.update(terrain.distance_traveled)
    if reached_name is not None:
        score += settings.POINTS_PER_CHECKPOINT
and the HUD reads checkpoints.next_name(), checkpoints.progress() and checkpoints.lap.
"""

from src import settings


class CheckpointTracker:
    """Remembers how many checkpoints have been reached and which one is next."""

    def __init__(self):
        self.reset()

    def reset(self):
        """Start again from the first checkpoint (used on a new game)."""
        self.checkpoints_reached = 0
        self.lap = 1

    def update(self, distance_traveled):
        """Check whether the rover just passed the next checkpoint.
        Returns the name of the checkpoint just reached, or None."""
        next_checkpoint_distance = (self.checkpoints_reached + 1) * settings.DISTANCE_PER_CHECKPOINT
        if distance_traveled < next_checkpoint_distance:
            return None

        reached_name = self.next_name()
        self.checkpoints_reached += 1
        # Every time we've gone through the whole list of names, a new lap begins.
        self.lap = 1 + self.checkpoints_reached // len(settings.CHECKPOINT_NAMES)
        return reached_name

    def next_name(self):
        """The name of the checkpoint the rover is driving toward.
        The % (remainder) operator wraps the count around the list: 5 % 5 = 0 = first name again."""
        index = self.checkpoints_reached % len(settings.CHECKPOINT_NAMES)
        return settings.CHECKPOINT_NAMES[index]

    def progress(self, distance_traveled):
        """How far along the way to the next checkpoint, from 0.0 (just passed one) to 1.0 (arriving)."""
        distance_since_last = distance_traveled - self.checkpoints_reached * settings.DISTANCE_PER_CHECKPOINT
        fraction = distance_since_last / settings.DISTANCE_PER_CHECKPOINT
        return max(0.0, min(1.0, fraction))
