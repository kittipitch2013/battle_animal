# ================= earth_guardian.py (ส่วนที่ 1 / 4) =================
import pygame
import math
import random
from settings import *
from hero_bridge import HeroBridgeMixin
from hero_model_system import draw_chibi_hero_model

UNIT_PX = 45

class EarthGuardian(HeroBridgeMixin):
    def __init__(self, x, y, tree_dmg_bonus=0.0, tree_hp_bonus=0.0):
        self.name = "Earth Guardian"
        self.role = "TANK / MAGE"
        self.level = 1
        self.x = float(x)
        self.y = float(y)
        self.radius = 22
        self.color = (145, 95, 50)

        self.max_hp = 800
        self.hp = self.max_hp
        self.max_ep = 100
        self.ep = self.max_ep
        self.speed = 2.0
        self.phys_armor = 0
        self.magic_armor = 0

        self.atk_cd = 0.0
        self.cd = [0.0, 0.0, 0.0, 0.0]
        self.max_cd = [7.5, 10.0, 18.0, 40.0]
        self.ep_cost = [25, 30, 40, 60]

        self.facing_angle = 0.0
        self.swing_timer = 0.0
        self.swing_dir = 1
        self.rune_angle = 0.0
        self.iron_body_timer = 0.0

        self.s3_charging = False
        self.s3_timer = 0.0
        self.s3_angle = 0.0

        # สกิล 4 (V): อัลติเมทปักหลักเล็งวงถล่มสไตล์ต้นไม้ (Y'bneth)
        self.ult_active = False
        self.ult_timer = 0.0
        self.ult_tick = 0.0
        self.ult_meteor_tick = 0.0
        self.ult_x = self.x
        self.ult_y = self.y
        self.ult_max_range = 10.0 * UNIT_PX

        self.effects = []
        self.rocks = []
        self.shielded_minion = None
        self._setup_bridge(tree_dmg_bonus, tree_hp_bonus, (25, 30, 40, 60))

    def apply_stun(self, duration):
        if self.iron_body_timer <= 0 and not self.ult_active and not self.s3_charging:
            self.stun_timer = max(getattr(self, "stun_timer", 0.0), duration)

    def apply_slow(self, duration):
        if self.iron_body_timer <= 0 and not self.ult_active and not self.s3_charging:
            self.slow_timer = max(getattr(self, "slow_timer", 0.0), duration)

    def spawn_earth_debris(self, x, y, count=12, angle=None, spread=math.pi, speed=180):
        for _ in range(count):
            ang = random.uniform(0, math.tau) if angle is None else angle + random.uniform(-spread, spread)
            spd = random.uniform(speed * 0.45, speed)
            col = random.choice([(150, 95, 45), (115, 72, 32), (185, 130, 65), (90, 58, 28)])
            self.rocks.append({
                "x": x, "y": y, "vx": math.cos(ang) * spd, "vy": math.sin(ang) * spd,
                "size": random.randint(4, 8), "color": col, "timer": random.uniform(0.35, 0.7)
            })

    def update_passive(self, minions):
        shield_val = 300 + (self.level * 60)
        self.phys_armor = shield_val
        self.magic_armor = shield_val

        if self.shielded_minion and hasattr(self.shielded_minion, "bonus_armor"):
            self.shielded_minion.bonus_armor = 0

        nearest, min_dist = None, float("inf")
        for m in minions:
            if getattr(m, "hp", 0) > 0:
                d = math.hypot(m.x - self.x, m.y - self.y)
                if d < min_dist:
                    min_dist, nearest = d, m
        self.shielded_minion = nearest
        if nearest:
            nearest.bonus_armor = shield_val
