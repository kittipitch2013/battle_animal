# ================= eclipse.py (ส่วนที่ 1 / 5) =================
import pygame
import math
import random
from settings import *
from hero_model_system import draw_chibi_hero_model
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


class LunarChakramProjectile:
    def __init__(self, x, y, angle, damage, max_range=6.5, speed=860, radius=11,
                 color=PURPLE, stun_dur=0.0, root_dur=0.0, bounce_count=1, owner=None):
        self.x = float(x)
        self.y = float(y)
        self.angle = angle
        self.speed = speed
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.damage = float(damage)
        self.radius = radius
        self.color = color
        self.stun_dur = stun_dur
        self.root_dur = root_dur
        self.bounce_count = bounce_count
        self.owner = owner
        self.life = (max_range * SCALE) / max(1.0, speed)
        self.spin = 0.0
        self.hit_ids = set()

    def update(self, dt, enemies, damage_texts):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.spin += 16.0 * dt
        self.life -= dt

        for e in enemies:
            if id(e) in self.hit_ids:
                continue
            if math.hypot(e.x - self.x, e.y - self.y) <= self.radius + e.radius:
                self.hit_ids.add(id(e))
                e.take_damage(self.damage, damage_texts, self.color, dmg_type="magic")
                if self.stun_dur > 0:
                    e.apply_stun(self.stun_dur)
                if self.root_dur > 0:
                    if hasattr(e, "apply_root"):
                        e.apply_root(self.root_dur)
                    else:
                        e.apply_stun(self.root_dur)
                if self.owner is not None:
                    self.owner.spawn_sparks(self.x, self.y, count=8, col=self.color)

                # ชิ่งไปโดนศัตรูตัวถัดไป
                if self.bounce_count > 0:
                    self.bounce_count -= 1
                    nxt = None
                    best_d = 5.5 * SCALE
                    for e2 in enemies:
                        if id(e2) not in self.hit_ids:
                            d = math.hypot(e2.x - self.x, e2.y - self.y)
                            if d < best_d:
                                best_d = d
                                nxt = e2
                    if nxt is not None:
                        ang = math.atan2(nxt.y - self.y, nxt.x - self.x)
                        self.vx = math.cos(ang) * self.speed
                        self.vy = math.sin(ang) * self.speed
                        self.life = max(self.life, (best_d + 40) / self.speed)
                        return

                self.life = 0
                break

    def draw(self, surface):
        ix, iy = int(self.x), int(self.y)
        pygame.draw.circle(surface, self.color, (ix, iy), self.radius, 3)
        pygame.draw.circle(surface, WHITE, (ix, iy), max(4, self.radius - 5), 2)
        for i in range(4):
            a = self.spin + i * (math.pi / 2)
            px = ix + math.cos(a) * (self.radius + 4)
            py = iy + math.sin(a) * (self.radius + 4)
            pygame.draw.line(surface, CYAN, (ix, iy), (int(px), int(py)), 2)
