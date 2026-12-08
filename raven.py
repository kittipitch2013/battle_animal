# ================= raven.py (ส่วนที่ 1 / 5) =================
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


class FeatherProjectile:
    def __init__(self, x, y, angle, damage, max_range=5.0, speed=880, owner=None, drop_feather=True):
        self.x = float(x)
        self.y = float(y)
        self.angle = angle
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.damage = float(damage)
        self.radius = 8
        self.owner = owner
        self.drop_feather = drop_feather
        self.life = (max_range * SCALE) / max(1.0, speed)

    def update(self, dt, enemies, damage_texts):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt

        for e in enemies:
            if math.hypot(e.x - self.x, e.y - self.y) <= self.radius + e.radius:
                e.take_damage(self.damage, damage_texts, PURPLE)
                if self.owner is not None:
                    if self.drop_feather:
                        px = e.x + math.cos(self.angle) * 28
                        py = e.y + math.sin(self.angle) * 28
                        self.owner.plant_feather(px, py)
                    self.owner.spawn_sparks(self.x, self.y, count=6, col=PURPLE)
                self.life = 0
                break

        if self.life <= 0 and self.owner is not None and self.drop_feather:
            self.owner.plant_feather(self.x, self.y)

    def draw(self, surface):
        ex = self.x + math.cos(self.angle) * 15
        ey = self.y + math.sin(self.angle) * 15
        pygame.draw.line(surface, (40, 25, 65), (int(self.x), int(self.y)), (int(ex), int(ey)), 5)
        pygame.draw.line(surface, PURPLE, (int(self.x), int(self.y)), (int(ex), int(ey)), 2)
