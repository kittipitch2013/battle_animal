# ================= sniper.py (ส่วนที่ 1 / 5) =================
import pygame
import math
import random
from settings import *
from hero_model_system import draw_chibi_hero_model


class SniperBullet:
    def __init__(self, x, y, angle, damage, max_range=5.5, speed=950, radius=6,
                 color=RED, mode=1, bonus_magic=0.0, stun=0.0, lifesteal=0.0, owner=None,
                 is_true_dmg=False, is_crit=False, piercing=False):
        self.x = x
        self.y = y
        self.angle = angle
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.damage = damage
        self.radius = radius
        self.color = color
        self.mode = mode
        self.bonus_magic = bonus_magic
        self.stun = stun
        self.lifesteal = lifesteal
        self.owner = owner
        self.is_true_dmg = is_true_dmg
        self.is_crit = is_crit
        self.piercing = piercing
        self.hit_enemies = set()
        self.life = (max_range * SCALE) / speed
        self.trail = []

    def update(self, dt, enemies, damage_texts, explosions):
        self.trail.append((self.x, self.y))
        if len(self.trail) > (9 if self.piercing else 6):
            self.trail.pop(0)

        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt

        for e in enemies:
            if e in self.hit_enemies:
                continue
            if math.hypot(e.x - self.x, e.y - self.y) <= self.radius + e.radius:
                self.hit_enemies.add(e)
                if self.is_true_dmg:
                    e.take_damage(self.damage, damage_texts, WHITE, is_crit=True)
                    explosions.append({"x": self.x, "y": self.y, "r": 36, "timer": 0.22, "max_t": 0.22, "color": CYAN})
                elif self.mode == 1:
                    e.take_damage(self.damage, damage_texts, RED, is_crit=self.is_crit)
                    exp_radius = 75
                    exp_dmg = self.damage * 0.25
                    explosions.append({"x": self.x, "y": self.y, "r": exp_radius, "timer": 0.3, "max_t": 0.3, "color": RED})
                    for target in enemies:
                        if math.hypot(target.x - self.x, target.y - self.y) <= exp_radius + target.radius:
                            target.take_damage(exp_dmg, damage_texts, ORANGE)
                elif self.mode == 2:
                    e.take_damage(self.damage, damage_texts, CYAN, is_crit=self.is_crit)
                    explosions.append({"x": self.x, "y": self.y, "r": 42, "timer": 0.24, "max_t": 0.24, "color": CYAN})
                    if self.stun > 0:
                        e.apply_stun(self.stun)
                elif self.mode == 3:
                    e.take_damage(self.damage, damage_texts, YELLOW, is_crit=self.is_crit)
                    explosions.append({"x": self.x, "y": self.y, "r": 45, "timer": 0.24, "max_t": 0.24, "color": PURPLE})
                    if self.bonus_magic > 0:
                        e.take_damage(self.bonus_magic, damage_texts, PURPLE)

                if self.lifesteal > 0 and self.owner is not None:
                    heal_amt = self.damage * self.lifesteal
                    self.owner.hp = min(self.owner.max_hp, self.owner.hp + heal_amt)
                    damage_texts.append(DamageText(self.owner.x, self.owner.y - 15, heal_amt, GREEN))

                if self.owner is not None and hasattr(self.owner, "spawn_sparks"):
                    self.owner.spawn_sparks(self.x, self.y, count=8, col=self.color)

                if not self.piercing:
                    self.life = 0
                    break

    def draw(self, surface):
        # หางแสงกระสุนความเร็วสูง
        if len(self.trail) > 1:
            for i in range(len(self.trail) - 1):
                ratio = (i + 1) / len(self.trail)
                thick = max(1, int((self.radius * (1.5 if self.piercing else 1.0)) * ratio))
                pygame.draw.line(surface, self.color, self.trail[i], self.trail[i + 1], thick)

        cx, cy = int(self.x), int(self.y)
        cos_a, sin_a = math.cos(self.angle), math.sin(self.angle)
        tail = (cx - cos_a * 16, cy - sin_a * 16)
        tip = (cx + cos_a * 10, cy + sin_a * 10)
        pygame.draw.line(surface, self.color, tail, tip, 5 if self.piercing else 4)
        pygame.draw.line(surface, WHITE, (cx - cos_a * 8, cy - sin_a * 8), tip, 2)
