"""Shadow Mario - standard left-side door attacker."""

from src.animatronics.animatronic import Animatronic


class ShadowMario(Animatronic):
    def __init__(self, aggression=0):
        super().__init__("shadow_mario", aggression)
        # Shadow Mario: cam2 -> cam1 -> cam6 -> cam10 -> office (left door)
        self.help_shown = False  # for Night 3 "HELP US" event
