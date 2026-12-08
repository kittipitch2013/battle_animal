# ================= shadow.py (ส่วนที่ 1 / 4) =================
import pygame
import math
import random
from settings import *
from hero_model_system import draw_chibi_hero_model


class Shadow:
    def __init__(self, x, y, dmg_bonus_pct=0.0, hp_bonus_pct=0.0):
        self.x = x
        self.y = y
        self.radius = 20
        self.lv = 1
        self.tree_dmg_bonus = dmg_bonus_pct

        self.max_hp = 900.0 * (1.0 + hp_bonus_pct)
        self.hp = self.max_hp
        self.max_ep = 250.0
        self.ep = 250.0
        self.base_speed = 140

        self.aa_range = 3 * SCALE
        self.aa_cd = 0.0
        self.aa_base_interval = 1.0
        self.locked_target = None
        self.passive_timer = 5.0
        self.passive_ready = True
        self.passive_slash_timer = 0.0
        self.passive_slash_angle = 0.0
        self.invuln_timer = 0.0

        self.s1_cd = 0.0
        self.s1_step = 0
        self.s1_window_timer = 0.0
        self.clone_pos = None
        self.s1_dash_start = (0, 0)
        self.s1_dash_end = (0, 0)
        self.s1_dash_timer = 0.0
        self.s1_aiming = False

        self.s2_cd = 0.0
        self.s2_aiming = False
        self.s2_stab_timer = 0.0
        self.s2_stab_start = (0, 0)
        self.s2_stab_end = (0, 0)

        self.s3_cd = 0.0
        self.s3_active_timer = 0.0
        self.s3_tick_timer = 0.0
        self.s3_angle = 0.0

        self.s4_cd = 0.0
        self.s4_aiming = False
        self.s4_slashes_left = 0
        self.s4_slash_timer = 0.0
        self.s4_center = (0, 0)
        self.s4_star_lines = []

        # ตัวแปรควบคุมแอนิเมชันมีดคู่และเอฟเฟกต์เงา
        self.anim_time = 0.0
        self.facing_angle = 0.0
        self.dagger_swing_timer = 0.0
        self.effects = []
        self.shadow_sparks = []

    def get_damage_multiplier(self):
        return 1.0 + self.tree_dmg_bonus

    def spawn_shadow_sparks(self, x, y, count=10, col=CYAN, spd_min=60, spd_max=200):
        for _ in range(count):
            a = random.uniform(0, math.pi * 2)
            spd = random.uniform(spd_min, spd_max)
            self.shadow_sparks.append({
                "x": x, "y": y,
                "vx": math.cos(a) * spd,
                "vy": math.sin(a) * spd,
                "r": random.randint(2, 5),
                "timer": random.uniform(0.2, 0.45),
                "max_t": 0.45,
                "col": col
            })

    def take_damage(self, amount):
        if self.invuln_timer <= 0:
            self.hp = max(0, self.hp - amount)
            self.invuln_timer = 0.6

    def is_cc_immune(self):
        return getattr(self, "cc_immune_timer", 0.0) > 0

    def apply_stun(self, duration, damage_texts=None):
        if self.is_cc_immune():
            if damage_texts is not None:
                damage_texts.append(DamageText(self.x, self.y - 25, "IMMUNE", YELLOW))
            return

        self.stun_timer = max(getattr(self, "stun_timer", 0.0), duration)
        for attr in ("s1_active_timer", "s1_punches_left", "s1_shots_left", "s2_charging",
                     "s2_active_timer", "s3_active_timer", "s4_active_timer", "s4_dash_timer",
                     "s4_slashes_left", "s4_aiming"):
            if hasattr(self, attr):
                setattr(self, attr, False if isinstance(getattr(self, attr), bool) else 0)

    def apply_slow(self, duration):
        if self.is_cc_immune():
            return
        self.slow_timer = max(getattr(self, "slow_timer", 0.0), duration)
