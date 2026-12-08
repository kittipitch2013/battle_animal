# ================= fenrir.py (ส่วนที่ 1 / 5) =================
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


class CrossbowBolt:
    def __init__(self, x, y, angle, damage, max_range=6.0, speed=920, radius=5,
                 color=CYAN, root_dur=0.0, slow_dur=0.0, mark_wolf=False, owner=None):
        self.x = float(x)
        self.y = float(y)
        self.angle = angle
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.damage = float(damage)
        self.radius = radius
        self.color = color
        self.root_dur = root_dur
        self.slow_dur = slow_dur
        self.mark_wolf = mark_wolf
        self.owner = owner
        self.life = (max_range * SCALE) / max(1.0, speed)
        self.trail = []

    def update(self, dt, enemies, damage_texts):
        self.trail.append((self.x, self.y))
        if len(self.trail) > 5:
            self.trail.pop(0)
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt

        for e in enemies:
            if math.hypot(e.x - self.x, e.y - self.y) <= self.radius + e.radius:
                e.take_damage(self.damage, damage_texts, self.color)
                if self.root_dur > 0:
                    if hasattr(e, "apply_root"):
                        e.apply_root(self.root_dur)
                    else:
                        e.apply_stun(self.root_dur)
                if self.slow_dur > 0:
                    e.apply_slow(self.slow_dur)
                if self.mark_wolf:
                    e._wolf_marked_timer = 4.0
                if self.owner is not None:
                    self.owner.command_wolf_focus(e)
                    self.owner.spawn_sparks(self.x, self.y, count=6, col=self.color)
                self.life = 0
                break

    def draw(self, surface):
        if len(self.trail) > 1:
            for i in range(len(self.trail) - 1):
                pygame.draw.line(surface, self.color, self.trail[i], self.trail[i + 1], 2)
        ca, sa = math.cos(self.angle), math.sin(self.angle)
        tx, ty = self.x - ca * 18, self.y - sa * 18
        pygame.draw.line(surface, self.color, (int(tx), int(ty)), (int(self.x), int(self.y)), 3)
        pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y)), 3)


class NetTrapProjectile:
    def __init__(self, x, y, angle, damage, max_range=6.5, speed=780, root_dur=1.75, owner=None):
        self.x = float(x)
        self.y = float(y)
        self.angle = angle
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.damage = float(damage)
        self.radius = 16
        self.root_dur = root_dur
        self.owner = owner
        self.life = (max_range * SCALE) / max(1.0, speed)
        self.spin = 0.0

    def update(self, dt, enemies, damage_texts):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.spin += 10.0 * dt
        self.life -= dt

        for e in enemies:
            if math.hypot(e.x - self.x, e.y - self.y) <= self.radius + e.radius:
                e.take_damage(self.damage, damage_texts, GOLD_BRIGHT)
                if hasattr(e, "apply_root"):
                    e.apply_root(self.root_dur)
                else:
                    e.apply_stun(self.root_dur)
                e._wolf_marked_timer = 4.0
                if self.owner is not None:
                    self.owner.command_wolf_focus(e)
                    self.owner.effects.append({
                        "type": "net_snare", "target": e, "timer": self.root_dur, "max_t": self.root_dur
                    })
                    self.owner.spawn_sparks(e.x, e.y, count=12, col=GOLD_BRIGHT)
                self.life = 0
                break

    def draw(self, surface):
        ix, iy = int(self.x), int(self.y)
        r = 18
        pts = [(ix + math.cos(self.spin + i * math.pi / 3) * r,
                iy + math.sin(self.spin + i * math.pi / 3) * r) for i in range(6)]
        pygame.draw.polygon(surface, GOLD_BRIGHT, pts, 2)
        for i in range(3):
            pygame.draw.line(surface, (200, 180, 110), pts[i], pts[i + 3], 1)
