# ================= pyro.py (ส่วนที่ 1 / 5) =================
import pygame
import math
import random
from settings import *
from hero_model_system import draw_chibi_hero_model

class Pyro:
    def __init__(self, x, y, dmg_bonus=0.0, hp_bonus=0.0):
        self.x = x
        self.y = y
        self.radius = 20
        self.lv = 1
        self.dmg_bonus = dmg_bonus

        self.max_hp = 1200 * (1.0 + hp_bonus)
        self.hp = self.max_hp
        self.max_ep = 350
        self.ep = self.max_ep
        self.base_speed = 195
        self.invuln_timer = 0.0

        self.aa_base_interval = 1.2
        self.aa_cd = 0.0
        self.aa_range = 4.5 * SCALE
        self.passive_cd = 0.0

        self.s1_cd = 0.0
        self.s2_cd = 0.0
        self.s3_cd = 0.0
        self.s4_cd = 0.0

        self.aiming_skill = None
        self.s4_aiming = False

        self.s1_active_timer = 0.0
        self.s1_angle = 0.0
        self.s1_tick_timer = 0.0
        self.fireballs = []
        self.lava_pools = []
        self.s3_spawns_left = 0
        self.s3_spawn_timer = 0.0
        self.s3_target_pos = (x, y)
        self.meteors = []
        self.explosions = []

        # ตัวแปรควบคุมแอนิเมชันคทาเพลิงและประกายไฟ
        self.anim_time = 0.0
        self.facing_angle = 0.0
        self.cast_anim_timer = 0.0
        self.embers = []

    def get_aa_damage(self):
        return (160 + (self.lv * 30)) * (1.0 + self.dmg_bonus)

    def spawn_embers(self, x, y, count=10, col=ORANGE, spd_min=40, spd_max=170, upward=False):
        for _ in range(count):
            a = random.uniform(-math.pi * 0.85, -math.pi * 0.15) if upward else random.uniform(0, math.pi * 2)
            spd = random.uniform(spd_min, spd_max)
            self.embers.append({
                "x": x, "y": y,
                "vx": math.cos(a) * spd,
                "vy": math.sin(a) * spd,
                "r": random.randint(2, 5),
                "timer": random.uniform(0.22, 0.5),
                "max_t": 0.5,
                "col": col
            })

    def take_damage(self, amount):
        if self.invuln_timer > 0:
            return
        self.hp -= amount
        self.invuln_timer = 0.25
