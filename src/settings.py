"""Control Panel for Crater Runner.

Every tunable number in the game — screen size, colors, gravity, rover speed,
jump strength, enemy spawn rates, and checkpoint distances — lives right here.
You can change any number in this file and re-run the game to feel how it
affects gameplay without having to hunt through the rest of the code.
"""

# =============================================================================
# 1. SCREEN & TIMING
# =============================================================================
GAME_TITLE = "Crater Runner"
SCREEN_WIDTH = 800   # Width of the game window in pixels (recommended: 800)
SCREEN_HEIGHT = 450  # Height of the game window in pixels (recommended: 450)
FRAMES_PER_SECOND = 60  # How many times per second the game updates and draws
GAME_OVER_INPUT_DELAY = 1.0  # Seconds to pause after crashing before allowing restart

# =============================================================================
# 2. RETRO ARCADE COLOR PALETTE (Red, Green, Blue values from 0 to 255)
# =============================================================================
COLOR_SPACE_SKY = (12, 14, 30)         # Deep midnight-blue space background
COLOR_STAR_BRIGHT = (245, 245, 255)    # Bright white stars in the distance
COLOR_STAR_DIM = (140, 150, 190)       # Softer blue-white background stars
COLOR_PLANET_BODY = (180, 110, 85)     # Warm dusty-orange ringed planet
COLOR_PLANET_RING = (220, 185, 130)    # Pale gold planet ring

COLOR_MOUNTAIN_FAR = (45, 50, 82)      # Distant lunar mountain silhouette
COLOR_MOUNTAIN_OUTLINE = (75, 85, 130) # Subtle highlight along mountain peaks

COLOR_LUNAR_SURFACE = (195, 145, 95)   # Top crust of the lunar ground
COLOR_LUNAR_SOIL = (125, 85, 55)       # Deeper soil below the lunar crust
COLOR_CRATER_SHADOW = (45, 28, 22)     # Dark interior of a dangerous crater

COLOR_ROVER_BODY = (230, 75, 110)      # Bright retro pink-red rover chassis
COLOR_ROVER_COCKPIT = (120, 235, 255)  # Glowing cyan windshield canopy
COLOR_ROVER_WHEEL = (50, 55, 65)       # Dark rubber tires
COLOR_ROVER_HUBCAP = (210, 215, 225)   # Light metal wheel centers

COLOR_LASER_BEAM = (110, 255, 180)     # Forward laser color (bright mint)
COLOR_MISSILE = (255, 230, 90)         # Upward missile color (bright yellow)

COLOR_ROCK = (165, 155, 145)           # Gray moon boulders on the ground
COLOR_MINE = (255, 95, 70)             # Bright red-orange surface mines
COLOR_UFO_BODY = (175, 115, 255)       # Purple alien saucer hull
COLOR_UFO_BOMB = (255, 175, 60)        # Glowing orange falling UFO bombs

COLOR_HUD_TEXT = (245, 245, 245)       # Crisp white text for score and HUD
COLOR_HUD_ACCENT = (255, 215, 80)      # Gold highlight for active checkpoint
COLOR_HUD_PANEL = (20, 24, 44)         # Dark bar at the top of the screen

# =============================================================================
# 3. SCROLLING & PARALLAX SPEEDS (Pixels per second)
# =============================================================================
# Changing these changes how fast the lunar surface scrolls past the rover.
SCROLL_SPEED_NORMAL = 220.0  # Cruising speed when no left/right key is pressed
SCROLL_SPEED_MIN = 130.0     # Slowest speed when holding Left / A (braking — risky to jump wide craters!)
SCROLL_SPEED_MAX = 340.0     # Fastest speed when holding Right / D (boosting)
SCROLL_ACCELERATION = 360.0  # How quickly the rover speeds up or slows down

# Parallax multipliers: smaller numbers make distant layers move slower.
PARALLAX_STARS_FACTOR = 0.1      # Stars and ringed planet drift very slowly
PARALLAX_MOUNTAINS_FACTOR = 0.3  # Mountains scroll at 30% of ground speed
PARALLAX_GROUND_FACTOR = 1.0     # Foreground ground scrolls at full speed

# =============================================================================
# 4. TERRAIN & CRATERS
# =============================================================================
GROUND_BASE_Y = 365       # Default height of flat ground (measured from top)
HUD_BAR_HEIGHT = 48       # Height reserved at the top for the scoreboard bar
CRATER_MIN_WIDTH = 44     # Narrowest crater gap in pixels
CRATER_MAX_WIDTH = 74     # Widest crater gap in pixels (keep jumpable!)
CRATER_DEPTH = 38         # How deep craters dip visually into the ground
CRATER_CRASH_DEPTH = 14   # How far a wheel can sink into a crater before crashing
CRATER_MIN_SPACING = 240  # Minimum flat distance between two craters
BOMB_CRATER_WIDTH = 54    # Width of a new crater carved by an alien UFO bomb