# ================= shadow.py (ส่วนที่ 2 / 4) =================
    def update(self, dt, keys, mouse_pos, enemies, damage_texts):
        mx, my = mouse_pos
        self.anim_time += dt
        self.ep = min(self.max_ep, self.ep + 2.0 * dt)

        if self.invuln_timer > 0: self.invuln_timer -= dt
        if self.aa_cd > 0: self.aa_cd -= dt
        if self.s1_cd > 0: self.s1_cd -= dt
        if self.s2_cd > 0: self.s2_cd -= dt
        if self.s3_cd > 0: self.s3_cd -= dt
        if self.s4_cd > 0: self.s4_cd -= dt
        if self.passive_slash_timer > 0: self.passive_slash_timer -= dt
        if self.s1_dash_timer > 0: self.s1_dash_timer -= dt
        if self.s2_stab_timer > 0: self.s2_stab_timer -= dt
        if self.dagger_swing_timer > 0: self.dagger_swing_timer -= dt

        if not self.passive_ready:
            self.passive_timer -= dt
            if self.passive_timer <= 0:
                self.passive_ready = True

        if self.s1_step > 0:
            self.s1_window_timer -= dt
            if self.s1_window_timer <= 0:
                self.s1_step = 0
                self.s1_aiming = False
                self.clone_pos = None
                self.s1_cd = 8.0

        if self.s3_active_timer <= 0:
            move_x, move_y = 0, 0
            if keys[pygame.K_w]: move_y -= 1
            if keys[pygame.K_s]: move_y += 1
            if keys[pygame.K_a]: move_x -= 1
            if keys[pygame.K_d]: move_x += 1

            self._is_moving = (move_x != 0 or move_y != 0)
            if self._is_moving:
                length = math.hypot(move_x, move_y)
                self.x = max(self.radius, min(WIDTH - self.radius, self.x + (move_x / length) * self.base_speed * dt))
                self.y = max(self.radius, min(HEIGHT - self.radius, self.y + (move_y / length) * self.base_speed * dt))

        self.locked_target = None
        min_dist = self.aa_range
        for e in enemies:
            d = math.hypot(e.x - self.x, e.y - self.y)
            if d <= min_dist:
                min_dist = d
                self.locked_target = e

        if self.s3_active_timer > 0:
            self.facing_angle = math.atan2(my - self.y, mx - self.x)
        elif self.locked_target is not None:
            self.facing_angle = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
        else:
            self.facing_angle = math.atan2(my - self.y, mx - self.x)

        # สกิล 3: ซอยมีดคู่รัวเร็ว 2.0 วินาที (ฟันทุก 0.2 วิ จบคอมโบไวขึ้น) + Slow + ดูดเลือด 25%
        if self.s3_active_timer > 0:
            self.s3_active_timer -= dt
            self.s3_tick_timer -= dt
            self.s3_angle = math.atan2(my - self.y, mx - self.x)
            if self.s3_tick_timer <= 0:
                self.s3_tick_timer = 0.2
                dmg = (420 + self.lv * 140) * self.get_damage_multiplier()

                reach = 5.5 * SCALE
                total_dmg_dealt = 0.0
                for e in enemies:
                    dist = math.hypot(e.x - self.x, e.y - self.y)
                    if dist <= reach + e.radius:
                        e_ang = math.atan2(e.y - self.y, e.x - self.x)
                        diff = (e_ang - self.s3_angle + math.pi) % (2 * math.pi) - math.pi
                        if abs(diff) <= 0.6:
                            e.take_damage(dmg, damage_texts, CYAN)
                            e.apply_slow(1.5)
                            total_dmg_dealt += dmg
                            self.spawn_shadow_sparks(e.x, e.y, count=5, col=CYAN)
                if total_dmg_dealt > 0:
                    heal_amt = total_dmg_dealt * 0.20
                    self.hp = min(self.max_hp, self.hp + heal_amt)
                    damage_texts.append(DamageText(self.x, self.y - 15, heal_amt, GREEN))

        # สกิล 4: ค่ายกลดาว 5 แฉกสังหาร
        if self.s4_slashes_left > 0:
            self.s4_slash_timer -= dt
            if self.s4_slash_timer <= 0:
                self.s4_slash_timer = 0.14
                self.s4_slashes_left -= 1
                cx, cy = self.s4_center
                r = 4.5 * SCALE
                idx = 4 - self.s4_slashes_left
                ang1 = (idx * 2 * math.pi / 5) - math.pi / 2
                ang2 = (((idx + 2) % 5) * 2 * math.pi / 5) - math.pi / 2
                p1 = (cx + math.cos(ang1) * r, cy + math.sin(ang1) * r)
                p2 = (cx + math.cos(ang2) * r, cy + math.sin(ang2) * r)
                self.s4_star_lines.append((p1, p2))
                self.x, self.y = p2
                self.facing_angle = math.atan2(p2[1] - p1[1], p2[0] - p1[0])

                # ทิ้งเงาร่างแยกไว้ที่จุดปลายดาว + ประกายไฟสีทอง
                self.effects.append({"type": "afterimage", "x": p1[0], "y": p1[1], "timer": 0.45, "max_t": 0.45, "col": YELLOW})
                self.spawn_shadow_sparks(p2[0], p2[1], count=8, col=YELLOW)

                dmg = (950 + self.lv * 260) * self.get_damage_multiplier()
                for e in enemies:
                    if math.hypot(e.x - cx, e.y - cy) <= r + e.radius:
                        e.take_damage(dmg, damage_texts, YELLOW, is_crit=True)

                if self.s4_slashes_left == 0:
                    self.x, self.y = cx, cy
                    self.effects.append({"type": "star_nova", "x": cx, "y": cy, "r": r, "timer": 0.5, "max_t": 0.5})
                    self.spawn_shadow_sparks(cx, cy, count=22, col=YELLOW, spd_min=90, spd_max=280)

        for eff in self.effects[:]:
            eff["timer"] -= dt
            if eff["timer"] <= 0:
                self.effects.remove(eff)

        for sp in self.shadow_sparks[:]:
            sp["x"] += sp["vx"] * dt
            sp["y"] += sp["vy"] * dt
            sp["timer"] -= dt
            if sp["timer"] <= 0:
                self.shadow_sparks.remove(sp)
