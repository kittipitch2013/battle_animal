# ================= portal.py (ส่วนที่ 1 / 7) =================
import pygame
import math
import random
from settings import *
from hero_model_system import draw_chibi_hero_model

SCALE = globals().get("SCALE", 40)
WIDTH = globals().get("WIDTH", 1280)
HEIGHT = globals().get("HEIGHT", 720)
WHITE = globals().get("WHITE", (255, 255, 255))
BLACK = globals().get("BLACK", (0, 0, 0))
CYAN = globals().get("CYAN", (50, 225, 245))
ORANGE = globals().get("ORANGE", (255, 145, 40))
PURPLE = globals().get("PURPLE", (180, 80, 250))
YELLOW = globals().get("YELLOW", (250, 215, 60))
RED = globals().get("RED", (230, 60, 60))
GOLD_BRIGHT = globals().get("GOLD_BRIGHT", (255, 225, 105))

try:
    from main import DamageText
except Exception:
    class DamageText:
        def __init__(self, x, y, amount, color=WHITE, is_crit=False):
            self.x, self.y, self.amount, self.color, self.is_crit = x, y, amount, color, is_crit
            self.timer = 0.75
        def update(self, dt): self.y -= 40 * dt; self.timer -= dt
        def draw(self, surface): pass


class DimensionalOrb:
    def __init__(self, x, y, angle, damage, max_range=6.5, speed=780, owner=None, boosted=False):
        self.x = float(x)
        self.y = float(y)
        self.angle = angle
        self.speed = speed
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.damage = float(damage) * (1.30 if boosted else 1.0)
        self.radius = 12 if boosted else 8
        self.owner = owner
        self.life = (max_range * SCALE) / max(1.0, speed)
        self.warped = boosted

    def update(self, dt, enemies, damage_texts):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt

        if self.owner is not None and not self.warped and len(self.owner.portals) == 2:
            g1, g2 = self.owner.portals[0], self.owner.portals[1]
            for src, dst in ((g1, g2), (g2, g1)):
                if math.hypot(self.x - src["x"], self.y - src["y"]) <= src["r"]:
                    self.x, self.y = dst["x"], dst["y"]
                    self.warped = True
                    self.radius = 13
                    self.damage *= 1.30
                    self.life += (6.5 * SCALE) / max(1.0, self.speed)
                    self.owner.spawn_sparks(self.x, self.y, count=8, col=GOLD_BRIGHT)
                    break

        for e in enemies:
            if math.hypot(e.x - self.x, e.y - self.y) <= self.radius + getattr(e, "radius", 16):
                col = GOLD_BRIGHT if self.warped else CYAN
                e.take_damage(self.damage, damage_texts, col, is_crit=self.warped, dmg_type="magic")
                if self.owner is not None:
                    self.owner.spawn_sparks(self.x, self.y, count=6, col=col)
                self.life = 0
                break

    def draw(self, surface):
        ix, iy = int(self.x), int(self.y)
        col = GOLD_BRIGHT if self.warped else CYAN
        pygame.draw.circle(surface, col, (ix, iy), self.radius)
        pygame.draw.circle(surface, WHITE, (ix, iy), max(3, self.radius - 4))
