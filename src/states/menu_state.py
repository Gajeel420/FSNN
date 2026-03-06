"""Title screen / night select state."""

import os
import pygame
from src.game import State
from src.settings import SCREEN_WIDTH, SCREEN_HEIGHT, IMAGES_DIR, WHITE, GRAY, RED, YELLOW


class MenuState(State):
    def __init__(self, game, max_night_unlocked=1):
        super().__init__(game)
        self.max_night_unlocked = max_night_unlocked
        self.selected_night = 1
        self._font_title = None
        self._font_menu = None
        self._font_small = None
        self._bg = None
        self._bg_loaded = False
        self._blink_timer = 0

    @property
    def font_title(self):
        if self._font_title is None:
            self._font_title = pygame.font.SysFont("monospace", 48, bold=True)
        return self._font_title

    @property
    def font_menu(self):
        if self._font_menu is None:
            self._font_menu = pygame.font.SysFont("monospace", 28, bold=True)
        return self._font_menu

    @property
    def font_small(self):
        if self._font_small is None:
            self._font_small = pygame.font.SysFont("monospace", 18)
        return self._font_small

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    self.selected_night = max(1, self.selected_night - 1)
                elif event.key == pygame.K_DOWN:
                    self.selected_night = min(self.max_night_unlocked, self.selected_night + 1)
                elif event.key == pygame.K_RETURN:
                    self._start_night()
                elif event.key == pygame.K_ESCAPE:
                    self.game.running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self._start_night()

    def _start_night(self):
        from src.states.play_state import PlayState
        play = PlayState(self.game, self.selected_night)
        self.game.change_state(play)

    def update(self, dt):
        self._blink_timer += dt

    def render(self, surface):
        surface.fill((10, 5, 20))

        # Title
        title1 = self.font_title.render("FIVE NIGHTS", True, RED)
        title2 = self.font_title.render("AT NINTENDO'S", True, RED)
        surface.blit(title1, (SCREEN_WIDTH // 2 - title1.get_width() // 2, 80))
        surface.blit(title2, (SCREEN_WIDTH // 2 - title2.get_width() // 2, 140))

        # Subtitle
        sub = self.font_small.render("A Fan Game", True, GRAY)
        surface.blit(sub, (SCREEN_WIDTH // 2 - sub.get_width() // 2, 200))

        # Night selection
        y = 300
        for night in range(1, self.max_night_unlocked + 1):
            color = YELLOW if night == self.selected_night else WHITE
            prefix = "> " if night == self.selected_night else "  "
            text = self.font_menu.render(f"{prefix}Night {night}", True, color)
            surface.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, y))
            y += 45

        # Instructions
        if int(self._blink_timer * 2) % 2 == 0:
            instr = self.font_small.render("Press ENTER to start", True, GRAY)
            surface.blit(instr, (SCREEN_WIDTH // 2 - instr.get_width() // 2, SCREEN_HEIGHT - 80))

        esc = self.font_small.render("ESC to quit", True, GRAY)
        surface.blit(esc, (SCREEN_WIDTH // 2 - esc.get_width() // 2, SCREEN_HEIGHT - 50))