# ================= shadow.py (ส่วนที่ 3 / 4) =================
    # === [แก้เฉพาะฟังก์ชัน basic_attack ใน shadow.py ส่วนที่ 3 / 4] ===
    def basic_attack(self, damage_texts, enemies=None):
        if self.aa_cd <= 0:
            if self.locked_target is None and not self.passive_ready:
                return

            self.aa_cd = self.aa_base_interval
            self.dagger_swing_timer = 0.22

            if self.locked_target is not None:
                ang = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
            else:
                ang = self.facing_angle

            if self.passive_ready and enemies is not None:

                self.passive_ready = False
                self.passive_timer = 5.0
                self.passive_slash_timer = 0.32
                self.passive_slash_angle = ang
                dmg = (950 + self.lv * 240) * self.get_damage_multiplier()
                aoe_r = 4.5 * SCALE
                self.spawn_shadow_sparks(self.x + math.cos(ang) * 50, self.y + math.sin(ang) * 50, count=14, col=YELLOW)
                for e in enemies:
                    if math.hypot(e.x - self.x, e.y - self.y) <= aoe_r + e.radius:
                        e_ang = math.atan2(e.y - self.y, e.x - self.x)
                        diff = (e_ang - ang + math.pi) % (2 * math.pi) - math.pi
                        if abs(diff) <= math.pi / 2:
                            e.take_damage(dmg, damage_texts, YELLOW, is_crit=True)
            elif self.locked_target is not None:
                dmg = (480 + self.lv * 150) * self.get_damage_multiplier()
                self.locked_target.take_damage(dmg, damage_texts, WHITE)
                self.effects.append(
                    {"type": "twin_cut", "x": self.locked_target.x, "y": self.locked_target.y, "timer": 0.24,
                     "max_t": 0.24, "col": PURPLE})
                self.spawn_shadow_sparks(self.locked_target.x, self.locked_target.y, count=8, col=PURPLE)

    def _dash_and_stun(self, mouse_pos, dist_units, enemies, damage_texts):
        mx, my = mouse_pos
        ang = math.atan2(my - self.y, mx - self.x)
        dist_px = dist_units * SCALE
        sx, sy = self.x, self.y
        ex = max(self.radius, min(WIDTH - self.radius, sx + math.cos(ang) * dist_px))
        ey = max(self.radius, min(HEIGHT - self.radius, sy + math.sin(ang) * dist_px))
        self.x, self.y = ex, ey
        self.s1_dash_start = (sx, sy)
        self.s1_dash_end = (ex, ey)
        self.s1_dash_timer = 0.28
        self.dagger_swing_timer = 0.25

        for step in (0.25, 0.5, 0.75):
            gx = sx + (ex - sx) * step
            gy = sy + (ey - sy) * step
            self.effects.append({"type": "afterimage", "x": gx, "y": gy, "timer": 0.28, "max_t": 0.28, "col": CYAN})
        self.spawn_shadow_sparks(ex, ey, count=10, col=CYAN)

        dmg = (620 + self.lv * 180) * self.get_damage_multiplier()
        hit_set = set()
        for i in range(15):
            t = i / 14
            px = sx + (ex - sx) * t
            py = sy + (ey - sy) * t
            for e in enemies:
                if e not in hit_set and math.hypot(e.x - px, e.y - py) <= self.radius + e.radius + 18:
                    hit_set.add(e)
                    e.take_damage(dmg, damage_texts, CYAN, is_crit=True)
                    e.apply_stun(1.0)

    def start_aim_skill_1(self):
        if self.s1_step == 0 and self.s1_cd <= 0 and self.ep >= 25:
            self.s1_aiming = True
        elif self.s1_step in (1, 2):
            self.s1_aiming = True
        elif self.s1_step == 3:
            if self.clone_pos is not None:
                old_x, old_y = self.x, self.y
                self.x, self.y = self.clone_pos
                self.effects.append(
                    {"type": "blink_swap", "x1": old_x, "y1": old_y, "x2": self.x, "y2": self.y, "timer": 0.35,
                     "max_t": 0.35})
                self.spawn_shadow_sparks(self.x, self.y, count=16, col=CYAN)
            self.clone_pos = None
            self.s1_step = 0
            self.s1_cd = 8.0

    def release_skill_1(self, mouse_pos, enemies, damage_texts):
        if self.s1_aiming:
            self.s1_aiming = False
            if self.s1_step == 0 and self.s1_cd <= 0 and self.ep >= 25:
                self.ep -= 25
                self.clone_pos = (self.x, self.y)
                self.s1_step = 1
                self.s1_window_timer = 5.0
                self._dash_and_stun(mouse_pos, 5.0, enemies, damage_texts)
            elif self.s1_step == 1:
                self.s1_step = 2
                self.s1_window_timer = 4.5
                self._dash_and_stun(mouse_pos, 5.5, enemies, damage_texts)
            elif self.s1_step == 2:
                self.s1_step = 3
                self.s1_window_timer = 4.0
                self._dash_and_stun(mouse_pos, 6.0, enemies, damage_texts)
            elif self.s1_step == 3:
                if self.clone_pos is not None:
                    old_x, old_y = self.x, self.y
                    self.x, self.y = self.clone_pos
                    self.effects.append(
                        {"type": "blink_swap", "x1": old_x, "y1": old_y, "x2": self.x, "y2": self.y, "timer": 0.35,
                         "max_t": 0.35})
                    self.spawn_shadow_sparks(self.x, self.y, count=16, col=CYAN)
                self.clone_pos = None
                self.s1_step = 0
                self.s1_cd = 8.0

            elif self.s1_step == 3:
                if self.clone_pos is not None:
                    old_x, old_y = self.x, self.y
                    self.x, self.y = self.clone_pos
                    self.effects.append(
                        {"type": "blink_swap", "x1": old_x, "y1": old_y, "x2": self.x, "y2": self.y, "timer": 0.35,
                         "max_t": 0.35})
                    self.spawn_shadow_sparks(self.x, self.y, count=16, col=CYAN)
                self.clone_pos = None
                self.s1_step = 0
                self.s1_cd = 8.0

    def start_aim_skill_2(self):
        if self.s2_cd <= 0 and self.ep >= 30:
            self.s2_aiming = True

    def release_skill_2(self, mouse_pos, enemies, damage_texts):
        if self.s2_aiming:
            self.s2_aiming = False
            if self.s2_cd <= 0 and self.ep >= 30:
                self.ep -= 30
                self.s2_cd = 7.0
                mx, my = mouse_pos
                ang = math.atan2(my - self.y, mx - self.x)
                reach = 5 * SCALE
                ex = self.x + math.cos(ang) * reach
                ey = self.y + math.sin(ang) * reach
                self.s2_stab_start = (self.x, self.y)
                self.s2_stab_end = (ex, ey)
                self.s2_stab_timer = 0.28
                self.dagger_swing_timer = 0.25

                self.effects.append({"type": "pierce_ring", "x": ex, "y": ey, "timer": 0.32, "max_t": 0.32, "col": ORANGE})
                self.spawn_shadow_sparks(ex, ey, count=14, col=ORANGE)

                dmg = (1000 + self.lv * 150) * self.get_damage_multiplier()
                for i in range(11):
                    t = i / 10
                    px = self.x + (ex - self.x) * t
                    py = self.y + (ey - self.y) * t
                    for e in enemies:
                        if math.hypot(e.x - px, e.y - py) <= e.radius + 20:
                            e.take_damage(dmg, damage_texts, ORANGE, is_crit=True)
                            e.apply_stun(1.25)

    def cast_skill_3(self):
        if self.s3_cd <= 0 and self.ep >= 40:
            self.ep -= 40
            self.s3_cd = 10.0
            self.s3_active_timer = 2.0
            self.s3_tick_timer = 0.0

    def execute_skill_4(self, target_pos, enemies, damage_texts):
        if self.s4_cd <= 0 and self.ep >= 65:
            self.ep -= 65
            self.s4_cd = 20.0
            self.s4_aiming = False
            self.invuln_timer = 5.0
            self.s4_slashes_left = 5
            self.s4_slash_timer = 0.0
            self.s4_star_lines.clear()

            tx, ty = target_pos
            max_dist = 8 * SCALE
            dx, dy = tx - self.x, ty - self.y
            dist = math.hypot(dx, dy)
            if dist > max_dist:
                self.s4_center = (self.x + (dx / dist) * max_dist, self.y + (dy / dist) * max_dist)
            else:
                self.s4_center = (tx, ty)
