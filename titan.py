# ================= titan.py (ส่วนที่ 1 / 5) =================
import pygame
import math
import random
from settings import *
from hero_model_system import draw_chibi_hero_model

SCALE = globals().get("SCALE", 40)
WHITE = globals().get("WHITE", (255, 255, 255))
BLACK = globals().get("BLACK", (0, 0, 0))
GRAY = globals().get("GRAY", (130, 135, 145))
RED = globals().get("RED", (240, 65, 65))
GREEN = globals().get("GREEN", (65, 225, 110))
BLUE = globals().get("BLUE", (65, 140, 250))
YELLOW = globals().get("YELLOW", (255, 215, 60))
CYAN = globals().get("CYAN", (55, 230, 250))
ORANGE = globals().get("ORANGE", (255, 145, 45))
PURPLE = globals().get("PURPLE", (185, 85, 255))
GOLD_BRIGHT = (255, 232, 125)

class Titan:
    def __init__(self, x, y, dmg_bonus_pct=0.0, hp_bonus_pct=0.0):
        self.x = float(x)
        self.y = float(y)
        self.radius = 23
        self.lv = 1
        self.tree_dmg_bonus = dmg_bonus_pct

        self.max_hp = 1350.0 * (1.0 + hp_bonus_pct)
        self.hp = self.max_hp
        self.max_ep = 260.0
        self.ep = 260.0
        self.base_speed = 200.0
        self.speed = self.base_speed

        self.aa_range = 4.0 * SCALE
        self.aa_cone_deg = 50.0
        self.aa_cd = 0.0
        self.aa_base_interval = 0.90
        self.locked_target = None

        # สกิล 1 (Z): หมุนค้อน 2 - 5 รอบตามเปอร์เซ็นต์ HP
        self.s1_cd = 0.0
        self.s1_ep = 20
        self.s1_spins_left = 0
        self.s1_spin_tick = 0.0

        # สกิล 2 (X): กระโดดระยะ 4.5 ช่องทุบพื้น (สะสมได้ 2 ชาร์จ | CD ใช้ 5 วิ | ฟื้นชาร์จ 15 วิ)
        self.s2_cd = 0.0
        self.s2_ep = 25
        self.s2_charges = 2
        self.s2_max_charges = 2
        self.s2_recharge_timer = 0.0
        self.s2_recharge_max = 15.0
        self.jump_timer = 0.0
        self.jump_duration = 0.32
        self.jump_start = (x, y)
        self.jump_target = (x, y)

        # สกิล 3 (C): หมุนค้อน 1 รอบ รัศมี 3 ช่อง + เสริมพลังโจมตีปกติ 3 ครั้งถัดไป
        self.s3_cd = 0.0
        self.s3_ep = 35
        self.s3_empowered_hits = 0

        # สกิล 4 (V - Ultimate): ปั่นพายุค้อน 15 / 25 / 35 / 50 รอบ + ความเร็วเคลื่อนที่ตาม %HP
        self.s4_cd = 0.0
        self.s4_ep = 70
        self.ult_spins_left = 0
        self.ult_tick_timer = 0.0
        self.ult_spd_bonus = 0.20

        # สถานะและแอนิเมชัน
        self.invuln_timer = 0.0
        self.stun_timer = 0.0
        self.slow_timer = 0.0
        self.anim_time = 0.0
        self.facing_angle = 0.0
        self.hammer_swing_timer = 0.0
        self.hammer_swing_dir = 1
        self.last_mouse_pos = (x + 100, y)

        self.slash_arcs = []
        self.shockwaves = []
        self.craters = []
        self.sparks = []

    def get_damage_multiplier(self):
        return 1.0 + self.tree_dmg_bonus

    def get_phys_bonus(self):
        return getattr(self, "phys_atk_bonus", 0.0) + getattr(self, "total_flat_atk", 0.0)

    def is_cc_immune(self):
        return self.ult_spins_left > 0 or self.jump_timer > 0 or self.s1_spins_left > 0

    def apply_stun(self, duration, damage_texts=None):
        if self.is_cc_immune():
            return
        self.stun_timer = max(self.stun_timer, float(duration))

    def apply_slow(self, duration):
        if self.is_cc_immune():
            return
        self.slow_timer = max(self.slow_timer, float(duration))

    def take_damage(self, amount):
        if self.invuln_timer > 0 or self.jump_timer > 0:
            return
        self.hp = max(0.0, self.hp - float(amount))
        self.invuln_timer = 0.45
