"""Item class for secret power-up collectibles."""


class Item:
    def __init__(self, item_id, name, description, effect_description):
        self.item_id = item_id
        self.name = name
        self.description = description
        self.effect_description = effect_description
        self.found = False
        self.used = False  # for one-time-use items like Master Ball