# ================= sniper.py (ส่วนที่ 2 / 5) =================
class Sniper:
    def __init__(self, x, y, dmg_bonus_pct=0.0, hp_bonus_pct=0.0):
        self.x = x
        self.y = y
        self.radius = 20
        self.lv = 1
        self.tree_dmg_bonus = dmg_bonus_pct

        self.max_hp = 780.0 * (1.0 + hp_bonus_pct)
        self.hp = self.max_hp
        self.max_ep = 250.0
        self.ep = 250.0
        self.base_speed = 205

        self.aa_range = 5.5 * SCALE
        self.aa_cd = 0.0
        self.aa_base_interval = 1.25
        self.locked_target = None
        self.invuln_timer = 0.0
        self.cc_immune_timer = 0.0

        self.still_timer = 0.0
        self.is_invisible = False

        self.s1_cd = 0.0
        self.ammo_mode = 1

        self.s2_cd = 0.0
        self.s2_stacks = 3
        self.s2_max_stacks = 3
        self.s2_recharge_timer = 0.0
        self.s2_charging = False
        self.s2_charge_time = 0.0
        self.s2_current_range = 5.0
        self.s2_aim_angle = 0.0

        self.s3_cd = 0.0
        self.s3_aiming = False
        self.s3_emp_shots = 0
        self.s3_dash_timer = 0.0
        self.s3_dash_start = (0, 0)
        self.s3_dash_end = (0, 0)

        self.s4_cd = 0.0
        self.s4_aiming = False

        self.bullets = []
        self.explosions = []

        # ตัวแปรควบคุมแอนิเมชันปืนสไนเปอร์และเอฟเฟกต์
        self.anim_time = 0.0
        self.facing_angle = 0.0
        self.recoil_timer = 0.0
        self.effects = []
        self.sparks = []

    def get_damage_multiplier(self):
        return 1.0 + self.tree_dmg_bonus

    def spawn_sparks(self, x, y, count=8, col=RED, spd_min=60, spd_max=200):
        for _ in range(count):
            a = random.uniform(0, math.pi * 2)
            spd = random.uniform(spd_min, spd_max)
            self.sparks.append({
                "x": x, "y": y,
                "vx": math.cos(a) * spd,
                "vy": math.sin(a) * spd,
                "r": random.randint(2, 4),
                "timer": random.uniform(0.18, 0.38),
                "max_t": 0.38,
                "col": col
            })

    def _break_stealth(self):
        self.still_timer = 0.0
        self.is_invisible = False

    def take_damage(self, amount):
        if self.invuln_timer <= 0:
            self._break_stealth()
            self.hp = max(0, self.hp - amount)
            self.invuln_timer = 0.6

    def is_cc_immune(self):
        return self.cc_immune_timer > 0

    def apply_stun(self, duration, damage_texts=None):
        if self.is_cc_immune():
            if damage_texts is not None:
                damage_texts.append(DamageText(self.x, self.y - 25, "IMMUNE", YELLOW))
            return
        self._break_stealth()
        self.stun_timer = max(getattr(self, "stun_timer", 0.0), duration)
        self.s2_charging = False
        self.s3_aiming = False
        self.s4_aiming = False

    def apply_slow(self, duration):
        if self.is_cc_immune():
            return
        self.slow_timer = max(getattr(self, "slow_timer", 0.0), duration)