# ================= raven.py (ส่วนที่ 2 / 5) =================
class Raven:
    def __init__(self, x, y, dmg_bonus_pct=0.0, hp_bonus_pct=0.0):
        self.x = float(x)
        self.y = float(y)
        self.radius = 19
        self.lv = 1
        self.tree_dmg_bonus = dmg_bonus_pct

        self.max_hp = 820.0 * (1.0 + hp_bonus_pct)
        self.hp = self.max_hp
        self.max_ep = 280.0
        self.ep = 280.0
        self.base_speed = 220

        self.aa_range = 5.0 * SCALE
        self.aa_cd = 0.0
        self.locked_target = None

        self.s1_cd = 0.0
        self.s2_cd = 0.0
        self.s3_cd = 0.0
        self.s4_cd = 0.0

        # Passive Stack (สูงสุด 12, ไม่ลดตามเวลา, เพิ่ม ATK/ASPD/MS อย่างละ 1.5% ต่อ Stack)
        self.feather_stacks = 0
        self.max_feather_stacks = 12

        # S1 Dash
        self.dash_timer = 0.0
        self.dash_vx = 0.0
        self.dash_vy = 0.0
        self.dash_hit_ids = set()
        self.dash_dropped_feather = False

        # S2 ฝูงอีกาออกล่า (5 วิ กัดศัตรูใกล้สุด + ปล่อยขนนก 1 ดอกต่อการกัด)
        self.hunt_crow_timer = 0.0
        self.hunt_crow_bite_cd = 0.0
        self.hunt_crow_pos = [float(x), float(y)]
        self.hunt_crow_trail = []

        # S4 Ultimate ฝูงอีกาพิพากษา (ตามจำนวน Stack, 5 วิ, จิกจนตาย + ใบ้)
        self.ult_crows = []

        self.planted_feathers = []    # ขนนกเหล็กปักพื้น (สูงสุด 12 ดอก)
        self.recalling_feathers = []  # ขนนกที่กำลังพุ่งกลับเข้าตัว
        self.projectiles = []
        self.effects = []
        self.sparks = []
        self.anim_time = 0.0
        self.facing_angle = 0.0

    def get_stack_bonus(self):
        return self.feather_stacks * 0.015

    def get_damage_multiplier(self):
        return 1.0 + self.tree_dmg_bonus + self.get_stack_bonus()

    def get_attack_speed_multiplier(self):
        return 1.0 + self.get_stack_bonus()

    def get_move_speed_multiplier(self):
        return 1.0 + self.get_stack_bonus()

    def add_feather_stack(self, amount=1):
        self.feather_stacks = min(self.max_feather_stacks, self.feather_stacks + amount)

    def plant_feather(self, x, y):
        px = max(25.0, min(float(WIDTH - 25), float(x)))
        py = max(25.0, min(float(HEIGHT - 25), float(y)))
        if len(self.planted_feathers) >= 12:
            self.planted_feathers.pop(0)
        self.planted_feathers.append({"x": px, "y": py, "timer": 10.0})

    def spawn_sparks(self, x, y, count=8, col=PURPLE):
        for _ in range(count):
            a = random.uniform(0, math.pi * 2)
            spd = random.uniform(55, 175)
            self.sparks.append({
                "x": x, "y": y, "vx": math.cos(a) * spd, "vy": math.sin(a) * spd,
                "r": random.randint(2, 4), "timer": 0.28, "max_t": 0.28, "col": col
            })

    def spawn_summon_vfx(self, x, y, is_ultimate=False, stack_count=1):
        # วงแหวนเวทอัญเชิญอีกา
        self.effects.append({
            "type": "summon_portal",
            "x": x, "y": y,
            "r": (45 + stack_count * 6) if is_ultimate else 48,
            "timer": 0.65 if is_ultimate else 0.45,
            "max_t": 0.65 if is_ultimate else 0.45,
            "is_ult": is_ultimate
        })
        # ขนนกเงาและละอองพลังงานฟุ้งกระจายตอน Summon
        feather_burst = (12 + stack_count * 2) if is_ultimate else 10
        for _ in range(feather_burst):
            a = random.uniform(0, math.pi * 2)
            spd = random.uniform(70, 240 if is_ultimate else 150)
            self.sparks.append({
                "x": x, "y": y,
                "vx": math.cos(a) * spd,
                "vy": math.sin(a) * spd - 35,
                "r": random.randint(3, 5),
                "timer": 0.55,
                "max_t": 0.55,
                "col": GOLD_BRIGHT if (is_ultimate and random.random() < 0.5) else PURPLE
            })

    def take_damage(self, amount):
        self.hp = max(0, self.hp - amount)

    def apply_stun(self, duration, damage_texts=None):
        self.stun_timer = max(getattr(self, "stun_timer", 0.0), duration)

    def apply_slow(self, duration):
        self.slow_timer = max(getattr(self, "slow_timer", 0.0), duration)

    def _apply_silence_to_enemy(self, enemy, duration=0.4):
        if hasattr(enemy, "apply_silence"):
            enemy.apply_silence(duration)
        else:
            enemy.silence_timer = max(getattr(enemy, "silence_timer", 0.0), duration)
            for cd_attr in ("aa_cd", "attack_cd", "shoot_cd", "skill_cd", "s1_cd", "s2_cd", "s3_cd", "s4_cd", "cast_timer"):
                if hasattr(enemy, cd_attr):
                    setattr(enemy, cd_attr, max(getattr(enemy, cd_attr), duration))

    def _find_nearest_enemy(self, enemies, max_range, origin_x=None, origin_y=None):
        ox = self.x if origin_x is None else origin_x
        oy = self.y if origin_y is None else origin_y
        nearest, min_d = None, max_range
        for e in enemies:
            if getattr(e, "hp", 1) <= 0:
                continue
            d = math.hypot(e.x - ox, e.y - oy)
            if d <= min_d:
                min_d, nearest = d, e
        return nearest
