"""Dead Hand Link - right-side door attacker, slightly faster than Shadow Mario."""

from src.animatronics.animatronic import Animatronic
from src.settings import MOVEMENT_INTERVAL


class DeadHandLink(Animatronic):
    def __init__(self, aggression=0):
        super().__init__("dead_hand_link", aggression)
        # cam3 -> cam1 -> cam6 -> cam11 -> office (right door)
        self.move_timer = MOVEMENT_INTERVAL * 0.9  # slightly faster base timer
