"""HUD - Time display, power bar, night number, item icons, decision prompts."""

import os
import pygame
from src.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, GRAY, RED, GREEN, YELLOW,
    POWER_MAX, IMAGES_DIR,
)


class HUD:
    def __init__(self):
        self._font_large = None
        self._font_medium = None
        self._font_small = None
        self._item_icons = {}

    @property
    def font_large(self):
        if self._font_large is None:
            self._font_large = pygame.font.SysFont("monospace", 28, bold=True)
        return self._font_large

    @property
    def font_medium(self):
        if self._font_medium is None:
            self._font_medium = pygame.font.SysFont("monospace", 20, bold=True)
        return self._font_medium

    @property
    def font_small(self):
        if self._font_small is None:
            self._font_small = pygame.font.SysFont("monospace", 14)
        return self._font_small

    def get_time_string(self, elapsed, night_duration):
        hours_passed = (elapsed / night_duration) * 6
        hour = int(12 + hours_passed) % 12
        if hour == 0:
            hour = 12
        am_pm = "AM"
        return f"{hour} {am_pm}"

    def render(self, surface, night_num, elapsed, night_duration, power, items_found):
        # Night number (top-left)
        night_text = self.font_medium.render(f"Night {night_num}", True, WHITE)
        surface.blit(night_text, (10, 10))

        # Time (top-right)
        time_str = self.get_time_string(elapsed, night_duration)
        time_text = self.font_large.render(time_str, True, WHITE)
        surface.blit(time_text, (SCREEN_WIDTH - time_text.get_width() - 15, 10))

        # Power bar (bottom-left area)
        power_pct = max(0, power / POWER_MAX)
        bar_x, bar_y = 10, SCREEN_HEIGHT - 50
        bar_w, bar_h = 200, 20

        # Background
        pygame.draw.rect(surface, GRAY, (bar_x, bar_y, bar_w, bar_h))
        # Fill
        if power_pct > 0.5:
            bar_color = GREEN
        elif power_pct > 0.25:
            bar_color = YELLOW
        else:
            bar_color = RED
        pygame.draw.rect(surface, bar_color, (bar_x, bar_y, int(bar_w * power_pct), bar_h))
        # Border
        pygame.draw.rect(surface, WHITE, (bar_x, bar_y, bar_w, bar_h), 2)
        # Label
        pwr_text = self.font_small.render(f"Power: {int(power)}%", True, WHITE)
        surface.blit(pwr_text, (bar_x, bar_y - 18))

        # Item icons (bottom-left, below power bar)
        icon_x = 10
        icon_y = SCREEN_HEIGHT - 25
        for item_id in items_found:
            icon = self._load_item_icon(item_id)
            if icon:
                surface.blit(icon, (icon_x, icon_y))
                icon_x += 28

    def _load_item_icon(self, item_id):
        if item_id not in self._item_icons:
            path = os.path.join(IMAGES_DIR, "items", f"{item_id}.png")
            if os.path.exists(path):
                img = pygame.image.load(path).convert_alpha()
                self._item_icons[item_id] = pygame.transform.scale(img, (24, 24))
            else:
                self._item_icons[item_id] = None
        return self._item_icons[item_id]

    def render_decision_prompt(self, surface, prompt_text, choices, selected_index=None):
        """Render a decision prompt overlay in the center of the screen."""
        overlay = pygame.Surface((500, 250), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))

        # Prompt text
        prompt = self.font_medium.render(prompt_text, True, YELLOW)
        prompt_rect = prompt.get_rect(centerx=250, y=20)
        overlay.blit(prompt, prompt_rect)

        # Choices
        y = 80
        for i, choice_text in enumerate(choices):
            color = GREEN if i == selected_index else WHITE
            prefix = "> " if i == selected_index else "  "
            text = self.font_medium.render(f"{prefix}{choice_text}", True, color)
            overlay.blit(text, (40, y))
            y += 40

        # Instruction
        instr = self.font_small.render("UP/DOWN to select, ENTER to confirm", True, GRAY)
        overlay.blit(instr, (80, 220))

        # Center on screen
        ox = (SCREEN_WIDTH - 500) // 2
        oy = (SCREEN_HEIGHT - 250) // 2
        surface.blit(overlay, (ox, oy))
