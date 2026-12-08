# ================= bomber.py (ส่วนที่ 1 / 5) =================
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


class BombProjectile:
    """ลูกระเบิดลอยโค้งกลางอากาศพร้อมสายชนวนติดไฟ"""
    def __init__(self, sx, sy, tx, ty, flight_time, direct_dmg, aoe_dmg, aoe_radius,
                 color=ORANGE, stun=0.0, knockup=0.0, slow=0.0, is_true=False, is_passive=False):
        self.sx = float(sx)
        self.sy = float(sy)
        self.x = float(sx)
        self.y = float(sy)
        self.tx = float(tx)
        self.ty = float(ty)
        self.flight_time = max(0.08, float(flight_time))
        self.elapsed = 0.0
        self.arc_height = 48.0 if not is_passive else 68.0
        self.direct_dmg = float(direct_dmg)
        self.aoe_dmg = float(aoe_dmg)
        self.aoe_radius = float(aoe_radius)
        self.color = color
        self.stun = float(stun)
        self.knockup = float(knockup)
        self.slow = float(slow)
        self.is_true = bool(is_true)
        self.is_passive = bool(is_passive)
        self.done = False
        self.spin = random.uniform(0, math.pi * 2)
        self.trail = []

    def update(self, dt, enemies, damage_texts, owner):
        self.elapsed += dt
        self.spin += dt * 12.0
        t = min(1.0, self.elapsed / self.flight_time)

        cur_x = self.sx + (self.tx - self.sx) * t
        arc_offset = math.sin(t * math.pi) * self.arc_height
        cur_y = self.sy + (self.ty - self.sy) * t - arc_offset

        self.x, self.y = cur_x, cur_y
        self.trail.append((self.x, self.y))
        if len(self.trail) > 7:
            self.trail.pop(0)

        if t >= 1.0:
            self.done = True
            self._detonate(enemies, damage_texts, owner)

    def _detonate(self, enemies, damage_texts, owner):
        owner.spawn_explosion_fx(self.tx, self.ty, self.aoe_radius, self.color, heavy=self.is_passive or self.is_true)

        # หาเป้าหมายที่อยู่ตรงจุดตกใกล้ที่สุดเพื่อรับดาเมจปะทะตรง (ถ้ามี)
        direct_target = None
        if self.direct_dmg > 0 and enemies:
            best_d = 46.0
            for e in enemies:
                d = math.hypot(e.x - self.tx, e.y - self.ty)
                if d <= best_d + e.radius:
                    best_d = d
                    direct_target = e

        for e in enemies:
            dist = math.hypot(e.x - self.tx, e.y - self.ty)
            if dist <= self.aoe_radius + e.radius:
                total_hit = self.aoe_dmg + (self.direct_dmg if e is direct_target else 0.0)
                if total_hit > 0:
                    if self.is_true:
                        e.hp -= total_hit
                        if isinstance(damage_texts, list):
                            from main import DamageText
                            damage_texts.append(DamageText(e.x, e.y - e.radius, total_hit, color=WHITE, is_crit=True))
                    else:
                        e.take_damage(total_hit, damage_texts, self.color, is_crit=(e is direct_target or self.is_passive))

                if self.stun > 0:
                    e.apply_stun(self.stun)
                if self.knockup > 0:
                    if hasattr(e, "apply_knockup"):
                        e.apply_knockup(self.knockup)
                    else:
                        e.apply_stun(self.knockup)
                    e.apply_knockback(self.tx, self.ty, 22.0)
                if self.slow > 0:
                    e.apply_slow(self.slow)

    def draw(self, surface):
        # เงาบนพื้นด้านล่างลูกระเบิด
        t = min(1.0, self.elapsed / self.flight_time)
        gx = int(self.sx + (self.tx - self.sx) * t)
        gy = int(self.sy + (self.ty - self.sy) * t)
        pygame.draw.ellipse(surface, (15, 15, 20), (gx - 10, gy - 5, 20, 10))

        # หางควันและประกายไฟ
        if len(self.trail) > 1:
            for i in range(len(self.trail) - 1):
                ratio = (i + 1) / len(self.trail)
                pygame.draw.line(surface, self.color, self.trail[i], self.trail[i + 1], max(1, int(5 * ratio)))

        ix, iy = int(self.x), int(self.y)
        r = 10 if self.is_passive else 8
        pygame.draw.circle(surface, (32, 34, 42), (ix, iy), r)
        pygame.draw.circle(surface, self.color, (ix, iy), r, 2)

        # สายชนวนระเบิดติดไฟกระพริบ
        fx = ix + int(math.cos(self.spin) * (r + 5))
        fy = iy + int(math.sin(self.spin) * (r + 5))
        pygame.draw.line(surface, (210, 180, 120), (ix, iy), (fx, fy), 2)
        pygame.draw.circle(surface, YELLOW, (fx, fy), 4)
        pygame.draw.circle(surface, WHITE, (fx, fy), 2)
