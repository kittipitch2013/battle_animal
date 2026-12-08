# ================= archer.py (ส่วนที่ 1 / 5) =================
import pygame
import math
import random
from settings import *
from hero_model_system import draw_chibi_hero_model


def apply_true_damage(enemy, amount, damage_texts, color=(255, 220, 255)):
    if hasattr(enemy, "take_true_damage"):
        enemy.take_true_damage(amount, damage_texts, color)
    elif hasattr(enemy, "hp"):
        enemy.hp = max(0, enemy.hp - amount)
        damage_texts.append(DamageText(enemy.x, enemy.y - 12, int(amount), color))
    else:
        enemy.take_damage(amount, damage_texts, color)


def apply_silence(enemy, duration):
    if hasattr(enemy, "apply_silence"):
        enemy.apply_silence(duration)
    elif hasattr(enemy, "silence_timer"):
        enemy.silence_timer = max(getattr(enemy, "silence_timer", 0.0), duration)
    elif hasattr(enemy, "apply_stun"):
        enemy.apply_stun(duration)


class ArrowProjectile:
    def __init__(self, x, y, angle, damage, max_range=5.0, speed=850, radius=6,
                 color=YELLOW, stun=0.0, slow=0.0, knockback=0.0, lifesteal=0.0, owner=None, is_crit=False,
                 pierce_count=0, explode_radius=0.0, explode_true_dmg=0.0,
                 explode_knockback=0.0, explode_stun=0.0, split_90=False,
                 on_hit_true_dmg=0.0, grant_stack=True):
        self.x = x
        self.y = y
        self.angle = angle
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.speed = speed
        self.damage = damage
        self.radius = radius
        self.color = color
        self.stun = stun
        self.slow = slow
        self.knockback = knockback
        self.lifesteal = lifesteal
        self.owner = owner
        self.is_crit = is_crit
        self.max_range = max_range
        self.infinite = (max_range is None)
        self.life = 5.0 if self.infinite else (max_range * SCALE) / speed
        self.trail = []

        self.pierce_left = pierce_count
        self.hit_enemies = set()
        self.explode_radius = explode_radius
        self.explode_true_dmg = explode_true_dmg
        self.explode_knockback = explode_knockback
        self.explode_stun = explode_stun
        self.split_90 = split_90
        self.on_hit_true_dmg = on_hit_true_dmg
        self.grant_stack = grant_stack

    def _trigger_explosion(self, cx, cy, enemies, damage_texts):
        if self.explode_radius <= 0:
            return
        r_px = self.explode_radius * SCALE
        if self.owner is not None:
            self.owner.effects.append({
                "type": "blast_ring", "x": cx, "y": cy,
                "max_r": r_px, "timer": 0.28, "max_t": 0.28, "col": CYAN
            })
            self.owner.spawn_arrow_sparks(cx, cy, count=10, col=CYAN)

        for other in enemies:
            if math.hypot(other.x - cx, other.y - cy) <= r_px + other.radius:
                if self.explode_true_dmg > 0:
                    apply_true_damage(other, self.explode_true_dmg, damage_texts, (255, 200, 255))
                if self.explode_knockback > 0:
                    ang = math.atan2(other.y - cy, other.x - cx)
                    other.x = max(other.radius, min(WIDTH - other.radius, other.x + math.cos(ang) * self.explode_knockback))
                    other.y = max(other.radius, min(HEIGHT - other.radius, other.y + math.sin(ang) * self.explode_knockback))
                if self.explode_stun > 0:
                    other.apply_stun(self.explode_stun)

    def update(self, dt, enemies, damage_texts):
        self.trail.append((self.x, self.y))
        if len(self.trail) > 6:
            self.trail.pop(0)

        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt

        if self.infinite:
            if self.x < -50 or self.x > WIDTH + 50 or self.y < -50 or self.y > HEIGHT + 50:
                self.life = 0
                return

        for e in enemies:
            if id(e) in self.hit_enemies:
                continue
            if math.hypot(e.x - self.x, e.y - self.y) <= self.radius + e.radius:
                self.hit_enemies.add(id(e))

                if self.grant_stack and self.owner is not None:
                    self.owner.add_stack(1)

                e.take_damage(self.damage, damage_texts, self.color, is_crit=self.is_crit)

                if self.on_hit_true_dmg > 0:
                    apply_true_damage(e, self.on_hit_true_dmg, damage_texts, (255, 220, 255))

                if self.lifesteal > 0 and self.owner is not None:
                    heal_amt = self.damage * self.lifesteal
                    self.owner.hp = min(self.owner.max_hp, self.owner.hp + heal_amt)
                    damage_texts.append(DamageText(self.owner.x, self.owner.y - 15, heal_amt, GREEN))

                if self.stun > 0:
                    e.apply_stun(self.stun)
                if self.slow > 0:
                    e.apply_slow(self.slow)
                if self.knockback > 0:
                    ang = math.atan2(self.vy, self.vx)
                    e.x = max(e.radius, min(WIDTH - e.radius, e.x + math.cos(ang) * self.knockback))
                    e.y = max(e.radius, min(HEIGHT - e.radius, e.y + math.sin(ang) * self.knockback))

                self._trigger_explosion(self.x, self.y, enemies, damage_texts)

                if self.split_90 and self.owner is not None:
                    for offset_ang in (-math.pi / 4, math.pi / 4):
                        new_ang = self.angle + offset_ang
                        sub_arrow = ArrowProjectile(
                            self.x, self.y, new_ang, self.damage * 0.75,
                            max_range=8.0, speed=self.speed, radius=max(5, self.radius - 1),
                            color=self.color, slow=self.slow, owner=self.owner, is_crit=self.is_crit,
                            pierce_count=self.pierce_left,
                            explode_radius=self.explode_radius,
                            explode_true_dmg=self.explode_true_dmg,
                            explode_knockback=self.explode_knockback,
                            explode_stun=self.explode_stun,
                            split_90=False,
                            on_hit_true_dmg=self.on_hit_true_dmg * 0.5
                        )
                        sub_arrow.hit_enemies = set(self.hit_enemies)
                        self.owner.projectiles.append(sub_arrow)
                    self.split_90 = False

                if self.owner is not None and hasattr(self.owner, "spawn_arrow_sparks"):
                    self.owner.spawn_arrow_sparks(self.x, self.y, count=7, col=self.color)

                if self.pierce_left > 0:
                    self.pierce_left -= 1
                else:
                    self.life = 0
                    break

    def draw(self, surface):
        if len(self.trail) > 1:
            for i in range(len(self.trail) - 1):
                ratio = (i + 1) / len(self.trail)
                thick = max(1, int((self.radius * 0.8) * ratio))
                pygame.draw.line(surface, self.color, self.trail[i], self.trail[i + 1], thick)

        ang = self.angle
        cos_a, sin_a = math.cos(ang), math.sin(ang)
        perp = ang + math.pi / 2
        cp, sp = math.cos(perp), math.sin(perp)

        length = 26 if self.infinite else 22
        tail_x = self.x - cos_a * length
        tail_y = self.y - sin_a * length

        pygame.draw.line(surface, self.color, (int(tail_x), int(tail_y)), (int(self.x), int(self.y)), 3)

        f_l = (tail_x - cos_a * 4 + cp * 5, tail_y - sin_a * 4 + sp * 5)
        f_r = (tail_x - cos_a * 4 - cp * 5, tail_y - sin_a * 4 - sp * 5)
        pygame.draw.line(surface, WHITE, (tail_x + cos_a * 4, tail_y + sin_a * 4), f_l, 2)
        pygame.draw.line(surface, WHITE, (tail_x + cos_a * 4, tail_y + sin_a * 4), f_r, 2)

        tip = (self.x + cos_a * 7, self.y + sin_a * 7)
        h_l = (self.x - cos_a * 3 + cp * 5, self.y - sin_a * 3 + sp * 5)
        h_r = (self.x - cos_a * 3 - cp * 5, self.y - sin_a * 3 - sp * 5)
        pygame.draw.polygon(surface, WHITE, [tip, h_l, h_r])
