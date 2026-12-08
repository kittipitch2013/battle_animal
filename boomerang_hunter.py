import pygame
import math
import random
from settings import *
from hero_bridge import HeroBridgeMixin
from hero_model_system import draw_chibi_hero_model

UNIT_PX = 45

class BoomerangHunter(HeroBridgeMixin):
    def __init__(self, x, y, tree_dmg_bonus=0.0, tree_hp_bonus=0.0):
        self.name = "Boomerang Hunter"
        self.role = "MARKSMAN"
        self.level = 1
        self.x = float(x)
        self.y = float(y)
        self.radius = 20
        self.color = (235, 160, 45)

        self.max_hp = 640
        self.hp = self.max_hp
        self.max_ep = 100
        self.ep = self.max_ep
        self.speed = 3.5

        self.atk_cd = 0.0
        self.cd = list((0.0, 0.0, 0.0, 0.0))
        self.max_cd = list((12.0, 5.0, 5.0, 25.0))
        self.ep_cost = list((25, 15, 20, 0))

        self.facing_angle = 0.0
        self.passive_timer = 0.0
        self.passive_stacks = 0
        self.s1_buff_timer = 0.0
        self.wind_angle = 0.0

        self.s2_queue = 0
        self.s2_fire_tick = 0.0
        self.s2_bullets = list()

        self.boomerangs = list()
        self.afterimages = list()
        self.shockwaves = list()
        self.sparks = list()
        self._setup_bridge(tree_dmg_bonus, tree_hp_bonus, (25, 15, 20, 0))
    def _dmg_mult(self):
        return (1.0 + 0.02 * self.passive_stacks) * (1.0 + self.tree_dmg_bonus)

    def _atk_speed_mult(self):
        mult = 1.0 + (0.01 * self.passive_stacks)
        if self.s1_buff_timer > 0:
            mult += 1.50
        return mult

    def has_boomerang_in_hand(self):
        # บูมเมอแรงจะอยู่ในมือก็ต่อเมื่อไม่มีบูมเมอแรงโจมตีปกติกำลังบินอยู่กลางอากาศ
        return not any(not bm["is_ult"] for bm in self.boomerangs)

    def spawn_sparks(self, x, y, count=10, color=(255, 210, 90), speed=180):
        for _ in range(count):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(speed * 0.4, speed)
            self.sparks.append({
                "x": x, "y": y, "vx": math.cos(ang) * spd, "vy": math.sin(ang) * spd,
                "size": random.randint(2, 4), "color": color, "timer": random.uniform(0.2, 0.4)
            })

    def basic_attack(self, tx, ty, enemies=None):
        # ต้องรอให้บูมเมอแรงบินกลับมาเข้ามือก่อนจึงจะปาครั้งต่อไปได้
        if self.atk_cd > 0 or not self.has_boomerang_in_hand():
            return
        self.atk_cd = 0.45 / self._atk_speed_mult()
        ang = math.atan2(ty - self.y, tx - self.x)
        self.facing_angle = ang
        dmg = (150 + self.level * 20) * self._dmg_mult()
        spd = 680.0 * min(1.8, self._atk_speed_mult())

        self.boomerangs.append({
            "x": self.x + math.cos(ang) * 20, "y": self.y + math.sin(ang) * 20,
            "angle": ang, "spin": ang, "dist": 0.0, "max_dist": 7.0 * UNIT_PX,
            "speed": spd, "returning": False, "dmg": dmg,
            "hit_out": set(), "hit_back": set(),
            "is_ult": False, "radius": 20, "trail": list()
        })
        self.spawn_sparks(self.x + math.cos(ang) * 20, self.y + math.sin(ang) * 20, 8, (255, 225, 130), 140)
    def cast_skill_1(self):
        if self.cd > 0 or self.ep < self.ep_cost:
            return
        self.ep -= self.ep_cost
        self.cd = self.max_cd
        self.s1_buff_timer = 5.0
        self.shockwaves.append({"x": self.x, "y": self.y, "r": 55, "color": (255, 190, 60), "timer": 0.3, "max_t": 0.3})
        self.spawn_sparks(self.x, self.y, 20, (255, 170, 50), 210)

    def cast_skill_2(self):
        if self.cd > 0 or self.ep < self.ep_cost:
            return
        self.ep -= self.ep_cost
        self.cd = self.max_cd
        self.s2_queue = 20
        self.s2_fire_tick = 0.0
        self.shockwaves.append({"x": self.x, "y": self.y, "r": 45, "color": (255, 140, 40), "timer": 0.25, "max_t": 0.25})
    def cast_skill_3(self, tx, ty, width=1200, height=800):
        if self.cd > 0 or self.ep < self.ep_cost:
            return
        self.ep -= self.ep_cost
        self.cd = self.max_cd
        ang = math.atan2(ty - self.y, tx - self.x)
        self.facing_angle = ang
        dash_dist = 4.0 * UNIT_PX

        self.shockwaves.append({"x": self.x, "y": self.y, "r": 40, "color": (120, 235, 255), "timer": 0.25, "max_t": 0.25})
        for i in range(6):
            t = i / 5.0
            self.afterimages.append({
                "x": self.x + math.cos(ang) * dash_dist * t,
                "y": self.y + math.sin(ang) * dash_dist * t,
                "timer": 0.35
            })

        self.x = max(self.radius, min(width - self.radius, self.x + math.cos(ang) * dash_dist))
        self.y = max(self.radius, min(height - self.radius, self.y + math.sin(ang) * dash_dist))
        self.shockwaves.append({"x": self.x, "y": self.y, "r": 48, "color": (120, 235, 255), "timer": 0.28, "max_t": 0.28})
        self.spawn_sparks(self.x, self.y, 16, (150, 240, 255), 180)

    def cast_skill_4(self, tx, ty, width=1200, height=800):
        if self.cd > 0:
            return
        self.cd = self.max_cd
        ang = math.atan2(ty - self.y, tx - self.x)
        self.facing_angle = ang
        map_reach = math.hypot(width, height)
        dmg = 800.0 * self._dmg_mult()

        self.shockwaves.append({"x": self.x, "y": self.y, "r": 70, "color": (255, 80, 50), "timer": 0.35, "max_t": 0.35})
        self.boomerangs.append({
            "x": self.x, "y": self.y, "angle": ang, "spin": ang,
            "dist": 0.0, "max_dist": map_reach, "speed": map_reach / 1.0,
            "returning": False, "dmg": dmg, "hit_out": set(), "hit_back": set(),
            "is_ult": True, "radius": 48, "trail": list()
        })
    def update(self, dt, keys, enemies, minions=None, width=1200, height=800):
        self.atk_cd = max(0.0, self.atk_cd - dt)
        self.s1_buff_timer = max(0.0, self.s1_buff_timer - dt)
        self.wind_angle = (self.wind_angle + 9.0 * dt) % math.tau
        for i in range(4):
            self.cd[i] = max(0.0, self.cd[i] - dt)

        mx, my = pygame.mouse.get_pos()
        self.facing_angle = math.atan2(my - self.y, mx - self.x)

        self.passive_timer += dt
        if self.passive_timer >= 60.0:
            self.passive_timer -= 60.0
            self.passive_stacks += 1

        dx = keys[pygame.K_d] - keys[pygame.K_a]
        dy = keys[pygame.K_s] - keys[pygame.K_w]
        self._is_moving = (dx != 0 or dy != 0)
        if self._is_moving:
            n = math.hypot(dx, dy)
            self.x = max(self.radius, min(width - self.radius, self.x + (dx / n) * self.speed))
            self.y = max(self.radius, min(height - self.radius, self.y + (dy / n) * self.speed))

        if self.s2_queue > 0:
            self.s2_fire_tick -= dt
            if self.s2_fire_tick <= 0:
                self.s2_fire_tick = 0.035
                alive = sorted([e for e in enemies if getattr(e, "hp", 0) > 0],
                               key=lambda e: math.hypot(e.x - self.x, e.y - self.y))[:3]
                if alive:
                    target = alive[self.s2_queue % len(alive)]
                    dmg = (80 + self.level * 40) * self._dmg_mult()
                    spread = random.uniform(-0.25, 0.25)
                    ang_s = math.atan2(target.y - self.y, target.x - self.x) + spread
                    self.s2_bullets.append({
                        "x": self.x + math.cos(ang_s) * 16, "y": self.y + math.sin(ang_s) * 16,
                        "target": target, "dmg": dmg, "trail": list()
                    })
                self.s2_queue -= 1

        for b in self.s2_bullets[:]:
            t = b["target"]
            if getattr(t, "hp", 0) <= 0:
                self.s2_bullets.remove(b); continue
            b["trail"].append((b["x"], b["y"]))
            if len(b["trail"]) > 5: b["trail"].pop(0)
            ang = math.atan2(t.y - b["y"], t.x - b["x"])
            b["x"] += math.cos(ang) * 820 * dt
            b["y"] += math.sin(ang) * 820 * dt
            if math.hypot(t.x - b["x"], t.y - b["y"]) <= getattr(t, "radius", 15) + 10:
                t.hp -= b["dmg"]
                self.spawn_sparks(b["x"], b["y"], 5, (255, 200, 70), 150)
                self.s2_bullets.remove(b)

        for bm in self.boomerangs[:]:
            bm["spin"] = (bm["spin"] + (24.0 if bm["is_ult"] else 20.0) * dt) % math.tau
            bm["trail"].append((bm["x"], bm["y"]))
            if len(bm["trail"]) > (12 if bm["is_ult"] else 8): bm["trail"].pop(0)

            if not bm["returning"]:
                step = bm["speed"] * dt
                bm["x"] += math.cos(bm["angle"]) * step
                bm["y"] += math.sin(bm["angle"]) * step
                bm["dist"] += step
                if bm["dist"] >= bm["max_dist"]:
                    bm["returning"] = True
                    self.spawn_sparks(bm["x"], bm["y"], 10, (255, 230, 120), 160)
            else:
                ang = math.atan2(self.y - bm["y"], self.x - bm["x"])
                bm["x"] += math.cos(ang) * bm["speed"] * dt
                bm["y"] += math.sin(ang) * bm["speed"] * dt
                # เมื่อบินกลับมาถึงมือตัวละคร จะหายจากกลางอากาศและกลับมาอยู่ในมือทันที
                if math.hypot(self.x - bm["x"], self.y - bm["y"]) <= self.radius + 16:
                    self.spawn_sparks(self.x, self.y, 8, (255, 235, 150), 120)
                    self.boomerangs.remove(bm); continue

            hit_set = bm["hit_back"] if bm["returning"] else bm["hit_out"]
            for e in enemies:
                if id(e) not in hit_set and math.hypot(e.x - bm["x"], e.y - bm["y"]) <= bm["radius"] + getattr(e, "radius", 15):
                    hit_set.add(id(e))
                    e.hp -= bm["dmg"]
                    if bm["is_ult"]:
                        e.slow_timer = max(getattr(e, "slow_timer", 0.0), 3.0)
                    self.spawn_sparks(e.x, e.y, 14 if bm["is_ult"] else 8, (255, 190, 70), 200)

        for af in self.afterimages[:]:
            af["timer"] -= dt
            if af["timer"] <= 0: self.afterimages.remove(af)
        for sw in self.shockwaves[:]:
            sw["timer"] -= dt
            if sw["timer"] <= 0: self.shockwaves.remove(sw)
        for sp in self.sparks[:]:
            sp["x"] += sp["vx"] * dt; sp["y"] += sp["vy"] * dt; sp["timer"] -= dt
            if sp["timer"] <= 0: self.sparks.remove(sp)
    def _draw_boomerang_shape(self, screen, x, y, angle, size, main_col, edge_col, thickness=5):
        # วาดรูปทรงบูมเมอแรงโค้ง V-Blade 2 ปีก + ขอบคมแสง
        a_tip = angle
        a_left = angle + 2.15
        a_right = angle - 2.15
        a_inner = angle + math.pi

        p_tip = (x + math.cos(a_tip) * (size * 0.55), y + math.sin(a_tip) * (size * 0.55))
        p_left = (x + math.cos(a_left) * size, y + math.sin(a_left) * size)
        p_right = (x + math.cos(a_right) * size, y + math.sin(a_right) * size)
        p_in = (x + math.cos(a_inner) * (size * 0.15), y + math.sin(a_inner) * (size * 0.15))

        poly = [p_left, p_tip, p_right, p_in]
        pygame.draw.polygon(screen, main_col, poly)
        pygame.draw.polygon(screen, edge_col, poly, max(2, thickness // 2))

    def draw(self, screen):
        # 1. วาดคลื่นกระแทกและเงาติดตาสกิล 3
        for sw in self.shockwaves:
            prog = 1.0 - (sw["timer"] / sw["max_t"])
            pygame.draw.circle(screen, sw["color"], (int(sw["x"]), int(sw["y"])), int(sw["r"] * prog) + 6, 3)

        for af in self.afterimages:
            alpha = int(175 * (af["timer"] / 0.35))
            surf = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(surf, (100, 225, 255, alpha), (self.radius, self.radius), self.radius)
            screen.blit(surf, (int(af["x"] - self.radius), int(af["y"] - self.radius)))

        # 2. วาดกระสุนใบมีดสกิล 2 + หางแสง
        for b in self.s2_bullets:
            if len(b["trail"]) > 1:
                pygame.draw.lines(screen, (255, 160, 40), False, [(int(tx), int(ty)) for tx, ty in b["trail"]], 3)
            pygame.draw.circle(screen, (255, 235, 130), (int(b["x"]), int(b["y"])), 5)

        # 3. วาดบูมเมอแรงที่กำลังบินไป-กลับกลางอากาศ + วงลมเฉือน
        for bm in self.boomerangs:
            if len(bm["trail"]) > 1:
                pygame.draw.lines(screen, (255, 110, 40) if bm["is_ult"] else (255, 210, 95),
                                  False, [(int(px), int(py)) for px, py in bm["trail"]], 10 if bm["is_ult"] else 4)
            r = bm["radius"]
            # วงลมหมุนรอบใบมีด
            pygame.draw.circle(screen, (255, 150, 60) if bm["is_ult"] else (255, 230, 140),
                               (int(bm["x"]), int(bm["y"])), r, 2)
            col_m = (240, 75, 35) if bm["is_ult"] else (235, 165, 45)
            col_e = (255, 240, 170) if bm["is_ult"] else (255, 250, 210)
            self._draw_boomerang_shape(screen, bm["x"], bm["y"], bm["spin"], r, col_m, col_e, 8 if bm["is_ult"] else 4)

        # 4. วาดประกายไฟ Sparks & ออร่าพายุสกิล 1
        for sp in self.sparks:
            pygame.draw.circle(screen, sp["color"], (int(sp["x"]), int(sp["y"])), sp["size"])

        if self.s1_buff_timer > 0:
            for k in range(2):
                a = self.wind_angle + k * math.pi
                rect = pygame.Rect(self.x - self.radius - 10, self.y - self.radius - 10,
                                   (self.radius + 10) * 2, (self.radius + 10) * 2)
                pygame.draw.arc(screen, (255, 180, 50), rect, a, a + 1.8, 3)

        # 5. วาดตัวละครตุ๊กตานักล่าบูมเมอแรง Chibi
        atk_prog = 0.7 if not self.has_boomerang_in_hand() else 0.0
        pose = "dash" if len(self.afterimages) > 0 else ("spin" if self.s1_buff_timer > 0 else None)
        draw_chibi_hero_model(
            screen, self, "BOOMERANG", self.facing_angle,
            is_moving=getattr(self, "_is_moving", False),
            attack_prog=atk_prog, skill_pose=pose
        )
