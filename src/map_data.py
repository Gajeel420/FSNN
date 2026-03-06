"""Room definitions, connections graph, and item hotspot locations."""

# Room metadata
ROOMS = {
    "cam1": {
        "name": "Main Hall",
        "description": "Central hub with large Nintendo statues",
        "connections": ["cam2", "cam3", "cam6", "cam7"],
    },
    "cam2": {
        "name": "Mario World Exhibit",
        "description": "Pipes, brick blocks, mushroom displays",
        "connections": ["cam1", "cam4"],
    },
    "cam3": {
        "name": "Hyrule Gallery",
        "description": "Master Sword replica, Triforce display",
        "connections": ["cam1", "cam5"],
    },
    "cam4": {
        "name": "DK Jungle Zone",
        "description": "Barrel displays, vine decorations",
        "connections": ["cam2", "cam8"],
    },
    "cam5": {
        "name": "Pokemon Corner",
        "description": "Pokeball displays, tall grass diorama",
        "connections": ["cam3", "cam9"],
    },
    "cam6": {
        "name": "Central Corridor",
        "description": "Long hallway connecting to office halls",
        "connections": ["cam1", "cam10", "cam11"],
    },
    "cam7": {
        "name": "Kirby's Dream Stage",
        "description": "Pastel stage, star props",
        "connections": ["cam1"],
    },
    "cam8": {
        "name": "Left Vent",
        "description": "Narrow vent shaft",
        "connections": ["cam4"],
        "leads_to_office": "left_vent",
    },
    "cam9": {
        "name": "Right Vent",
        "description": "Narrow vent shaft",
        "connections": ["cam5"],
        "leads_to_office": "right_vent",
    },
    "cam10": {
        "name": "Left Hallway",
        "description": "Final approach to left door",
        "connections": ["cam6"],
        "leads_to_office": "left_door",
    },
    "cam11": {
        "name": "Right Hallway",
        "description": "Final approach to right door",
        "connections": ["cam6"],
        "leads_to_office": "right_door",
    },
    "cam12": {
        "name": "Backstage Storage",
        "description": "Hidden room with deactivated animatronics",
        "connections": ["cam6"],
        "hidden": True,
    },
}

# Animatronic starting positions
ANIMATRONIC_START = {
    "shadow_mario": "cam2",
    "dead_hand_link": "cam3",
    "glitch_pikachu": "cam5",
    "void_kong": "cam4",
    "hollow_kirby": "cam7",
}

# Animatronic preferred paths (ordered list of rooms to traverse)
ANIMATRONIC_PATHS = {
    "shadow_mario": ["cam2", "cam1", "cam6", "cam10"],    # -> left door
    "dead_hand_link": ["cam3", "cam1", "cam6", "cam11"],  # -> right door
    "glitch_pikachu": ["cam5", "cam9"],                    # -> right vent
    "void_kong": ["cam4", "cam8"],                         # -> left vent
    "hollow_kirby": ["cam7", "cam1"],                      # then erratic
}

# Office entry points - which room leads to which office entrance
OFFICE_ENTRIES = {
    "cam10": "left_door",
    "cam11": "right_door",
    "cam8": "left_vent",
    "cam9": "right_vent",
}

# Item hotspot definitions (clickable areas on camera feeds)
# rect = (x, y, width, height) relative to the camera view area
ITEM_HOTSPOTS = {
    "tanooki_suit": {
        "room": "cam2",
        "rect": (20, 20, 80, 80),       # ? Block in top-left
        "time_window": (2, 3),           # 2AM-3AM
        "condition": None,               # no special condition
    },
    "frog_suit": {
        "room": "cam2",
        "rect": (540, 200, 80, 120),    # Green pipe on right
        "time_window": (3, 4),           # 3AM-4AM
        "condition": "mario_not_present", # Shadow Mario must NOT be in room
    },
    "master_ball": {
        "room": "cam5",
        "rect": (280, 150, 80, 80),     # Glowing Pokeball display
        "time_window": None,             # any time
        "condition": "pikachu_present",  # Glitch Pikachu must be visible
    },
    "star_rod": {
        "room": "cam7",
        "rect": (300, 100, 60, 100),    # Star wand prop
        "time_window": None,             # any time
        "condition": "kirby_not_present", # Hollow Kirby must NOT be in room
        "min_night": 3,                  # Night 3 or later
    },
    "golden_banana": {
        "room": "cam4",
        "rect": (500, 350, 80, 80),     # Golden barrel in back corner
        "time_window": None,             # any time
        "condition": "low_power",        # Power must be below 30%
    },
}

# Decision event definitions
DECISION_EVENTS = {
    "night1_phone": {
        "night": 1,
        "trigger_hour": 1,  # 1AM
        "prompt": "The voice asks: Do you trust this place?",
        "choices": {
            "Yes": {"trust": 1},
            "No": {"rebel": 1},
        },
    },
    "night2_backstage": {
        "night": 2,
        "trigger_hour": 3,  # 3AM
        "trigger_type": "camera_click",  # triggered by clicking in cam6
        "prompt": "A hidden door flickers in the corridor. Investigate?",
        "choices": {
            "Investigate": {"rebel": 1, "unlock_cam12": True},
            "Ignore": {"trust": 1},
        },
    },
    "night3_plea": {
        "night": 3,
        "trigger_type": "mario_at_door",
        "prompt": "Shadow Mario's eyes read: 'HELP US'. Keep the door open?",
        "choices": {
            "Keep Open (risky)": {"rebel": 2},
            "Close Door": {"trust": 1},
        },
    },
    "night4_override": {
        "night": 4,
        "trigger_hour": 4,  # 4AM
        "prompt": "SYSTEM OVERRIDE - RESET ALL ANIMATRONICS?",
        "choices": {
            "Press Override": {"trust": 2, "boost_night5": True},
            "Ignore": {"rebel": 1},
        },
    },
    "night5_final": {
        "night": 5,
        "trigger_hour": 5.5,  # 5:30AM
        "condition": "items_ge_3",
        "prompt": "USE ITEMS TO FREE THEM?",
        "choices": {
            "Free Them": {"liberation": True},
            "No": {},
        },
    },
}
