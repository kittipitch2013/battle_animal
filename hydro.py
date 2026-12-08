# ================= hydro.py (ส่วนที่ 1 / 5) =================
import pygame
import math
import random
from settings import *
from hero_model_system import draw_chibi_hero_model

class _HydroText:
    def __init__(self, x, y, amount, color=WHITE, is_crit=False):
        self.x = float(x) + random.uniform(-10, 10)
        self.y = float(y) - 10
        self.amount = amount
        self.color = color
        self.is_crit = is_crit
        self.timer = 0.75
        self.vy = -42.0

    def update(self, dt):
        self.y += self.vy * dt
        self.vy *= 0.94
        self.timer -= dt

    def draw(self, surface):
        if self.timer <= 0:
            return
        txt_str = str(self.amount) if isinstance(self.amount, str) else f"+{int(max(1, round(self.amount)))}"
        surf = font_sm.render(txt_str, True, self.color)
        surface.blit(surf, (int(self.x - surf.get_width() // 2), int(self.y)))

DamageText = _HydroText


class Hydro:
    def __init__(self, x, y, dmg_bonus_pct=0.0, hp_bonus_pct=0.0):
        self.x = x
        self.y = y
        self.radius = 21
        self.lv = 1
        self.tree_dmg_bonus = dmg_bonus_pct

        self.max_hp = 900.0 * (1.0 + hp_bonus_pct)
        self.hp = self.max_hp
        self.shield = 0.0
        self.max_shield = 0.0
        self.max_ep = 300.0
        self.ep = 300.0
        self.base_speed = 200

        self.aa_range = 8 * SCALE
        self.aa_cd = 0.0
        self.aa_base_interval = 0.9
        self.locked_target = None
        self.hit_count = 0
        self.invuln_timer = 0.0

        self.s1_cd = 0.0
        self.s1_fx_timer = 0.0
        self.s1_hot_timer = 0.0
        self.s1_hot_tick = 0.0

        self.s2_cd = 0.0
        self.s2_active_timer = 0.0
        self.s2_tick_timer = 0.0

        self.s3_cd = 0.0
        self.s3_active_timer = 0.0
        self.s3_tick_timer = 0.0

        self.s4_cd = 0.0
        self.s4_aiming = False
        self.s4_active_timer = 0.0
        self.s4_heal_timer = 0.0

        self.anim_time = 0.0
        self.facing_angle = 0.0
        self.cast_anim_timer = 0.0
        self.effects = []
        self.bubbles = []

    def get_damage_multiplier(self):
        mult = 1.0 + self.tree_dmg_bonus
        if self.s4_active_timer > 0:
            mult *= 2.0
        return mult

    def spawn_bubbles(self, x, y, count=10, col=CYAN, spd_min=40, spd_max=160, float_up=False):
        for _ in range(count):
            a = random.uniform(-math.pi * 0.85, -math.pi * 0.15) if float_up else random.uniform(0, math.pi * 2)
            spd = random.uniform(spd_min, spd_max)
            self.bubbles.append({
                "x": x, "y": y,
                "vx": math.cos(a) * spd,
                "vy": math.sin(a) * spd,
                "r": random.randint(2, 5),
                "timer": random.uniform(0.25, 0.55),
                "max_t": 0.55,
                "col": col
            })

    def take_damage(self, amount):
        if self.invuln_timer <= 0:
            if self.s3_active_timer > 0:
                amount *= 0.5
            # หักดาเมจจากโล่ป้องกันสีขาว (Shield) ก่อนหักเลือดจริง
            if getattr(self, "shield", 0.0) > 0:
                if self.shield >= amount:
                    self.shield -= amount
                    amount = 0.0
                else:
                    amount -= self.shield
                    self.shield = 0.0
            if amount > 0:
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
# ================= hydro.py (ส่วนที่ 2 / 5) =================
    def _heal(self, amount, damage_texts):
        if amount > 0:
            self.hp = min(self.max_hp, self.hp + amount)
            if damage_texts is not None:
                damage_texts.append(DamageText(self.x, self.y - 18, amount, GREEN))
            self.spawn_bubbles(self.x + random.uniform(-14, 14), self.y, count=4, col=GREEN, spd_min=25, spd_max=65, float_up=True)

    def _heal_minions_in_radius(self, radius, amount, damage_texts=None):
        if amount <= 0:
            return
        minions = getattr(self, "_cached_minions", [])
        for m in minions:
            if getattr(m, "hp", 0) > 0 and math.hypot(m.x - self.x, m.y - self.y) <= radius + getattr(m, "radius", 16):
                max_m = getattr(m, "max_hp", m.hp)
                m.hp = min(max_m, m.hp + amount)
                if damage_texts is not None:
                    damage_texts.append(DamageText(m.x, m.y - 18, amount, GREEN))
                self.spawn_bubbles(m.x, m.y, count=4, col=GREEN, spd_min=25, spd_max=65, float_up=True)

    def _grant_unit_armor(self, unit, armor_val, duration):
        unit._hydro_armor_timer = max(getattr(unit, "_hydro_armor_timer", 0.0), duration)
        cur_bonus = getattr(unit, "_hydro_armor_bonus", 0.0)
        if armor_val > cur_bonus:
            diff = armor_val - cur_bonus
            unit._hydro_armor_bonus = armor_val
            if hasattr(unit, "phys_def"):
                unit.phys_def += diff
            if hasattr(unit, "mag_def"):
                unit.mag_def += diff
            unit.bonus_armor = getattr(unit, "bonus_armor", 0.0) + diff

    def _trigger_water_burst(self, enemies, damage_texts):
        self.s1_fx_timer = 0.42
        self.cast_anim_timer = 0.28
        radius = 4 * SCALE
        raw_power = 200 + (self.lv * 40)
        final_dmg = raw_power * self.get_damage_multiplier()

        self.effects.append({"type": "tidal_nova", "x": self.x, "y": self.y, "r": radius, "timer": 0.45, "max_t": 0.45})
        self.spawn_bubbles(self.x, self.y, count=24, col=CYAN, spd_min=90, spd_max=280)
        self.spawn_bubbles(self.x, self.y, count=12, col=WHITE, spd_min=70, spd_max=200)

        for e in enemies:
            if math.hypot(e.x - self.x, e.y - self.y) <= radius + e.radius:
                e.take_damage(final_dmg, damage_texts, CYAN, is_crit=True)
                self.spawn_bubbles(e.x, e.y, count=8, col=CYAN)

        # สกิล 1: ฮีลทันที 400 + 1% Max HP ของเรา และฮีลต่อเนื่อง 50 + 0.1% Max HP / 0.5 วิ นาน 3 วิ (ทั้งเราและมินเนียน)
        burst_heal = 500.0 + (self.max_hp * 0.02)
        self._heal(burst_heal, damage_texts)
        self._heal_minions_in_radius(radius, burst_heal, damage_texts)
        self.s1_hot_timer = 3.0
        self.s1_hot_tick = 0.1

    def _activate_water_pool(self):
        self.s2_active_timer = 3.0
        self.s2_tick_timer = 0.5
        self.cast_anim_timer = 0.25
        self.effects.append({"type": "pool_ripple", "x": self.x, "y": self.y, "r": 2.2 * SCALE, "timer": 0.4, "max_t": 0.4})
        self.spawn_bubbles(self.x, self.y, count=14, col=BLUE, spd_min=60, spd_max=180)
        # สกิล 2: +1,000 เกราะ ให้ตัวเองและมินเนียนในระยะบ่อน้ำ
        self._grant_unit_armor(self, 1000.0, 3.0)
        for m in getattr(self, "_cached_minions", []):
            if getattr(m, "hp", 0) > 0 and math.hypot(m.x - self.x, m.y - self.y) <= 2.2 * SCALE + 20:
                self._grant_unit_armor(m, 1000.0, 3.0)

    def update(self, dt, keys, mouse_pos, enemies, damage_texts):
        mx, my = mouse_pos
        self.anim_time += dt
        self.ep = min(self.max_ep, self.ep + 2.5 * dt)

        for attr in ("invuln_timer", "aa_cd", "s1_cd", "s2_cd", "s3_cd", "s4_cd", "s1_fx_timer", "cast_anim_timer"):
            val = getattr(self, attr)
            if val > 0:
                setattr(self, attr, max(0.0, val - dt))

        # อัปเดตและคืนค่าเกราะโบนัสเมื่อหมดเวลา (สำหรับตัวเองและมินเนียนทุกตัว)
        all_allies = [self] + list(getattr(self, "_cached_minions", []))
        for u in all_allies:
            if getattr(u, "_hydro_armor_timer", 0.0) > 0:
                u._hydro_armor_timer = max(0.0, u._hydro_armor_timer - dt)
                if u._hydro_armor_timer <= 0:
                    rem = getattr(u, "_hydro_armor_bonus", 0.0)
                    if rem > 0:
                        if hasattr(u, "phys_def"):
                            u.phys_def = max(0.0, u.phys_def - rem)
                        if hasattr(u, "mag_def"):
                            u.mag_def = max(0.0, u.mag_def - rem)
                        u.bonus_armor = max(0.0, getattr(u, "bonus_armor", 0.0) - rem)
                        u._hydro_armor_bonus = 0.0

        self.locked_target = None
        min_d = self.aa_range
        for e in enemies:
            d = math.hypot(e.x - self.x, e.y - self.y)
            if d <= min_d:
                min_d = d
                self.locked_target = e

        if self.locked_target is not None:
            self.facing_angle = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
        else:
            self.facing_angle = math.atan2(my - self.y, mx - self.x)

        if self.s3_active_timer <= 0:
            speed = self.base_speed * (1.50 if self.s4_active_timer > 0 else 1.0)
            move_x = (1 if keys[pygame.K_d] else 0) - (1 if keys[pygame.K_a] else 0)
            move_y = (1 if keys[pygame.K_s] else 0) - (1 if keys[pygame.K_w] else 0)
            self._is_moving = (move_x != 0 or move_y != 0)
            if self._is_moving:
                length = math.hypot(move_x, move_y)
                self.x = max(self.radius, min(WIDTH - self.radius, self.x + (move_x / length) * speed * dt))
                self.y = max(self.radius, min(HEIGHT - self.radius, self.y + (move_y / length) * speed * dt))

                if self.s4_active_timer > 0 and random.random() < 0.45:
                    self.spawn_bubbles(self.x, self.y, count=1, col=YELLOW, spd_min=15, spd_max=50)

        # ฮีลต่อเนื่องของ Skill 1 (50 + 0.1% Max HP ทุก 0.5 วินาที)
        if self.s1_hot_timer > 0:
            self.s1_hot_timer -= dt
            self.s1_hot_tick -= dt
            if self.s1_hot_tick <= 0:
                self.s1_hot_tick += 0.1
                hot_amt = 20.0 + (self.max_hp * 0.002)
                self._heal(hot_amt, damage_texts)
                self._heal_minions_in_radius(4 * SCALE, hot_amt, damage_texts)

        # บ่อน้ำ Skill 2 (ฮีลเราและมินเนียน +1,000 เกราะ)
        if self.s2_active_timer > 0:
            self.s2_active_timer -= dt
            self.s2_tick_timer -= dt
            for m in getattr(self, "_cached_minions", []):
                if getattr(m, "hp", 0) > 0 and math.hypot(m.x - self.x, m.y - self.y) <= 2.2 * SCALE + 20:
                    self._grant_unit_armor(m, 1000.0, 0.5)
            if random.random() < 0.4:
                ang_b = random.uniform(0, math.pi * 2)
                dist_b = random.uniform(10, 2.0 * SCALE)
                self.spawn_bubbles(self.x + math.cos(ang_b) * dist_b, self.y + math.sin(ang_b) * dist_b,
                                   count=1, col=(140, 235, 255), spd_min=20, spd_max=50, float_up=True)
            if self.s2_tick_timer <= 0:
                self.s2_tick_timer += 0.5
                heal_amt = 250 + (self.lv * 50)
                self._heal(heal_amt, damage_texts)
                self._heal_minions_in_radius(2.2 * SCALE, heal_amt, damage_texts)

        # ม่านเกราะวารี Skill 3 (ฮีลเรา + ฮีลมินเนียน 200 / 0.5s + เกราะ 800)
        if self.s3_active_timer > 0:
            self.s3_active_timer -= dt
            self.s3_tick_timer -= dt
            for m in getattr(self, "_cached_minions", []):
                if getattr(m, "hp", 0) > 0 and math.hypot(m.x - self.x, m.y - self.y) <= 4 * SCALE + 20:
                    self._grant_unit_armor(m, 800.0, 0.5)
            if random.random() < 0.55:
                ang_b = random.uniform(0, math.pi * 2)
                dist_b = random.uniform(15, 3.8 * SCALE)
                self.spawn_bubbles(self.x + math.cos(ang_b) * dist_b, self.y + math.sin(ang_b) * dist_b,
                                   count=1, col=GREEN, spd_min=25, spd_max=65, float_up=True)
            if self.s3_tick_timer <= 0:
                self.s3_tick_timer += 0.5
                heal_amt = 350 + (self.lv * 50)
                self._heal(heal_amt, damage_texts)
                self._heal_minions_in_radius(4 * SCALE, 200.0, damage_texts)

        if self.s4_active_timer > 0:
            self.s4_active_timer -= dt
            self.s4_heal_timer -= dt
            if self.s4_heal_timer <= 0:
                self.s4_heal_timer += 1.0
                self._heal(self.max_hp * 0.01, damage_texts)

        for eff in self.effects[:]:
            eff["timer"] -= dt
            if eff["timer"] <= 0:
                self.effects.remove(eff)

        for b in self.bubbles[:]:
            b["x"] += b["vx"] * dt
            b["y"] += b["vy"] * dt
            b["timer"] -= dt
            if b["timer"] <= 0:
                self.bubbles.remove(b)
# ================= hydro.py (ส่วนที่ 3 / 5) =================
    def basic_attack(self, damage_texts, enemies=None):
        if self.aa_cd <= 0 and self.locked_target is not None:
            self.aa_cd = self.aa_base_interval
            self.cast_anim_timer = 0.2
            target = self.locked_target
            dmg = (120 + self.lv * 40) * self.get_damage_multiplier()
            target.take_damage(dmg, damage_texts, CYAN)

            self.effects.append({
                "type": "aqua_beam", "x1": self.x, "y1": self.y,
                "x2": target.x, "x2_y": target.y, "y2": target.y, "timer": 0.22, "max_t": 0.22
            })
            self.spawn_bubbles(target.x, target.y, count=7, col=CYAN, spd_min=50, spd_max=150)

            self.hit_count += 1
            if self.hit_count >= 5:
                self.hit_count = 0
                self._activate_water_pool()
                if enemies is not None:
                    self._trigger_water_burst(enemies, damage_texts)

    def cast_skill_1(self, enemies, damage_texts):
        if self.s1_cd <= 0 and self.ep >= 20:
            self.ep -= 20
            self.s1_cd = 8.0
            self._trigger_water_burst(enemies, damage_texts)

    def cast_skill_2(self):
        if self.s2_cd <= 0 and self.ep >= 25:
            self.ep -= 25
            self.s2_cd = 8.0
            self._activate_water_pool()

    def cast_skill_3(self):
        if self.s3_cd <= 0 and self.ep >= 65:
            self.ep -= 65
            self.s3_cd = 18.0
            self.s3_active_timer = 5.0
            self.s3_tick_timer = 0.5
            self.cast_anim_timer = 0.35

            # สกิล 3: +800 เกราะ + โล่ป้องกัน 50% Max HP (แสดงโมเดลโล่และแถบสีขาวในหลอด HP)
            self.max_shield = self.max_hp * 0.50
            self.shield = self.max_shield
            self._grant_unit_armor(self, 800.0, 5.0)

            for m in getattr(self, "_cached_minions", []):
                if getattr(m, "hp", 0) > 0 and math.hypot(m.x - self.x, m.y - self.y) <= 4 * SCALE + 20:
                    self._grant_unit_armor(m, 800.0, 5.0)
                    max_m = getattr(m, "max_hp", m.hp)
                    m.shield = getattr(m, "shield", 0.0) + max_m * 0.50

            self.effects.append({"type": "pool_ripple", "x": self.x, "y": self.y, "r": 4 * SCALE, "timer": 0.45, "max_t": 0.45})
            self.spawn_bubbles(self.x, self.y, count=20, col=GREEN, spd_min=70, spd_max=220)

    def cast_skill_4(self):
        if self.s4_cd <= 0 and self.ep >= 110:
            self.ep -= 110
            self.s4_cd = 35.0
            self.s4_active_timer = 15.0
            self.s4_heal_timer = 1.0
            self.cast_anim_timer = 0.35
            self.effects.append({"type": "avatar_burst", "x": self.x, "y": self.y, "timer": 0.55, "max_t": 0.55})
            self.spawn_bubbles(self.x, self.y, count=22, col=YELLOW, spd_min=80, spd_max=250)
# ================= hydro.py (ส่วนที่ 4 / 5) =================
    def _draw_hydro_staff_and_orbs(self, surface):
        ang = self.facing_angle
        cos_a, sin_a = math.cos(ang), math.sin(ang)
        perp = ang + math.pi / 2
        cp, sp = math.cos(perp), math.sin(perp)

        lift = math.sin((1.0 - self.cast_anim_timer / 0.35) * math.pi) * 10 if self.cast_anim_timer > 0 else 0.0
        hand_x = self.x + cp * (self.radius + 3) + cos_a * (4 + lift)
        hand_y = self.y + sp * (self.radius + 3) + sin_a * (4 + lift)

        bot_x = hand_x - cos_a * 20
        bot_y = hand_y - sin_a * 20
        top_x = hand_x + cos_a * 30
        top_y = hand_y + sin_a * 30

        pygame.draw.line(surface, (170, 200, 225), (bot_x, bot_y), (top_x, top_y), 5)
        pygame.draw.line(surface, CYAN, (top_x - cos_a * 7, top_y - sin_a * 7), (top_x, top_y), 6)

        gem_col = YELLOW if self.s4_active_timer > 0 else CYAN
        pulse = math.sin(self.anim_time * 10.0) * 1.5
        pygame.draw.circle(surface, BLUE, (int(top_x), int(top_y)), int(9 + pulse))
        pygame.draw.circle(surface, gem_col, (int(top_x), int(top_y)), 6)
        pygame.draw.circle(surface, WHITE, (int(top_x), int(top_y)), 3)

        if self.hit_count > 0:
            orbit_r = self.radius + 13
            orb_col = YELLOW if self.hit_count == 4 else CYAN
            for i in range(self.hit_count):
                orb_a = self.anim_time * 4.5 + i * (2 * math.pi / max(1, self.hit_count))
                ox = self.x + math.cos(orb_a) * orbit_r
                oy = self.y + math.sin(orb_a) * orbit_r
                pygame.draw.circle(surface, BLUE, (int(ox), int(oy)), 6)
                pygame.draw.circle(surface, orb_col, (int(ox), int(oy)), 4)
                pygame.draw.circle(surface, WHITE, (int(ox - 1), int(oy - 1)), 2)

    def _draw_hydro_auras(self, surface):
        if self.s2_active_timer > 0:
            r2 = int(2.2 * SCALE)
            cx, cy = int(self.x), int(self.y)
            psurf = pygame.Surface((r2 * 2, r2 * 2), pygame.SRCALPHA)
            pygame.draw.circle(psurf, (30, 150, 245, 65), (r2, r2), r2)
            surface.blit(psurf, (cx - r2, cy - r2))

            pygame.draw.circle(surface, BLUE, (cx, cy), r2, 3)
            pulse = (self.anim_time * 1.2) % 1.0
            pygame.draw.circle(surface, CYAN, (cx, cy), int(r2 * (0.25 + 0.7 * pulse)), 2)

        if self.s3_active_timer > 0:
            r3 = int(4 * SCALE)
            cx, cy = int(self.x), int(self.y)
            ssurf = pygame.Surface((r3 * 2, r3 * 2), pygame.SRCALPHA)
            pygame.draw.circle(ssurf, (40, 200, 140, 45), (r3, r3), r3)
            surface.blit(ssurf, (cx - r3, cy - r3))

            pygame.draw.circle(surface, GREEN, (cx, cy), r3, 4)
            pygame.draw.circle(surface, CYAN, (cx, cy), int(r3 * 0.88), 2)
            for k in range(8):
                pa = self.anim_time * 2.2 + k * (math.pi / 4)
                px = cx + math.cos(pa) * (r3 * 0.92)
                py = cy + math.sin(pa) * (r3 * 0.92)
                pygame.draw.circle(surface, WHITE, (int(px), int(py)), 5)
                pygame.draw.circle(surface, GREEN, (int(px), int(py)), 8, 2)
# ================= hydro.py (ส่วนที่ 5 / 5) =================
    def _draw_hydro_effects(self, surface):
        for eff in self.effects:
            ratio = max(0.0, eff["timer"] / eff.get("max_t", 0.35))
            etype = eff["type"]

            if etype == "aqua_beam":
                pygame.draw.line(surface, CYAN, (eff["x1"], eff["y1"]), (eff["x2"], eff["y2"]), max(2, int(9 * ratio)))
                pygame.draw.line(surface, WHITE, (eff["x1"], eff["y1"]), (eff["x2"], eff["y2"]), max(1, int(3 * ratio)))
                pygame.draw.circle(surface, CYAN, (int(eff["x2"]), int(eff["y2"])), int(26 * (1.2 - 0.5 * ratio)), 2)

            elif etype == "tidal_nova":
                cx, cy = int(eff["x"]), int(eff["y"])
                r1 = int(eff["r"] * (1.15 - 0.55 * ratio))
                r2 = int(eff["r"] * 0.72 * (1.2 - 0.6 * ratio))
                pygame.draw.circle(surface, CYAN, (cx, cy), r1, max(2, int(10 * ratio)))
                pygame.draw.circle(surface, BLUE, (cx, cy), r2, max(2, int(6 * ratio)))
                pygame.draw.circle(surface, WHITE, (cx, cy), int(r1 * 0.45), max(1, int(4 * ratio)))

            elif etype == "pool_ripple":
                cx, cy = int(eff["x"]), int(eff["y"])
                cur_r = int(eff["r"] * (1.15 - 0.6 * ratio))
                pygame.draw.circle(surface, WHITE, (cx, cy), cur_r, max(2, int(6 * ratio)))

            elif etype == "avatar_burst":
                cx, cy = int(eff["x"]), int(eff["y"])
                r_av = int(75 * (1.2 - 0.65 * ratio))
                pygame.draw.circle(surface, YELLOW, (cx, cy), r_av, max(2, int(8 * ratio)))
                pygame.draw.circle(surface, CYAN, (cx, cy), int(r_av * 0.7), max(1, int(5 * ratio)))

        for b in self.bubbles:
            ratio = max(0.0, b["timer"] / b["max_t"])
            rad = max(1, int(b["r"] * ratio))
            pygame.draw.circle(surface, b["col"], (int(b["x"]), int(b["y"])), rad)
            if rad >= 3:
                pygame.draw.circle(surface, WHITE, (int(b["x"] - 1), int(b["y"] - 1)), 1)

    def _draw_shield_bubble_model(self, surface):
        """วาดโมเดลฟองสบู่โล่ป้องกันสีขาว/ฟ้าครอบตัวละครเมื่อมีค่า Shield"""
        if getattr(self, "shield", 0.0) <= 0:
            return
        sh_r = int(self.radius + 14 + math.sin(self.anim_time * 6.0) * 1.5)
        cx, cy = int(self.x), int(self.y)
        sh_surf = pygame.Surface((sh_r * 2 + 4, sh_r * 2 + 4), pygame.SRCALPHA)
        pygame.draw.circle(sh_surf, (220, 245, 255, 65), (sh_r + 2, sh_r + 2), sh_r)
        pygame.draw.circle(sh_surf, (255, 255, 255, 210), (sh_r + 2, sh_r + 2), sh_r, 3)
        pygame.draw.arc(sh_surf, (255, 255, 255, 245), (6, 6, sh_r * 2 - 8, sh_r * 2 - 8), 0.4, 1.8, 3)
        surface.blit(sh_surf, (cx - sh_r - 2, cy - sh_r - 2))

    def draw(self, surface, mouse_pos):
        pygame.draw.circle(surface, (50, 70, 90), (int(self.x), int(self.y)), int(self.aa_range), 1)
        if self.locked_target is not None:
            pygame.draw.circle(surface, CYAN, (int(self.locked_target.x), int(self.locked_target.y)),
                               self.locked_target.radius + 5, 1)

        self._draw_hydro_auras(surface)
        self._draw_hydro_effects(surface)

        if self.s4_active_timer > 0:
            spin = self.anim_time * 7.0
            rect = pygame.Rect(int(self.x - self.radius - 9), int(self.y - self.radius - 9),
                               (self.radius + 9) * 2, (self.radius + 9) * 2)
            pygame.draw.arc(surface, YELLOW, rect, spin, spin + 2.3, 4)
            pygame.draw.arc(surface, CYAN, rect, spin + math.pi, spin + math.pi + 2.3, 4)

        atk_prog = 1.0 - (self.cast_anim_timer / 0.35) if self.cast_anim_timer > 0 else 0.0
        pose = "ult" if self.s4_active_timer > 0 else ("charge" if self.s3_active_timer > 0 else None)
        draw_chibi_hero_model(
            surface, self, "HYDRO", self.facing_angle,
            is_moving=getattr(self, "_is_moving", False),
            attack_prog=atk_prog, skill_pose=pose
        )
        # วาดโมเดลโล่วารีสีขาวครอบตัวละคร
        self._draw_shield_bubble_model(surface)
