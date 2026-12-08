# ================= brawler.py (ส่วนที่ 1 / 5) =================
import pygame
import math
import random
from settings import *
from hero_model_system import draw_chibi_hero_model


class FistProjectile:
    def __init__(self, x, y, angle, damage, max_range=8, speed=850, owner=None):
        self.x = x
        self.y = y
        self.angle = angle
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.damage = damage
        self.radius = 12
        self.owner = owner
        self.life = (max_range * SCALE) / speed
        self.trail = []

    def update(self, dt, enemies, damage_texts):
        self.trail.append((self.x, self.y))
        if len(self.trail) > 6:
            self.trail.pop(0)

        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt

        for e in enemies:
            if math.hypot(e.x - self.x, e.y - self.y) <= self.radius + e.radius:
                e.take_damage(self.damage, damage_texts, CYAN, is_crit=True)
                e.apply_slow(2.0)
                if self.owner is not None:
                    heal_amt = self.damage * 0.10
                    self.owner.hp = min(self.owner.max_hp, self.owner.hp + heal_amt)
                    damage_texts.append(DamageText(self.owner.x, self.owner.y - 15, heal_amt, GREEN))
                    if hasattr(self.owner, "spawn_impact_sparks"):
                        self.owner.spawn_impact_sparks(self.x, self.y, count=12, col=CYAN)
                    if hasattr(self.owner, "effects"):
                        self.owner.effects.append(
                            {"type": "shock_ring", "x": self.x, "y": self.y, "r": 48, "timer": 0.28, "max_t": 0.28,
                             "col": CYAN})
                self.life = 0
                break

    def draw(self, surface):
        if len(self.trail) > 1:
            for i in range(len(self.trail) - 1):
                ratio = (i + 1) / len(self.trail)
                thick = max(2, int(self.radius * 1.4 * ratio))
                pygame.draw.line(surface, CYAN, self.trail[i], self.trail[i + 1], thick)

        cx, cy = int(self.x), int(self.y)
        cos_a, sin_a = math.cos(self.angle), math.sin(self.angle)
        perp = self.angle + math.pi / 2
        cp, sp = math.cos(perp), math.sin(perp)

        p_tip = (cx + cos_a * 20, cy + sin_a * 20)
        p_l = (cx - cos_a * 6 + cp * 18, cy - sin_a * 6 + sp * 18)
        p_r = (cx - cos_a * 6 - cp * 18, cy - sin_a * 6 - sp * 18)
        pygame.draw.lines(surface, WHITE, False, [p_l, p_tip, p_r], 3)

        pygame.draw.circle(surface, BLUE, (cx, cy), self.radius)
        pygame.draw.circle(surface, CYAN, (cx, cy), self.radius, 3)
        pygame.draw.circle(surface, WHITE, (int(cx + cos_a * 5), int(cy + sin_a * 5)), 5)