# ================= titan.py (ส่วนที่ 2 / 5) =================
    def _spawn_sparks(self, x, y, count=12, col=GOLD_BRIGHT, speed_max=220.0):
        for _ in range(count):
            ang = random.uniform(0, math.pi * 2)
            spd = random.uniform(55.0, speed_max)
            self.sparks.append({
                "x": float(x), "y": float(y),
                "vx": math.cos(ang) * spd,
                "vy": math.sin(ang) * spd,
                "r": random.randint(2, 5),
                "timer": random.uniform(0.20, 0.42),
                "max_t": 0.42,
                "col": random.choice([col, WHITE, ORANGE]),
            })

    def _spawn_slash_arc(self, x, y, angle, radius, cone_deg, col=GOLD_BRIGHT, empowered=False):
        self.slash_arcs.append({
            "x": float(x), "y": float(y),
            "ang": float(angle),
            "r": float(radius),
            "cone": float(cone_deg),
            "col": col,
            "empowered": empowered,
            "timer": 0.24,
            "max_t": 0.24,
        })

    def _spawn_ground_slam(self, x, y, radius, col=ORANGE, heavy=True):
        self.shockwaves.append({
            "x": float(x), "y": float(y),
            "max_r": float(radius),
            "col": col,
            "heavy": heavy,
            "timer": 0.38 if heavy else 0.28,
            "max_t": 0.38 if heavy else 0.28,
        })
        if heavy:
            cracks = []
            for i in range(7):
                a = i * (2 * math.pi / 7) + random.uniform(-0.25, 0.25)
                cracks.append((a, radius * random.uniform(0.65, 0.95)))
            self.craters.append({
                "x": float(x), "y": float(y),
                "r": float(radius * 0.85),
                "cracks": cracks,
                "col": col,
                "timer": 1.1,
                "max_t": 1.1,
            })
        self._spawn_sparks(x, y, count=18 if heavy else 10, col=col, speed_max=250.0 if heavy else 170.0)

    def _find_nearest_enemy(self, enemies, max_range):
        nearest = None
        min_d = max_range
        for e in enemies:
            d = math.hypot(e.x - self.x, e.y - self.y)
            if d <= min_d:
                min_d = d
                nearest = e
        return nearest

    def _angle_diff(self, a, b):
        diff = (a - b + math.pi) % (2 * math.pi) - math.pi
        return abs(diff)

    def _apply_enemy_knockup(self, e, dur=0.75):
        e.knockup_timer = dur
        e.knockup_max = dur
        e.freeze_timer = max(getattr(e, "freeze_timer", 0.0), dur)

    def _execute_special_slam(self, ang, enemies, damage_texts, is_knockup_type=False):
        """ท่าโจมตีรูปแบบพิเศษ (ใช้ร่วมกันทั้งจากสกิล C และ Passive สุ่ม 10%)"""
        mult = self.get_damage_multiplier()
        p_bonus = self.get_phys_bonus()
        half_cone = math.radians(self.aa_cone_deg / 2.0)
        slam_x = self.x + math.cos(ang) * (2.2 * SCALE)
        slam_y = self.y + math.sin(ang) * (2.2 * SCALE)

        if not is_knockup_type:
            # รูปแบบที่ 1: ทุบค้อนระเบิดพลัง 350 + LV*65 + Stun 0.75 วิ
            dmg = (270.0 + self.lv * 35.0) * mult
            slam_r = 2.6 * SCALE
            self._spawn_slash_arc(self.x, self.y, ang, self.aa_range, self.aa_cone_deg + 15, col=PURPLE, empowered=True)
            self._spawn_ground_slam(slam_x, slam_y, slam_r, col=PURPLE, heavy=False)
            for e in enemies:
                d_self = math.hypot(e.x - self.x, e.y - self.y)
                d_slam = math.hypot(e.x - slam_x, e.y - slam_y)
                in_cone = (d_self <= self.aa_range + e.radius and self._angle_diff(math.atan2(e.y - self.y, e.x - self.x), ang) <= half_cone + 0.15)
                if in_cone or d_slam <= slam_r + e.radius:
                    e.take_damage(dmg, damage_texts, PURPLE, is_crit=True, dmg_type="physical")
                    e.apply_stun(0.75)
        else:
            # รูปแบบที่ 2: งัดเสยระเบิดวงกว้าง 200 + LV*60 + ยกลอย 0.75 วิ
            dmg = (240.0 + self.lv * 40.0) * mult
            slam_r = 3.2 * SCALE
            self._spawn_slash_arc(self.x, self.y, ang, self.aa_range, self.aa_cone_deg + 25, col=RED, empowered=True)
            self._spawn_ground_slam(slam_x, slam_y, slam_r, col=RED, heavy=True)
            for e in enemies:
                d_self = math.hypot(e.x - self.x, e.y - self.y)
                d_slam = math.hypot(e.x - slam_x, e.y - slam_y)
                in_cone = (d_self <= self.aa_range + e.radius and self._angle_diff(math.atan2(e.y - self.y, e.x - self.x), ang) <= half_cone + 0.2)
                if in_cone or d_slam <= slam_r + e.radius:
                    e.take_damage(dmg, damage_texts, RED, is_crit=True, dmg_type="physical")
                    self._apply_enemy_knockup(e, 0.75)
