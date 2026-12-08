# ================= chain.py (ส่วนที่ 1 / 5) =================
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
CHAIN_GOLD = (255, 205, 75)
CHAIN_STEEL = (175, 210, 240)
CHAIN_EMBER = (255, 115, 50)
GOLD_BRIGHT = (255, 232, 125)


class Chain:
    def __init__(self, x, y, dmg_bonus_pct=0.0, hp_bonus_pct=0.0):
        self.x = float(x)
        self.y = float(y)
        self.radius = 20
        self.lv = 1
        self.tree_dmg_bonus = dmg_bonus_pct

        self.max_hp = 980.0 * (1.0 + hp_bonus_pct)
        self.hp = self.max_hp
        self.max_ep = 280.0
        self.ep = 280.0
        self.base_speed = 230.0
        self.speed = self.base_speed

        # โจมตีปกติ (Auto-Target ฟาดโซ่)
        self.aa_range = 4.5 * SCALE
        self.aa_cd = 0.0
        self.aa_base_interval = 0.80
        self.locked_target = None

        # Passive (เก็บครบ 5 Stack -> เหวี่ยงโซ่รอบตัว 1 รอบ รัศมี 4 ช่อง นาน 1 วิ True Damage 400 + IronBody)
        self.passive_stacks = 0
        self.passive_spin_timer = 0.0
        self.passive_hit_ids = set()

        # สกิล 1 (Z): ยิงโซ่จับศัตรู 1 ตัว -> กดซ้ำเหวี่ยงข้ามไปด้านหลังระยะเท่าเดิม
        self.s1_cd = 0.0
        self.s1_ep = 40
        self.hooked_enemy = None
        self.hook_timer = 0.0

        # สกิล 2 (X): ดึงระยะ 4-5 ช่อง & ผลัก <4 ช่อง ให้อยู่ที่ระยะ 4 ช่อง + ได้ 2 Stack
        self.s2_cd = 0.0
        self.s2_ep = 25

        # สกิล 3 (C - ปลดล็อกเมื่อโซ่จับศัตรูอยู่): พุ่งเข้าประชิด + Stun 1.5 วิ + ได้ 1 Stack (เก็บได้ 2 ชาร์จ)
        self.s3_cd = 0.0
        self.s3_ep = 15
        self.s3_stacks = 2
        self.s3_max_stacks = 2
        self.s3_recharge_timer = 0.0
        self.s3_recharge_time = 10.0

        # สกิล 4 (V - Ultimate ปลดล็อกเมื่อโซ่จับศัตรูอยู่): พุ่งตัดผ่านรูปบวก (+) ไป-กลับ / ขึ้น-ลง
        self.s4_cd = 0.0
        self.s4_ep = 30
        self.ult_cross_steps = []
        self.ult_step_timer = 0.0
        self.ult_target_ref = None

        # สถานะและตัวแปรแอนิเมชัน
        self.invuln_timer = 0.0
        self.stun_timer = 0.0
        self.slow_timer = 0.0
        self.anim_time = 0.0
        self.facing_angle = 0.0
        self.whip_anim_timer = 0.0
        self.last_mouse_pos = (x + 100, y)

        # เอฟเฟกต์ภาพ
        self.whip_fx = []
        self.pull_rings = []
        self.flip_arcs = []
        self.cross_lines = []
        self.sparks = []

    # ================= chain.py (ส่วนที่ 2 / 5) =================
    def get_damage_multiplier(self):
        return 1.0 + self.tree_dmg_bonus

    def is_cc_immune(self):
        # ได้รับ IronBody ระหว่างหมุน Passive 1 วินาที หรือกำลังพุ่งกากบาท Ultimate
        return self.passive_spin_timer > 0 or len(self.ult_cross_steps) > 0

    def apply_stun(self, duration, damage_texts=None):
        if self.is_cc_immune():
            return
        self.stun_timer = max(self.stun_timer, float(duration))

    def apply_slow(self, duration):
        if self.is_cc_immune():
            return
        self.slow_timer = max(self.slow_timer, float(duration))

    def take_damage(self, amount):
        if self.invuln_timer > 0 or len(self.ult_cross_steps) > 0:
            return
        self.hp = max(0.0, self.hp - float(amount))
        self.invuln_timer = 0.45

    def _add_passive_stack(self, amt=1):
        if self.passive_spin_timer > 0:
            return
        self.passive_stacks += amt
        if self.passive_stacks >= 5:
            # เก็บครบ 5 Stack -> เหวี่ยงโซ่รอบตัว 1 รอบ (1 วินาที) รัศมี 4 ช่อง True Damage 400 + IronBody
            self.passive_stacks = 0
            self.passive_spin_timer = 1.0
            self.passive_hit_ids.clear()
            self._spawn_sparks(self.x, self.y, count=18, col=GOLD_BRIGHT, speed_max=250.0)

    def _spawn_sparks(self, x, y, count=10, col=CHAIN_GOLD, speed_max=210.0):
        for _ in range(count):
            ang = random.uniform(0, math.pi * 2)
            spd = random.uniform(50.0, speed_max)
            self.sparks.append({
                "x": float(x), "y": float(y),
                "vx": math.cos(ang) * spd,
                "vy": math.sin(ang) * spd,
                "r": random.randint(2, 5),
                "timer": random.uniform(0.20, 0.42),
                "max_t": 0.42,
                "col": random.choice([col, CHAIN_EMBER, WHITE]),
            })

    def _find_nearest_enemy(self, enemies, max_range):
        nearest = None
        min_d = max_range
        for e in enemies:
            if getattr(e, "hp", 1) <= 0:
                continue
            d = math.hypot(e.x - self.x, e.y - self.y)
            if d <= min_d:
                min_d = d
                nearest = e
        return nearest

    def _has_active_hook(self, enemies):
        if self.hooked_enemy is None:
            return False
        if self.hooked_enemy not in enemies or getattr(self.hooked_enemy, "hp", 0) <= 0:
            self.hooked_enemy = None
            self.hook_timer = 0.0
            return False
        return True

    # ================= chain.py (ส่วนที่ 3 / 5) =================
    def update(self, dt, keys, mouse_pos, enemies, damage_texts):
        self.anim_time += dt
        self.last_mouse_pos = mouse_pos
        self.ep = min(self.max_ep, self.ep + 2.6 * dt)

        for attr in ("invuln_timer", "aa_cd", "s1_cd", "s2_cd", "s3_cd", "s4_cd",
                     "whip_anim_timer", "stun_timer", "slow_timer"):
            val = getattr(self, attr, 0.0)
            if val > 0:
                setattr(self, attr, max(0.0, val - dt))

        # รีชาร์จสกิล 3 (C) ทุก 10 วินาที สูงสุด 2 ชาร์จ
        if self.s3_stacks < self.s3_max_stacks:
            self.s3_recharge_timer += dt
            if self.s3_recharge_timer >= self.s3_recharge_time:
                self.s3_recharge_timer -= self.s3_recharge_time
                self.s3_stacks += 1
        else:
            self.s3_recharge_timer = 0.0

        # ตรวจสอบสถานะโซ่จับศัตรู (หากเป้าหมายตายหรือหมดเวลา 4.5 วิ ให้หลุดและเริ่มนับคูลดาวน์)
        if self._has_active_hook(enemies):
            self.hook_timer -= dt
            # ตรึงเป้าหมายให้อยู่กับที่ระหว่างโซ่จับ (หรือระหว่างโดน Ultimate กากบาท)
            if self.hook_timer <= 0:
                self.hooked_enemy = None
                self.s1_cd = 5.0
        elif self.hooked_enemy is not None:
            self.hooked_enemy = None
            self.s1_cd = 5.0

        # 1. อัปเดต Passive (เหวี่ยงโซ่รอบตัว 1 รอบ รัศมี 4 ช่อง นาน 1 วินาที True Damage 400 + IronBody)
        if self.passive_spin_timer > 0:
            self.passive_spin_timer = max(0.0, self.passive_spin_timer - dt)
            spin_r = 4.0 * SCALE
            for e in enemies:
                if id(e) not in self.passive_hit_ids:
                    if math.hypot(e.x - self.x, e.y - self.y) <= spin_r + e.radius:
                        self.passive_hit_ids.add(id(e))
                        # True Damage 400
                        e.hp -= 400.0
                        if isinstance(damage_texts, list):
                            from main import DamageText
                            damage_texts.append(DamageText(e.x, e.y - e.radius, 400.0, color=WHITE, is_crit=True))
                        self._spawn_sparks(e.x, e.y, count=10, col=GOLD_BRIGHT)

        # 2. อัปเดตสกิล 4 (V - Ultimate): พุ่งตัดผ่านเป้าหมายรูปกากบาท (+) ไป-กลับ / ขึ้น-ลง
        if self.ult_cross_steps:
            self.ult_step_timer -= dt
            if self.ult_step_timer <= 0:
                self.ult_step_timer = 0.085
                sx, sy, ex, ey, do_hit = self.ult_cross_steps.pop(0)
                self.x = max(self.radius, min(WIDTH - self.radius, ex))
                self.y = max(self.radius, min(HEIGHT - self.radius, ey))
                self.facing_angle = math.atan2(ey - sy, ex - sx)
                self.cross_lines.append({
                    "sx": sx, "sy": sy, "ex": self.x, "ey": self.y,
                    "timer": 0.35, "max_t": 0.35
                })
                self._spawn_sparks(self.x, self.y, count=8, col=CHAIN_EMBER)

                tgt = self.ult_target_ref
                if do_hit and tgt is not None and tgt in enemies and tgt.hp > 0:
                    ult_dmg = (350.0 + self.lv * 60.0) * self.get_damage_multiplier()
                    tgt.take_damage(ult_dmg, damage_texts, CHAIN_EMBER, is_crit=True)
                    tgt.apply_slow(2.0)
                    self._spawn_sparks(tgt.x, tgt.y, count=14, col=GOLD_BRIGHT, speed_max=250.0)

        self.locked_target = self._find_nearest_enemy(enemies, self.aa_range)

        # ทิศทางหันหน้า
        if self.passive_spin_timer > 0:
            self.facing_angle = (self.facing_angle + dt * 18.0) % (math.pi * 2)
        elif not self.ult_cross_steps:
            if self._has_active_hook(enemies):
                self.facing_angle = math.atan2(self.hooked_enemy.y - self.y, self.hooked_enemy.x - self.x)
            elif self.locked_target is not None:
                self.facing_angle = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
            else:
                mx, my = mouse_pos
                self.facing_angle = math.atan2(my - self.y, mx - self.x)

        # การเคลื่อนที่ (ถ้าไม่ได้ติด Stun และไม่ได้กำลังพุ่งกากบาท Ultimate)
        if self.stun_timer <= 0 and not self.ult_cross_steps:
            spd = self.speed * (0.5 if (self.slow_timer > 0 and not self.is_cc_immune()) else 1.0)
            move_x = (1 if keys[pygame.K_d] else 0) - (1 if keys[pygame.K_a] else 0)
            move_y = (1 if keys[pygame.K_s] else 0) - (1 if keys[pygame.K_w] else 0)
            self._is_moving = (move_x != 0 or move_y != 0)
            if self._is_moving:
                length = math.hypot(move_x, move_y)
                self.x = max(self.radius, min(WIDTH - self.radius, self.x + (move_x / length) * spd * dt))
                self.y = max(self.radius, min(HEIGHT - self.radius, self.y + (move_y / length) * spd * dt))

        if keys[pygame.K_SPACE] and self.stun_timer <= 0 and not self.ult_cross_steps:
            self.basic_attack(damage_texts, enemies)

        # อัปเดตเอฟเฟกต์ภาพ
        for lst in (self.whip_fx, self.pull_rings, self.flip_arcs, self.cross_lines):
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

    # ================= chain.py (ส่วนที่ 3 / 5) =================
    def update(self, dt, keys, mouse_pos, enemies, damage_texts):
        self.anim_time += dt
        self.last_mouse_pos = mouse_pos
        self.ep = min(self.max_ep, self.ep + 2.6 * dt)

        for attr in ("invuln_timer", "aa_cd", "s1_cd", "s2_cd", "s3_cd", "s4_cd",
                     "whip_anim_timer", "stun_timer", "slow_timer"):
            val = getattr(self, attr, 0.0)
            if val > 0:
                setattr(self, attr, max(0.0, val - dt))

        # รีชาร์จสกิล 3 (C) ทุก 10 วินาที สูงสุด 2 ชาร์จ
        if self.s3_stacks < self.s3_max_stacks:
            self.s3_recharge_timer += dt
            if self.s3_recharge_timer >= self.s3_recharge_time:
                self.s3_recharge_timer -= self.s3_recharge_time
                self.s3_stacks += 1
        else:
            self.s3_recharge_timer = 0.0

        # ตรวจสอบสถานะโซ่จับศัตรู (หากเป้าหมายตายหรือหมดเวลา 4.5 วิ ให้หลุดและเริ่มนับคูลดาวน์)
        if self._has_active_hook(enemies):
            self.hook_timer -= dt
            # ตรึงเป้าหมายให้อยู่กับที่ระหว่างโซ่จับ (หรือระหว่างโดน Ultimate กากบาท)
            if self.hook_timer <= 0:
                self.hooked_enemy = None
                self.s1_cd = 5.0
        elif self.hooked_enemy is not None:
            self.hooked_enemy = None
            self.s1_cd = 5.0

        # 1. อัปเดต Passive (เหวี่ยงโซ่รอบตัว 1 รอบ รัศมี 4 ช่อง นาน 1 วินาที True Damage 400 + IronBody)
        if self.passive_spin_timer > 0:
            self.passive_spin_timer = max(0.0, self.passive_spin_timer - dt)
            spin_r = 4.0 * SCALE
            for e in enemies:
                if id(e) not in self.passive_hit_ids:
                    if math.hypot(e.x - self.x, e.y - self.y) <= spin_r + e.radius:
                        self.passive_hit_ids.add(id(e))
                        # True Damage 400
                        e.hp -= 400.0
                        if isinstance(damage_texts, list):
                            from main import DamageText
                            damage_texts.append(DamageText(e.x, e.y - e.radius, 400.0, color=WHITE, is_crit=True))
                        self._spawn_sparks(e.x, e.y, count=10, col=GOLD_BRIGHT)

        # 2. อัปเดตสกิล 4 (V - Ultimate): พุ่งตัดผ่านเป้าหมายรูปกากบาท (+) ไป-กลับ / ขึ้น-ลง
        if self.ult_cross_steps:
            self.ult_step_timer -= dt
            if self.ult_step_timer <= 0:
                self.ult_step_timer = 0.085
                sx, sy, ex, ey, do_hit = self.ult_cross_steps.pop(0)
                self.x = max(self.radius, min(WIDTH - self.radius, ex))
                self.y = max(self.radius, min(HEIGHT - self.radius, ey))
                self.facing_angle = math.atan2(ey - sy, ex - sx)
                self.cross_lines.append({
                    "sx": sx, "sy": sy, "ex": self.x, "ey": self.y,
                    "timer": 0.35, "max_t": 0.35
                })
                self._spawn_sparks(self.x, self.y, count=8, col=CHAIN_EMBER)

                tgt = self.ult_target_ref
                if do_hit and tgt is not None and tgt in enemies and tgt.hp > 0:
                    ult_dmg = (350.0 + self.lv * 60.0) * self.get_damage_multiplier()
                    tgt.take_damage(ult_dmg, damage_texts, CHAIN_EMBER, is_crit=True)
                    tgt.apply_slow(2.0)
                    self._spawn_sparks(tgt.x, tgt.y, count=14, col=GOLD_BRIGHT, speed_max=250.0)

        self.locked_target = self._find_nearest_enemy(enemies, self.aa_range)

        # ทิศทางหันหน้า
        if self.passive_spin_timer > 0:
            self.facing_angle = (self.facing_angle + dt * 18.0) % (math.pi * 2)
        elif not self.ult_cross_steps:
            if self._has_active_hook(enemies):
                self.facing_angle = math.atan2(self.hooked_enemy.y - self.y, self.hooked_enemy.x - self.x)
            elif self.locked_target is not None:
                self.facing_angle = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
            else:
                mx, my = mouse_pos
                self.facing_angle = math.atan2(my - self.y, mx - self.x)

        # การเคลื่อนที่ (ถ้าไม่ได้ติด Stun และไม่ได้กำลังพุ่งกากบาท Ultimate)
        if self.stun_timer <= 0 and not self.ult_cross_steps:
            spd = self.speed * (0.5 if (self.slow_timer > 0 and not self.is_cc_immune()) else 1.0)
            move_x = (1 if keys[pygame.K_d] else 0) - (1 if keys[pygame.K_a] else 0)
            move_y = (1 if keys[pygame.K_s] else 0) - (1 if keys[pygame.K_w] else 0)
            if move_x != 0 or move_y != 0:
                length = math.hypot(move_x, move_y)
                self.x = max(self.radius, min(WIDTH - self.radius, self.x + (move_x / length) * spd * dt))
                self.y = max(self.radius, min(HEIGHT - self.radius, self.y + (move_y / length) * spd * dt))

        if keys[pygame.K_SPACE] and self.stun_timer <= 0 and not self.ult_cross_steps:
            self.basic_attack(damage_texts, enemies)

        # อัปเดตเอฟเฟกต์ภาพ
        for lst in (self.whip_fx, self.pull_rings, self.flip_arcs, self.cross_lines):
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

    # ================= chain.py (ส่วนที่ 4 / 5) =================
    def basic_attack(self, damage_texts, enemies=None):
        """โจมตีปกติ Auto-Target ฟาดโซ่สร้างความเสียหาย 200 + (Lv * 40)"""
        if self.aa_cd > 0 or self.locked_target is None or self.ult_cross_steps:
            return
        if not enemies:
            return

        self.aa_cd = self.aa_base_interval
        self.whip_anim_timer = 0.22
        tgt = self.locked_target
        ang = math.atan2(tgt.y - self.y, tgt.x - self.x)
        self.facing_angle = ang

        dmg = (200.0 + self.lv * 40.0) * self.get_damage_multiplier()
        self.whip_fx.append({
            "sx": self.x, "sy": self.y, "ex": tgt.x, "ey": tgt.y,
            "timer": 0.22, "max_t": 0.22
        })
        tgt.take_damage(dmg, damage_texts, CHAIN_GOLD)
        self._spawn_sparks(tgt.x, tgt.y, count=7, col=CHAIN_GOLD)

    def cast_skill_1(self, target_pos=None, enemies=None, damage_texts=None):
        """สกิล 1 (Z - เล็งทิศทาง): ยิงโซ่จับศัตรู 1 ตัว (300+Lv*35) -> กดซ้ำเหวี่ยงข้ามไปด้านหลังระยะเท่าเดิม + Stun + 1 Stack"""
        e_list = enemies if enemies is not None else getattr(self, "_cached_enemies", [])

        if self._has_active_hook(e_list):
            tgt = self.hooked_enemy
            self.hooked_enemy = None
            self.hook_timer = 0.0
            self.s1_cd = 5.0

            dx, dy = tgt.x - self.x, tgt.y - self.y
            dist = max(40.0, math.hypot(dx, dy))
            ang_to_enemy = math.atan2(dy, dx)
            behind_ang = ang_to_enemy + math.pi

            old_x, old_y = tgt.x, tgt.y
            new_x = max(tgt.radius, min(WIDTH - tgt.radius, self.x + math.cos(behind_ang) * dist))
            new_y = max(tgt.radius, min(HEIGHT - tgt.radius, self.y + math.sin(behind_ang) * dist))

            tgt.x, tgt.y = new_x, new_y
            self.facing_angle = behind_ang

            self.flip_arcs.append({
                "sx": old_x, "sy": old_y, "cx": self.x, "cy": self.y, "ex": new_x, "ey": new_y,
                "timer": 0.35, "max_t": 0.35
            })

            slam_dmg = (250.0 + self.lv * 60.0) * self.get_damage_multiplier()
            tgt.take_damage(slam_dmg, damage_texts, GOLD_BRIGHT, is_crit=True)
            tgt.apply_stun(1.2)
            self._spawn_sparks(new_x, new_y, count=14, col=GOLD_BRIGHT, speed_max=230.0)
            self._add_passive_stack(1)
            return True

        if self.s1_cd > 0 or self.ep < self.s1_ep:
            return False

        px, py = target_pos or self.last_mouse_pos
        ang = math.atan2(py - self.y, px - self.x)
        self.facing_angle = ang
        max_len = 6.5 * SCALE
        ex = self.x + math.cos(ang) * max_len
        ey = self.y + math.sin(ang) * max_len

        hit_target = None
        best_along = max_len + 50.0
        cos_a, sin_a = math.cos(ang), math.sin(ang)

        for e in e_list:
            dx, dy = e.x - self.x, e.y - self.y
            along = dx * cos_a + dy * sin_a
            perp = abs(-dx * sin_a + dy * cos_a)
            if 0 <= along <= max_len + e.radius and perp <= 26.0 + e.radius:
                if along < best_along:
                    best_along = along
                    hit_target = e

        self.ep -= self.s1_ep
        if hit_target is not None:
            self.hooked_enemy = hit_target
            self.hook_timer = 4.5
            hit_dmg = (300.0 + self.lv * 35.0) * self.get_damage_multiplier()
            hit_target.take_damage(hit_dmg, damage_texts, CHAIN_GOLD, is_crit=True)
            hit_target.apply_stun(0.5)
            self._spawn_sparks(hit_target.x, hit_target.y, count=12, col=CHAIN_GOLD)
        else:
            self.s1_cd = 2.5
            self.whip_fx.append({"sx": self.x, "sy": self.y, "ex": ex, "ey": ey, "timer": 0.22, "max_t": 0.22})
        return True

    def cast_skill_2(self, target_pos=None, enemies=None, damage_texts=None):
        """สกิล 2 (X - กดใช้ทันทีไม่ต้องเล็ง): ดึงศัตรู 4-5 ช่อง & ผลัก <4 ช่อง ให้อยู่ที่ระยะ 4 ช่อง + ดาเมจ 280+50*Lv + ได้ 2 Stack"""
        if self.s2_cd > 0 or self.ep < self.s2_ep:
            return False

        self.ep -= self.s2_ep
        self.s2_cd = 10.0

        r4 = 4.0 * SCALE
        r5 = 5.0 * SCALE
        dmg = (280.0 + self.lv * 50.0) * self.get_damage_multiplier()

        self.pull_rings.append({"x": self.x, "y": self.y, "r4": r4, "r5": r5, "timer": 0.36, "max_t": 0.36})
        self._spawn_sparks(self.x, self.y, count=16, col=CYAN, speed_max=220.0)

        e_list = enemies if enemies is not None else getattr(self, "_cached_enemies", [])
        for e in e_list:
            dx, dy = e.x - self.x, e.y - self.y
            dist = math.hypot(dx, dy)
            if dist <= r5 + e.radius:
                ang_e = math.atan2(dy, dx) if dist > 0.001 else self.facing_angle
                e.x = max(e.radius, min(WIDTH - e.radius, self.x + math.cos(ang_e) * r4))
                e.y = max(e.radius, min(HEIGHT - e.radius, self.y + math.sin(ang_e) * r4))
                e.take_damage(dmg, damage_texts, CYAN, is_crit=True)
                self._spawn_sparks(e.x, e.y, count=8, col=CYAN)

        self._add_passive_stack(2)
        return True

    def cast_skill_3(self, target_pos=None, enemies=None, damage_texts=None):
        """สกิล 3 (C - ล็อกเป้าพุ่งเข้าหาศัตรูที่โซ่ Z จับอยู่เท่านั้น ไม่ต้องเล็ง): ดันเข้าประชิด + Stun 1.5 วิ + ได้ 1 Stack"""
        e_list = enemies if enemies is not None else getattr(self, "_cached_enemies", [])
        if not self._has_active_hook(e_list):
            return False
        if self.s3_cd > 0 or self.s3_stacks <= 0 or self.ep < self.s3_ep:
            return False

        self.ep -= self.s3_ep
        self.s3_cd = 2.0
        self.s3_stacks -= 1

        tgt = self.hooked_enemy
        sx, sy = self.x, self.y
        dx, dy = tgt.x - sx, tgt.y - sy
        dist = math.hypot(dx, dy)
        ang = math.atan2(dy, dx) if dist > 0.001 else self.facing_angle
        self.facing_angle = ang

        stop_dist = self.radius + tgt.radius + 14.0
        move_dist = max(0.0, dist - stop_dist)
        self.x = max(self.radius, min(WIDTH - self.radius, sx + math.cos(ang) * move_dist))
        self.y = max(self.radius, min(HEIGHT - self.radius, sy + math.sin(ang) * move_dist))

        push_r = min(3.6 * SCALE, max(stop_dist, 2.2 * SCALE))
        tgt.x = max(tgt.radius, min(WIDTH - tgt.radius, self.x + math.cos(ang) * push_r))
        tgt.y = max(tgt.radius, min(HEIGHT - tgt.radius, self.y + math.sin(ang) * push_r))
        tgt.apply_stun(1.5)

        self.cross_lines.append({"sx": sx, "sy": sy, "ex": self.x, "ey": self.y, "timer": 0.28, "max_t": 0.28})
        self._spawn_sparks(tgt.x, tgt.y, count=12, col=YELLOW)
        self._add_passive_stack(1)
        return True

    def cast_skill_4(self, target_pos=None, enemies=None, damage_texts=None):
        """สกิล 4 (V - Ultimate ล็อกเป้าศัตรูที่โซ่ Z จับอยู่เท่านั้น ไม่ต้องเล็ง): พุ่งตัดผ่านรูปกากบาท (+) ไป-กลับ / ขึ้น-ลง"""
        e_list = enemies if enemies is not None else getattr(self, "_cached_enemies", [])
        if not self._has_active_hook(e_list):
            return False
        if self.s4_cd > 0 or self.ep < self.s4_ep:
            return False

        self.ep -= self.s4_ep
        self.s4_cd = 15.0

        tgt = self.hooked_enemy
        self.ult_target_ref = tgt
        tx, ty = tgt.x, tgt.y
        arm = 2.6 * SCALE

        self.ult_cross_steps = [
            (self.x, self.y, tx + arm, ty, True),      # พุ่งไป (ขวา) + สร้างดาเมจ
            (tx + arm, ty, tx - arm, ty, False),       # พุ่งกลับ (ซ้าย)
            (tx - arm, ty, tx, ty - arm, False),       # เตรียมแกนตั้ง (บน)
            (tx, ty - arm, tx, ty + arm, True),        # พุ่งลงตัดผ่าน (ล่าง) + สร้างดาเมจ
        ]
        self.ult_step_timer = 0.0
        return True

    # ================= chain.py (ส่วนที่ 5 / 5) =================
    def _draw_chain_links(self, surface, sx, sy, ex, ey, col=CHAIN_GOLD, link_gap=14):
        """วาดเส้นโซ่ตรวนทีละข้อต่อเชื่อมจากจุดเริ่มต้นไปยังเป้าหมาย"""
        dx, dy = ex - sx, ey - sy
        dist = math.hypot(dx, dy)
        if dist < 4:
            return
        pygame.draw.line(surface, col, (int(sx), int(sy)), (int(ex), int(ey)), 2)
        steps = max(2, int(dist // link_gap))
        for i in range(1, steps + 1):
            t = i / steps
            lx = int(sx + dx * t)
            ly = int(sy + dy * t)
            pygame.draw.circle(surface, (35, 38, 48), (lx, ly), 5)
            pygame.draw.circle(surface, col if i % 2 == 0 else WHITE, (lx, ly), 5, 2)

    def _draw_chain_effects(self, surface):
        # 1. วงจัดระเบียบโซ่ระยะ 4-5 ช่อง (Skill 2 - X)
        for pr in self.pull_rings:
            ratio = max(0.0, pr["timer"] / max(0.01, pr["max_t"]))
            cx, cy = int(pr["x"]), int(pr["y"])
            pygame.draw.circle(surface, CYAN, (cx, cy), int(pr["r4"]), max(2, int(5 * ratio)))
            pygame.draw.circle(surface, CHAIN_GOLD, (cx, cy), int(pr["r5"]), max(1, int(3 * ratio)))

        # 2. เส้นโค้งเหวี่ยงศัตรูข้ามไปด้านหลัง (Skill 1 กดซ้ำ)
        for fa in self.flip_arcs:
            ratio = max(0.0, fa["timer"] / max(0.01, fa["max_t"]))
            pts = []
            for i in range(13):
                t = i / 12.0
                bx = (1 - t) ** 2 * fa["sx"] + 2 * (1 - t) * t * fa["cx"] + t ** 2 * fa["ex"]
                by = (1 - t) ** 2 * fa["sy"] + 2 * (1 - t) * t * (fa["cy"] - 55.0) + t ** 2 * fa["ey"]
                pts.append((int(bx), int(by)))
            pygame.draw.lines(surface, GOLD_BRIGHT, False, pts, max(2, int(5 * ratio)))

        # 3. เส้นฟาดโซ่โจมตีปกติ
        for wf in self.whip_fx:
            ratio = max(0.0, wf["timer"] / max(0.01, wf["max_t"]))
            if ratio > 0.15:
                self._draw_chain_links(surface, wf["sx"], wf["sy"], wf["ex"], wf["ey"], col=CHAIN_GOLD, link_gap=16)

        # 4. เส้นพุ่งกากบาท (+) Ultimate และสกิล 3
        for cl in self.cross_lines:
            ratio = max(0.0, cl["timer"] / max(0.01, cl["max_t"]))
            pygame.draw.line(surface, CHAIN_EMBER, (cl["sx"], cl["sy"]), (cl["ex"], cl["ey"]), max(2, int(10 * ratio)))
            pygame.draw.line(surface, WHITE, (cl["sx"], cl["sy"]), (cl["ex"], cl["ey"]), max(1, int(3 * ratio)))

        # 5. สะเก็ดประกายโลหะ
        for sp in self.sparks:
            ratio = max(0.0, sp["timer"] / max(0.01, sp["max_t"]))
            pygame.draw.circle(surface, sp["col"], (int(sp["x"]), int(sp["y"])), max(1, int(sp["r"] * ratio)))

    def draw(self, surface, mouse_pos):
        # วงระยะโจมตีปกติและวงรัศมี Passive 4 ช่อง
        pygame.draw.circle(surface, (62, 58, 48), (int(self.x), int(self.y)), int(self.aa_range), 1)
        if self.locked_target is not None:
            pygame.draw.circle(surface, CHAIN_GOLD, (int(self.locked_target.x), int(self.locked_target.y)),
                               self.locked_target.radius + 5, 1)

        self._draw_chain_effects(surface)

        # วาดโซ่ตรวนที่กำลังจับศัตรูอยู่ (Skill 1 - Z)
        if self.hooked_enemy is not None and getattr(self.hooked_enemy, "hp", 0) > 0:
            hx, hy = self.hooked_enemy.x, self.hooked_enemy.y
            self._draw_chain_links(surface, self.x, self.y, hx, hy, col=GOLD_BRIGHT, link_gap=15)
            pygame.draw.circle(surface, GOLD_BRIGHT, (int(hx), int(hy)), self.hooked_enemy.radius + 7, 3)

        # พายุโซ่หมุน 360 องศารัศมี 4 ช่อง + IronBody (Passive ครบ 5 Stack)
        if self.passive_spin_timer > 0:
            r_p = int(4.0 * SCALE)
            rect_p = pygame.Rect(int(self.x - r_p), int(self.y - r_p), r_p * 2, r_p * 2)
            a_p = self.anim_time * 16.0
            pygame.draw.circle(surface, (90, 75, 35), (int(self.x), int(self.y)), r_p, 2)
            pygame.draw.arc(surface, GOLD_BRIGHT, rect_p, a_p, a_p + 2.4, 5)
            pygame.draw.arc(surface, CHAIN_EMBER, rect_p, a_p + math.pi, a_p + math.pi + 2.4, 5)
            # วาดปลายโซ่เหวี่ยงรอบวง
            tip_x = int(self.x + math.cos(-a_p) * r_p)
            tip_y = int(self.y + math.sin(-a_p) * r_p)
            self._draw_chain_links(surface, self.x, self.y, tip_x, tip_y, col=WHITE, link_gap=18)

        # ออร่า IronBody รอบตัว
        if self.is_cc_immune():
            r_ib = self.radius + 8
            pygame.draw.circle(surface, GOLD_BRIGHT, (int(self.x), int(self.y)), r_ib, 3)

        atk_prog = 1.0 - (self.whip_anim_timer / 0.22) if self.whip_anim_timer > 0 else 0.0
        pose = "spin" if self.passive_spin_timer > 0 else ("dash" if len(self.ult_cross_steps) > 0 else None)
        draw_chibi_hero_model(
            surface, self, "CHAIN", self.facing_angle,
            is_moving=getattr(self, "_is_moving", False),
            attack_prog=atk_prog, skill_pose=pose
        )

        # วงโซ่คล้องรอบตัวละคร
        ring_a = self.anim_time * 3.0
        for k in range(6):
            a = ring_a + k * (math.pi / 3.0)
            cx = int(self.x + math.cos(a) * (self.radius + 3))
            cy = int(self.y + math.sin(a) * (self.radius + 3))
            pygame.draw.circle(surface, CHAIN_STEEL, (cx, cy), 3)

        # แสดงสถานะปลดล็อก S3/V และจุด Stack Passive 5 ขั้นบนหัว
        if self.hooked_enemy is not None and getattr(self.hooked_enemy, "hp", 0) > 0:
            hk_txt = font_sm.render("CHAIN LOCKED! [Z/C/V READY]", True, GOLD_BRIGHT)
            surface.blit(hk_txt, (self.x - hk_txt.get_width() // 2, self.y - 46))
        else:
            for i in range(5):
                dot_col = GOLD_BRIGHT if i < self.passive_stacks else GRAY
                pygame.draw.circle(surface, dot_col, (int(self.x - 16 + i * 8), int(self.y - self.radius - 12)), 4)