# ================= portal.py (ส่วนที่ 2 / 7) =================
class ReflectionBolt:
    def __init__(self, x, y, angle, damage, level=1, owner=None, is_split=False, max_range=9.5, speed=960):
        self.x = float(x)
        self.y = float(y)
        self.angle = angle
        self.speed = speed
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.damage = float(damage)
        self.level = level
        self.owner = owner
        self.is_split = is_split
        self.radius = 7 if is_split else 10
        self.life = (max_range * SCALE) / max(1.0, speed)
        self.through_portal = False
        self.hit_something = False

    def _spawn_split_bolts(self, origin_x, origin_y, through_portal=False):
        if self.owner is None:
            return
        mult = self.owner.get_damage_multiplier()
        split_dmg = (200 + self.level * 40) * mult * (1.30 if through_portal else 1.0)
        for offset in (-0.48, 0.0, 0.48):
            bolt = ReflectionBolt(
                origin_x, origin_y, self.angle + offset,
                split_dmg, level=self.level, owner=self.owner,
                is_split=True, max_range=7.5, speed=920
            )
            if through_portal:
                bolt.through_portal = True
                bolt.radius = 9
            self.owner.projectiles.append(bolt)

    def update(self, dt, enemies, damage_texts):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt

        if not self.is_split and not self.through_portal and self.owner is not None and len(self.owner.portals) > 0:
            portals = self.owner.portals
            for idx, g_src in enumerate(portals):
                if math.hypot(self.x - g_src["x"], self.y - g_src["y"]) <= g_src["r"] + 6:
                    self.through_portal = True
                    self.hit_something = True
                    self.owner.s1_cd = max(0.0, self.owner.s1_cd - 2.0)

                    g_dst = portals[1 - idx] if len(portals) == 2 else g_src
                    self.owner.spawn_sparks(g_dst["x"], g_dst["y"], count=12, col=GOLD_BRIGHT)
                    self.owner.effects.append({
                        "type": "rift_pop", "x": g_dst["x"], "y": g_dst["y"],
                        "col": GOLD_BRIGHT, "max_r": 1.6 * SCALE, "timer": 0.28, "max_t": 0.28
                    })
                    self._spawn_split_bolts(g_dst["x"], g_dst["y"], through_portal=True)
                    self.life = 0
                    return

        for e in enemies:
            if math.hypot(e.x - self.x, e.y - self.y) <= self.radius + getattr(e, "radius", 16):
                self.hit_something = True
                if not self.is_split:
                    e.take_damage(self.damage, damage_texts, CYAN, is_crit=True, dmg_type="magic")
                    if hasattr(e, "apply_stun"):
                        e.apply_stun(1.5)
                    self._spawn_split_bolts(self.x, self.y, through_portal=False)
                else:
                    col = GOLD_BRIGHT if self.through_portal else PURPLE
                    e.take_damage(self.damage, damage_texts, col, is_crit=self.through_portal, dmg_type="magic")
                    e.silence_timer = max(getattr(e, "silence_timer", 0.0), 1.0)

                if self.owner is not None:
                    self.owner.spawn_sparks(self.x, self.y, count=8, col=CYAN)
                self.life = 0
                return

        if self.life <= 0 and not self.is_split and not self.hit_something and self.owner is not None:
            aoe_r = 1.5 * SCALE
            miss_dmg = 250.0 * self.owner.get_damage_multiplier()
            for e in enemies:
                if math.hypot(e.x - self.x, e.y - self.y) <= aoe_r + getattr(e, "radius", 16):
                    e.take_damage(miss_dmg, damage_texts, ORANGE, dmg_type="magic")
                    if hasattr(e, "apply_stun"):
                        e.apply_stun(1.0)
            self.owner.effects.append({
                "type": "rift_pop", "x": self.x, "y": self.y,
                "col": ORANGE, "max_r": aoe_r, "timer": 0.35, "max_t": 0.35
            })
            self.owner.spawn_sparks(self.x, self.y, count=12, col=ORANGE)

    def draw(self, surface):
        ix, iy = int(self.x), int(self.y)
        col = GOLD_BRIGHT if self.through_portal else (PURPLE if self.is_split else CYAN)
        tail_x = int(self.x - math.cos(self.angle) * (16 if self.is_split else 24))
        tail_y = int(self.y - math.sin(self.angle) * (16 if self.is_split else 24))
        pygame.draw.line(surface, col, (tail_x, tail_y), (ix, iy), max(3, self.radius))
        pygame.draw.circle(surface, col, (ix, iy), self.radius)
        pygame.draw.circle(surface, WHITE, (ix, iy), max(3, self.radius - 4))