# ================= titan.py (ส่วนที่ 3 / 5) =================
    def update(self, dt, keys, mouse_pos, enemies, damage_texts):
        self.anim_time += dt
        self.last_mouse_pos = mouse_pos
        self.ep = min(self.max_ep, self.ep + 2.5 * dt)

        for attr in ("invuln_timer", "aa_cd", "s1_cd", "s2_cd", "s3_cd", "s4_cd",
                     "hammer_swing_timer", "stun_timer", "slow_timer"):
            val = getattr(self, attr, 0.0)
            if val > 0:
                setattr(self, attr, max(0.0, val - dt))

        # ฟื้นฟูชาร์จสกิล 2 (X): สูงสุด 2 ชาร์จ ชาร์จละ 15 วินาที
        if self.s2_charges < self.s2_max_charges:
            self.s2_recharge_timer += dt
            if self.s2_recharge_timer >= self.s2_recharge_max:
                self.s2_recharge_timer -= self.s2_recharge_max
                self.s2_charges += 1
                if self.s2_charges >= self.s2_max_charges:
                    self.s2_recharge_timer = 0.0

        self.locked_target = self._find_nearest_enemy(enemies, self.aa_range)

        # 1. อัปเดตการกระโดดสกิล 2 (X) ระยะ 4.5 ช่อง
        if self.jump_timer > 0:
            self.jump_timer = max(0.0, self.jump_timer - dt)
            prog = 1.0 - (self.jump_timer / self.jump_duration)
            sx, sy = self.jump_start
            tx, ty = self.jump_target
            self.x = sx + (tx - sx) * prog
            self.y = sy + (ty - sy) * prog
            if self.jump_timer <= 0:
                self._on_land_skill_2(enemies, damage_texts)

        # 2. อัปเดตสกิล 1 (Z): หมุนค้อนรอบตัว 2 - 5 รอบตาม %HP (ดาเมจ 250 + LV*60 ต่อรอบ)
        if self.s1_spins_left > 0:
            self.s1_spin_tick -= dt
            if self.s1_spin_tick <= 0:
                self.s1_spin_tick = 0.35
                self.s1_spins_left -= 1
                spin_r = 3.6 * SCALE
                dmg_s1 = (250.0 + self.lv * 60.0 + self.get_phys_bonus() * 0.2) * self.get_damage_multiplier()
                self.shockwaves.append({
                    "x": self.x, "y": self.y, "max_r": spin_r,
                    "col": GOLD_BRIGHT, "heavy": False, "timer": 0.28, "max_t": 0.28
                })
                for e in enemies:
                    if math.hypot(e.x - self.x, e.y - self.y) <= spin_r + e.radius:
                        e.take_damage(dmg_s1, damage_texts, GOLD_BRIGHT, is_crit=True, dmg_type="physical")
                        self._spawn_sparks(e.x, e.y, count=6, col=GOLD_BRIGHT)

        # 3. อัปเดตสกิล 4 / อัลติเมท (V): ปั่นพายุค้อน 15 / 25 / 35 / 50 รอบ (ดาเมจ 250 + LV*60 ต่อรอบ)
        if self.ult_spins_left > 0:
            self.ult_tick_timer -= dt
            if self.ult_tick_timer <= 0:
                self.ult_tick_timer = 0.22
                self.ult_spins_left -= 1
                ult_r = 4.0 * SCALE
                dmg_ult = (35.0 + self.lv * 10.0 + self.get_phys_bonus() * 0.15) * self.get_damage_multiplier()
                self.shockwaves.append({
                    "x": self.x, "y": self.y, "max_r": ult_r,
                    "col": RED, "heavy": False, "timer": 0.22, "max_t": 0.22
                })
                for e in enemies:
                    if math.hypot(e.x - self.x, e.y - self.y) <= ult_r + e.radius:
                        e.take_damage(dmg_ult, damage_texts, RED, is_crit=True, dmg_type="physical")
                        self._spawn_sparks(e.x, e.y, count=5, col=RED)

        # ทิศทางหันหน้า
        if self.s1_spins_left > 0 or self.ult_spins_left > 0:
            self.facing_angle = (self.facing_angle + dt * 20.0) % (math.pi * 2)
        elif self.locked_target is not None:
            self.facing_angle = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
        else:
            mx, my = mouse_pos
            self.facing_angle = math.atan2(my - self.y, mx - self.x)

        # การเคลื่อนที่ (ระหว่างอัลติเมท V ได้ความเร็วเคลื่อนที่เพิ่ม +20% ถึง +35% ตาม %HP)
        self._is_moving = False
        if self.stun_timer <= 0 and self.jump_timer <= 0:
            spd = self.speed * (1.0 + self.ult_spd_bonus if self.ult_spins_left > 0 else 1.0)
            if self.slow_timer > 0 and not self.is_cc_immune():
                spd *= 0.5
            move_x = (1 if keys[pygame.K_d] else 0) - (1 if keys[pygame.K_a] else 0)
            move_y = (1 if keys[pygame.K_s] else 0) - (1 if keys[pygame.K_w] else 0)
            self._is_moving = (move_x != 0 or move_y != 0)
            if self._is_moving:
                length = math.hypot(move_x, move_y)
                self.x = max(self.radius, min(WIDTH - self.radius, self.x + (move_x / length) * spd * dt))
                self.y = max(self.radius, min(HEIGHT - self.radius, self.y + (move_y / length) * spd * dt))

        if keys[pygame.K_SPACE] and self.stun_timer <= 0 and self.ult_spins_left <= 0 and self.jump_timer <= 0:
            self.basic_attack(damage_texts, enemies)

        for lst in (self.slash_arcs, self.shockwaves, self.craters):
            for item in lst[:]:
                item["timer"] -= dt
                if item["timer"] <= 0:
                    lst.remove(item)

        for sp in self.sparks[:]:
            sp["x"] += sp["vx"] * dt
            sp["y"] += sp["vy"] * dt
            sp["vx"] *= 0.90
            sp["vy"] *= 0.90
            sp["timer"] -= dt
            if sp["timer"] <= 0:
                self.sparks.remove(sp)