# ================= eclipse.py (ส่วนที่ 2 / 5) =================
class Eclipse:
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
        self.base_speed = 215

        self.mode = "SUN"  # "SUN" = สุริยัน (ตีใกล้), "MOON" = จันทรา (ยิงไกลเวท)
        self.eclipse_strike_ready = False
        self.shield_hp = 0.0

        self.aa_cd = 0.0
        self.locked_target = None

        self.s1_cd = 0.0
        self.s2_cd = 0.0
        self.s3_cd = 0.0
        self.s4_cd = 0.0

        self.speed_buff_timer = 0.0
        self.dual_mode_timer = 0.0

        self.dash_vx = 0.0
        self.dash_vy = 0.0
        self.dash_timer = 0.0
        self.dash_hit_ids = set()

        self.projectiles = []
        self.effects = []
        self.sparks = []
        self.anim_time = 0.0
        self.facing_angle = 0.0
        self.slash_anim = 0.0

    @property
    def aa_range(self):
        if self.dual_mode_timer > 0 or self.mode == "MOON":
            return 6.5 * SCALE
        return 2.8 * SCALE

    def get_damage_multiplier(self):
        mult = 1.0 + self.tree_dmg_bonus
        if self.dual_mode_timer > 0:
            mult *= 1.30
        return mult

    def spawn_sparks(self, x, y, count=8, col=ORANGE):
        for _ in range(count):
            a = random.uniform(0, math.pi * 2)
            spd = random.uniform(55, 175)
            self.sparks.append({
                "x": x, "y": y, "vx": math.cos(a) * spd, "vy": math.sin(a) * spd,
                "r": random.randint(2, 4), "timer": 0.28, "max_t": 0.28, "col": col
            })

    def take_damage(self, amount):
        if self.shield_hp > 0:
            absorbed = min(self.shield_hp, amount)
            self.shield_hp -= absorbed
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
# ================= eclipse.py (ส่วนที่ 3 / 5) =================
    def update(self, dt, keys, mouse_pos, enemies, damage_texts):
        mx, my = mouse_pos
        self.anim_time += dt
        self.ep = min(self.max_ep, self.ep + 2.5 * dt)

        for attr in ("aa_cd", "s1_cd", "s2_cd", "s3_cd", "s4_cd",
                     "speed_buff_timer", "dual_mode_timer", "slash_anim"):
            val = getattr(self, attr)
            if val > 0:
                setattr(self, attr, max(0.0, val - dt))

        self.locked_target = self._find_nearest_enemy(enemies, self.aa_range)
        if self.locked_target is not None:
            self.facing_angle = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
        else:
            self.facing_angle = math.atan2(my - self.y, mx - self.x)

        # พุ่งหมุนกงจักรเพลิง (S2 โหมดสุริยัน)
        if self.dash_timer > 0:
            self.dash_timer -= dt
            self.x = max(self.radius, min(WIDTH - self.radius, self.x + self.dash_vx * dt))
            self.y = max(self.radius, min(HEIGHT - self.radius, self.y + self.dash_vy * dt))
            dmg = (240 + self.lv * 50) * self.get_damage_multiplier()
            for e in enemies:
                if id(e) not in self.dash_hit_ids and math.hypot(e.x - self.x, e.y - self.y) <= self.radius + e.radius + 22:
                    self.dash_hit_ids.add(id(e))
                    e.take_damage(dmg, damage_texts, ORANGE)
                    e.apply_burn(3.0, 28.0)
                    self.spawn_sparks(e.x, e.y, count=10, col=ORANGE)
        else:
            speed = self.base_speed * (1.35 if self.speed_buff_timer > 0 else 1.0)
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
# ================= eclipse.py (ส่วนที่ 4 / 5) =================
    def basic_attack(self, damage_texts, enemies=None):
        if self.aa_cd > 0 or self.locked_target is None:
            return
        enemies = enemies or []
        ang = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
        self.slash_anim = 0.22

        # โจมตีเสริมพลังหลังสลับร่าง (Eclipse Strike)
        if self.eclipse_strike_ready:
            self.eclipse_strike_ready = False
            if self.mode == "SUN":
                self.aa_cd = 0.52
                tx = self.locked_target.x - math.cos(ang) * (self.radius + self.locked_target.radius + 4)
                ty = self.locked_target.y - math.sin(ang) * (self.radius + self.locked_target.radius + 4)
                self.x = max(self.radius, min(WIDTH - self.radius, tx))
                self.y = max(self.radius, min(HEIGHT - self.radius, ty))
                tdmg = (180 + self.lv * 40) * self.get_damage_multiplier()
                self.locked_target.take_damage(tdmg, damage_texts, GOLD_BRIGHT, is_crit=True, dmg_type="true")
                self.shield_hp += self.max_hp * 0.10
                self.effects.append({"type": "sun_slash", "x": self.x, "y": self.y, "ang": ang, "r": 2.8 * SCALE, "timer": 0.25, "max_t": 0.25})
                return
            else:
                self.aa_cd = 0.68
                mdmg = (200 + self.lv * 45) * self.get_damage_multiplier()
                for off in (-0.12, 0.12):
                    self.projectiles.append(LunarChakramProjectile(
                        self.x, self.y, ang + off, mdmg, max_range=6.5, color=CYAN, stun_dur=0.75, bounce_count=1, owner=self
                    ))
                return

        # โจมตีปกติตามโหมดปัจจุบัน
        if self.mode == "SUN" and self.dual_mode_timer <= 0:
            self.aa_cd = 0.50
            dmg = (145 + self.lv * 45) * self.get_damage_multiplier()
            r_px = 2.8 * SCALE
            for e in enemies:
                if math.hypot(e.x - self.x, e.y - self.y) <= r_px + e.radius:
                    e.take_damage(dmg, damage_texts, ORANGE)
            self.effects.append({"type": "sun_slash", "x": self.x, "y": self.y, "ang": ang, "r": r_px, "timer": 0.2, "max_t": 0.2})
        else:
            self.aa_cd = 0.68
            dmg = (135 + self.lv * 40) * self.get_damage_multiplier()
            self.projectiles.append(LunarChakramProjectile(
                self.x, self.y, ang, dmg, max_range=6.5, color=PURPLE, bounce_count=1, owner=self
            ))
            if self.dual_mode_timer > 0:
                self.hp = min(self.max_hp, self.hp + dmg * 0.20)

    def cast_skill_1(self, target_pos=None, enemies=None, damage_texts=None):
        if self.s1_cd <= 0 and self.ep >= 10:
            self.ep -= 10
            self.s1_cd = 3.0
            self.mode = "MOON" if self.mode == "SUN" else "SUN"
            self.eclipse_strike_ready = True
            self.speed_buff_timer = 2.0
            col = ORANGE if self.mode == "SUN" else PURPLE
            self.effects.append({"type": "shift_ring", "x": self.x, "y": self.y, "col": col, "timer": 0.35, "max_t": 0.35})

    def cast_skill_2(self, target_pos, enemies, damage_texts):
        if self.s2_cd <= 0 and self.ep >= 25:
            self.ep -= 25
            self.s2_cd = 8.0
            tx, ty = target_pos
            ang = math.atan2(ty - self.y, tx - self.x)
            self.facing_angle = ang
            if self.mode == "SUN":
                dist_px = 4.5 * SCALE
                self.dash_timer = 0.24
                self.dash_vx = math.cos(ang) * (dist_px / 0.24)
                self.dash_vy = math.sin(ang) * (dist_px / 0.24)
                self.dash_hit_ids.clear()
                self.effects.append({"type": "sun_slash", "x": self.x, "y": self.y, "ang": ang, "r": 2.4 * SCALE, "timer": 0.3, "max_t": 0.3})
            else:
                dmg = (220 + self.lv * 50) * self.get_damage_multiplier()
                self.projectiles.append(LunarChakramProjectile(
                    self.x, self.y, ang, dmg, max_range=7.0, color=CYAN, root_dur=1.5, bounce_count=0, owner=self
                ))

    def cast_skill_3(self, target_pos, enemies, damage_texts):
        if self.s3_cd <= 0 and self.ep >= 30:
            self.ep -= 30
            self.s3_cd = 10.0
            tx, ty = target_pos
            ang = math.atan2(ty - self.y, tx - self.x)
            if self.mode == "SUN":
                r_px = 3.5 * SCALE
                dmg = (260 + self.lv * 55) * self.get_damage_multiplier()
                total_dealt = 0.0
                for e in enemies:
                    if math.hypot(e.x - self.x, e.y - self.y) <= r_px + e.radius:
                        total_dealt += e.take_damage(dmg, damage_texts, ORANGE)
                if total_dealt > 0:
                    heal = total_dealt * 0.15
                    self.hp = min(self.max_hp, self.hp + heal)
                    damage_texts.append(DamageText(self.x, self.y - 24, heal, GREEN))
                self.effects.append({"type": "shift_ring", "x": self.x, "y": self.y, "col": ORANGE, "timer": 0.35, "max_t": 0.35})
            else:
                max_len = 8.5 * SCALE
                ex = self.x + math.cos(ang) * max_len
                ey = self.y + math.sin(ang) * max_len
                dmg = (280 + self.lv * 60) * self.get_damage_multiplier()
                for e in enemies:
                    vx, vy = ex - self.x, ey - self.y
                    t = max(0.0, min(1.0, ((e.x - self.x) * vx + (e.y - self.y) * vy) / max(1.0, vx * vx + vy * vy)))
                    px, py = self.x + t * vx, self.y + t * vy
                    if math.hypot(e.x - px, e.y - py) <= e.radius + 26:
                        e.take_damage(dmg, damage_texts, PURPLE, dmg_type="magic")
                        e.apply_slow(2.0)
                self.effects.append({"type": "moon_beam", "p1": (self.x, self.y), "p2": (ex, ey), "timer": 0.35, "max_t": 0.35})

    def cast_skill_4(self, target_pos, enemies, damage_texts):
        if self.s4_cd <= 0 and self.ep >= 80:
            self.ep -= 80
            self.s4_cd = 35.0
            self.dual_mode_timer = 6.0
            tx, ty = target_pos
            r_px = 4.5 * SCALE
            tdmg = (500 + self.lv * 90) * self.get_damage_multiplier()
            for e in enemies:
                if math.hypot(e.x - tx, e.y - ty) <= r_px + e.radius:
                    e.take_damage(tdmg, damage_texts, GOLD_BRIGHT, is_crit=True, dmg_type="true")
                    e.apply_stun(1.5)
            self.effects.append({"type": "total_eclipse", "x": tx, "y": ty, "r": r_px, "timer": 0.55, "max_t": 0.55})
            self.spawn_sparks(tx, ty, count=18, col=GOLD_BRIGHT)
