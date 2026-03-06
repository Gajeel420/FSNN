"""Sound loading and playback manager."""

import os
import pygame
from src.settings import SOUNDS_DIR


class AudioManager:
    def __init__(self):
        self._sounds = {}
        self._music_playing = False

    def load_sound(self, name):
        if name not in self._sounds:
            path = os.path.join(SOUNDS_DIR, name)
            if os.path.exists(path):
                self._sounds[name] = pygame.mixer.Sound(path)
            else:
                self._sounds[name] = None
        return self._sounds.get(name)

    def play(self, name, loops=0, volume=1.0):
        sound = self.load_sound(name)
        if sound:
            sound.set_volume(volume)
            sound.play(loops=loops)

    def stop(self, name):
        sound = self._sounds.get(name)
        if sound:
            sound.stop()

    def stop_all(self):
        pygame.mixer.stop()

    def play_ambience(self):
        self.play("ambience.wav", loops=-1, volume=0.3)

    def play_jumpscare(self):
        self.stop_all()
        self.play("jumpscare.wav", volume=1.0)

    def play_item_found(self):
        self.play("item_found.wav", volume=0.8)

    def play_decision_chime(self):
        self.play("decision_chime.wav", volume=0.7)