# ================= pyro.py (ส่วนที่ 2 / 5) =================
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
        if self.aa_cd > 0 or self.s1_active_timer > 0:
            return
        target = self.find_locked_target(enemies, self.aa_range)
        if target:
            self.aa_cd = self.aa_base_interval
            self.cast_anim_timer = 0.22
            dmg = self.get_aa_damage()
            target.take_damage(dmg, damage_texts, ORANGE, False, "magic")
            self.explosions.append({"x": target.x, "y": target.y, "r": 28, "timer": 0.25, "max_t": 0.25, "col": ORANGE})
            self.spawn_embers(target.x, target.y, count=8, col=YELLOW)

            if self.passive_cd <= 0:
                self.passive_cd = 6.0
                self.lava_pools.append({
                    "x": target.x, "y": target.y,
                    "w": 2.5 * SCALE, "h": 2.5 * SCALE,
                    "is_circle": True, "r": 1.5 * SCALE,
                    "dmg": dmg * 0.10, "burn_dmg": 0, "burn_dur": 0,
                    "timer": 3.0, "max_t": 3.0, "tick": 0.5
                })
                self.spawn_embers(target.x, target.y, count=14, col=RED, upward=True)

    def cast_skill_1(self):
        if self.s1_cd <= 0 and self.ep >= 20 and self.s1_active_timer <= 0:
            self.aiming_skill = None
            self.ep -= 20
            self.s1_cd = 8.0
            self.s1_active_timer = 3.0
            self.invuln_timer = max(self.invuln_timer, 1.5)
            self.s1_tick_timer = 0.0
            self.cast_anim_timer = 0.3
            self.explosions.append({"x": self.x, "y": self.y, "r": 3.0 * SCALE, "timer": 0.3, "max_t": 0.3, "col": ORANGE})
            self.spawn_embers(self.x, self.y, count=16, col=YELLOW)

    def toggle_aim(self, skill_name, cd, ep_cost):
        if cd <= 0 and self.ep >= ep_cost and self.s1_active_timer <= 0:
            self.aiming_skill = None if self.aiming_skill == skill_name else skill_name
            self.s4_aiming = (self.aiming_skill == "S4")

    def execute_aimed_skill(self, mouse_pos):
        mx, my = mouse_pos
        if self.aiming_skill == "S2" and self.s2_cd <= 0 and self.ep >= 35:
            self.ep -= 35
            self.s2_cd = 8.0
            self.cast_anim_timer = 0.25
            ang = math.atan2(my - self.y, mx - self.x)
            self.fireballs.append({
                "x": self.x, "y": self.y, "ang": ang,
                "speed": 480, "dist": 0.0, "max_dist": 5.0 * SCALE,
                "split_level": 0, "hit_ids": set(), "trail": []
            })
            self.spawn_embers(self.x + math.cos(ang) * 24, self.y + math.sin(ang) * 24, count=8, col=ORANGE)
        elif self.aiming_skill == "S3" and self.s3_cd <= 0 and self.ep >= 50:
            self.ep -= 50
            self.s3_cd = 12.0
            self.cast_anim_timer = 0.3
            self.s3_spawns_left = 3
            self.s3_spawn_timer = 0.0
            self.s3_target_pos = (mx, my)
        elif self.aiming_skill == "S4" and self.s4_cd <= 0 and self.ep >= 80:
            self.ep -= 80
            self.s4_cd = 30.0
            self.cast_anim_timer = 0.35
            for i in range(5):
                ox = random.uniform(-2.8 * SCALE, 2.8 * SCALE)
                oy = random.uniform(-2.8 * SCALE, 2.8 * SCALE)
                dur = 0.45 + i * 0.22
                self.meteors.append({
                    "x": mx + ox, "y": my + oy,
                    "delay": dur, "max_delay": dur
                })
        self.aiming_skill = None
        self.s4_aiming = False