# ================= titan.py (ส่วนที่ 4 / 5) =================
    def basic_attack(self, damage_texts, enemies=None):
        """โจมตีปกติ 200+LV*50 + Passive โอกาส 10% สุ่มท่าพิเศษ 50/50 + รองรับคอมโบ 3 ครั้งจากสกิล C"""
        if self.aa_cd > 0 or self.locked_target is None or self.ult_spins_left > 0 or self.jump_timer > 0:
            return
        if not enemies:
            return

        self.aa_cd = self.aa_base_interval
        self.hammer_swing_timer = 0.24
        self.hammer_swing_dir *= -1

        ang = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
        self.facing_angle = ang
        half_cone = math.radians(self.aa_cone_deg / 2.0)

        # 1. หากมีบัฟเสริมพลังจากสกิล 3 (C): ครั้งที่ 1 & 2 ทุบ Stun | ครั้งที่ 3 งัดเสยยกลอย
        if self.s3_empowered_hits > 0:
            hit_step = 4 - self.s3_empowered_hits  # 1, 2, 3
            self.s3_empowered_hits -= 1
            self._execute_special_slam(ang, enemies, damage_texts, is_knockup_type=(hit_step == 3))
            return

        # 2. Passive: โอกาส 10% สุ่มโจมตีรูปแบบพิเศษ 50/50 (ทุบระเบิด Stun vs งัดเสยยกลอย)
        if random.random() < 0.10:
            is_knockup = random.choice([True, False])
            self._execute_special_slam(ang, enemies, damage_texts, is_knockup_type=is_knockup)
            return

        # 3. โจมตีปกติธรรมดา: ความเสียหายกายภาพ 200 + LV*50
        base_phys = (250.0 + self.lv * 40.0) * self.get_damage_multiplier()
        self._spawn_slash_arc(self.x, self.y, ang, self.aa_range, self.aa_cone_deg, col=GOLD_BRIGHT, empowered=False)
        for e in enemies:
            dist = math.hypot(e.x - self.x, e.y - self.y)
            if dist <= self.aa_range + e.radius:
                e_ang = math.atan2(e.y - self.y, e.x - self.x)
                if self._angle_diff(e_ang, ang) <= half_cone + 0.12:
                    e.take_damage(base_phys, damage_texts, ORANGE, dmg_type="physical")
                    self._spawn_sparks(e.x, e.y, count=6, col=GOLD_BRIGHT)

    def cast_skill_1(self, target_pos=None):
        """สกิล 1 (Z): หมุนค้อนรอบตัว 2-5 รอบตาม %HP (250 + LV*60 ต่อรอบ)"""
        if self.ult_spins_left > 0 or self.s1_cd > 0 or self.ep < self.s1_ep or self.s1_spins_left > 0:
            return False
        self.ep -= self.s1_ep
        self.s1_cd = 7.0

        hp_ratio = self.hp / max(1.0, self.max_hp)
        if hp_ratio < 0.25:
            spins = 5
        elif hp_ratio < 0.50:
            spins = 4
        elif hp_ratio < 0.75:
            spins = 3
        else:
            spins = 2

        self.s1_spins_left = spins
        self.s1_spin_tick = 0.0
        if target_pos:
            tx, ty = target_pos
            self.facing_angle = math.atan2(ty - self.y, tx - self.x)
        return True

    def cast_skill_2(self, target_pos=None):
        """สกิล 2 (X): พุ่งกระโดดระยะ 4.5 ช่องทุบพื้น ดาเมจ 280+LV*64 + Stun 1 วิ (ชาร์จสูงสุด 2 | CD 5วิ | ฟื้น 15วิ)"""
        if self.ult_spins_left > 0 or self.s2_cd > 0 or self.s2_charges <= 0 or self.ep < self.s2_ep or self.jump_timer > 0:
            return False
        self.ep -= self.s2_ep
        self.s2_charges -= 1
        self.s2_cd = 5.0  # คูลดาวน์ใช้งานระหว่างชาร์จ 5 วินาที

        px, py = target_pos or self.last_mouse_pos
        max_px = 4.5 * SCALE
        dx, dy = px - self.x, py - self.y
        dist = math.hypot(dx, dy)
        if dist > max_px and dist > 0.001:
            tx = self.x + (dx / dist) * max_px
            ty = self.y + (dy / dist) * max_px
        else:
            tx, ty = float(px), float(py)

        tx = max(self.radius, min(WIDTH - self.radius, tx))
        ty = max(self.radius, min(HEIGHT - self.radius, ty))

        self.facing_angle = math.atan2(ty - self.y, tx - self.x)
        self.jump_start = (self.x, self.y)
        self.jump_target = (tx, ty)
        self.jump_timer = self.jump_duration
        return True

    def _on_land_skill_2(self, enemies, damage_texts):
        slam_r = 2.8 * SCALE
        dmg = (220.0 + self.lv * 60.0) * self.get_damage_multiplier()
        self._spawn_ground_slam(self.x, self.y, slam_r, col=ORANGE, heavy=True)
        for e in enemies:
            if math.hypot(e.x - self.x, e.y - self.y) <= slam_r + e.radius:
                e.take_damage(dmg, damage_texts, ORANGE, is_crit=True, dmg_type="physical")
                e.apply_stun(1.0)

    def cast_skill_3(self, target_pos=None, enemies=None, damage_texts=None):
        """สกิล 3 (C): หมุนค้อน 1 รอบ รัศมี 3 ช่อง (300+LV*60) + เสริมพลังโจมตีปกติ 3 ครั้งถัดไป"""
        if self.ult_spins_left > 0 or self.s3_cd > 0 or self.ep < self.s3_ep:
            return False
        self.ep -= self.s3_ep
        self.s3_cd = 12.0
        self.s3_empowered_hits = 3
        self.hammer_swing_timer = 0.24

        spin_r = 3.0 * SCALE
        dmg = (250.0 + self.lv * 50.0) * self.get_damage_multiplier()
        self._spawn_ground_slam(self.x, self.y, spin_r, col=PURPLE, heavy=False)

        target_enemies = enemies if enemies is not None else getattr(self, "_cached_enemies", [])
        target_dts = damage_texts if damage_texts is not None else getattr(self, "_cached_damage_texts", None)
        for e in target_enemies:
            if math.hypot(e.x - self.x, e.y - self.y) <= spin_r + e.radius:
                e.take_damage(dmg, target_dts, PURPLE, is_crit=True, dmg_type="physical")
                self._spawn_sparks(e.x, e.y, count=8, col=PURPLE)
        return True

    def cast_skill_4(self, target_pos=None):
        """สกิล 4 (V - Ultimate): ควงค้อนปั่นพายุ 15 / 25 / 35 / 50 รอบ + วิ่งเร็ว 20% - 35% ตาม %HP"""
        if self.ult_spins_left > 0 or self.s4_cd > 0 or self.ep < self.s4_ep:
            return False
        self.ep -= self.s4_ep
        self.s4_cd = 40.0

        hp_ratio = self.hp / max(1.0, self.max_hp)
        if hp_ratio < 0.25:
            self.ult_spins_left = 50
            self.ult_spd_bonus = 0.35
        elif hp_ratio < 0.50:
            self.ult_spins_left = 35
            self.ult_spd_bonus = 0.30
        elif hp_ratio < 0.75:
            self.ult_spins_left = 25
            self.ult_spd_bonus = 0.25
        else:
            self.ult_spins_left = 15
            self.ult_spd_bonus = 0.20

        self.ult_tick_timer = 0.0
        self._spawn_ground_slam(self.x, self.y, 4.0 * SCALE, col=RED, heavy=True)
        return True