# =============================================================================
# 5. ROVER PHYSICS & DIMENSIONS
# =============================================================================
ROVER_HOME_X = 180        # Normal horizontal position of the rover on screen
ROVER_MIN_X = 110         # Farthest left the rover shifts when braking
ROVER_MAX_X = 270         # Farthest right the rover shifts when accelerating
ROVER_BODY_WIDTH = 72     # Width of the rover chassis in pixels
ROVER_BODY_HEIGHT = 24    # Height of the rover (deck + cabin dome) in pixels
ROVER_WHEEL_RADIUS = 9    # Radius of each wheel in pixels
ROVER_WHEEL_COUNT = 4     # Number of wheels along the rover's side
ROVER_WHEEL_SPACING = 20  # Distance between neighbouring wheel centers (keep above 2 x radius so wheels don't overlap)
ROVER_RIDE_HEIGHT = 7     # Gap between the wheel centers and the bottom of the chassis (the suspension struts)
ROVER_SHIFT_SPEED = 90.0  # How fast the rover slides left/right on screen when you brake or boost (pixels per second)

# Bounce: when a wheel lands hard, it springs back up a little.
ROVER_WHEEL_BOUNCE = 0.3       # 0 = no bounce, 0.5 = bounces back at half the landing speed
ROVER_BOUNCE_MIN_SPEED = 120.0 # Landings slower than this just settle without bouncing

# Wide craters vs. braking (an intentional design choice, see setup.md Section 10):
# a jump keeps the rover airborne ~0.75 s, and the rover must travel the crater width
# PLUS its wheelbase (~60 px) to clear it. The widest crater (74 px) needs roughly
# 180 px/s, so cruising (220) clears it but full braking (130) does not.

# Jump physics: higher GRAVITY makes jumps snappier; more negative JUMP_VELOCITY
# makes the rover jump higher (in Pygame, negative Y points upward).
GRAVITY = 1250.0              # Downward pull in pixels per second squared
ROVER_JUMP_VELOCITY = -470.0  # Initial upward speed when pressing Up / W
# Jump buffer: a jump pressed while the wheels are still bouncing from a landing is
# remembered this long and happens the moment a wheel touches down. Short enough
# that it can never turn into a mid-air double jump.
JUMP_BUFFER_SECONDS = 0.2
ROVER_STARTING_LIVES = 3      # Number of rover lives at the start of a game

# =============================================================================
# 6. WEAPONS (Phase 2)
# =============================================================================
LASER_SPEED = 620.0          # Forward laser travel speed (pixels per second)
LASER_MAX_RANGE = 320        # How far forward a laser travels before fading
MISSILE_SPEED = 460.0        # Upward missile travel speed (pixels per second)
FIRE_COOLDOWN_SECONDS = 0.25 # Minimum time between shots (lower = faster fire)
LASER_LENGTH = 16            # Length of each laser bolt in pixels
LASER_THICKNESS = 4          # Height of each laser bolt (thicker = easier to hit small mines)
MISSILE_WIDTH = 4            # Width of each upward missile in pixels
MISSILE_LENGTH = 10          # Height of each upward missile in pixels

# Crash hitbox: how many pixels to shave off each side of the rover's drawn shape.
# A slightly smaller hitbox feels fair: grazing a rock with the edge of a tire won't count.
ROVER_HITBOX_INSET = 4

# =============================================================================
# 7. ENEMIES & HAZARDS (Phase 2)
# =============================================================================
ROCK_SPAWN_MIN_SPACING = 320  # Minimum distance between surface rocks
UFO_PATROL_MIN_Y = 75         # Highest altitude where UFOs fly
UFO_PATROL_MAX_Y = 175        # Lowest altitude where UFOs fly
UFO_BOMB_SPEED = 240.0        # Downward falling speed of UFO bombs

# =============================================================================
# 8. CHECKPOINTS & SCORING (Phase 3)
# =============================================================================
# Five named places along the route. After the last one the list repeats as Lap 2, Lap 3...
CHECKPOINT_NAMES = ("Basalt Ridge", "Dust Basin", "Echo Rille", "Glass Flats", "Beacon Rim")
DISTANCE_PER_CHECKPOINT = 1800  # Pixels of scrolling to reach each checkpoint (~8 s at cruise)
CHECKPOINT_BANNER_SECONDS = 2.0 # How long the "CHECKPOINT REACHED" banner stays on screen

# Lives: after a crash, the game pauses this long, then the rover respawns on clear ground.
RESPAWN_DELAY = 1.5             # Seconds between losing a life and driving again
RESPAWN_CLEAR_DISTANCE = 560    # Pixels of ground (from the left edge) cleared of craters on respawn (~1.5 s of safe driving)
POINTS_PER_ROCK = 100           # Score earned for blasting a surface rock
POINTS_PER_MINE = 150           # Score earned for destroying a ground mine
POINTS_PER_UFO = 300            # Score earned for shooting down a UFO
POINTS_PER_CHECKPOINT = 500     # Bonus points for reaching a checkpoint