# ================= archer.py (ส่วนที่ 2 / 5) =================
class Archer:
    def __init__(self, x, y, dmg_bonus_pct=0.0, hp_bonus_pct=0.0):
        self.x = x
        self.y = y
        self.radius = 20
        self.lv = 1
        self.tree_dmg_bonus = dmg_bonus_pct

        self.max_hp = 750.0 * (1.0 + hp_bonus_pct)
        self.hp = self.max_hp
        self.max_ep = 250.0
        self.ep = 250.0
        self.base_speed = 215

        self.aa_range = 5 * SCALE
        self.aa_cd = 0.0
        self.aa_base_interval = 0.9
        self.locked_target = None
        self.hit_count = 0
        self.passive_ready = False
        self.invuln_timer = 0.0
        self.cc_immune_timer = 0.0

        self.stacks = 0
        self.max_stacks = 1000
        self.bleed_effects = []

        self.burst_shots_left = 0
        self.burst_timer = 0.0
        self.burst_angle = 0.0

        self.projectiles = []
        self.s1_cd = 0.0

        self.s2_cd = 0.0
        self.s2_aiming = False

        self.s3_cd = 0.0
        self.s3_aiming = False
        self.s3_zones = []

        self.s4_cd = 0.0
        self.s4_aiming = False
        self.s4_active_timer = 0.0
        self.s4_storms = []

        self.anim_time = 0.0
        self.facing_angle = 0.0
        self.bow_draw_amount = 0.0
        self.shoot_recoil_timer = 0.0
        self.effects = []
        self.sparks = []

    def add_stack(self, amount=1):
        if self.stacks < self.max_stacks:
            self.stacks = min(self.max_stacks, self.stacks + amount)

    def get_cdr_seconds(self):
        return (self.stacks // 10) * 0.05

    def get_effective_cd(self, base_cd):
        return max(0.5, base_cd - self.get_cdr_seconds())

    def get_damage_multiplier(self):
        return 1.0 + self.tree_dmg_bonus

    def spawn_arrow_sparks(self, x, y, count=8, col=YELLOW):
        for _ in range(count):
            a = random.uniform(0, math.pi * 2)
            spd = random.uniform(50, 170)
            self.sparks.append({
                "x": x, "y": y,
                "vx": math.cos(a) * spd,
                "vy": math.sin(a) * spd,
                "r": random.randint(2, 4),
                "timer": random.uniform(0.18, 0.35),
                "max_t": 0.35,
                "col": col
            })

    def take_damage(self, amount):
        if self.invuln_timer <= 0:
            self.hp = max(0, self.hp - amount)
            self.invuln_timer = 0.6

    def is_cc_immune(self):
        return self.cc_immune_timer > 0 or self.s4_active_timer > 0

    def apply_stun(self, duration, damage_texts=None):
        if self.is_cc_immune():
            if damage_texts is not None:
                damage_texts.append(DamageText(self.x, self.y - 25, "IMMUNE", YELLOW))
            return
        self.stun_timer = max(getattr(self, "stun_timer", 0.0), duration)
        self.s2_aiming = False
        self.s3_aiming = False
        self.burst_shots_left = 0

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

    def _apply_bleed(self, enemy, true_dmg_per_tick, duration):
        for b in self.bleed_effects:
            if b["enemy"] is enemy:
                b["timer"] = max(b["timer"], duration)
                b["dmg"] = max(b["dmg"], true_dmg_per_tick)
                return
        self.bleed_effects.append({
            "enemy": enemy,
            "dmg": true_dmg_per_tick,
            "timer": duration,
            "tick": 0.5
        })
# ================= archer.py (ส่วนที่ 3 / 5) =================
    def update(self, dt, keys, mouse_pos, enemies, damage_texts):
        mx, my = mouse_pos
        self.anim_time += dt
        self.ep = min(self.max_ep, self.ep + 2.0 * dt)

        for attr in ("invuln_timer", "aa_cd", "s1_cd", "s2_cd", "s3_cd", "s4_cd",
                     "s4_active_timer", "cc_immune_timer", "shoot_recoil_timer"):
            val = getattr(self, attr)
            if val > 0:
                setattr(self, attr, max(0.0, val - dt))

        self.locked_target = self._find_nearest_enemy(enemies, self.aa_range)

        if self.s2_aiming or self.s3_aiming:
            self.facing_angle = math.atan2(my - self.y, mx - self.x)
        elif self.burst_shots_left > 0:
            self.facing_angle = self.burst_angle
        elif self.locked_target is not None:
            self.facing_angle = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
        else:
            self.facing_angle = math.atan2(my - self.y, mx - self.x)

        if self.s2_aiming or self.s3_aiming:
            self.bow_draw_amount = min(1.0, self.bow_draw_amount + 4.5 * dt)
        elif self.shoot_recoil_timer > 0:
            self.bow_draw_amount = 0.0
        elif self.locked_target is not None and self.aa_cd > 0:
            prog = 1.0 - min(1.0, self.aa_cd / max(0.1, self.aa_base_interval))
            self.bow_draw_amount = prog * 0.85
        else:
            self.bow_draw_amount = max(0.0, self.bow_draw_amount - 3.0 * dt)

        speed = self.base_speed * (1.50 if self.s4_active_timer > 0 else 1.0)
        if getattr(self, "slow_timer", 0.0) > 0:
            speed *= 0.5

        move_x = (1 if keys[pygame.K_d] else 0) - (1 if keys[pygame.K_a] else 0)
        move_y = (1 if keys[pygame.K_s] else 0) - (1 if keys[pygame.K_w] else 0)
        self._is_moving = (move_x != 0 or move_y != 0)
        if self._is_moving:
            length = math.hypot(move_x, move_y)
            self.x = max(self.radius, min(WIDTH - self.radius, self.x + (move_x / length) * speed * dt))
            self.y = max(self.radius, min(HEIGHT - self.radius, self.y + (move_y / length) * speed * dt))

        if self.burst_shots_left > 0:
            self.burst_timer -= dt
            if self.burst_timer <= 0:
                self.burst_timer = 0.07
                self.burst_shots_left -= 1
                self.shoot_recoil_timer = 0.1
                base_passive_dmg = (100 + self.lv * 40) * 0.5
                dmg = base_passive_dmg * self.get_damage_multiplier()
                perp_ang = self.burst_angle + math.pi / 2
                offset = 10
                for sign in (-1, 1):
                    ox = self.x + math.cos(perp_ang) * offset * sign
                    oy = self.y + math.sin(perp_ang) * offset * sign
                    self.projectiles.append(
                        ArrowProjectile(ox, oy, self.burst_angle, dmg, max_range=8.0, speed=950,
                                        color=YELLOW, lifesteal=0.25, owner=self, is_crit=True)
                    )
                self.effects.append({"type": "bow_release", "x": self.x, "y": self.y, "ang": self.burst_angle, "timer": 0.16, "max_t": 0.16, "col": YELLOW})

        for p in self.projectiles[:]:
            p.update(dt, enemies, damage_texts)
            if p.life <= 0:
                self.projectiles.remove(p)

        for z in self.s3_zones[:]:
            z["timer"] -= dt
            z["elapsed"] += dt
            z["tick"] -= dt
            r_px = z["radius"] * SCALE

            if z.get("has_pull", False) and not z.get("pulled", False) and z["elapsed"] >= 1.0:
                z["pulled"] = True
                self.effects.append({
                    "type": "blast_ring", "x": z["x"], "y": z["y"],
                    "max_r": r_px, "timer": 0.35, "max_t": 0.35, "col": CYAN
                })
                self.spawn_arrow_sparks(z["x"], z["y"], count=18, col=CYAN)
                for e in enemies:
                    if math.hypot(e.x - z["x"], e.y - z["y"]) <= r_px + e.radius:
                        e.x = z["x"]
                        e.y = z["y"]
                        apply_true_damage(e, 250, damage_texts, (255, 200, 255))
                        e.apply_stun(1.0)
                        if z["slow_dur"] > 0:
                            e.apply_slow(z["slow_dur"])

            if z["tick"] <= 0:
                z["tick"] += 0.5
                tick_dmg = z["tick_dmg"] * self.get_damage_multiplier()
                for e in enemies:
                    if math.hypot(e.x - z["x"], e.y - z["y"]) <= r_px + e.radius:
                        e.take_damage(tick_dmg, damage_texts, CYAN)
                        self.add_stack(1)
                        if z["slow_dur"] > 0:
                            e.apply_slow(z["slow_dur"])
                        if z["bleed_dmg"] > 0:
                            self._apply_bleed(e, z["bleed_dmg"], z["bleed_dur"])

            if z["timer"] <= 0:
                self.s3_zones.remove(z)

        for b in self.bleed_effects[:]:
            target = b["enemy"]
            if target not in enemies or getattr(target, "hp", 1) <= 0:
                self.bleed_effects.remove(b)
                continue
            b["timer"] -= dt
            b["tick"] -= dt
            if b["tick"] <= 0:
                b["tick"] += 0.5
                apply_true_damage(target, b["dmg"], damage_texts, (255, 110, 110))
            if b["timer"] <= 0:
                self.bleed_effects.remove(b)

        for st in self.s4_storms[:]:
            st["timer"] -= dt
            st["spawn_timer"] -= dt
            while st["spawn_timer"] <= 0 and st["arrows_left"] > 0:
                st["spawn_timer"] += st["interval"]
                st["arrows_left"] -= 1
                ang_rand = random.uniform(0, math.pi * 2)
                dist_rand = random.uniform(0, st["area_r"])
                tx = max(30, min(WIDTH - 30, st["x"] + math.cos(ang_rand) * dist_rand))
                ty = max(30, min(HEIGHT - 30, st["y"] + math.sin(ang_rand) * dist_rand))
                st["falling"].append({
                    "x": tx, "y": ty,
                    "start_y": ty - 280,
                    "cur_y": ty - 280,
                    "fall_time": 0.28,
                    "timer": 0.28
                })

            for fa in st["falling"][:]:
                fa["timer"] -= dt
                prog = 1.0 - max(0.0, fa["timer"] / fa["fall_time"])
                fa["cur_y"] = fa["start_y"] + (fa["y"] - fa["start_y"]) * prog

                if fa["timer"] <= 0:
                    st["falling"].remove(fa)
                    hit_r = 1.2 * SCALE
                    hit_candidates = [
                        e for e in enemies
                        if math.hypot(e.x - fa["x"], e.y - fa["y"]) <= hit_r + e.radius
                    ]
                    hit_candidates.sort(key=lambda e: math.hypot(e.x - fa["x"], e.y - fa["y"]))

                    max_hits = 1 + st["pierce"]
                    targets_hit = hit_candidates[:max_hits]
                    dmg_val = st["dmg"] * self.get_damage_multiplier()

                    if targets_hit:
                        for e in targets_hit:
                            self.add_stack(1)
                            e.take_damage(dmg_val, damage_texts, YELLOW, is_crit=True)
                            if st["silence"] > 0:
                                apply_silence(e, st["silence"])

                            if st["explode_r"] > 0:
                                exp_px = st["explode_r"] * SCALE
                                self.effects.append({
                                    "type": "blast_ring", "x": e.x, "y": e.y,
                                    "max_r": exp_px, "timer": 0.25, "max_t": 0.25, "col": ORANGE
                                })
                                for other in enemies:
                                    if math.hypot(other.x - e.x, other.y - e.y) <= exp_px + other.radius:
                                        apply_true_damage(other, st["explode_true_dmg"], damage_texts, (255, 200, 255))

                        self.spawn_arrow_sparks(fa["x"], fa["y"], count=8, col=YELLOW)
                    else:
                        self.spawn_arrow_sparks(fa["x"], fa["y"], count=4, col=WHITE)

            if st["timer"] <= 0 and len(st["falling"]) == 0:
                self.s4_storms.remove(st)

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
# ================= archer.py (ส่วนที่ 4 / 5) =================
    def basic_attack(self, damage_texts, enemies=None):
        if self.aa_cd <= 0 and self.locked_target is not None:
            interval = self.aa_base_interval / (1.20 if self.s4_active_timer > 0 else 1.0)
            self.aa_cd = interval
            self.shoot_recoil_timer = 0.15
            ang = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)

            if self.passive_ready:
                self.passive_ready = False
                self.hit_count = 0
                self.burst_shots_left = 5
                self.burst_timer = 0.0
                self.burst_angle = ang
            else:
                dmg = (150 + self.lv * 50) * self.get_damage_multiplier()
                self.projectiles.append(
                    ArrowProjectile(self.x, self.y, ang, dmg, max_range=5.0, color=WHITE, owner=self)
                )
                self.effects.append({"type": "bow_release", "x": self.x, "y": self.y, "ang": ang, "timer": 0.18, "max_t": 0.18, "col": WHITE})
                self.hit_count += 1
                if self.hit_count >= 4:
                    self.hit_count = 0
                    self.passive_ready = True

    def cast_skill_1(self, enemies):
        if self.s1_cd <= 0 and self.ep >= 25:
            s = self.stacks
            if s <= 74:
                arrow_count, radius_tiles = 3, 6.0
            elif s <= 150:
                arrow_count, radius_tiles = 5, 7.0
            elif s <= 250:
                arrow_count, radius_tiles = 5, 8.0
            elif s <= 350:
                arrow_count, radius_tiles = 7, 8.0
            elif s <= 500:
                arrow_count, radius_tiles = 8, 10.0
            elif s <= 750:
                arrow_count, radius_tiles = 10, 12.0
            else:
                arrow_count, radius_tiles = 15, 15.0

            self.ep -= 25
            self.s1_cd = self.get_effective_cd(10.0)
            self.passive_ready = True
            self.shoot_recoil_timer = 0.2
            dmg = (200 + self.lv * 50) * self.get_damage_multiplier()

            self.effects.append({"type": "volley_ring", "x": self.x, "y": self.y, "timer": 0.28, "max_t": 0.28, "col": ORANGE})
            base_ang = self.facing_angle
            step = (math.pi * 2) / arrow_count
            for i in range(arrow_count):
                ang = base_ang + i * step
                self.projectiles.append(
                    ArrowProjectile(self.x, self.y, ang, dmg, max_range=radius_tiles, speed=900,
                                    color=ORANGE, stun=0.5, owner=self, is_crit=True)
                )

    def start_aim_skill_2(self):
        if self.s2_cd <= 0 and self.ep >= 5:
            self.s2_aiming = True
            self.s3_aiming = False

    def release_skill_2(self, mouse_pos):
        if self.s2_aiming:
            self.s2_aiming = False
            if self.s2_cd <= 0 and self.ep >= 5:
                s = self.stacks
                exp_r = 0.0
                exp_tdmg = 0.0
                exp_kb = 0.0
                exp_stun = 0.0
                pierce = 0
                split_90 = False
                hit_tdmg = 0.0

                if s >= 80:
                    exp_r = 1.5
                    exp_tdmg = 50.0
                if s >= 151:
                    exp_kb = 35.0
                    exp_stun = 1.5
                if s >= 281:
                    exp_r = 2.5
                    exp_tdmg = 120.0
                if s >= 450:
                    pierce = 2
                if s >= 651:
                    split_90 = True
                    hit_tdmg = 600.0
                    exp_tdmg = 200.0

                self.ep -= 5
                self.s2_cd = self.get_effective_cd(7.0)
                self.passive_ready = True
                self.shoot_recoil_timer = 0.25
                mx, my = mouse_pos
                ang = math.atan2(my - self.y, mx - self.x)
                dmg = 350 * self.get_damage_multiplier()

                self.projectiles.append(
                    ArrowProjectile(
                        self.x, self.y, ang, dmg, max_range=None, speed=1150,
                        radius=8, color=CYAN, slow=2.0, knockback=35, owner=self, is_crit=True,
                        pierce_count=pierce, explode_radius=exp_r, explode_true_dmg=exp_tdmg,
                        explode_knockback=exp_kb, explode_stun=exp_stun,
                        split_90=split_90, on_hit_true_dmg=hit_tdmg
                    )
                )
                self.effects.append({"type": "pierce_blast", "x": self.x, "y": self.y, "ang": ang, "timer": 0.3, "max_t": 0.3, "col": CYAN})
                self.spawn_arrow_sparks(self.x + math.cos(ang) * 26, self.y + math.sin(ang) * 26, count=10, col=CYAN)

    def start_aim_skill_3(self):
        if self.s3_cd <= 0 and self.ep >= 35:
            self.s3_aiming = True
            self.s2_aiming = False

    def release_skill_3(self, mouse_pos):
        if self.s3_aiming:
            self.s3_aiming = False
            if self.s3_cd <= 0 and self.ep >= 35:
                s = self.stacks
                if s <= 80:
                    dur, rad, tdmg, slow_d, bleed_d, bleed_t, pull = 3.0, 2.0, 200.0, 0.0, 0.0, 0.0, False
                elif s <= 150:
                    dur, rad, tdmg, slow_d, bleed_d, bleed_t, pull = 3.5, 2.5, 240.0, 0.0, 0.0, 0.0, False
                elif s <= 280:
                    dur, rad, tdmg, slow_d, bleed_d, bleed_t, pull = 4.0, 3.0, 240.0, 1.5, 0.0, 0.0, False
                elif s <= 400:
                    dur, rad, tdmg, slow_d, bleed_d, bleed_t, pull = 5.0, 3.5, 300.0, 1.5, 35.0, 3.0, False
                elif s <= 650:
                    dur, rad, tdmg, slow_d, bleed_d, bleed_t, pull = 5.0, 4.0, 300.0, 2.0, 50.0, 4.0, False
                else:
                    dur, rad, tdmg, slow_d, bleed_d, bleed_t, pull = 5.0, 5.0, 350.0, 2.5, 50.0, 5.0, True

                self.ep -= 35
                self.s3_cd = self.get_effective_cd(15.0)
                self.passive_ready = True
                self.shoot_recoil_timer = 0.25
                mx, my = mouse_pos
                max_r = 6 * SCALE
                dx, dy = mx - self.x, my - self.y
                dist = math.hypot(dx, dy)
                if dist > max_r:
                    tx = self.x + (dx / dist) * max_r
                    ty = self.y + (dy / dist) * max_r
                else:
                    tx, ty = mx, my

                self.s3_zones.append({
                    "x": tx, "y": ty,
                    "timer": dur, "elapsed": 0.0, "tick": 0.0,
                    "radius": rad, "tick_dmg": tdmg,
                    "slow_dur": slow_d,
                    "bleed_dmg": bleed_d, "bleed_dur": bleed_t,
                    "has_pull": pull, "pulled": False
                })
                ang = math.atan2(ty - self.y, tx - self.x)
                self.effects.append({"type": "sky_shot", "x": self.x, "y": self.y, "ang": ang, "timer": 0.3, "max_t": 0.3})
                self.effects.append({"type": "volley_ring", "x": tx, "y": ty, "timer": 0.35, "max_t": 0.35, "col": CYAN})
                self.spawn_arrow_sparks(tx, ty, count=14, col=CYAN)

    def cast_skill_4(self):
        if self.s4_cd <= 0 and self.ep >= 50:
            s = self.stacks
            if s <= 200:
                count, dur, dmg, silence, pierce, exp_r, exp_tdmg = 20, 5.0, 280 + self.lv * 80, 0.0, 0, 0.0, 0.0
            elif s <= 350:
                count, dur, dmg, silence, pierce, exp_r, exp_tdmg = 30, 6.0, 300 + self.lv * 80, 0.75, 0, 0.0, 0.0
            elif s <= 500:
                count, dur, dmg, silence, pierce, exp_r, exp_tdmg = 40, 6.0, 320 + self.lv * 90, 1.25, 0, 0.0, 0.0
            elif s <= 750:
                count, dur, dmg, silence, pierce, exp_r, exp_tdmg = 50, 8.0, 320 + self.lv * 100, 1.25, 1, 0.0, 0.0
            else:
                count, dur, dmg, silence, pierce, exp_r, exp_tdmg = 50, 8.0, 360 + self.lv * 100, 1.5, 2, 2.0, 300.0

            self.ep -= 50
            self.s4_cd = self.get_effective_cd(30.0)
            self.passive_ready = True
            self.shoot_recoil_timer = 0.25

            self.s4_storms.append({
                "x": self.x, "y": self.y,
                "area_r": 9.0 * SCALE,
                "timer": dur,
                "arrows_left": count,
                "interval": dur / max(1, count),
                "spawn_timer": 0.0,
                "dmg": dmg,
                "silence": silence,
                "pierce": pierce,
                "explode_r": exp_r,
                "explode_true_dmg": exp_tdmg,
                "falling": []
            })
            self.effects.append({"type": "volley_ring", "x": self.x, "y": self.y, "timer": 0.4, "max_t": 0.4, "col": YELLOW})
            self.spawn_arrow_sparks(self.x, self.y, count=16, col=YELLOW)
