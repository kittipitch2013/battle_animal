# ================= shinobi.py (ส่วนที่ 1 / 4) =================
import pygame
import math
import random
from settings import *
from hero_model_system import draw_chibi_hero_model


class Shuriken:
    def __init__(self, x, y, angle, damage, max_range=7, speed=750, radius=7, aoe_radius=0.0, stun=0.0, slow=0.0,
                 lifesteal=0.0, knockback=0.0, is_passive=False, is_s1=False, owner=None, color=CYAN):
        self.x = x
        self.y = y
        self.angle = angle
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.damage = damage
        self.radius = radius
        self.aoe_radius = aoe_radius
        self.stun = stun
        self.slow = slow
        self.lifesteal = lifesteal
        self.knockback = knockback
        self.is_passive = is_passive
        self.is_s1 = is_s1
        self.owner = owner
        self.color = color
        self.life = (max_range * SCALE) / speed
        self.spin_angle = random.uniform(0, math.pi * 2)
        self.trail = []

    def update(self, dt, enemies, damage_texts):
        self.trail.append((self.x, self.y))
        if len(self.trail) > 6:
            self.trail.pop(0)

        self.x += self.vx * dt
        self.y += self.vy * dt
        self.spin_angle += 28.0 * dt
        self.life -= dt

        for e in enemies:
            if math.hypot(e.x - self.x, e.y - self.y) <= self.radius + e.radius:
                if self.is_passive:
                    e.take_damage(self.damage, damage_texts, YELLOW, is_crit=True)
                    aoe_r = 2 * SCALE
                    aoe_dmg = self.damage * 0.25
                    for target in enemies:
                        if target != e and math.hypot(target.x - self.x, target.y - self.y) <= aoe_r + target.radius:
                            target.take_damage(aoe_dmg, damage_texts, ORANGE)
                elif self.aoe_radius > 0:
                    aoe_r = self.aoe_radius * SCALE
                    for target in enemies:
                        if math.hypot(target.x - self.x, target.y - self.y) <= aoe_r + target.radius:
                            target.take_damage(self.damage, damage_texts, self.color, is_crit=True)
                            if self.knockback > 0:
                                ang = math.atan2(target.y - self.y, target.x - self.x)
                                target.x += math.cos(ang) * self.knockback
                                target.y += math.sin(ang) * self.knockback
                else:
                    e.take_damage(self.damage, damage_texts, self.color)
                    if self.stun > 0:
                        e.apply_stun(self.stun)
                    if self.slow > 0:
                        e.apply_slow(self.slow)
                    if self.lifesteal > 0 and self.owner is not None:
                        heal_amt = self.damage * self.lifesteal
                        self.owner.hp = min(self.owner.max_hp, self.owner.hp + heal_amt)
                        damage_texts.append(DamageText(self.owner.x, self.owner.y - 15, heal_amt, GREEN))
                    if self.knockback > 0:
                        ang = math.atan2(e.y - self.y, e.x - self.x)
                        e.x += math.cos(ang) * self.knockback
                        e.y += math.sin(ang) * self.knockback
                    if self.is_s1 and self.owner is not None:
                        self.owner.s1_kill_stacks = min(100, self.owner.s1_kill_stacks + 1)
                self.life = 0
                break

    def draw(self, surface):
        # วาดหางแสงตามหลังดาวกระจาย
        if len(self.trail) > 1:
            for i in range(len(self.trail) - 1):
                ratio = (i + 1) / len(self.trail)
                thick = max(1, int(self.radius * 1.1 * ratio))
                pygame.draw.line(surface, self.color, self.trail[i], self.trail[i + 1], thick)

        cx, cy = int(self.x), int(self.y)
        r_outer = self.radius + 5
        r_inner = max(3, int(self.radius * 0.45))

        # วงแสงคมมีดจางๆ รอบดาวกระจายที่หมุนเร็ว
        pygame.draw.circle(surface, self.color, (cx, cy), r_outer, 1)

        # วาดดาวกระจาย 4 แฉกหมุนวน
        pts = []
        for i in range(8):
            ang = self.spin_angle + i * (math.pi / 4)
            r = r_outer if i % 2 == 0 else r_inner
            pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
        pygame.draw.polygon(surface, WHITE, pts)
        pygame.draw.polygon(surface, self.color, pts, 2)
        pygame.draw.circle(surface, BLACK, (cx, cy), max(2, int(self.radius * 0.3)))