# ================= portal.py (ส่วนที่ 3 / 7) =================
class Portal:
    def __init__(self, x, y, dmg_bonus_pct=0.0, hp_bonus_pct=0.0):
        self.x = float(x)
        self.y = float(y)
        self.radius = 19
        self.lv = 1
        self.tree_dmg_bonus = dmg_bonus_pct

        self.max_hp = 750.0 * (1.0 + hp_bonus_pct)
        self.hp = self.max_hp
        self.max_ep = 340.0
        self.ep = 340.0
        self.base_speed = 210

        self.s1_ep = 20
        self.s2_ep = 25
        self.s3_ep = 40
        self.s4_ep = 80

        self.aa_range = 6.5 * SCALE
        self.aa_cd = 0.0
        self.locked_target = None

        self.s1_cd = 0.0
        self.s2_cd = 0.0
        self.s3_cd = 0.0
        self.s4_cd = 0.0

        self.portal_stacks = 0
        self.portals = []
        self.warp_cooldowns = {}
        self.warp_buff_timer = 0.0

        self.black_holes = []
        self.ult_state = None
        self.ult_shield = 0.0

        self.projectiles = []
        self.beams = []
        self.effects = []
        self.sparks = []
        self.anim_time = 0.0
        self.facing_angle = 0.0

    def get_damage_multiplier(self):
        return 1.0 + self.tree_dmg_bonus

    def add_portal_stacks(self, amount):
        self.portal_stacks = min(20, self.portal_stacks + int(amount))

    def spawn_sparks(self, x, y, count=8, col=CYAN):
        for _ in range(count):
            a = random.uniform(0, math.pi * 2)
            spd = random.uniform(55, 175)
            self.sparks.append({
                "x": x, "y": y, "vx": math.cos(a) * spd, "vy": math.sin(a) * spd,
                "r": random.randint(2, 4), "timer": 0.28, "max_t": 0.28, "col": col
            })

    def take_damage(self, amount):
        if self.ult_shield > 0:
            absorbed = min(self.ult_shield, amount)
            self.ult_shield -= absorbed
            amount -= absorbed
        if amount > 0:
            self.hp = max(0, self.hp - amount)

    def _find_nearest_enemy(self, enemies, max_range):
        nearest, min_d = None, max_range
        for e in enemies:
            d = math.hypot(e.x - self.x, e.y - self.y)
            if d <= min_d:
                min_d, nearest = d, e
        return nearest

    def _collect_allies(self):
        allies = []
        seen = set()
        for attr in ("_cached_minions", "allies", "summons", "minions", "active_minions"):
            lst = getattr(self, attr, None)
            if isinstance(lst, (list, tuple)):
                for unit in lst:
                    if unit is not None and unit is not self and id(unit) not in seen and getattr(unit, "hp", 1) > 0:
                        seen.add(id(unit))
                        allies.append(unit)
        return allies