# ================= titan.py (ส่วนที่ 5 / 5) =================
    def _draw_ground_effects(self, surface):
        for cr in self.craters:
            ratio = max(0.0, cr["timer"] / max(0.01, cr["max_t"]))
            cx, cy = int(cr["x"]), int(cr["y"])
            r_c = int(cr["r"])
            col_fade = tuple(int(c * min(1.0, ratio * 1.4)) for c in cr["col"])
            pygame.draw.circle(surface, col_fade, (cx, cy), r_c, 2)
            for ang, length in cr["cracks"]:
                ex = cx + int(math.cos(ang) * length)
                ey = cy + int(math.sin(ang) * length)
                mx = cx + int(math.cos(ang + 0.15) * (length * 0.5))
                my = cy + int(math.sin(ang + 0.15) * (length * 0.5))
                pygame.draw.lines(surface, col_fade, False, [(cx, cy), (mx, my), (ex, ey)], 3)

        for sw in self.shockwaves:
            ratio = max(0.0, sw["timer"] / max(0.01, sw["max_t"]))
            prog = 1.0 - ratio
            cx, cy = int(sw["x"]), int(sw["y"])
            cur_r = max(10, int(sw["max_r"] * (0.25 + 0.75 * prog)))
            pygame.draw.circle(surface, sw["col"], (cx, cy), cur_r, max(2, int(6 * ratio)))
            if sw["heavy"]:
                pygame.draw.circle(surface, GOLD_BRIGHT, (cx, cy), int(cur_r * 0.7), max(1, int(3 * ratio)))

        for sl in self.slash_arcs:
            ratio = max(0.0, sl["timer"] / max(0.01, sl["max_t"]))
            cx, cy = int(sl["x"]), int(sl["y"])
            r = int(sl["r"])
            half_rad = math.radians(sl["cone"] / 2.0)
            a_start = sl["ang"] - half_rad
            a_end = sl["ang"] + half_rad

            pts = [(cx, cy)]
            for i in range(13):
                a = a_start + (a_end - a_start) * (i / 12.0)
                pts.append((int(cx + math.cos(a) * r), int(cy + math.sin(a) * r)))

            arc_surf = pygame.Surface((r * 2 + 10, r * 2 + 10), pygame.SRCALPHA)
            local_pts = [(px - cx + r + 5, py - cy + r + 5) for px, py in pts]
            alpha = int((130 if sl["empowered"] else 90) * ratio)
            pygame.draw.polygon(arc_surf, (*sl["col"][:3], alpha), local_pts)
            surface.blit(arc_surf, (cx - r - 5, cy - r - 5))

            rect = pygame.Rect(cx - r, cy - r, r * 2, r * 2)
            pygame.draw.arc(surface, sl["col"], rect, -a_end, -a_start, max(2, int(7 * ratio)))
            pygame.draw.arc(surface, WHITE, rect, -a_end + 0.08, -a_start - 0.08, max(1, int(3 * ratio)))

        for sp in self.sparks:
            ratio = max(0.0, sp["timer"] / max(0.01, sp["max_t"]))
            pygame.draw.circle(surface, sp["col"], (int(sp["x"]), int(sp["y"])), max(1, int(sp["r"] * ratio)))

    def draw(self, surface, mouse_pos):
        pygame.draw.circle(surface, (65, 58, 48), (int(self.x), int(self.y)), int(self.aa_range), 1)
        if self.locked_target is not None:
            pygame.draw.circle(surface, GOLD_BRIGHT, (int(self.locked_target.x), int(self.locked_target.y)),
                               self.locked_target.radius + 5, 1)

        self._draw_ground_effects(surface)

        # พายุค้อนหมุนรอบตัวตอนเปิดอัลติเมท (V) หรือสกิล 1 (Z)
        if self.ult_spins_left > 0 or self.s1_spins_left > 0:
            spin_r = int(4.0 * SCALE if self.ult_spins_left > 0 else 3.6 * SCALE)
            ring_col = RED if self.ult_spins_left > 0 else GOLD_BRIGHT
            rect = pygame.Rect(int(self.x - spin_r), int(self.y - spin_r), spin_r * 2, spin_r * 2)
            a1 = self.anim_time * 16.0
            pygame.draw.arc(surface, ring_col, rect, a1, a1 + 2.2, 5)
            pygame.draw.arc(surface, GOLD_BRIGHT, rect, a1 + math.pi, a1 + math.pi + 2.2, 5)

        # ความสูงตอนกระโดดสกิล 2 (X) ระยะ 4.5 ช่อง
        jump_lift = 0.0
        if self.jump_timer > 0:
            t_j = 1.0 - (self.jump_timer / self.jump_duration)
            jump_lift = math.sin(t_j * math.pi) * 55.0
            pygame.draw.ellipse(surface, (15, 15, 20), (int(self.x - 18), int(self.y - 8), 36, 16))
            pygame.draw.ellipse(surface, ORANGE, (int(self.x - 22), int(self.y - 10), 44, 20), 2)

        draw_y = self.y - jump_lift

        # ออร่า IronBody สีทองคำรอบตัว
        if self.is_cc_immune():
            r_ib = self.radius + 9
            rect_ib = pygame.Rect(int(self.x - r_ib), int(draw_y - r_ib), r_ib * 2, r_ib * 2)
            sp_ib = self.anim_time * 8.0
            pygame.draw.arc(surface, GOLD_BRIGHT, rect_ib, sp_ib, sp_ib + 2.4, 4)
            pygame.draw.arc(surface, RED, rect_ib, sp_ib + math.pi, sp_ib + math.pi + 2.4, 4)

        orig_y = self.y
        self.y = draw_y
        atk_prog = 1.0 - (self.hammer_swing_timer / 0.24) if self.hammer_swing_timer > 0 else 0.0
        pose = (
            "spin" if (self.ult_spins_left > 0 or self.s1_spins_left > 0) else
            "ult" if self.jump_timer > 0 else None
        )
        draw_chibi_hero_model(
            surface, self, "TITAN", self.facing_angle,
            is_moving=getattr(self, "_is_moving", False),
            attack_prog=atk_prog, skill_pose=pose, scale=1.12
        )
        self.y = orig_y

        # แสดงจำนวนรอบหมุน / คอมโบค้อนทุบ 3 จังหวะ (S3) / ชาร์จกระโดด (S2) บนหัว
        if self.ult_spins_left > 0:
            u_txt = font_sm.render(f"STORM: {self.ult_spins_left} SPINS", True, RED)
            surface.blit(u_txt, (self.x - u_txt.get_width() // 2, draw_y - 48))
        elif self.s1_spins_left > 0:
            z_txt = font_sm.render(f"SPIN: {self.s1_spins_left}", True, GOLD_BRIGHT)
            surface.blit(z_txt, (self.x - z_txt.get_width() // 2, draw_y - 48))
        elif self.s3_empowered_hits > 0:
            for i in range(3):
                c_dot = RED if (i == 0 and self.s3_empowered_hits == 1) else (PURPLE if i < self.s3_empowered_hits else GRAY)
                pygame.draw.circle(surface, c_dot, (int(self.x - 10 + i * 10), int(draw_y - self.radius - 12)), 4)

        # แสดงจุดชาร์จสกิล 2 (X) ใต้ตัวละคร (สูงสุด 2 ชาร์จ)
        for c_i in range(self.s2_max_charges):
            c_col = ORANGE if c_i < self.s2_charges else GRAY
            pygame.draw.circle(surface, c_col, (int(self.x - 7 + c_i * 14), int(self.y + self.radius + 8)), 4)
