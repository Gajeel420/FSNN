"""Main Game class - handles the game loop and state management."""

import pygame
from src.settings import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE, BLACK


class Game:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True
        self.state_stack = []

    def push_state(self, state):
        self.state_stack.append(state)

    def pop_state(self):
        if self.state_stack:
            return self.state_stack.pop()
        return None

    def change_state(self, state):
        self.state_stack.clear()
        self.state_stack.append(state)

    @property
    def current_state(self):
        if self.state_stack:
            return self.state_stack[-1]
        return None

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0  # delta time in seconds
            events = pygame.event.get()

            for event in events:
                if event.type == pygame.QUIT:
                    self.running = False
                    return

            state = self.current_state
            if state is None:
                self.running = False
                return

            state.handle_events(events)
            state.update(dt)

            self.screen.fill(BLACK)
            state.render(self.screen)
            pygame.display.flip()

        pygame.quit()


class State:
    """Base class for game states."""

    def __init__(self, game):
        self.game = game

    def handle_events(self, events):
        pass

    def update(self, dt):
        pass

    def render(self, surface):
        pass
