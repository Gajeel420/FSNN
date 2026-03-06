"""Ending cutscene renderer for the 6 different endings."""

import os
import pygame
from src.game import State
from src.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, IMAGES_DIR,
    WHITE, GRAY, RED, GREEN, YELLOW, PURPLE, CYAN,
    ENDING_A, ENDING_B, ENDING_C, ENDING_D, ENDING_E, ENDING_F,
)


ENDING_DATA = {
    ENDING_A: {
        "title": "The Good Employee",
        "color": (80, 120, 80),
        "lines": [
            "You survived all five nights.",
            "The museum manager congratulates you warmly.",
            "\"Excellent work! You're promoted to day shift.\"",
            "",
            "The technicians \"fix\" the animatronics.",
            "The museum reopens to cheering crowds.",
            "",
            "Everything is fine now.",
            "",
            "...isn't it?",
        ],
        "post_credits": "In the dark storage room, ten eyes glow red.",
    },
    ENDING_B: {
        "title": "The Whistleblower",
        "color": (80, 80, 60),
        "lines": [
            "You survived, but you couldn't stay silent.",
            "",
            "The evidence was leaked to every news outlet.",
            "\"HAUNTED MUSEUM SHUT DOWN\" - headlines everywhere.",
            "",
            "The animatronics were shipped to a warehouse.",
            "The museum's doors were sealed.",
            "",
            "Case closed.",
        ],
        "post_credits": "In a distant warehouse, the lights flicker on.",
    },
    ENDING_C: {
        "title": "The Liberator",
        "color": (100, 80, 160),
        "lines": [
            "You used the power-up items to break the curse.",
            "",
            "One by one, the animatronics stopped moving.",
            "Their eyes dimmed from angry red to peaceful blue.",
            "",
            "On every camera feed, a single message appeared:",
            "",
            "        T H A N K   Y O U",
            "",
            "The spirits of the Nintendo heroes were finally free.",
            "Their silhouettes rose upward, fading into light.",
            "",
            "You saved them.",
        ],
        "post_credits": None,
        "true_ending": True,
    },
    ENDING_D: {
        "title": "Power Out",
        "color": (10, 10, 20),
        "lines": [
            "The power died on your final night.",
            "",
            "You sat in darkness, waiting for the end.",
            "But it never came.",
            "",
            "The animatronics surrounded your office.",
            "They didn't attack.",
            "",
            "Shadow Mario placed a golden star on your desk.",
            "Then they all walked away.",
            "",
            "\"Some things are better left in the dark.\"",
        ],
        "post_credits": None,
    },
    ENDING_E: {
        "title": "The Collector",
        "color": (60, 180, 60),
        "lines": [
            "You found every hidden item in the museum.",
            "",
            "After the credits, the monitor flickered back on.",
            "A new item appeared: a \"Game Over\" screen.",
            "",
            "You clicked it.",
            "",
            "The security camera turned to face you.",
            "But the face on the screen... was not human.",
            "",
            "You were the animatronic.",
            "The museum was a simulation.",
            "There was never any escape.",
            "",
            "  G A M E   O V E R   ?",
        ],
        "post_credits": None,
        "glitch_effect": True,
    },
    ENDING_F: {
        "title": "Game Over",
        "color": (120, 0, 0),
        "lines": [
            "You didn't survive the night.",
            "",
            "The museum remains open.",
            "They'll find a replacement by morning.",
            "",
            "They always do.",
        ],
        "post_credits": None,
    },
}


class EndingState(State):
    def __init__(self, game, ending_id):
        super().__init__(game)
        self.ending_id = ending_id
        self.data = ENDING_DATA.get(ending_id, ENDING_DATA[ENDING_F])
        self._font_title = None
        self._font_text = None
        self._font_small = None
        self._timer = 0
        self._lines_shown = 0
        self._phase = "main"  # main, post_credits, done
        self._bg_image = None

    @property
    def font_title(self):
        if self._font_title is None:
            self._font_title = pygame.font.SysFont("monospace", 36, bold=True)
        return self._font_title

    @property
    def font_text(self):
        if self._font_text is None:
            self._font_text = pygame.font.SysFont("monospace", 20)
        return self._font_text

    @property
    def font_small(self):
        if self._font_small is None:
            self._font_small = pygame.font.SysFont("monospace", 16)
        return self._font_small

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                    if self._phase == "main":
                        if self._lines_shown < len(self.data["lines"]):
                            self._lines_shown = len(self.data["lines"])
                        elif self.data.get("post_credits"):
                            self._phase = "post_credits"
                            self._timer = 0
                        else:
                            self._phase = "done"
                    elif self._phase == "post_credits":
                        self._phase = "done"
                    elif self._phase == "done":
                        self._return_to_menu()
                elif event.key == pygame.K_ESCAPE:
                    self._return_to_menu()

    def _return_to_menu(self):
        from src.states.menu_state import MenuState
        self.game.change_state(MenuState(self.game, max_night_unlocked=5))

    def update(self, dt):
        self._timer += dt
        if self._phase == "main":
            # Reveal one line every 1.5 seconds
            target = min(int(self._timer / 1.5) + 1, len(self.data["lines"]))
            self._lines_shown = max(self._lines_shown, target)

    def render(self, surface):
        r, g, b = self.data["color"]
        surface.fill((r // 4, g // 4, b // 4))

        if self._phase == "main":
            self._render_main(surface)
        elif self._phase == "post_credits":
            self._render_post_credits(surface)
        elif self._phase == "done":
            self._render_done(surface)

    def _render_main(self, surface):
        # Title
        is_true = self.data.get("true_ending", False)
        title_color = CYAN if is_true else YELLOW
        title = self.font_title.render(self.data["title"], True, title_color)
        surface.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 40))

        if is_true:
            badge = self.font_small.render("-- TRUE ENDING --", True, CYAN)
            surface.blit(badge, (SCREEN_WIDTH // 2 - badge.get_width() // 2, 85))

        # Story text
        y = 130
        for i in range(min(self._lines_shown, len(self.data["lines"]))):
            line = self.data["lines"][i]
            if line:
                text = self.font_text.render(line, True, WHITE)
                surface.blit(text, (80, y))
            y += 35

        # Glitch effect for Ending E
        if self.data.get("glitch_effect") and self._timer > 2:
            import random
            if random.random() < 0.1:
                gx = random.randint(0, SCREEN_WIDTH - 200)
                gy = random.randint(0, SCREEN_HEIGHT - 20)
                strip = surface.subsurface((gx, gy, 200, 20)).copy()
                surface.blit(strip, (gx + random.randint(-10, 10), gy))

        # Continue prompt
        if self._lines_shown >= len(self.data["lines"]):
            prompt = self.font_small.render("Press ENTER to continue...", True, GRAY)
            surface.blit(prompt, (SCREEN_WIDTH // 2 - prompt.get_width() // 2, SCREEN_HEIGHT - 50))

    def _render_post_credits(self, surface):
        surface.fill((5, 5, 5))
        if self._timer > 1.0:
            text = self.font_text.render(self.data["post_credits"], True, RED)
            surface.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, SCREEN_HEIGHT // 2))

    def _render_done(self, surface):
        surface.fill((0, 0, 0))
        text = self.font_title.render("THE END", True, WHITE)
        surface.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, SCREEN_HEIGHT // 2 - 30))
        prompt = self.font_small.render("Press ENTER to return to menu", True, GRAY)
        surface.blit(prompt, (SCREEN_WIDTH // 2 - prompt.get_width() // 2, SCREEN_HEIGHT // 2 + 30))
