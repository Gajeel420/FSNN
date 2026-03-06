#!/usr/bin/env python3
"""Generate placeholder images and sounds for Five Nights at Nintendo's."""

import os
import sys
import wave

# Use pygame for fast image generation
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
pygame.init()
# Need a display surface even with dummy driver
pygame.display.set_mode((1, 1))

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")


def create_image(filepath, width, height, color, text=""):
    """Create a placeholder PNG using pygame."""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    surf = pygame.Surface((width, height))
    surf.fill(color)

    # Darker band in center
    if text:
        r, g, b = color
        dark = (max(0, r - 40), max(0, g - 40), max(0, b - 40))
        band_h = height // 3
        pygame.draw.rect(surf, dark, (0, height // 3, width, band_h))

        # Render text label
        font_size = min(36, width // max(len(text), 1))
        font = pygame.font.SysFont("monospace", max(12, font_size), bold=True)
        text_surf = font.render(text, True, (200, 200, 200))
        tx = (width - text_surf.get_width()) // 2
        ty = (height - text_surf.get_height()) // 2
        surf.blit(text_surf, (tx, ty))

    pygame.image.save(surf, filepath)


def create_silent_wav(filepath, duration=0.5, sample_rate=22050):
    """Create a short silent WAV file."""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    n_frames = int(sample_rate * duration)
    with wave.open(filepath, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(b"\x00\x00" * n_frames)


def main():
    img_dir = os.path.join(ASSETS_DIR, "images")
    snd_dir = os.path.join(ASSETS_DIR, "sounds")

    # Room backgrounds (640x480 each)
    room_colors = {
        "office": (40, 40, 60),
        "cam1": (50, 50, 70),
        "cam2": (120, 40, 40),
        "cam3": (40, 100, 40),
        "cam4": (80, 60, 20),
        "cam5": (100, 100, 30),
        "cam6": (60, 60, 60),
        "cam7": (150, 100, 150),
        "cam8": (50, 50, 50),
        "cam9": (50, 50, 50),
        "cam10": (45, 45, 55),
        "cam11": (45, 45, 55),
        "cam12": (30, 30, 30),
    }
    print("Generating room backgrounds...")
    for room_id, color in room_colors.items():
        name = {
            "office": "SECURITY OFFICE", "cam1": "MAIN HALL",
            "cam2": "MARIO WORLD", "cam3": "HYRULE GALLERY",
            "cam4": "DK JUNGLE", "cam5": "POKEMON CORNER",
            "cam6": "CORRIDOR", "cam7": "KIRBY STAGE",
            "cam8": "LEFT VENT", "cam9": "RIGHT VENT",
            "cam10": "LEFT HALL", "cam11": "RIGHT HALL",
            "cam12": "BACKSTAGE",
        }.get(room_id, room_id)
        path = os.path.join(img_dir, "rooms", f"{room_id}.png")
        create_image(path, 640, 480, color, name)
        print(f"  {room_id}.png")

    # Animatronic sprites (128x128)
    anim_colors = {
        "shadow_mario": ((80, 0, 0), "SHADOW MARIO"),
        "dead_hand_link": ((0, 80, 0), "DEAD HAND LINK"),
        "glitch_pikachu": ((180, 180, 0), "GLITCH PIKACHU"),
        "void_kong": ((100, 60, 20), "VOID KONG"),
        "hollow_kirby": ((180, 100, 180), "HOLLOW KIRBY"),
    }
    print("Generating animatronic sprites...")
    for name, (color, label) in anim_colors.items():
        path = os.path.join(img_dir, "animatronics", f"{name}.png")
        create_image(path, 128, 128, color, label)
        print(f"  {name}.png")

    # Item sprites (64x64)
    item_colors = {
        "tanooki_suit": ((139, 90, 43), "TANOOKI"),
        "frog_suit": ((34, 139, 34), "FROG"),
        "master_ball": ((128, 0, 128), "M.BALL"),
        "star_rod": ((200, 180, 0), "STAR"),
        "golden_banana": ((200, 180, 0), "BANANA"),
    }
    print("Generating item sprites...")
    for name, (color, label) in item_colors.items():
        path = os.path.join(img_dir, "items", f"{name}.png")
        create_image(path, 64, 64, color, label)
        print(f"  {name}.png")

    # UI images
    print("Generating UI images...")
    create_image(os.path.join(img_dir, "ui", "camera_frame.png"), 640, 480, (20, 30, 20), "CAMERA")
    create_image(os.path.join(img_dir, "ui", "static.png"), 640, 480, (40, 40, 40), "STATIC")
    create_image(os.path.join(img_dir, "ui", "button_door.png"), 80, 40, (100, 30, 30), "DOOR")
    create_image(os.path.join(img_dir, "ui", "button_vent.png"), 80, 40, (30, 30, 100), "VENT")
    create_image(os.path.join(img_dir, "ui", "button_light.png"), 80, 40, (150, 150, 30), "LIGHT")

    # Screen images
    print("Generating screen images...")
    create_image(os.path.join(img_dir, "screens", "title.png"), 1024, 768, (10, 5, 20), "FIVE NIGHTS AT NINTENDO'S")
    create_image(os.path.join(img_dir, "screens", "game_over.png"), 1024, 768, (80, 0, 0), "GAME OVER")
    create_image(os.path.join(img_dir, "screens", "night_complete.png"), 1024, 768, (0, 40, 80), "6 AM")
    create_image(os.path.join(img_dir, "screens", "jumpscare.png"), 1024, 768, (150, 0, 0), "!")

    # Ending screens
    print("Generating ending screens...")
    endings = {
        "ending_a": ((80, 120, 80), "THE GOOD EMPLOYEE"),
        "ending_b": ((80, 80, 60), "THE WHISTLEBLOWER"),
        "ending_c": ((100, 80, 160), "THE LIBERATOR"),
        "ending_d": ((10, 10, 20), "POWER OUT"),
        "ending_e": ((60, 180, 60), "THE COLLECTOR"),
        "ending_f": ((120, 0, 0), "GAME OVER"),
    }
    for name, (color, label) in endings.items():
        path = os.path.join(img_dir, "endings", f"{name}.png")
        create_image(path, 1024, 768, color, label)
        print(f"  {name}.png")

    # Sound placeholders
    print("Generating sound placeholders...")
    sounds = [
        "ambience.wav", "door_close.wav", "door_open.wav",
        "camera_switch.wav", "camera_up.wav", "camera_down.wav",
        "jumpscare.wav", "power_out.wav", "item_found.wav",
        "decision_chime.wav", "night_complete.wav", "phone_ring.wav",
        "electric_buzz.wav", "heavy_footstep.wav", "light_on.wav",
        "vent_close.wav", "vent_open.wav", "static_noise.wav",
        "tanooki_activate.wav", "master_ball_use.wav",
        "clock_chime.wav", "heartbeat.wav",
    ]
    for sound in sounds:
        path = os.path.join(snd_dir, sound)
        create_silent_wav(path)
        print(f"  {sound}")

    print(f"\nDone! All placeholder assets generated in {ASSETS_DIR}")
    pygame.quit()


if __name__ == "__main__":
    main()
