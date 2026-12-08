# ================= reaper.py (ส่วนที่ 1 / 5) =================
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
SOUL_CRIMSON = (235, 55, 115)
SOUL_VIOLET = (165, 70, 255)


class Reaper:
    def __init__(self, x, y, dmg_bonus_pct=0.0, hp_bonus_pct=0.0):
        self.x = float(x)
        self.y = float(y)
        self.radius = 21
        self.lv = 1
        self.tree_dmg_bonus = dmg_bonus_pct

        self.max_hp = 960.0 * (1.0 + hp_bonus_pct)
        self.hp = self.max_hp
        self.max_ep = 260.0
        self.ep = 260.0
        self.base_speed = 225.0
        self.speed = self.base_speed

        # โจมตีปกติ (รัศมี 4 ช่อง มุม 60 องศา) + Passive 5 Stack
        self.aa_range = 4.0 * SCALE
        self.aa_cone_deg = 60.0
        self.aa_cd = 0.0
        self.aa_base_interval = 0.85
        self.locked_target = None

        self.hit_count = 0           # นับ 0..5 (ระหว่างบัฟทำงานจะเป็น 0 ตลอด)
        self.passive_buff_timer = 0.0  # บัฟตีเร็วนาน 3 วินาที

        # สกิล 1 (Z): เพิ่มดาเมจ +60% นาน 3 วินาที
        self.s1_cd = 0.0
        self.s1_ep = 25
        self.s1_buff_timer = 0.0

        # สกิล 2 (X): พุ่ง 5 ช่อง เก็บ Stack ได้สูงสุด 3 ครั้ง (CD 1 วิ / รีชาร์จ 8 วิ)
        self.s2_cd = 0.0
        self.s2_ep = 20
        self.s2_stacks = 3
        self.s2_max_stacks = 3
        self.s2_recharge_timer = 0.0
        self.s2_recharge_time = 8.0

        # สกิล 3 (C): เกี่ยวรวบรูปกรวย 45 องศา รัศมี 4.5 ช่อง
        self.s3_cd = 0.0
        self.s3_ep = 35

        # สกิล 4 (V - Ultimate): กรงกักขังรัศมี 3 ช่อง นาน 5 วินาที
        self.s4_cd = 0.0
        self.s4_ep = 50
        self.cages = []

        # สถานะและตัวแปรแอนิเมชัน
        self.invuln_timer = 0.0
        self.stun_timer = 0.0
        self.slow_timer = 0.0
        self.anim_time = 0.0
        self.facing_angle = 0.0
        self.scythe_swing_timer = 0.0
        self.scythe_swing_dir = 1
        self.last_mouse_pos = (x + 100, y)

        # เอฟเฟกต์ภาพ
        self.slash_fx = []
        self.dash_trails = []
        self.hook_fx = []
        self.sparks = []
