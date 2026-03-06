"""Office rendering - doors, lights, vents, camera toggle button."""

import os
import pygame
from src.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, IMAGES_DIR, WHITE, GRAY, RED, GREEN, YELLOW, BLACK,
    OFFICE_DOOR_LEFT_RECT, OFFICE_DOOR_RIGHT_RECT,
    OFFICE_VENT_LEFT_RECT, OFFICE_VENT_RIGHT_RECT,
    OFFICE_LIGHT_LEFT_RECT, OFFICE_LIGHT_RIGHT_RECT,
    CAMERA_TOGGLE_RECT,
)
from src.ui.button import Button


class OfficeView:
    def __init__(self):
        self.left_door_closed = False
        self.right_door_closed = False
        self.left_vent_sealed = False
        self.right_vent_sealed = False
        self.left_light_on = False
        self.right_light_on = False

        # Animatronic presence flags (set by play_state)
        self.left_door_animatronic = None
        self.right_door_animatronic = None
        self.left_vent_animatronic = None
        self.right_vent_animatronic = None

        self._bg_image = None
        self._bg_loaded = False
        self._font = None
        self._anim_sprites = {}

        # Buttons
        self.btn_left_door = Button(OFFICE_DOOR_LEFT_RECT, "L DOOR", color_off=GRAY, color_on=RED)
        self.btn_right_door = Button(OFFICE_DOOR_RIGHT_RECT, "R DOOR", color_off=GRAY, color_on=RED)
        self.btn_left_vent = Button(OFFICE_VENT_LEFT_RECT, "L VENT", color_off=GRAY, color_on=(30, 30, 150))
        self.btn_right_vent = Button(OFFICE_VENT_RIGHT_RECT, "R VENT", color_off=GRAY, color_on=(30, 30, 150))
        self.btn_left_light = Button(OFFICE_LIGHT_LEFT_RECT, "L LIGHT", color_off=GRAY, color_on=YELLOW)
        self.btn_right_light = Button(OFFICE_LIGHT_RIGHT_RECT, "R LIGHT", color_off=GRAY, color_on=YELLOW)
        self.btn_camera = Button(CAMERA_TOGGLE_RECT, "CAMERAS", color_off=(40, 80, 40), color_on=GREEN)

        self.all_buttons = [
            self.btn_left_door, self.btn_right_door,
            self.btn_left_vent, self.btn_right_vent,
            self.btn_left_light, self.btn_right_light,
            self.btn_camera,
        ]

    @property
    def font(self):
        if self._font is None:
            self._font = pygame.font.SysFont("monospace", 16, bold=True)
        return self._font

    @property
    def bg_image(self):
        if not self._bg_loaded:
            path = os.path.join(IMAGES_DIR, "rooms", "office.png")
            if os.path.exists(path):
                self._bg_image = pygame.image.load(path).convert()
                self._bg_image = pygame.transform.scale(self._bg_image, (SCREEN_WIDTH, SCREEN_HEIGHT))
            self._bg_loaded = True
        return self._bg_image

    def handle_event(self, event):
        results = []
        for btn in self.all_buttons:
            if btn.handle_event(event):
                results.append(btn)

        # Sync button states
        self.left_door_closed = self.btn_left_door.active
        self.right_door_closed = self.btn_right_door.active
        self.left_vent_sealed = self.btn_left_vent.active
        self.right_vent_sealed = self.btn_right_vent.active
        self.left_light_on = self.btn_left_light.active
        self.right_light_on = self.btn_right_light.active

        return results

    @property
    def doors_closed_count(self):
        return int(self.left_door_closed) + int(self.right_door_closed)

    @property
    def vents_sealed_count(self):
        return int(self.left_vent_sealed) + int(self.right_vent_sealed)

    @property
    def lights_on_count(self):
        return int(self.left_light_on) + int(self.right_light_on)

    def is_entry_blocked(self, entry_type):
        if entry_type == "left_door":
            return self.left_door_closed
        elif entry_type == "right_door":
            return self.right_door_closed
        elif entry_type == "left_vent":
            return self.left_vent_sealed
        elif entry_type == "right_vent":
            return self.right_vent_sealed
        return False

    def power_out(self):
        """Called when power reaches 0 - all defenses fail."""
        self.left_door_closed = False
        self.right_door_closed = False
        self.left_vent_sealed = False
        self.right_vent_sealed = False
        self.left_light_on = False
        self.right_light_on = False
        for btn in self.all_buttons:
            btn.active = False

    def render(self, surface, power_is_out=False):
        # Background
        if self.bg_image:
            surface.blit(self.bg_image, (0, 0))
        else:
            surface.fill((30, 30, 50))

        if power_is_out:
            # Dark screen with flickering
            dark = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            dark.fill((0, 0, 0, 220))
            surface.blit(dark, (0, 0))
            warn = self.font.render("POWER OUT", True, RED)
            surface.blit(warn, (SCREEN_WIDTH // 2 - 50, SCREEN_HEIGHT // 2))
            return

        # Door indicators
        if self.left_door_closed:
            pygame.draw.rect(surface, (60, 20, 20), (0, 150, 90, 400))
        if self.right_door_closed:
            pygame.draw.rect(surface, (60, 20, 20), (SCREEN_WIDTH - 90, 150, 90, 400))

        # Light reveals
        if self.left_light_on and not self.left_door_closed:
            light_area = pygame.Surface((150, 400), pygame.SRCALPHA)
            light_area.fill((200, 200, 150, 60))
            surface.blit(light_area, (0, 150))
            if self.left_door_animatronic:
                self._render_door_animatronic(surface, self.left_door_animatronic, "left")

        if self.right_light_on and not self.right_door_closed:
            light_area = pygame.Surface((150, 400), pygame.SRCALPHA)
            light_area.fill((200, 200, 150, 60))
            surface.blit(light_area, (SCREEN_WIDTH - 150, 150))
            if self.right_door_animatronic:
                self._render_door_animatronic(surface, self.right_door_animatronic, "right")

        # Office label
        label = self.font.render("SECURITY OFFICE", True, WHITE)
        surface.blit(label, (SCREEN_WIDTH // 2 - label.get_width() // 2, 120))

        # Render buttons
        for btn in self.all_buttons:
            btn.render(surface)

    def _render_door_animatronic(self, surface, anim_id, side):
        sprite = self._load_anim_sprite(anim_id)
        if sprite:
            if side == "left":
                surface.blit(sprite, (10, 250))
            else:
                surface.blit(sprite, (SCREEN_WIDTH - 138, 250))

    def _load_anim_sprite(self, anim_id):
        if anim_id not in self._anim_sprites:
            path = os.path.join(IMAGES_DIR, "animatronics", f"{anim_id}.png")
            if os.path.exists(path):
                img = pygame.image.load(path).convert_alpha()
                self._anim_sprites[anim_id] = pygame.transform.scale(img, (128, 128))
            else:
                self._anim_sprites[anim_id] = None
        return self._anim_sprites[anim_id]
