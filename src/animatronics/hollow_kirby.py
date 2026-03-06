"""Hollow Kirby - erratic teleporter. Watching on camera resets movement timer."""

import random
from src.animatronics.animatronic import Animatronic
from src.settings import MOVEMENT_INTERVAL
from src.map_data import ROOMS, OFFICE_ENTRIES


class HollowKirby(Animatronic):
    def __init__(self, aggression=0):
        super().__init__("hollow_kirby", aggression)
        # Erratic movement - doesn't follow a fixed path
        self.watched = False  # set True when player views Kirby's current camera
        self.in_office_hallway = False  # True if approaching via hallway
        self.restricted_to_vents = False  # Star Rod effect

    def reset_watch_timer(self):
        """Called when player views the camera where Kirby is."""
        self.move_timer = MOVEMENT_INTERVAL * 1.5
        self.watched = True

    def _do_move(self, camera_system):
        """Erratic movement: teleport to a random connected room."""
        room_data = ROOMS.get(self.current_room)
        if not room_data:
            return

        connections = list(room_data["connections"])

        # If restricted to vents (Star Rod), only move toward vent entries
        if self.restricted_to_vents:
            # Filter to rooms that lead toward vents
            vent_path_rooms = {"cam1", "cam4", "cam5", "cam8", "cam9", "cam7"}
            connections = [c for c in connections if c in vent_path_rooms] or connections

        if not connections:
            return

        # Check if any connection leads to office
        for conn in connections:
            entry = OFFICE_ENTRIES.get(conn)
            if entry and self.current_room == conn:
                # At an office entry room - try to enter
                if self.restricted_to_vents and entry in ("left_door", "right_door"):
                    continue  # Star Rod blocks hallway entry
                self.at_office = True
                self.office_entry = entry
                return

        # If at an entry room, chance to attack
        entry = OFFICE_ENTRIES.get(self.current_room)
        if entry:
            if self.restricted_to_vents and entry in ("left_door", "right_door"):
                pass  # Can't enter via hallways
            else:
                if random.random() < 0.4:
                    self.at_office = True
                    self.office_entry = entry
                    return

        # Pick a random connected room
        target = random.choice(connections)
        self._move_to(target, camera_system)
