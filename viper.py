# ================= viper.py (ส่วนที่ 1 / 5) =================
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
VIPER_MINT = (65, 245, 155)
VIPER_NEON = (150, 255, 95)
GOLD_BRIGHT = (255, 232, 125)


class Viper:
    def __init__(self, x, y, dmg_bonus_pct=0.0, hp_bonus_pct=0.0):
        self.x = float(x)
        self.y = float(y)
        self.radius = 19
        self.lv = 1
        self.tree_dmg_bonus = dmg_bonus_pct

        self.max_hp = 880.0 * (1.0 + hp_bonus_pct)
        self.hp = self.max_hp
        self.max_ep = 280.0
        self.ep = 280.0
        self.base_speed = 240.0
        self.speed = self.base_speed

        # โจมตีปกติ (Auto-Target เคียวคู่ทีละข้าง 2 จังหวะ) + Passive ครั้งที่ 7
        self.aa_range = 3.8 * SCALE
        self.aa_cd = 0.0
        self.aa_base_interval = 0.65
        self.locked_target = None
        self.hand_side = 1           # สลับซ้าย (-1) / ขวา (1)
        self.hit_count = 0           # 0..6 (ครั้งที่ 7 เป็น Passive ทุบคู่)
        self.passive_ready = False

        # สกิล 1 (Z): ปาเคียวคู่ 5 ช่อง -> หมุนวน -> กดซ้ำเรียกกลับ
        self.s1_cd = 0.0
        self.s1_ep = 25
        self.sickles_out = False
        self.sickle_state = "NONE"   # "OUT", "SPIN", "RETURN"
        self.sickle_pos = [x, y]
        self.sickle_target = (x, y)
        self.sickle_spin_angle = 0.0
        self.sickle_spin_tick = 0.0
        self.sickle_hit_ids = set()

        # Stack จากเคียวหมุน (สูงสุด 10 Stack, หายทั้งหมดถ้าไม่เก็บเพิ่มใน 5 วิ)
        self.s1_stacks = 0
        self.s1_stack_decay_timer = 0.0

        # สกิล 2 (X): พุ่ง 3 ช่อง + Stun 1 วิ ใช้ 2 Stack (CD 0 วิ / 25 EP)
        self.s2_cd = 0.0
        self.s2_ep = 25

        # สกิล 3 (C): ชาร์จปาเคียวสี่เหลี่ยม 3x8 ช่อง True Damage 450 + ผลักถอยหลัง (CD 15 วิ / 35 EP)
        self.s3_cd = 0.0
        self.s3_ep = 35

        # สกิล 4 (V - Ultimate Auto-Target): สับทุก 0.75 วิ นาน 5 วิ + อมตะ (CD 35 วิ / 65 EP)
        self.s4_cd = 0.0
        self.s4_ep = 65
        self.ult_timer = 0.0
        self.ult_tick_timer = 0.0
        self.ult_current_target = None

        # สถานะและแอนิเมชัน
        self.invuln_timer = 0.0
        self.stun_timer = 0.0
        self.slow_timer = 0.0
        self.anim_time = 0.0
        self.facing_angle = 0.0
        self.slash_anim_timer = 0.0
        self.last_mouse_pos = (x + 100, y)

        # เอฟเฟกต์ภาพ
        self.slashes = []
        self.dash_lines = []
        self.rect_beams = []
        self.sparks = []