# ================= archer.py (ส่วนที่ 5 / 5) =================
    def _draw_quiver_and_bow(self, surface):
        ang = self.facing_angle
        cos_a, sin_a = math.cos(ang), math.sin(ang)
        perp = ang + math.pi / 2
        cp, sp = math.cos(perp), math.sin(perp)

        back_x = self.x - cos_a * (self.radius - 2) - cp * 7
        back_y = self.y - sin_a * (self.radius - 2) - sp * 7
        q_ang = ang + math.pi + 0.45
        q_cos, q_sin = math.cos(q_ang), math.sin(q_ang)
        q_perp = q_ang + math.pi / 2
        qp_c, qp_s = math.cos(q_perp), math.sin(q_perp)

        q_top = (back_x + q_cos * 16, back_y + q_sin * 16)
        q_bot = (back_x - q_cos * 10, back_y - q_sin * 10)
        pygame.draw.line(surface, (115, 65, 30), q_bot, q_top, 10)
        pygame.draw.line(surface, YELLOW, q_top, (q_top[0] - q_cos * 4, q_top[1] - q_sin * 4), 10)

        fletch_col = YELLOW if self.passive_ready else WHITE
        for f_off in (-4, 0, 4):
            fx_base = q_top[0] + qp_c * f_off
            fy_base = q_top[1] + qp_s * f_off
            fx_tip = fx_base + q_cos * 11
            fy_tip = fy_base + q_sin * 11
            pygame.draw.line(surface, (180, 140, 90), (fx_base, fy_base), (fx_tip, fy_tip), 2)
            pygame.draw.circle(surface, fletch_col, (int(fx_tip), int(fy_tip)), 3)

        bow_cx = self.x + cos_a * (self.radius + 4)
        bow_cy = self.y + sin_a * (self.radius + 4)
        bow_r = 24
        bow_rect = pygame.Rect(int(bow_cx - bow_r), int(bow_cy - bow_r), bow_r * 2, bow_r * 2)

        bow_col = CYAN if self.s2_aiming else (YELLOW if (self.passive_ready or self.s4_active_timer > 0) else (195, 130, 55))
        pygame.draw.arc(surface, bow_col, bow_rect, -ang - 1.15, -ang + 1.15, 4)

        tip_top = (bow_cx + math.cos(ang - 1.15) * bow_r, bow_cy + math.sin(ang - 1.15) * bow_r)
        tip_bot = (bow_cx + math.cos(ang + 1.15) * bow_r, bow_cy + math.sin(ang + 1.15) * bow_r)

        pull_dist = 18 * self.bow_draw_amount
        nock_x = bow_cx - cos_a * (6 + pull_dist)
        nock_y = bow_cy - sin_a * (6 + pull_dist)

        pygame.draw.line(surface, WHITE, tip_top, (nock_x, nock_y), 2)
        pygame.draw.line(surface, WHITE, tip_bot, (nock_x, nock_y), 2)

        if self.bow_draw_amount > 0.15:
            arr_tip = (nock_x + cos_a * 32, nock_y + sin_a * 32)
            arr_col = CYAN if self.s2_aiming else (YELLOW if self.passive_ready else WHITE)
            pygame.draw.line(surface, arr_col, (nock_x, nock_y), arr_tip, 3)
            pygame.draw.circle(surface, arr_col, (int(arr_tip[0]), int(arr_tip[1])), 3)

    def _draw_archer_effects(self, surface):
        for eff in self.effects:
            ratio = max(0.0, eff["timer"] / eff.get("max_t", 0.25))
            etype = eff["type"]
            cx, cy = int(eff["x"]), int(eff["y"])

            if etype == "bow_release":
                r = int(28 + (1.0 - ratio) * 18)
                rect = pygame.Rect(cx - r, cy - r, r * 2, r * 2)
                pygame.draw.arc(surface, eff["col"], rect, -eff["ang"] - 0.7, -eff["ang"] + 0.7, max(1, int(4 * ratio)))

            elif etype == "volley_ring":
                cur_r = int(55 * (1.25 - 0.65 * ratio))
                pygame.draw.circle(surface, eff["col"], (cx, cy), cur_r, max(2, int(6 * ratio)))
                pygame.draw.circle(surface, WHITE, (cx, cy), int(cur_r * 0.65), max(1, int(3 * ratio)))

            elif etype == "blast_ring":
                cur_r = int(eff["max_r"] * (1.0 - 0.45 * ratio))
                pygame.draw.circle(surface, eff["col"], (cx, cy), max(4, cur_r), max(2, int(5 * ratio)))

            elif etype == "pierce_blast":
                ang = eff["ang"]
                for idx_r, dist_off in enumerate((22, 38)):
                    bx = cx + math.cos(ang) * (dist_off + (1.0 - ratio) * 20)
                    by = cy + math.sin(ang) * (dist_off + (1.0 - ratio) * 20)
                    perp = ang + math.pi / 2
                    hw = (22 - idx_r * 6) * ratio
                    p1 = (bx + math.cos(perp) * hw, by + math.sin(perp) * hw)
                    p2 = (bx - math.cos(perp) * hw, by - math.sin(perp) * hw)
                    pygame.draw.line(surface, eff["col"], p1, p2, max(2, int(5 * ratio)))

            elif etype == "sky_shot":
                ang = eff["ang"]
                ex = cx + math.cos(ang) * 45
                ey = cy + math.sin(ang) * 45 - int((1.0 - ratio) * 70)
                pygame.draw.line(surface, CYAN, (cx, cy), (ex, ey), max(2, int(5 * ratio)))

        for sp in self.sparks:
            ratio = max(0.0, sp["timer"] / sp["max_t"])
            pygame.draw.circle(surface, sp["col"], (int(sp["x"]), int(sp["y"])), max(1, int(sp["r"] * ratio)))

    def draw(self, surface, mouse_pos):
        mx, my = mouse_pos

        pygame.draw.circle(surface, (55, 65, 55), (int(self.x), int(self.y)), int(self.aa_range), 1)
        if self.locked_target is not None:
            pygame.draw.circle(surface, YELLOW, (int(self.locked_target.x), int(self.locked_target.y)),
                               self.locked_target.radius + 5, 1)

        if self.s2_aiming:
            ang = math.atan2(my - self.y, mx - self.x)
            ex = self.x + math.cos(ang) * 1500
            ey = self.y + math.sin(ang) * 1500
            pygame.draw.line(surface, CYAN, (int(self.x), int(self.y)), (int(ex), int(ey)), 2)

        if self.s3_aiming:
            max_r = int(6 * SCALE)
            if self.stacks <= 80:
                preview_rad = 2.0
            elif self.stacks <= 150:
                preview_rad = 2.5
            elif self.stacks <= 280:
                preview_rad = 3.0
            elif self.stacks <= 400:
                preview_rad = 3.5
            elif self.stacks <= 650:
                preview_rad = 4.0
            else:
                preview_rad = 5.0
            aoe_r = int(preview_rad * SCALE)

            pygame.draw.circle(surface, (40, 100, 180), (int(self.x), int(self.y)), max_r, 1)

            dx, dy = mx - self.x, my - self.y
            dist = math.hypot(dx, dy)
            if dist > max_r:
                aim_x = self.x + (dx / dist) * max_r
                aim_y = self.y + (dy / dist) * max_r
            else:
                aim_x, aim_y = mx, my

            pygame.draw.line(surface, (60, 140, 200), (int(self.x), int(self.y)), (int(aim_x), int(aim_y)), 1)
            pygame.draw.circle(surface, CYAN, (int(aim_x), int(aim_y)), aoe_r, 2)
            pygame.draw.circle(surface, BLUE, (int(aim_x), int(aim_y)), int(aoe_r * 0.6), 1)

        for z in self.s3_zones:
            zx, zy = int(z["x"]), int(z["y"])
            r_px = int(z["radius"] * SCALE)
            pygame.draw.circle(surface, (60, 160, 255), (zx, zy), r_px, 2)
            pygame.draw.circle(surface, (140, 230, 255), (zx, zy), int(r_px * ((self.anim_time * 1.5) % 1.0)), 1)
            for _ in range(8):
                rx = zx + random.randint(-r_px + 8, r_px - 8)
                ry = zy + random.randint(-r_px + 8, r_px - 8)
                pygame.draw.line(surface, CYAN, (rx, ry - 16), (rx, ry + 5), 2)
                pygame.draw.circle(surface, WHITE, (rx, ry + 5), 2)

        for st in self.s4_storms:
            pygame.draw.circle(surface, (120, 110, 40), (int(st["x"]), int(st["y"])), int(st["area_r"]), 1)
            for fa in st["falling"]:
                fx, fy = int(fa["x"]), int(fa["y"])
                cy = int(fa["cur_y"])
                pygame.draw.circle(surface, (255, 80, 80), (fx, fy), 14, 1)
                pygame.draw.line(surface, YELLOW, (fx, cy - 28), (fx, cy), 3)
                pygame.draw.polygon(surface, WHITE, [(fx, cy + 5), (fx - 4, cy - 3), (fx + 4, cy - 3)])

        self._draw_archer_effects(surface)

        for p in self.projectiles:
            p.draw(surface)

        if self.is_cc_immune():
            spin = self.anim_time * 8.0
            rect = pygame.Rect(int(self.x - self.radius - 8), int(self.y - self.radius - 8),
                               (self.radius + 8) * 2, (self.radius + 8) * 2)
            pygame.draw.arc(surface, CYAN, rect, spin, spin + 2.2, 3)
            pygame.draw.arc(surface, GREEN, rect, spin + math.pi, spin + math.pi + 2.2, 3)

        atk_prog = (1.0 - (self.shoot_recoil_timer / 0.25)) if self.shoot_recoil_timer > 0 else (0.5 if self.burst_shots_left > 0 else 0.0)
        pose = "charge" if (self.s2_aiming or self.s3_aiming) else ("ult" if len(self.s4_storms) > 0 else None)
        draw_chibi_hero_model(
            surface, self, "ARCHER", self.facing_angle,
            is_moving=getattr(self, "_is_moving", False),
            attack_prog=atk_prog, skill_pose=pose
        )


        stack_txt = font_sm.render(f"STACK: {self.stacks}/1000", True, CYAN)
        surface.blit(stack_txt, (self.x - stack_txt.get_width() // 2, self.y - 58))

        if self.passive_ready:
            p_txt = font_sm.render("PASSIVE READY!", True, YELLOW)
            surface.blit(p_txt, (self.x - p_txt.get_width() // 2, self.y - 42))
        else:
            for i in range(4):
                dot_col = YELLOW if i < self.hit_count else GRAY
                pygame.draw.circle(surface, dot_col, (int(self.x - 15 + i * 10), int(self.y - self.radius - 12)), 4)

