# ================= aqua.py (ส่วนที่ 1 / 5) =================
import pygame
import math
import random
from settings import *
from hero_model_system import draw_chibi_hero_model


class Aqua:
    def __init__(self, x, y, dmg_bonus=0.0, hp_bonus=0.0):
        self.x = x
        self.y = y
        self.radius = 20
        self.lv = 1
        self.dmg_bonus = dmg_bonus

        self.max_hp = 1350 * (1.0 + hp_bonus)
        self.hp = self.max_hp
        self.max_ep = 350
        self.ep = self.max_ep
        self.base_speed = 200
        self.invuln_timer = 0.0

        self.aa_base_interval = 1.0
        self.aa_cd = 0.0
        self.aa_range = 6.5 * SCALE

        self.s1_cd = 0.0
        self.s2_cd = 0.0
        self.s3_cd = 0.0
        self.s4_cd = 0.0

        self.aiming_skill = None
        self.s4_aiming = False

        self.s4_stacks = 3
        self.s4_max_stacks = 3
        self.s4_recharge_timer = 0.0

        self.waves = []
        self.rivers = []
        self.healing_pools = []
        self.effects = []
        self.droplets = []
        self.anim_time = 0.0

    def get_aa_damage(self):
        return (200 + (20 * self.lv)) * (1.0 + self.dmg_bonus)

    def spawn_splash(self, x, y, count=10, speed_min=60, speed_max=180, color=CYAN, base_ang=None, spread=math.pi * 2):
        for _ in range(count):
            if base_ang is None:
                a = random.uniform(0, math.pi * 2)
            else:
                a = base_ang + random.uniform(-spread / 2, spread / 2)
            spd = random.uniform(speed_min, speed_max)
            self.droplets.append({
                "x": x, "y": y,
                "vx": math.cos(a) * spd,
                "vy": math.sin(a) * spd,
                "r": random.randint(2, 5),
                "timer": random.uniform(0.25, 0.55),
                "max_t": 0.55,
                "col": color
            })

    def is_in_river(self, px, py, radius=0):
        for r in self.rivers:
            dx = px - r["x"]
            dy = py - r["y"]
            cos_a = math.cos(-r["ang"])
            sin_a = math.sin(-r["ang"])
            local_x = dx * cos_a - dy * sin_a
            local_y = dx * sin_a + dy * cos_a
            if abs(local_x) <= (r["length"] / 2 + radius) and abs(local_y) <= (r["width"] / 2 + radius):
                return True
        return False

    def take_damage(self, amount):
        if self.invuln_timer > 0:
            return
        self.hp -= amount
        self.invuln_timer = 0.25
