# ================= wukong.py (ส่วนที่ 1 / 5) =================
import pygame
import math
from settings import *
from hero_model_system import draw_chibi_hero_model


class Wukong:
    def __init__(self, x, y, dmg_bonus=0.0, hp_bonus=0.0):
        self.x = x
        self.y = y
        self.radius = 20
        self.lv = 1
        self.base_dmg_bonus = dmg_bonus

        self.max_hp = 1400 * (1.0 + hp_bonus)
        self.hp = self.max_hp
        self.max_ep = 300
        self.ep = self.max_ep
        self.base_speed = 215
        self.invuln_timer = 0.0

        self.aa_base_interval = 1.0 / 1.5
        self.aa_cd = 0.0
        self.aa_range = 3.0 * SCALE
        self.aa_arc = math.radians(30)

        self.s1_cd = 0.0
        self.s2_cd = 0.0
        self.s3_cd = 0.0
        self.s4_cd = 0.0

        self.aiming_skill = None
        self.s4_aiming = False

        self.stacks = 0
        self.max_stacks = 1000
        self._tracked_enemies = {}

        self.s1_chain_timer = 0.0
        self.s1_casts_used = 0
        self.s1_empowered_timer = 0.0

        self.dash_timer = 0.0
        self.dash_vx = 0.0
        self.dash_vy = 0.0
        self.dash_mode = None
        self.dash_hit_ids = set()

        self.s2_empowered = False
        self.s3_empowered = False

        self.s4_spin_timer = 0.0
        self.s4_tick_timer = 0.0

        self.staff_angle = 0.0
        self.swing_anim_timer = 0.0
        self.swing_anim_dur = 0.2
        self.swing_start_ang = 0.0
        self.swing_end_ang = 0.0
        self.swing_length = 75.0
        self.swing_thickness = 7

        self.effects = []

    def get_total_dmg_mult(self):
        return 1.0 + self.base_dmg_bonus + (self.stacks * 0.002)

    def get_phys_bonus(self):
        return getattr(self, "phys_atk_bonus", 0.0) + getattr(self, "total_flat_atk", 0.0)

    def get_current_aa_interval(self):
        aspd_mult = 1.0 + (self.stacks * 0.005)
        return self.aa_base_interval / aspd_mult

    def is_action_locked(self):
        return self.dash_timer > 0 or self.s4_spin_timer > 0

    def take_damage(self, amount):
        if self.invuln_timer > 0 or self.s4_spin_timer > 0:
            return
        self.hp -= amount
        self.invuln_timer = 0.25

    def find_nearest_enemy(self, enemies, max_range):
        best = None
        min_d = float("inf")
        for e in enemies:
            d = math.hypot(e.x - self.x, e.y - self.y) - e.radius
            if d <= max_range and d < min_d:
                min_d = d
                best = e
        return best

    def _angle_diff(self, a, b):
        return (a - b + math.pi) % (2 * math.pi) - math.pi

    def trigger_staff_swing(self, center_ang, arc_rad, duration=0.22, length=85.0, thickness=8):
        self.swing_anim_dur = duration
        self.swing_anim_timer = duration
        self.swing_start_ang = center_ang - arc_rad / 2
        self.swing_end_ang = center_ang + arc_rad / 2
        self.swing_length = length
        self.swing_thickness = thickness