# ================= portal.py (ส่วนที่ 4 / 7) =================
    def _update_portals_and_warps(self, dt, enemies):
        for uid in list(self.warp_cooldowns.keys()):
            self.warp_cooldowns[uid] -= dt
            if self.warp_cooldowns[uid] <= 0:
                del self.warp_cooldowns[uid]

        for g in self.portals[:]:
            g["timer"] -= dt
            if g["timer"] <= 0:
                self.portals.remove(g)

        allies = self._collect_allies()
        for al in allies:
            bt = getattr(al, "portal_buff_timer", 0.0)
            if bt > 0:
                al.portal_buff_timer = max(0.0, bt - dt)
                if al.portal_buff_timer <= 0 and hasattr(al, "_portal_orig_spd"):
                    al.speed = al._portal_orig_spd

        if len(self.portals) == 2:
            g1, g2 = self.portals[0], self.portals[1]

            if id(self) not in self.warp_cooldowns:
                for src, dst, col in ((g1, g2, ORANGE), (g2, g1, CYAN)):
                    if math.hypot(self.x - src["x"], self.y - src["y"]) <= src["r"]:
                        self.x, self.y = float(dst["x"]), float(dst["y"])
                        self.warp_cooldowns[id(self)] = 1.0
                        self.warp_buff_timer = 2.5
                        self.add_portal_stacks(5)
                        self.effects.append({"type": "rift_pop", "x": self.x, "y": self.y, "col": col, "max_r": 1.6 * SCALE, "timer": 0.3, "max_t": 0.3})
                        self.spawn_sparks(self.x, self.y, count=12, col=col)
                        break

            for al in allies:
                if id(al) in self.warp_cooldowns:
                    continue
                for src, dst in ((g1, g2), (g2, g1)):
                    if math.hypot(al.x - src["x"], al.y - src["y"]) <= src["r"] + getattr(al, "radius", 12):
                        al.x, al.y = float(dst["x"]), float(dst["y"])
                        self.warp_cooldowns[id(al)] = 1.0
                        self.add_portal_stacks(2)
                        if getattr(al, "portal_buff_timer", 0.0) <= 0 and hasattr(al, "speed"):
                            al._portal_orig_spd = al.speed
                            al.speed *= 1.40
                        al.portal_buff_timer = 2.5
                        al.portal_dmg_boost = 1.30
                        self.spawn_sparks(al.x, al.y, count=8, col=GOLD_BRIGHT)
                        break

            for e in enemies:
                if id(e) in self.warp_cooldowns:
                    continue
                for src, dst in ((g1, g2), (g2, g1)):
                    if math.hypot(e.x - src["x"], e.y - src["y"]) <= src["r"] + getattr(e, "radius", 16):
                        e.x, e.y = float(dst["x"]), float(dst["y"])
                        self.warp_cooldowns[id(e)] = 1.0
                        self.add_portal_stacks(1)
                        if hasattr(e, "apply_slow"):
                            e.apply_slow(0.5, 1.5)
                        else:
                            e.slow_timer = max(getattr(e, "slow_timer", 0.0), 1.5)
                        self.spawn_sparks(e.x, e.y, count=8, col=PURPLE)
                        break

    def _update_black_holes(self, dt, enemies, damage_texts):
        for bh in self.black_holes[:]:
            bh["timer"] += dt
            prog = min(1.0, bh["timer"] / bh["duration"])
            cur_inner = (1.5 * SCALE) + (bh["max_inner"] - 1.5 * SCALE) * prog
            cur_outer = (1.5 * SCALE) + (bh["max_outer"] - 1.5 * SCALE) * prog
            bh["cur_inner"] = cur_inner
            bh["cur_outer"] = cur_outer

            for e in enemies:
                d = math.hypot(e.x - bh["x"], e.y - bh["y"])
                er = getattr(e, "radius", 16)
                if d <= cur_inner + er:
                    if d > 8.0:
                        ang_in = math.atan2(bh["y"] - e.y, bh["x"] - e.x)
                        e.x += math.cos(ang_in) * 185.0 * dt
                        e.y += math.sin(ang_in) * 185.0 * dt
                    if hasattr(e, "apply_slow"):
                        e.apply_slow(0.6, 0.25)
                elif d <= cur_outer + er:
                    if hasattr(e, "apply_slow"):
                        e.apply_slow(0.6, 0.25)
                    else:
                        e.slow_timer = max(getattr(e, "slow_timer", 0.0), 0.25)

            if bh["timer"] >= bh["duration"]:
                outer_dmg = 400.0 * self.get_damage_multiplier()
                for e in enemies:
                    d = math.hypot(e.x - bh["x"], e.y - bh["y"])
                    er = getattr(e, "radius", 16)
                    if d <= bh["max_inner"] + er:
                        is_boss = getattr(e, "is_boss", False) or getattr(e, "max_hp", 0) >= 5000
                        if is_boss:
                            boss_cut = max(1.0, e.hp * 0.50)
                            e.take_damage(boss_cut, damage_texts, GOLD_BRIGHT, is_crit=True, dmg_type="true")
                        else:
                            e.take_damage(max(e.hp + 9999, 99999), damage_texts, PURPLE, is_crit=True, dmg_type="true")
                            e.hp = 0
                    elif d <= bh["max_outer"] + er:
                        e.take_damage(outer_dmg, damage_texts, CYAN, dmg_type="magic")

                self.effects.append({
                    "type": "rift_pop", "x": bh["x"], "y": bh["y"],
                    "col": PURPLE, "max_r": bh["max_outer"], "timer": 0.45, "max_t": 0.45
                })
                self.spawn_sparks(bh["x"], bh["y"], count=22, col=PURPLE)
                self.black_holes.remove(bh)