# ================= raven.py (ส่วนที่ 3 / 5) =================
    def update(self, dt, keys, mouse_pos, enemies, damage_texts):
        mx, my = mouse_pos
        self.anim_time += dt
        self.ep = min(self.max_ep, self.ep + 2.5 * dt)

        for attr in ("aa_cd", "s1_cd", "s2_cd", "s3_cd", "s4_cd"):
            val = getattr(self, attr)
            if val > 0:
                setattr(self, attr, max(0.0, val - dt))

        # อัปเดตสถานะใบ้บนศัตรู
        for e in enemies:
            if getattr(e, "silence_timer", 0.0) > 0:
                e.silence_timer = max(0.0, e.silence_timer - dt)
                for cd_attr in ("aa_cd", "attack_cd", "shoot_cd", "skill_cd", "s1_cd", "s2_cd", "s3_cd", "s4_cd"):
                    if hasattr(e, cd_attr) and getattr(e, cd_attr) < 0.15:
                        setattr(e, cd_attr, 0.15)

        # [S2] ฝูงอีกาทมิฬออกล่า (5 วิ): กัดศัตรูใกล้ที่สุด + ปล่อยขนนก 1 ดอกต่อการกัด
        # [S2] ฝูงอีกาทมิฬออกล่า (5 วิ): กัดศัตรูใกล้ที่สุด + ปล่อยขนนก 1 ดอกต่อการกัด
        if self.hunt_crow_timer > 0:
            self.hunt_crow_timer -= dt
            self.hunt_crow_bite_cd = max(0.0, self.hunt_crow_bite_cd - dt)
            self.hunt_crow_trail.append((self.hunt_crow_pos[0], self.hunt_crow_pos[1]))
            if len(self.hunt_crow_trail) > 8:
                self.hunt_crow_trail.pop(0)

            target = self._find_nearest_enemy(enemies, 7.5 * SCALE, self.hunt_crow_pos[0], self.hunt_crow_pos[1])
            if target is not None:
                dx = target.x - self.hunt_crow_pos[0]
                dy = target.y - self.hunt_crow_pos[1]
                dist = math.hypot(dx, dy)
                if dist > 12:
                    spd = 540.0 * dt
                    self.hunt_crow_pos[0] += (dx / dist) * min(dist, spd)
                    self.hunt_crow_pos[1] += (dy / dist) * min(dist, spd)
                if dist <= target.radius + 24 and self.hunt_crow_bite_cd <= 0:
                    self.hunt_crow_bite_cd = 0.75
                    dmg = (95 + self.lv * 25) * self.get_damage_multiplier()
                    target.take_damage(dmg, damage_texts, PURPLE, dmg_type="magic")
                    ang = random.uniform(0, math.pi * 2)
                    self.plant_feather(target.x + math.cos(ang) * 26, target.y + math.sin(ang) * 26)
                    self.spawn_sparks(target.x, target.y, count=7, col=PURPLE)
            else:
                orbit_ang = self.anim_time * 4.5
                self.hunt_crow_pos[0] = self.x + math.cos(orbit_ang) * 42
                self.hunt_crow_pos[1] = self.y + math.sin(orbit_ang) * 42
        else:
            self.hunt_crow_trail.clear()

        # [S4 Ultimate] พิพากษาฝูงอีกาทมิฬ: จิกจนกว่าเป้าหมายจะตายแล้วเปลี่ยนตัว + ใบ้
        for crow in self.ult_crows[:]:
            crow["timer"] -= dt
            crow["peck_cd"] = max(0.0, crow["peck_cd"] - dt)
            crow["spawn_anim"] = min(1.0, crow["spawn_anim"] + dt * 4.0)
            crow["trail"].append((crow["x"], crow["y"]))
            if len(crow["trail"]) > 7:
                crow["trail"].pop(0)

            if crow["timer"] <= 0:
                self.spawn_sparks(crow["x"], crow["y"], count=4, col=PURPLE)
                self.ult_crows.remove(crow)
                continue

            target = crow["target"]
            if target is None or target not in enemies or getattr(target, "hp", 0) <= 0:
                alive_enemies = [e for e in enemies if getattr(e, "hp", 1) > 0]
                if alive_enemies:
                    alive_enemies.sort(key=lambda e: (
                        sum(1 for c in self.ult_crows if c["target"] is e),
                        math.hypot(e.x - crow["x"], e.y - crow["y"])
                    ))
                    target = alive_enemies[0]
                    crow["target"] = target
                else:
                    target = None
                    crow["target"] = None

            if target is not None:
                orbit = self.anim_time * 8.5 + crow["offset_ang"]
                tx = target.x + math.cos(orbit) * (target.radius * 0.75)
                ty = target.y + math.sin(orbit) * (target.radius * 0.75)
                dx, dy = tx - crow["x"], ty - crow["y"]
                dist = math.hypot(dx, dy)
                if dist > 4:
                    move_step = min(dist, 750.0 * dt)
                    crow["x"] += (dx / dist) * move_step
                    crow["y"] += (dy / dist) * move_step

                if math.hypot(target.x - crow["x"], target.y - crow["y"]) <= target.radius + 26:
                    self._apply_silence_to_enemy(target, duration=0.35)
                    if crow["peck_cd"] <= 0:
                        crow["peck_cd"] = 0.50
                        dmg = (75 + self.lv * 18) * self.get_damage_multiplier()
                        target.take_damage(dmg, damage_texts, GOLD_BRIGHT)
                        self.spawn_sparks(target.x, target.y, count=5, col=GOLD_BRIGHT)
            else:
                ang = self.anim_time * 5.0 + crow["offset_ang"]
                crow["x"] = self.x + math.cos(ang) * 50
                crow["y"] = self.y + math.sin(ang) * 50

        self.locked_target = self._find_nearest_enemy(enemies, self.aa_range)
        if self.locked_target is not None:
            self.facing_angle = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
        else:
            self.facing_angle = math.atan2(my - self.y, mx - self.x)

        # [S1] พุ่งหมุนร่มดาบ
        if self.dash_timer > 0:
            self.dash_timer -= dt
            self.x = max(self.radius, min(WIDTH - self.radius, self.x + self.dash_vx * dt))
            self.y = max(self.radius, min(HEIGHT - self.radius, self.y + self.dash_vy * dt))
            dmg = (210 + self.lv * 50) * self.get_damage_multiplier()
            for e in enemies:
                if id(e) not in self.dash_hit_ids and math.hypot(e.x - self.x, e.y - self.y) <= self.radius + e.radius + 28:
                    self.dash_hit_ids.add(id(e))
                    e.take_damage(dmg, damage_texts, PURPLE)
                    if not self.dash_dropped_feather:
                        self.dash_dropped_feather = True
                        self.plant_feather(e.x, e.y)
                for b in getattr(e, "bullets", [])[:]:
                    if math.hypot(b.x - self.x, b.y - self.y) <= 45:
                        e.bullets.remove(b)
        else:
            speed = self.base_speed * self.get_move_speed_multiplier()
            if getattr(self, "slow_timer", 0.0) > 0:
                speed *= 0.5
            move_x = (1 if keys[pygame.K_d] else 0) - (1 if keys[pygame.K_a] else 0)
            move_y = (1 if keys[pygame.K_s] else 0) - (1 if keys[pygame.K_w] else 0)
            self._is_moving = (move_x != 0 or move_y != 0)
            if self._is_moving:
                ln = math.hypot(move_x, move_y)
                self.x = max(self.radius, min(WIDTH - self.radius, self.x + (move_x / ln) * speed * dt))
                self.y = max(self.radius, min(HEIGHT - self.radius, self.y + (move_y / ln) * speed * dt))

        for f in self.planted_feathers[:]:
            f["timer"] -= dt
            if f["timer"] <= 0:
                self.planted_feathers.remove(f)

        # [S3] ขนนกพุ่งกลับเข้าตัว -> เพิ่ม Stack 1 ต่อดอก
        for rf in self.recalling_feathers[:]:
            dx = self.x - rf["x"]
            dy = self.y - rf["y"]
            dist = math.hypot(dx, dy)
            if dist <= 22:
                self.add_feather_stack(1)
                self.spawn_sparks(self.x, self.y, count=5, col=GOLD_BRIGHT)
                self.recalling_feathers.remove(rf)
                continue
            step = 1150.0 * dt
            rf["x"] += (dx / dist) * step
            rf["y"] += (dy / dist) * step
            dmg_each = (75 + self.lv * 18) * self.get_damage_multiplier()
            for e in enemies:
                if id(e) not in rf["hit_ids"] and math.hypot(e.x - rf["x"], e.y - rf["y"]) <= e.radius + 14:
                    rf["hit_ids"].add(id(e))
                    e.take_damage(dmg_each, damage_texts, GOLD_BRIGHT)
                    e._raven_recall_hits = getattr(e, "_raven_recall_hits", 0) + 1
                    if e._raven_recall_hits >= 3:
                        e._raven_recall_hits = 0
                        if hasattr(e, "apply_root"):
                            e.apply_root(1.5)
                        else:
                            e.apply_stun(1.5)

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
# ================= raven.py (ส่วนที่ 4 / 5) =================
    def basic_attack(self, damage_texts, enemies=None):
        if self.aa_cd <= 0 and self.locked_target is not None:
            self.aa_cd = 0.80 / self.get_attack_speed_multiplier()
            ang = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
            dmg_each = ((135 + self.lv * 40) / 3.0) * self.get_damage_multiplier()
            for off in (-0.18, 0.0, 0.18):
                self.projectiles.append(
                    FeatherProjectile(self.x, self.y, ang + off, dmg_each, max_range=5.0, owner=self, drop_feather=(off == 0.0))
                )

    def cast_skill_1(self, target_pos, enemies, damage_texts):
        if self.s1_cd <= 0 and self.ep >= 20:
            self.ep -= 20
            self.s1_cd = 6.0
            tx, ty = target_pos
            ang = math.atan2(ty - self.y, tx - self.x)
            self.facing_angle = ang
            self.dash_timer = 0.25
            spd = (4.5 * SCALE) / 0.25
            self.dash_vx = math.cos(ang) * spd
            self.dash_vy = math.sin(ang) * spd
            self.dash_hit_ids.clear()
            self.dash_dropped_feather = False

    def cast_skill_2(self, target_pos, enemies, damage_texts):
        # [X] อัญเชิญอีกาทมิฬออกล่า 5 วิ + เรียกวงแหวนเวทอัญเชิญ
        if self.s2_cd <= 0 and self.ep >= 30:
            self.ep -= 30
            self.s2_cd = 10.0
            self.hunt_crow_timer = 5.0
            self.hunt_crow_bite_cd = 0.0
            self.hunt_crow_pos = [self.x, self.y]
            self.hunt_crow_trail.clear()
            self.spawn_summon_vfx(self.x, self.y, is_ultimate=False, stack_count=1)

    def cast_skill_3(self, target_pos=None, enemies=None, damage_texts=None):
        # [C] เรียกขนนกคืนรังเพื่อสะสม Stack
        if self.s3_cd <= 0 and self.ep >= 30 and self.planted_feathers:
            self.ep -= 30
            self.s3_cd = 8.0
            for e in (enemies or []):
                e._raven_recall_hits = 0
            for f in self.planted_feathers:
                self.recalling_feathers.append({"x": f["x"], "y": f["y"], "hit_ids": set()})
            self.planted_feathers.clear()

    def cast_skill_4(self, target_pos, enemies, damage_texts):
        # [V] พิพากษาฝูงอีกาทมิฬ: ใช้ Stack ทั้งหมด (รีเซ็ตเหลือ 0) อัญเชิญฝูงอีกาตามจำนวน Stack
        if self.s4_cd <= 0 and self.ep >= 80 and self.feather_stacks > 0:
            self.ep -= 80
            self.s4_cd = 10.0
            count = self.feather_stacks
            self.feather_stacks = 0

            self.ult_crows.clear()
            alive_enemies = [e for e in (enemies or []) if getattr(e, "hp", 1) > 0]
            for i in range(count):
                ang = (2 * math.pi / max(1, count)) * i
                spawn_x = self.x + math.cos(ang) * 36
                spawn_y = self.y + math.sin(ang) * 36
                target = alive_enemies[i % len(alive_enemies)] if alive_enemies else None
                self.ult_crows.append({
                    "x": spawn_x,
                    "y": spawn_y,
                    "target": target,
                    "timer": 5.0,
                    "peck_cd": (i % 3) * 0.12,
                    "offset_ang": ang,
                    "spawn_anim": 0.0,
                    "trail": []
                })
                # เอฟเฟกต์ระเบิดจุดเกิดของอีกาแต่ละตัว
                self.spawn_sparks(spawn_x, spawn_y, count=5, col=GOLD_BRIGHT)

            # เอฟเฟกต์วงแหวนเวทอัญเชิญขนาดใหญ่ตามจำนวน Stack
            self.spawn_summon_vfx(self.x, self.y, is_ultimate=True, stack_count=count)
