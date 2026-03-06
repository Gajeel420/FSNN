import os

# Display
SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 768
FPS = 60
TITLE = "Five Nights at Nintendo's"

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
IMAGES_DIR = os.path.join(ASSETS_DIR, "images")
SOUNDS_DIR = os.path.join(ASSETS_DIR, "sounds")

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
DARK_GRAY = (30, 30, 30)
GRAY = (80, 80, 80)
LIGHT_GRAY = (160, 160, 160)
RED = (200, 30, 30)
GREEN = (30, 200, 30)
BLUE = (30, 30, 200)
YELLOW = (200, 200, 30)
PURPLE = (150, 30, 200)
ORANGE = (200, 120, 30)
CYAN = (30, 200, 200)
PINK = (255, 150, 200)

# Night settings
NIGHT_DURATION = 360.0  # seconds (6 real minutes = 6 in-game hours)
HOUR_DURATION = NIGHT_DURATION / 6  # 60 seconds per in-game hour
TOTAL_NIGHTS = 5

# Power settings
POWER_MAX = 100.0
POWER_PASSIVE_DRAIN = 0.05  # per second
POWER_DOOR_DRAIN = 0.08  # per second per closed door
POWER_VENT_DRAIN = 0.06  # per second per sealed vent
POWER_LIGHT_DRAIN = 0.10  # per second per active light
POWER_CAMERA_DRAIN = 0.07  # per second while camera is up
POWER_TANOOKI_COST = 10.0  # flat cost to use tanooki suit

# Animatronic aggression per night (base values, index = night-1)
AGGRESSION_PER_NIGHT = {
    "shadow_mario":    [2, 4, 6, 8, 12],
    "dead_hand_link":  [1, 3, 5, 8, 13],
    "glitch_pikachu":  [0, 2, 5, 7, 11],
    "void_kong":       [0, 1, 3, 6, 10],
    "hollow_kirby":    [1, 3, 4, 7, 12],
}

# Animatronic movement interval (seconds between movement opportunities)
MOVEMENT_INTERVAL = 5.0
MOVEMENT_MAX_ROLL = 20  # roll 1-20, move if roll <= aggression

# Item definitions
ITEM_TANOOKI_SUIT = "tanooki_suit"
ITEM_FROG_SUIT = "frog_suit"
ITEM_MASTER_BALL = "master_ball"
ITEM_STAR_ROD = "star_rod"
ITEM_GOLDEN_BANANA = "golden_banana"

TANOOKI_DURATION = 5.0  # seconds of invisibility
FROG_SUIT_SLOW_FACTOR = 0.5  # vent crawlers move at 50% speed
GOLDEN_BANANA_RESTORE = 25.0  # power restored
GOLDEN_BANANA_DRAIN_REDUCTION = 0.15  # 15% reduction

# Endings
ENDING_A = "good_employee"
ENDING_B = "whistleblower"
ENDING_C = "liberator"
ENDING_D = "power_out"
ENDING_E = "collector"
ENDING_F = "game_over"

# Camera room IDs
ROOM_IDS = [
    "cam1", "cam2", "cam3", "cam4", "cam5",
    "cam6", "cam7", "cam8", "cam9", "cam10", "cam11", "cam12"
]

# Office UI layout
OFFICE_DOOR_LEFT_RECT = (0, 200, 80, 300)
OFFICE_DOOR_RIGHT_RECT = (944, 200, 80, 300)
OFFICE_VENT_LEFT_RECT = (80, 600, 120, 60)
OFFICE_VENT_RIGHT_RECT = (824, 600, 120, 60)
OFFICE_LIGHT_LEFT_RECT = (0, 500, 80, 80)
OFFICE_LIGHT_RIGHT_RECT = (944, 500, 80, 80)
CAMERA_TOGGLE_RECT = (412, 700, 200, 50)