# ================= brawler.py (ส่วนที่ 2 / 5) =================
class Brawler:
    def __init__(self, x, y, dmg_bonus_pct=0.0, hp_bonus_pct=0.0):
        self.x = x
        self.y = y
        self.radius = 21
        self.lv = 1
        self.tree_dmg_bonus = dmg_bonus_pct

        self.max_hp = 950.0 * (1.0 + hp_bonus_pct)
        self.hp = self.max_hp
        self.max_ep = 250.0
        self.ep = 250.0
        self.base_speed = 210

        self.aa_range = 4.5 * SCALE
        self.aa_cd = 0.0
        self.aa_base_interval = 0.9
        self.locked_target = None
        self.aa_stacks = 0
        self.passive_dash_timer = 0.0
        self.passive_dash_start = (0, 0)
        self.passive_dash_end = (0, 0)
        self.invuln_timer = 0.0

        self.s1_cd = 0.0
        self.s1_punches_left = 0
        self.s1_punch_timer = 0.0
        self.s1_angle = 0.0
        self.s1_fx_timer = 0.0
        self.s1_fx_pos = (0, 0)

        self.s2_cd = 0.0
        self.s2_range = 8 * SCALE
        self.s2_target = None
        self.projectiles = []

        self.s3_cd = 0.0
        self.s3_range = 7 * SCALE
        self.s3_target = None
        self.s3_dash_timer = 0.0
        self.s3_dash_max = 0.36
        self.s3_dash_start = (0, 0)
        self.s3_dash_end = (0, 0)
        self.s3_aoe_timer = 0.0
        self.s3_aoe_pos = (0, 0)
        self.knockup_visuals = []
        self.s4_cd = 0.0
        self.s4_aiming = False
        self.s4_range = 10 * SCALE
        self.s4_target = None
        self.s4_dash_timer = 0.0
        self.s4_dash_vx = 0.0
        self.s4_dash_vy = 0.0
        self.s4_dash_angle = 0.0
        self.s4_hit_enemies = set()

        self.anim_time = 0.0
        self.facing_angle = 0.0
        self.punch_anim_timer = 0.0
        self.punch_hand = 1
        self.effects = []
        self.sparks = []

    def get_damage_multiplier(self):
        return 1.0 + self.tree_dmg_bonus

    def spawn_impact_sparks(self, x, y, count=10, col=ORANGE, spd_min=70, spd_max=220):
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

    def _find_nearest_enemy(self, enemies, max_range):
        nearest = None
        min_d = max_range
        for e in enemies:
            d = math.hypot(e.x - self.x, e.y - self.y)
            if d <= min_d:
                min_d = d
                nearest = e
        return nearest

    def _push_enemy(self, enemy, angle, dist_px):
        enemy.x = max(enemy.radius, min(WIDTH - enemy.radius, enemy.x + math.cos(angle) * dist_px))
        enemy.y = max(enemy.radius, min(HEIGHT - enemy.radius, enemy.y + math.sin(angle) * dist_px))

    # ================= brawler.py (ส่วนที่ 3 / 5) =================
    def update(self, dt, keys, mouse_pos, enemies, damage_texts):
        mx, my = mouse_pos
        self.anim_time += dt
        self.ep = min(self.max_ep, self.ep + 2.5 * dt)

        for attr in ("invuln_timer", "aa_cd", "s1_cd", "s2_cd", "s3_cd", "s4_cd",
                     "passive_dash_timer", "s1_fx_timer", "s3_dash_timer", "s3_aoe_timer", "punch_anim_timer"):
            val = getattr(self, attr)
            if val > 0:
                setattr(self, attr, max(0.0, val - dt))

        self.locked_target = self._find_nearest_enemy(enemies, self.aa_range)
        self.s2_target = self._find_nearest_enemy(enemies, self.s2_range)
        self.s3_target = self._find_nearest_enemy(enemies, self.s3_range)
        self.s4_target = self._find_nearest_enemy(enemies, self.s4_range)

        if self.s4_dash_timer > 0:
            self.facing_angle = self.s4_dash_angle
        elif self.s1_punches_left > 0:
            self.facing_angle = math.atan2(my - self.y, mx - self.x)
        elif self.locked_target is not None:
            self.facing_angle = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
        else:
            self.facing_angle = math.atan2(my - self.y, mx - self.x)

        if self.s4_dash_timer <= 0 and self.s1_punches_left <= 0:
            move_x = (1 if keys[pygame.K_d] else 0) - (1 if keys[pygame.K_a] else 0)
            move_y = (1 if keys[pygame.K_s] else 0) - (1 if keys[pygame.K_w] else 0)
            self._is_moving = (move_x != 0 or move_y != 0)
            if self._is_moving:
                length = math.hypot(move_x, move_y)
                self.x = max(self.radius, min(WIDTH - self.radius, self.x + (move_x / length) * self.base_speed * dt))
                self.y = max(self.radius, min(HEIGHT - self.radius, self.y + (move_y / length) * self.base_speed * dt))

        if self.s1_punches_left > 0:
            self.invuln_timer = 0.1
            self.s1_punch_timer -= dt
            if self.s1_punch_timer <= 0:
                self.s1_punch_timer = 0.5
                self.s1_punches_left -= 1
                self.s1_angle = math.atan2(my - self.y, mx - self.x)
                self.punch_anim_timer = 0.22
                self.punch_hand *= -1

                step_dist = 1.2 * SCALE
                self.x = max(self.radius, min(WIDTH - self.radius, self.x + math.cos(self.s1_angle) * step_dist))
                self.y = max(self.radius, min(HEIGHT - self.radius, self.y + math.sin(self.s1_angle) * step_dist))

                punch_reach = 3.0 * SCALE
                fx_x = self.x + math.cos(self.s1_angle) * (punch_reach * 0.6)
                fx_y = self.y + math.sin(self.s1_angle) * (punch_reach * 0.6)
                self.s1_fx_pos = (fx_x, fx_y)
                self.s1_fx_timer = 0.25
                self.effects.append({
                    "type": "punch_cone", "x": self.x, "y": self.y,
                    "ang": self.s1_angle, "r": punch_reach, "timer": 0.26, "max_t": 0.26, "col": PURPLE
                })
                self.spawn_impact_sparks(fx_x, fx_y, count=10, col=PURPLE)

                dmg = (320 + self.lv * 80) * self.get_damage_multiplier()
                total_dmg_dealt = 0.0
                for e in enemies:
                    if math.hypot(e.x - self.x, e.y - self.y) <= punch_reach + e.radius:
                        e_ang = math.atan2(e.y - self.y, e.x - self.x)
                        diff = (e_ang - self.s1_angle + math.pi) % (2 * math.pi) - math.pi
                        if abs(diff) <= math.pi / 3:
                            e.take_damage(dmg, damage_texts, PURPLE, is_crit=True)
                            total_dmg_dealt += dmg

                if total_dmg_dealt > 0:
                    heal_amt = total_dmg_dealt * 0.50
                    self.hp = min(self.max_hp, self.hp + heal_amt)
                    damage_texts.append(DamageText(self.x, self.y - 15, heal_amt, GREEN))

        for p in self.projectiles[:]:
            p.update(dt, enemies, damage_texts)
            if p.life <= 0:
                self.projectiles.remove(p)

        if self.s4_dash_timer > 0:
            self.s4_dash_timer -= dt
            self.invuln_timer = 0.1
            self.x = max(self.radius, min(WIDTH - self.radius, self.x + self.s4_dash_vx * dt))
            self.y = max(self.radius, min(HEIGHT - self.radius, self.y + self.s4_dash_vy * dt))

            if random.random() < 0.65:
                self.effects.append(
                    {"type": "afterimage", "x": self.x, "y": self.y, "timer": 0.25, "max_t": 0.25, "col": YELLOW})
                self.spawn_impact_sparks(self.x, self.y, count=2, col=ORANGE, spd_min=40, spd_max=110)

            dmg = (750 + self.lv * 100) * self.get_damage_multiplier()
            for e in enemies:
                if e not in self.s4_hit_enemies and math.hypot(e.x - self.x,
                                                               e.y - self.y) <= self.radius + e.radius + 18:
                    self.s4_hit_enemies.add(e)
                    e.take_damage(dmg, damage_texts, YELLOW, is_crit=True)
                    e.apply_stun(1.0)
                    self._push_enemy(e, self.s4_dash_angle, 3.5 * SCALE)
                    self.effects.append(
                        {"type": "shock_ring", "x": e.x, "y": e.y, "r": 70, "timer": 0.35, "max_t": 0.35,
                         "col": YELLOW})
                    self.spawn_impact_sparks(e.x, e.y, count=16, col=YELLOW)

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
# ================= brawler.py (ส่วนที่ 4 / 5) =================
    def basic_attack(self, damage_texts, enemies=None):
        if self.aa_cd <= 0 and self.locked_target is not None:
            self.aa_cd = self.aa_base_interval
            self.punch_anim_timer = 0.2
            self.punch_hand *= -1
            mult = self.get_damage_multiplier()
            target = self.locked_target

            if self.aa_stacks >= 2:
                self.aa_stacks = 0
                ang = math.atan2(target.y - self.y, target.x - self.x)
                dash_dist = 4 * SCALE
                sx, sy = self.x, self.y
                ex = max(self.radius, min(WIDTH - self.radius, sx + math.cos(ang) * dash_dist))
                ey = max(self.radius, min(HEIGHT - self.radius, sy + math.sin(ang) * dash_dist))

                self.passive_dash_start = (sx, sy)
                self.passive_dash_end = (ex, ey)
                self.passive_dash_timer = 0.28
                self.x, self.y = ex, ey

                emp_dmg = (600 + self.lv * 85) * mult
                target.take_damage(emp_dmg, damage_texts, ORANGE, is_crit=True)
                self._push_enemy(target, ang, 2.5 * SCALE)

                self.effects.append(
                    {"type": "shock_ring", "x": target.x, "y": target.y, "r": 65, "timer": 0.32, "max_t": 0.32,
                     "col": ORANGE})
                self.spawn_impact_sparks(target.x, target.y, count=14, col=ORANGE)
            else:
                self.aa_stacks += 1
                phys_dmg = (400 + self.lv * 75) * mult
                magic_dmg = (150 + self.lv * 80) * mult
                target.take_damage(phys_dmg, damage_texts, WHITE)
                target.take_damage(magic_dmg, damage_texts, CYAN)
                self.effects.append({"type": "shock_ring", "x": target.x, "y": target.y, "r": 34, "timer": 0.2, "max_t": 0.2, "col": CYAN})
                self.spawn_impact_sparks(target.x, target.y, count=6, col=CYAN, spd_min=40, spd_max=130)

    def cast_skill_1(self, target_pos):
        if self.s1_cd <= 0 and self.ep >= 30 and self.s1_punches_left <= 0:
            self.ep -= 30
            self.s1_cd = 8.0
            self.s1_punches_left = 4
            self.s1_punch_timer = 0.0
            mx, my = target_pos
            self.s1_angle = math.atan2(my - self.y, mx - self.x)

    def cast_skill_2(self, target_pos):
        if self.s2_cd <= 0 and self.ep >= 5:
            self.ep -= 5
            self.s2_cd = 4.0
            self.punch_anim_timer = 0.22
            self.punch_hand *= -1
            tx, ty = target_pos
            ang = math.atan2(ty - self.y, tx - self.x)
            dmg = (650 + self.lv * 100) * self.get_damage_multiplier()
            self.projectiles.append(FistProjectile(self.x, self.y, ang, dmg, max_range=8, owner=self))
            self.effects.append({"type": "shock_ring", "x": self.x + math.cos(ang) * 24, "y": self.y + math.sin(ang) * 24, "r": 30, "timer": 0.2, "max_t": 0.2, "col": CYAN})

    def cast_skill_3(self, target_pos, enemies, damage_texts):
        if self.s3_cd <= 0 and self.ep >= 30:
            self.ep -= 30
            self.s3_cd = 9.0
            self.s3_dash_max = 0.36
            self.s3_dash_timer = self.s3_dash_max
            self.s3_aoe_timer = 0.45
            self.punch_anim_timer = 0.25

            sx, sy = self.x, self.y
            tx, ty = target_pos
            ang = math.atan2(ty - sy, tx - sx)
            dist = min(5 * SCALE, math.hypot(tx - sx, ty - sy))

            ex = max(self.radius, min(WIDTH - self.radius, sx + math.cos(ang) * dist))
            ey = max(self.radius, min(HEIGHT - self.radius, sy + math.sin(ang) * dist))

            self.s3_dash_start = (sx, sy)
            self.s3_dash_end = (ex, ey)
            self.x, self.y = ex, ey
            self.s3_aoe_pos = (ex, ey)

            aoe_radius = 1.5 * SCALE
            self.effects.append({"type": "uppercut_slam", "x": ex, "y": ey, "r": aoe_radius, "timer": 0.42, "max_t": 0.42})
            self.spawn_impact_sparks(ex, ey, count=16, col=BLUE)

            dmg = (600 + self.lv * 80) * self.get_damage_multiplier()
            for e in enemies:
                if math.hypot(e.x - ex, e.y - ey) <= aoe_radius + e.radius:
                    e.take_damage(dmg, damage_texts, BLUE, is_crit=True)
                    e.knockup_timer = 0.85
                    e.knockup_max = 0.85
                    e.freeze_timer = max(getattr(e, "freeze_timer", 0.0), 0.85)

    def cast_skill_4(self, target_pos):
        if self.s4_cd <= 0 and self.ep >= 100:
            self.ep -= 100
            self.s4_cd = 35.0
            self.s4_dash_timer = 1.5
            self.s4_hit_enemies.clear()

            tx, ty = target_pos
            self.s4_dash_angle = math.atan2(ty - self.y, tx - self.x)
            speed = (8 * SCALE) / 1.5
            self.s4_dash_vx = math.cos(self.s4_dash_angle) * speed
            self.s4_dash_vy = math.sin(self.s4_dash_angle) * speed
            self.effects.append({"type": "shock_ring", "x": self.x, "y": self.y, "r": 65, "timer": 0.35, "max_t": 0.35, "col": YELLOW})
