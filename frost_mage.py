import pygame
import math
import random
from settings import *
from hero_bridge import HeroBridgeMixin
from hero_model_system import draw_chibi_hero_model

UNIT_PX = 45

class FrostMage(HeroBridgeMixin):
    def __init__(self, x, y, tree_dmg_bonus=0.0, tree_hp_bonus=0.0):
        self.name = "Frost Mage"
        self.role = "MAGE"
        self.level = 1
        self.x = float(x)
        self.y = float(y)
        self.radius = 20
        self.color = (70, 185, 250)

        self.max_hp = 620
        self.hp = self.max_hp
        self.max_ep = 120
        self.ep = self.max_ep
        self.speed = 3.2

        self.atk_cd = 0.0
        self.atk_count = 0
        self.cd = list((0.0, 0.0, 0.0, 0.0))
        self.max_cd = list((8.0, 3.0, 18.0, 35.0))
        self.ep_cost = list((20, 5, 40, 60))

        self.facing_angle = 0.0
        self.staff_glow = 0.0
        self.projectiles = list()
        self.delayed_bombs = list()
        self.orbit_orbs = list()
        self.orbit_angle = 0.0
        self.blizzard_zones = list()
        self.ult_timer = 0.0
        self.ult_tick = 0.0
        self.ice_spikes = list()
        self.particles = list()
        self._setup_bridge(tree_dmg_bonus, tree_hp_bonus, (20, 5, 40, 60))
    def apply_ice_status(self, enemy, status_type, duration):
        if status_type == "freeze":
            enemy.freeze_timer = max(getattr(enemy, "freeze_timer", 0.0), duration)
            enemy.stun_timer = max(getattr(enemy, "stun_timer", 0.0), duration)
        elif status_type == "frost":
            enemy.frost_timer = max(getattr(enemy, "frost_timer", 0.0), duration)
        elif status_type == "snow":
            enemy.snow_timer = max(getattr(enemy, "snow_timer", 0.0), duration)
            enemy.atk_speed_mult = 0.5

    def spawn_ice_burst(self, x, y, count=14, color=(180, 240, 255), speed=160):
        for _ in range(count):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(speed * 0.35, speed)
            self.particles.append({
                "x": x, "y": y,
                "vx": math.cos(ang) * spd, "vy": math.sin(ang) * spd,
                "size": random.randint(2, 5), "color": color, "timer": random.uniform(0.25, 0.6)
            })

    def basic_attack(self, tx, ty, enemies):
        if self.atk_cd > 0:
            return
        self.atk_cd = 0.75
        self.atk_count += 1
        is_passive = (self.atk_count >= 5)
        if is_passive:
            self.atk_count = 0

        ang = math.atan2(ty - self.y, tx - self.x)
        self.facing_angle = ang
        self.staff_glow = 0.3
        base_dmg = (400 + 30 * self.level) if is_passive else (200 + 60 * self.level)
        dmg = base_dmg * (1.0 + self.tree_dmg_bonus)

        tip_x = self.x + math.cos(ang) * 32
        tip_y = self.y + math.sin(ang) * 32
        self.projectiles.append({
            "x": tip_x, "y": tip_y, "vx": math.cos(ang) * 560, "vy": math.sin(ang) * 560,
            "max_dist": 7.0 * UNIT_PX, "traveled": 0.0, "dmg": dmg, "passive": is_passive, "trail": list()
        })
        self.spawn_ice_burst(tip_x, tip_y, 8 if is_passive else 4, (190, 245, 255), 90)
    def _clamp_cast_pos(self, tx, ty, max_range_units=8.0):
        dx, dy = tx - self.x, ty - self.y
        dist = math.hypot(dx, dy)
        max_px = max_range_units * UNIT_PX
        if dist > max_px and dist > 0:
            return self.x + (dx / dist) * max_px, self.y + (dy / dist) * max_px
        return tx, ty

    def cast_skill_1(self, tx, ty):
        if self.cd > 0 or self.ep < self.ep_cost:
            return
        self.ep -= self.ep_cost
        self.cd = self.max_cd
        self.staff_glow = 0.45
        cx, cy = self._clamp_cast_pos(tx, ty, 8.0)
        self.delayed_bombs.append({
            "x": cx, "y": cy, "r": 2.5 * UNIT_PX, "timer": 1.0, "max_timer": 1.0, "spin": 0.0
        })

    def cast_skill_2(self):
        if self.cd > 0 or self.ep < self.ep_cost or len(self.orbit_orbs) >= 10:
            return
        self.ep -= self.ep_cost
        self.cd = self.max_cd
        self.staff_glow = 0.35
        dmg = (180 + self.level * 40) * (1.0 + self.tree_dmg_bonus)
        self.orbit_orbs.append({"dmg": dmg})
        self.spawn_ice_burst(self.x, self.y, count=10, color=(130, 225, 255), speed=100)
    def cast_skill_3(self, tx, ty):
        if self.cd > 0 or self.ep < self.ep_cost:
            return
        self.ep -= self.ep_cost
        self.cd = self.max_cd
        self.staff_glow = 0.5
        cx, cy = self._clamp_cast_pos(tx, ty, 8.0)
        self.blizzard_zones.append({
            "x": cx, "y": cy, "r": 5.5 * UNIT_PX, "timer": 8.0, "tick": 0.0, "spin": 0.0
        })
        self.spawn_ice_burst(cx, cy, count=28, color=(200, 245, 255), speed=200)

    def cast_skill_4(self, enemies):
        if self.cd > 0 or self.ep < self.ep_cost:
            return
        self.ep -= self.ep_cost
        self.cd = self.max_cd
        self.staff_glow = 0.8
        self.ult_timer = 5.0
        self.ult_tick = 0.0
        dmg = 400.0 * (1.0 + self.tree_dmg_bonus)
        for e in enemies:
            if getattr(e, "hp", 0) > 0:
                e.hp -= dmg
                self.apply_ice_status(e, "freeze", 5.0)
                self.ice_spikes.append({"x": e.x, "y": e.y, "r": getattr(e, "radius", 18) + 12, "timer": 5.0})
                self.spawn_ice_burst(e.x, e.y, count=18, color=(150, 235, 255), speed=170)
    def update(self, dt, keys, enemies, minions=None, width=1200, height=800):
        self.atk_cd = max(0.0, self.atk_cd - dt)
        self.staff_glow = max(0.0, self.staff_glow - dt)
        for i in range(4):
            self.cd[i] = max(0.0, self.cd[i] - dt)

        mx, my = pygame.mouse.get_pos()
        self.facing_angle = math.atan2(my - self.y, mx - self.x)

        dx = keys[pygame.K_d] - keys[pygame.K_a]
        dy = keys[pygame.K_s] - keys[pygame.K_w]
        self._is_moving = (dx != 0 or dy != 0)
        if self._is_moving:
            n = math.hypot(dx, dy)
            self.x = max(self.radius, min(width - self.radius, self.x + (dx / n) * self.speed))
            self.y = max(self.radius, min(height - self.radius, self.y + (dy / n) * self.speed))

        for p in self.projectiles[:]:
            p["trail"].append((p["x"], p["y"]))
            if len(p["trail"]) > 6: p["trail"].pop(0)
            step_x, step_y = p["vx"] * dt, p["vy"] * dt
            p["x"] += step_x; p["y"] += step_y
            p["traveled"] += math.hypot(step_x, step_y)
            hit = False
            for e in enemies:
                if math.hypot(e.x - p["x"], e.y - p["y"]) <= getattr(e, "radius", 15) + 10:
                    e.hp -= p["dmg"]
                    if p["passive"]:
                        self.apply_ice_status(e, "freeze", 1.0)
                        self.ice_spikes.append({"x": e.x, "y": e.y, "r": getattr(e, "radius", 18) + 8, "timer": 1.0})
                    self.spawn_ice_burst(p["x"], p["y"], 16 if p["passive"] else 7)
                    hit = True; break
            if hit or p["traveled"] >= p["max_dist"]:
                self.projectiles.remove(p)

        for b in self.delayed_bombs[:]:
            b["timer"] -= dt
            b["spin"] += 4.5 * dt
            if b["timer"] <= 0:
                dmg = 350.0 * (1.0 + self.tree_dmg_bonus)
                for e in enemies:
                    if math.hypot(e.x - b["x"], e.y - b["y"]) <= b["r"] + getattr(e, "radius", 15):
                        e.hp -= dmg
                        self.apply_ice_status(e, "freeze", 2.5)
                        self.ice_spikes.append({"x": e.x, "y": e.y, "r": getattr(e, "radius", 18) + 10, "timer": 2.5})
                self.spawn_ice_burst(b["x"], b["y"], 32, (170, 240, 255), 240)
                self.delayed_bombs.remove(b)

        self.orbit_angle = (self.orbit_angle + 3.4 * dt) % math.tau
        orbit_r = 3.5 * UNIT_PX
        for i in range(len(self.orbit_orbs) - 1, -1, -1):
            ang = self.orbit_angle + (math.tau * i / max(1, len(self.orbit_orbs)))
            ox, oy = self.x + math.cos(ang) * orbit_r, self.y + math.sin(ang) * orbit_r
            for e in enemies:
                if math.hypot(e.x - ox, e.y - oy) <= getattr(e, "radius", 15) + 12:
                    e.hp -= self.orbit_orbs[i]["dmg"]
                    e.slow_timer = max(getattr(e, "slow_timer", 0.0), 1.35)
                    self.apply_ice_status(e, "snow", 1.35)
                    self.spawn_ice_burst(ox, oy, 12)
                    self.orbit_orbs.pop(i)
                    break

        for z in self.blizzard_zones[:]:
            z["timer"] -= dt; z["tick"] += dt; z["spin"] += 3.0 * dt
            if random.random() < 0.75:
                a, d = random.uniform(0, math.tau), random.uniform(0, z["r"])
                self.spawn_ice_burst(z["x"] + math.cos(a) * d, z["y"] + math.sin(a) * d, 1, (220, 250, 255), 55)
            if z["tick"] >= 0.5:
                z["tick"] -= 0.5
                dmg = (130 + 35 * self.level) * (1.0 + self.tree_dmg_bonus)
                for e in enemies:
                    if math.hypot(e.x - z["x"], e.y - z["y"]) <= z["r"]:
                        e.hp -= dmg
                        e.slow_timer = max(getattr(e, "slow_timer", 0.0), 0.5)
                        self.apply_ice_status(e, "frost", 0.5)
            if z["timer"] <= 0:
                self.blizzard_zones.remove(z)

        if self.ult_timer > 0:
            self.ult_timer -= dt; self.ult_tick += dt
            if self.ult_tick >= 0.5:
                self.ult_tick -= 0.5
                dot = 80.0 * (1.0 + self.tree_dmg_bonus)
                for e in enemies:
                    if getattr(e, "hp", 0) > 0:
                        e.hp -= dot
                        self.spawn_ice_burst(e.x, e.y, 5, (200, 245, 255), 90)

        for spk in self.ice_spikes[:]:
            spk["timer"] -= dt
            if spk["timer"] <= 0: self.ice_spikes.remove(spk)
        for pt in self.particles[:]:
            pt["x"] += pt["vx"] * dt; pt["y"] += pt["vy"] * dt; pt["timer"] -= dt
            if pt["timer"] <= 0: self.particles.remove(pt)
    def draw(self, screen):
        # 1. วาดพายุหิมะสกิล 3 (วงเวทเกล็ดหิมะ 6 แฉกหมุนวน)
        for z in self.blizzard_zones:
            r = int(z["r"])
            surf = pygame.Surface((r * 2 + 10, r * 2 + 10), pygame.SRCALPHA)
            c = r + 5
            pygame.draw.circle(surf, (90, 195, 255, 55), (c, c), r)
            pygame.draw.circle(surf, (190, 245, 255, 200), (c, c), r, 3)
            for k in range(3):
                a = z["spin"] + k * (math.pi / 3)
                p1 = (c + math.cos(a) * r * 0.9, c + math.sin(a) * r * 0.9)
                p2 = (c - math.cos(a) * r * 0.9, c - math.sin(a) * r * 0.9)
                pygame.draw.line(surf, (220, 250, 255, 110), p1, p2, 2)
            screen.blit(surf, (int(z["x"] - c), int(z["y"] - c)))

        # 2. วาดวงชาร์จสกิล 1 (วงเวทหดเข้าจุดระเบิด + ดาวหกแฉก)
        for b in self.delayed_bombs:
            r = int(b["r"])
            prog = 1.0 - (b["timer"] / b["max_timer"])
            surf = pygame.Surface((r * 2 + 10, r * 2 + 10), pygame.SRCALPHA)
            c = r + 5
            pygame.draw.circle(surf, (110, 215, 255, 75), (c, c), r)
            pygame.draw.circle(surf, (220, 250, 255, 240), (c, c), max(4, int(r * (1.0 - prog))), 3)
            screen.blit(surf, (int(b["x"] - c), int(b["y"] - c)))

        # 3. วาดผลึกน้ำแข็งเกาะศัตรูที่ติดสถานะ Freeze
        for spk in self.ice_spikes:
            r = int(spk["r"])
            pts = [(spk["x"] + math.cos(k * math.pi / 3) * r, spk["y"] + math.sin(k * math.pi / 3) * r) for k in range(6)]
            pygame.draw.polygon(screen, (175, 240, 255), pts, 3)

        # 4. วาดลูกแก้วน้ำแข็งสกิล 2 โคจรรอบตัว + หางแสง
        orbit_r = 3.5 * UNIT_PX
        for i in range(len(self.orbit_orbs)):
            ang = self.orbit_angle + (math.tau * i / len(self.orbit_orbs))
            ox, oy = int(self.x + math.cos(ang) * orbit_r), int(self.y + math.sin(ang) * orbit_r)
            pygame.draw.circle(screen, (110, 215, 255), (ox, oy), 12)
            pygame.draw.circle(screen, (235, 252, 255), (ox, oy), 6)

        # 5. วาดกระสุนหอกน้ำแข็ง + หางแสง Trail
        for p in self.projectiles:
            if len(p["trail"]) > 1:
                pygame.draw.lines(screen, (120, 220, 255), False, [(int(tx), int(ty)) for tx, ty in p["trail"]], 6 if p["passive"] else 3)
            ang = math.atan2(p["vy"], p["vx"])
            length = 28 if p["passive"] else 18
            tip = (p["x"] + math.cos(ang) * length, p["y"] + math.sin(ang) * length)
            tail = (p["x"] - math.cos(ang) * length, p["y"] - math.sin(ang) * length)
            pygame.draw.line(screen, (100, 220, 255) if p["passive"] else (180, 240, 255), tail, tip, 9 if p["passive"] else 5)
            pygame.draw.line(screen, (255, 255, 255), tail, tip, 3 if p["passive"] else 2)

        # 6. วาดเกล็ดหิมะ Particles & ออร่าอัลติขอบจอ
        for pt in self.particles:
            pygame.draw.circle(screen, pt["color"], (int(pt["x"]), int(pt["y"])), pt["size"])
        if self.ult_timer > 0:
            w, h = screen.get_size()
            pygame.draw.rect(screen, (160, 240, 255), (0, 0, w, h), 8)

        # 7. วาดตัวละครตุ๊กตาจอมเวทย์เหมันต์ Chibi
        if self.atk_count >= 4:
            pygame.draw.circle(screen, (180, 245, 255), (int(self.x), int(self.y)), self.radius + 7, 2)
        atk_prog = 0.75 if self.staff_glow > 0 else 0.0
        pose = "ult" if self.ult_timer > 0 else None
        draw_chibi_hero_model(
            screen, self, "FROST", self.facing_angle,
            is_moving=getattr(self, "_is_moving", False),
            attack_prog=atk_prog, skill_pose=pose
        )