# ================= raven.py (ส่วนที่ 5 / 5) =================
    def _draw_crow_with_trail(self, surface, cx, cy, trail, col=PURPLE, core_col=GOLD_BRIGHT, size=9, scale=1.0):
        # วาดหางเงามืดตามหลังอีกา
        for idx, (tx, ty) in enumerate(trail):
            r = max(1, int((size * 0.55) * ((idx + 1) / max(1, len(trail))) * scale))
            pygame.draw.circle(surface, (45, 22, 70), (int(tx), int(ty)), r)

        ix, iy = int(cx), int(cy)
        s = max(3, int(size * scale))
        flap = math.sin(self.anim_time * 20.0) * (4 * scale)
        pts = [
            (ix, iy - s),
            (ix + s + 4, iy + int(flap)),
            (ix, iy + 3),
            (ix - s - 4, iy + int(flap))
        ]
        pygame.draw.polygon(surface, (22, 12, 36), pts)
        pygame.draw.polygon(surface, col, pts, 2)
        pygame.draw.circle(surface, core_col, (ix, iy - 2), max(1, int(2 * scale)))

    def _draw_blade_umbrella(self, surface):
        ix, iy = int(self.x), int(self.y)
        ang = self.facing_angle
        ca, sa = math.cos(ang), math.sin(ang)
        if self.dash_timer > 0:
            r = 34
            rect = pygame.Rect(ix - r, iy - r, r * 2, r * 2)
            pygame.draw.arc(surface, PURPLE, rect, -ang - 1.3, -ang + 1.3, 8)
            pygame.draw.arc(surface, GOLD_BRIGHT, rect, -ang - 1.3, -ang + 1.3, 2)
        else:
            tip = (ix + ca * 30, iy + sa * 30)
            pygame.draw.line(surface, (45, 25, 65), (ix, iy), tip, 7)
            pygame.draw.line(surface, GOLD_BRIGHT, (ix + ca * 10, iy + sa * 10), tip, 2)

    def _draw_effects(self, surface):
        for eff in self.effects:
            ratio = max(0.0, eff["timer"] / eff.get("max_t", 0.3))
            progress = 1.0 - ratio
            if eff["type"] == "summon_portal":
                cx, cy = int(eff["x"]), int(eff["y"])
                cur_r = max(8, int(eff["r"] * (0.35 + progress * 0.85)))
                ring_col = GOLD_BRIGHT if eff.get("is_ult") else PURPLE
                # วงแหวนเวทอัญเชิญ 2 ชั้น + แฉกดาวหมุนรอบวง
                pygame.draw.circle(surface, (45, 20, 75), (cx, cy), cur_r, max(2, int(6 * ratio)))
                pygame.draw.circle(surface, ring_col, (cx, cy), cur_r, max(1, int(3 * ratio)))
                pygame.draw.circle(surface, PURPLE, (cx, cy), int(cur_r * 0.65), 1)
                spikes = 6 if eff.get("is_ult") else 4
                rot = self.anim_time * 5.0
                for k in range(spikes):
                    a1 = rot + (2 * math.pi / spikes) * k
                    a2 = a1 + math.pi * 0.66
                    p1 = (cx + math.cos(a1) * cur_r, cy + math.sin(a1) * cur_r)
                    p2 = (cx + math.cos(a2) * cur_r, cy + math.sin(a2) * cur_r)
                    pygame.draw.line(surface, ring_col, p1, p2, max(1, int(2 * ratio)))

        for sp in self.sparks:
            ratio = max(0.0, sp["timer"] / sp["max_t"])
            pygame.draw.circle(surface, sp["col"], (int(sp["x"]), int(sp["y"])), max(1, int(sp["r"] * ratio)))

    def draw(self, surface, mouse_pos):
        pygame.draw.circle(surface, (60, 45, 80), (int(self.x), int(self.y)), int(self.aa_range), 1)
        if self.locked_target is not None:
            pygame.draw.circle(surface, PURPLE, (int(self.locked_target.x), int(self.locked_target.y)),
                               self.locked_target.radius + 5, 1)

        self._draw_effects(surface)

        # วาดขนนกเหล็กที่ปักอยู่บนพื้น
        for f in self.planted_feathers:
            fx, fy = int(f["x"]), int(f["y"])
            pygame.draw.polygon(surface, (35, 20, 50), [(fx, fy - 12), (fx + 5, fy + 4), (fx - 5, fy + 4)])
            pygame.draw.polygon(surface, PURPLE, [(fx, fy - 12), (fx + 5, fy + 4), (fx - 5, fy + 4)], 1)

        for rf in self.recalling_feathers:
            pygame.draw.circle(surface, GOLD_BRIGHT, (int(rf["x"]), int(rf["y"])), 6)

        for p in self.projectiles:
            p.draw(surface)

        ix, iy = int(self.x), int(self.y)
        atk_prog = 0.65 if self.aa_cd > 0.55 else 0.0
        pose = "spin" if self.dash_timer > 0 else ("ult" if len(self.ult_crows) > 0 else None)
        draw_chibi_hero_model(
            surface, self, "RAVEN", self.facing_angle,
            is_moving=getattr(self, "_is_moving", False),
            attack_prog=atk_prog, skill_pose=pose
        )

        # คงจุดแสดงจำนวน Passive Stack (สูงสุด 12 จุด) ไว้รอบตัวละคร
        if self.feather_stacks > 0:
            for i in range(self.feather_stacks):
                ang = math.pi * 0.15 + (i / 11.0) * (math.pi * 0.70)
                sx = ix + math.cos(ang) * (self.radius + 8)
                sy = iy + math.sin(ang) * (self.radius + 8)
                pygame.draw.circle(surface, GOLD_BRIGHT, (int(sx), int(sy)), 3)

        # วาดอีกาของสกิล 2 (ออกล่า) พร้อมเส้นพลังงานเชื่อมจังหวะอัญเชิญ
        if self.hunt_crow_timer > 0:
            if self.hunt_crow_timer > 4.65:
                pygame.draw.line(surface, PURPLE, (ix, iy), (int(self.hunt_crow_pos[0]), int(self.hunt_crow_pos[1])), 2)
            self._draw_crow_with_trail(surface, self.hunt_crow_pos[0], self.hunt_crow_pos[1], self.hunt_crow_trail, col=PURPLE, core_col=WHITE, size=10)

        # วาดฝูงอีกาของสกิล 4 Ultimate (พิพากษา) + สัญลักษณ์ใบ้บนตัวเป้าหมาย
        silenced_drawn = set()
        for crow in self.ult_crows:
            if crow["spawn_anim"] < 1.0:
                pygame.draw.line(surface, GOLD_BRIGHT, (ix, iy), (int(crow["x"]), int(crow["y"])), 1)
            self._draw_crow_with_trail(
                surface, crow["x"], crow["y"], crow["trail"],
                col=GOLD_BRIGHT, core_col=PURPLE, size=9, scale=0.5 + 0.5 * crow["spawn_anim"]
            )
            tgt = crow["target"]
            if tgt is not None and id(tgt) not in silenced_drawn and getattr(tgt, "silence_timer", 0.0) > 0:
                silenced_drawn.add(id(tgt))
                tx, ty = int(tgt.x), int(tgt.y - tgt.radius - 14)
                pygame.draw.circle(surface, PURPLE, (tx, ty), 7, 2)
                pygame.draw.line(surface, GOLD_BRIGHT, (tx - 5, ty - 5), (tx + 5, ty + 5), 2)