# ================= viper.py (ส่วนที่ 2 / 5) =================
    def get_damage_multiplier(self):
        return 1.0 + self.tree_dmg_bonus

    def is_cc_immune(self):
        return self.ult_timer > 0

    def apply_stun(self, duration, damage_texts=None):
        if self.is_cc_immune():
            return
        self.stun_timer = max(self.stun_timer, float(duration))

    def apply_slow(self, duration):
        if self.is_cc_immune():
            return
        self.slow_timer = max(self.slow_timer, float(duration))

    def take_damage(self, amount):
        # อมตะระหว่างสกิล Ultimate (V) 5 วินาทีเต็ม
        if self.invuln_timer > 0 or self.ult_timer > 0:
            return
        self.hp = max(0.0, self.hp - float(amount))
        self.invuln_timer = 0.40

    def _spawn_sparks(self, x, y, count=10, col=VIPER_MINT, speed_max=210.0):
        for _ in range(count):
            ang = random.uniform(0, math.pi * 2)
            spd = random.uniform(50.0, speed_max)
            self.sparks.append({
                "x": float(x), "y": float(y),
                "vx": math.cos(ang) * spd,
                "vy": math.sin(ang) * spd,
                "r": random.randint(2, 5),
                "timer": random.uniform(0.18, 0.38),
                "max_t": 0.38,
                "col": random.choice([col, VIPER_NEON, WHITE]),
            })

    def _spawn_sickle_slash(self, x, y, ang, side=1, cross=False, col=VIPER_MINT):
        self.slashes.append({
            "x": float(x), "y": float(y),
            "ang": float(ang),
            "side": side,
            "cross": cross,
            "col": col,
            "timer": 0.22,
            "max_t": 0.22,
        })

    def _find_nearest_enemy(self, enemies, max_range=999999.0):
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
# ================= viper.py (ส่วนที่ 3 / 5) =================
    def update(self, dt, keys, mouse_pos, enemies, damage_texts):
        self.anim_time += dt
        self.last_mouse_pos = mouse_pos
        self.ep = min(self.max_ep, self.ep + 2.8 * dt)

        for attr in ("invuln_timer", "aa_cd", "s1_cd", "s2_cd", "s3_cd", "s4_cd",
                     "slash_anim_timer", "stun_timer", "slow_timer"):
            val = getattr(self, attr, 0.0)
            if val > 0:
                setattr(self, attr, max(0.0, val - dt))

        # ระบบหมดอายุของ Stack (หากไม่เก็บเพิ่มภายใน 5 วินาที Stack หายหมดทันที)
        if self.s1_stacks > 0:
            self.s1_stack_decay_timer -= dt
            if self.s1_stack_decay_timer <= 0:
                self.s1_stacks = 0
                self.s1_stack_decay_timer = 0.0

        self.locked_target = self._find_nearest_enemy(enemies, self.aa_range)

        # 1. อัปเดตเคียวคู่สกิล 1 (Z) ที่ปาออกไป
        # 1. อัปเดตเคียวคู่สกิล 1 (Z) ที่ปาออกไป
        if self.sickles_out:
            self.sickle_spin_angle = (self.sickle_spin_angle + dt * 20.0) % (math.pi * 2)
            sx, sy = self.sickle_pos
            tx, ty = self.sickle_target
            spin_r = 2.1 * SCALE

            if self.sickle_state == "OUT":
                dx, dy = tx - sx, ty - sy
                dist = math.hypot(dx, dy)
                fly_spd = 920.0
                step = fly_spd * dt
                dmg_fly = (135.0 + self.lv * 40.0) * self.get_damage_multiplier()

                if dist <= step:
                    self.sickle_pos = [tx, ty]
                    self.sickle_state = "SPIN"
                    self.sickle_spin_tick = 0.0
                else:
                    self.sickle_pos = [sx + (dx / dist) * step, sy + (dy / dist) * step]

                cur_sx, cur_sy = self.sickle_pos
                for e in enemies:
                    if id(e) not in self.sickle_hit_ids and math.hypot(e.x - cur_sx, e.y - cur_sy) <= spin_r + e.radius:
                        self.sickle_hit_ids.add(id(e))
                        e.take_damage(dmg_fly, damage_texts, VIPER_MINT, is_crit=True)
                        self._spawn_sparks(e.x, e.y, count=6, col=VIPER_MINT)

            elif self.sickle_state == "SPIN":
                # หมุนวนอยู่กับที่: 1 รอบ = 1 วินาที ดาเมจ 150 + Lv * 25 และเก็บ Stack ละ 1 (สูงสุด 10)
                self.sickle_spin_tick -= dt
                if self.sickle_spin_tick <= 0:
                    self.sickle_spin_tick += 1.0
                    dmg_spin = (150.0 + self.lv * 25.0) * self.get_damage_multiplier()
                    hit_spin_any = False
                    for e in enemies:
                        if math.hypot(e.x - sx, e.y - sy) <= spin_r + e.radius:
                            e.take_damage(dmg_spin, damage_texts, VIPER_NEON, is_crit=True)
                            self._spawn_sparks(e.x, e.y, count=6, col=VIPER_NEON)
                            if self.s1_stacks < 10:
                                self.s1_stacks += 1
                            self.s1_stack_decay_timer = 5.0
                            hit_spin_any = True
                    if hit_spin_any:
                        self._spawn_sparks(sx, sy, count=8, col=GOLD_BRIGHT)

            elif self.sickle_state == "RETURN":
                dx, dy = self.x - sx, self.y - sy
                dist = math.hypot(dx, dy)
                ret_spd = 1050.0
                step = ret_spd * dt
                dmg_ret = (135.0 + self.lv * 40.0) * self.get_damage_multiplier()

                for e in enemies:
                    if id(e) not in self.sickle_hit_ids and math.hypot(e.x - sx, e.y - sy) <= spin_r + e.radius:
                        self.sickle_hit_ids.add(id(e))
                        e.take_damage(dmg_ret, damage_texts, VIPER_MINT, is_crit=True)
                        self._spawn_sparks(e.x, e.y, count=6, col=VIPER_MINT)

                if dist <= step + 14.0:
                    self.sickles_out = False
                    self.sickle_state = "NONE"
                    self.s1_cd = 8.0
                else:
                    self.sickle_pos = [sx + (dx / dist) * step, sy + (dy / dist) * step]


        # 2. อัปเดตสกิล 4 (V - Ultimate Auto-Target): สับทุก 0.75 วิ นาน 5 วิ + อมตะ
        if self.ult_timer > 0:
            self.ult_timer = max(0.0, self.ult_timer - dt)
            self.ult_tick_timer -= dt

            # หากเป้าหมายเดิมตายหรือหายไป ให้หาศัตรูตัวถัดไปที่ใกล้ที่สุดทันที
            if self.ult_current_target is None or self.ult_current_target not in enemies or self.ult_current_target.hp <= 0:
                self.ult_current_target = self._find_nearest_enemy(enemies, 14.0 * SCALE)

            if self.ult_tick_timer <= 0:
                self.ult_tick_timer += 0.75
                if self.ult_current_target is None or self.ult_current_target not in enemies or self.ult_current_target.hp <= 0:
                    self.ult_current_target = self._find_nearest_enemy(enemies, 14.0 * SCALE)

                tgt = self.ult_current_target
                if tgt is not None:
                    old_x, old_y = self.x, self.y
                    ang_to = math.atan2(tgt.y - self.y, tgt.x - self.x)
                    self.facing_angle = ang_to
                    # วาร์ปพุ่งไปสับข้างตัวเป้าหมาย
                    self.x = max(self.radius, min(WIDTH - self.radius, tgt.x - math.cos(ang_to) * (tgt.radius + 14)))
                    self.y = max(self.radius, min(HEIGHT - self.radius, tgt.y - math.sin(ang_to) * (tgt.radius + 14)))

                    self.dash_lines.append({
                        "sx": old_x, "sy": old_y, "ex": self.x, "ey": self.y,
                        "col": GOLD_BRIGHT, "timer": 0.28, "max_t": 0.28
                    })
                    self._spawn_sickle_slash(tgt.x, tgt.y, ang_to, cross=True, col=GOLD_BRIGHT)

                    ult_dmg = (350.0 + self.lv * 60.0) * self.get_damage_multiplier()
                    tgt.take_damage(ult_dmg, damage_texts, GOLD_BRIGHT, is_crit=True)
                    self._spawn_sparks(tgt.x, tgt.y, count=12, col=GOLD_BRIGHT, speed_max=240.0)

                    # ถ้าเป้าหมายตายแล้ว ให้สลับไปตัวที่ใกล้ที่สุดตัวถัดไปทันที
                    if tgt.hp <= 0:
                        self.ult_current_target = self._find_nearest_enemy(enemies, 14.0 * SCALE)

        # ทิศทางหันหน้าและการเดินปกติ (ถ้าไม่ได้กำลังร่ายอัลติเมท)
        if self.ult_timer <= 0:
            if self.locked_target is not None:
                self.facing_angle = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
            else:
                mx, my = mouse_pos
                self.facing_angle = math.atan2(my - self.y, mx - self.x)

            self._is_moving = False
            if self.stun_timer <= 0:
                spd = self.speed * (0.5 if self.slow_timer > 0 else 1.0)
                move_x = (1 if keys[pygame.K_d] else 0) - (1 if keys[pygame.K_a] else 0)
                move_y = (1 if keys[pygame.K_s] else 0) - (1 if keys[pygame.K_w] else 0)
                self._is_moving = (move_x != 0 or move_y != 0)
                if self._is_moving:
                    length = math.hypot(move_x, move_y)
                    self.x = max(self.radius, min(WIDTH - self.radius, self.x + (move_x / length) * spd * dt))
                    self.y = max(self.radius, min(HEIGHT - self.radius, self.y + (move_y / length) * spd * dt))

            if keys[pygame.K_SPACE] and self.stun_timer <= 0:
                self.basic_attack(damage_texts, enemies)

        # อัปเดตเอฟเฟกต์ภาพ
        for lst in (self.slashes, self.dash_lines, self.rect_beams):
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
# ================= viper.py (ส่วนที่ 4 / 5) =================
    def basic_attack(self, damage_texts, enemies=None):
        """โจมตีปกติ Auto-Target ฟันเคียวคู่ทีละข้าง 2 จังหวะ (ช่วงปาเคียวออกไปจะตีปกติไม่ได้)"""
        if self.sickles_out or self.aa_cd > 0 or self.locked_target is None or self.ult_timer > 0:
            return
        if not enemies:
            return

        self.aa_cd = self.aa_base_interval
        self.slash_anim_timer = 0.20
        tgt = self.locked_target
        ang = math.atan2(tgt.y - self.y, tgt.x - self.x)
        self.facing_angle = ang

        if self.passive_ready:
            # Passive: โจมตีปกติครบ 6 ครั้ง ครั้งที่ 7 ใช้เคียวสองข้างทุบลงพื้น ดาเมจ 500 + Knockup
            self.passive_ready = False
            self.hit_count = 0
            p_dmg = 500.0 * self.get_damage_multiplier()
            slam_r = 2.4 * SCALE

            self._spawn_sickle_slash(tgt.x, tgt.y, ang, cross=True, col=VIPER_NEON)
            self._spawn_sparks(tgt.x, tgt.y, count=14, col=VIPER_NEON, speed_max=230.0)

            for e in enemies:
                if math.hypot(e.x - tgt.x, e.y - tgt.y) <= slam_r + e.radius:
                    e.take_damage(p_dmg, damage_texts, VIPER_NEON, is_crit=True)
                    if hasattr(e, "apply_knockup"):
                        e.apply_knockup(0.80)
                    else:
                        e.apply_stun(0.80)
        else:
            # โจมตีปกติ: ฟันด้วยเคียวคู่ทีละข้าง (2 จังหวะต่อเนื่อง) ดาเมจ 220 + Lv * 50
            self.hand_side *= -1
            dmg = (220.0 + self.lv * 50.0) * self.get_damage_multiplier()
            hit_r = 2.0 * SCALE

            self._spawn_sickle_slash(tgt.x, tgt.y, ang, side=self.hand_side, cross=False, col=VIPER_MINT)
            for e in enemies:
                if math.hypot(e.x - tgt.x, e.y - tgt.y) <= hit_r + e.radius:
                    e.take_damage(dmg, damage_texts, VIPER_MINT)
                    self._spawn_sparks(e.x, e.y, count=6, col=VIPER_MINT)

            self.hit_count += 1
            if self.hit_count >= 6:
                self.hit_count = 0
                self.passive_ready = True

    def cast_skill_1(self, target_pos=None):
        """สกิล 1 (Z - เล็งจุดปา): กดครั้งแรกปาเคียวคู่ 5 ช่องหมุนวน / กดซ้ำเรียกเคียวกลับมือ"""
        if self.sickles_out:
            if self.sickle_state != "RETURN":
                self.sickle_state = "RETURN"
                self.sickle_hit_ids.clear()
            return True

        if self.s1_cd > 0 or self.ep < self.s1_ep:
            return False

        self.ep -= self.s1_ep
        px, py = target_pos or self.last_mouse_pos
        max_px = 5.0 * SCALE
        dx, dy = px - self.x, py - self.y
        dist = math.hypot(dx, dy)
        if dist > max_px and dist > 0.001:
            tx = self.x + (dx / dist) * max_px
            ty = self.y + (dy / dist) * max_px
        elif dist <= 10.0:
            tx = self.x + math.cos(self.facing_angle) * max_px
            ty = self.y + math.sin(self.facing_angle) * max_px
        else:
            tx, ty = float(px), float(py)

        self.facing_angle = math.atan2(ty - self.y, tx - self.x)
        self.sickles_out = True
        self.sickle_state = "OUT"
        self.sickle_pos = [self.x, self.y]
        self.sickle_target = (tx, ty)
        self.sickle_hit_ids.clear()
        return True

    def cast_skill_2(self, target_pos=None, enemies=None, damage_texts=None):
        """สกิล 2 (X - เล็งทิศทาง): พุ่ง 3 ช่อง (ไม่สร้างดาเมจ) + Stun ศัตรูที่ผ่าน 1 วิ ใช้ 2 Stack (CD 0 วิ / 25 EP)"""
        if self.s1_stacks < 2 or self.ep < self.s2_ep:
            return False

        self.ep -= self.s2_ep
        self.s1_stacks -= 2

        px, py = target_pos or self.last_mouse_pos
        ang = math.atan2(py - self.y, px - self.x)
        self.facing_angle = ang

        dash_dist = 3.0 * SCALE
        sx, sy = self.x, self.y
        ex = max(self.radius, min(WIDTH - self.radius, sx + math.cos(ang) * dash_dist))
        ey = max(self.radius, min(HEIGHT - self.radius, sy + math.sin(ang) * dash_dist))

        self.x, self.y = ex, ey
        self.dash_lines.append({
            "sx": sx, "sy": sy, "ex": ex, "ey": ey,
            "col": CYAN, "timer": 0.26, "max_t": 0.26
        })
        self._spawn_sparks(sx, sy, count=7, col=CYAN)
        self._spawn_sparks(ex, ey, count=9, col=VIPER_MINT)

        e_list = enemies if enemies is not None else getattr(self, "_cached_enemies", [])
        seg_dx, seg_dy = ex - sx, ey - sy
        seg_len2 = seg_dx * seg_dx + seg_dy * seg_dy

        for e in e_list:
            if seg_len2 <= 0.001:
                dist = math.hypot(e.x - sx, e.y - sy)
            else:
                t = max(0.0, min(1.0, ((e.x - sx) * seg_dx + (e.y - sy) * seg_dy) / seg_len2))
                qx, qy = sx + t * seg_dx, sy + t * seg_dy
                dist = math.hypot(e.x - qx, e.y - qy)
            if dist <= 34.0 + e.radius:
                e.apply_stun(1.0)
                self._spawn_sparks(e.x, e.y, count=6, col=CYAN)
        return True

    def cast_skill_3(self, target_pos=None, enemies=None, damage_texts=None):
        """สกิล 3 (C - เล็งทิศทาง): ชาร์จปาเคียวพื้นที่สี่เหลี่ยม 3x8 ช่อง True Damage 450 + ผลักถอยหลัง (CD 15 วิ / 35 EP)"""
        if self.s3_cd > 0 or self.ep < self.s3_ep:
            return False

        self.ep -= self.s3_ep
        self.s3_cd = 15.0
        self.slash_anim_timer = 0.25

        px, py = target_pos or self.last_mouse_pos
        ang = math.atan2(py - self.y, px - self.x)
        self.facing_angle = ang

        rect_w = 3.0 * SCALE
        rect_l = 8.0 * SCALE
        half_w = rect_w / 2.0
        cos_a, sin_a = math.cos(ang), math.sin(ang)

        self.rect_beams.append({
            "x": self.x, "y": self.y, "ang": ang,
            "w": rect_w, "l": rect_l, "timer": 0.34, "max_t": 0.34
        })

        e_list = enemies if enemies is not None else getattr(self, "_cached_enemies", [])
        for e in e_list:
            dx, dy = e.x - self.x, e.y - self.y
            along = dx * cos_a + dy * sin_a
            perp = abs(-dx * sin_a + dy * cos_a)
            if -10.0 <= along <= rect_l + e.radius and perp <= half_w + e.radius:
                e.hp -= 450.0
                if isinstance(damage_texts, list):
                    from main import DamageText
                    damage_texts.append(DamageText(e.x, e.y - e.radius, 450.0, color=WHITE, is_crit=True))
                e.apply_knockback(self.x, self.y, 45.0)
                self._spawn_sparks(e.x, e.y, count=10, col=VIPER_NEON)
        return True

    def cast_skill_4(self, target_pos=None, enemies=None, damage_texts=None):
        """สกิล 4 (V - Ultimate Auto-Target): สับศัตรูใกล้สุดทุก 0.75 วิ นาน 5 วิ + อมตะ (CD 35 วิ / 65 EP)"""
        if self.s4_cd > 0 or self.ep < self.s4_ep:
            return False

        self.ep -= self.s4_ep
        self.s4_cd = 35.0
        self.ult_timer = 5.0
        self.ult_tick_timer = 0.0
        e_list = enemies if enemies is not None else getattr(self, "_cached_enemies", [])
        self.ult_current_target = self._find_nearest_enemy(e_list, 14.0 * SCALE)
        self._spawn_sparks(self.x, self.y, count=20, col=GOLD_BRIGHT, speed_max=250.0)
        return True

