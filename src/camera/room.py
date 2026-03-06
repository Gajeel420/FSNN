"""Room class for camera system."""

import os
import pygame
from src.settings import IMAGES_DIR


class Room:
    def __init__(self, room_id, name, description, connections, hidden=False, leads_to_office=None):
        self.room_id = room_id
        self.name = name
        self.description = description
        self.connections = connections
        self.hidden = hidden
        self.leads_to_office = leads_to_office
        self.animatronics_present = []
        self._image = None
        self._image_loaded = False

    @property
    def image(self):
        if not self._image_loaded:
            path = os.path.join(IMAGES_DIR, "rooms", f"{self.room_id}.png")
            if os.path.exists(path):
                self._image = pygame.image.load(path).convert()
            self._image_loaded = True
        return self._image

    def has_animatronic(self, anim_id):
        return anim_id in self.animatronics_present

    def add_animatronic(self, anim_id):
        if anim_id not in self.animatronics_present:
            self.animatronics_present.append(anim_id)

    def remove_animatronic(self, anim_id):
        if anim_id in self.animatronics_present:
            self.animatronics_present.remove(anim_id)
