"""Camera monitor UI - room switching, animatronic display, item hotspots."""

import os
import pygame
from src.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, IMAGES_DIR, WHITE, GRAY, RED, GREEN, YELLOW,
)
from src.camera.room import Room
from src.map_data import ROOMS, ITEM_HOTSPOTS
from src.ui.button import CameraButton


class CameraSystem:
    def __init__(self):
        self.rooms = {}
        self.active = False
        self.current_cam = "cam1"
        self.cam_buttons = []
        self._anim_sprites = {}
        self._font = None
        self._static_surface = None
        self._switching = False
        self._switch_timer = 0.0
        self._cam12_unlocked = False

        self._init_rooms()
        self._init_buttons()

    @property
    def font(self):
        if self._font is None:
            self._font = pygame.font.SysFont("monospace", 16, bold=True)
        return self._font

    def _init_rooms(self):
        for room_id, data in ROOMS.items():
            self.rooms[room_id] = Room(
                room_id=room_id,
                name=data["name"],
                description=data["description"],
                connections=data["connections"],
                hidden=data.get("hidden", False),
                leads_to_office=data.get("leads_to_office"),
            )

    def _init_buttons(self):
        # Camera selection buttons arranged in a grid at the bottom of the monitor
        cam_layout = [
            ("cam1", "CAM 1"), ("cam2", "CAM 2"), ("cam3", "CAM 3"),
            ("cam4", "CAM 4"), ("cam5", "CAM 5"), ("cam6", "CAM 6"),
            ("cam7", "CAM 7"), ("cam8", "CAM 8"), ("cam9", "CAM 9"),
            ("cam10", "CAM10"), ("cam11", "CAM11"),
        ]
        start_x = 192
        start_y = SCREEN_HEIGHT - 80
        btn_w, btn_h = 55, 30
        gap = 4

        for i, (cam_id, label) in enumerate(cam_layout):
            col = i % 6
            row = i // 6
            x = start_x + col * (btn_w + gap)
            y = start_y + row * (btn_h + gap)
            btn = CameraButton((x, y, btn_w, btn_h), cam_id, label)
            self.cam_buttons.append(btn)

    def unlock_cam12(self):
        if not self._cam12_unlocked:
            self._cam12_unlocked = True
            btn = CameraButton((192 + 5 * 59, SCREEN_HEIGHT - 80, 55, 30), "cam12", "CAM12")
            self.cam_buttons.append(btn)

    def toggle(self):
        self.active = not self.active
        if self.active:
            self._switching = True
            self._switch_timer = 0.3

    def get_room(self, room_id):
        return self.rooms.get(room_id)

    def handle_event(self, event):
        if not self.active:
            return None

        for btn in self.cam_buttons:
            if btn.handle_event(event):
                room = self.rooms.get(btn.cam_id)
                if room and (not room.hidden or self._cam12_unlocked):
                    self.current_cam = btn.cam_id
                    self._switching = True
                    self._switch_timer = 0.2
                    return ("cam_switch", btn.cam_id)

        # Check for item hotspot clicks
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Translate click position to camera view coords
            cam_rect = self._get_camera_view_rect()
            if cam_rect.collidepoint(event.pos):
                rel_x = event.pos[0] - cam_rect.x
                rel_y = event.pos[1] - cam_rect.y
                for item_id, hotspot in ITEM_HOTSPOTS.items():
                    if hotspot["room"] == self.current_cam:
                        hx, hy, hw, hh = hotspot["rect"]
                        if hx <= rel_x <= hx + hw and hy <= rel_y <= hy + hh:
                            return ("item_click", item_id)

        return None

    def _get_camera_view_rect(self):
        return pygame.Rect(192, 50, 640, 480)

    def update(self, dt):
        if self._switching:
            self._switch_timer -= dt
            if self._switch_timer <= 0:
                self._switching = False

    def render(self, surface):
        if not self.active:
            return

        # Dark overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))

        cam_rect = self._get_camera_view_rect()

        # Static effect while switching
        if self._switching:
            self._render_static(surface, cam_rect)
        else:
            # Render current room
            room = self.rooms.get(self.current_cam)
            if room and room.image:
                surface.blit(room.image, cam_rect.topleft)
            else:
                pygame.draw.rect(surface, (20, 20, 30), cam_rect)

            # Render animatronics in room
            if room:
                self._render_animatronics(surface, cam_rect, room)

            # Room label
            if room:
                label = self.font.render(f"{room.name} [{self.current_cam.upper()}]", True, WHITE)
                surface.blit(label, (cam_rect.x + 10, cam_rect.y + 10))

        # Camera frame border
        pygame.draw.rect(surface, GREEN, cam_rect, 2)

        # Scanline effect
        for y in range(cam_rect.y, cam_rect.bottom, 4):
            pygame.draw.line(surface, (0, 20, 0, 30), (cam_rect.x, y), (cam_rect.right, y))

        # Camera buttons
        for btn in self.cam_buttons:
            room = self.rooms.get(btn.cam_id)
            if room and room.hidden and not self._cam12_unlocked:
                continue
            btn.selected = (btn.cam_id == self.current_cam)
            btn.render(surface)

        # Title
        title = self.font.render("SECURITY CAMERAS", True, GREEN)
        surface.blit(title, (cam_rect.x + 10, cam_rect.y - 30))

    def _render_static(self, surface, rect):
        import random
        for y in range(rect.y, rect.bottom, 2):
            for x in range(rect.x, rect.right, 4):
                v = random.randint(0, 60)
                pygame.draw.rect(surface, (v, v, v), (x, y, 4, 2))

    def _render_animatronics(self, surface, cam_rect, room):
        x_offset = 0
        for anim_id in room.animatronics_present:
            sprite = self._load_anim_sprite(anim_id)
            if sprite:
                ax = cam_rect.x + 256 + x_offset
                ay = cam_rect.y + 176
                surface.blit(sprite, (ax, ay))
                x_offset += 140

    def _load_anim_sprite(self, anim_id):
        if anim_id not in self._anim_sprites:
            path = os.path.join(IMAGES_DIR, "animatronics", f"{anim_id}.png")
            if os.path.exists(path):
                img = pygame.image.load(path).convert_alpha()
                self._anim_sprites[anim_id] = pygame.transform.scale(img, (128, 128))
            else:
                self._anim_sprites[anim_id] = None
        return self._anim_sprites[anim_id]