# ================= reaper.py (ส่วนที่ 2 / 5) =================
    def get_damage_multiplier(self):
        # สกิล 1 (Z) เพิ่มดาเมจ +60% นาน 3 วินาที
        s1_mult = 1.60 if self.s1_buff_timer > 0 else 1.0
        return (1.0 + self.tree_dmg_bonus) * s1_mult

    def get_current_aa_interval(self):
        # Passive ทำงาน: โจมตีเร็วขึ้น +45% นาน 3 วินาที
        if self.passive_buff_timer > 0:
            return max(0.12, self.aa_base_interval / 1.45)
        return self.aa_base_interval

    def apply_stun(self, duration, damage_texts=None):
        self.stun_timer = max(self.stun_timer, float(duration))

    def apply_slow(self, duration):
        self.slow_timer = max(self.slow_timer, float(duration))

    def take_damage(self, amount):
        if self.invuln_timer > 0:
            return
        self.hp = max(0.0, self.hp - float(amount))
        self.invuln_timer = 0.45

    def _spawn_sparks(self, x, y, count=10, col=SOUL_VIOLET, speed_max=200.0):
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
                "col": random.choice([col, SOUL_CRIMSON, WHITE]),
            })

    def _spawn_scythe_slash(self, x, y, angle, radius, cone_deg, empowered=False):
        self.slash_fx.append({
            "x": float(x), "y": float(y),
            "ang": float(angle),
            "r": float(radius),
            "cone": float(cone_deg),
            "empowered": empowered,
            "timer": 0.24,
            "max_t": 0.24,
        })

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
# ================= reaper.py (ส่วนที่ 3 / 5) =================
    def update(self, dt, keys, mouse_pos, enemies, damage_texts):
        self.anim_time += dt
        self.last_mouse_pos = mouse_pos
        self.ep = min(self.max_ep, self.ep + 2.5 * dt)

        for attr in ("invuln_timer", "aa_cd", "s1_cd", "s2_cd", "s3_cd", "s4_cd",
                     "s1_buff_timer", "passive_buff_timer", "scythe_swing_timer",
                     "stun_timer", "slow_timer"):
            val = getattr(self, attr, 0.0)
            if val > 0:
                setattr(self, attr, max(0.0, val - dt))

        # ระหว่างที่ Passive ทำงาน Stack จะอยู่ที่ 0 เสมอ
        if self.passive_buff_timer > 0:
            self.hit_count = 0

        # รีชาร์จ Stack สกิล 2 (X) ทุกๆ 8 วินาที สูงสุด 3 ครั้ง
        if self.s2_stacks < self.s2_max_stacks:
            self.s2_recharge_timer += dt
            if self.s2_recharge_timer >= self.s2_recharge_time:
                self.s2_recharge_timer -= self.s2_recharge_time
                self.s2_stacks += 1
        else:
            self.s2_recharge_timer = 0.0

        self.locked_target = self._find_nearest_enemy(enemies, self.aa_range)

        if self.locked_target is not None:
            self.facing_angle = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
        else:
            mx, my = mouse_pos
            self.facing_angle = math.atan2(my - self.y, mx - self.x)

        # การเคลื่อนที่
        if self.stun_timer <= 0:
            spd = self.speed * (0.5 if self.slow_timer > 0 else 1.0)
            move_x = (1 if keys[pygame.K_d] else 0) - (1 if keys[pygame.K_a] else 0)
            move_y = (1 if keys[pygame.K_s] else 0) - (1 if keys[pygame.K_w] else 0)
            self._is_moving = (move_x != 0 or move_y != 0)
            if self._is_moving:
                length = math.hypot(move_x, move_y)
                self.x = max(self.radius, min(WIDTH - self.radius, self.x + (move_x / length) * spd * dt))
                self.y = max(self.radius, min(HEIGHT - self.radius, self.y + (move_y / length) * spd * dt))

        # โจมตีปกติอัตโนมัติ
        if keys[pygame.K_SPACE] and self.stun_timer <= 0:
            self.basic_attack(damage_texts, enemies)

        # อัปเดตกรงอาณาเขตสกิล 4 (V - Ultimate): กักขังศัตรูทุกตัวที่อยู่ในวงไม่ให้เดินออกนอกวงได้ 5 วินาที
        for cg in self.cages[:]:
            cg["timer"] -= dt
            cx, cy = cg["x"], cg["y"]
            cr = cg["radius"]

            # จับศัตรูที่อยู่ภายในวงเข้าสู่รายชื่อผู้ถูกกักขัง และตรึงให้อยู่ภายในขอบวงเสมอ
            for e in enemies:
                dist = math.hypot(e.x - cx, e.y - cy)
                if dist <= cr:
                    cg["trapped_ids"].add(id(e))
                if id(e) in cg["trapped_ids"]:
                    max_in_r = max(8.0, cr - e.radius * 0.5)
                    if dist > max_in_r and dist > 0.001:
                        e.x = cx + ((e.x - cx) / dist) * max_in_r
                        e.y = cy + ((e.y - cy) / dist) * max_in_r

            if cg["timer"] <= 0:
                self.cages.remove(cg)

        # อัปเดตเอฟเฟกต์ภาพ
        for lst in (self.slash_fx, self.dash_trails, self.hook_fx):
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
# ================= reaper.py (ส่วนที่ 4 / 5) =================
    def basic_attack(self, damage_texts, enemies=None):
        """โจมตีปกติ Auto-Target ฟาดเคียวรัศมี 4 ช่อง 60 องศา + นับ Passive 5 ครั้ง"""
        if self.aa_cd > 0 or self.locked_target is None or not enemies:
            return

        self.aa_cd = self.get_current_aa_interval()
        self.scythe_swing_timer = 0.22
        self.scythe_swing_dir *= -1

        ang = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
        self.facing_angle = ang
        half_cone = math.radians(self.aa_cone_deg / 2.0)

        dmg = (200.0 + self.lv * 65.0) * self.get_damage_multiplier()
        is_emp = (self.s1_buff_timer > 0 or self.passive_buff_timer > 0)
        self._spawn_scythe_slash(self.x, self.y, ang, self.aa_range, self.aa_cone_deg, empowered=is_emp)

        hit_landed = False
        for e in enemies:
            dist = math.hypot(e.x - self.x, e.y - self.y)
            if dist <= self.aa_range + e.radius:
                e_ang = math.atan2(e.y - self.y, e.x - self.x)
                if self._angle_diff(e_ang, ang) <= half_cone + 0.14:
                    e.take_damage(dmg, damage_texts, SOUL_CRIMSON if is_emp else SOUL_VIOLET, is_crit=is_emp)
                    self._spawn_sparks(e.x, e.y, count=7, col=SOUL_CRIMSON if is_emp else SOUL_VIOLET)
                    hit_landed = True

        # Passive: โจมตีครบ 5 ครั้ง จะตีเร็วขึ้น 3 วิ (ระหว่างบัฟทำงานไม่เพิ่ม Stack)
        if hit_landed and self.passive_buff_timer <= 0:
            self.hit_count += 1
            if self.hit_count >= 5:
                self.hit_count = 0
                self.passive_buff_timer = 3.0
                self._spawn_sparks(self.x, self.y, count=16, col=CYAN, speed_max=230.0)

    def cast_skill_1(self, target_pos=None):
        """สกิล 1 (Z): เพิ่มดาเมจ +60% นาน 3 วิ (CD 8 วิ / 25 EP)"""
        if self.s1_cd > 0 or self.ep < self.s1_ep:
            return False
        self.ep -= self.s1_ep
        self.s1_cd = 8.0
        self.s1_buff_timer = 3.0
        if target_pos:
            tx, ty = target_pos
            self.facing_angle = math.atan2(ty - self.y, tx - self.x)
        self._spawn_sparks(self.x, self.y, count=18, col=SOUL_CRIMSON, speed_max=240.0)
        return True

    def cast_skill_2(self, target_pos=None, enemies=None, damage_texts=None):
        """สกิล 2 (X - เล็งทิศทาง): พุ่ง 5 ช่อง ดาเมจ 250+Lv*60 สูงสุด 3 Stack (CD 1 วิ / รีชาร์จ 8 วิ / 20 EP)"""
        if self.s2_cd > 0 or self.s2_stacks <= 0 or self.ep < self.s2_ep:
            return False

        self.ep -= self.s2_ep
        self.s2_cd = 1.0
        self.s2_stacks -= 1

        px, py = target_pos or self.last_mouse_pos
        ang = math.atan2(py - self.y, px - self.x)
        self.facing_angle = ang

        dash_dist = 5.0 * SCALE
        sx, sy = self.x, self.y
        ex = max(self.radius, min(WIDTH - self.radius, sx + math.cos(ang) * dash_dist))
        ey = max(self.radius, min(HEIGHT - self.radius, sy + math.sin(ang) * dash_dist))

        self.x, self.y = ex, ey
        self.invuln_timer = max(self.invuln_timer, 0.22)
        self.dash_trails.append({
            "sx": sx, "sy": sy, "ex": ex, "ey": ey,
            "timer": 0.30, "max_t": 0.30
        })
        self._spawn_sparks(sx, sy, count=8, col=SOUL_VIOLET)
        self._spawn_sparks(ex, ey, count=12, col=SOUL_CRIMSON)

        e_list = enemies if enemies is not None else getattr(self, "_cached_enemies", [])
        dmg = (250.0 + self.lv * 60.0) * self.get_damage_multiplier()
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
                e.take_damage(dmg, damage_texts, SOUL_CRIMSON, is_crit=True)
                self._spawn_sparks(e.x, e.y, count=7, col=SOUL_CRIMSON)
        return True

    def cast_skill_3(self, target_pos=None, enemies=None, damage_texts=None):
        """สกิล 3 (C - เล็งทิศทาง): เกี่ยวรวบศัตรูในระยะกรวย 45 องศา รัศมี 4.5 ช่อง ดาเมจ 300+Lv*20 (CD 12 วิ / 35 EP)"""
        if self.s3_cd > 0 or self.ep < self.s3_ep:
            return False

        self.ep -= self.s3_ep
        self.s3_cd = 12.0
        self.scythe_swing_timer = 0.25

        px, py = target_pos or self.last_mouse_pos
        ang = math.atan2(py - self.y, px - self.x)
        self.facing_angle = ang

        cone_r = 4.5 * SCALE
        half_cone = math.radians(45.0 / 2.0)
        dmg = (300.0 + self.lv * 20.0) * self.get_damage_multiplier()

        self.hook_fx.append({
            "x": self.x, "y": self.y, "ang": ang,
            "r": cone_r, "cone": 45.0, "timer": 0.32, "max_t": 0.32
        })

        e_list = enemies if enemies is not None else getattr(self, "_cached_enemies", [])
        for e in e_list:
            dist = math.hypot(e.x - self.x, e.y - self.y)
            if dist <= cone_r + e.radius:
                e_ang = math.atan2(e.y - self.y, e.x - self.x)
                if self._angle_diff(e_ang, ang) <= half_cone + 0.14:
                    pull_dist = self.radius + e.radius + 14.0
                    e.x = self.x + math.cos(ang) * pull_dist
                    e.y = self.y + math.sin(ang) * pull_dist
                    e.take_damage(dmg, damage_texts, PURPLE, is_crit=True)
                    e.apply_stun(0.35)
                    self._spawn_sparks(e.x, e.y, count=9, col=PURPLE)
        return True

    def cast_skill_4(self, target_pos=None, enemies=None, damage_texts=None):
        """สกิล 4 (V - Ultimate เล็งจุดวาง): สร้างวงอาณาเขตรัศมี 3 ช่อง นาน 5 วิ กักขังศัตรูไม่ให้ออกนอกวง (CD 25 วิ / 50 EP)"""
        if self.s4_cd > 0 or self.ep < self.s4_ep:
            return False

        self.ep -= self.s4_ep
        self.s4_cd = 25.0

        px, py = target_pos or self.last_mouse_pos
        max_cast_px = 8.5 * SCALE
        dx, dy = px - self.x, py - self.y
        dist = math.hypot(dx, dy)
        if dist > max_cast_px and dist > 0.001:
            tx = self.x + (dx / dist) * max_cast_px
            ty = self.y + (dy / dist) * max_cast_px
        else:
            tx, ty = float(px), float(py)

        self.facing_angle = math.atan2(ty - self.y, tx - self.x)
        cage_r = 3.0 * SCALE

        e_list = enemies if enemies is not None else getattr(self, "_cached_enemies", [])
        trapped = {id(e) for e in e_list if math.hypot(e.x - tx, e.y - ty) <= cage_r + e.radius}

        self.cages.append({
            "x": tx, "y": ty,
            "radius": cage_r,
            "timer": 5.0,
            "trapped_ids": trapped,
        })
        self._spawn_sparks(tx, ty, count=20, col=SOUL_CRIMSON, speed_max=240.0)
        return True

