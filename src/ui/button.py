"""Clickable button regions for doors, lights, vents, cameras."""

import pygame
from src.settings import WHITE, GRAY, LIGHT_GRAY, RED, GREEN


class Button:
    def __init__(self, rect, label, color_off=GRAY, color_on=GREEN, color_hover=LIGHT_GRAY):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.color_off = color_off
        self.color_on = color_on
        self.color_hover = color_hover
        self.active = False
        self.hovered = False
        self._font = None

    @property
    def font(self):
        if self._font is None:
            self._font = pygame.font.SysFont("monospace", 14, bold=True)
        return self._font

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.active = not self.active
                return True
        return False

    def render(self, surface):
        if self.active:
            color = self.color_on
        elif self.hovered:
            color = self.color_hover
        else:
            color = self.color_off

        pygame.draw.rect(surface, color, self.rect)
        pygame.draw.rect(surface, WHITE, self.rect, 2)

        text = self.font.render(self.label, True, WHITE)
        text_rect = text.get_rect(center=self.rect.center)
        surface.blit(text, text_rect)


class CameraButton(Button):
    """Small button for camera selection in the camera monitor."""

    def __init__(self, rect, cam_id, label):
        super().__init__(rect, label, color_off=(40, 60, 40), color_on=(30, 150, 30))
        self.cam_id = cam_id
        self.selected = False

    def render(self, surface):
        if self.selected:
            color = self.color_on
        elif self.hovered:
            color = self.color_hover
        else:
            color = self.color_off

        pygame.draw.rect(surface, color, self.rect)
        pygame.draw.rect(surface, WHITE if self.selected else GRAY, self.rect, 1)

        text = self.font.render(self.label, True, WHITE)
        text_rect = text.get_rect(center=self.rect.center)
        surface.blit(text, text_rect)
