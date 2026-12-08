# ================= lancer.py (ส่วนที่ 1 / 5) =================
import pygame
import math
import random
from settings import *
from hero_model_system import draw_chibi_hero_model


class Lancer:
    def __init__(self, x, y, dmg_bonus=0.0, hp_bonus=0.0):
        self.x = x
        self.y = y
        self.radius = 20
        self.lv = 1
        self.base_dmg_bonus = dmg_bonus

        self.max_hp = 1250.0 * (1.0 + hp_bonus)
        self.hp = self.max_hp
        self.max_ep = 300.0
        self.ep = self.max_ep
        self.base_speed = 205
        self.invuln_timer = 0.0

        self.aa_range = 3.0 * SCALE
        self.aa_arc = math.radians(45)
        self.aa_cd = 0.0
        self.aa_base_interval = 1.0
        self.locked_target = None

        self.s1_cd = 0.0
        self.s1_buff_timer = 0.0
        self.s1_spin_timer = 0.0

        self.s2_cd = 0.0
        self.aiming_skill = None
        self.s2_spear = None

        self.s3_cd = 0.0
        self.s3_thrusts_left = 0
        self.s3_thrust_timer = 0.0
        self.s3_angle = 0.0

        self.s4_cd = 0.0
        self.s4_range = 8.5 * SCALE
        self.s4_target = None
        self.s4_aiming = False

        # ตัวแปรแอนิเมชันหอกและเอฟเฟกต์
        self.anim_time = 0.0
        self.facing_angle = 0.0
        self.thrust_anim_timer = 0.0
        self.spear_angle = 0.0
        self.effects = []
        self.sparks = []

    def get_damage_multiplier(self):
        # Passive: ทุก 1% เลือดที่ลด = +2% ดาเมจ
        missing_pct = max(0.0, (1.0 - (self.hp / max(1.0, self.max_hp))) * 100.0)
        passive_bonus = missing_pct * 0.02
        return 1.0 + self.base_dmg_bonus + passive_bonus

    def get_current_aa_interval(self):
        aspd_mult = 1.0 + (2.50 if self.s1_buff_timer > 0 else 0.0)
        return self.aa_base_interval / aspd_mult

    def spawn_sparks(self, x, y, count=10, col=RED, spd_min=60, spd_max=200):
        for _ in range(count):
            a = random.uniform(0, math.pi * 2)
            spd = random.uniform(spd_min, spd_max)
            self.sparks.append({
                "x": x, "y": y,
                "vx": math.cos(a) * spd,
                "vy": math.sin(a) * spd,
                "r": random.randint(2, 5),
                "timer": random.uniform(0.18, 0.4),
                "max_t": 0.4,
                "col": col
            })

    def take_damage(self, amount):
        if self.invuln_timer <= 0:
            self.hp = max(0.0, self.hp - amount)
            self.invuln_timer = 0.35

    def _find_nearest_enemy(self, enemies, max_range):
        best = None
        min_d = max_range
        for e in enemies:
            d = math.hypot(e.x - self.x, e.y - self.y) - e.radius
            if d <= min_d:
                min_d = d
                best = e
        return best

    def _angle_diff(self, a, b):
        return (a - b + math.pi) % (2 * math.pi) - math.pi