# ================= sniper.py (ส่วนที่ 3 / 5) =================
    def update(self, dt, keys, mouse_pos, enemies, damage_texts):
        mx, my = mouse_pos
        self.anim_time += dt
        self.ep = min(self.max_ep, self.ep + 2.0 * dt)

        for attr in ("invuln_timer", "aa_cd", "s1_cd", "s2_cd", "s3_cd", "s4_cd",
                     "s3_dash_timer", "cc_immune_timer", "recoil_timer"):
            val = getattr(self, attr)
            if val > 0:
                setattr(self, attr, max(0.0, val - dt))

        if self.s2_stacks < self.s2_max_stacks:
            self.s2_recharge_timer += dt
            if self.s2_recharge_timer >= 8.0:
                self.s2_recharge_timer = 0.0
                self.s2_stacks += 1

        moved = False
        if not self.s2_charging:
            speed = self.base_speed * (0.5 if getattr(self, "slow_timer", 0.0) > 0 else 1.0)
            move_x = (1 if keys[pygame.K_d] else 0) - (1 if keys[pygame.K_a] else 0)
            move_y = (1 if keys[pygame.K_s] else 0) - (1 if keys[pygame.K_w] else 0)
            if move_x != 0 or move_y != 0:
                moved = True
                length = math.hypot(move_x, move_y)
                self.x = max(self.radius, min(WIDTH - self.radius, self.x + (move_x / length) * speed * dt))
                self.y = max(self.radius, min(HEIGHT - self.radius, self.y + (move_y / length) * speed * dt))
        self._is_moving = moved

        if moved or self.s2_charging:
            self._break_stealth()
        else:
            self.still_timer += dt
            if self.still_timer >= 3.0:
                self.is_invisible = True

        if self.s2_charging:
            self.s2_aim_angle = math.atan2(my - self.y, mx - self.x)
            self.s2_charge_time += dt
            self.s2_current_range = min(20.0, 5.0 + (self.s2_charge_time * 5.0))
            if self.s2_charge_time >= 10.0:
                self.s2_charging = False
                self.s2_charge_time = 0.0
                self.s2_cd = 1.5

        self.locked_target = None
        min_d = self.aa_range
        for e in enemies:
            d = math.hypot(e.x - self.x, e.y - self.y)
            if d <= min_d:
                min_d = d
                self.locked_target = e

        # อัปเดตทิศทางปืนสไนเปอร์
        if self.s2_charging:
            self.facing_angle = self.s2_aim_angle
        elif self.s3_aiming or self.s4_aiming:
            self.facing_angle = math.atan2(my - self.y, mx - self.x)
        elif self.locked_target is not None:
            self.facing_angle = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
        else:
            self.facing_angle = math.atan2(my - self.y, mx - self.x)

        for b in self.bullets[:]:
            b.update(dt, enemies, damage_texts, self.explosions)
            if b.life <= 0:
                self.bullets.remove(b)

        for exp in self.explosions[:]:
            exp["timer"] -= dt
            if exp["timer"] <= 0:
                self.explosions.remove(exp)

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
# ================= sniper.py (ส่วนที่ 4 / 5) =================
    def basic_attack(self, damage_texts, enemies=None):
        if self.aa_cd <= 0 and self.locked_target is not None and not self.s2_charging:
            self._break_stealth()
            self.aa_cd = self.aa_base_interval
            self.recoil_timer = 0.22
            ang = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
            muzzle_x = self.x + math.cos(ang) * 44
            muzzle_y = self.y + math.sin(ang) * 44

            base_dmg = (250 + self.lv * 60) * self.get_damage_multiplier()
            is_emp = False
            if self.s3_emp_shots > 0:
                self.s3_emp_shots -= 1
                base_dmg *= 2.0
                is_emp = True

            if self.ammo_mode == 1:
                dmg = base_dmg * 0.80
                col = RED
                self.bullets.append(
                    SniperBullet(muzzle_x, muzzle_y, ang, dmg, max_range=5.5, color=RED,
                                 mode=1, lifesteal=0.2, owner=self, is_crit=is_emp)
                )
            elif self.ammo_mode == 2:
                dmg = base_dmg * 1.20
                col = CYAN
                self.bullets.append(
                    SniperBullet(muzzle_x, muzzle_y, ang, dmg, max_range=5.5, color=CYAN,
                                 mode=2, stun=1.0, lifesteal=0.2, owner=self, is_crit=is_emp)
                )
            else:
                magic_dmg = base_dmg * 0.40
                col = YELLOW
                self.bullets.append(
                    SniperBullet(muzzle_x, muzzle_y, ang, base_dmg, max_range=5.5, color=YELLOW,
                                 mode=3, bonus_magic=magic_dmg, lifesteal=0.2, owner=self, is_crit=is_emp)
                )

            self.effects.append({"type": "muzzle_flash", "x": muzzle_x, "y": muzzle_y, "ang": ang, "timer": 0.16, "max_t": 0.16, "col": col})
            self.spawn_sparks(muzzle_x, muzzle_y, count=6, col=col, spd_min=50, spd_max=150)

    def cast_skill_1(self):
        self._break_stealth()
        self.ammo_mode = (self.ammo_mode % 3) + 1
        mode_colors = {1: RED, 2: CYAN, 3: YELLOW}
        self.effects.append({"type": "mode_switch", "x": self.x, "y": self.y, "timer": 0.25, "max_t": 0.25, "col": mode_colors[self.ammo_mode]})

    def start_aim_skill_2(self):
        if self.s2_cd <= 0 and self.s2_stacks > 0 and self.ep >= 20 and not self.s2_charging:
            self._break_stealth()
            self.ep -= 20
            self.s2_stacks -= 1
            self.s2_charging = True
            self.s2_charge_time = 0.0
            self.s2_current_range = 5.0

    def release_skill_2(self, mouse_pos):
        if self.s2_charging:
            self.s2_charging = False
            self.s2_cd = 1.5
            self.recoil_timer = 0.35
            mx, my = mouse_pos
            ang = math.atan2(my - self.y, mx - self.x)
            muzzle_x = self.x + math.cos(ang) * 46
            muzzle_y = self.y + math.sin(ang) * 46
            # ใช้ระยะที่ชาร์จได้จริง (สูงสุด 20 ช่อง)
            final_range = max(5.0, min(20.0, self.s2_current_range))
            reach = final_range * SCALE
            end_x = muzzle_x + math.cos(ang) * reach
            end_y = muzzle_y + math.sin(ang) * reach

            dmg = 600.0 * self.get_damage_multiplier()
            self.bullets.append(
                SniperBullet(muzzle_x, muzzle_y, ang, dmg, max_range=final_range,
                             speed=1400, radius=8, color=WHITE, is_true_dmg=True,
                             is_crit=True, piercing=True, owner=self)
            )
            self.effects.append({"type": "rail_beam", "x1": muzzle_x, "y1": muzzle_y, "x2": end_x, "y2": end_y, "timer": 0.32, "max_t": 0.32})
            self.effects.append({"type": "muzzle_flash", "x": muzzle_x, "y": muzzle_y, "ang": ang, "timer": 0.25, "max_t": 0.25, "col": CYAN})
            self.spawn_sparks(muzzle_x, muzzle_y, count=14, col=CYAN, spd_min=80, spd_max=240)

    def start_aim_skill_3(self):
        if self.s3_cd <= 0 and self.ep >= 35:
            self._break_stealth()
            self.s3_aiming = True

    def release_skill_3(self, mouse_pos, enemies):
        if self.s3_aiming:
            self.s3_aiming = False
            if self.s3_cd <= 0 and self.ep >= 35:
                self._break_stealth()
                self.ep -= 35
                self.s3_cd = 8.0
                self.s3_emp_shots = 3
                self.s3_dash_timer = 0.28

                mx, my = mouse_pos
                ang = math.atan2(my - self.y, mx - self.x)
                dist = 4 * SCALE
                sx, sy = self.x, self.y
                ex = max(self.radius, min(WIDTH - self.radius, sx + math.cos(ang) * dist))
                ey = max(self.radius, min(HEIGHT - self.radius, sy + math.sin(ang) * dist))
                self.s3_dash_start = (sx, sy)
                self.s3_dash_end = (ex, ey)
                self.x, self.y = ex, ey
                self.spawn_sparks(ex, ey, count=12, col=GREEN)

                for i in range(11):
                    t = i / 10
                    px = sx + (ex - sx) * t
                    py = sy + (ey - sy) * t
                    for e in enemies:
                        if math.hypot(e.x - px, e.y - py) <= self.radius + e.radius + 15:
                            e.apply_slow(2.5)

    def execute_skill_4(self, target_pos, enemies, damage_texts):
        if self.s4_cd <= 0 and self.ep >= 50:
            self._break_stealth()
            self.ep -= 50
            self.s4_cd = 20.0
            self.s4_aiming = False
            self.recoil_timer = 0.3

            tx, ty = target_pos
            max_r = 10 * SCALE
            dx, dy = tx - self.x, ty - self.y
            dist = math.hypot(dx, dy)
            if dist > max_r:
                tx = self.x + (dx / dist) * max_r
                ty = self.y + (dy / dist) * max_r

            aoe_r = 2 * SCALE
            self.explosions.append({"x": tx, "y": ty, "r": aoe_r, "timer": 0.42, "max_t": 0.42, "color": ORANGE})
            self.effects.append({"type": "cannon_strike", "x": tx, "y": ty, "timer": 0.45, "max_t": 0.45})
            self.spawn_sparks(tx, ty, count=22, col=ORANGE, spd_min=90, spd_max=280)

            dmg = (350 + self.lv * 80) * self.get_damage_multiplier()
            for e in enemies:
                if math.hypot(e.x - tx, e.y - ty) <= aoe_r + e.radius:
                    e.take_damage(dmg, damage_texts, ORANGE, is_crit=True)
                    e.apply_stun(3.5)