# ================= brawler.py (ส่วนที่ 5 / 5) =================
    def _draw_gauntlets(self, surface):
        if self.s4_dash_timer > 0:
            gauntlet_col = YELLOW
            glow_col = ORANGE
        elif self.aa_stacks >= 2:
            gauntlet_col = ORANGE
            glow_col = YELLOW
        elif self.s1_punches_left > 0:
            gauntlet_col = PURPLE
            glow_col = WHITE
        else:
            gauntlet_col = (50, 170, 255)
            glow_col = CYAN

        cos_a, sin_a = math.cos(self.facing_angle), math.sin(self.facing_angle)
        perp = self.facing_angle + math.pi / 2
        cp, sp = math.cos(perp), math.sin(perp)

        for side in (-1, 1):
            is_active_hand = (side == self.punch_hand and self.punch_anim_timer > 0)
            jab_ext = math.sin((1.0 - self.punch_anim_timer / 0.22) * math.pi) * 20 if is_active_hand else 0.0
            idle_bob = math.sin(self.anim_time * 8.0 + side) * 2.5

            fwd = self.radius - 2 + jab_ext + idle_bob
            lat = side * (self.radius * 0.72)

            gx = self.x + cos_a * fwd + cp * lat
            gy = self.y + sin_a * fwd + sp * lat
            g_rad = 10 if (self.aa_stacks >= 2 or is_active_hand) else 8

            pygame.draw.circle(surface, glow_col, (int(gx), int(gy)), g_rad + 3, 2)
            pygame.draw.circle(surface, gauntlet_col, (int(gx), int(gy)), g_rad)
            pygame.draw.circle(surface, WHITE, (int(gx), int(gy)), g_rad - 3, 1)

    def _draw_brawler_effects(self, surface):
        if self.passive_dash_timer > 0:
            r_pas = self.passive_dash_timer / 0.28
            pygame.draw.line(surface, ORANGE, self.passive_dash_start, self.passive_dash_end, max(2, int(14 * r_pas)))
            pygame.draw.line(surface, YELLOW, self.passive_dash_start, self.passive_dash_end, max(1, int(5 * r_pas)))

        if self.s3_dash_timer > 0:
            r_s3 = self.s3_dash_timer / 0.28
            pygame.draw.line(surface, BLUE, self.s3_dash_start, self.s3_dash_end, max(2, int(12 * r_s3)))
            pygame.draw.line(surface, CYAN, self.s3_dash_start, self.s3_dash_end, max(1, int(4 * r_s3)))

        for eff in self.effects:
            ratio = max(0.0, eff["timer"] / eff.get("max_t", 0.3))
            etype = eff["type"]

            if etype == "shock_ring":
                cx, cy = int(eff["x"]), int(eff["y"])
                cur_r = int(eff["r"] * (1.2 - 0.55 * ratio))
                pygame.draw.circle(surface, eff["col"], (cx, cy), cur_r, max(2, int(7 * ratio)))
                pygame.draw.circle(surface, WHITE, (cx, cy), int(cur_r * 0.7), max(1, int(3 * ratio)))

            elif etype == "punch_cone":
                cx, cy = int(eff["x"]), int(eff["y"])
                expand = 1.0 + (1.0 - ratio) * 0.18
                for mult_r, col, thick in [(1.0, eff["col"], 9), (0.78, WHITE, 4)]:
                    r = int(eff["r"] * mult_r * expand)
                    rect = pygame.Rect(cx - r, cy - r, r * 2, r * 2)
                    sa = -eff["ang"] - math.pi / 3
                    ea = -eff["ang"] + math.pi / 3
                    pygame.draw.arc(surface, col, rect, sa, ea, max(1, int(thick * ratio)))

            elif etype == "uppercut_slam":
                cx, cy = int(eff["x"]), int(eff["y"])
                r1 = int(eff["r"] * (1.15 - 0.45 * ratio))
                pygame.draw.circle(surface, BLUE, (cx, cy), r1, max(2, int(9 * ratio)))
                pygame.draw.circle(surface, CYAN, (cx, cy), int(r1 * 0.72), max(1, int(5 * ratio)))
                for off_x in (-16, 0, 16):
                    pygame.draw.line(surface, WHITE, (cx + off_x, cy + 12), (cx + off_x, cy - int(55 * ratio)), max(1, int(3 * ratio)))

            elif etype == "afterimage":
                a_surf = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
                pygame.draw.circle(a_surf, (*eff["col"], int(120 * ratio)), (self.radius, self.radius), self.radius)
                surface.blit(a_surf, (int(eff["x"] - self.radius), int(eff["y"] - self.radius)))

        for sp in self.sparks:
            ratio = max(0.0, sp["timer"] / sp["max_t"])
            pygame.draw.circle(surface, sp["col"], (int(sp["x"]), int(sp["y"])), max(1, int(sp["r"] * ratio)))

    def draw(self, surface, mouse_pos):
        pygame.draw.circle(surface, (60, 65, 80), (int(self.x), int(self.y)), int(self.aa_range), 1)
        if self.locked_target is not None:
            pygame.draw.circle(surface, WHITE, (int(self.locked_target.x), int(self.locked_target.y)),
                               self.locked_target.radius + 5, 1)

        self._draw_brawler_effects(surface)

        for p in self.projectiles:
            p.draw(surface)

        if self.s4_dash_timer > 0:
            cos_a, sin_a = math.cos(self.s4_dash_angle), math.sin(self.s4_dash_angle)
            perp = self.s4_dash_angle + math.pi / 2
            cp, sp = math.cos(perp), math.sin(perp)
            nose = (self.x + cos_a * (self.radius + 24), self.y + sin_a * (self.radius + 24))
            wing_l = (self.x - cos_a * 10 + cp * 36, self.y - sin_a * 10 + sp * 36)
            wing_r = (self.x - cos_a * 10 - cp * 36, self.y - sin_a * 10 - sp * 36)
            pygame.draw.lines(surface, ORANGE, False, [wing_l, nose, wing_r], 7)
            pygame.draw.lines(surface, WHITE, False, [wing_l, nose, wing_r], 3)

        atk_prog = 1.0 - (self.punch_anim_timer / 0.22) if self.punch_anim_timer > 0 else (
            0.6 if self.s1_punches_left > 0 else 0.0)
        pose = "dash" if (self.s4_dash_timer > 0 or self.s3_dash_timer > 0 or self.passive_dash_timer > 0) else None

        # คำนวณความสูงในการกระโดดพุ่งขึ้นฟ้าของสกิล C
        jump_z = 0.0
        orig_y = self.y
        if self.s3_dash_timer > 0:
            j_prog = 1.0 - (self.s3_dash_timer / max(0.01, self.s3_dash_max))
            jump_z = math.sin(j_prog * math.pi) * 55.0
            # วาดเงาบนพื้นใต้ตัว Brawler ตอนกระโดด
            pygame.draw.ellipse(surface, (15, 20, 30), (int(self.x - 18), int(orig_y + 12), 36, 12))
            pygame.draw.ellipse(surface, CYAN, (int(self.x - 22), int(orig_y + 10), 44, 16), 2)
            self.y = orig_y - jump_z

        draw_chibi_hero_model(
            surface, self, "BRAWLER", self.facing_angle,
            is_moving=getattr(self, "_is_moving", False),
            attack_prog=atk_prog, skill_pose=pose
        )
        self.y = orig_y

        for i in range(2):
            dot_col = ORANGE if i < self.aa_stacks else GRAY
            pygame.draw.circle(surface, dot_col, (int(self.x - 8 + i * 16), int(self.y - self.radius - 12)), 5)