# ================= reaper.py (ส่วนที่ 5 / 5) =================
    def _draw_reaper_effects(self, surface):
        # 1. กรงอาณาเขตกักขังวิญญาณ (Ultimate V)
        for cg in self.cages:
            cx, cy = int(cg["x"]), int(cg["y"])
            cr = int(cg["radius"])
            cage_surf = pygame.Surface((cr * 2 + 12, cr * 2 + 12), pygame.SRCALPHA)
            pygame.draw.circle(cage_surf, (165, 45, 115, 48), (cr + 6, cr + 6), cr)
            surface.blit(cage_surf, (cx - cr - 6, cy - cr - 6))

            pygame.draw.circle(surface, SOUL_CRIMSON, (cx, cy), cr, 3)
            pygame.draw.circle(surface, SOUL_VIOLET, (cx, cy), cr - 6, 1)

            # เสาวิญญาณ 8 ต้นหมุนรอบขอบกรง
            for k in range(8):
                a = self.anim_time * 2.5 + k * (math.pi / 4.0)
                px = cx + int(math.cos(a) * cr)
                py = cy + int(math.sin(a) * cr)
                pygame.draw.circle(surface, WHITE, (px, py), 4)
                pygame.draw.circle(surface, SOUL_CRIMSON, (px, py), 6, 1)

        # 2. เส้นเงาพุ่งตัดผ่าน (Skill 2 - X)
        for tr in self.dash_trails:
            ratio = max(0.0, tr["timer"] / max(0.01, tr["max_t"]))
            w_line = max(2, int(14 * ratio))
            pygame.draw.line(surface, SOUL_VIOLET, (tr["sx"], tr["sy"]), (tr["ex"], tr["ey"]), w_line)
            pygame.draw.line(surface, WHITE, (tr["sx"], tr["sy"]), (tr["ex"], tr["ey"]), max(1, int(4 * ratio)))

        # 3. โซ่วิญญาณเกี่ยวรวบรูปกรวย (Skill 3 - C)
        for hk in self.hook_fx:
            ratio = max(0.0, hk["timer"] / max(0.01, hk["max_t"]))
            cx, cy = int(hk["x"]), int(hk["y"])
            r = int(hk["r"] * (0.35 + 0.65 * ratio))
            half_rad = math.radians(hk["cone"] / 2.0)
            a_start = hk["ang"] - half_rad
            a_end = hk["ang"] + half_rad

            p_left = (cx + math.cos(a_start) * r, cy + math.sin(a_start) * r)
            p_right = (cx + math.cos(a_end) * r, cy + math.sin(a_end) * r)
            p_mid = (cx + math.cos(hk["ang"]) * r, cy + math.sin(hk["ang"]) * r)
            pygame.draw.line(surface, PURPLE, (cx, cy), p_left, max(2, int(4 * ratio)))
            pygame.draw.line(surface, WHITE, (cx, cy), p_mid, max(2, int(5 * ratio)))
            pygame.draw.line(surface, PURPLE, (cx, cy), p_right, max(2, int(4 * ratio)))
            rect = pygame.Rect(cx - r, cy - r, r * 2, r * 2)
            pygame.draw.arc(surface, SOUL_CRIMSON, rect, -a_end, -a_start, max(2, int(5 * ratio)))

        # 4. คลื่นเคียวจันทร์เสี้ยวตอนฟาดโจมตีปกติ
        for sl in self.slash_fx:
            ratio = max(0.0, sl["timer"] / max(0.01, sl["max_t"]))
            cx, cy = int(sl["x"]), int(sl["y"])
            r = int(sl["r"])
            half_rad = math.radians(sl["cone"] / 2.0)
            a_start = sl["ang"] - half_rad
            a_end = sl["ang"] + half_rad
            main_c = SOUL_CRIMSON if sl["empowered"] else SOUL_VIOLET

            rect = pygame.Rect(cx - r, cy - r, r * 2, r * 2)
            pygame.draw.arc(surface, main_c, rect, -a_end, -a_start, max(2, int(8 * ratio)))
            rect_in = pygame.Rect(cx - int(r * 0.82), cy - int(r * 0.82), int(r * 1.64), int(r * 1.64))
            pygame.draw.arc(surface, WHITE, rect_in, -a_end + 0.08, -a_start - 0.08, max(1, int(3 * ratio)))

        # 5. สะเก็ดวิญญาณ
        for sp in self.sparks:
            ratio = max(0.0, sp["timer"] / max(0.01, sp["max_t"]))
            pygame.draw.circle(surface, sp["col"], (int(sp["x"]), int(sp["y"])), max(1, int(sp["r"] * ratio)))

    def _draw_great_scythe(self, surface):
        swing_off = 0.0
        if self.scythe_swing_timer > 0:
            prog = 1.0 - (self.scythe_swing_timer / 0.22)
            swing_off = (-0.95 + prog * 1.9) * self.scythe_swing_dir
        else:
            swing_off = 0.45

        ang = self.facing_angle + swing_off
        cos_a, sin_a = math.cos(ang), math.sin(ang)
        perp = ang + math.pi / 2.0
        cp, sp = math.cos(perp), math.sin(perp)

        # ด้ามเคียวยาวสีดำทอง
        h_start = (self.x - cos_a * 12, self.y - sin_a * 12)
        h_end = (self.x + cos_a * 44, self.y + sin_a * 44)
        pygame.draw.line(surface, (45, 42, 55), h_start, h_end, 4)
        pygame.draw.line(surface, SOUL_VIOLET, h_start, h_end, 1)

        # ใบเคียวโค้งจันทร์เสี้ยวเรืองแสง
        blade_col = SOUL_CRIMSON if (self.s1_buff_timer > 0 or self.passive_buff_timer > 0) else CYAN
        tip1 = (h_end[0] + cp * 24 - cos_a * 10, h_end[1] + sp * 24 - sin_a * 10)
        mid_b = (h_end[0] + cp * 12 + cos_a * 8, h_end[1] + sp * 12 + sin_a * 8)
        back_b = (h_end[0] - cp * 8 - cos_a * 4, h_end[1] - sp * 8 - sin_a * 4)
        pygame.draw.polygon(surface, blade_col, [h_end, mid_b, tip1, back_b])
        pygame.draw.lines(surface, WHITE, False, [back_b, h_end, mid_b, tip1], 2)

    def draw(self, surface, mouse_pos):
        # วงระยะโจมตีปกติ 4 ช่อง
        pygame.draw.circle(surface, (58, 48, 68), (int(self.x), int(self.y)), int(self.aa_range), 1)
        if self.locked_target is not None:
            pygame.draw.circle(surface, SOUL_CRIMSON, (int(self.locked_target.x), int(self.locked_target.y)),
                               self.locked_target.radius + 5, 1)

        self._draw_reaper_effects(surface)

        # ออร่าเมื่อเปิดสกิล 1 (+60% DMG) หรือ Passive (+ASPD)
        if self.s1_buff_timer > 0 or self.passive_buff_timer > 0:
            r_aura = self.radius + 8
            rect_a = pygame.Rect(int(self.x - r_aura), int(self.y - r_aura), r_aura * 2, r_aura * 2)
            sp_a = self.anim_time * 9.0
            col_a = SOUL_CRIMSON if self.s1_buff_timer > 0 else CYAN
            pygame.draw.arc(surface, col_a, rect_a, sp_a, sp_a + 2.4, 3)
            pygame.draw.arc(surface, WHITE, rect_a, sp_a + math.pi, sp_a + math.pi + 2.4, 2)

        atk_prog = 1.0 - (self.scythe_swing_timer / 0.22) if self.scythe_swing_timer > 0 else 0.0
        pose = "dash" if len(self.dash_trails) > 0 else ("ult" if len(self.cages) > 0 else None)
        draw_chibi_hero_model(
            surface, self, "REAPER", self.facing_angle,
            is_moving=getattr(self, "_is_moving", False),
            attack_prog=atk_prog, skill_pose=pose
        )

        # แสดงจุด Stack Passive (5 ขั้น) หรือสถานะตีเร็วบนหัว
        if self.passive_buff_timer > 0:
            p_txt = font_sm.render(f"FRENZY ASPD ({self.passive_buff_timer:.1f}s)", True, CYAN)
            surface.blit(p_txt, (self.x - p_txt.get_width() // 2, self.y - 44))
        else:
            for i in range(5):
                dot_col = SOUL_CRIMSON if i < self.hit_count else GRAY
                pygame.draw.circle(surface, dot_col, (int(self.x - 16 + i * 8), int(self.y - self.radius - 12)), 3)