# ================= viper.py (ส่วนที่ 5 / 5) =================
    def _draw_viper_effects(self, surface):
        # 1. ลำแสงชาร์จปาเคียวสี่เหลี่ยม 3x8 ช่อง (Skill 3 - C)
        for bm in self.rect_beams:
            ratio = max(0.0, bm["timer"] / max(0.01, bm["max_t"]))
            bx, by = bm["x"], bm["y"]
            ang = bm["ang"]
            cos_a, sin_a = math.cos(ang), math.sin(ang)
            perp_x, perp_y = -sin_a * (bm["w"] / 2.0), cos_a * (bm["w"] / 2.0)
            ex, ey = bx + cos_a * bm["l"], by + sin_a * bm["l"]

            pts = [
                (bx + perp_x, by + perp_y),
                (ex + perp_x, ey + perp_y),
                (ex - perp_x, ey - perp_y),
                (bx - perp_x, by - perp_y),
            ]
            beam_surf = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
            pygame.draw.polygon(beam_surf, (*VIPER_NEON, int(85 * ratio)), pts)
            surface.blit(beam_surf, (0, 0))
            pygame.draw.polygon(surface, VIPER_NEON, pts, max(2, int(4 * ratio)))
            pygame.draw.line(surface, WHITE, (bx, by), (ex, ey), max(2, int(6 * ratio)))

        # 2. เส้นพุ่งหลบ (Skill 2) และเส้นวาร์ปสับสีทอง (Ultimate V)
        for dl in self.dash_lines:
            ratio = max(0.0, dl["timer"] / max(0.01, dl["max_t"]))
            pygame.draw.line(surface, dl["col"], (dl["sx"], dl["sy"]), (dl["ex"], dl["ey"]), max(2, int(10 * ratio)))
            pygame.draw.line(surface, WHITE, (dl["sx"], dl["sy"]), (dl["ex"], dl["ey"]), max(1, int(3 * ratio)))

        # 3. รอยฟันเคียวคู่กากบาท (โจมตีปกติ / Passive / Ultimate)
        for sl in self.slashes:
            ratio = max(0.0, sl["timer"] / max(0.01, sl["max_t"]))
            cx, cy = int(sl["x"]), int(sl["y"])
            sz = int(34 * (1.2 - 0.3 * ratio))
            col = sl["col"]
            if sl["cross"]:
                pygame.draw.line(surface, col, (cx - sz, cy - sz), (cx + sz, cy + sz), max(2, int(6 * ratio)))
                pygame.draw.line(surface, col, (cx - sz, cy + sz), (cx + sz, cy - sz), max(2, int(6 * ratio)))
                pygame.draw.line(surface, WHITE, (cx - sz + 4, cy - sz + 4), (cx + sz - 4, cy + sz - 4), 2)
                pygame.draw.line(surface, WHITE, (cx - sz + 4, cy + sz - 4), (cx + sz - 4, cy - sz + 4), 2)
            else:
                s_dir = sl["side"]
                p1 = (cx - sz, cy - sz * s_dir)
                p2 = (cx + sz, cy + sz * s_dir)
                pygame.draw.line(surface, col, p1, p2, max(2, int(6 * ratio)))
                pygame.draw.line(surface, WHITE, p1, p2, 2)

        # 4. เคียวคู่ที่ปาออกไปหมุนวนกลางอากาศ (Skill 1 - Z)
        if self.sickles_out:
            sx, sy = int(self.sickle_pos[0]), int(self.sickle_pos[1])
            spin_r = int(2.1 * SCALE)
            pygame.draw.circle(surface, VIPER_MINT, (sx, sy), spin_r, 2)
            rect = pygame.Rect(sx - spin_r, sy - spin_r, spin_r * 2, spin_r * 2)
            a_sp = self.sickle_spin_angle
            pygame.draw.arc(surface, VIPER_NEON, rect, a_sp, a_sp + 2.2, 5)
            pygame.draw.arc(surface, WHITE, rect, a_sp + math.pi, a_sp + math.pi + 2.2, 4)

            # วาดเคียวเล็ก 2 อันหมุนสวนทางกันตรงกลางวงพายุ
            for side_k in (0, math.pi):
                ka = a_sp + side_k
                kx = sx + math.cos(ka) * 18
                ky = sy + math.sin(ka) * 18
                pygame.draw.circle(surface, WHITE, (int(kx), int(ky)), 5)

        # 5. สะเก็ดพลังสีเขียวมรกต
        for sp in self.sparks:
            ratio = max(0.0, sp["timer"] / max(0.01, sp["max_t"]))
            pygame.draw.circle(surface, sp["col"], (int(sp["x"]), int(sp["y"])), max(1, int(sp["r"] * ratio)))

    def _draw_twin_sickles_in_hand(self, surface):
        # ถ้าปาเคียวออกไปอยู่ จะไม่มีเคียวในมือ
        if self.sickles_out:
            return

        ang = self.facing_angle
        cos_a, sin_a = math.cos(ang), math.sin(ang)
        perp = ang + math.pi / 2.0
        cp, sp = math.cos(perp), math.sin(perp)

        b_col = VIPER_NEON if self.passive_ready else CYAN
        for side in (-1, 1):
            thrust = 10 if (self.slash_anim_timer > 0 and self.hand_side == side) else 0
            hx = self.x + cos_a * (14 + thrust) + cp * (15 * side)
            hy = self.y + sin_a * (14 + thrust) + sp * (15 * side)
            tx = hx + cos_a * 16 - cp * (6 * side)
            ty = hy + sin_a * 16 - sp * (6 * side)
            hkx = tx + cp * (10 * side) - cos_a * 5
            hky = ty + sp * (10 * side) - sin_a * 5
            pygame.draw.line(surface, (80, 90, 100), (hx, hy), (tx, ty), 3)
            pygame.draw.line(surface, b_col, (tx, ty), (hkx, hky), 3)
            pygame.draw.circle(surface, WHITE, (int(hkx), int(hky)), 2)


    def draw(self, surface, mouse_pos):
        # วงระยะโจมตีปกติ Auto-Target
        pygame.draw.circle(surface, (48, 68, 58), (int(self.x), int(self.y)), int(self.aa_range), 1)
        if self.locked_target is not None:
            pygame.draw.circle(surface, VIPER_MINT, (int(self.locked_target.x), int(self.locked_target.y)),
                               self.locked_target.radius + 5, 1)

        self._draw_viper_effects(surface)

        # ออร่าอมตะสีทองระหว่างร่าย Ultimate (V)
        if self.ult_timer > 0:
            r_u = self.radius + 9
            rect_u = pygame.Rect(int(self.x - r_u), int(self.y - r_u), r_u * 2, r_u * 2)
            sp_u = self.anim_time * 12.0
            pygame.draw.arc(surface, GOLD_BRIGHT, rect_u, sp_u, sp_u + 2.5, 4)
            pygame.draw.arc(surface, VIPER_NEON, rect_u, sp_u + math.pi, sp_u + math.pi + 2.5, 4)

        # ตัวละคร Viper
        atk_prog = 1.0 - (self.slash_anim_timer / 0.20) if self.slash_anim_timer > 0 else 0.0
        pose = "ult" if self.ult_timer > 0 else ("dash" if len(self.dash_lines) > 0 else None)
        draw_chibi_hero_model(
            surface, self, "VIPER", self.facing_angle,
            is_moving=getattr(self, "_is_moving", False),
            attack_prog=atk_prog, skill_pose=pose
        )


        # แสดง Stack เคียวหมุน (สำหรับพุ่งสกิล X) และจุด Passive 6 ครั้งบนหัว
        if self.s1_stacks > 0:
            st_txt = font_sm.render(f"DASH STACK: {self.s1_stacks}/10", True, CYAN)
            surface.blit(st_txt, (self.x - st_txt.get_width() // 2, self.y - 54))

        if self.passive_ready:
            p_txt = font_sm.render("TWIN SLAM READY!", True, VIPER_NEON)
            surface.blit(p_txt, (self.x - p_txt.get_width() // 2, self.y - 38))
        else:
            for i in range(6):
                dot_col = VIPER_NEON if i < self.hit_count else GRAY
                pygame.draw.circle(surface, dot_col, (int(self.x - 15 + i * 6), int(self.y - self.radius - 10)), 3)