# ================= wukong.py (ส่วนที่ 2 / 5) =================
    def basic_attack(self, damage_texts, enemies):
        if self.aa_cd > 0 or self.is_action_locked():
            return

        if self.s3_empowered:
            self.s3_empowered = False
            self.aa_cd = self.get_current_aa_interval()
            radius = 3.5 * SCALE
            dmg = (350 + self.lv * 50 + self.get_phys_bonus() * 1.2) * self.get_total_dmg_mult()
            for e in enemies:
                if math.hypot(e.x - self.x, e.y - self.y) <= radius + e.radius:
                    e.take_damage(dmg, damage_texts, ORANGE, True, "physical")
                    if hasattr(e, "apply_knockback"):
                        e.apply_knockback(self.x, self.y, 1.5 * SCALE)
            self.trigger_staff_swing(self.staff_angle, math.pi * 2, duration=0.35, length=radius, thickness=12)
            self.effects.append(
                {"type": "spin_slash", "x": self.x, "y": self.y, "r": radius, "timer": 0.35, "max_t": 0.35,
                 "col": ORANGE})
            return

        target = self.find_nearest_enemy(enemies, max(self.aa_range, 3.5 * SCALE))
        if not target:
            return

        self.aa_cd = self.get_current_aa_interval()
        ang = math.atan2(target.y - self.y, target.x - self.x)
        mult = self.get_total_dmg_mult()

        if self.s1_empowered_timer > 0:
            self.s1_empowered_timer = 0.0
            dmg = (220 + self.lv * 40 + self.get_phys_bonus() * 0.4) * mult
            hit_r = 3.2 * SCALE
            for e in enemies:
                if math.hypot(e.x - self.x, e.y - self.y) <= hit_r + e.radius:
                    if abs(self._angle_diff(math.atan2(e.y - self.y, e.x - self.x), ang)) <= math.radians(60):
                        e.take_damage(dmg, damage_texts, YELLOW, True, "physical")
                        e.apply_stun(1.0)

            self.trigger_staff_swing(ang, math.radians(120), duration=0.25, length=hit_r, thickness=14)
            self.effects.append({"type": "slam", "x": self.x + math.cos(ang) * (hit_r * 0.6), "y": self.y + math.sin(ang) * (hit_r * 0.6), "ang": ang, "r": hit_r * 0.75, "timer": 0.35, "max_t": 0.35, "col": YELLOW})
            return

        # ยกลอย รอบที่ 2: การโจมตีปกติเสริมพลังหลังใช้สกิล 2
        if self.s2_empowered:
            self.s2_empowered = False
            dmg = (160 + self.lv * 30 + self.get_phys_bonus() * 0.25) * mult
            for e in enemies:
                if math.hypot(e.x - self.x, e.y - self.y) <= self.aa_range + e.radius:
                    if abs(self._angle_diff(math.atan2(e.y - self.y, e.x - self.x), ang)) <= math.radians(45):
                        e.take_damage(dmg, damage_texts, CYAN, True, "physical")
                        e.knockup_timer = 0.70
                        e.knockup_max = 0.70
                        e.freeze_timer = max(getattr(e, "freeze_timer", 0.0), 0.70)
                        self.effects.append({"type": "knockup_wave", "x": e.x, "y": e.y, "r": e.radius + 16, "timer": 0.5, "max_t": 0.5})
            self.trigger_staff_swing(ang, math.radians(100), duration=0.22, length=self.aa_range + 15, thickness=10)
            self.effects.append({"type": "slash", "x": self.x, "y": self.y, "ang": ang, "r": self.aa_range, "arc": math.radians(100), "timer": 0.25, "max_t": 0.25, "col": CYAN})
            return

        dmg = (160 + self.lv * 20 + self.get_phys_bonus() * 0.35) * mult
        for e in enemies:
            if math.hypot(e.x - self.x, e.y - self.y) <= self.aa_range + e.radius:
                if abs(self._angle_diff(math.atan2(e.y - self.y, e.x - self.x), ang)) <= self.aa_arc / 2:
                    e.take_damage(dmg, damage_texts, WHITE, False, "physical")
        self.trigger_staff_swing(ang, math.radians(70), duration=0.18, length=self.aa_range, thickness=7)
        self.effects.append({"type": "slash", "x": self.x, "y": self.y, "ang": ang, "r": self.aa_range, "arc": math.radians(65), "timer": 0.2, "max_t": 0.2, "col": YELLOW})
