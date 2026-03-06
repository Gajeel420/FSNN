"""Core gameplay state - integrates office, cameras, animatronics, items, decisions."""

import pygame
from src.game import State
from src.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, NIGHT_DURATION, HOUR_DURATION,
    AGGRESSION_PER_NIGHT, POWER_TANOOKI_COST, TOTAL_NIGHTS,
    ENDING_F, WHITE, RED, YELLOW,
)
from src.office.office_view import OfficeView
from src.office.power_manager import PowerManager
from src.camera.camera_system import CameraSystem
from src.ui.hud import HUD
from src.audio_manager import AudioManager
from src.items.item_manager import ItemManager
from src.decisions.decision_manager import DecisionManager
from src.endings.ending_manager import EndingManager
from src.animatronics.shadow_mario import ShadowMario
from src.animatronics.dead_hand_link import DeadHandLink
from src.animatronics.glitch_pikachu import GlitchPikachu
from src.animatronics.void_kong import VoidKong
from src.animatronics.hollow_kirby import HollowKirby


class PlayState(State):
    def __init__(self, game, night_num, item_manager=None, decision_manager=None):
        super().__init__(game)
        self.night_num = min(night_num, TOTAL_NIGHTS)
        self.elapsed = 0.0
        self.night_complete = False
        self.game_over = False
        self.power_out = False
        self.power_out_timer = 0
        self.jumpscare_timer = 0
        self.jumpscare_anim = None

        # Systems
        self.office = OfficeView()
        self.power = PowerManager()
        self.cameras = CameraSystem()
        self.hud = HUD()
        self.audio = AudioManager()
        self.item_manager = item_manager or ItemManager()
        self.decision_manager = decision_manager or DecisionManager()
        self.ending_manager = EndingManager()

        # Animatronics
        night_idx = self.night_num - 1
        self.animatronics = [
            ShadowMario(AGGRESSION_PER_NIGHT["shadow_mario"][night_idx]),
            DeadHandLink(AGGRESSION_PER_NIGHT["dead_hand_link"][night_idx]),
            GlitchPikachu(AGGRESSION_PER_NIGHT["glitch_pikachu"][night_idx]),
            VoidKong(AGGRESSION_PER_NIGHT["void_kong"][night_idx]),
            HollowKirby(AGGRESSION_PER_NIGHT["hollow_kirby"][night_idx]),
        ]

        # Night 5 boost from Night 4 override decision
        if self.decision_manager.night5_boosted and self.night_num == 5:
            for anim in self.animatronics:
                anim.aggression += 3

        # Place animatronics in their starting rooms
        for anim in self.animatronics:
            anim.place_in_room(self.cameras)

        # Apply passive item effects
        self.item_manager.reset_night()
        self.item_manager.apply_passive_effects(self.animatronics, self.power)
        self.decision_manager.reset_for_night()

        # Unlock cam12 if earned
        if self.decision_manager.should_unlock_cam12():
            self.cameras.unlock_cam12()

        # Start ambient audio
        self.audio.play_ambience()

        self._font = None

    @property
    def font(self):
        if self._font is None:
            self._font = pygame.font.SysFont("monospace", 20, bold=True)
        return self._font

    @property
    def current_hour(self):
        """Get current in-game hour (12 = midnight, 1-5, 6 = morning)."""
        hours = (self.elapsed / NIGHT_DURATION) * 6
        return hours  # 0.0 = 12AM, 6.0 = 6AM

    def handle_events(self, events):
        if self.game_over or self.night_complete:
            return

        for event in events:
            # Decision prompt takes priority
            if self.decision_manager.active_event:
                if event.type == pygame.KEYDOWN:
                    key = None
                    if event.key == pygame.K_UP:
                        key = "up"
                    elif event.key == pygame.K_DOWN:
                        key = "down"
                    elif event.key == pygame.K_RETURN:
                        key = "enter"
                    if key and self.decision_manager.handle_input(key):
                        # Check if cam12 unlock happened
                        if self.decision_manager.should_unlock_cam12():
                            self.cameras.unlock_cam12()
                        continue

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self._return_to_menu()
                    return
                elif event.key == pygame.K_t:
                    self._try_tanooki()
                elif event.key == pygame.K_m:
                    self._try_master_ball()

            # Office button events
            if not self.cameras.active and not self.power_out:
                clicked = self.office.handle_event(event)
                if clicked and self.office.btn_camera in clicked:
                    self.cameras.toggle()
                    self.audio.play("camera_up.wav")

            # Camera events
            if self.cameras.active:
                result = self.cameras.handle_event(event)
                if result:
                    action, data = result
                    if action == "cam_switch":
                        self.audio.play("camera_switch.wav")
                        self._check_kirby_watch()
                    elif action == "item_click":
                        self._try_find_item(data)

                # Toggle camera off with camera button
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if self.office.btn_camera.rect.collidepoint(event.pos):
                        self.cameras.toggle()
                        self.audio.play("camera_down.wav")

    def _try_tanooki(self):
        if self.item_manager.activate_tanooki(self.power):
            self.audio.play("tanooki_activate.wav")

    def _try_master_ball(self):
        if not self.cameras.active:
            return
        # Find animatronic in current camera room
        current_cam = self.cameras.current_cam
        for anim in self.animatronics:
            if anim.current_room == current_cam:
                if self.item_manager.activate_master_ball(anim):
                    # Remove from room visually
                    room = self.cameras.get_room(current_cam)
                    if room:
                        room.remove_animatronic(anim.anim_id)
                    anim.place_in_room(self.cameras)
                    self.audio.play("master_ball_use.wav")
                    break

    def _try_find_item(self, item_id):
        hour = self.current_hour
        if self.item_manager.can_find_item(
            item_id, hour, self.power.percentage,
            self.animatronics, self.cameras.current_cam, self.night_num
        ):
            if self.item_manager.find_item(item_id):
                self.audio.play_item_found()
                # Apply immediate effects
                if item_id == "golden_banana":
                    from src.settings import GOLDEN_BANANA_RESTORE
                    self.power.restore(GOLDEN_BANANA_RESTORE)
                self.item_manager.apply_passive_effects(self.animatronics, self.power)

    def _check_kirby_watch(self):
        """If player is viewing Kirby's current room, reset Kirby's timer."""
        for anim in self.animatronics:
            if anim.anim_id == "hollow_kirby" and anim.current_room == self.cameras.current_cam:
                anim.reset_watch_timer()

    def update(self, dt):
        if self.game_over:
            self.jumpscare_timer -= dt
            if self.jumpscare_timer <= 0:
                self._show_game_over()
            return

        if self.night_complete:
            return

        # Night timer
        self.elapsed += dt
        if self.elapsed >= NIGHT_DURATION:
            self._complete_night()
            return

        # Power
        self.power.update(
            dt,
            doors_closed=self.office.doors_closed_count,
            vents_sealed=self.office.vents_sealed_count,
            lights_on=self.office.lights_on_count,
            camera_active=self.cameras.active,
        )

        if self.power.is_out and not self.power_out:
            self.power_out = True
            self.office.power_out()
            if self.cameras.active:
                self.cameras.toggle()
            self.audio.play("power_out.wav")
            self.power_out_timer = 0

        if self.power_out:
            self.power_out_timer += dt

        # Items
        self.item_manager.update(dt)

        # Decision events
        self.decision_manager.check_triggers(
            self.night_num, self.current_hour,
            self.item_manager.found_count,
            self.animatronics, self.cameras,
        )

        # Animatronic AI
        tanooki_invisible = self.item_manager.tanooki_active
        for anim in self.animatronics:
            anim.update(dt, self.cameras)

            # Check if animatronic reached office
            if anim.at_office and anim.office_entry:
                if tanooki_invisible:
                    # Tanooki suit - invisible, animatronic retreats
                    anim.send_to_start()
                    room = self.cameras.get_room(anim.current_room)
                    if room:
                        room.remove_animatronic(anim.anim_id)
                    anim.place_in_room(self.cameras)
                    continue

                # Check if blocked
                if self.office.is_entry_blocked(anim.office_entry):
                    # Blocked! Send back after a delay
                    anim.at_office = False
                    anim.office_entry = None
                    # Don't move them back immediately - they'll retry
                else:
                    # Special case: Hollow Kirby at hallway - can be scared with light
                    if anim.anim_id == "hollow_kirby" and anim.office_entry in ("left_door", "right_door"):
                        if (anim.office_entry == "left_door" and self.office.left_light_on) or \
                           (anim.office_entry == "right_door" and self.office.right_light_on):
                            anim.send_to_start()
                            room = self.cameras.get_room(anim.current_room)
                            if room:
                                room.remove_animatronic(anim.anim_id)
                            anim.place_in_room(self.cameras)
                            continue

                    # JUMPSCARE
                    self._trigger_jumpscare(anim)
                    return

        # Update office animatronic presence (for light reveals)
        self._update_office_presence()

        # Camera system update
        self.cameras.update(dt)

    def _update_office_presence(self):
        """Update which animatronics are visible at office doors/vents."""
        self.office.left_door_animatronic = None
        self.office.right_door_animatronic = None
        self.office.left_vent_animatronic = None
        self.office.right_vent_animatronic = None

        for anim in self.animatronics:
            if anim.current_room == "cam10":
                self.office.left_door_animatronic = anim.anim_id
            elif anim.current_room == "cam11":
                self.office.right_door_animatronic = anim.anim_id
            elif anim.current_room == "cam8":
                self.office.left_vent_animatronic = anim.anim_id
            elif anim.current_room == "cam9":
                self.office.right_vent_animatronic = anim.anim_id

    def _trigger_jumpscare(self, anim):
        self.game_over = True
        self.jumpscare_anim = anim.anim_id
        self.jumpscare_timer = 1.5
        self.audio.play_jumpscare()

    def _complete_night(self):
        self.night_complete = True
        self.audio.stop_all()
        self.audio.play("night_complete.wav")

        if self.night_num >= TOTAL_NIGHTS:
            # Evaluate ending
            power_out_n5 = self.power_out and self.night_num == 5
            ending_id = self.ending_manager.evaluate(
                trust_score=self.decision_manager.trust_score,
                rebel_score=self.decision_manager.rebel_score,
                items_found_count=self.item_manager.found_count,
                liberation_chosen=self.decision_manager.liberation_chosen,
                power_out_on_night5=power_out_n5,
            )
            from src.states.ending_state import EndingState
            self.game.change_state(EndingState(self.game, ending_id))
        else:
            from src.states.gameover_state import GameOverState
            self.game.change_state(GameOverState(
                self.game, self.night_num, survived=True
            ))

    def _show_game_over(self):
        self.audio.stop_all()
        # Check for special Night 5 power out ending
        if self.power_out and self.night_num == 5:
            from src.settings import ENDING_D
            from src.states.ending_state import EndingState
            self.game.change_state(EndingState(self.game, ENDING_D))
        else:
            from src.states.gameover_state import GameOverState
            self.game.change_state(GameOverState(
                self.game, self.night_num, survived=False
            ))

    def _return_to_menu(self):
        self.audio.stop_all()
        from src.states.menu_state import MenuState
        self.game.change_state(MenuState(self.game))

    def render(self, surface):
        # Jumpscare
        if self.game_over and self.jumpscare_timer > 0:
            self._render_jumpscare(surface)
            return

        # Camera view or office view
        if self.cameras.active:
            self.office.render(surface, power_is_out=self.power_out)
            self.cameras.render(surface)
        else:
            self.office.render(surface, power_is_out=self.power_out)

        # HUD
        self.hud.render(
            surface,
            night_num=self.night_num,
            elapsed=self.elapsed,
            night_duration=NIGHT_DURATION,
            power=self.power.percentage,
            items_found=self.item_manager.found_items_list(),
        )

        # Tanooki active indicator
        if self.item_manager.tanooki_active:
            tanooki_text = self.font.render(
                f"STATUE MODE: {self.item_manager.tanooki_timer:.1f}s", True, YELLOW
            )
            surface.blit(tanooki_text, (SCREEN_WIDTH // 2 - 100, 50))

        # Decision prompt overlay
        prompt_data = self.decision_manager.get_prompt_data()
        if prompt_data:
            self.audio.play_decision_chime()
            self.hud.render_decision_prompt(
                surface,
                prompt_data["prompt"],
                prompt_data["choices"],
                prompt_data["selected"],
            )

    def _render_jumpscare(self, surface):
        surface.fill(RED)
        import os
        from src.settings import IMAGES_DIR
        if self.jumpscare_anim:
            path = os.path.join(IMAGES_DIR, "animatronics", f"{self.jumpscare_anim}.png")
            if os.path.exists(path):
                img = pygame.image.load(path).convert()
                img = pygame.transform.scale(img, (SCREEN_WIDTH, SCREEN_HEIGHT))
                surface.blit(img, (0, 0))
        text = self.font.render("!", True, WHITE)
        surface.blit(text, (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