# ================= fenrir.py (ส่วนที่ 2 / 5) =================
class SpiritWolf:
    def __init__(self, owner, is_pack=False, offset_angle=0.0):
        self.owner = owner
        self.is_pack = is_pack
        self.offset_angle = offset_angle
        self.x = float(owner.x - 35)
        self.y = float(owner.y + 20)
        self.max_hp = owner.max_hp * (0.45 if is_pack else 0.60)
        self.hp = self.max_hp
        self.alive = True
        self.respawn_timer = 0.0
        self.life_timer = 8.0 if is_pack else 999999.0
        self.atk_cd = 0.0
        self.target = None
        self.facing = 0.0
        self.bite_anim = 0.0
        self.lunge_vx = 0.0
        self.lunge_vy = 0.0
        self.lunge_timer = 0.0
        self.lunge_hit_ids = set()

    @property
    def radius(self):
        if not self.is_pack and getattr(self.owner, "s4_active_timer", 0.0) > 0:
            return 24
        return 13 if self.is_pack else 16

    def start_lunge(self, angle, speed=860, dur=0.28):
        if not self.alive:
            return
        self.facing = angle
        self.lunge_vx = math.cos(angle) * speed
        self.lunge_vy = math.sin(angle) * speed
        self.lunge_timer = dur
        self.lunge_hit_ids.clear()

    def update(self, dt, enemies, damage_texts):
        if self.is_pack:
            self.life_timer -= dt
            if self.life_timer <= 0:
                self.alive = False
                return

        if not self.alive:
            if not self.is_pack:
                self.respawn_timer -= dt
                if self.respawn_timer <= 0:
                    self.alive = True
                    self.max_hp = self.owner.max_hp * 0.60
                    self.hp = self.max_hp
                    self.x, self.y = self.owner.x, self.owner.y
                    self.owner.spawn_sparks(self.x, self.y, count=14, col=CYAN)
            return

        self.max_hp = self.owner.max_hp * (0.45 if self.is_pack else 0.60)
        if self.hp > self.max_hp:
            self.hp = self.max_hp

        if self.atk_cd > 0:
            self.atk_cd -= dt
        if self.bite_anim > 0:
            self.bite_anim -= dt

        # พุ่งขย้ำจากสกิล 1 (Z)
        if self.lunge_timer > 0:
            self.lunge_timer -= dt
            self.x = max(20, min(WIDTH - 20, self.x + self.lunge_vx * dt))
            self.y = max(20, min(HEIGHT - 20, self.y + self.lunge_vy * dt))
            dmg = (220 + self.owner.lv * 50) * self.owner.get_damage_multiplier()
            for e in enemies:
                if id(e) not in self.lunge_hit_ids and math.hypot(e.x - self.x, e.y - self.y) <= self.radius + e.radius + 14:
                    self.lunge_hit_ids.add(id(e))
                    e.take_damage(dmg, damage_texts, CYAN)
                    e.apply_slow(2.0)
                    self.owner.effects.append({"type": "claw_slash", "x": e.x, "y": e.y, "ang": self.facing, "timer": 0.25, "max_t": 0.25, "col": CYAN})
            return

        # เลือกเป้าหมาย: ล็อกตัวเดียวกับ Fenrir หรือศัตรูใกล้ตัว
        if self.target is None or self.target not in enemies or getattr(self.target, "hp", 0) <= 0:
            self.target = None
            best_d = 9.0 * SCALE
            for e in enemies:
                d = math.hypot(e.x - self.owner.x, e.y - self.owner.y)
                if d < best_d:
                    best_d = d
                    self.target = e

        is_giant = (not self.is_pack and getattr(self.owner, "s4_active_timer", 0.0) > 0)
        spd = 310.0 if is_giant else 275.0

        if self.target is not None:
            dx, dy = self.target.x - self.x, self.target.y - self.y
            dist = math.hypot(dx, dy)
            self.facing = math.atan2(dy, dx)
            reach = self.radius + self.target.radius + (22 if is_giant else 8)
            if dist > reach and dist > 0.1:
                self.x += (dx / dist) * spd * dt
                self.y += (dy / dist) * spd * dt
            elif self.atk_cd <= 0:
                self.atk_cd = 0.72 if is_giant else 0.85
                self.bite_anim = 0.22
                base_dmg = (80 + self.owner.lv * 25) * (0.75 if self.is_pack else 1.0)
                if getattr(self.target, "_wolf_marked_timer", 0.0) > 0:
                    base_dmg *= 1.40
                dmg = base_dmg * self.owner.get_damage_multiplier()
                if is_giant:
                    aoe_r = 2.4 * SCALE
                    self.owner.effects.append({"type": "wolf_aoe", "x": self.target.x, "y": self.target.y, "r": aoe_r, "timer": 0.25, "max_t": 0.25})
                    for e in enemies:
                        if math.hypot(e.x - self.target.x, e.y - self.target.y) <= aoe_r + e.radius:
                            e.take_damage(dmg, damage_texts, GOLD_BRIGHT, is_crit=True)
                else:
                    self.target.take_damage(dmg, damage_texts, CYAN)
                    self.owner.effects.append({"type": "claw_slash", "x": self.target.x, "y": self.target.y, "ang": self.facing, "timer": 0.2, "max_t": 0.2, "col": CYAN})
        else:
            # วิ่งตามเคียงข้าง Fenrir
            follow_ang = self.owner.facing_angle + math.pi + (0.65 if not self.is_pack else self.offset_angle)
            tx = self.owner.x + math.cos(follow_ang) * (44 if not self.is_pack else 58)
            ty = self.owner.y + math.sin(follow_ang) * (44 if not self.is_pack else 58)
            dx, dy = tx - self.x, ty - self.y
            dist = math.hypot(dx, dy)
            if dist > 6:
                self.facing = math.atan2(dy, dx)
                self.x += (dx / dist) * min(dist, spd * dt)
                self.y += (dy / dist) * min(dist, spd * dt)

    def draw(self, surface):
        if not self.alive:
            return
        ix, iy = int(self.x), int(self.y)
        r = self.radius
        is_giant = (not self.is_pack and getattr(self.owner, "s4_active_timer", 0.0) > 0)
        body_col = (120, 240, 255) if is_giant else ((70, 185, 225) if not self.is_pack else (110, 160, 235))
        ca, sa = math.cos(self.facing), math.sin(self.facing)
        pa, psa = math.cos(self.facing + 1.57), math.sin(self.facing + 1.57)

        # หางวิญญาณ
        tail_x = ix - ca * (r + 10)
        tail_y = iy - sa * (r + 10)
        pygame.draw.line(surface, WHITE, (ix - ca * (r - 2), iy - sa * (r - 2)), (int(tail_x), int(tail_y)), 4)

        # ลำตัวและหัวหมาป่า
        pygame.draw.circle(surface, body_col, (ix, iy), r)
        pygame.draw.circle(surface, WHITE, (ix, iy), r, 2)
        head_x, head_y = ix + ca * (r * 0.75), iy + sa * (r * 0.75)
        pygame.draw.circle(surface, body_col, (int(head_x), int(head_y)), int(r * 0.65))

        # หูแหลม 2 ข้าง
        for s in (-1, 1):
            ear_base = (head_x + pa * s * (r * 0.45), head_y + psa * s * (r * 0.45))
            ear_tip = (ear_base[0] - ca * 7 + pa * s * 5, ear_base[1] - sa * 7 + psa * s * 5)
            pygame.draw.line(surface, WHITE, ear_base, ear_tip, 3)

        # ดวงตาสีทองเรืองแสง
        eye_x, eye_y = head_x + ca * 4, head_y + sa * 4
        pygame.draw.circle(surface, GOLD_BRIGHT, (int(eye_x + pa * 3), int(eye_y + psa * 3)), 2)
        pygame.draw.circle(surface, GOLD_BRIGHT, (int(eye_x - pa * 3), int(eye_y - psa * 3)), 2)

        # แถบเลือดหมาป่าคู่ใจหลัก
        if not self.is_pack:
            bw = r * 2 + 6
            bx, by = ix - bw // 2, iy - r - 10
            pygame.draw.rect(surface, (30, 35, 45), (bx, by, bw, 4))
            ratio = max(0.0, min(1.0, self.hp / max(1.0, self.max_hp)))
            pygame.draw.rect(surface, CYAN, (bx, by, int(bw * ratio), 4))
