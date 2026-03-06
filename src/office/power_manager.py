"""Power tracking and drain rate calculation."""

from src.settings import (
    POWER_MAX, POWER_PASSIVE_DRAIN, POWER_DOOR_DRAIN, POWER_VENT_DRAIN,
    POWER_LIGHT_DRAIN, POWER_CAMERA_DRAIN, GOLDEN_BANANA_DRAIN_REDUCTION,
)


class PowerManager:
    def __init__(self):
        self.power = POWER_MAX
        self.drain_reduction = 0.0  # from Golden Banana

    def reset(self):
        self.power = POWER_MAX

    def restore(self, amount):
        self.power = min(POWER_MAX, self.power + amount)

    def apply_drain_reduction(self, amount):
        self.drain_reduction = amount

    def update(self, dt, doors_closed, vents_sealed, lights_on, camera_active):
        drain = POWER_PASSIVE_DRAIN

        drain += POWER_DOOR_DRAIN * doors_closed
        drain += POWER_VENT_DRAIN * vents_sealed
        drain += POWER_LIGHT_DRAIN * lights_on
        if camera_active:
            drain += POWER_CAMERA_DRAIN

        # Apply drain reduction (Golden Banana effect)
        drain *= (1.0 - self.drain_reduction)

        self.power -= drain * dt
        self.power = max(0, self.power)

    @property
    def is_out(self):
        return self.power <= 0

    @property
    def percentage(self):
        return self.power