# ================= sniper.py (ส่วนที่ 5 / 5) =================
    def _draw_sniper_rifle(self, surface, cur_col):
        ang = self.facing_angle
        cos_a, sin_a = math.cos(ang), math.sin(ang)
        perp = ang + math.pi / 2
        cp, sp = math.cos(perp), math.sin(perp)

        # แรงดีดถอยหลังเมื่อยิง
        recoil_off = math.sin((1.0 - self.recoil_timer / 0.35) * math.pi) * 10 if self.recoil_timer > 0 else 0.0

        stock_p = (self.x - cos_a * (14 + recoil_off) + cp * 6, self.y - sin_a * (14 + recoil_off) + sp * 6)
        body_p = (self.x + cos_a * (20 - recoil_off) + cp * 6, self.y + sin_a * (20 - recoil_off) + sp * 6)
        barrel_tip = (self.x + cos_a * (46 - recoil_off) + cp * 6, self.y + sin_a * (46 - recoil_off) + sp * 6)

        gun_col = (55, 65, 80) if self.is_invisible else (35, 40, 48)
        trim_col = (70, 95, 110) if self.is_invisible else cur_col

        # พานท้ายและตัวปืน
        pygame.draw.line(surface, gun_col, stock_p, body_p, 7)
        # ลำกล้องยาว
        pygame.draw.line(surface, (90, 100, 115), body_p, barrel_tip, 4)
        # ปลอกลดแสงปลายปืน (Muzzle Brake)
        muzzle_start = (barrel_tip[0] - cos_a * 8, barrel_tip[1] - sin_a * 8)  # เพิ่ม [0] และ [1]
        pygame.draw.line(surface, trim_col, muzzle_start, barrel_tip, 6)

        # กล้องเล็ง Sniper Scope ด้านบนตัวปืน
        scope_p1 = (self.x + cos_a * (4 - recoil_off) + cp * 1, self.y + sin_a * (4 - recoil_off) + sp * 1)
        scope_p2 = (self.x + cos_a * (22 - recoil_off) + cp * 1, self.y + sin_a * (22 - recoil_off) + sp * 1)
        pygame.draw.line(surface, (20, 22, 26), scope_p1, scope_p2, 5)
        pygame.draw.circle(surface, trim_col, (int(scope_p2[0]), int(scope_p2[1])), 3)  # เพิ่ม [0] และ [1]

    def _draw_sniper_effects(self, surface):
        if self.s3_dash_timer > 0:
            r_s3 = self.s3_dash_timer / 0.28
            pygame.draw.line(surface, GREEN, self.s3_dash_start, self.s3_dash_end, max(2, int(12 * r_s3)))
            pygame.draw.line(surface, WHITE, self.s3_dash_start, self.s3_dash_end, max(1, int(4 * r_s3)))

        for exp in self.explosions:
            max_t = exp.get("max_t", 0.35)
            ratio = max(0.0, exp["timer"] / max_t)
            cx, cy = int(exp["x"]), int(exp["y"])
            r1 = int(exp["r"] * (1.15 - 0.4 * ratio))
            pygame.draw.circle(surface, exp["color"], (cx, cy), r1, max(2, int(7 * ratio)))
            pygame.draw.circle(surface, WHITE, (cx, cy), int(r1 * 0.65), max(1, int(4 * ratio)))

        for eff in self.effects:
            ratio = max(0.0, eff["timer"] / eff.get("max_t", 0.3))
            etype = eff["type"]

            if etype == "muzzle_flash":
                cx, cy = int(eff["x"]), int(eff["y"])
                ang = eff["ang"]
                for spread in (-0.45, 0.0, 0.45):
                    flen = (26 if spread == 0 else 16) * ratio
                    fx = cx + math.cos(ang + spread) * flen
                    fy = cy + math.sin(ang + spread) * flen
                    pygame.draw.line(surface, eff["col"], (cx, cy), (fx, fy), max(1, int(5 * ratio)))
                pygame.draw.circle(surface, WHITE, (cx, cy), max(2, int(7 * ratio)))

            elif etype == "rail_beam":
                pygame.draw.line(surface, CYAN, (eff["x1"], eff["y1"]), (eff["x2"], eff["y2"]), max(2, int(14 * ratio)))
                pygame.draw.line(surface, WHITE, (eff["x1"], eff["y1"]), (eff["x2"], eff["y2"]), max(1, int(5 * ratio)))

            elif etype == "mode_switch":
                cx, cy = int(eff["x"]), int(eff["y"])
                pygame.draw.circle(surface, eff["col"], (cx, cy), int(38 * (1.2 - 0.5 * ratio)), max(1, int(4 * ratio)))

            elif etype == "cannon_strike":
                cx, cy = int(eff["x"]), int(eff["y"])
                beam_w = max(2, int(24 * ratio))
                pygame.draw.line(surface, ORANGE, (cx, cy - 420), (cx, cy), beam_w)
                pygame.draw.line(surface, WHITE, (cx, cy - 420), (cx, cy), max(1, beam_w // 3))

        for sp in self.sparks:
            ratio = max(0.0, sp["timer"] / sp["max_t"])
            pygame.draw.circle(surface, sp["col"], (int(sp["x"]), int(sp["y"])), max(1, int(sp["r"] * ratio)))

    def draw(self, surface, mouse_pos):
        mx, my = mouse_pos
        mode_colors = {1: RED, 2: CYAN, 3: YELLOW}
        cur_col = mode_colors[self.ammo_mode]

        pygame.draw.circle(surface, (50, 50, 60), (int(self.x), int(self.y)), int(self.aa_range), 1)
        if self.locked_target is not None:
            pygame.draw.circle(surface, cur_col, (int(self.locked_target.x), int(self.locked_target.y)),
                               self.locked_target.radius + 5, 1)

        # เลเซอร์เล็งเป้าสกิล 2 + เป้าเล็ง Crosshair หมุนวน
        if self.s2_charging:
            reach = self.s2_current_range * SCALE
            ex = self.x + math.cos(self.s2_aim_angle) * reach
            ey = self.y + math.sin(self.s2_aim_angle) * reach
            pygame.draw.line(surface, RED, (int(self.x), int(self.y)), (int(ex), int(ey)), 4)
            pygame.draw.line(surface, WHITE, (int(self.x), int(self.y)), (int(ex), int(ey)), 1)
            pygame.draw.circle(surface, RED, (int(ex), int(ey)), 14, 2)
            for k in range(4):
                ca = self.anim_time * 4.0 + k * (math.pi / 2)
                pygame.draw.line(surface, WHITE,
                                 (ex + math.cos(ca) * 8, ey + math.sin(ca) * 8),
                                 (ex + math.cos(ca) * 18, ey + math.sin(ca) * 18), 2)

        if self.s3_aiming:
            ang = math.atan2(my - self.y, mx - self.x)
            ex = self.x + math.cos(ang) * (4 * SCALE)
            ey = self.y + math.sin(ang) * (4 * SCALE)
            pygame.draw.line(surface, GREEN, (int(self.x), int(self.y)), (int(ex), int(ey)), 4)

        if self.s4_aiming:
            max_r = int(10 * SCALE)
            pygame.draw.circle(surface, ORANGE, (int(self.x), int(self.y)), max_r, 1)
            dx, dy = mx - self.x, my - self.y
            dist = math.hypot(dx, dy)
            aim_x = self.x + (dx / dist) * max_r if dist > max_r else mx
            aim_y = self.y + (dy / dist) * max_r if dist > max_r else my
            pygame.draw.circle(surface, ORANGE, (int(aim_x), int(aim_y)), int(2 * SCALE), 2)
            pygame.draw.line(surface, ORANGE, (aim_x - 16, aim_y), (aim_x + 16, aim_y), 2)
            pygame.draw.line(surface, ORANGE, (aim_x, aim_y - 16), (aim_x, aim_y + 16), 2)

        self._draw_sniper_effects(surface)

        for b in self.bullets:
            b.draw(surface)

        if self.is_invisible:
            body_col = (55, 62, 72)
        elif self.invuln_timer > 0:
            body_col = (180, 180, 180)
        else:
            body_col = (120, 130, 150)

        atk_prog = 1.0 - (self.recoil_timer / 0.35) if self.recoil_timer > 0 else 0.0
        pose = "charge" if self.s2_charging else ("dash" if self.s3_dash_timer > 0 else None)

        if self.is_invisible:
            ghost_surf = pygame.Surface((110, 110), pygame.SRCALPHA)
            ox, oy = self.x, self.y
            self.x, self.y = 55.0, 62.0
            draw_chibi_hero_model(ghost_surf, self, "SNIPER", self.facing_angle,
                                  is_moving=getattr(self, "_is_moving", False), attack_prog=atk_prog, skill_pose=pose)
            self.x, self.y = ox, oy
            ghost_surf.set_alpha(95)
            surface.blit(ghost_surf, (int(self.x - 55), int(self.y - 62)))
        else:
            draw_chibi_hero_model(surface, self, "SNIPER", self.facing_angle,
                                  is_moving=getattr(self, "_is_moving", False), attack_prog=atk_prog, skill_pose=pose)

        if self.is_invisible:
            status_txt = "STEALTH"
            txt_col = CYAN
        else:
            status_txt = f"S2:{self.s2_stacks}/3 | 2x:{self.s3_emp_shots}"
            txt_col = cur_col

        s_render = font_sm.render(status_txt, True, txt_col)
        surface.blit(s_render, (self.x - s_render.get_width() // 2, self.y - 42))