# ================= fenrir.py (ส่วนที่ 3 / 5) =================
class Fenrir:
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
        self.base_speed = 215

        self.aa_range = 6.0 * SCALE
        self.aa_cd = 0.0
        self.aa_base_interval = 0.85
        self.locked_target = None

        self.invuln_timer = 0.0
        self.s1_cd = 0.0
        self.s2_cd = 0.0
        self.s3_cd = 0.0
        self.s4_cd = 0.0
        self.s4_active_timer = 0.0

        self.roll_vx = 0.0
        self.roll_vy = 0.0
        self.roll_timer = 0.0

        self.second_shot_timer = 0.0
        self.second_shot_angle = 0.0

        self.projectiles = []
        self.wolf = SpiritWolf(self, is_pack=False)
        self.pack_wolves = []

        self.anim_time = 0.0
        self.facing_angle = 0.0
        self.recoil_left = 0.0
        self.recoil_right = 0.0
        self.effects = []
        self.sparks = []

    def get_damage_multiplier(self):
        return 1.0 + self.tree_dmg_bonus

    def spawn_sparks(self, x, y, count=8, col=CYAN):
        for _ in range(count):
            a = random.uniform(0, math.pi * 2)
            spd = random.uniform(55, 175)
            self.sparks.append({
                "x": x, "y": y, "vx": math.cos(a) * spd, "vy": math.sin(a) * spd,
                "r": random.randint(2, 4), "timer": 0.3, "max_t": 0.3, "col": col
            })

    def command_wolf_focus(self, enemy):
        if self.wolf.alive:
            self.wolf.target = enemy
        for pw in self.pack_wolves:
            if pw.alive:
                pw.target = enemy

    def take_damage(self, amount):
        if self.invuln_timer <= 0:
            self.hp = max(0, self.hp - amount)
            self.invuln_timer = 0.45

    def _find_nearest_enemy(self, enemies, max_range):
        nearest, min_d = None, max_range
        for e in enemies:
            d = math.hypot(e.x - self.x, e.y - self.y)
            if d <= min_d:
                min_d, nearest = d, e
        return nearest
