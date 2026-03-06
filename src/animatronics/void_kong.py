"""Void Kong - slow but deadly left vent crawler."""

from src.animatronics.animatronic import Animatronic
from src.settings import MOVEMENT_INTERVAL


class VoidKong(Animatronic):
    def __init__(self, aggression=0):
        super().__init__("void_kong", aggression)
        # cam4 -> cam8 -> office (left vent)
        self.is_vent_crawler = True
        self.move_timer = MOVEMENT_INTERVAL * 1.5  # slow