# ================= pyro.py (ส่วนที่ 3 / 5) =================
    def update(self, dt, keys, mouse_pos, enemies, damage_texts):
        mx, my = mouse_pos
        self.anim_time += dt
        self.ep = min(self.max_ep, self.ep + 2.0 * dt)

        for attr in ("aa_cd", "passive_cd", "s1_cd", "s2_cd", "s3_cd", "s4_cd", "invuln_timer", "cast_anim_timer"):
            val = getattr(self, attr)
            if val > 0:
                setattr(self, attr, max(0.0, val - dt))

        target = self.find_locked_target(enemies, self.aa_range)
        if self.aiming_skill is not None:
            self.facing_angle = math.atan2(my - self.y, mx - self.x)
        elif target is not None:
            self.facing_angle = math.atan2(target.y - self.y, target.x - self.x)
        else:
            self.facing_angle = math.atan2(my - self.y, mx - self.x)

        # ประกายไฟลอยขึ้นรอบตัวเบาๆ
        if random.random() < 0.25:
            ang_e = random.uniform(0, math.pi * 2)
            ex = self.x + math.cos(ang_e) * random.uniform(8, self.radius + 4)
            ey = self.y + math.sin(ang_e) * random.uniform(8, self.radius + 4)
            self.spawn_embers(ex, ey, count=1, col=YELLOW if self.passive_cd <= 0 else ORANGE, spd_min=15, spd_max=45, upward=True)

        for e in enemies:
            if getattr(e, "_pyro_burn_t", 0) > 0:
                e._pyro_burn_t -= dt
                e._pyro_burn_tick -= dt
                if random.random() < 0.35:
                    self.spawn_embers(e.x, e.y, count=1, col=RED, spd_min=20, spd_max=60, upward=True)
                if e._pyro_burn_tick <= 0:
                    e._pyro_burn_tick += 0.5
                    e.take_damage(e._pyro_burn_dmg, damage_texts, RED, False, "magic")

        if self.s1_active_timer > 0:
            self.s1_active_timer -= dt
            self.s1_angle += 2.6 * dt
            self.s1_tick_timer -= dt
            beam_len = 3.0 * SCALE
            if random.random() < 0.6:
                b_ang = self.s1_angle + random.randint(0, 3) * (math.pi / 2)
                self.spawn_embers(self.x + math.cos(b_ang) * beam_len, self.y + math.sin(b_ang) * beam_len, count=1, col=YELLOW)
            if self.s1_tick_timer <= 0:
                self.s1_tick_timer = 0.5
                s1_dmg = (225 + self.lv * 50) * (1.0 + self.dmg_bonus)
                for e in enemies:
                    for i in range(4):
                        b_ang = self.s1_angle + i * (math.pi / 2)
                        bx = self.x + math.cos(b_ang) * beam_len
                        by = self.y + math.sin(b_ang) * beam_len
                        t = max(0, min(1, ((e.x - self.x) * (bx - self.x) + (e.y - self.y) * (by - self.y)) / (beam_len ** 2)))
                        cx, cy = self.x + t * (bx - self.x), self.y + t * (by - self.y)
                        if math.hypot(e.x - cx, e.y - cy) <= e.radius + 14:
                            e.take_damage(s1_dmg, damage_texts, ORANGE, False, "magic")
                            self.hp = min(self.max_hp, self.hp + s1_dmg * 0.05)
                            e._pyro_burn_t = 3.0
                            e._pyro_burn_dmg = 30 * (1.0 + self.dmg_bonus)
                            e._pyro_burn_tick = 0.05
                            self.spawn_embers(e.x, e.y, count=5, col=ORANGE)
                            break
        else:
            spd = self.base_speed * (0.5 if getattr(self, "slow_timer", 0) > 0 else 1.0)
            dx = (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT])
            dy = (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (keys[pygame.K_w] or keys[pygame.K_UP])
            self._is_moving = (dx != 0 or dy != 0)
            if self._is_moving:
                length = math.hypot(dx, dy)
                self.x = max(self.radius, min(WIDTH - self.radius, self.x + (dx / length) * spd * dt))
                self.y = max(self.radius, min(HEIGHT - self.radius, self.y + (dy / length) * spd * dt))

        s2_dmg = (350 + self.lv * 100) * (1.0 + self.dmg_bonus)
        s2_burn = (100 + self.lv * 10) * (1.0 + self.dmg_bonus)
        for fb in self.fireballs[:]:
            fb["trail"].append((fb["x"], fb["y"]))
            if len(fb["trail"]) > 6:
                fb["trail"].pop(0)
            step = fb["speed"] * dt
            fb["x"] += math.cos(fb["ang"]) * step
            fb["y"] += math.sin(fb["ang"]) * step
            fb["dist"] += step

            hit_enemy = None
            for e in enemies:
                if id(e) not in fb["hit_ids"] and math.hypot(e.x - fb["x"], e.y - fb["y"]) <= e.radius + 12:
                    hit_enemy = e
                    break

            if hit_enemy:
                fb["hit_ids"].add(id(hit_enemy))
                hit_enemy.take_damage(s2_dmg, damage_texts, RED, False, "magic")
                hit_enemy._pyro_burn_t = 3.0
                hit_enemy._pyro_burn_dmg = s2_burn
                hit_enemy._pyro_burn_tick = 0.5
                self.explosions.append({"x": fb["x"], "y": fb["y"], "r": 28, "timer": 0.25, "max_t": 0.25, "col": RED})
                self.spawn_embers(fb["x"], fb["y"], count=10, col=ORANGE)

                if fb["split_level"] < 2:
                    for offset_ang in (-math.pi / 4, math.pi / 4):
                        self.fireballs.append({
                            "x": fb["x"], "y": fb["y"],
                            "ang": fb["ang"] + offset_ang,
                            "speed": 480, "dist": 0.0, "max_dist": 5.0 * SCALE,
                            "split_level": fb["split_level"] + 1,
                            "hit_ids": set(fb["hit_ids"]), "trail": []
                        })
                self.fireballs.remove(fb)
            elif fb["dist"] >= fb["max_dist"]:
                self.spawn_embers(fb["x"], fb["y"], count=5, col=ORANGE, spd_min=20, spd_max=80)
                self.fireballs.remove(fb)

        if self.s3_spawns_left > 0:
            self.s3_spawn_timer -= dt
            if self.s3_spawn_timer <= 0:
                self.s3_spawns_left -= 1
                self.s3_spawn_timer = 0.45
                tx, ty = self.s3_target_pos
                rx = max(100, min(WIDTH - 100, tx + random.uniform(-2.5 * SCALE, 2.5 * SCALE)))
                ry = max(100, min(HEIGHT - 100, ty + random.uniform(-2.5 * SCALE, 2.5 * SCALE)))
                self.lava_pools.append({
                    "x": rx, "y": ry,
                    "w": 4.0 * SCALE, "h": 2.0 * SCALE,
                    "is_circle": False, "r": 0,
                    "dmg": 200 * (1.0 + self.dmg_bonus),
                    "burn_dmg":50 * (1.0 + self.dmg_bonus),
                    "burn_dur": 2.0,
                    "timer": 5.0, "max_t": 5.0, "tick": 0.5
                })
                self.explosions.append({"x": rx, "y": ry, "r": 60, "timer": 0.28, "max_t": 0.28, "col": ORANGE})
                self.spawn_embers(rx, ry, count=14, col=YELLOW, upward=True)

        for pool in self.lava_pools[:]:
            pool["timer"] -= dt
            pool["tick"] -= dt
            if random.random() < 0.35:
                px = pool["x"] + random.uniform(-pool["w"] * 0.4, pool["w"] * 0.4)
                py = pool["y"] + random.uniform(-pool["h"] * 0.4, pool["h"] * 0.4)
                self.spawn_embers(px, py, count=1, col=YELLOW, spd_min=15, spd_max=45, upward=True)
            if pool["tick"] <= 0:
                pool["tick"] += 0.5
                for e in enemies:
                    if pool["is_circle"]:
                        in_area = math.hypot(e.x - pool["x"], e.y - pool["y"]) <= pool["r"] + e.radius
                    else:
                        in_area = (abs(e.x - pool["x"]) <= pool["w"] / 2 + e.radius and
                                   abs(e.y - pool["y"]) <= pool["h"] / 2 + e.radius)
                    if in_area:
                        e.take_damage(pool["dmg"], damage_texts, ORANGE, False, "magic")
                        if pool["burn_dur"] > 0:
                            e._pyro_burn_t = pool["burn_dur"]
                            e._pyro_burn_dmg = pool["burn_dmg"]
                            e._pyro_burn_tick = 0.5
            if pool["timer"] <= 0:
                self.lava_pools.remove(pool)

        s4_dmg = (1200 + self.lv * 200) * (1.0 + self.dmg_bonus)
        meteor_r = 2.2 * SCALE
        for m in self.meteors[:]:
            m["delay"] -= dt
            if m["delay"] <= 0:
                self.explosions.append({"x": m["x"], "y": m["y"], "r": meteor_r, "timer": 0.42, "max_t": 0.42, "col": YELLOW, "is_meteor": True})
                self.spawn_embers(m["x"], m["y"], count=22, col=YELLOW, spd_min=90, spd_max=280)
                self.spawn_embers(m["x"], m["y"], count=14, col=RED, spd_min=70, spd_max=220)
                for e in enemies:
                    if math.hypot(e.x - m["x"], e.y - m["y"]) <= meteor_r + e.radius:
                        e.take_damage(s4_dmg, damage_texts, YELLOW, True, "magic")
                        e.apply_stun(2.0)
                self.meteors.remove(m)

        for exp in self.explosions[:]:
            exp["timer"] -= dt
            if exp["timer"] <= 0:
                self.explosions.remove(exp)

        for emb in self.embers[:]:
            emb["x"] += emb["vx"] * dt
            emb["y"] += emb["vy"] * dt
            emb["timer"] -= dt
            if emb["timer"] <= 0:
                self.embers.remove(emb)
# ================= pyro.py (ส่วนที่ 4 / 5) =================
    def _draw_flame_staff(self, surface):
        ang = self.facing_angle
        cos_a, sin_a = math.cos(ang), math.sin(ang)
        perp = ang + math.pi / 2
        cp, sp = math.cos(perp), math.sin(perp)

        # จังหวะยกคทาร่ายเวทย์
        lift = math.sin((1.0 - self.cast_anim_timer / 0.35) * math.pi) * 10 if self.cast_anim_timer > 0 else 0.0
        hand_x = self.x + cp * (self.radius + 3) + cos_a * (4 + lift)
        hand_y = self.y + sp * (self.radius + 3) + sin_a * (4 + lift)

        staff_bot = (hand_x - cos_a * 20, hand_y - sin_a * 20)
        staff_top = (hand_x + cos_a * 30, hand_y + sin_a * 30)

        # ด้ามคทาไม้เข้มคาดปลอกทอง
        # ด้ามคทาไม้เข้มคาดปลอกทอง
        pygame.draw.line(surface, (110, 45, 25), staff_bot, staff_top, 5)
        pygame.draw.line(surface, YELLOW, (staff_top[0] - cos_a * 7, staff_top[1] - sin_a * 7), staff_top, 6)

        # ลูกแก้วเพลิงที่ปลายคทา (ขยายใหญ่เมื่อ Passive พร้อม)
        orb_r = 9 if self.passive_cd <= 0 else 6
        pulse = math.sin(self.anim_time * 12.0) * 1.5
        pygame.draw.circle(surface, RED, (int(staff_top[0]), int(staff_top[1])), int(orb_r + 3 + pulse))
        pygame.draw.circle(surface, ORANGE, (int(staff_top[0]), int(staff_top[1])), int(orb_r))
        pygame.draw.circle(surface, YELLOW, (int(staff_top[0]), int(staff_top[1])), max(2, int(orb_r * 0.55)))

    def _draw_lava_and_meteors(self, surface):
        # 1. วาดบ่อลาวาพร้อมลวดลายแมกมาเดือด
        for pool in self.lava_pools:
            px, py = int(pool["x"]), int(pool["y"])
            pulse = math.sin(self.anim_time * 6.0 + px * 0.05) * 3
            if pool["is_circle"]:
                pr = int(pool["r"])
                pygame.draw.circle(surface, (160, 45, 15), (px, py), pr)
                pygame.draw.circle(surface, (230, 95, 25), (px, py), max(4, int(pr * 0.72 + pulse)), 2)
                pygame.draw.circle(surface, ORANGE, (px, py), pr, 3)
            else:
                w_p, h_p = pool["w"], pool["h"]
                rect = pygame.Rect(px - w_p / 2, py - h_p / 2, w_p, h_p)
                inner_rect = pygame.Rect(px - w_p * 0.38, py - h_p * 0.35, w_p * 0.76, h_p * 0.7)
                pygame.draw.rect(surface, (155, 40, 15), rect, border_radius=10)
                pygame.draw.rect(surface, (235, 100, 25), inner_rect, border_radius=8)
                pygame.draw.rect(surface, ORANGE, rect, 3, border_radius=10)
                # เส้นรอยแยกแมกมาสีทองกลางบ่อ
                pygame.draw.line(surface, YELLOW, (px - w_p * 0.3, py), (px + w_p * 0.3, py), 2)

        # 2. วาดอุกกาบาตพุ่งลงมาจากฟ้า
        meteor_r = int(2.2 * SCALE)
        for m in self.meteors:
            mx, my = int(m["x"]), int(m["y"])
            prog = 1.0 - max(0.0, m["delay"] / m.get("max_delay", 0.6))
            pygame.draw.circle(surface, RED, (mx, my), meteor_r, 2)
            pygame.draw.circle(surface, ORANGE, (mx, my), int(meteor_r * prog), 1)

            # ก้อนอุกกาบาตลุกเป็นไฟพุ่งเฉียงลงมาจากมุมบนขวา
            drop_h = (1.0 - prog) * 360
            rock_x = mx + drop_h * 0.45
            rock_y = my - drop_h
            pygame.draw.line(surface, ORANGE, (rock_x + 28, rock_y - 60), (rock_x, rock_y), 14)
            pygame.draw.line(surface, YELLOW, (rock_x + 18, rock_y - 38), (rock_x, rock_y), 6)
            pygame.draw.circle(surface, (120, 35, 20), (int(rock_x), int(rock_y)), 16)
            pygame.draw.circle(surface, ORANGE, (int(rock_x), int(rock_y)), 16, 3)

    def _draw_fire_effects(self, surface):
        # 3. วาดลูกไฟสกิล 2 พร้อมหางเปลวไฟ
        for fb in self.fireballs:
            if len(fb["trail"]) > 1:
                for i in range(len(fb["trail"]) - 1):
                    ratio = (i + 1) / len(fb["trail"])
                    thick = max(2, int(14 * ratio))
                    pygame.draw.line(surface, RED, fb["trail"][i], fb["trail"][i + 1], thick)
            fx, fy = int(fb["x"]), int(fb["y"])
            pygame.draw.circle(surface, RED, (fx, fy), 13)
            pygame.draw.circle(surface, ORANGE, (fx, fy), 9)
            pygame.draw.circle(surface, YELLOW, (fx, fy), 5)

        # 4. วาดแรงระเบิดและคลื่นกระแทก
        for exp in self.explosions:
            ratio = max(0.0, exp["timer"] / exp.get("max_t", 0.3))
            cx, cy = int(exp["x"]), int(exp["y"])
            r1 = int(exp["r"] * (1.15 - 0.4 * ratio))
            pygame.draw.circle(surface, exp["col"], (cx, cy), r1, max(2, int(8 * ratio)))
            pygame.draw.circle(surface, ORANGE, (cx, cy), int(r1 * 0.72), max(1, int(5 * ratio)))
            if exp.get("is_meteor", False):
                pygame.draw.circle(surface, WHITE, (cx, cy), int(r1 * 0.45), max(1, int(4 * ratio)))

        # 5. วาดสะเก็ดไฟทั้งหมด
        for emb in self.embers:
            ratio = max(0.0, emb["timer"] / emb["max_t"])
            pygame.draw.circle(surface, emb["col"], (int(emb["x"]), int(emb["y"])), max(1, int(emb["r"] * ratio)))
# ================= pyro.py (ส่วนที่ 5 / 5) =================
    def draw(self, surface, mouse_pos):
        pygame.draw.circle(surface, (80, 45, 40), (int(self.x), int(self.y)), int(self.aa_range), 1)

        self._draw_lava_and_meteors(surface)

        # เสาเพลิงหมุนวน 4 ทิศ สกิล 1
        if self.s1_active_timer > 0:
            beam_len = 3.0 * SCALE
            pygame.draw.circle(surface, ORANGE, (int(self.x), int(self.y)), int(beam_len), 2)
            for i in range(4):
                b_ang = self.s1_angle + i * (math.pi / 2)
                bx = self.x + math.cos(b_ang) * beam_len
                by = self.y + math.sin(b_ang) * beam_len
                pygame.draw.line(surface, RED, (self.x, self.y), (bx, by), 20)
                pygame.draw.line(surface, ORANGE, (self.x, self.y), (bx, by), 12)
                pygame.draw.line(surface, WHITE, (self.x, self.y), (bx, by), 4)
                pygame.draw.circle(surface, YELLOW, (int(bx), int(by)), 8)

        self._draw_fire_effects(surface)

        mx, my = mouse_pos
        if self.aiming_skill == "S2":
            ang = math.atan2(my - self.y, mx - self.x)
            ex = self.x + math.cos(ang) * (5.0 * SCALE)
            ey = self.y + math.sin(ang) * (5.0 * SCALE)
            pygame.draw.line(surface, RED, (self.x, self.y), (ex, ey), 3)
            pygame.draw.circle(surface, ORANGE, (int(ex), int(ey)), 8)
        elif self.aiming_skill == "S3":
            pygame.draw.circle(surface, PURPLE, (mx, my), int(2.8 * SCALE), 2)
            pygame.draw.rect(surface, ORANGE, (mx - 2.0 * SCALE, my - 1.0 * SCALE, 4.0 * SCALE, 2.0 * SCALE), 2)
        elif self.aiming_skill == "S4":
            pygame.draw.circle(surface, YELLOW, (mx, my), int(2.8 * SCALE), 2)

        # วงแหวนไฟรอบตัวเมื่อ Passive บ่อลาวาพร้อม
        if self.passive_cd <= 0:
            pulse_r = self.radius + 5 + math.sin(self.anim_time * 8.0) * 2
            pygame.draw.circle(surface, ORANGE, (int(self.x), int(self.y)), int(pulse_r), 2)

        atk_prog = 1.0 - (self.cast_anim_timer / 0.35) if self.cast_anim_timer > 0 else 0.0
        pose = "spin" if self.s1_active_timer > 0 else ("ult" if len(self.meteors) > 0 else None)
        draw_chibi_hero_model(
            surface, self, "PYRO", self.facing_angle,
            is_moving=getattr(self, "_is_moving", False),
            attack_prog=atk_prog, skill_pose=pose
        )