# ================= fenrir.py (ส่วนที่ 4 / 5) =================
    def update(self, dt, keys, mouse_pos, enemies, damage_texts):
        mx, my = mouse_pos
        self.anim_time += dt
        self.ep = min(self.max_ep, self.ep + 2.5 * dt)

        for attr in ("invuln_timer", "aa_cd", "s1_cd", "s2_cd", "s3_cd", "s4_cd",
                     "s4_active_timer", "recoil_left", "recoil_right"):
            val = getattr(self, attr)
            if val > 0:
                setattr(self, attr, max(0.0, val - dt))

        for e in enemies:
            if getattr(e, "_wolf_marked_timer", 0.0) > 0:
                e._wolf_marked_timer = max(0.0, e._wolf_marked_timer - dt)

        self.locked_target = self._find_nearest_enemy(enemies, self.aa_range)
        if self.locked_target is not None:
            self.facing_angle = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
        else:
            self.facing_angle = math.atan2(my - self.y, mx - self.x)

        # กลิ้งหลบจากสกิล 3 (C)
        if self.roll_timer > 0:
            self.roll_timer -= dt
            self.x = max(self.radius, min(WIDTH - self.radius, self.x + self.roll_vx * dt))
            self.y = max(self.radius, min(HEIGHT - self.radius, self.y + self.roll_vy * dt))
        else:
            speed = self.base_speed * (1.50 if self.s4_active_timer > 0 else 1.0)
            if getattr(self, "slow_timer", 0.0) > 0:
                speed *= 0.5
            move_x = (1 if keys[pygame.K_d] else 0) - (1 if keys[pygame.K_a] else 0)
            move_y = (1 if keys[pygame.K_s] else 0) - (1 if keys[pygame.K_w] else 0)
            self._is_moving = (move_x != 0 or move_y != 0)
            if self._is_moving:
                ln = math.hypot(move_x, move_y)
                self.x = max(self.radius, min(WIDTH - self.radius, self.x + (move_x / ln) * speed * dt))
                self.y = max(self.radius, min(HEIGHT - self.radius, self.y + (move_y / ln) * speed * dt))

        # นัดที่ 2 ของหน้าไม้กลคู่
        if self.second_shot_timer > 0:
            self.second_shot_timer -= dt
            if self.second_shot_timer <= 0:
                self.recoil_right = 0.14
                dmg = (75 + self.lv * 25) * self.get_damage_multiplier()
                perp = self.second_shot_angle + math.pi / 2
                ox = self.x + math.cos(perp) * 11
                oy = self.y + math.sin(perp) * 11
                self.projectiles.append(CrossbowBolt(ox, oy, self.second_shot_angle, dmg, max_range=6.0, color=CYAN, owner=self))

        for p in self.projectiles[:]:
            p.update(dt, enemies, damage_texts)
            if p.life <= 0:
                self.projectiles.remove(p)

        self.wolf.update(dt, enemies, damage_texts)
        for pw in self.pack_wolves[:]:
            pw.update(dt, enemies, damage_texts)
            if not pw.alive:
                self.pack_wolves.remove(pw)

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

    def basic_attack(self, damage_texts, enemies=None):
        if self.aa_cd <= 0 and self.locked_target is not None:
            interval = self.aa_base_interval / (1.50 if self.s4_active_timer > 0 else 1.0)
            self.aa_cd = interval
            ang = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
            self.recoil_left = 0.14
            dmg = (75 + self.lv * 25) * self.get_damage_multiplier()
            perp = ang - math.pi / 2
            ox = self.x + math.cos(perp) * 11
            oy = self.y + math.sin(perp) * 11
            self.projectiles.append(CrossbowBolt(ox, oy, ang, dmg, max_range=6.0, color=CYAN, owner=self))
            self.second_shot_timer = 0.08
            self.second_shot_angle = ang
            self.command_wolf_focus(self.locked_target)

    def cast_skill_1(self, target_pos, enemies, damage_texts):
        if self.s1_cd <= 0 and self.ep >= 20:
            self.ep -= 20
            self.s1_cd = 6.0
            tx, ty = target_pos
            if not self.wolf.alive:
                self.wolf.alive = True
                self.wolf.hp = self.wolf.max_hp * 0.5
                self.wolf.x, self.wolf.y = self.x, self.y
            ang = math.atan2(ty - self.wolf.y, tx - self.wolf.x)
            self.wolf.start_lunge(ang, speed=900, dur=0.28)
            heal = 120 + self.lv * 25
            self.hp = min(self.max_hp, self.hp + heal)
            self.wolf.hp = min(self.wolf.max_hp, self.wolf.hp + heal)
            damage_texts.append(DamageText(self.x, self.y - 24, heal, GREEN))
            self.effects.append({"type": "howl_ring", "x": self.wolf.x, "y": self.wolf.y, "timer": 0.3, "max_t": 0.3, "col": CYAN})

    def cast_skill_2(self, target_pos, enemies, damage_texts):
        if self.s2_cd <= 0 and self.ep >= 25:
            self.ep -= 25
            self.s2_cd = 9.0
            tx, ty = target_pos
            ang = math.atan2(ty - self.y, tx - self.x)
            self.facing_angle = ang
            dmg = (180 + self.lv * 40) * self.get_damage_multiplier()
            self.projectiles.append(NetTrapProjectile(self.x, self.y, ang, dmg, max_range=6.5, root_dur=1.75, owner=self))

    def cast_skill_3(self, target_pos, enemies, damage_texts):
        if self.s3_cd <= 0 and self.ep >= 25:
            self.ep -= 25
            self.s3_cd = 8.0
            tx, ty = target_pos
            ang = math.atan2(ty - self.y, tx - self.x)
            self.facing_angle = ang
            dist_px = 3.5 * SCALE
            self.roll_timer = 0.22
            self.invuln_timer = max(self.invuln_timer, 0.28)
            self.roll_vx = math.cos(ang) * (dist_px / 0.22)
            self.roll_vy = math.sin(ang) * (dist_px / 0.22)
            self.recoil_left = 0.2
            self.recoil_right = 0.2
            dmg = (180 + self.lv * 40) * self.get_damage_multiplier()
            for off in (-0.22, 0.0, 0.22):
                self.projectiles.append(CrossbowBolt(self.x, self.y, ang + off, dmg, max_range=6.5, speed=980, color=YELLOW, owner=self))
            self.effects.append({"type": "howl_ring", "x": self.x, "y": self.y, "timer": 0.25, "max_t": 0.25, "col": YELLOW})

    def cast_skill_4(self, target_pos=None, enemies=None, damage_texts=None):
        if self.s4_cd <= 0 and self.ep >= 80:
            self.ep -= 80
            self.s4_cd = 36.0
            self.s4_active_timer = 8.0
            if not self.wolf.alive:
                self.wolf.alive = True
            self.wolf.max_hp = self.max_hp * 0.60
            self.wolf.hp = self.wolf.max_hp
            self.pack_wolves.clear()
            for i in range(4):
                pw = SpiritWolf(self, is_pack=True, offset_angle=(i - 1.5) * 0.8)
                pw.x = self.x + math.cos(i * math.pi / 2) * 45
                pw.y = self.y + math.sin(i * math.pi / 2) * 45
                self.pack_wolves.append(pw)
            self.effects.append({"type": "howl_ring", "x": self.x, "y": self.y, "timer": 0.5, "max_t": 0.5, "col": GOLD_BRIGHT})
            self.spawn_sparks(self.x, self.y, count=18, col=GOLD_BRIGHT)