# ================= earth_guardian.py (ส่วนที่ 2 / 4) =================
    def basic_attack(self, target_x, target_y, enemies):
        if self.atk_cd > 0 or self.ult_active or self.s3_charging:
            return
        self.atk_cd = 1.0
        angle = math.atan2(target_y - self.y, target_x - self.x)
        self.facing_angle = angle
        self.swing_timer = 0.25
        self.swing_dir *= -1

        dmg = (140 + self.level * 30) * (1.0 + self.tree_dmg_bonus)
        reach = 2.5 * UNIT_PX
        half_cone = math.radians(15)

        for e in enemies:
            dist = math.hypot(e.x - self.x, e.y - self.y)
            if dist <= reach + getattr(e, "radius", 15):
                diff = abs((math.atan2(e.y - self.y, e.x - self.x) - angle + math.pi) % (2 * math.pi) - math.pi)
                if diff <= half_cone:
                    e.hp -= dmg
                    self.spawn_earth_debris(e.x, e.y, 7, angle, 0.6, 150)

        self.effects.append({"type": "trident_arc", "x": self.x, "y": self.y, "angle": angle,
                             "r": reach, "deg": 35, "timer": 0.24, "max_t": 0.24})

    # สกิล 1 (Z): ทุบพื้น + เสาหินสีน้ำตาลพุ่งทะลุพื้นออกมาด้านหน้า
    def cast_skill_1(self, tx, ty, enemies):
        if self.cd[0] > 0 or self.ep < self.ep_cost[0] or self.ult_active:
            return
        self.ep -= self.ep_cost[0]
        self.cd[0] = self.max_cd[0]
        angle = math.atan2(ty - self.y, tx - self.x)
        self.facing_angle = angle
        self.swing_timer = 0.3
        reach = 3.2 * UNIT_PX
        half_cone = math.radians(25.0)
        dmg = (250 + self.level * 50) * (1.0 + self.tree_dmg_bonus)

        for e in enemies:
            dist = math.hypot(e.x - self.x, e.y - self.y)
            if dist <= reach + getattr(e, "radius", 15):
                diff = abs((math.atan2(e.y - self.y, e.x - self.x) - angle + math.pi) % (2 * math.pi) - math.pi)
                if diff <= half_cone:
                    e.hp -= dmg
                    e.x += math.cos(angle) * 42
                    e.y += math.sin(angle) * 42

        # สร้างเสาหินสีน้ำตาลผุดพุ่งออกมาเป็นชุดตามทิศทุบพื้น
        pillars = []
        for row in range(1, 5):
            r_dist = row * (reach / 4.2)
            for spread_i in range(-row, row + 1):
                ang_p = angle + spread_i * 0.14
                px = self.x + math.cos(ang_p) * r_dist
                py = self.y + math.sin(ang_p) * r_dist
                pillars.append((px, py, random.randint(18, 34) + row * 4))
                self.spawn_earth_debris(px, py, 4, angle, 0.5, 240)

        self.effects.append({
            "type": "ground_slam_pillars", "x": self.x, "y": self.y, "angle": angle,
            "r": reach, "deg": 50, "pillars": pillars, "timer": 0.48, "max_t": 0.48
        })

    # สกิล 2 (X): มือยักษ์ 2 ข้างตบเข้าหากัน (Clap) รวบศัตรูมากองรวมกันตรงกลาง
    def cast_skill_2(self, tx, ty, enemies):
        if self.cd[1] > 0 or self.ep < self.ep_cost[1] or self.ult_active:
            return
        self.ep -= self.ep_cost[1]
        self.cd[1] = self.max_cd[1]
        angle = math.atan2(ty - self.y, tx - self.x)
        self.facing_angle = angle
        self.swing_timer = 0.32
        reach = 4.2 * UNIT_PX
        dmg = (400 + self.level * 40) * (1.0 + self.tree_dmg_bonus)
        pull_x = self.x + math.cos(angle) * (reach * 0.58)
        pull_y = self.y + math.sin(angle) * (reach * 0.58)

        for e in enemies:
            dist = math.hypot(e.x - self.x, e.y - self.y)
            if dist <= reach + getattr(e, "radius", 15):
                diff = abs((math.atan2(e.y - self.y, e.x - self.x) - angle + math.pi) % (2 * math.pi) - math.pi)
                if diff <= math.pi / 2:
                    e.hp -= dmg
                    e.x = pull_x + random.uniform(-8, 8)
                    e.y = pull_y + random.uniform(-8, 8)
                    e.stun_timer = max(getattr(e, "stun_timer", 0.0), 0.6)

        self.spawn_earth_debris(pull_x, pull_y, 28, None, math.pi, 230)
        self.effects.append({
            "type": "giant_hands_clap", "x": self.x, "y": self.y, "px": pull_x, "py": pull_y,
            "angle": angle, "r": reach, "timer": 0.46, "max_t": 0.46
        })
