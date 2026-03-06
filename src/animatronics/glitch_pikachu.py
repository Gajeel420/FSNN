"""Glitch Pikachu - fast right vent crawler with electric audio cue."""

from src.animatronics.animatronic import Animatronic
from src.settings import MOVEMENT_INTERVAL


class GlitchPikachu(Animatronic):
    def __init__(self, aggression=0):
        super().__init__("glitch_pikachu", aggression)
        # cam5 -> cam9 -> office (right vent)
        self.is_vent_crawler = True
        self.move_timer = MOVEMENT_INTERVAL * 0.7  # fast
