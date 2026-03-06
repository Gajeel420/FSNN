"""Game over and night complete screens."""

import os
import pygame
from src.game import State
from src.settings import SCREEN_WIDTH, SCREEN_HEIGHT, IMAGES_DIR, WHITE, GRAY, RED, GREEN, YELLOW


class GameOverState(State):
    def __init__(self, game, night_num, survived=False):
        super().__init__(game)
        self.night_num = night_num
        self.survived = survived
        self._font_large = None
        self._font_medium = None
        self._font_small = None
        self._timer = 0

    @property
    def font_large(self):
        if self._font_large is None:
            self._font_large = pygame.font.SysFont("monospace", 48, bold=True)
        return self._font_large

    @property
    def font_medium(self):
        if self._font_medium is None:
            self._font_medium = pygame.font.SysFont("monospace", 28, bold=True)
        return self._font_medium

    @property
    def font_small(self):
        if self._font_small is None:
            self._font_small = pygame.font.SysFont("monospace", 18)
        return self._font_small

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    if self.survived:
                        self._next_night()
                    else:
                        self._retry()
                elif event.key == pygame.K_ESCAPE:
                    self._to_menu()

    def _next_night(self):
        if self.night_num >= 5:
            # Trigger ending evaluation - handled by play_state before getting here
            self._to_menu()
        else:
            from src.states.play_state import PlayState
            play = PlayState(self.game, self.night_num + 1)
            self.game.change_state(play)

    def _retry(self):
        from src.states.play_state import PlayState
        play = PlayState(self.game, self.night_num)
        self.game.change_state(play)

    def _to_menu(self):
        from src.states.menu_state import MenuState
        menu = MenuState(self.game, max_night_unlocked=min(5, self.night_num + (1 if self.survived else 0)))
        self.game.change_state(menu)

    def update(self, dt):
        self._timer += dt

    def render(self, surface):
        if self.survived:
            surface.fill((0, 20, 50))
            title = self.font_large.render(f"6 AM", True, GREEN)
            subtitle = self.font_medium.render(f"Night {self.night_num} Complete!", True, WHITE)
            if self.night_num < 5:
                action = self.font_small.render("Press ENTER for next night", True, GRAY)
            else:
                action = self.font_small.render("Press ENTER to continue", True, GRAY)
        else:
            surface.fill((50, 0, 0))
            title = self.font_large.render("GAME OVER", True, RED)
            subtitle = self.font_medium.render("YOU DIDN'T SURVIVE", True, WHITE)
            action = self.font_small.render("Press ENTER to retry | ESC for menu", True, GRAY)

        surface.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 250))
        surface.blit(subtitle, (SCREEN_WIDTH // 2 - subtitle.get_width() // 2, 320))

        if self._timer > 1.0:
            surface.blit(action, (SCREEN_WIDTH // 2 - action.get_width() // 2, 450))