# ================= earth_guardian.py (ส่วนที่ 3 / 4) =================
    def start_skill_3(self, tx, ty):
        if self.cd[2] > 0 or self.ep < self.ep_cost[2] or self.s3_charging or self.ult_active:
            return
        self.ep -= self.ep_cost[2]
        self.cd[2] = self.max_cd[2]
        self.s3_charging = True
        self.s3_timer = 1.0
        self.s3_angle = math.atan2(ty - self.y, tx - self.x)
        self.facing_angle = self.s3_angle

    # สกิล 3 (C): หนามหินพุ่งขึ้นจากเล็ก -> ใหญ่ขึ้นเรื่อยๆ + ยกลอยศัตรูขึ้นฟ้า
    def _trigger_skill_3_impact(self, enemies):
        length = 10.0 * UNIT_PX
        half_width = 1.15 * UNIT_PX
        dmg = (500 + self.level * 80) * (1.0 + self.tree_dmg_bonus)
        cos_a, sin_a = math.cos(self.s3_angle), math.sin(self.s3_angle)

        for e in enemies:
            dx, dy = e.x - self.x, e.y - self.y
            along = dx * cos_a + dy * sin_a
            perp = abs(-dx * sin_a + dy * cos_a)
            if 0 <= along <= length and perp <= half_width + getattr(e, "radius", 15):
                e.hp -= dmg
                e.knockup_timer = 0.85
                e.knockup_max = 0.85
                e.freeze_timer = max(getattr(e, "freeze_timer", 0.0), 0.85)
                self.effects.append({
                    "type": "knockup_ring", "x": e.x, "y": e.y,
                    "r": getattr(e, "radius", 18) + 16, "timer": 0.55, "max_t": 0.55
                })

        for step in range(1, 11):
            sx = self.x + cos_a * (step * UNIT_PX)
            sy = self.y + sin_a * (step * UNIT_PX)
            self.spawn_earth_debris(sx, sy, 5 + step, None, math.pi, 140 + step * 12)

        self.effects.append({
            "type": "growing_spikes", "x": self.x, "y": self.y, "angle": self.s3_angle,
            "len": length, "w": half_width * 2, "timer": 0.72, "max_t": 0.72
        })

    # สกิล 4 (V): อัลติเมทปักหลักอยู่กับที่ + Iron Body + เล็งวงด้วย WASD หรือ เมาส์
    def cast_skill_4(self, tx, ty):
        if self.cd[3] > 0 or self.ep < self.ep_cost[3] or self.ult_active:
            return
        self.ep -= self.ep_cost[3]
        self.cd[3] = self.max_cd[3]
        self.ult_active = True
        self.ult_timer = 8.0
        self.ult_tick = 0.0
        self.ult_meteor_tick = 0.0
        self.iron_body_timer = 8.0
        self.ult_x, self.ult_y = float(tx), float(ty)

    def update(self, dt, keys, enemies, minions, width=1200, height=800):
        self.atk_cd = max(0.0, self.atk_cd - dt)
        self.swing_timer = max(0.0, self.swing_timer - dt)
        self.iron_body_timer = max(0.0, self.iron_body_timer - dt)
        self.rune_angle = (self.rune_angle + 2.5 * dt) % math.tau
        for i in range(4):
            self.cd[i] = max(0.0, self.cd[i] - dt)
        self.update_passive(minions)

        if self.iron_body_timer > 0 or self.ult_active:
            self.stun_timer = 0.0
            self.slow_timer = 0.0

        mx, my = getattr(self, "last_mouse_pos", pygame.mouse.get_pos())
        if not self.s3_charging and not self.ult_active:
            self.facing_angle = math.atan2(my - self.y, mx - self.x)

        if self.s3_charging:
            self.s3_timer -= dt
            if random.random() < 0.7:
                self.spawn_earth_debris(self.x, self.y, 1, self.s3_angle, 0.3, 120)
            if self.s3_timer <= 0:
                self.s3_charging = False
                self._trigger_skill_3_impact(enemies)

        # สกิล 4 (V): ตัวละครยืนนิ่ง ได้ Iron Body และบังคับวงเป้าหมายด้วย WASD หรือ ลากเมาส์
        if self.ult_active:
            self._is_moving = False
            self.ult_timer -= dt
            self.ult_tick += dt
            self.ult_meteor_tick += dt
            r = 3.5 * UNIT_PX

            # บังคับตำแหน่งวงด้วยปุ่ม WASD / ลูกศร หรือ หากไม่กดปุ่มจะขยับตามเมาส์/นิ้วลาก
            ux_in = (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT])
            uy_in = (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (keys[pygame.K_w] or keys[pygame.K_UP])
            if ux_in != 0 or uy_in != 0:
                n_len = math.hypot(ux_in, uy_in)
                aim_spd = 420.0
                self.ult_x += (ux_in / n_len) * aim_spd * dt
                self.ult_y += (uy_in / n_len) * aim_spd * dt
            else:
                self.ult_x += (mx - self.ult_x) * min(1.0, 12.0 * dt)
                self.ult_y += (my - self.ult_y) * min(1.0, 12.0 * dt)

            # จำกัดระยะวงให้อยู่ในรัศมี 10 ช่องรอบตัว
            dx_u, dy_u = self.ult_x - self.x, self.ult_y - self.y
            d_u = math.hypot(dx_u, dy_u)
            if d_u > self.ult_max_range and d_u > 0:
                self.ult_x = self.x + (dx_u / d_u) * self.ult_max_range
                self.ult_y = self.y + (dy_u / d_u) * self.ult_max_range
            self.facing_angle = math.atan2(self.ult_y - self.y, self.ult_x - self.x)

            # ยิงกระสุนหินอุกกาบาตจากตัวละครพุ่งไปตกในวงอย่างต่อเนื่อง
            if self.ult_meteor_tick >= 0.18:
                self.ult_meteor_tick -= 0.18
                ang = random.uniform(0, math.tau)
                dist = random.uniform(0, r * 0.85)
                tx_m = self.ult_x + math.cos(ang) * dist
                ty_m = self.ult_y + math.sin(ang) * dist
                self.effects.append({"type": "meteor", "sx": self.x, "sy": self.y - 25,
                                     "tx": tx_m, "ty": ty_m, "timer": 0.24, "max_t": 0.24})
                self.spawn_earth_debris(tx_m, ty_m, 7, None, math.pi, 190)

            if self.ult_tick >= 0.45:
                self.ult_tick -= 0.45
                dmg = (135 + 35 * self.level) * (1.0 + self.tree_dmg_bonus)
                for e in enemies:
                    if math.hypot(e.x - self.ult_x, e.y - self.ult_y) <= r + getattr(e, "radius", 15):
                        e.hp -= dmg
                        e.slow_timer = max(getattr(e, "slow_timer", 0.0), 1.0)
            if self.ult_timer <= 0:
                self.ult_active = False

        elif not self.s3_charging:
            dx = (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT])
            dy = (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (keys[pygame.K_w] or keys[pygame.K_UP])
            self._is_moving = (dx != 0 or dy != 0)
            if self._is_moving:
                norm = math.hypot(dx, dy)
                self.x = max(self.radius, min(width - self.radius, self.x + (dx / norm) * self.speed))
                self.y = max(self.radius, min(height - self.radius, self.y + (dy / norm) * self.speed))

        for ef in self.effects[:]:
            ef["timer"] -= dt
            if ef["timer"] <= 0:
                self.effects.remove(ef)
        for rk in self.rocks[:]:
            rk["x"] += rk["vx"] * dt
            rk["y"] += rk["vy"] * dt
            rk["timer"] -= dt
            if rk["timer"] <= 0:
                self.rocks.remove(rk)
# ================= earth_guardian.py (ส่วนที่ 4 / 4) =================
    def _draw_cone_polygon(self, screen, x, y, angle, radius, deg, fill_rgba, border_rgba):
        surf = pygame.Surface((int(radius * 2 + 10), int(radius * 2 + 10)), pygame.SRCALPHA)
        cx = cy = int(radius + 5)
        pts = [(cx, cy)]
        half_rad = math.radians(deg / 2.0)
        for i in range(17):
            a = angle - half_rad + (2 * half_rad * i / 16.0)
            pts.append((cx + math.cos(a) * radius, cy + math.sin(a) * radius))
        pygame.draw.polygon(surf, fill_rgba, pts)
        pygame.draw.polygon(surf, border_rgba, pts, 3)
        screen.blit(surf, (int(x - cx), int(y - cy)))

    def _draw_giant_stone_hand(self, screen, hx, hy, angle, side, scale=1.0):
        # วาดมือศิลายักษ์ 5 นิ้วตบเข้าหากัน
        cos_a, sin_a = math.cos(angle), math.sin(angle)
        px, py = -sin_a * side, cos_a * side
        palm_r = int(20 * scale)
        pygame.draw.circle(screen, (145, 95, 48), (int(hx), int(hy)), palm_r)
        pygame.draw.circle(screen, (235, 185, 95), (int(hx), int(hy)), palm_r, 3)
        for f_off in (-12, -4, 4, 12):
            fx1 = hx + cos_a * f_off + px * 10
            fy1 = hy + sin_a * f_off + py * 10
            fx2 = fx1 + px * (16 * scale)
            fy2 = fy1 + py * (16 * scale)
            pygame.draw.line(screen, (165, 110, 55), (int(fx1), int(fy1)), (int(fx2), int(fy2)), max(3, int(6 * scale)))
            pygame.draw.line(screen, (245, 200, 110), (int(fx1), int(fy1)), (int(fx2), int(fy2)), 2)

    def draw(self, screen):
        # 1. วาดวงเวทสกิล 4 (V) + ระยะขอบเขต 10 ช่อง
        if self.ult_active:
            pygame.draw.circle(screen, (140, 100, 50), (int(self.x), int(self.y)), int(self.ult_max_range), 1)
            r = int(3.5 * UNIT_PX)
            surf = pygame.Surface((r * 2 + 10, r * 2 + 10), pygame.SRCALPHA)
            c = r + 5
            pygame.draw.circle(surf, (130, 80, 35, 75), (c, c), r)
            pygame.draw.circle(surf, (235, 175, 70, 230), (c, c), r, 3)
            hex_pts = [(c + math.cos(self.rune_angle + k * math.pi / 3) * (r * 0.82),
                        c + math.sin(self.rune_angle + k * math.pi / 3) * (r * 0.82)) for k in range(6)]
            pygame.draw.polygon(surf, (255, 200, 90, 160), hex_pts, 2)
            screen.blit(surf, (int(self.ult_x - c), int(self.ult_y - c)))
            pygame.draw.line(screen, (235, 175, 70), (int(self.x), int(self.y)), (int(self.ult_x), int(self.ult_y)), 2)

        # 2. วาดเส้นชาร์จสกิล 3
        if self.s3_charging:
            ex = self.x + math.cos(self.s3_angle) * (10 * UNIT_PX)
            ey = self.y + math.sin(self.s3_angle) * (10 * UNIT_PX)
            pygame.draw.line(screen, (255, 190, 60), (self.x, self.y), (ex, ey), int(2 * UNIT_PX))

        # 3. วาดเอฟเฟกต์สกิลทั้งหมด
        for ef in self.effects:
            ratio = ef["timer"] / ef["max_t"]
            prog = 1.0 - ratio

            if ef["type"] == "trident_arc":
                self._draw_cone_polygon(screen, ef["x"], ef["y"], ef["angle"], ef["r"], ef["deg"],
                                        (235, 190, 95, int(110 * ratio)), (255, 235, 160, int(230 * ratio)))

            # สกิล 1: ทุบพื้นแล้วมีเสาหินสีน้ำตาลพุ่งทะลุพื้นออกมา
            elif ef["type"] == "ground_slam_pillars":
                self._draw_cone_polygon(screen, ef["x"], ef["y"], ef["angle"], ef["r"], ef["deg"],
                                        (135, 80, 32, int(130 * ratio)), (215, 150, 65, int(230 * ratio)))
                pop_scale = math.sin(min(1.0, prog * 1.4) * (math.pi / 2))
                for px, py, max_h in ef["pillars"]:
                    cur_h = max_h * pop_scale * (0.5 + 0.5 * ratio)
                    w_half = 8 + cur_h * 0.22
                    pts = [
                        (px, py - cur_h),
                        (px + w_half, py + 5),
                        (px, py + 10),
                        (px - w_half, py + 5),
                    ]
                    pygame.draw.polygon(screen, (130, 82, 38), pts)
                    pygame.draw.polygon(screen, (95, 58, 25), [(px, py - cur_h), (px + w_half, py + 5), (px, py + 10)])
                    pygame.draw.polygon(screen, (220, 170, 95), pts, 2)

            # สกิล 2: มือยักษ์ 2 ข้างตบเข้าหากัน (Clap) รวบศัตรูตรงกลาง
            elif ef["type"] == "giant_hands_clap":
                perp_x, perp_y = -math.sin(ef["angle"]), math.cos(ef["angle"])
                clap_dist = (1.0 - min(1.0, prog * 1.8)) * 95.0
                for side in (-1, 1):
                    hx = ef["px"] + perp_x * side * clap_dist
                    hy = ef["py"] + perp_y * side * clap_dist
                    self._draw_giant_stone_hand(screen, hx, hy, ef["angle"], -side, scale=1.15)
                if prog >= 0.45:
                    ring_r = int((1.0 - ratio) * 90)
                    pygame.draw.circle(screen, (255, 210, 100), (int(ef["px"]), int(ef["py"])), ring_r, max(2, int(6 * ratio)))

            # สกิล 3: หนามหินพุ่งขึ้นจากเล็ก -> ใหญ่ขึ้นเรื่อยๆ ตามระยะทาง
            elif ef["type"] == "growing_spikes":
                cos_a, sin_a = math.cos(ef["angle"]), math.sin(ef["angle"])
                px, py = -sin_a, cos_a
                wave_front = min(10.0, prog * 18.0)
                for step in range(1, 11):
                    if step > wave_front:
                        continue
                    bx = ef["x"] + cos_a * (step * UNIT_PX)
                    by = ef["y"] + sin_a * (step * UNIT_PX)
                    # ขนาดใหญ่ขึ้นเรื่อยๆ ตามระยะ step (1 -> 10)
                    grow_mult = 0.55 + (step * 0.16)
                    spike_h = (22.0 * grow_mult) * ratio
                    spike_w = (12.0 * grow_mult) * ratio
                    # หนามหลักพุ่งชี้ขึ้นฟ้า + ฐานหนาม
                    tri = [
                        (bx, by - spike_h * 1.5),
                        (bx + px * spike_w + cos_a * (spike_w * 0.6), by + py * spike_w + sin_a * (spike_w * 0.6)),
                        (bx - px * spike_w + cos_a * (spike_w * 0.6), by - py * spike_w + sin_a * (spike_w * 0.6)),
                    ]
                    pygame.draw.polygon(screen, (145, 92, 42), tri)
                    pygame.draw.polygon(screen, (250, 205, 110), tri, 2)

            elif ef["type"] == "knockup_ring":
                lift_y = int(ef["y"] - prog * 55)
                pygame.draw.ellipse(screen, (255, 210, 95), (int(ef["x"] - ef["r"]), lift_y - 6, int(ef["r"] * 2), 12), max(1, int(4 * ratio)))

            elif ef["type"] == "meteor":
                # กระสุนหินพุ่งโค้งจากตัวละครไปยังจุดตกในวงสกิล 4
                cur_x = ef["sx"] + (ef["tx"] - ef["sx"]) * prog
                arc_h = math.sin(prog * math.pi) * 140.0
                cur_y = ef["sy"] + (ef["ty"] - ef["sy"]) * prog - arc_h
                pygame.draw.circle(screen, (255, 150, 45), (int(cur_x), int(cur_y)), 14)
                pygame.draw.circle(screen, (140, 88, 40), (int(cur_x), int(cur_y)), 10)
                pygame.draw.circle(screen, (255, 225, 110), (int(cur_x), int(cur_y)), 5)

        # 4. วาดเศษก้อนหินสีน้ำตาลกระเด็น
        for rk in self.rocks:
            pygame.draw.rect(screen, rk["color"], (int(rk["x"]), int(rk["y"]), rk["size"], rk["size"]))

        # 5. วาดออร่า Iron Body รอบตัวเมื่อใช้สกิล 4 หรือชาร์จสกิล 3
        if self.iron_body_timer > 0 or self.ult_active:
            pygame.draw.circle(screen, (255, 200, 75), (int(self.x), int(self.y)), self.radius + 8, 3)

        # 6. วาดตัวละคร Chibi + ก้อนหินรูนเกราะศิลา
        atk_prog = 1.0 - (self.swing_timer / 0.25) if self.swing_timer > 0 else 0.0
        pose = "charge" if self.s3_charging else ("ult" if self.ult_active else None)
        draw_chibi_hero_model(
            screen, self, "EARTH", self.facing_angle,
            is_moving=getattr(self, "_is_moving", False),
            attack_prog=atk_prog, skill_pose=pose
        )

        for k in range(3):
            ra = self.rune_angle + k * (math.tau / 3)
            rx, ry = int(self.x + math.cos(ra) * (self.radius + 9)), int(self.y + math.sin(ra) * (self.radius + 9))
            pygame.draw.rect(screen, (220, 175, 85), (rx - 4, ry - 4, 8, 8))
        if self.shielded_minion and getattr(self.shielded_minion, "hp", 0) > 0:
            pygame.draw.line(screen, (220, 175, 85), (self.x, self.y), (self.shielded_minion.x, self.shielded_minion.y), 2)