# ================= aqua.py (ส่วนที่ 2 / 5) =================
    def find_locked_target(self, enemies, max_range):
        best_target = None
        min_dist = float("inf")
        for e in enemies:
            dist = math.hypot(e.x - self.x, e.y - self.y) - e.radius
            if dist <= max_range and dist < min_dist:
                min_dist = dist
                best_target = e
        return best_target

    def basic_attack(self, damage_texts, enemies):
        if self.aa_cd > 0:
            return
        target = self.find_locked_target(enemies, self.aa_range)
        if target:
            self.aa_cd = self.aa_base_interval
            ang = math.atan2(target.y - self.y, target.x - self.x)
            self.waves.append({
                "x": self.x, "y": self.y, "ang": ang,
                "speed": 550, "dist": 0.0, "max_dist": self.aa_range,
                "width": 1.6 * SCALE, "dmg": self.get_aa_damage(),
                "is_tsunami": False, "hit_ids": set()
            })
            # เอฟเฟกต์สะบัดสาดน้ำตอนยิงปกติ
            self.spawn_splash(self.x, self.y, count=8, speed_min=90, speed_max=210, color=CYAN, base_ang=ang, spread=1.1)
            self.effects.append({"type": "splash_arc", "x": self.x, "y": self.y, "ang": ang, "r": 42, "timer": 0.22, "max_t": 0.22, "col": CYAN})

    def toggle_aim(self, skill_name, cd, ep_cost):
        if cd <= 0 and self.ep >= ep_cost:
            self.aiming_skill = None if self.aiming_skill == skill_name else skill_name

    def execute_aimed_skill(self, mouse_pos):
        mx, my = mouse_pos
        # สกิล 1: สาดแม่น้ำเชี่ยว
        if self.aiming_skill == "S1" and self.s1_cd <= 0 and self.ep >= 20:
            self.ep -= 20
            self.s1_cd = 10.0
            ang = math.atan2(my - self.y, mx - self.x)
            length = 20.0 * SCALE
            width = 5.0 * SCALE
            cx = self.x + math.cos(ang) * (length * 0.45)
            cy = self.y + math.sin(ang) * (length * 0.45)
            self.rivers.append({
                "x": cx, "y": cy, "ang": ang,
                "length": length, "width": width,
                "timer": 6.0, "max_t": 6.0, "damaged_ids": set()
            })
            self.spawn_splash(self.x, self.y, count=18, speed_min=120, speed_max=320, color=CYAN, base_ang=ang, spread=0.9)
            self.effects.append({"type": "splash_arc", "x": self.x, "y": self.y, "ang": ang, "r": 75, "timer": 0.3, "max_t": 0.3, "col": WHITE})

        # สกิล 2: วางบ่อน้ำพุ + แดชสาดน้ำ
        elif self.aiming_skill == "S2" and self.s2_cd <= 0 and self.ep >= 25:
            self.ep -= 25
            self.s2_cd = 10.0
            ang = math.atan2(my - self.y, mx - self.x)
            old_x, old_y = self.x, self.y
            pool_r = 3.5 * SCALE

            self.healing_pools.append({
                "x": old_x, "y": old_y,
                "r": pool_r, "timer": 4.0, "max_t": 4.0
            })

            heal_amt = self.max_hp * 0.05
            self.hp = min(self.max_hp, self.hp + heal_amt)

            dash_dist = 3.0 * SCALE
            self.x = max(self.radius, min(WIDTH - self.radius, self.x + math.cos(ang) * dash_dist))
            self.y = max(self.radius, min(HEIGHT - self.radius, self.y + math.sin(ang) * dash_dist))

            # เอฟเฟกต์วางบ่อน้ำกระเพื่อม + เส้นพุ่งตัว
            self.effects.append({"type": "pool_drop", "x": old_x, "y": old_y, "r": pool_r, "timer": 0.55, "max_t": 0.55, "col": CYAN})
            self.effects.append({"type": "dash_stream", "x1": old_x, "y1": old_y, "x2": self.x, "y2": self.y, "timer": 0.35, "max_t": 0.35, "col": (120, 235, 255)})
            self.spawn_splash(old_x, old_y, count=22, speed_min=80, speed_max=250, color=(100, 230, 255))

        # สกิล 3: สาดคลื่นยักษ์สึนามิ
        elif self.aiming_skill == "S3" and self.s3_cd <= 0 and self.ep >= 40:
            self.ep -= 40
            self.s3_cd = 15.0
            ang = math.atan2(my - self.y, mx - self.x)
            dmg = (350 + self.lv * 50) * (1.0 + self.dmg_bonus)
            self.waves.append({
                "x": self.x, "y": self.y, "ang": ang,
                "speed": 450, "dist": 0.0, "max_dist": 10.0 * SCALE,
                "width": 3.4 * SCALE, "dmg": dmg,
                "is_tsunami": True, "hit_ids": set()
            })
            self.spawn_splash(self.x, self.y, count=24, speed_min=140, speed_max=340, color=BLUE, base_ang=ang, spread=1.3)
            self.effects.append({"type": "splash_arc", "x": self.x, "y": self.y, "ang": ang, "r": 95, "timer": 0.32, "max_t": 0.32, "col": CYAN})

        self.aiming_skill = None

    def cast_skill_4(self):
        if self.s4_cd <= 0 and self.ep >= 60 and self.s4_stacks > 0:
            cds = {"s1_cd": self.s1_cd, "s2_cd": self.s2_cd, "s3_cd": self.s3_cd}
            longest_skill = max(cds, key=cds.get)
            if cds[longest_skill] > 0:
                self.aiming_skill = None
                self.ep -= 60
                self.s4_cd = 8.0
                self.s4_stacks -= 1
                setattr(self, longest_skill, 0.0)
                # เอฟเฟกต์รีเซ็ตคูลดาวน์ (วงแหวน 2 ชั้น + ลำแสง + หยดน้ำ)
                self.effects.append({"type": "cd_reset", "x": self.x, "y": self.y, "r": 85, "timer": 0.65, "max_t": 0.65, "col": YELLOW})
                self.spawn_splash(self.x, self.y, count=20, speed_min=100, speed_max=260, color=YELLOW)
                self.spawn_splash(self.x, self.y, count=14, speed_min=80, speed_max=200, color=CYAN)
