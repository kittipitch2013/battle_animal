import pygame
import math
import random
from settings import *
from hero_bridge import HeroBridgeMixin
from hero_model_system import draw_chibi_hero_model

UNIT_PX = 45

class Assassin(HeroBridgeMixin):
    def __init__(self, x, y, tree_dmg_bonus=0.0, tree_hp_bonus=0.0):
        self.name = "Assassin"
        self.role = "ASSASSIN"
        self.level = 1
        self.x = float(x)
        self.y = float(y)
        self.radius = 19
        self.color = (65, 45, 95)

        self.max_hp = 610
        self.hp = self.max_hp
        self.max_ep = 110
        self.ep = self.max_ep
        self.base_speed = 3.8
        self.speed = self.base_speed
        self.atk_cd = 0.0
        self.cd = list((0.0, 0.0, 0.0, 0.0))
        self.max_cd = list((5.0, 8.0, 15.0, 30.0))
        self.ep_cost = list((25, 35, 50, 65))

        self.facing_angle = 0.0
        self.swing_timer = 0.0
        self.swing_dir = 1
        self.giant_sword_timer = 0.0
        self.giant_sword_angle = 0.0

        self.passive_timer = 0.0
        self.stealth_timer = 0.0
        self.s1_speed_timer = 0.0
        self.next_atk_crit = False
        self.next_atk_line_slash = False

        self.s3_active_timer = 0.0
        self.s3_cycle_timer = 0.0
        self.s3_blink_stealth = 0.0

        self.slashes = list()
        self.afterimages = list()
        self.smoke = list()
        self._setup_bridge(tree_dmg_bonus, tree_hp_bonus, (25, 35, 50, 65))
    @property
    def is_invisible(self):
        return self.stealth_timer > 0.0 or self.s3_blink_stealth > 0.0

    def _break_normal_stealth(self):
        if self.stealth_timer > 0.0:
            self.stealth_timer = 0.0
            self.spawn_smoke(self.x, self.y, 12, (140, 90, 190))

    def spawn_smoke(self, x, y, count=10, color=(120, 80, 160), speed=150):
        for _ in range(count):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(speed * 0.35, speed)
            self.smoke.append({
                "x": x, "y": y, "vx": math.cos(ang) * spd, "vy": math.sin(ang) * spd,
                "size": random.randint(3, 7), "color": color, "timer": random.uniform(0.25, 0.5)
            })
    def basic_attack(self, tx, ty, enemies):
        if self.atk_cd > 0:
            return
        self.atk_cd = 0.65
        self._break_normal_stealth()
        ang = math.atan2(ty - self.y, tx - self.x)
        self.facing_angle = ang
        self.swing_timer = 0.24
        self.swing_dir *= -1

        is_crit = self.next_atk_crit
        is_line = self.next_atk_line_slash
        self.next_atk_crit = False
        self.next_atk_line_slash = False

        base_dmg = (200 + 20 * self.level) * (1.0 + self.tree_dmg_bonus)
        dmg = base_dmg * 2.0 if is_crit else base_dmg

        if is_line:
            length = 5.5 * UNIT_PX
            cos_a, sin_a = math.cos(ang), math.sin(ang)
            for e in enemies:
                if getattr(e, "hp", 0) > 0:
                    dx, dy = e.x - self.x, e.y - self.y
                    along = dx * cos_a + dy * sin_a
                    perp = abs(-dx * sin_a + dy * cos_a)
                    if 0 <= along <= length and perp <= 30 + getattr(e, "radius", 15):
                        e.hp -= dmg
                        self.spawn_smoke(e.x, e.y, 12, (255, 60, 100), 180)
            for step in range(1, 6):
                self.spawn_smoke(self.x + cos_a * step * UNIT_PX, self.y + sin_a * step * UNIT_PX, 4, (255, 90, 120), 120)
            self.slashes.append({"type": "line", "x": self.x, "y": self.y, "angle": ang,
                                 "len": length, "w": 22, "color": (255, 50, 95), "timer": 0.32, "max_t": 0.32})
        else:
            reach = 3.0 * UNIT_PX
            half_cone = math.radians(45)
            for e in enemies:
                if getattr(e, "hp", 0) > 0:
                    d = math.hypot(e.x - self.x, e.y - self.y)
                    if d <= reach + getattr(e, "radius", 15):
                        diff = abs((math.atan2(e.y - self.y, e.x - self.x) - ang + math.pi) % (2 * math.pi) - math.pi)
                        if diff <= half_cone:
                            e.hp -= dmg
                            self.spawn_smoke(e.x, e.y, 10, (240, 70, 120) if is_crit else (180, 130, 235), 160)
            self.slashes.append({"type": "crescent", "x": self.x, "y": self.y, "angle": ang,
                                 "r": reach, "crit": is_crit, "timer": 0.25, "max_t": 0.25})
    def cast_skill_1(self):
        if self.cd > 0 or self.ep < self.ep_cost:
            return
        self.ep -= self.ep_cost
        self.cd = self.max_cd
        self.stealth_timer = 1.5
        self.s1_speed_timer = 1.5
        self.next_atk_crit = True
        self.next_atk_line_slash = True
        self.spawn_smoke(self.x, self.y, 20, (150, 95, 225), 180)

    def cast_skill_2(self, tx, ty, width=1200, height=800):
        if self.cd > 0 or self.ep < self.ep_cost:
            return
        self.ep -= self.ep_cost
        self.cd = self.max_cd
        self._break_normal_stealth()

        ang = math.atan2(ty - self.y, tx - self.x)
        self.facing_angle = ang
        dash_dist = 4.0 * UNIT_PX
        old_x, old_y = self.x, self.y

        for i in range(7):
            t = i / 6.0
            self.afterimages.append({
                "x": old_x + math.cos(ang) * dash_dist * t,
                "y": old_y + math.sin(ang) * dash_dist * t,
                "angle": ang, "timer": 0.38, "max_t": 0.38
            })

        self.x = max(self.radius, min(width - self.radius, old_x + math.cos(ang) * dash_dist))
        self.y = max(self.radius, min(height - self.radius, old_y + math.sin(ang) * dash_dist))
        self.slashes.append({"type": "dash_streak", "x1": old_x, "y1": old_y, "x2": self.x, "y2": self.y, "timer": 0.28, "max_t": 0.28})
        self.next_atk_crit = True
        self.spawn_smoke(self.x, self.y, 16, (255, 70, 120), 190)
    def cast_skill_3(self):
        if self.cd > 0 or self.ep < self.ep_cost:
            return
        self.ep -= self.ep_cost
        self.cd = self.max_cd
        self.s3_active_timer = 7.5
        self.s3_cycle_timer = 0.0
        self.s3_blink_stealth = 0.5
        self.spawn_smoke(self.x, self.y, 24, (100, 255, 190), 190)

    def cast_skill_4(self, tx, ty, enemies):
        if self.cd > 0 or self.ep < self.ep_cost:
            return
        self.ep -= self.ep_cost
        self.cd = self.max_cd
        self._break_normal_stealth()

        ang = math.atan2(ty - self.y, tx - self.x)
        self.facing_angle = ang
        self.giant_sword_timer = 0.45
        self.giant_sword_angle = ang

        length = 8.0 * UNIT_PX
        half_w = 52.0
        cos_a, sin_a = math.cos(ang), math.sin(ang)

        for e in enemies:
            if getattr(e, "hp", 0) > 0:
                dx, dy = e.x - self.x, e.y - self.y
                along = dx * cos_a + dy * sin_a
                perp = abs(-dx * sin_a + dy * cos_a)
                if 0 <= along <= length and perp <= half_w + getattr(e, "radius", 15):
                    e.hp -= 1200
                    e.stun_timer = max(getattr(e, "stun_timer", 0.0), 2.0)
                    self.spawn_smoke(e.x, e.y, 20, (255, 45, 85), 220)

        for step in range(1, 9):
            sx = self.x + cos_a * (step * UNIT_PX)
            sy = self.y + sin_a * (step * UNIT_PX)
            self.spawn_smoke(sx, sy, 6, (255, 65, 100), 170)

        self.slashes.append({"type": "ult_blade", "x": self.x, "y": self.y, "angle": ang,
                             "len": length, "w": int(half_w * 2), "timer": 0.55, "max_t": 0.55})
    def update(self, dt, keys, enemies, minions=None, width=1200, height=800):
        self.atk_cd = max(0.0, self.atk_cd - dt)
        self.swing_timer = max(0.0, self.swing_timer - dt)
        self.giant_sword_timer = max(0.0, self.giant_sword_timer - dt)
        for i in range(4):
            self.cd[i] = max(0.0, self.cd[i] - dt)

        mx, my = pygame.mouse.get_pos()
        if self.giant_sword_timer <= 0:
            self.facing_angle = math.atan2(my - self.y, mx - self.x)

        self.passive_timer += dt
        if self.passive_timer >= 5.0:
            self.passive_timer -= 5.0
            self.stealth_timer = max(self.stealth_timer, 1.0)
            self.spawn_smoke(self.x, self.y, 12)

        self.stealth_timer = max(0.0, self.stealth_timer - dt)
        self.s1_speed_timer = max(0.0, self.s1_speed_timer - dt)

        if self.s3_active_timer > 0:
            self.s3_active_timer -= dt
            self.hp = min(self.max_hp, self.hp + 50.0 * dt)
            self.s3_cycle_timer += dt
            if self.s3_cycle_timer >= 0.75:
                self.s3_cycle_timer -= 0.75
                self.s3_blink_stealth = 0.5
                self.spawn_smoke(self.x, self.y, 8, (110, 255, 200), 140)
        self.s3_blink_stealth = max(0.0, self.s3_blink_stealth - dt)
        cur_speed = self.base_speed * (1.10 if self.s1_speed_timer > 0 else 1.0)
        dx = keys[pygame.K_d] - keys[pygame.K_a]
        dy = keys[pygame.K_s] - keys[pygame.K_w]
        self._is_moving = (dx != 0 or dy != 0)
        if self._is_moving:
            n = math.hypot(dx, dy)
            self.x = max(self.radius, min(width - self.radius, self.x + (dx / n) * cur_speed))
            self.y = max(self.radius, min(height - self.radius, self.y + (dy / n) * cur_speed))

        for sl in self.slashes[:]:
            sl["timer"] -= dt
            if sl["timer"] <= 0: self.slashes.remove(sl)
        for af in self.afterimages[:]:
            af["timer"] -= dt
            if af["timer"] <= 0: self.afterimages.remove(af)
        for sm in self.smoke[:]:
            sm["x"] += sm["vx"] * dt; sm["y"] += sm["vy"] * dt; sm["timer"] -= dt
            if sm["timer"] <= 0: self.smoke.remove(sm)
    def _draw_katana(self, screen, x, y, angle, scale=1.0, crit_ready=False, alpha=255):
        ca, sa = math.cos(angle), math.sin(angle)
        pa, psa = -sa, ca
        blade_len = 42.0 * scale
        hilt_len = 13.0 * scale
        blade_w = max(3, int(4.5 * scale))

        p_pommel = (x - ca * hilt_len, y - sa * hilt_len)
        p_guard = (x + ca * (4 * scale), y + sa * (4 * scale))
        p_tip = (x + ca * (blade_len + 4 * scale), y + sa * (blade_len + 4 * scale))

        blade_col = (255, 55, 100) if (crit_ready or scale > 1.5) else (200, 175, 255)
        edge_col = (255, 225, 235) if (crit_ready or scale > 1.5) else (255, 255, 255)

        # ด้ามดาบ & กระบังมือสีทอง
        pygame.draw.line(screen, (45, 35, 65), p_pommel, p_guard, max(3, int(4 * scale)))
        g1 = (p_guard[0] + pa * (7 * scale), p_guard[1] + psa * (7 * scale))
        g2 = (p_guard[0] - pa * (7 * scale), p_guard[1] - psa * (7 * scale))
        pygame.draw.line(screen, (255, 210, 80), g1, g2, max(2, int(3.5 * scale)))

        # ใบดาบเรืองแสง
        pygame.draw.line(screen, blade_col, p_guard, p_tip, blade_w + 3)
        pygame.draw.line(screen, edge_col, p_guard, p_tip, max(2, blade_w - 1))
    def draw(self, screen):
        # 1. วาดเงาติดตา (Afterimage) ตอนพุ่งสกิล 2
        for af in self.afterimages:
            ratio = af["timer"] / af["max_t"]
            alpha = int(165 * ratio)
            surf = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(surf, (165, 70, 225, alpha), (self.radius, self.radius), self.radius)
            screen.blit(surf, (int(af["x"] - self.radius), int(af["y"] - self.radius)))

        # 2. วาดคลื่นดาบทั้งหมด (ฟันโค้ง 90°, ฟันเส้นตรงคริ, เส้นพุ่ง, อัลติดาบยักษ์ 4 เท่า)
        for sl in self.slashes:
            ratio = sl["timer"] / sl["max_t"]
            if sl["type"] == "crescent":
                r = int(sl["r"])
                surf = pygame.Surface((r * 2 + 20, r * 2 + 20), pygame.SRCALPHA)
                c = r + 10
                pts_outer, pts_inner = list(), list()
                half_rad = math.radians(45)
                for i in range(17):
                    a = sl["angle"] - half_rad + (2 * half_rad * i / 16.0)
                    pts_outer.append((c + math.cos(a) * r, c + math.sin(a) * r))
                    inner_r = r * (0.55 + 0.35 * (1.0 - ratio))
                    pts_inner.insert(0, (c + math.cos(a) * inner_r, c + math.sin(a) * inner_r))
                fill_c = (255, 50, 95, int(150 * ratio)) if sl["crit"] else (185, 130, 255, int(130 * ratio))
                edge_c = (255, 220, 230, int(245 * ratio)) if sl["crit"] else (245, 230, 255, int(235 * ratio))
                pygame.draw.polygon(surf, fill_c, pts_outer + pts_inner)
                pygame.draw.lines(surf, edge_c, False, pts_outer, 4)
                screen.blit(surf, (int(sl["x"] - c), int(sl["y"] - c)))
            elif sl["type"] == "line":
                ex = sl["x"] + math.cos(sl["angle"]) * sl["len"]
                ey = sl["y"] + math.sin(sl["angle"]) * sl["len"]
                pygame.draw.line(screen, sl["color"], (sl["x"], sl["y"]), (ex, ey), int(sl["w"] * ratio) + 4)
                pygame.draw.line(screen, (255, 255, 255), (sl["x"], sl["y"]), (ex, ey), max(2, int(6 * ratio)))
            elif sl["type"] == "dash_streak":
                pygame.draw.line(screen, (220, 90, 255), (sl["x1"], sl["y1"]), (sl["x2"], sl["y2"]), int(14 * ratio))
                pygame.draw.line(screen, (255, 255, 255), (sl["x1"], sl["y1"]), (sl["x2"], sl["y2"]), int(4 * ratio))
            elif sl["type"] == "ult_blade":
                ex = sl["x"] + math.cos(sl["angle"]) * sl["len"]
                ey = sl["y"] + math.sin(sl["angle"]) * sl["len"]
                w_cur = max(6, int(sl["w"] * ratio))
                pygame.draw.line(screen, (150, 15, 45), (sl["x"], sl["y"]), (ex, ey), w_cur + 14)
                pygame.draw.line(screen, (255, 65, 105), (sl["x"], sl["y"]), (ex, ey), int(w_cur * 0.65))
                pygame.draw.line(screen, (255, 240, 245), (sl["x"], sl["y"]), (ex, ey), max(4, int(14 * ratio)))
        # 3. วาดควันเงา Smoke
        for sm in self.smoke:
            pygame.draw.circle(screen, sm["color"], (int(sm["x"]), int(sm["y"])), sm["size"])

        # 4. วาดออร่าคริ / ม่านหมอกล่องหนรอบตัว
        alpha = 90 if self.is_invisible else 255
        if self.next_atk_crit:
            pygame.draw.circle(screen, (255, 55, 95), (int(self.x), int(self.y)), self.radius + 7, 2)
        if self.s3_active_timer > 0:
            pygame.draw.circle(screen, (100, 255, 190), (int(self.x), int(self.y)), self.radius + 5, 2)

        # 5. วาดตัวละครตุ๊กตานักฆ่า Chibi (โปร่งแสงอัตโนมัติเมื่อล่องหน)
        atk_prog = 1.0 - (self.swing_timer / 0.24) if self.swing_timer > 0 else 0.0
        pose = "ult" if self.giant_sword_timer > 0 else ("dash" if len(self.afterimages) > 0 else None)

        if self.is_invisible:
            ghost_surf = pygame.Surface((110, 110), pygame.SRCALPHA)
            orig_x, orig_y = self.x, self.y
            self.x, self.y = 55.0, 62.0
            draw_chibi_hero_model(ghost_surf, self, "ASSASSIN", self.facing_angle,
                                  is_moving=getattr(self, "_is_moving", False), attack_prog=atk_prog, skill_pose=pose)
            self.x, self.y = orig_x, orig_y
            ghost_surf.set_alpha(alpha)
            screen.blit(ghost_surf, (int(self.x - 55), int(self.y - 62)))
        else:
            draw_chibi_hero_model(screen, self, "ASSASSIN", self.facing_angle,
                                  is_moving=getattr(self, "_is_moving", False), attack_prog=atk_prog, skill_pose=pose)

        # คงดาบยักษ์ขยาย 4 เท่าตอนกดอัลติไว้ให้ฟันสะใจเหมือนเดิม!
        if self.giant_sword_timer > 0:
            smash_prog = 1.0 - (self.giant_sword_timer / 0.45)
            cur_ang = self.giant_sword_angle - 0.8 * (1.0 - smash_prog)
            hx = self.x + math.cos(cur_ang) * 18
            hy = self.y + math.sin(cur_ang) * 18
            self._draw_katana(screen, hx, hy, cur_ang, scale=4.0, crit_ready=True)



