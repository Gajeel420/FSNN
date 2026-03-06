"""Decision event class - triggers, choices, and path effects."""


class DecisionEvent:
    def __init__(self, event_id, night, trigger_hour=None, trigger_type="timed",
                 condition=None, prompt="", choices=None):
        self.event_id = event_id
        self.night = night
        self.trigger_hour = trigger_hour
        self.trigger_type = trigger_type  # "timed", "camera_click", "mario_at_door"
        self.condition = condition  # extra condition string
        self.prompt = prompt
        self.choices = choices or {}  # {label: {trust/rebel/etc effects}}
        self.triggered = False
        self.resolved = False
        self.chosen = None