# ================= aqua.py (ส่วนที่ 3 / 5) =================
    def update(self, dt, keys, mouse_pos, enemies, damage_texts):
        self.anim_time += dt
        self.ep = min(self.max_ep, self.ep + 2.0 * dt)

        for attr in ("aa_cd", "s1_cd", "s2_cd", "s3_cd", "s4_cd", "invuln_timer"):
            val = getattr(self, attr)
            if val > 0:
                setattr(self, attr, max(0.0, val - dt))

        if self.s4_stacks < self.s4_max_stacks:
            self.s4_recharge_timer += dt
            if self.s4_recharge_timer >= 20.0:
                self.s4_recharge_timer -= 20.0
                self.s4_stacks += 1
        else:
            self.s4_recharge_timer = 0.0

        spd = self.base_speed * (0.5 if getattr(self, "slow_timer", 0) > 0 else 1.0)
        mx, my = mouse_pos
        self.facing_angle = math.atan2(my - self.y, mx - self.x)
        dx = (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT])
        dy = (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (keys[pygame.K_w] or keys[pygame.K_UP])
        self._is_moving = (dx != 0 or dy != 0)
        if self._is_moving:
            length = math.hypot(dx, dy)
            self.x = max(self.radius, min(WIDTH - self.radius, self.x + (dx / length) * spd * dt))
            self.y = max(self.radius, min(HEIGHT - self.radius, self.y + (dy / length) * spd * dt))

        player_in_river = self.is_in_river(self.x, self.y, self.radius)
        skill_mult = 1.5 if player_in_river else 1.0

        for e in enemies:
            if not hasattr(e, "_orig_phys_def"):
                e._orig_phys_def = e.phys_def
            if self.is_in_river(e.x, e.y, e.radius):
                e.phys_def = max(0.0, e._orig_phys_def - 100.0)
            else:
                e.phys_def = e._orig_phys_def

        s1_dmg = (200 + 20 * self.lv) * (1.0 + self.dmg_bonus) * skill_mult
        for r in self.rivers[:]:
            r["timer"] -= dt
            for e in enemies:
                if id(e) not in r["damaged_ids"] and self.is_in_river(e.x, e.y, e.radius):
                    r["damaged_ids"].add(id(e))
                    e.take_damage(s1_dmg, damage_texts, CYAN, player_in_river, "magic")
                    e.apply_knockback(r["ang"], 1.0 * SCALE, 0.25)
                    self.spawn_splash(e.x, e.y, count=8, speed_min=70, speed_max=160, color=CYAN)
            if r["timer"] <= 0:
                self.rivers.remove(r)

        for pool in self.healing_pools[:]:
            pool["timer"] -= dt
            # ฟองน้ำผุดในบ่อแบบสุ่ม
            if random.random() < 0.35:
                ang_p = random.uniform(0, math.pi * 2)
                dist_p = random.uniform(0, pool["r"] * 0.85)
                bx = pool["x"] + math.cos(ang_p) * dist_p
                by = pool["y"] + math.sin(ang_p) * dist_p
                self.droplets.append({
                    "x": bx, "y": by, "vx": 0, "vy": -35,
                    "r": random.randint(2, 4), "timer": 0.45, "max_t": 0.45, "col": (160, 245, 255)
                })
            for e in enemies:
                if math.hypot(e.x - pool["x"], e.y - pool["y"]) <= pool["r"] + e.radius:
                    e.apply_slow(5.0)
            if pool["timer"] <= 0:
                self.healing_pools.remove(pool)

        for wv in self.waves[:]:
            step = wv["speed"] * dt
            wv["x"] += math.cos(wv["ang"]) * step
            wv["y"] += math.sin(wv["ang"]) * step
            wv["dist"] += step

            # ละอองน้ำกระเซ็นตามทางคลื่น
            if random.random() < (0.8 if wv["is_tsunami"] else 0.4):
                perp = wv["ang"] + math.pi / 2
                offset = random.uniform(-wv["width"] * 0.45, wv["width"] * 0.45)
                sx = wv["x"] + math.cos(perp) * offset
                sy = wv["y"] + math.sin(perp) * offset
                self.spawn_splash(sx, sy, count=1, speed_min=30, speed_max=90, color=WHITE if wv["is_tsunami"] else CYAN)

            final_dmg = wv["dmg"] * (skill_mult if wv["is_tsunami"] else 1.0)
            hit_r = wv["width"] / 2

            for e in enemies:
                if id(e) not in wv["hit_ids"] and math.hypot(e.x - wv["x"], e.y - wv["y"]) <= hit_r + e.radius:
                    wv["hit_ids"].add(id(e))
                    col = BLUE if wv["is_tsunami"] else CYAN
                    e.take_damage(final_dmg, damage_texts, col, wv["is_tsunami"] and player_in_river, "magic")
                    self.spawn_splash(e.x, e.y, count=14 if wv["is_tsunami"] else 8, speed_min=90, speed_max=220, color=CYAN)
                    if wv["is_tsunami"]:
                        e.apply_knockback(wv["ang"], 4.5 * SCALE, 2.0)

            if wv["dist"] >= wv["max_dist"]:
                self.spawn_splash(wv["x"], wv["y"], count=10 if wv["is_tsunami"] else 5, speed_min=50, speed_max=140, color=CYAN)
                self.waves.remove(wv)

        for eff in self.effects[:]:
            eff["timer"] -= dt
            if eff["timer"] <= 0:
                self.effects.remove(eff)

        for d in self.droplets[:]:
            d["x"] += d["vx"] * dt
            d["y"] += d["vy"] * dt
            d["timer"] -= dt
            if d["timer"] <= 0:
                self.droplets.remove(d)
# ================= aqua.py (ส่วนที่ 4 / 5) =================
    def _draw_water_pools_and_rivers(self, surface):
        # 1. วาดสายน้ำสกิล 1 พร้อมเส้นกระแสน้ำไหล
        for r in self.rivers:
            lw, ww = int(r["length"]), int(r["width"])
            surf = pygame.Surface((lw, ww), pygame.SRCALPHA)
            pygame.draw.rect(surf, (25, 130, 230, 105), (0, 0, lw, ww), border_radius=14)
            pygame.draw.rect(surf, CYAN, (0, 0, lw, ww), 3, border_radius=14)
            flow_offset = int((self.anim_time * 180) % 60)
            for fx in range(flow_offset, lw - 20, 60):
                pygame.draw.line(surf, (180, 245, 255, 150), (fx, ww // 4), (fx + 28, ww // 4), 2)
                pygame.draw.line(surf, (180, 245, 255, 150), (lw - fx, ww * 3 // 4), (lw - fx - 28, ww * 3 // 4), 2)
            rot_surf = pygame.transform.rotate(surf, -math.degrees(r["ang"]))
            surface.blit(rot_surf, rot_surf.get_rect(center=(int(r["x"]), int(r["y"]))).topleft)

        # 2. วาดบ่อน้ำสกิล 2 (พื้นผิวน้ำโปร่งแสง + วงคลื่นหมุนวน)
        for pool in self.healing_pools:
            pr = int(pool["r"])
            px, py = int(pool["x"]), int(pool["y"])
            psurf = pygame.Surface((pr * 2, pr * 2), pygame.SRCALPHA)
            pygame.draw.circle(psurf, (30, 175, 235, 75), (pr, pr), pr)
            pygame.draw.circle(psurf, (90, 225, 255, 110), (pr, pr), int(pr * 0.7))
            surface.blit(psurf, (px - pr, py - pr))

            pygame.draw.circle(surface, (40, 195, 245), (px, py), pr, 3)
            # วงคลื่นกระเพื่อมขยายซ้ำในบ่อ
            pulse = (self.anim_time * 0.8) % 1.0
            pulse_r = int(pr * (0.2 + 0.75 * pulse))
            pygame.draw.circle(surface, (170, 245, 255), (px, py), pulse_r, 2)

            # เส้นน้ำวนหมุนรอบบ่อ
            spin_a = self.anim_time * 3.0
            arc_rect = pygame.Rect(px - int(pr * 0.82), py - int(pr * 0.82), int(pr * 1.64), int(pr * 1.64))
            pygame.draw.arc(surface, WHITE, arc_rect, spin_a, spin_a + 1.2, 2)
            pygame.draw.arc(surface, CYAN, arc_rect, spin_a + math.pi, spin_a + math.pi + 1.2, 2)

    def _draw_water_waves_and_effects(self, surface):
        # 3. วาดคลื่นสาดน้ำ (ตีปกติ และ สกิล 3 สึนามิ)
        for wv in self.waves:
            ang = wv["ang"]
            perp = ang + math.pi / 2
            half_w = wv["width"] / 2
            bulge = 26 if wv["is_tsunami"] else 14

            p_left = (wv["x"] + math.cos(perp) * half_w, wv["y"] + math.sin(perp) * half_w)
            p_right = (wv["x"] - math.cos(perp) * half_w, wv["y"] - math.sin(perp) * half_w)
            p_front = (wv["x"] + math.cos(ang) * bulge, wv["y"] + math.sin(ang) * bulge)
            p_back = (wv["x"] - math.cos(ang) * (bulge * 0.7), wv["y"] - math.sin(ang) * (bulge * 0.7))

            col_main = BLUE if wv["is_tsunami"] else CYAN
            thick = 10 if wv["is_tsunami"] else 6
            pygame.draw.lines(surface, col_main, False, [p_left, p_front, p_right], thick)
            pygame.draw.lines(surface, WHITE, False, [p_left, p_front, p_right], 3)
            # ระลอกคลื่นชั้นหลัง
            p_l2 = (wv["x"] + math.cos(perp) * (half_w * 0.75) - math.cos(ang) * 10,
                    wv["y"] + math.sin(perp) * (half_w * 0.75) - math.sin(ang) * 10)
            p_r2 = (wv["x"] - math.cos(perp) * (half_w * 0.75) - math.cos(ang) * 10,
                    wv["y"] - math.sin(perp) * (half_w * 0.75) - math.sin(ang) * 10)
            pygame.draw.lines(surface, (150, 240, 255), False, [p_l2, p_back, p_r2], 3)

        # 4. วาดเอฟเฟกต์พิเศษ (สาดน้ำ, วางบ่อน้ำ, รีเซ็ตคูลดาวน์)
        for eff in self.effects:
            ratio = max(0.0, eff["timer"] / eff.get("max_t", 0.4))
            etype = eff.get("type", "")

            if etype == "splash_arc":
                r = int(eff["r"] * (1.3 - 0.3 * ratio))
                rect = pygame.Rect(int(eff["x"] - r), int(eff["y"] - r), r * 2, r * 2)
                sa = -eff["ang"] - 0.85
                ea = -eff["ang"] + 0.85
                pygame.draw.arc(surface, eff["col"], rect, sa, ea, max(2, int(8 * ratio)))

            elif etype == "pool_drop":
                # คลื่นน้ำกระเพื่อมวงกว้างตอนวางบ่อ
                cur_r = int(eff["r"] * (1.15 - 0.65 * ratio))
                pygame.draw.circle(surface, WHITE, (int(eff["x"]), int(eff["y"])), cur_r, max(2, int(6 * ratio)))
                pygame.draw.circle(surface, CYAN, (int(eff["x"]), int(eff["y"])), int(cur_r * 0.75), max(1, int(4 * ratio)))

            elif etype == "dash_stream":
                pygame.draw.line(surface, eff["col"], (eff["x1"], eff["y1"]), (eff["x2"], eff["y2"]), max(2, int(10 * ratio)))
                pygame.draw.line(surface, WHITE, (eff["x1"], eff["y1"]), (eff["x2"], eff["y2"]), max(1, int(4 * ratio)))

            elif etype == "cd_reset":
                # วงแหวนรีเซ็ตคูลดาวน์ 2 ชั้น + เสาแสง + ข้อความ RESET!
                cx, cy = int(eff["x"]), int(eff["y"])
                r1 = int(eff["r"] * (1.25 - 0.8 * ratio))
                r2 = int(eff["r"] * 0.65 * (1.1 - 0.5 * ratio))
                pygame.draw.circle(surface, YELLOW, (cx, cy), r1, max(2, int(7 * ratio)))
                pygame.draw.circle(surface, CYAN, (cx, cy), r2, max(2, int(5 * ratio)))
                beam_h = int(75 * ratio)
                pygame.draw.line(surface, WHITE, (cx - 12, cy + 10), (cx - 12, cy - beam_h), 3)
                pygame.draw.line(surface, YELLOW, (cx, cy + 15), (cx, cy - beam_h - 15), 4)
                pygame.draw.line(surface, WHITE, (cx + 12, cy + 10), (cx + 12, cy - beam_h), 3)
                rst_txt = font_md.render("RESET!", True, YELLOW)
                surface.blit(rst_txt, (cx - rst_txt.get_width() // 2, cy - 55 - int((1 - ratio) * 20)))

        # 5. วาดละอองหยดน้ำทั้งหมด
        for d in self.droplets:
            ratio = max(0.0, d["timer"] / d["max_t"])
            rad = max(1, int(d["r"] * ratio))
            pygame.draw.circle(surface, d["col"], (int(d["x"]), int(d["y"])), rad)
# ================= aqua.py (ส่วนที่ 5 / 5) =================
    def draw(self, surface, mouse_pos):
        pygame.draw.circle(surface, (40, 65, 85), (int(self.x), int(self.y)), int(self.aa_range), 1)

        self._draw_water_pools_and_rivers(surface)
        self._draw_water_waves_and_effects(surface)

        mx, my = mouse_pos
        ang = math.atan2(my - self.y, mx - self.x)
        if self.aiming_skill == "S1":
            length = 20.0 * SCALE
            width = 5.0 * SCALE
            cx = self.x + math.cos(ang) * (length * 0.45)
            cy = self.y + math.sin(ang) * (length * 0.45)
            surf = pygame.Surface((int(length), int(width)), pygame.SRCALPHA)
            pygame.draw.rect(surf, (0, 255, 255, 60), (0, 0, int(length), int(width)), border_radius=12)
            pygame.draw.rect(surf, CYAN, (0, 0, int(length), int(width)), 2, border_radius=12)
            rot_surf = pygame.transform.rotate(surf, -math.degrees(ang))
            surface.blit(rot_surf, rot_surf.get_rect(center=(int(cx), int(cy))).topleft)
        elif self.aiming_skill == "S2":
            pygame.draw.circle(surface, GREEN, (int(self.x), int(self.y)), int(3.5 * SCALE), 2)
            dx = self.x + math.cos(ang) * (3.0 * SCALE)
            dy = self.y + math.sin(ang) * (3.0 * SCALE)
            pygame.draw.line(surface, CYAN, (self.x, self.y), (dx, dy), 3)
            pygame.draw.circle(surface, WHITE, (int(dx), int(dy)), 10, 2)
        elif self.aiming_skill == "S3":
            ex = self.x + math.cos(ang) * (10.0 * SCALE)
            ey = self.y + math.sin(ang) * (10.0 * SCALE)
            pygame.draw.line(surface, BLUE, (self.x, self.y), (ex, ey), 4)
            perp = ang + math.pi / 2
            hw = 1.6 * SCALE
            pygame.draw.line(surface, CYAN, (ex + math.cos(perp) * hw, ey + math.sin(perp) * hw),
                             (ex - math.cos(perp) * hw, ey - math.sin(perp) * hw), 4)

        in_river = self.is_in_river(self.x, self.y, self.radius)
        atk_prog = 0.65 if self.aa_cd > 0.75 else 0.0
        pose = "charge" if self.aiming_skill is not None else ("ult" if self.s4_cd > 7.3 else None)
        draw_chibi_hero_model(
            surface, self, "AQUA", getattr(self, "facing_angle", ang),
            is_moving=getattr(self, "_is_moving", False),
            attack_prog=atk_prog, skill_pose=pose
        )

        if in_river:
            buff_txt = font_sm.render("RIVER 1.5x!", True, CYAN)
            surface.blit(buff_txt, (self.x - buff_txt.get_width() // 2, self.y - self.radius - 24))