# ================= fenrir.py (ส่วนที่ 5 / 5) =================
    def _draw_twin_crossbows(self, surface):
        ang = self.facing_angle
        ca, sa = math.cos(ang), math.sin(ang)
        perp = ang + math.pi / 2
        cp, sp = math.cos(perp), math.sin(perp)

        for side, rec in ((-1, self.recoil_left), (1, self.recoil_right)):
            back_shift = 6.0 if rec > 0 else 0.0
            bx = self.x + ca * (self.radius + 3 - back_shift) + cp * (side * 12)
            by = self.y + sa * (self.radius + 3 - back_shift) + sp * (side * 12)

            # รางหน้าไม้
            tip_x, tip_y = bx + ca * 14, by + sa * 14
            tail_x, tail_y = bx - ca * 7, by - sa * 7
            pygame.draw.line(surface, (140, 95, 50), (int(tail_x), int(tail_y)), (int(tip_x), int(tip_y)), 4)

            # ปีกคันธนูหน้าไม้คู่
            w1 = (bx + ca * 8 + cp * 10, by + sa * 8 + sp * 10)
            w2 = (bx + ca * 8 - cp * 10, by + sa * 8 - sp * 10)
            bow_col = GOLD_BRIGHT if self.s4_active_timer > 0 else CYAN
            pygame.draw.line(surface, bow_col, w1, w2, 3)
            pygame.draw.circle(surface, WHITE, (int(tip_x), int(tip_y)), 2)

    def _draw_effects(self, surface):
        for eff in self.effects:
            ratio = max(0.0, eff["timer"] / eff.get("max_t", 0.3))
            et = eff["type"]
            if et == "howl_ring":
                r = int(65 * (1.2 - 0.6 * ratio))
                pygame.draw.circle(surface, eff["col"], (int(eff["x"]), int(eff["y"])), r, max(2, int(5 * ratio)))
            elif et == "claw_slash":
                cx, cy = int(eff["x"]), int(eff["y"])
                a = eff["ang"]
                for off in (-8, 0, 8):
                    px, py = cx + math.cos(a + 1.57) * off, cy + math.sin(a + 1.57) * off
                    pygame.draw.line(surface, eff["col"],
                                     (px - math.cos(a) * 14, py - math.sin(a) * 14),
                                     (px + math.cos(a) * 14, py + math.sin(a) * 14), 3)
            elif et == "wolf_aoe":
                pygame.draw.circle(surface, GOLD_BRIGHT, (int(eff["x"]), int(eff["y"])), int(eff["r"]), max(2, int(4 * ratio)))
            elif et == "net_snare":
                t = eff.get("target")
                if t and getattr(t, "hp", 0) > 0:
                    pygame.draw.circle(surface, GOLD_BRIGHT, (int(t.x), int(t.y)), t.radius + 7, 2)

        for sp in self.sparks:
            ratio = max(0.0, sp["timer"] / sp["max_t"])
            pygame.draw.circle(surface, sp["col"], (int(sp["x"]), int(sp["y"])), max(1, int(sp["r"] * ratio)))

    def draw(self, surface, mouse_pos):
        pygame.draw.circle(surface, (45, 70, 85), (int(self.x), int(self.y)), int(self.aa_range), 1)
        if self.locked_target is not None:
            pygame.draw.circle(surface, CYAN, (int(self.locked_target.x), int(self.locked_target.y)),
                               self.locked_target.radius + 5, 1)

        self._draw_effects(surface)
        for p in self.projectiles:
            p.draw(surface)

        # วาดฝูงหมาป่าและหมาป่าคู่ใจ
        for pw in self.pack_wolves:
            pw.draw(surface)
        self.wolf.draw(surface)

        # วงออร่า Ultimate รอบตัว Fenrir
        if self.s4_active_timer > 0:
            pygame.draw.circle(surface, GOLD_BRIGHT, (int(self.x), int(self.y)), self.radius + 8, 2)

        atk_prog = 0.7 if (self.recoil_left > 0 or self.recoil_right > 0) else 0.0
        pose = "dash" if self.roll_timer > 0 else ("ult" if self.s4_active_timer > 0 else None)
        draw_chibi_hero_model(
            surface, self, "FENRIR", self.facing_angle,
            is_moving=getattr(self, "_is_moving", False),
            attack_prog=atk_prog, skill_pose=pose
        )

        if not self.wolf.alive:
            w_txt = font_sm.render(f"WOLF: {self.wolf.respawn_timer:.1f}s", True, GRAY)
            surface.blit(w_txt, (self.x - w_txt.get_width() // 2, self.y - 36))