# ================= lancer.py (ส่วนที่ 2 / 5) =================
    def _deal_damage_with_lifesteal(self, enemy, dmg, damage_texts, col=WHITE, is_crit=False, dmg_type="physical"):
        dealt = enemy.take_damage(dmg, damage_texts, col, is_crit, dmg_type)
        if self.s1_buff_timer > 0 and dealt > 0:
            heal_amt = dealt * 0.20
            self.hp = min(self.max_hp, self.hp + heal_amt)
        return dealt

    def basic_attack(self, damage_texts, enemies):
        if self.aa_cd > 0 or self.s1_spin_timer > 0 or self.s3_thrusts_left > 0:
            return
        target = self._find_nearest_enemy(enemies, self.aa_range)
        if not target:
            return

        self.aa_cd = self.get_current_aa_interval()
        self.thrust_anim_timer = 0.2
        ang = math.atan2(target.y - self.y, target.x - self.x)
        self.facing_angle = ang

        dmg = (200 + self.lv * 80) * self.get_damage_multiplier()
        for e in enemies:
            if math.hypot(e.x - self.x, e.y - self.y) <= self.aa_range + e.radius:
                if abs(self._angle_diff(math.atan2(e.y - self.y, e.x - self.x), ang)) <= self.aa_arc / 2:
                    self._deal_damage_with_lifesteal(e, dmg, damage_texts, WHITE, self.s1_buff_timer > 0, "physical")
                    self.spawn_sparks(e.x, e.y, count=6, col=RED)

        self.effects.append({
            "type": "spear_cone", "x": self.x, "y": self.y,
            "ang": ang, "r": self.aa_range, "arc": self.aa_arc, "timer": 0.2, "max_t": 0.2, "col": RED
        })

    def cast_skill_1(self, enemies, damage_texts):
        if self.s1_cd > 0 or self.ep < 20:
            return
        self.ep -= 20
        self.s1_cd = 8.0
        self.s1_buff_timer = 3.0
        self.s1_spin_timer = 0.45

        spin_r = 2.2 * SCALE
        # ควงหอก 2 รอบ สร้าง True Damage 250 ต่อรอบ (รวม 2 รอบ)
        for _ in range(2):
            for e in enemies:
                if math.hypot(e.x - self.x, e.y - self.y) <= spin_r + e.radius:
                    e.take_damage(250.0, damage_texts, YELLOW, True, "true")
                    self.hp = min(self.max_hp, self.hp + 250.0 * 0.20)

        self.effects.append({"type": "spin_nova", "x": self.x, "y": self.y, "r": spin_r, "timer": 0.45, "max_t": 0.45})
        self.spawn_sparks(self.x, self.y, count=22, col=YELLOW, spd_min=90, spd_max=260)

    def toggle_aim(self, skill_name, cd, ep_cost):
        if cd <= 0 and self.ep >= ep_cost:
            self.aiming_skill = None if self.aiming_skill == skill_name else skill_name

    def execute_aimed_skill(self, mouse_pos):
        mx, my = mouse_pos
        ang = math.atan2(my - self.y, mx - self.x)

        if self.aiming_skill == "S2" and self.s2_cd <= 0 and self.ep >= 20 and self.s2_spear is None:
            self.ep -= 20
            self.s2_cd = 8.0
            self.s2_spear = {
                "x": self.x, "y": self.y, "ang": ang,
                "speed": 780, "dist": 0.0, "max_dist": 8.0 * SCALE,
                "returning": False, "hit_out": set(), "hit_back": set(), "trail": []
            }
            self.spawn_sparks(self.x + math.cos(ang) * 24, self.y + math.sin(ang) * 24, count=10, col=CYAN)

        elif self.aiming_skill == "S3" and self.s3_cd <= 0 and self.ep >= 20:
            self.ep -= 20
            self.s3_cd = 12.0
            self.s3_thrusts_left = 5
            self.s3_thrust_timer = 0.0
            self.s3_angle = ang

        self.aiming_skill = None

    def cast_skill_4(self, enemies, damage_texts):
        if self.s4_cd > 0 or self.ep < 80:
            return
        target = self._find_nearest_enemy(enemies, self.s4_range)
        if not target:
            return

        self.ep -= 80
        self.s4_cd = 35.0
        self.s4_aiming = False
        self.aiming_skill = None
        self.invuln_timer = max(self.invuln_timer, 0.6)

        old_x, old_y = self.x, self.y
        self.x, self.y = target.x, target.y
        self.facing_angle = math.atan2(self.y - old_y, self.x - old_x)

        mult = self.get_damage_multiplier()
        main_dmg = 750.0 * mult
        exp_dmg = 400.0 * mult
        exp_r = 1.5 * SCALE

        self._deal_damage_with_lifesteal(target, main_dmg, damage_texts, YELLOW, True, "physical")
        target.apply_stun(1.75)

        for e in enemies:
            if math.hypot(e.x - self.x, e.y - self.y) <= exp_r + e.radius:
                if e is not target:
                    self._deal_damage_with_lifesteal(e, exp_dmg, damage_texts, ORANGE, True, "physical")
                    e.apply_stun(1.75)

        self.effects.append({"type": "leap_trail", "x1": old_x, "y1": old_y, "x2": self.x, "y2": self.y, "timer": 0.35, "max_t": 0.35})
        self.effects.append({"type": "leap_boom", "x": self.x, "y": self.y, "r": exp_r, "timer": 0.45, "max_t": 0.45})
        self.spawn_sparks(self.x, self.y, count=24, col=ORANGE, spd_min=90, spd_max=290)
