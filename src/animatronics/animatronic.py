"""Base Animatronic class with movement timer, aggression, and path logic."""

import random
from src.settings import MOVEMENT_INTERVAL, MOVEMENT_MAX_ROLL
from src.map_data import ANIMATRONIC_START, ANIMATRONIC_PATHS, OFFICE_ENTRIES


class Animatronic:
    def __init__(self, anim_id, aggression=0):
        self.anim_id = anim_id
        self.aggression = aggression
        self.current_room = ANIMATRONIC_START[anim_id]
        self.path = list(ANIMATRONIC_PATHS[anim_id])
        self.move_timer = MOVEMENT_INTERVAL
        self.at_office = False
        self.office_entry = None  # which entry point (left_door, right_door, etc.)
        self.active = True
        self.speed_modifier = 1.0  # can be slowed by Frog Suit

    def reset(self):
        self.current_room = ANIMATRONIC_START[self.anim_id]
        self.move_timer = MOVEMENT_INTERVAL
        self.at_office = False
        self.office_entry = None

    def send_to_start(self):
        """Master Ball effect - send back to starting position."""
        self.current_room = ANIMATRONIC_START[self.anim_id]
        self.at_office = False
        self.office_entry = None
        self.move_timer = MOVEMENT_INTERVAL * 2  # extra delay after reset

    def update(self, dt, camera_system):
        if not self.active or self.at_office:
            return

        self.move_timer -= dt * self.speed_modifier
        if self.move_timer <= 0:
            self.move_timer = MOVEMENT_INTERVAL
            self._try_move(camera_system)

    def _try_move(self, camera_system):
        roll = random.randint(1, MOVEMENT_MAX_ROLL)
        if roll <= self.aggression:
            self._do_move(camera_system)

    def _do_move(self, camera_system):
        """Move to the next room in the path. Override for custom behavior."""
        # Find current position in path
        if self.current_room in self.path:
            idx = self.path.index(self.current_room)
            if idx < len(self.path) - 1:
                self._move_to(self.path[idx + 1], camera_system)
            else:
                # At end of path - try to enter office
                entry = OFFICE_ENTRIES.get(self.current_room)
                if entry:
                    self.at_office = True
                    self.office_entry = entry

    def _move_to(self, target_room, camera_system):
        old_room = camera_system.get_room(self.current_room)
        new_room = camera_system.get_room(target_room)
        if old_room:
            old_room.remove_animatronic(self.anim_id)
        if new_room:
            new_room.add_animatronic(self.anim_id)
        self.current_room = target_room

    def place_in_room(self, camera_system):
        """Place this animatronic in its current room on the camera system."""
        room = camera_system.get_room(self.current_room)
        if room:
            room.add_animatronic(self.anim_id)
