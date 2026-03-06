#!/usr/bin/env python3
"""Five Nights at Nintendo's - Entry point."""

import sys
import os

# Ensure src is importable
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.game import Game
from src.states.menu_state import MenuState


def main():
    game = Game()
    menu = MenuState(game)
    game.push_state(menu)
    game.run()


if __name__ == "__main__":
    main()