# ================= portal.py (ส่วนที่ 5 / 7) =================
    def _seg_circle_hit(self, p1, p2, cx, cy, r):
        vx, vy = p2[0] - p1[0], p2[1] - p1[1]
        l2 = vx * vx + vy * vy
        if l2 <= 1e-4:
            return math.hypot(cx - p1[0], cy - p1[1]) <= r, p1
        t = max(0.0, min(1.0, ((cx - p1[0]) * vx + (cy - p1[1]) * vy) / l2))
        px, py = p1[0] + t * vx, p1[1] + t * vy
        return math.hypot(cx - px, cy - py) <= r, (px, py)

    def _update_ult_channel(self, dt, mx, my, enemies, damage_texts):
        st = self.ult_state
        if st is None:
            return

        self.stun_timer = 0.0
        self.slow_timer = 0.0
        self.stun_immune_timer = max(getattr(self, "stun_immune_timer", 0.0), 0.2)

        if math.hypot(mx - self.x, my - self.y) > 4:
            st["angle"] = math.atan2(my - self.y, mx - self.x)
        self.facing_angle = st["angle"]

        ang = st["angle"]
        beam_len = 10.0 * SCALE
        ex = self.x + math.cos(ang) * beam_len
        ey = self.y + math.sin(ang) * beam_len

        segments = [((self.x, self.y), (ex, ey), CYAN)]

        if len(self.portals) == 2:
            g1, g2 = self.portals[0], self.portals[1]
            for g_src, g_dst in ((g1, g2), (g2, g1)):
                hit_g, _ = self._seg_circle_hit((self.x, self.y), (ex, ey), g_src["x"], g_src["y"], g_src["r"] + 14)
                if hit_g:
                    for v_off in (-0.45, 0.45):
                        vang = ang + v_off
                        vx2 = g_dst["x"] + math.cos(vang) * beam_len
                        vy2 = g_dst["y"] + math.sin(vang) * beam_len
                        segments.append(((g_dst["x"], g_dst["y"]), (vx2, vy2), GOLD_BRIGHT))

                        b_ang = vang + (0.95 if v_off > 0 else -0.95)
                        bx3 = vx2 + math.cos(b_ang) * (beam_len * 0.65)
                        by3 = vy2 + math.sin(b_ang) * (beam_len * 0.65)
                        segments.append(((vx2, vy2), (bx3, by3), PURPLE))
                    break

        st["segments"] = segments
        st["timer"] -= dt
        st["tick_timer"] -= dt

        if st["tick_timer"] <= 0 and st["hits_left"] > 0:
            st["tick_timer"] += 0.5
            st["hits_left"] -= 1
            tick_dmg = (150.0 + self.lv * 30.0) * self.get_damage_multiplier()
            hit_set = set()
            for p1, p2, _ in segments:
                for e in enemies:
                    if id(e) in hit_set:
                        continue
                    is_hit, _ = self._seg_circle_hit(p1, p2, e.x, e.y, getattr(e, "radius", 16) + 26)
                    if is_hit:
                        hit_set.add(id(e))
                        e.take_damage(tick_dmg, damage_texts, GOLD_BRIGHT, is_crit=True, dmg_type="magic")
                        if hasattr(e, "apply_slow"):
                            e.apply_slow(0.5, 1.0)
                        else:
                            e.slow_timer = max(getattr(e, "slow_timer", 0.0), 1.0)

        if st["timer"] <= 0:
            self.ult_state = None
            self.ult_shield = 0.0

    def update(self, dt, keys, mouse_pos, enemies, damage_texts):
        mx, my = mouse_pos
        self.anim_time += dt
        self.ep = min(self.max_ep, self.ep + 3.0 * dt)

        for attr in ("aa_cd", "s1_cd", "s2_cd", "s3_cd", "s4_cd", "warp_buff_timer"):
            val = getattr(self, attr)
            if val > 0:
                setattr(self, attr, max(0.0, val - dt))

        self._update_portals_and_warps(dt, enemies)
        self._update_black_holes(dt, enemies, damage_texts)

        if self.ult_state is not None:
            self._update_ult_channel(dt, mx, my, enemies, damage_texts)
            self._is_moving = False
        else:
            self.locked_target = self._find_nearest_enemy(enemies, self.aa_range)
            if self.locked_target is not None:
                self.facing_angle = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
            else:
                self.facing_angle = math.atan2(my - self.y, mx - self.x)

            speed = self.base_speed * (1.40 if self.warp_buff_timer > 0 else 1.0)
            if getattr(self, "slow_timer", 0.0) > 0:
                speed *= 0.5
            move_x = (1 if keys[pygame.K_d] else 0) - (1 if keys[pygame.K_a] else 0)
            move_y = (1 if keys[pygame.K_s] else 0) - (1 if keys[pygame.K_w] else 0)
            self._is_moving = (move_x != 0 or move_y != 0)
            if self._is_moving:
                ln = math.hypot(move_x, move_y)
                self.x = max(self.radius, min(WIDTH - self.radius, self.x + (move_x / ln) * speed * dt))
                self.y = max(self.radius, min(HEIGHT - self.radius, self.y + (move_y / ln) * speed * dt))

        for p in self.projectiles[:]:
            p.update(dt, enemies, damage_texts)
            if p.life <= 0:
                self.projectiles.remove(p)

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
# ================= portal.py (ส่วนที่ 6 / 7) =================
    def basic_attack(self, damage_texts, enemies=None):
        if self.ult_state is not None:
            return
        if self.aa_cd <= 0 and self.locked_target is not None:
            self.aa_cd = 0.78
            ang = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
            dmg = (130 + self.lv * 40) * self.get_damage_multiplier()
            boosted = (self.warp_buff_timer > 0)
            self.projectiles.append(
                DimensionalOrb(self.x, self.y, ang, dmg, max_range=6.5, owner=self, boosted=boosted)
            )

    def cast_skill_1(self, target_pos, enemies=None, damage_texts=None):
        if self.s1_cd <= 0 and self.ep >= self.s1_ep:
            self.ep -= self.s1_ep
            self.s1_cd = 2.0
            tx, ty = float(target_pos[0]), float(target_pos[1])

            if len(self.portals) >= 2:
                removed = self.portals.pop(0)
                self.spawn_sparks(removed["x"], removed["y"], count=6, col=PURPLE)

            gate_col = CYAN if len(self.portals) == 0 else ORANGE
            self.portals.append({
                "x": tx, "y": ty,
                "r": 1.5 * SCALE,
                "timer": 20.0,
                "col": gate_col
            })
            self.effects.append({
                "type": "rift_pop", "x": tx, "y": ty,
                "col": gate_col, "max_r": 1.5 * SCALE, "timer": 0.3, "max_t": 0.3
            })
            self.spawn_sparks(tx, ty, count=10, col=gate_col)

    def cast_skill_2(self, target_pos, enemies=None, damage_texts=None):
        if self.s2_cd <= 0 and self.ep >= self.s2_ep:
            self.ep -= self.s2_ep
            self.s2_cd = 5.0
            tx, ty = target_pos
            ang = math.atan2(ty - self.y, tx - self.x)
            self.facing_angle = ang
            dmg = (450.0 + self.lv * 50.0) * self.get_damage_multiplier()
            if self.warp_buff_timer > 0:
                dmg *= 1.30
            self.projectiles.append(
                ReflectionBolt(self.x, self.y, ang, dmg, level=self.lv, owner=self, is_split=False, max_range=9.5)
            )
            self.spawn_sparks(self.x, self.y, count=8, col=CYAN)

    def cast_skill_3(self, target_pos=None, enemies=None, damage_texts=None):
        if self.s3_cd <= 0 and self.ep >= self.s3_ep and len(self.portals) > 0:
            self.ep -= self.s3_ep
            self.s3_cd = 12.0

            stacks_used = self.portal_stacks
            self.portal_stacks = 0

            inner_tiles = min(5.0, 2.5 + stacks_used * 0.125)
            outer_tiles = min(7.0, inner_tiles + 2.0)

            for g in self.portals:
                self.black_holes.append({
                    "x": g["x"], "y": g["y"],
                    "timer": 0.0,
                    "duration": 3.0,
                    "cur_inner": 1.5 * SCALE,
                    "cur_outer": 1.5 * SCALE,
                    "max_inner": inner_tiles * SCALE,
                    "max_outer": outer_tiles * SCALE,
                })
                self.spawn_sparks(g["x"], g["y"], count=14, col=PURPLE)

            self.portals.clear()

    def cast_skill_4(self, target_pos, enemies=None, damage_texts=None):
        if self.s4_cd <= 0 and self.ep >= self.s4_ep and self.ult_state is None:
            self.ep -= self.s4_ep
            self.s4_cd = 30.0
            tx, ty = target_pos
            ang = math.atan2(ty - self.y, tx - self.x)
            self.facing_angle = ang

            self.ult_shield = 500.0 + self.lv * 100.0
            self.ult_state = {
                "angle": ang,
                "timer": 5.0,
                "tick_timer": 0.0,
                "hits_left": 10,
                "segments": []
            }
            self.spawn_sparks(self.x, self.y, count=18, col=GOLD_BRIGHT)