# ================= eclipse.py (ส่วนที่ 5 / 5) =================
    def _draw_chakrams(self, surface):
        ix, iy = int(self.x), int(self.y)
        spin = self.anim_time * 6.5
        for idx, col in enumerate((ORANGE, PURPLE)):
            a = spin + idx * math.pi
            cx = ix + math.cos(a) * 26
            cy = iy + math.sin(a) * 26
            pygame.draw.circle(surface, col, (int(cx), int(cy)), 9, 3)
            pygame.draw.circle(surface, WHITE, (int(cx), int(cy)), 4, 1)

    def _draw_effects(self, surface):
        for eff in self.effects:
            ratio = max(0.0, eff["timer"] / eff.get("max_t", 0.3))
            et = eff["type"]
            if et == "sun_slash":
                r = int(eff["r"])
                rect = pygame.Rect(int(eff["x"] - r), int(eff["y"] - r), r * 2, r * 2)
                pygame.draw.arc(surface, ORANGE, rect, -eff["ang"] - 1.2, -eff["ang"] + 1.2, max(2, int(7 * ratio)))
            elif et == "shift_ring":
                r = int(115 * (1.15 - 0.5 * ratio))
                pygame.draw.circle(surface, eff["col"], (int(eff["x"]), int(eff["y"])), r, max(2, int(5 * ratio)))
            elif et == "moon_beam":
                pygame.draw.line(surface, PURPLE, eff["p1"], eff["p2"], max(4, int(20 * ratio)))
                pygame.draw.line(surface, CYAN, eff["p1"], eff["p2"], max(2, int(7 * ratio)))
            elif et == "total_eclipse":
                ex, ey, er = int(eff["x"]), int(eff["y"]), int(eff["r"])
                pygame.draw.circle(surface, (35, 18, 60), (ex, ey), er)
                pygame.draw.circle(surface, GOLD_BRIGHT, (ex, ey), er, max(2, int(6 * ratio)))
                pygame.draw.circle(surface, PURPLE, (ex, ey), int(er * 0.7), 2)

        for sp in self.sparks:
            ratio = max(0.0, sp["timer"] / sp["max_t"])
            pygame.draw.circle(surface, sp["col"], (int(sp["x"]), int(sp["y"])), max(1, int(sp["r"] * ratio)))

    def draw(self, surface, mouse_pos):
        pygame.draw.circle(surface, (65, 55, 75), (int(self.x), int(self.y)), int(self.aa_range), 1)
        if self.locked_target is not None:
            pygame.draw.circle(surface, ORANGE if self.mode == "SUN" else PURPLE,
                               (int(self.locked_target.x), int(self.locked_target.y)), self.locked_target.radius + 5, 1)

        self._draw_effects(surface)
        for p in self.projectiles:
            p.draw(surface)

        ix, iy = int(self.x), int(self.y)
        if self.dual_mode_timer > 0:
            pygame.draw.circle(surface, GOLD_BRIGHT, (ix, iy), self.radius + 8, 2)

        atk_prog = 1.0 - (self.slash_anim / 0.22) if self.slash_anim > 0 else 0.0
        pose = "ult" if self.dual_mode_timer > 0 else ("dash" if self.dash_timer > 0 else None)
        draw_chibi_hero_model(
            surface, self, "ECLIPSE", self.facing_angle,
            is_moving=getattr(self, "_is_moving", False),
            attack_prog=atk_prog, skill_pose=pose
        )

