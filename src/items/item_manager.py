"""Tracks found items, handles activation, applies effects to game state."""

from src.items.item import Item
from src.map_data import ITEM_HOTSPOTS
from src.settings import (
    ITEM_TANOOKI_SUIT, ITEM_FROG_SUIT, ITEM_MASTER_BALL,
    ITEM_STAR_ROD, ITEM_GOLDEN_BANANA,
    TANOOKI_DURATION, FROG_SUIT_SLOW_FACTOR,
    GOLDEN_BANANA_RESTORE, GOLDEN_BANANA_DRAIN_REDUCTION,
)


ALL_ITEMS = {
    ITEM_TANOOKI_SUIT: Item(
        ITEM_TANOOKI_SUIT, "Tanooki Suit", "Found in Mario World Exhibit",
        "Press T: 5s invisibility (10% power cost, once per night)"
    ),
    ITEM_FROG_SUIT: Item(
        ITEM_FROG_SUIT, "Frog Suit", "Found in Mario World Exhibit",
        "Vent crawlers move 50% slower permanently"
    ),
    ITEM_MASTER_BALL: Item(
        ITEM_MASTER_BALL, "Master Ball", "Found in Pokemon Corner",
        "Press M on camera: send animatronic to start (one use)"
    ),
    ITEM_STAR_ROD: Item(
        ITEM_STAR_ROD, "Star Rod", "Found in Kirby's Dream Stage",
        "Hollow Kirby restricted to vent paths only"
    ),
    ITEM_GOLDEN_BANANA: Item(
        ITEM_GOLDEN_BANANA, "Golden Banana", "Found in DK Jungle Zone",
        "Restores 25% power, reduces drain by 15%"
    ),
}


class ItemManager:
    def __init__(self):
        self.items = {k: Item(v.item_id, v.name, v.description, v.effect_description)
                      for k, v in ALL_ITEMS.items()}
        self.tanooki_active = False
        self.tanooki_timer = 0
        self.tanooki_used_this_night = False

    def reset_night(self):
        self.tanooki_active = False
        self.tanooki_timer = 0
        self.tanooki_used_this_night = False
        # Master Ball stays used if already used
        # Other items persist

    def found_items_list(self):
        return [item_id for item_id, item in self.items.items() if item.found]

    @property
    def found_count(self):
        return len(self.found_items_list())

    def can_find_item(self, item_id, current_hour, power_pct, animatronics, current_cam, night_num):
        """Check if an item can be found given current game conditions."""
        item = self.items.get(item_id)
        if not item or item.found:
            return False

        hotspot = ITEM_HOTSPOTS.get(item_id)
        if not hotspot:
            return False

        # Check room
        if hotspot["room"] != current_cam:
            return False

        # Check time window
        tw = hotspot.get("time_window")
        if tw and not (tw[0] <= current_hour < tw[1]):
            return False

        # Check min night
        min_night = hotspot.get("min_night", 1)
        if night_num < min_night:
            return False

        # Check special conditions
        condition = hotspot.get("condition")
        if condition == "mario_not_present":
            room_anims = [a for a in animatronics if a.current_room == current_cam]
            if any(a.anim_id == "shadow_mario" for a in room_anims):
                return False
        elif condition == "pikachu_present":
            room_anims = [a for a in animatronics if a.current_room == current_cam]
            if not any(a.anim_id == "glitch_pikachu" for a in room_anims):
                return False
        elif condition == "kirby_not_present":
            room_anims = [a for a in animatronics if a.current_room == current_cam]
            if any(a.anim_id == "hollow_kirby" for a in room_anims):
                return False
        elif condition == "low_power":
            if power_pct >= 30:
                return False

        return True

    def find_item(self, item_id):
        """Mark item as found. Returns True if newly found."""
        item = self.items.get(item_id)
        if item and not item.found:
            item.found = True
            return True
        return False

    def activate_tanooki(self, power_manager):
        """Activate Tanooki Suit - returns True if successful."""
        item = self.items.get(ITEM_TANOOKI_SUIT)
        if not item or not item.found or self.tanooki_used_this_night:
            return False
        if power_manager.power < 10:
            return False
        power_manager.power -= 10
        self.tanooki_active = True
        self.tanooki_timer = TANOOKI_DURATION
        self.tanooki_used_this_night = True
        return True

    def activate_master_ball(self, target_animatronic):
        """Use Master Ball on a target animatronic. One-time use."""
        item = self.items.get(ITEM_MASTER_BALL)
        if not item or not item.found or item.used:
            return False
        target_animatronic.send_to_start()
        item.used = True
        return True

    def apply_passive_effects(self, animatronics, power_manager):
        """Apply ongoing effects from found items."""
        # Frog Suit - slow vent crawlers
        if self.items[ITEM_FROG_SUIT].found:
            for anim in animatronics:
                if getattr(anim, "is_vent_crawler", False):
                    anim.speed_modifier = FROG_SUIT_SLOW_FACTOR

        # Star Rod - restrict Kirby to vents
        if self.items[ITEM_STAR_ROD].found:
            for anim in animatronics:
                if anim.anim_id == "hollow_kirby":
                    anim.restricted_to_vents = True

        # Golden Banana - drain reduction (applied once)
        if self.items[ITEM_GOLDEN_BANANA].found:
            power_manager.apply_drain_reduction(GOLDEN_BANANA_DRAIN_REDUCTION)

    def update(self, dt):
        """Update tanooki timer."""
        if self.tanooki_active:
            self.tanooki_timer -= dt
            if self.tanooki_timer <= 0:
                self.tanooki_active = False