# ================= wukong.py (ส่วนที่ 3 / 5) =================
    def toggle_aim(self, skill_name, cd, ep_cost):
        if self.is_action_locked():
            return
        if cd <= 0 and self.ep >= ep_cost:
            self.aiming_skill = None if self.aiming_skill == skill_name else skill_name

    def _get_s1_max_casts(self):
        return 2 if self.stacks < 50 else (3 if self.stacks < 250 else 4)

    def _get_s3_cooldown(self):
        return 18.0 if self.stacks < 80 else (15.0 if self.stacks < 200 else 12.0)

    def execute_aimed_skill(self, mouse_pos, enemies=None, damage_texts=None):
        if self.is_action_locked():
            return
        mx, my = mouse_pos
        ang = math.atan2(my - self.y, mx - self.x)

        if self.aiming_skill == "S1" and self.s1_cd <= 0 and self.ep >= 20:
            self.ep -= 20
            self.s1_casts_used += 1
            self.s1_chain_timer = 4.0
            self.s1_cd = 8.0

            self.dash_mode = "S1"
            self.dash_timer = 0.22
            dist = 4.5 * SCALE
            self.dash_vx = math.cos(ang) * (dist / 0.22)
            self.dash_vy = math.sin(ang) * (dist / 0.22)
            self.dash_hit_ids.clear()

            self.trigger_staff_swing(ang, math.pi, duration=0.25, length=3.5 * SCALE, thickness=11)
            self.effects.append({"type": "slash", "x": self.x, "y": self.y, "ang": ang, "r": 3.5 * SCALE, "arc": math.pi, "timer": 0.3, "max_t": 0.3, "col": RED})

        elif self.aiming_skill == "S2" and self.s2_cd <= 0 and self.ep >= 25:
            self.ep -= 25
            self.s2_cd = 10.0
            steps = 5 if self.stacks < 40 else (6 if self.stacks < 120 else (8 if self.stacks < 250 else 10))
            dist = steps * SCALE
            self.dash_mode = "S2"
            self.dash_timer = 0.35
            self.dash_vx = math.cos(ang) * (dist / 0.35)
            self.dash_vy = math.sin(ang) * (dist / 0.35)
            self.dash_hit_ids.clear()

        # ยกลอย รอบที่ 3: ใช้สกิล 3 กระโดดทุบใส่ศัตรู
        elif self.aiming_skill == "S3" and self.s3_cd <= 0 and self.ep >= 25:
            self.ep -= 25
            self.s3_cd = self._get_s3_cooldown()
            jump_dist = min(4.5 * SCALE, math.hypot(mx - self.x, my - self.y))
            self.x = max(self.radius, min(WIDTH - self.radius, self.x + math.cos(ang) * jump_dist))
            self.y = max(self.radius, min(HEIGHT - self.radius, self.y + math.sin(ang) * jump_dist))
            self.s3_empowered = True

            hit_r = 1.8 * SCALE
            dmg = (400 + self.lv * 50 + self.get_phys_bonus() * 0.4) * self.get_total_dmg_mult()
            if enemies is not None and damage_texts is not None:
                for e in enemies:
                    if math.hypot(e.x - self.x, e.y - self.y) <= hit_r + e.radius:
                        e.take_damage(dmg, damage_texts, PURPLE, True, "physical")
                        e.knockup_timer = 0.80
                        e.knockup_max = 0.80
                        e.freeze_timer = max(getattr(e, "freeze_timer", 0.0), 0.80)
                        self.effects.append({"type": "knockup_wave", "x": e.x, "y": e.y, "r": e.radius + 18, "timer": 0.55, "max_t": 0.55})
            self.trigger_staff_swing(ang, math.radians(140), duration=0.28, length=hit_r * 1.4, thickness=16)
            self.effects.append({"type": "slam", "x": self.x, "y": self.y, "ang": ang, "r": hit_r, "timer": 0.4, "max_t": 0.4, "col": PURPLE})

        self.aiming_skill = None

    def execute_skill_4(self, mouse_pos, enemies, damage_texts):
        if self.is_action_locked() or self.s4_cd > 0 or self.ep < 40:
            return
        self.ep -= 40
        self.s4_cd = 35.0
        self.s4_aiming = False
        self.aiming_skill = None

        dur = 5.0 if self.stacks < 50 else (6.0 if self.stacks < 180 else (7.5 if self.stacks < 250 else 10.0))

        mx, my = mouse_pos
        ang = math.atan2(my - self.y, mx - self.x)
        dist = 24.0 * SCALE
        self.dash_mode = "S4"
        self.dash_timer = dur
        self.dash_vx = math.cos(ang) * (dist / dur)
        self.dash_vy = math.sin(ang) * (dist / dur)
        self.s4_spin_timer = dur
        self.s4_tick_timer = 0.0