# ================= lancer.py (ส่วนที่ 3 / 5) =================
    def update(self, dt, keys, mouse_pos, enemies, damage_texts):
        mx, my = mouse_pos
        self.anim_time += dt
        self.ep = min(self.max_ep, self.ep + 2.0 * dt)

        for attr in ("aa_cd", "s1_cd", "s2_cd", "s3_cd", "s4_cd", "invuln_timer",
                     "s1_buff_timer", "s1_spin_timer", "thrust_anim_timer"):
            val = getattr(self, attr)
            if val > 0:
                setattr(self, attr, max(0.0, val - dt))

        self.locked_target = self._find_nearest_enemy(enemies, self.aa_range)
        self.s4_target = self._find_nearest_enemy(enemies, self.s4_range)

        if self.s1_spin_timer > 0:
            self.spear_angle += 30.0 * dt
        elif self.s3_thrusts_left > 0:
            self.facing_angle = self.s3_angle
            self.spear_angle = self.s3_angle
        elif self.aiming_skill is not None:
            self.facing_angle = math.atan2(my - self.y, mx - self.x)
            self.spear_angle = self.facing_angle
        elif self.locked_target is not None:
            self.facing_angle = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
            self.spear_angle = self.facing_angle
        else:
            self.facing_angle = math.atan2(my - self.y, mx - self.x)
            self.spear_angle = self.facing_angle

        # เคลื่อนที่ (วิ่งไวขึ้น 50% เมื่อมีบัฟสกิล 1)
        spd = self.base_speed * (1.50 if self.s1_buff_timer > 0 else 1.0)
        if getattr(self, "slow_timer", 0) > 0:
            spd *= 0.5
        dx = (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT])
        dy = (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (keys[pygame.K_w] or keys[pygame.K_UP])
        self._is_moving = (dx != 0 or dy != 0)
        if self._is_moving:
            length = math.hypot(dx, dy)
            self.x = max(self.radius, min(WIDTH - self.radius, self.x + (dx / length) * spd * dt))
            self.y = max(self.radius, min(HEIGHT - self.radius, self.y + (dy / length) * spd * dt))


        # อัปเดตหอกที่ปาออกไป (สกิล 2: ไป-กลับ)
        if self.s2_spear is not None:
            sp = self.s2_spear
            sp["trail"].append((sp["x"], sp["y"]))
            if len(sp["trail"]) > 7:
                sp["trail"].pop(0)

            s2_dmg = (250 + self.lv * 60) * self.get_damage_multiplier()
            if not sp["returning"]:
                step = sp["speed"] * dt
                sp["x"] += math.cos(sp["ang"]) * step
                sp["y"] += math.sin(sp["ang"]) * step
                sp["dist"] += step
                for e in enemies:
                    if id(e) not in sp["hit_out"] and math.hypot(e.x - sp["x"], e.y - sp["y"]) <= e.radius + 16:
                        sp["hit_out"].add(id(e))
                        self._deal_damage_with_lifesteal(e, s2_dmg, damage_texts, CYAN, True, "physical")
                        e.apply_slow(3.0)
                        self.spawn_sparks(e.x, e.y, count=8, col=CYAN)
                if sp["dist"] >= sp["max_dist"]:
                    sp["returning"] = True
            else:
                back_ang = math.atan2(self.y - sp["y"], self.x - sp["x"])
                sp["ang"] = back_ang
                step = (sp["speed"] * 1.15) * dt
                sp["x"] += math.cos(back_ang) * step
                sp["y"] += math.sin(back_ang) * step
                for e in enemies:
                    if id(e) not in sp["hit_back"] and math.hypot(e.x - sp["x"], e.y - sp["y"]) <= e.radius + 16:
                        sp["hit_back"].add(id(e))
                        self._deal_damage_with_lifesteal(e, s2_dmg, damage_texts, YELLOW, True, "physical")
                        e.apply_slow(3.0)
                        self.spawn_sparks(e.x, e.y, count=8, col=YELLOW)
                if math.hypot(self.x - sp["x"], self.y - sp["y"]) <= self.radius + 14:
                    self.s2_spear = None

        # อัปเดตสกิล 3: แทงหอกรัว 5 ครั้งในเวลา 0.5 วินาที (ครั้งละ 0.1 วิ)
        if self.s3_thrusts_left > 0:
            self.s3_thrust_timer -= dt
            if self.s3_thrust_timer <= 0:
                self.s3_thrust_timer = 0.1
                self.s3_thrusts_left -= 1
                self.thrust_anim_timer = 0.12

                reach = 4.2 * SCALE
                dmg = (150 + self.lv * 40) * self.get_damage_multiplier()
                spread_ang = self.s3_angle + random.uniform(-0.18, 0.18)
                ex = self.x + math.cos(spread_ang) * reach
                ey = self.y + math.sin(spread_ang) * reach

                self.effects.append({"type": "rapid_jab", "x1": self.x, "y1": self.y, "x2": ex, "y2": ey, "timer": 0.16, "max_t": 0.16})
                for e in enemies:
                    if math.hypot(e.x - self.x, e.y - self.y) <= reach + e.radius:
                        if abs(self._angle_diff(math.atan2(e.y - self.y, e.x - self.x), self.s3_angle)) <= math.radians(32):
                            self._deal_damage_with_lifesteal(e, dmg, damage_texts, ORANGE, True, "physical")
                            e.apply_slow(2.0)
                            self.spawn_sparks(e.x, e.y, count=5, col=ORANGE)

        for eff in self.effects[:]:
            eff["timer"] -= dt
            if eff["timer"] <= 0:
                self.effects.remove(eff)

        for sp in self.sparks[:]:
            sp["x"] += sp["vx"] * dt
            sp["y"] += sp["vy"] * dt
            sp["timer"] -= dt
            if sp["timer"] <= 0:
                self.sparks.remove(sp)
# ================= lancer.py (ส่วนที่ 4 / 5) =================
    def _draw_spear_weapon(self, surface, cx, cy, angle, length=88, spinning=False):
        cos_a, sin_a = math.cos(angle), math.sin(angle)
        perp = angle + math.pi / 2
        cp, sp = math.cos(perp), math.sin(perp)

        butt = (cx - cos_a * (length * 0.35), cy - sin_a * (length * 0.35))
        shaft_end = (cx + cos_a * (length * 0.65), cy + sin_a * (length * 0.65))
        tip = (cx + cos_a * (length * 0.92), cy + sin_a * (length * 0.92))

        # ด้ามหอกสีเข้มคาดปลอกทอง
        pygame.draw.line(surface, (110, 45, 35), butt, shaft_end, 5)
        pygame.draw.line(surface, YELLOW, (shaft_end[0] - cos_a * 8, shaft_end[1] - sin_a * 8), shaft_end, 6)

        # คมหอกสามเหลี่ยมเรืองแสง
        head_col = YELLOW if (self.s1_buff_timer > 0 or spinning) else RED
        b1 = (shaft_end[0] + cp * 7, shaft_end[1] + sp * 7)
        b2 = (shaft_end[0] - cp * 7, shaft_end[1] - sp * 7)
        pygame.draw.polygon(surface, head_col, [b1, tip, b2])
        pygame.draw.line(surface, WHITE, shaft_end, tip, 2)

    def _draw_lancer_effects(self, surface):
        # วาดหอกที่ปาออกไป (สกิล 2)
        if self.s2_spear is not None:
            sp = self.s2_spear
            if len(sp["trail"]) > 1:
                for i in range(len(sp["trail"]) - 1):
                    ratio = (i + 1) / len(sp["trail"])
                    col = YELLOW if sp["returning"] else CYAN
                    pygame.draw.line(surface, col, sp["trail"][i], sp["trail"][i + 1], max(2, int(10 * ratio)))
            self._draw_spear_weapon(surface, sp["x"], sp["y"], sp["ang"], length=78, spinning=True)

        for eff in self.effects:
            ratio = max(0.0, eff["timer"] / eff.get("max_t", 0.25))
            etype = eff["type"]

            if etype == "spear_cone":
                cx, cy = int(eff["x"]), int(eff["y"])
                r = int(eff["r"])
                rect = pygame.Rect(cx - r, cy - r, r * 2, r * 2)
                sa = -eff["ang"] - eff["arc"] / 2
                ea = -eff["ang"] + eff["arc"] / 2
                pygame.draw.arc(surface, eff["col"], rect, sa, ea, max(2, int(10 * ratio)))
                pygame.draw.arc(surface, WHITE, rect, sa + 0.1, ea - 0.1, max(1, int(4 * ratio)))

            elif etype == "spin_nova":
                cx, cy = int(eff["x"]), int(eff["y"])
                r = int(eff["r"])
                pygame.draw.circle(surface, YELLOW, (cx, cy), r, max(2, int(10 * ratio)))
                pygame.draw.circle(surface, RED, (cx, cy), int(r * 0.78), max(1, int(6 * ratio)))
                for k in range(4):
                    a = self.spear_angle + k * (math.pi / 2)
                    rect = pygame.Rect(cx - r, cy - r, r * 2, r * 2)
                    pygame.draw.arc(surface, WHITE, rect, -a, -a + 0.85, 3)

            elif etype == "rapid_jab":
                pygame.draw.line(surface, ORANGE, (eff["x1"], eff["y1"]), (eff["x2"], eff["y2"]), max(2, int(9 * ratio)))
                pygame.draw.line(surface, WHITE, (eff["x1"], eff["y1"]), (eff["x2"], eff["y2"]), max(1, int(3 * ratio)))

            elif etype == "leap_trail":
                pygame.draw.line(surface, ORANGE, (eff["x1"], eff["y1"]), (eff["x2"], eff["y2"]), max(2, int(14 * ratio)))
                pygame.draw.line(surface, WHITE, (eff["x1"], eff["y1"]), (eff["x2"], eff["y2"]), max(1, int(5 * ratio)))

            elif etype == "leap_boom":
                cx, cy = int(eff["x"]), int(eff["y"])
                r1 = int(eff["r"] * (1.2 - 0.5 * ratio))
                pygame.draw.circle(surface, YELLOW, (cx, cy), r1, max(2, int(9 * ratio)))
                pygame.draw.circle(surface, RED, (cx, cy), int(r1 * 0.65), max(1, int(5 * ratio)))

        for sp in self.sparks:
            ratio = max(0.0, sp["timer"] / sp["max_t"])
            pygame.draw.circle(surface, sp["col"], (int(sp["x"]), int(sp["y"])), max(1, int(sp["r"] * ratio)))
# ================= lancer.py (ส่วนที่ 5 / 5) =================
    def draw(self, surface, mouse_pos):
        mx, my = mouse_pos
        pygame.draw.circle(surface, (75, 45, 45), (int(self.x), int(self.y)), int(self.aa_range), 1)

        if self.locked_target is not None:
            pygame.draw.circle(surface, RED, (int(self.locked_target.x), int(self.locked_target.y)),
                               self.locked_target.radius + 5, 1)

        if self.s4_target is not None and self.s4_cd <= 0:
            pygame.draw.circle(surface, YELLOW, (int(self.s4_target.x), int(self.s4_target.y)),
                               self.s4_target.radius + 9, 2)

        # เส้นเล็งเมาส์สำหรับ S2 และ S3
        ang = math.atan2(my - self.y, mx - self.x)
        if self.aiming_skill == "S2":
            ex = self.x + math.cos(ang) * (8.0 * SCALE)
            ey = self.y + math.sin(ang) * (8.0 * SCALE)
            pygame.draw.line(surface, CYAN, (self.x, self.y), (ex, ey), 3)
            pygame.draw.circle(surface, YELLOW, (int(ex), int(ey)), 10, 2)
        elif self.aiming_skill == "S3":
            ex = self.x + math.cos(ang) * (4.2 * SCALE)
            ey = self.y + math.sin(ang) * (4.2 * SCALE)
            pygame.draw.line(surface, ORANGE, (self.x, self.y), (ex, ey), 5)
            pygame.draw.circle(surface, ORANGE, (int(ex), int(ey)), 12, 2)

        self._draw_lancer_effects(surface)

        # ออร่าบัฟสกิล 1 (วิ่งไว + ดูดเลือด + ตีไว)
        if self.s1_buff_timer > 0:
            spin = self.anim_time * 9.0
            rect = pygame.Rect(int(self.x - self.radius - 8), int(self.y - self.radius - 8),
                               (self.radius + 8) * 2, (self.radius + 8) * 2)
            pygame.draw.arc(surface, RED, rect, spin, spin + 2.2, 3)
            pygame.draw.arc(surface, YELLOW, rect, spin + math.pi, spin + math.pi + 2.2, 3)

        atk_prog = 1.0 - (self.thrust_anim_timer / 0.2) if self.thrust_anim_timer > 0 else 0.0
        pose = "spin" if self.s1_spin_timer > 0 else None
        draw_chibi_hero_model(
            surface, self, "LANCER", self.spear_angle,
            is_moving=getattr(self, "_is_moving", False),
            attack_prog=atk_prog, skill_pose=pose
        )

        # แสดงโบนัสดาเมจจาก Passive บนหัว
        bonus_pct = int((1.0 - (self.hp / max(1.0, self.max_hp))) * 200)
        if bonus_pct > 0:
            p_txt = font_sm.render(f"ATK +{bonus_pct}%", True, RED)
            surface.blit(p_txt, (self.x - p_txt.get_width() // 2, self.y - self.radius - 24))
