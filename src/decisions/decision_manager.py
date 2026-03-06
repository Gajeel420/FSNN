"""Tracks trust/rebel path scores, decision history, and prompts."""

from src.decisions.decision_event import DecisionEvent
from src.map_data import DECISION_EVENTS


class DecisionManager:
    def __init__(self):
        self.trust_score = 0
        self.rebel_score = 0
        self.liberation_chosen = False
        self.decisions_made = {}  # event_id -> chosen label
        self.night5_boosted = False  # from Night 4 override choice

        # Build event objects
        self.events = {}
        for event_id, data in DECISION_EVENTS.items():
            self.events[event_id] = DecisionEvent(
                event_id=event_id,
                night=data["night"],
                trigger_hour=data.get("trigger_hour"),
                trigger_type=data.get("trigger_type", "timed"),
                condition=data.get("condition"),
                prompt=data["prompt"],
                choices=data["choices"],
            )

        # Current active decision prompt
        self.active_event = None
        self.selected_choice_index = 0

    def reset_for_night(self):
        """Reset event triggers for a new night (but keep scores)."""
        for event in self.events.values():
            if not event.resolved:
                event.triggered = False

    def check_triggers(self, night_num, current_hour, items_found_count, animatronics, camera_system):
        """Check if any decision event should trigger this frame."""
        if self.active_event:
            return  # already showing a prompt

        for event_id, event in self.events.items():
            if event.resolved or event.triggered:
                continue
            if event.night != night_num:
                continue

            # Check trigger conditions
            if event.trigger_type == "timed":
                if event.trigger_hour and current_hour >= event.trigger_hour:
                    if self._check_condition(event, items_found_count, animatronics):
                        self._trigger_event(event)
                        return

            elif event.trigger_type == "camera_click":
                if event.trigger_hour and current_hour >= event.trigger_hour:
                    if camera_system.active and camera_system.current_cam == "cam6":
                        if not event.triggered:
                            self._trigger_event(event)
                            return

            elif event.trigger_type == "mario_at_door":
                for anim in animatronics:
                    if anim.anim_id == "shadow_mario" and anim.current_room == "cam10":
                        self._trigger_event(event)
                        return

    def _check_condition(self, event, items_found_count, animatronics):
        if event.condition == "items_ge_3":
            return items_found_count >= 3
        return True

    def _trigger_event(self, event):
        event.triggered = True
        self.active_event = event
        self.selected_choice_index = 0

    def handle_input(self, key):
        """Handle keyboard input for decision prompts. Returns True if consumed."""
        if not self.active_event:
            return False

        choices = list(self.active_event.choices.keys())
        if key == "up":
            self.selected_choice_index = max(0, self.selected_choice_index - 1)
            return True
        elif key == "down":
            self.selected_choice_index = min(len(choices) - 1, self.selected_choice_index + 1)
            return True
        elif key == "enter":
            self._resolve_choice(choices[self.selected_choice_index])
            return True
        return False

    def _resolve_choice(self, choice_label):
        event = self.active_event
        effects = event.choices.get(choice_label, {})

        self.trust_score += effects.get("trust", 0)
        self.rebel_score += effects.get("rebel", 0)

        if effects.get("liberation"):
            self.liberation_chosen = True
        if effects.get("unlock_cam12"):
            pass  # handled by play_state
        if effects.get("boost_night5"):
            self.night5_boosted = True

        event.resolved = True
        event.chosen = choice_label
        self.decisions_made[event.event_id] = choice_label
        self.active_event = None

    def get_prompt_data(self):
        """Return current prompt data for HUD rendering."""
        if not self.active_event:
            return None
        return {
            "prompt": self.active_event.prompt,
            "choices": list(self.active_event.choices.keys()),
            "selected": self.selected_choice_index,
        }

    def should_unlock_cam12(self):
        """Check if cam12 should be unlocked based on decisions."""
        event = self.events.get("night2_backstage")
        if event and event.resolved and event.chosen == "Investigate":
            return True
        return False