# ================= shadow.py (ส่วนที่ 4 / 4) =================
    def _draw_shadow_daggers(self, surface):
        # วาดมีดคู่เงาที่มือซ้ายและมือขวา
        swing_off = math.sin((1.0 - self.dagger_swing_timer / 0.25) * math.pi) * 1.1 if self.dagger_swing_timer > 0 else 0.0
        glow_col = YELLOW if self.passive_ready else (0, 210, 190)

        for idx, side in enumerate((-1, 1)):
            # สลับจังหวะซอยมีดรัวๆ เมื่อเปิดสกิล 3
            rapid_thrust = math.sin(self.anim_time * 38.0 + idx * math.pi) * 14 if self.s3_active_timer > 0 else 0.0
            hand_ang = self.facing_angle + side * (0.65 - swing_off * 0.4)
            blade_ang = self.facing_angle + side * (0.25 - swing_off * 0.6)

            hx = self.x + math.cos(hand_ang) * (self.radius + 2 + rapid_thrust)
            hy = self.y + math.sin(hand_ang) * (self.radius + 2 + rapid_thrust)

            blade_len = 34 if (self.passive_ready or self.s3_active_timer > 0) else 28
            tip = (hx + math.cos(blade_ang) * blade_len, hy + math.sin(blade_ang) * blade_len)
            perp = blade_ang + math.pi / 2
            b1 = (hx + math.cos(perp) * 4, hy + math.sin(perp) * 4)
            b2 = (hx - math.cos(perp) * 4, hy - math.sin(perp) * 4)

            pygame.draw.line(surface, glow_col, (hx, hy), tip, 7)
            pygame.draw.polygon(surface, WHITE, [b1, tip, b2])
            pygame.draw.circle(surface, BLACK, (int(hx), int(hy)), 4)

    def _draw_shadow_effects(self, surface):
        # วาดร่างแยกเงา (Clone)
        if self.clone_pos is not None:
            cx, cy = int(self.clone_pos[0]), int(self.clone_pos[1])
            pulse = 1.0 + math.sin(self.anim_time * 10.0) * 0.12
            pygame.draw.circle(surface, (40, 150, 180), (cx, cy), int(self.radius * pulse), 3)
            pygame.draw.circle(surface, CYAN, (cx, cy), int(self.radius * 0.6), 2)
            # เส้นใยเงาเชื่อมตัวจริงกับร่างแยก
            pygame.draw.line(surface, (40, 120, 140), (self.x, self.y), (cx, cy), 1)
            c_txt = font_sm.render("CLONE", True, CYAN)
            surface.blit(c_txt, (cx - c_txt.get_width() // 2, cy - 35))

        # เอฟเฟกต์พุ่งสกิล 1 และ แทงสกิล 2
        if self.s1_dash_timer > 0:
            r_dash = self.s1_dash_timer / 0.28
            pygame.draw.line(surface, CYAN, self.s1_dash_start, self.s1_dash_end, max(2, int(14 * r_dash)))
            pygame.draw.line(surface, WHITE, self.s1_dash_start, self.s1_dash_end, max(1, int(5 * r_dash)))

        if self.s2_stab_timer > 0:
            r_stab = self.s2_stab_timer / 0.28
            pygame.draw.line(surface, ORANGE, self.s2_stab_start, self.s2_stab_end, max(2, int(18 * r_stab)))
            pygame.draw.line(surface, WHITE, self.s2_stab_start, self.s2_stab_end, max(1, int(6 * r_stab)))

        # คลื่นดาบเงา Passive 3 ชั้น
        if self.passive_slash_timer > 0:
            r_pas = self.passive_slash_timer / 0.32
            expand = 1.0 + (1.0 - r_pas) * 0.2
            for mult_r, col, thick in [(1.0, YELLOW, 9), (0.86, CYAN, 5), (0.72, WHITE, 3)]:
                r = int(4.5 * SCALE * mult_r * expand)
                rect = pygame.Rect(int(self.x - r), int(self.y - r), r * 2, r * 2)
                pygame.draw.arc(surface, col, rect, -self.passive_slash_angle - math.pi / 2,
                                -self.passive_slash_angle + math.pi / 2, max(1, int(thick * r_pas)))

        # เส้นดาว 5 แฉกสกิล 4 (ซ้อนสีทองและสีขาว)
        if self.s4_slashes_left > 0 or len(self.s4_star_lines) > 0:
            if self.s4_slashes_left > 0:
                for p1, p2 in self.s4_star_lines:
                    pygame.draw.line(surface, ORANGE, p1, p2, 9)
                    pygame.draw.line(surface, YELLOW, p1, p2, 5)
                    pygame.draw.line(surface, WHITE, p1, p2, 2)

        for eff in self.effects:
            ratio = max(0.0, eff["timer"] / eff.get("max_t", 0.3))
            etype = eff["type"]
            if etype == "afterimage":
                a_surf = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
                pygame.draw.circle(a_surf, (*eff["col"], int(120 * ratio)), (self.radius, self.radius), self.radius)
                surface.blit(a_surf, (int(eff["x"] - self.radius), int(eff["y"] - self.radius)))
            elif etype == "twin_cut":
                cx, cy = int(eff["x"]), int(eff["y"])
                sz = int(22 * (1.2 - 0.3 * ratio))
                pygame.draw.line(surface, CYAN, (cx - sz, cy - sz), (cx + sz, cy + sz), max(1, int(5 * ratio)))
                pygame.draw.line(surface, WHITE, (cx - sz, cy + sz), (cx + sz, cy - sz), max(1, int(4 * ratio)))
            elif etype == "pierce_ring":
                cx, cy = int(eff["x"]), int(eff["y"])
                cur_r = int(55 * (1.2 - 0.6 * ratio))
                pygame.draw.circle(surface, ORANGE, (cx, cy), cur_r, max(2, int(7 * ratio)))
                pygame.draw.circle(surface, WHITE, (cx, cy), int(cur_r * 0.65), max(1, int(4 * ratio)))
            elif etype == "blink_swap":
                pygame.draw.line(surface, CYAN, (eff["x1"], eff["y1"]), (eff["x2"], eff["y2"]), max(2, int(10 * ratio)))
                pygame.draw.circle(surface, WHITE, (int(eff["x2"]), int(eff["y2"])), int(45 * (1.1 - 0.5 * ratio)), 3)
            elif etype == "star_nova":
                cx, cy = int(eff["x"]), int(eff["y"])
                r1 = int(eff["r"] * (1.1 - 0.4 * ratio))
                pygame.draw.circle(surface, YELLOW, (cx, cy), r1, max(2, int(8 * ratio)))
                pygame.draw.circle(surface, WHITE, (cx, cy), int(r1 * 0.6), max(1, int(4 * ratio)))

        for sp in self.shadow_sparks:
            ratio = max(0.0, sp["timer"] / sp["max_t"])
            pygame.draw.circle(surface, sp["col"], (int(sp["x"]), int(sp["y"])), max(1, int(sp["r"] * ratio)))

    def draw(self, surface, mouse_pos):
        mx, my = mouse_pos
        pygame.draw.circle(surface, (45, 45, 55), (int(self.x), int(self.y)), int(self.aa_range), 1)

        if self.s1_aiming:
            dist_u = 5.0 if self.s1_step == 0 else (5.5 if self.s1_step == 1 else 6.0)
            reach = int(dist_u * SCALE)
            pygame.draw.circle(surface, CYAN, (int(self.x), int(self.y)), reach, 1)
            ang = math.atan2(my - self.y, mx - self.x)
            ex = self.x + math.cos(ang) * reach
            ey = self.y + math.sin(ang) * reach
            pygame.draw.line(surface, CYAN, (self.x, self.y), (ex, ey), 5)
            pygame.draw.circle(surface, CYAN, (int(ex), int(ey)), 10, 2)

        if self.s2_aiming:
            reach = int(5 * SCALE)
            pygame.draw.circle(surface, ORANGE, (int(self.x), int(self.y)), reach, 1)
            ang = math.atan2(my - self.y, mx - self.x)
            ex = self.x + math.cos(ang) * reach
            ey = self.y + math.sin(ang) * reach
            pygame.draw.line(surface, ORANGE, (self.x, self.y), (ex, ey), 5)
            pygame.draw.circle(surface, ORANGE, (int(ex), int(ey)), 10, 2)

        if self.s4_aiming:
            max_r = int(8 * SCALE)
            pygame.draw.circle(surface, YELLOW, (int(self.x), int(self.y)), max_r, 1)
            dx, dy = mx - self.x, my - self.y
            dist = math.hypot(dx, dy)
            aim_x = self.x + (dx / dist) * max_r if dist > max_r else mx
            aim_y = self.y + (dy / dist) * max_r if dist > max_r else my
            pygame.draw.circle(surface, YELLOW, (int(aim_x), int(aim_y)), int(4.5 * SCALE), 2)

        self._draw_shadow_effects(surface)

        if self.s3_active_timer > 0:
            ang = math.atan2(my - self.y, mx - self.x)
            reach = 5.5 * SCALE
            p_left = (self.x + math.cos(ang - 0.55) * reach, self.y + math.sin(ang - 0.55) * reach)
            p_right = (self.x + math.cos(ang + 0.55) * reach, self.y + math.sin(ang + 0.55) * reach)
            pygame.draw.line(surface, (40, 120, 140), (self.x, self.y), p_left, 1)
            pygame.draw.line(surface, (40, 120, 140), (self.x, self.y), p_right, 1)

            for _ in range(7):
                rand_ang = ang + random.uniform(-0.5, 0.5)
                rand_len = random.uniform(0.65, 1.05) * reach
                start_offset = random.uniform(10, 35)
                sx = self.x + math.cos(rand_ang) * start_offset
                sy = self.y + math.sin(rand_ang) * start_offset
                ex = self.x + math.cos(rand_ang) * rand_len
                ey = self.y + math.sin(rand_ang) * rand_len
                blade_col = random.choice([CYAN, WHITE, (150, 255, 255)])
                pygame.draw.line(surface, blade_col, (sx, sy), (ex, ey), random.randint(2, 4))
                pygame.draw.circle(surface, WHITE, (int(ex), int(ey)), 3)

        if self.invuln_timer > 0:
            pygame.draw.circle(surface, YELLOW, (int(self.x), int(self.y)), self.radius + 7, 3)

        atk_prog = (
            1.0 - (self.dagger_swing_timer / 0.25) if self.dagger_swing_timer > 0 else
            ((self.anim_time * 6.0) % 1.0 if self.s3_active_timer > 0 else 0.0)
        )
        pose = (
            "ult" if self.s4_slashes_left > 0 else
            "dash" if (self.s1_dash_timer > 0 or self.s2_stab_timer > 0) else
            "spin" if self.s3_active_timer > 0 else None
        )
        draw_chibi_hero_model(
            surface, self, "SHADOW", self.facing_angle,
            is_moving=getattr(self, "_is_moving", False),
            attack_prog=atk_prog, skill_pose=pose
        )


        if self.locked_target is not None:
            tx, ty = int(self.locked_target.x), int(self.locked_target.y)
            pygame.draw.circle(surface, YELLOW, (tx, ty), self.locked_target.radius + 6, 2)

        status = "PASSIVE READY!" if self.passive_ready else f"Passive: {self.passive_timer:.1f}s"
        p_txt = font_sm.render(status, True, YELLOW if self.passive_ready else GRAY)
        surface.blit(p_txt, (self.x - p_txt.get_width() // 2, self.y - 42))