# ================= shinobi.py (ส่วนที่ 2 / 4) =================
class Shinobi:
    def add_frenzy_stack(self):
        self.frenzy_stacks = min(5, self.frenzy_stacks + 1)
        self.frenzy_timer = 8.0

    def get_s1_shot_count(self):
        if self.s1_kill_stacks <= 20:
            return 5
        elif self.s1_kill_stacks <= 60:
            return 7
        elif self.s1_kill_stacks <= 99:
            return 9
        return 10
    def __init__(self, x, y, dmg_bonus_pct=0.0, hp_bonus_pct=0.0):
        self.x = x
        self.y = y
        self.radius = 20
        self.lv = 1
        self.tree_dmg_bonus = dmg_bonus_pct

        self.max_hp = 800.0 * (1.0 + hp_bonus_pct)
        self.hp = self.max_hp
        self.max_ep = 250.0
        self.ep = 250.0
        self.base_speed = 10 * 22

        self.aa_range = 7 * SCALE
        self.aa_cd = 0.0
        self.aa_base_interval = 1.0
        self.locked_target = None
        self.hit_count = 0
        self.frenzy_stacks = 0
        self.frenzy_timer = 0.0
        self.s1_kill_stacks = 0
        self.invuln_timer = 0.0
        self.projectiles = []
        self.s1_cd = 0.0
        self.s1_aiming = False
        self.s1_shots_left = 0
        self.s1_shot_timer = 0.0
        self.s1_angle = 0.0

        self.s2_cd = 0.0
        self.s3_cd = 0.0
        self.s3_blast_pos = None
        self.s3_blast_timer = 0.0

        self.s4_cd = 0.0
        self.s4_aiming = False
        self.s4_active_timer = 0.0
        self.s4_tick_timer = 0.0

        # ตัวแปรควบคุมเอฟเฟกต์นินจา
        self.anim_time = 0.0
        self.facing_angle = 0.0
        self.effects = []
        self.smoke_particles = []

    def get_damage_multiplier(self):
        return 1.0 + self.tree_dmg_bonus

    def spawn_smoke_bomb(self, x, y, count=14, col_main=(160, 140, 190)):
        for _ in range(count):
            a = random.uniform(0, math.pi * 2)
            spd = random.uniform(40, 160)
            self.smoke_particles.append({
                "x": x + random.uniform(-8, 8),
                "y": y + random.uniform(-8, 8),
                "vx": math.cos(a) * spd,
                "vy": math.sin(a) * spd - 20,
                "r": random.randint(8, 18),
                "timer": random.uniform(0.3, 0.65),
                "max_t": 0.65,
                "col": col_main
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

    # ================= shinobi.py (ส่วนที่ 3 / 4) =================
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
        if self.s3_blast_timer > 0: self.s3_blast_timer -= dt
        if self.frenzy_timer > 0:
            self.frenzy_timer -= dt
            if self.frenzy_timer <= 0:
                self.frenzy_stacks = 0
        move_x, move_y = 0, 0
        if keys[pygame.K_w]: move_y -= 1
        if keys[pygame.K_s]: move_y += 1
        if keys[pygame.K_a]: move_x -= 1
        if keys[pygame.K_d]: move_x += 1
        if getattr(self, "throw_anim_timer", 0.0) > 0:
            self.throw_anim_timer = max(0.0, self.throw_anim_timer - dt)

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

        if self.locked_target is not None:
            self.facing_angle = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
        else:
            self.facing_angle = math.atan2(my - self.y, mx - self.x)
        # สกิล 1: ปาดาวกระจายรัวตาม Stack (ปรับลดดาเมจต่อนัดให้สมดุล)
        if self.s1_shots_left > 0:
            self.s1_shot_timer -= dt
            if self.s1_shot_timer <= 0:
                self.s1_shot_timer = 0.12
                self.s1_shots_left -= 1
                dmg = (115 + self.lv * 28) * self.get_damage_multiplier()
                self.projectiles.append(
                    Shuriken(self.x, self.y, self.s1_angle, dmg, max_range=7, slow=1.5, lifesteal=0.12,
                             is_s1=True, owner=self, color=CYAN))

                self.effects.append(
                    {"type": "throw_arc", "x": self.x, "y": self.y, "ang": self.s1_angle, "timer": 0.16, "max_t": 0.16,
                     "col": CYAN})

        # สกิล 4: พายุหมุนโปรยดาวกระจาย 8 ทิศ
        if self.s4_active_timer > 0:
            self.s4_active_timer -= dt
            self.s4_tick_timer -= dt
            if random.random() < 0.45:
                self.effects.append({"type": "afterimage", "x": self.x, "y": self.y, "timer": 0.25, "max_t": 0.25})
            if self.s4_tick_timer <= 0:
                self.s4_tick_timer = 0.25
                dmg = (170 + self.lv * 35) * self.get_damage_multiplier()
                base_ang = pygame.time.get_ticks() * 0.01
                for i in range(8):
                    ang = base_ang + (i * math.pi / 4)
                    self.projectiles.append(Shuriken(self.x, self.y, ang, dmg, max_range=7, speed=650, color=YELLOW))

        for p in self.projectiles[:]:
            prev_x, prev_y = p.x, p.y
            p.update(dt, enemies, damage_texts)
            if p.life <= 0:
                if p.aoe_radius > 0:
                    self.s3_blast_pos = (prev_x, prev_y)
                    self.s3_blast_timer = 0.35
                    self.effects.append(
                        {"type": "shuriken_nova", "x": prev_x, "y": prev_y, "r": 3.5 * SCALE, "timer": 0.38,
                         "max_t": 0.38, "col": PURPLE})
                    self.spawn_smoke_bomb(prev_x, prev_y, count=12, col_main=(180, 90, 240))
                elif p.is_passive:
                    self.effects.append(
                        {"type": "shuriken_nova", "x": prev_x, "y": prev_y, "r": 2.0 * SCALE, "timer": 0.3,
                         "max_t": 0.3, "col": YELLOW})
                else:
                    self.effects.append(
                        {"type": "hit_spark", "x": prev_x, "y": prev_y, "timer": 0.2, "max_t": 0.2, "col": p.color})
                self.projectiles.remove(p)

        for eff in self.effects[:]:
            eff["timer"] -= dt
            if eff["timer"] <= 0:
                self.effects.remove(eff)

            for sm in self.smoke_particles[:]:
                sm["x"] += sm["vx"] * dt
                sm["y"] += sm["vy"] * dt
                sm["vx"] *= 0.92
                sm["vy"] *= 0.92
                sm["timer"] -= dt
                if sm["timer"] <= 0:
                    self.smoke_particles.remove(sm)

    def basic_attack(self, damage_texts):
        if self.aa_cd <= 0 and self.locked_target is not None:
            atk_speed_mult = 1.25 if self.frenzy_stacks >= 5 else 1.0
            self.aa_cd = self.aa_base_interval / atk_speed_mult
            self.throw_anim_timer = 0.22
            ang = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)

            # เมื่อครบ 5 Stack: รีเฟรชเวลาบัฟ + สุ่มยิงระเบิด AoE หรือ ปาสตั้น
            if self.frenzy_stacks >= 5:
                self.frenzy_timer = 5.0
                if random.choice([True, False]):
                    dmg = (450 + self.lv * 75) * self.get_damage_multiplier()
                    self.projectiles.append(
                        Shuriken(self.x, self.y, ang, dmg, max_range=7, radius=12, is_passive=True, color=YELLOW))
                    self.effects.append(
                        {"type": "throw_arc", "x": self.x, "y": self.y, "ang": ang, "timer": 0.22, "max_t": 0.22,
                         "col": YELLOW})
                else:
                    dmg = (380 + self.lv * 85) * self.get_damage_multiplier()
                    self.projectiles.append(
                        Shuriken(self.x, self.y, ang, dmg, max_range=7, speed=1100, stun=1.0, color=ORANGE))
                    self.effects.append(
                        {"type": "throw_arc", "x": self.x, "y": self.y, "ang": ang, "timer": 0.22, "max_t": 0.22,
                         "col": ORANGE})
                return

            if self.frenzy_stacks > 0:
                self.frenzy_timer = 8.0

            # โหมดปกติ: นับครบ 4 นัด (ขึ้น 4/4) -> นัดที่ 5 ระเบิด AoE และได้ 1 Frenzy Stack
            if self.hit_count >= 4:
                self.hit_count = 0
                self.add_frenzy_stack()
                dmg = (450 + self.lv * 75) * self.get_damage_multiplier()
                self.projectiles.append(
                    Shuriken(self.x, self.y, ang, dmg, max_range=7, radius=12, is_passive=True, color=YELLOW))
                self.effects.append(
                    {"type": "throw_arc", "x": self.x, "y": self.y, "ang": ang, "timer": 0.22, "max_t": 0.22,
                     "col": YELLOW})
            else:
                self.hit_count += 1
                dmg = (260 + self.lv * 65) * self.get_damage_multiplier()
                self.projectiles.append(Shuriken(self.x, self.y, ang, dmg, max_range=7, color=WHITE))
                self.effects.append(
                    {"type": "throw_arc", "x": self.x, "y": self.y, "ang": ang, "timer": 0.16, "max_t": 0.16,
                     "col": WHITE})
    def start_aim_skill_1(self):
        if self.s1_cd <= 0 and self.ep >= 20:
            self.s1_aiming = True

    def release_skill_1(self, mouse_pos):
        if self.s1_aiming:
            self.s1_aiming = False
            if self.s1_cd <= 0 and self.ep >= 20:
                self.ep -= 20
                self.s1_cd = 5.0
                self.s1_shots_left = self.get_s1_shot_count()
                self.s1_shot_timer = 0.0
                self.add_frenzy_stack()
                mx, my = mouse_pos
                self.s1_angle = math.atan2(my - self.y, mx - self.x)

    def cast_skill_2(self, mouse_pos):
        if self.s2_cd <= 0 and self.ep >= 25:
            self.ep -= 25
            self.s2_cd = 7.0
            self.add_frenzy_stack()
            mx, my = mouse_pos
            ang = math.atan2(my - self.y, mx - self.x)
            dmg = (400 + self.lv * 95) * self.get_damage_multiplier()
            self.projectiles.append(
                Shuriken(self.x, self.y, ang, dmg, max_range=7, speed=1100, stun=1.25, color=ORANGE))
            self.effects.append(
                {"type": "throw_arc", "x": self.x, "y": self.y, "ang": ang, "timer": 0.22, "max_t": 0.22,
                 "col": ORANGE})

    def cast_skill_3(self, mouse_pos):
        if self.s3_cd <= 0 and self.ep >= 40:
            self.ep -= 40
            self.s3_cd = 12.0
            self.add_frenzy_stack()
            old_x, old_y = self.x, self.y
            mx, my = mouse_pos
            ang = math.atan2(my - self.y, mx - self.x)
            dmg = (220 + self.lv * 50) * self.get_damage_multiplier()
            self.projectiles.append(
                Shuriken(self.x, self.y, ang, dmg, max_range=7, speed=900, radius=16, aoe_radius=3.5, knockback=220,
                         color=PURPLE))
            back_dist = 2 * SCALE
            self.x = max(self.radius, min(WIDTH - self.radius, self.x - math.cos(ang) * back_dist))
            self.y = max(self.radius, min(HEIGHT - self.radius, self.y - math.sin(ang) * back_dist))

            # เอฟเฟกต์ระเบิดควันนินจา + เส้นดีดตัวถอยหลัง
            self.spawn_smoke_bomb(old_x, old_y, count=16, col_main=(150, 130, 175))
            self.effects.append(
                {"type": "shadow_step", "x1": old_x, "y1": old_y, "x2": self.x, "y2": self.y, "timer": 0.3,
                 "max_t": 0.3, "col": PURPLE})

    def execute_skill_4(self, target_pos, enemies, damage_texts):
        if self.s4_cd <= 0 and self.ep >= 85:
            self.ep -= 85
            self.s4_cd = 25.0
            self.s4_aiming = False
            self.s4_active_timer = 2.0
            self.s4_tick_timer = 0.0

            old_x, old_y = self.x, self.y
            tx, ty = target_pos
            max_dist = 7 * SCALE
            dx, dy = tx - self.x, ty - self.y
            dist = math.hypot(dx, dy)
            if dist > max_dist:
                self.x += (dx / dist) * max_dist
                self.y += (dy / dist) * max_dist
            else:
                self.x, self.y = tx, ty

            # เอฟเฟกต์วาร์ปเงา + ระเบิดควันนินจา
            self.spawn_smoke_bomb(old_x, old_y, count=14, col_main=(130, 120, 150))
            self.spawn_smoke_bomb(self.x, self.y, count=18, col_main=(220, 190, 90))
            self.effects.append(
                {"type": "shadow_step", "x1": old_x, "y1": old_y, "x2": self.x, "y2": self.y, "timer": 0.4,
                 "max_t": 0.4, "col": YELLOW})

    # ================= shinobi.py (ส่วนที่ 4 / 4) =================
    def _draw_hand_shuriken(self, surface, hx, hy, spin, col):
        pts = []
        for i in range(8):
            a = spin + i * (math.pi / 4)
            r = 10 if i % 2 == 0 else 4
            pts.append((hx + math.cos(a) * r, hy + math.sin(a) * r))
        pygame.draw.polygon(surface, WHITE, pts)
        pygame.draw.polygon(surface, col, pts, 2)

    def _draw_ninja_effects(self, surface):
        # 1. วาดกลุ่มควันนินจา
        for sm in self.smoke_particles:
            ratio = max(0.0, sm["timer"] / sm["max_t"])
            rad = max(2, int(sm["r"] * (1.25 - 0.5 * ratio)))
            s_surf = pygame.Surface((rad * 2, rad * 2), pygame.SRCALPHA)
            alpha = int(170 * ratio)
            pygame.draw.circle(s_surf, (*sm["col"], alpha), (rad, rad), rad)
            surface.blit(s_surf, (int(sm["x"] - rad), int(sm["y"] - rad)))

        # 2. วาดเอฟเฟกต์วาร์ป / คลื่นดาวกระจาย / สะเก็ดปะทะ
        for eff in self.effects:
            ratio = max(0.0, eff["timer"] / eff.get("max_t", 0.3))
            etype = eff["type"]

            if etype == "throw_arc":
                r = 34
                rect = pygame.Rect(int(eff["x"] - r), int(eff["y"] - r), r * 2, r * 2)
                sa = -eff["ang"] - 0.75
                ea = -eff["ang"] + 0.75
                pygame.draw.arc(surface, eff["col"], rect, sa, ea, max(1, int(5 * ratio)))

            elif etype == "shadow_step":
                pygame.draw.line(surface, eff["col"], (eff["x1"], eff["y1"]), (eff["x2"], eff["y2"]),
                                 max(2, int(12 * ratio)))
                pygame.draw.line(surface, WHITE, (eff["x1"], eff["y1"]), (eff["x2"], eff["y2"]), max(1, int(4 * ratio)))
                pygame.draw.circle(surface, eff["col"], (int(eff["x1"]), int(eff["y1"])), int(self.radius * ratio), 2)

            elif etype == "afterimage":
                a_surf = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
                pygame.draw.circle(a_surf, (150, 70, 220, int(130 * ratio)), (self.radius, self.radius), self.radius)
                surface.blit(a_surf, (int(eff["x"] - self.radius), int(eff["y"] - self.radius)))

            elif etype == "shuriken_nova":
                cx, cy = int(eff["x"]), int(eff["y"])
                r1 = int(eff["r"] * (1.15 - 0.45 * ratio))
                r2 = int(eff["r"] * 0.65 * (1.2 - 0.5 * ratio))
                pygame.draw.circle(surface, eff["col"], (cx, cy), r1, max(2, int(8 * ratio)))
                pygame.draw.circle(surface, WHITE, (cx, cy), r2, max(1, int(5 * ratio)))
                for k in range(8):
                    a = k * (math.pi / 4) + (1.0 - ratio) * 1.5
                    px = cx + math.cos(a) * (r1 * 0.95)
                    py = cy + math.sin(a) * (r1 * 0.95)
                    pygame.draw.line(surface, WHITE, (cx + math.cos(a) * 15, cy + math.sin(a) * 15), (px, py),
                                     max(1, int(3 * ratio)))

            elif etype == "hit_spark":
                cx, cy = int(eff["x"]), int(eff["y"])
                sz = int(16 * ratio)
                pygame.draw.line(surface, eff["col"], (cx - sz, cy), (cx + sz, cy), 3)
                pygame.draw.line(surface, eff["col"], (cx, cy - sz), (cx, cy + sz), 3)

    def draw(self, surface, mouse_pos):
        mx, my = mouse_pos
        pygame.draw.circle(surface, (45, 45, 55), (int(self.x), int(self.y)), int(self.aa_range), 1)

        if self.s1_aiming:
            ang = math.atan2(my - self.y, mx - self.x)
            end_x = self.x + math.cos(ang) * (7 * SCALE)
            end_y = self.y + math.sin(ang) * (7 * SCALE)
            pygame.draw.line(surface, CYAN, (self.x, self.y), (end_x, end_y), 4)
            pygame.draw.circle(surface, CYAN, (int(end_x), int(end_y)), 8, 2)
        if self.s4_aiming:
            max_r = int(9 * SCALE)
            pygame.draw.circle(surface, CYAN, (int(self.x), int(self.y)), max_r, 1)
            dx, dy = mx - self.x, my - self.y
            dist = math.hypot(dx, dy)
            aim_x = self.x + (dx / dist) * max_r if dist > max_r else mx
            aim_y = self.y + (dy / dist) * max_r if dist > max_r else my
            pygame.draw.circle(surface, CYAN, (int(aim_x), int(aim_y)), int(10 * SCALE), 2)

        self._draw_ninja_effects(surface)

        for p in self.projectiles:
            p.draw(surface)

        # วงพายุหมุนนินจารอบตัวตอนใช้สกิล 4
        if self.s4_active_timer > 0:
            spin = self.anim_time * 14.0
            rect = pygame.Rect(int(self.x - 42), int(self.y - 42), 84, 84)
            pygame.draw.arc(surface, YELLOW, rect, spin, spin + 2.2, 4)
            pygame.draw.arc(surface, CYAN, rect, spin + math.pi, spin + math.pi + 2.2, 4)

        # ผ้าพันคอนินจาสีแดงปลิวไสวด้านหลัง
        back_ang = self.facing_angle + math.pi
        wave_off = math.sin(self.anim_time * 12.0) * 6
        s1 = (self.x + math.cos(back_ang) * 14, self.y + math.sin(back_ang) * 14)
        s2 = (self.x + math.cos(back_ang + 0.25) * 32, self.y + math.sin(back_ang + 0.25) * 32 + wave_off)
        s3 = (self.x + math.cos(back_ang - 0.2) * 28, self.y + math.sin(back_ang - 0.2) * 28 - wave_off)
        pygame.draw.line(surface, RED, s1, s2, 5)
        pygame.draw.line(surface, (180, 30, 40), s1, s3, 4)

        t_anim = getattr(self, "throw_anim_timer", 0.0)
        atk_prog = 1.0 - (t_anim / 0.22) if t_anim > 0 else (0.5 if self.s1_shots_left > 0 else 0.0)
        pose = (
            "spin" if self.s4_active_timer > 0 else
            "dash" if self.s3_blast_timer > 0 else None
        )
        draw_chibi_hero_model(
            surface, self, "SHINOBI", self.facing_angle,
            is_moving=getattr(self, "_is_moving", False),
            attack_prog=atk_prog, skill_pose=pose
        )

        if self.locked_target is not None:
            tx, ty = int(self.locked_target.x), int(self.locked_target.y)
            pygame.draw.circle(surface, YELLOW, (tx, ty), self.locked_target.radius + 6, 2)

        passive_col = ORANGE if self.frenzy_stacks >= 5 else (YELLOW if self.hit_count == 4 else WHITE)
        p_txt = font_sm.render(
            f"Hit:{self.hit_count}/4 | Spd:{self.frenzy_stacks}/5 | Z:{self.s1_kill_stacks}",
            True, passive_col
        )
        surface.blit(p_txt, (self.x - p_txt.get_width() // 2, self.y - 42))