# ================= portal.py (ส่วนที่ 7 / 7) =================
    def _draw_weapons(self, surface):
        ix, iy = int(self.x), int(self.y)
        spin = self.anim_time * 4.5
        pygame.draw.circle(surface, CYAN, (ix, iy), self.radius + 10, 2)
        for k in range(3):
            a = spin + k * (2 * math.pi / 3)
            ox = ix + math.cos(a) * (self.radius + 10)
            oy = iy + math.sin(a) * (self.radius + 10)
            pygame.draw.circle(surface, GOLD_BRIGHT, (int(ox), int(oy)), 3)

        ca, sa = math.cos(self.facing_angle), math.sin(self.facing_angle)
        sx, sy = ix + ca * 26, iy + sa * 26
        pygame.draw.line(surface, GOLD_BRIGHT, (ix, iy), (int(sx), int(sy)), 4)
        pygame.draw.circle(surface, CYAN, (int(sx), int(sy)), 7)
        pygame.draw.circle(surface, WHITE, (int(sx), int(sy)), 4)

    def _draw_effects(self, surface):
        if len(self.portals) == 2:
            pygame.draw.line(
                surface, PURPLE,
                (int(self.portals[0]["x"]), int(self.portals[0]["y"])),
                (int(self.portals[1]["x"]), int(self.portals[1]["y"])), 2
            )

        for idx, gate in enumerate(self.portals):
            gx, gy, gr = int(gate["x"]), int(gate["y"]), int(gate["r"])
            col = gate.get("col", CYAN if idx == 0 else ORANGE)
            pygame.draw.circle(surface, col, (gx, gy), gr, 4)
            pygame.draw.circle(surface, WHITE, (gx, gy), int(gr * 0.65), 2)

        for bh in self.black_holes:
            bx, by = int(bh["x"]), int(bh["y"])
            r_out = int(bh["cur_outer"])
            r_in = int(bh["cur_inner"])
            pygame.draw.circle(surface, CYAN, (bx, by), r_out, 2)
            pygame.draw.circle(surface, PURPLE, (bx, by), r_in, 4)
            pygame.draw.circle(surface, (20, 10, 35), (bx, by), max(10, int(r_in * 0.45)))
            pygame.draw.circle(surface, GOLD_BRIGHT, (bx, by), max(10, int(r_in * 0.45)), 2)

        if self.ult_state is not None:
            pulse = 1.0 + 0.15 * math.sin(self.anim_time * 28.0)
            for p1, p2, col in self.ult_state.get("segments", []):
                pygame.draw.line(surface, col, p1, p2, max(6, int(20 * pulse)))
                pygame.draw.line(surface, WHITE, p1, p2, max(2, int(8 * pulse)))

        for eff in self.effects:
            ratio = max(0.0, eff["timer"] / eff.get("max_t", 0.3))
            base_r = eff.get("max_r", 90)
            r = int(base_r * (1.15 - 0.45 * ratio))
            pygame.draw.circle(surface, eff["col"], (int(eff["x"]), int(eff["y"])), max(4, r), max(2, int(4 * ratio)))

        for sp in self.sparks:
            ratio = max(0.0, sp["timer"] / sp["max_t"])
            pygame.draw.circle(surface, sp["col"], (int(sp["x"]), int(sp["y"])), max(1, int(sp["r"] * ratio)))

    def draw(self, surface, mouse_pos):
        ix, iy = int(self.x), int(self.y)
        pygame.draw.circle(surface, (55, 70, 95), (ix, iy), int(self.aa_range), 1)
        if self.locked_target is not None:
            pygame.draw.circle(surface, CYAN, (int(self.locked_target.x), int(self.locked_target.y)),
                               getattr(self.locked_target, "radius", 16) + 5, 1)

        self._draw_effects(surface)
        for p in self.projectiles:
            p.draw(surface)

        atk_prog = 0.65 if self.aa_cd > 0.55 else 0.0
        pose = "ult" if self.ult_state is not None else None
        draw_chibi_hero_model(
            surface, self, "PORTAL", self.facing_angle,
            is_moving=getattr(self, "_is_moving", False),
            attack_prog=atk_prog, skill_pose=pose
        )

        if self.ult_state is not None or self.ult_shield > 0:
            pygame.draw.circle(surface, GOLD_BRIGHT, (ix, iy), self.radius + 14, 3)

        f_stack = globals().get("font_sm", pygame.font.SysFont("tahoma", 15, bold=True))
        st_col = GOLD_BRIGHT if self.portal_stacks >= 20 else (CYAN if self.portal_stacks > 0 else WHITE)
        st_surf = f_stack.render(f"Stack: {self.portal_stacks}/20", True, st_col)
        bg_w, bg_h = st_surf.get_width() + 10, st_surf.get_height() + 4
        bg_rect = pygame.Rect(ix - bg_w // 2, iy - self.radius - 32, bg_w, bg_h)
        pygame.draw.rect(surface, (18, 22, 32), bg_rect, border_radius=5)
        pygame.draw.rect(surface, st_col, bg_rect, 1, border_radius=5)
        surface.blit(st_surf, (bg_rect.x + 5, bg_rect.y + 2))