# ================= bomber.py (ส่วนที่ 2 / 5) =================
class Bomber:
    def __init__(self, x, y, dmg_bonus_pct=0.0, hp_bonus_pct=0.0):
        self.x = float(x)
        self.y = float(y)
        self.radius = 20
        self.lv = 1
        self.tree_dmg_bonus = dmg_bonus_pct

        self.max_hp = 820.0 * (1.0 + hp_bonus_pct)
        self.hp = self.max_hp
        self.max_ep = 260.0
        self.ep = 260.0
        self.base_speed = 215.0
        self.speed = self.base_speed

        # โจมตีปกติ (Auto-Target)
        self.aa_range = 6.0 * SCALE
        self.aa_cd = 0.0
        self.aa_base_interval = 0.85
        self.locked_target = None
        self.hit_count = 0
        self.passive_ready = False

        # คูลดาวน์และค่า EP สกิลทั้ง 4 ท่า
        self.s1_cd = 0.0
        self.s1_ep = 5
        self.mines = []  # กับระเบิดบนพื้น

        self.s2_cd = 0.0
        self.s2_ep = 25

        self.s3_cd = 0.0
        self.s3_ep = 30
        self.s3_buff_timer = 0.0
        self.shield_hp = 0.0

        self.s4_cd = 0.0
        self.s4_ep = 40
        self.s4_zones = []  # อาณาเขตปูพรมระเบิด Ultimate

        # สถานะควบคุมและแอนิเมชัน
        self.invuln_timer = 0.0
        self.stun_timer = 0.0
        self.slow_timer = 0.0
        self.anim_time = 0.0
        self.facing_angle = 0.0
        self.throw_anim_timer = 0.0
        self.last_mouse_pos = (x + 100, y)

        self.projectiles = []
        self.explosions = []
        self.sparks = []

    def get_damage_multiplier(self):
        # บัฟสกิล 3 (C) เพิ่มความเสียหายขึ้นอีก +50%
        s3_mult = 1.50 if self.s3_buff_timer > 0 else 1.0
        return (1.0 + self.tree_dmg_bonus) * s3_mult

    def is_cc_immune(self):
        # สกิล 3 (C) มอบสถานะ IronBody นาน 5 วินาที
        return self.s3_buff_timer > 0

    def apply_stun(self, duration, damage_texts=None):
        if self.is_cc_immune():
            return
        self.stun_timer = max(self.stun_timer, float(duration))

    def apply_slow(self, duration):
        if self.is_cc_immune():
            return
        self.slow_timer = max(self.slow_timer, float(duration))

    def take_damage(self, amount):
        if self.invuln_timer > 0:
            return
        dmg = float(amount)
        if self.shield_hp > 0:
            absorbed = min(self.shield_hp, dmg)
            self.shield_hp -= absorbed
            dmg -= absorbed
        if dmg > 0:
            self.hp = max(0.0, self.hp - dmg)
            self.invuln_timer = 0.45

    def spawn_explosion_fx(self, x, y, radius, col=ORANGE, heavy=False):
        self.explosions.append({
            "x": float(x), "y": float(y),
            "max_r": float(radius),
            "timer": 0.42 if heavy else 0.32,
            "max_t": 0.42 if heavy else 0.32,
            "col": col,
            "heavy": heavy,
        })
        cnt = 18 if heavy else 11
        for _ in range(cnt):
            ang = random.uniform(0, math.pi * 2)
            spd = random.uniform(80, 260 if heavy else 190)
            self.sparks.append({
                "x": float(x), "y": float(y),
                "vx": math.cos(ang) * spd,
                "vy": math.sin(ang) * spd,
                "r": random.randint(3, 6 if heavy else 4),
                "timer": random.uniform(0.22, 0.45),
                "max_t": 0.45,
                "col": random.choice([col, YELLOW, WHITE, RED]),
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

    def _clamp_target(self, target_pos, max_tiles):
        tx, ty = target_pos
        max_px = max_tiles * SCALE
        dx, dy = tx - self.x, ty - self.y
        d = math.hypot(dx, dy)
        if d > max_px and d > 0.001:
            return (self.x + (dx / d) * max_px, self.y + (dy / d) * max_px)
        return (float(tx), float(ty))
# ================= bomber.py (ส่วนที่ 3 / 5) =================
    def update(self, dt, keys, mouse_pos, enemies, damage_texts):
        self.anim_time += dt
        self.last_mouse_pos = mouse_pos
        self.ep = min(self.max_ep, self.ep + 2.5 * dt)

        for attr in ("invuln_timer", "aa_cd", "s1_cd", "s2_cd", "s3_cd", "s4_cd",
                     "s3_buff_timer", "throw_anim_timer", "stun_timer", "slow_timer"):
            val = getattr(self, attr, 0.0)
            if val > 0:
                setattr(self, attr, max(0.0, val - dt))

        if self.s3_buff_timer <= 0:
            self.shield_hp = 0.0

        self.locked_target = self._find_nearest_enemy(enemies, self.aa_range)

        if self.locked_target is not None:
            self.facing_angle = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
        else:
            mx, my = mouse_pos
            self.facing_angle = math.atan2(my - self.y, mx - self.x)

        # การเคลื่อนที่ (ถ้าไม่ติด Stun)
        if self.stun_timer <= 0:
            spd = self.speed * (0.5 if self.slow_timer > 0 else 1.0)
            move_x = (1 if keys[pygame.K_d] else 0) - (1 if keys[pygame.K_a] else 0)
            move_y = (1 if keys[pygame.K_s] else 0) - (1 if keys[pygame.K_w] else 0)
            self._is_moving = (move_x != 0 or move_y != 0)
            if self._is_moving:
                length = math.hypot(move_x, move_y)
                self.x = max(self.radius, min(WIDTH - self.radius, self.x + (move_x / length) * spd * dt))
                self.y = max(self.radius, min(HEIGHT - self.radius, self.y + (move_y / length) * spd * dt))

        # โจมตีปกติอัตโนมัติเมื่อกด Spacebar หรือแตะปุ่มบนมือถือ
        if keys[pygame.K_SPACE] and self.stun_timer <= 0:
            self.basic_attack(damage_texts, enemies)

        # อัปเดตลูกระเบิดกลางอากาศ
        for p in self.projectiles[:]:
            p.update(dt, enemies, damage_texts, self)
            if p.done:
                self.projectiles.remove(p)

        # อัปเดตกับระเบิดสกิล 1 (Z) บนพื้น
        for m in self.mines[:]:
            m["life"] -= dt
            m["arm_delay"] = max(0.0, m["arm_delay"] - dt)
            triggered = False
            if m["arm_delay"] <= 0:
                for e in enemies:
                    if math.hypot(e.x - m["x"], e.y - m["y"]) <= m["trigger_r"] + e.radius:
                        triggered = True
                        break
            if triggered:
                aoe_r = 2.6 * SCALE
                dmg = 250.0 * self.get_damage_multiplier()
                self.spawn_explosion_fx(m["x"], m["y"], aoe_r, YELLOW, heavy=True)
                for e in enemies:
                    if math.hypot(e.x - m["x"], e.y - m["y"]) <= aoe_r + e.radius:
                        e.take_damage(dmg, damage_texts, YELLOW, is_crit=True)
                        e.apply_stun(1.5)
                self.mines.remove(m)
            elif m["life"] <= 0:
                self.mines.remove(m)

        # อัปเดตอาณาเขตทิ้งระเบิดรัวๆ สกิล 4 (V - Ultimate) นาน 5 วินาที ทุก 0.5 วินาที
        for z in self.s4_zones[:]:
            z["timer"] -= dt
            z["tick"] -= dt
            if z["tick"] <= 0:
                z["tick"] += 0.5
                aoe_r = z["radius"]
                tick_dmg = (280.0 + self.lv * 60.0) * self.get_damage_multiplier()

                # สุ่มลูกระเบิดย่อยตกลงในวงเพื่อความสวยงาม
                for _ in range(3):
                    ang_r = random.uniform(0, math.pi * 2)
                    dist_r = random.uniform(0, aoe_r * 0.78)
                    bx = z["x"] + math.cos(ang_r) * dist_r
                    by = z["y"] + math.sin(ang_r) * dist_r
                    self.spawn_explosion_fx(bx, by, aoe_r * 0.42, ORANGE, heavy=False)

                for e in enemies:
                    if math.hypot(e.x - z["x"], e.y - z["y"]) <= aoe_r + e.radius:
                        e.take_damage(tick_dmg, damage_texts, ORANGE, is_crit=True)
                        e.apply_slow(1.2)
            if z["timer"] <= 0:
                self.s4_zones.remove(z)

        # อัปเดตคลื่นระเบิดและสะเก็ดไฟ
        for eff in self.explosions[:]:
            eff["timer"] -= dt
            if eff["timer"] <= 0:
                self.explosions.remove(eff)

        for sp in self.sparks[:]:
            sp["x"] += sp["vx"] * dt
            sp["y"] += sp["vy"] * dt
            sp["vx"] *= 0.92
            sp["vy"] *= 0.92
            sp["timer"] -= dt
            if sp["timer"] <= 0:
                self.sparks.remove(sp)
# ================= bomber.py (ส่วนที่ 4 / 5) =================
    def basic_attack(self, damage_texts, enemies=None):
        """โจมตีปกติ Auto-Target โยนระเบิดใส่ศัตรูใกล้สุด + Passive นัดที่ 4"""
        if self.aa_cd > 0 or self.locked_target is None:
            return

        self.aa_cd = self.aa_base_interval
        self.throw_anim_timer = 0.22
        tx, ty = self.locked_target.x, self.locked_target.y
        self.facing_angle = math.atan2(ty - self.y, tx - self.x)

        if self.passive_ready:
            # Passive: โจมตีครบ 3 ครั้ง นัดที่ 4 สร้างดาเมจ 220 + (Lv * 60) แบบ AoE + Knockup 0.75 วิ
            self.passive_ready = False
            self.hit_count = 0
            p_dmg = (220.0 + self.lv * 60.0) * self.get_damage_multiplier()
            self.projectiles.append(
                BombProjectile(
                    self.x, self.y, tx, ty, flight_time=0.26,
                    direct_dmg=0.0, aoe_dmg=p_dmg, aoe_radius=2.5 * SCALE,
                    color=RED, knockup=0.75, is_passive=True
                )
            )
        else:
            # โจมตีปกติ: ดาเมจ 180 + (Lv * 50) และระเบิดวงกว้าง 20% ของดาเมจปกติ
            base_dmg = (180.0 + self.lv * 50.0) * self.get_damage_multiplier()
            splash_dmg = base_dmg * 0.20
            self.projectiles.append(
                BombProjectile(
                    self.x, self.y, tx, ty, flight_time=0.24,
                    direct_dmg=base_dmg, aoe_dmg=splash_dmg, aoe_radius=1.8 * SCALE,
                    color=ORANGE
                )
            )
            self.hit_count += 1
            if self.hit_count >= 3:
                self.hit_count = 0
                self.passive_ready = True

    def cast_skill_1(self, target_pos=None):
        """สกิล 1 (Z - เล็งจุดวาง): วางกับระเบิด เหยียบแล้วระเบิด 250 + Stun 1.5 วิ (CD 6 วิ / 5 EP)"""
        if self.s1_cd > 0 or self.ep < self.s1_ep:
            return False
        self.ep -= self.s1_ep
        self.s1_cd = 6.0
        self.throw_anim_timer = 0.22

        pos = target_pos or self.last_mouse_pos
        mx, my = self._clamp_target(pos, 6.0)
        self.facing_angle = math.atan2(my - self.y, mx - self.x)

        if len(self.mines) >= 5:
            self.mines.pop(0)
        self.mines.append({
            "x": mx, "y": my,
            "trigger_r": 1.15 * SCALE,
            "life": 18.0,
            "arm_delay": 0.35,
        })
        return True

    def cast_skill_2(self, target_pos=None):
        """สกิล 2 (X - เล็งจุดปา): ปาระเบิด AoE True Damage 280 + Stun วงกว้าง (CD 8 วิ / 25 EP)"""
        if self.s2_cd > 0 or self.ep < self.s2_ep:
            return False
        self.ep -= self.s2_ep
        self.s2_cd = 8.0
        self.throw_anim_timer = 0.25

        pos = target_pos or self.last_mouse_pos
        tx, ty = self._clamp_target(pos, 8.5)
        self.facing_angle = math.atan2(ty - self.y, tx - self.x)

        self.projectiles.append(
            BombProjectile(
                self.x, self.y, tx, ty, flight_time=0.28,
                direct_dmg=0.0, aoe_dmg=280.0, aoe_radius=2.8 * SCALE,
                color=CYAN, stun=1.25, is_true=True
            )
        )
        return True

    def cast_skill_3(self, target_pos=None):
        """สกิล 3 (C): บัฟดาเมจ +50% + โล่ป้องกัน + IronBody นาน 5 วิ (CD 12 วิ / 30 EP)"""
        if self.s3_cd > 0 or self.ep < self.s3_ep:
            return False
        self.ep -= self.s3_ep
        self.s3_cd = 12.0
        self.s3_buff_timer = 5.0
        self.shield_hp = 260.0 + self.lv * 30.0
        if target_pos:
            tx, ty = target_pos
            self.facing_angle = math.atan2(ty - self.y, tx - self.x)
        self.spawn_explosion_fx(self.x, self.y, 2.2 * SCALE, YELLOW, heavy=False)
        return True


    def cast_skill_4(self, target_pos=None):
        """สกิล 4 (V - Ultimate เล็งพื้นที่): ทิ้งระเบิดรัวๆ 5 วิ ดาเมจ 280+Lv*60 ทุก 0.5 วิ + Slow (CD 18 วิ / 40 EP)"""
        if self.s4_cd > 0 or self.ep < self.s4_ep:
            return False
        self.ep -= self.s4_ep
        self.s4_cd = 18.0
        self.throw_anim_timer = 0.30

        pos = target_pos or self.last_mouse_pos
        tx, ty = self._clamp_target(pos, 9.0)
        self.facing_angle = math.atan2(ty - self.y, tx - self.x)

        self.s4_zones.append({
            "x": tx, "y": ty,
            "radius": 3.4 * SCALE,
            "timer": 5.0,
            "tick": 0.0,
        })
        return True
# ================= bomber.py (ส่วนที่ 5 / 5) =================
    def _draw_mines_and_zones(self, surface):
        # วาดกับระเบิดสกิล 1 (Z)
        for m in self.mines:
            mx, my = int(m["x"]), int(m["y"])
            trig_r = int(m["trigger_r"])
            blink = (int(self.anim_time * 8) % 2 == 0)
            pygame.draw.circle(surface, (90, 75, 30), (mx, my), trig_r, 1)
            pygame.draw.circle(surface, (45, 48, 56), (mx, my), 11)
            pygame.draw.circle(surface, YELLOW if blink else RED, (mx, my), 11, 2)
            pygame.draw.circle(surface, RED if blink else YELLOW, (mx, my), 4)

        # วาดอาณาเขตปูพรมระเบิด Ultimate (V)
        for z in self.s4_zones:
            zx, zy = int(z["x"]), int(z["y"])
            zr = int(z["radius"])
            pulse_r = int(zr * (0.25 + 0.75 * ((self.anim_time * 2.0) % 1.0)))
            pygame.draw.circle(surface, (235, 95, 35), (zx, zy), zr, 3)
            pygame.draw.circle(surface, YELLOW, (zx, zy), pulse_r, 2)
            # เส้นกากบาทเล็งเป้าทิ้งระเบิด
            pygame.draw.line(surface, RED, (zx - zr, zy), (zx + zr, zy), 1)
            pygame.draw.line(surface, RED, (zx, zy - zr), (zx, zy + zr), 1)

    def _draw_explosions_and_sparks(self, surface):
        for eff in self.explosions:
            ratio = max(0.0, eff["timer"] / max(0.01, eff["max_t"]))
            prog = 1.0 - ratio
            cx, cy = int(eff["x"]), int(eff["y"])
            cur_r = max(6, int(eff["max_r"] * (0.35 + 0.75 * prog)))
            col = eff["col"]

            pygame.draw.circle(surface, col, (cx, cy), cur_r, max(2, int(7 * ratio)))
            if eff["heavy"]:
                pygame.draw.circle(surface, YELLOW, (cx, cy), int(cur_r * 0.72), max(1, int(4 * ratio)))
            if ratio > 0.45:
                core_r = int(eff["max_r"] * 0.45 * ratio)
                pygame.draw.circle(surface, WHITE, (cx, cy), max(2, core_r))

        for sp in self.sparks:
            ratio = max(0.0, sp["timer"] / max(0.01, sp["max_t"]))
            pygame.draw.circle(surface, sp["col"], (int(sp["x"]), int(sp["y"])), max(1, int(sp["r"] * ratio)))

    def _draw_bomber_gear(self, surface):
        ang = self.facing_angle
        cos_a, sin_a = math.cos(ang), math.sin(ang)
        perp = ang + math.pi / 2.0
        cp, sp = math.cos(perp), math.sin(perp)

        # ถังดินปืนสะพายด้านหลัง
        bx = self.x - cos_a * (self.radius - 2)
        by = self.y - sin_a * (self.radius - 2)
        pygame.draw.circle(surface, (145, 70, 30), (int(bx), int(by)), 11)
        pygame.draw.circle(surface, ORANGE, (int(bx), int(by)), 11, 2)

        # ลูกระเบิดในมือขวาพร้อมสายชนวนติดไฟ
        hand_off = 12 if self.throw_anim_timer > 0 else 4
        hx = int(self.x + cos_a * (self.radius + hand_off) + cp * 10)
        hy = int(self.y + sin_a * (self.radius + hand_off) + sp * 10)
        b_col = RED if self.passive_ready else ORANGE
        pygame.draw.circle(surface, (30, 32, 38), (hx, hy), 7)
        pygame.draw.circle(surface, b_col, (hx, hy), 7, 2)
        pygame.draw.circle(surface, YELLOW, (hx + int(cos_a * 6), hy + int(sin_a * 6)), 3)

    def draw(self, surface, mouse_pos):
        # วงระยะโจมตีปกติ Auto-Target
        pygame.draw.circle(surface, (65, 58, 48), (int(self.x), int(self.y)), int(self.aa_range), 1)
        if self.locked_target is not None:
            pygame.draw.circle(surface, ORANGE, (int(self.locked_target.x), int(self.locked_target.y)),
                               self.locked_target.radius + 5, 1)

        self._draw_mines_and_zones(surface)
        self._draw_explosions_and_sparks(surface)

        for p in self.projectiles:
            p.draw(surface)

        # เอฟเฟกต์เกราะ & IronBody เมื่อเปิดใช้สกิล 3 (C)
        if self.s3_buff_timer > 0:
            spin = self.anim_time * 7.0
            r_buff = self.radius + 9
            rect = pygame.Rect(int(self.x - r_buff), int(self.y - r_buff), r_buff * 2, r_buff * 2)
            pygame.draw.arc(surface, YELLOW, rect, spin, spin + 2.3, 4)
            pygame.draw.arc(surface, RED, rect, spin + math.pi, spin + math.pi + 2.3, 4)

        atk_prog = 1.0 - (self.throw_anim_timer / 0.25) if self.throw_anim_timer > 0 else 0.0
        pose = "ult" if len(self.s4_zones) > 0 else ("spin" if self.s3_buff_timer > 0 else None)
        draw_chibi_hero_model(
            surface, self, "BOMBER", self.facing_angle,
            is_moving=getattr(self, "_is_moving", False),
            attack_prog=atk_prog, skill_pose=pose
        )


        # แถบแสดง Stack Passive 3 นัดบนหัว
        if self.passive_ready:
            p_txt = font_sm.render("MEGA BOMB READY!", True, YELLOW)
            surface.blit(p_txt, (self.x - p_txt.get_width() // 2, self.y - 44))
        else:
            for i in range(3):
                dot_col = ORANGE if i < self.hit_count else GRAY
                pygame.draw.circle(surface, dot_col, (int(self.x - 10 + i * 10), int(self.y - self.radius - 12)), 4)