# ================= wukong.py (ส่วนที่ 4 / 5) =================
    def update(self, dt, keys, mouse_pos, enemies, damage_texts):
        self.ep = min(self.max_ep, self.ep + 2.0 * dt)

        current_ids = set()
        for e in enemies:
            current_ids.add(id(e))
            self._tracked_enemies[id(e)] = e
        for eid in list(self._tracked_enemies.keys()):
            if eid not in current_ids:
                dead_e = self._tracked_enemies.pop(eid)
                if dead_e.hp <= 0:
                    self.stacks = min(self.max_stacks, self.stacks + 1)

        for attr in ("aa_cd", "s1_cd", "s2_cd", "s3_cd", "s4_cd", "invuln_timer", "s1_empowered_timer"):
            val = getattr(self, attr)
            if val > 0:
                setattr(self, attr, max(0.0, val - dt))

        if self.s1_chain_timer > 0:
            self.s1_chain_timer -= dt
            if self.s1_chain_timer <= 0:
                self.s1_casts_used = 0

        if self.s4_spin_timer > 0 or self.dash_mode == "S2":
            self.staff_angle += 28.0 * dt
        elif self.swing_anim_timer > 0:
            self.swing_anim_timer = max(0.0, self.swing_anim_timer - dt)
            progress = 1.0 - (self.swing_anim_timer / max(0.01, self.swing_anim_dur))
            self.staff_angle = self.swing_start_ang + (self.swing_end_ang - self.swing_start_ang) * progress
        else:
            mx, my = mouse_pos
            self.staff_angle = math.atan2(my - self.y, mx - self.x)

        if self.dash_timer > 0:
            self.dash_timer -= dt
            self.x = max(self.radius, min(WIDTH - self.radius, self.x + self.dash_vx * dt))
            self.y = max(self.radius, min(HEIGHT - self.radius, self.y + self.dash_vy * dt))

            if self.dash_mode == "S1":
                hit_r = 3.5 * SCALE
                dmg = (200 + self.lv * 30 + self.get_phys_bonus() * 0.35) * self.get_total_dmg_mult()
                for e in enemies:
                    if id(e) not in self.dash_hit_ids and math.hypot(e.x - self.x, e.y - self.y) <= hit_r + e.radius:
                        self.dash_hit_ids.add(id(e))
                        dealt = e.take_damage(dmg, damage_texts, RED, False, "physical")
                        e.apply_stun(1.0)
                        self.hp = min(self.max_hp, self.hp + dealt * 0.05)
                        if self.s1_casts_used < self._get_s1_max_casts():
                            self.s1_cd = 0.0
                        self.s1_empowered_timer = 5.0
            # ยกลอย รอบที่ 1: จบการพุ่งสกิล 2 ฟาดโดนศัตรู
            if self.dash_timer <= 0:
                if self.dash_mode == "S2":
                    hit_r = 2.8 * SCALE
                    dmg = (200 + self.lv * 30 + self.get_phys_bonus() * 0.30) * self.get_total_dmg_mult()
                    for e in enemies:
                        if math.hypot(e.x - self.x, e.y - self.y) <= hit_r + e.radius:
                            e.take_damage(dmg, damage_texts, YELLOW, True, "physical")
                            e.knockup_timer = 0.70
                            e.knockup_max = 0.70
                            e.freeze_timer = max(getattr(e, "freeze_timer", 0.0), 0.70)
                            self.effects.append({"type": "knockup_wave", "x": e.x, "y": e.y, "r": e.radius + 16, "timer": 0.5, "max_t": 0.5})
                    self.s2_empowered = True
                    self.effects.append({"type": "slam", "x": self.x, "y": self.y, "ang": self.staff_angle, "r": hit_r, "timer": 0.35, "max_t": 0.35, "col": YELLOW})
                self.dash_mode = None

        if self.s4_spin_timer > 0:
            self.s4_spin_timer -= dt
            self.s4_tick_timer -= dt
            if self.s4_tick_timer <= 0:
                self.s4_tick_timer = 0.5
                spin_r = 3.2 * SCALE
                dmg = (180 + self.lv * 40 + self.get_phys_bonus() * 0.25) * self.get_total_dmg_mult()
                for e in enemies:
                    if math.hypot(e.x - self.x, e.y - self.y) <= spin_r + e.radius:
                        e.take_damage(dmg, damage_texts, ORANGE, True, "physical")
                        push_ang = math.atan2(e.y - self.y, e.x - self.x)
                        e.apply_knockback(push_ang, 1.5 * SCALE, 0.25)
                self.effects.append({"type": "spin_slash", "x": self.x, "y": self.y, "r": spin_r, "timer": 0.3, "max_t": 0.3, "col": ORANGE})

        self._is_moving = False
        if not self.is_action_locked():
            spd = self.base_speed * (0.5 if getattr(self, "slow_timer", 0) > 0 else 1.0)
            dx = (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT])
            dy = (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (keys[pygame.K_w] or keys[pygame.K_UP])
            self._is_moving = (dx != 0 or dy != 0)
            if self._is_moving:
                length = math.hypot(dx, dy)
                self.x = max(self.radius, min(WIDTH - self.radius, self.x + (dx / length) * spd * dt))
                self.y = max(self.radius, min(HEIGHT - self.radius, self.y + (dy / length) * spd * dt))

        for eff in self.effects[:]:
            eff["timer"] -= dt
            if eff["timer"] <= 0:
                self.effects.remove(eff)
# ================= wukong.py (ส่วนที่ 5 / 5) =================
    def _draw_golden_staff(self, surface, cx, cy, angle, length, thickness, is_spinning=False):
        half_l = length * 0.5
        cos_a, sin_a = math.cos(angle), math.sin(angle)
        p1 = (cx - cos_a * half_l, cy - sin_a * half_l)
        p2 = (cx + cos_a * half_l, cy + sin_a * half_l)

        pygame.draw.line(surface, (190, 35, 35), p1, p2, thickness)
        t1 = (cx - cos_a * (half_l * 0.65), cy - sin_a * (half_l * 0.65))
        t2 = (cx + cos_a * (half_l * 0.65), cy + sin_a * (half_l * 0.65))
        pygame.draw.line(surface, YELLOW, p1, t1, thickness + 2)
        pygame.draw.line(surface, YELLOW, p2, t2, thickness + 2)

        if is_spinning:
            perp = angle + math.pi / 2
            cp, sp = math.cos(perp), math.sin(perp)
            q1 = (cx - cp * half_l, cy - sp * half_l)
            q2 = (cx + cp * half_l, cy + sp * half_l)
            pygame.draw.line(surface, ORANGE, q1, q2, max(2, thickness - 2))

    def draw(self, surface, mouse_pos):
        pygame.draw.circle(surface, (65, 55, 40), (int(self.x), int(self.y)), int(self.aa_range), 1)

        for eff in self.effects:
            ratio = max(0.0, eff["timer"] / eff.get("max_t", 0.3))
            if eff["type"] == "slash":
                r = int(eff["r"])
                rect = pygame.Rect(int(eff["x"] - r), int(eff["y"] - r), r * 2, r * 2)
                sa = -eff["ang"] - eff["arc"] / 2
                ea = -eff["ang"] + eff["arc"] / 2
                pygame.draw.arc(surface, eff["col"], rect, sa, ea, max(2, int(12 * ratio)))
                inner_r = int(r * 0.85)
                in_rect = pygame.Rect(int(eff["x"] - inner_r), int(eff["y"] - inner_r), inner_r * 2, inner_r * 2)
                pygame.draw.arc(surface, WHITE, in_rect, sa, ea, max(1, int(5 * ratio)))

            elif eff["type"] == "spin_slash":
                r = int(eff["r"])
                pygame.draw.circle(surface, eff["col"], (int(eff["x"]), int(eff["y"])), r, max(2, int(10 * ratio)))
                pygame.draw.circle(surface, YELLOW, (int(eff["x"]), int(eff["y"])), int(r * 0.78), max(1, int(5 * ratio)))
                for k in range(4):
                    a = self.staff_angle + k * (math.pi / 2)
                    rect = pygame.Rect(int(eff["x"] - r), int(eff["y"] - r), r * 2, r * 2)
                    pygame.draw.arc(surface, WHITE, rect, -a, -a + 0.8, 3)

            elif eff["type"] == "slam":
                cur_r = int(eff["r"] * (1.2 - 0.5 * ratio))
                pygame.draw.circle(surface, eff["col"], (int(eff["x"]), int(eff["y"])), cur_r, max(2, int(8 * ratio)))
                for k in range(6):
                    crack_a = eff["ang"] + k * (math.pi / 3)
                    cx2 = eff["x"] + math.cos(crack_a) * cur_r
                    cy2 = eff["y"] + math.sin(crack_a) * cur_r
                    pygame.draw.line(surface, WHITE, (eff["x"], eff["y"]), (cx2, cy2), max(1, int(4 * ratio)))

            elif eff["type"] == "knockup_wave":
                cx, cy = int(eff["x"]), int(eff["y"])
                lift_y = int(cy - (1.0 - ratio) * 55)
                pygame.draw.ellipse(surface, YELLOW, (cx - eff["r"], lift_y - 6, eff["r"] * 2, 12), max(1, int(4 * ratio)))
                pygame.draw.ellipse(surface, WHITE, (cx - int(eff["r"] * 0.7), lift_y - 4, int(eff["r"] * 1.4), 8), max(1, int(2 * ratio)))

        mx, my = mouse_pos
        ang = math.atan2(my - self.y, mx - self.x)
        if self.aiming_skill == "S1":
            ex = self.x + math.cos(ang) * (4.5 * SCALE)
            ey = self.y + math.sin(ang) * (4.5 * SCALE)
            pygame.draw.line(surface, RED, (self.x, self.y), (ex, ey), 4)
            pygame.draw.circle(surface, ORANGE, (int(ex), int(ey)), int(3.5 * SCALE), 1)
        elif self.aiming_skill == "S2":
            steps = 5 if self.stacks < 40 else (6 if self.stacks < 120 else (8 if self.stacks < 250 else 10))
            ex = self.x + math.cos(ang) * (steps * SCALE)
            ey = self.y + math.sin(ang) * (steps * SCALE)
            pygame.draw.line(surface, YELLOW, (self.x, self.y), (ex, ey), 3)
            pygame.draw.circle(surface, YELLOW, (int(ex), int(ey)), int(2.8 * SCALE), 2)
        elif self.aiming_skill == "S3":
            jump_dist = min(4.5 * SCALE, math.hypot(mx - self.x, my - self.y))
            tx = self.x + math.cos(ang) * jump_dist
            ty = self.y + math.sin(ang) * jump_dist
            pygame.draw.line(surface, PURPLE, (self.x, self.y), (tx, ty), 2)
            pygame.draw.circle(surface, PURPLE, (int(tx), int(ty)), int(1.8 * SCALE), 2)
        elif self.s4_aiming:
            ex = self.x + math.cos(ang) * (24.0 * SCALE)
            ey = self.y + math.sin(ang) * (24.0 * SCALE)
            pygame.draw.line(surface, ORANGE, (self.x, self.y), (ex, ey), 5)
            pygame.draw.circle(surface, YELLOW, (int(ex), int(ey)), int(3.2 * SCALE), 2)

        atk_prog = 1.0 - (self.swing_anim_timer / max(0.01, self.swing_anim_dur)) if self.swing_anim_timer > 0 else 0.0
        pose = (
            "spin" if (self.s4_spin_timer > 0 or self.dash_mode == "S2") else
            "dash" if self.dash_mode == "S1" else None
        )
        draw_chibi_hero_model(
            surface, self, "WUKONG", self.staff_angle,
            is_moving=getattr(self, "_is_moving", False),
            attack_prog=atk_prog, skill_pose=pose
        )

        stk_txt = font_sm.render(f"STK: {self.stacks}", True, YELLOW)
        surface.blit(stk_txt, (self.x - stk_txt.get_width() // 2, self.y - self.radius - 24))
