# ================= monk.py (ส่วนที่ 1 / 5) =================
import pygame
import math
import random
from settings import *
from hero_model_system import draw_chibi_hero_model


class Monk:
    def __init__(self, x, y, dmg_bonus=0.0, hp_bonus=0.0):
        self.x = x
        self.y = y
        self.radius = 20
        self.lv = 1
        self.base_dmg_bonus = dmg_bonus

        self.max_hp = 1500.0 * (1.0 + hp_bonus)
        self.hp = self.max_hp
        self.max_ep = 300.0
        self.ep = self.max_ep
        self.base_speed = 205
        self.invuln_timer = 0.0

        # โจมตีปกติเล็งอัตโนมัติ: หมัดสีทอง ระยะรัศมี 2 องศา 45
        self.aa_range = 2.0 * SCALE
        self.aa_arc = math.radians(45)
        self.aa_cd = 0.0
        self.aa_base_interval = 1.0
        self.locked_target = None

        # สกิลติดตัว: นอกการต่อสู้ได้รับโล่ 5% ของ Max HP
        self.combat_timer = 0.0
        self.shield = 0.0
        self.max_shield = self.max_hp * 0.05

        # คูลดาวน์และการเล็งสกิล (Z, X, V เล็งเอง / C อัตโนมัติ)
        self.s1_cd = 0.0
        self.s2_cd = 0.0
        self.s3_cd = 0.0
        self.s4_cd = 0.0
        self.aiming_skill = None
        self.s4_aiming = False

        # โปรเจกไทล์ S1 (ปาระเบิด) และ S2 (ดึงศัตรู)
        self.s1_bomb = None
        self.s2_hook = None
        self.pulled_enemies = []

        # สกิล 3: ยืนอยู่กับที่ 5 วิ รัศมี 5 ดาเมจ + สตั้น 0.75 วิ ทุก 1 วิ
        self.s3_active_timer = 0.0
        self.s3_tick_timer = 0.0

        # สกิล 4: ยืนอยู่กับที่ 5 วิ ดูดกรวย 45 องศา รัศมี 6 ดาเมจทุก 0.5 วิ
        self.s4_active_timer = 0.0
        self.s4_tick_timer = 0.0
        self.s4_angle = 0.0

        # แอนิเมชันและเอฟเฟกต์
        self.anim_time = 0.0
        self.facing_angle = 0.0
        self.punch_anim = 0.0
        self.punch_hand = 1
        self.effects = []
        self.particles = []

    def get_damage_multiplier(self):
        return 1.0 + self.base_dmg_bonus

    def take_damage(self, amount):
        if self.invuln_timer > 0:
            return
        self.combat_timer = 3.0
        if self.shield > 0:
            absorbed = min(self.shield, amount)
            self.shield -= absorbed
            amount -= absorbed
            self.spawn_particles(self.x, self.y, 8, YELLOW, 50, 140)
            if amount <= 0:
                self.invuln_timer = 0.25
                return
        self.hp = max(0.0, self.hp - amount)
        self.invuln_timer = 0.35

    def spawn_particles(self, x, y, count=12, col=YELLOW, spd_min=60, spd_max=220, life=0.45):
        for _ in range(count):
            a = random.uniform(0, math.pi * 2)
            spd = random.uniform(spd_min, spd_max)
            self.particles.append({
                "x": x, "y": y,
                "vx": math.cos(a) * spd,
                "vy": math.sin(a) * spd,
                "r": random.randint(2, 5),
                "timer": random.uniform(life * 0.5, life),
                "max_t": life,
                "col": col
            })

    def _find_nearest_enemy(self, enemies, max_range):
        best = None
        min_d = max_range
        for e in enemies:
            d = math.hypot(e.x - self.x, e.y - self.y) - e.radius
            if d <= min_d:
                min_d = d
                best = e
        return best

    def _angle_diff(self, a, b):
        return (a - b + math.pi) % (2 * math.pi) - math.pi
# ================= monk.py (ส่วนที่ 2 / 5) =================
    # โจมตีปกติเล็งอัตโนมัติ: หมัดสีทอง 250 + Lv * 40 ระยะรัศมี 2 องศา 45
    def basic_attack(self, damage_texts, enemies):
        if self.aa_cd > 0 or self.s3_active_timer > 0 or self.s4_active_timer > 0:
            return
        target = self._find_nearest_enemy(enemies, self.aa_range)
        if not target:
            return

        self.combat_timer = 3.0
        self.aa_cd = self.aa_base_interval
        self.punch_anim = 0.22
        self.punch_hand *= -1
        ang = math.atan2(target.y - self.y, target.x - self.x)
        self.facing_angle = ang

        dmg = (250.0 + self.lv * 40.0) * self.get_damage_multiplier()
        for e in enemies:
            if math.hypot(e.x - self.x, e.y - self.y) <= self.aa_range + e.radius:
                if abs(self._angle_diff(math.atan2(e.y - self.y, e.x - self.x), ang)) <= self.aa_arc / 2:
                    e.take_damage(dmg, damage_texts, YELLOW, False, "physical")
                    self.spawn_particles(e.x, e.y, 10, YELLOW, 80, 230)

        self.effects.append({
            "type": "gold_punch", "x": self.x, "y": self.y,
            "ang": ang, "r": self.aa_range, "arc": self.aa_arc, "timer": 0.24, "max_t": 0.24
        })

    def toggle_aim(self, skill_name, cd, ep_cost):
        if self.s3_active_timer > 0 or self.s4_active_timer > 0:
            return
        if cd <= 0 and self.ep >= ep_cost:
            self.aiming_skill = None if self.aiming_skill == skill_name else skill_name
            self.s4_aiming = False

    # ปุ่ม Z: เปิดเล็งสกิล 1 (ปาระเบิด ระยะ 10, CD 8, EP 25)
    def cast_skill_1(self):
        self.toggle_aim("S1", self.s1_cd, 25)

    # ปุ่ม X: เปิดเล็งสกิล 2 (ดึงศัตรู, CD 12, EP 25)
    def cast_skill_2(self):
        self.toggle_aim("S2", self.s2_cd, 25)

    # ปุ่ม C: สกิล 3 อัตโนมัติ (ยืนอยู่กับที่ 5 วิ รัศมี 5 ดาเมจ + สตั้น 0.75 วิ ทุก 1 วิ, CD 15, EP 35)
    def cast_skill_3(self, enemies, damage_texts):
        if self.s3_cd > 0 or self.ep < 35 or self.s3_active_timer > 0 or self.s4_active_timer > 0:
            return
        self.ep -= 35
        self.s3_cd = 15.0
        self.s3_active_timer = 5.0
        self.s3_tick_timer = 0.0
        self.aiming_skill = None
        self.s4_aiming = False
        self.combat_timer = 3.0
        self._trigger_s3_pulse(enemies, damage_texts)

    # ปุ่ม V: เปิดเล็งสกิล 4 (ดูดศัตรูกรวย 45 องศา รัศมี 6 นาน 5 วิ, CD 30, EP 60)
    def cast_skill_4(self):
        if self.s3_active_timer > 0 or self.s4_active_timer > 0:
            return
        if self.s4_cd <= 0 and self.ep >= 60:
            self.s4_aiming = not self.s4_aiming
            self.aiming_skill = None

    def execute_aimed_skill(self, mouse_pos):
        mx, my = mouse_pos
        ang = math.atan2(my - self.y, mx - self.x)
        self.facing_angle = ang

        # ปล่อยสกิล 1: ปาระเบิดระยะ 10
        if self.aiming_skill == "S1" and self.s1_cd <= 0 and self.ep >= 25 and self.s1_bomb is None:
            self.ep -= 25
            self.s1_cd = 8.0
            self.combat_timer = 3.0
            self.s1_bomb = {
                "x": self.x, "y": self.y, "ang": ang,
                "speed": 720.0, "dist": 0.0, "max_dist": 10.0 * SCALE, "trail": []
            }
            self.spawn_particles(self.x, self.y, 10, ORANGE, 60, 180)

        # ปล่อยสกิล 2: ยิงสายดึงศัตรู
        elif self.aiming_skill == "S2" and self.s2_cd <= 0 and self.ep >= 25 and self.s2_hook is None:
            self.ep -= 25
            self.s2_cd = 12.0
            self.combat_timer = 3.0
            self.s2_hook = {
                "x": self.x, "y": self.y, "ang": ang,
                "speed": 950.0, "dist": 0.0, "max_dist": 8.5 * SCALE
            }
            self.spawn_particles(self.x, self.y, 10, CYAN, 60, 180)

        self.aiming_skill = None

    def execute_skill_4(self, mouse_pos, enemies, damage_texts):
        if self.s4_aiming and self.s4_cd <= 0 and self.ep >= 60:
            mx, my = mouse_pos
            self.ep -= 60
            self.s4_cd = 30.0
            self.s4_aiming = False
            self.s4_active_timer = 5.0
            self.s4_tick_timer = 0.5
            self.s4_angle = math.atan2(my - self.y, mx - self.x)
            self.facing_angle = self.s4_angle
            self.combat_timer = 3.0
            self.spawn_particles(self.x, self.y, 26, YELLOW, 90, 280)
# ================= monk.py (ส่วนที่ 3 / 5) =================
    def _explode_bomb(self, bx, by, enemies, damage_texts):
        boom_r = 2.6 * SCALE
        dmg = 400.0 * self.get_damage_multiplier()
        for e in enemies:
            if math.hypot(e.x - bx, e.y - by) <= boom_r + e.radius:
                e.take_damage(dmg, damage_texts, ORANGE, True, "magic")
                e.apply_stun(1.5)
                self.effects.append({"type": "stun_ring", "x": e.x, "y": e.y, "r": e.radius + 14, "timer": 0.45, "max_t": 0.45})
                self.spawn_particles(e.x, e.y, 12, YELLOW, 80, 240)

        self.effects.append({
            "type": "bomb_blast", "x": bx, "y": by,
            "r": boom_r, "timer": 0.42, "max_t": 0.42
        })
        self.spawn_particles(bx, by, 32, ORANGE, 110, 340, 0.55)

    def _trigger_s3_pulse(self, enemies, damage_texts):
        pulse_r = 5.0 * SCALE
        dmg = (250.0 + self.lv * 60.0) * self.get_damage_multiplier()
        for e in enemies:
            if math.hypot(e.x - self.x, e.y - self.y) <= pulse_r + e.radius:
                e.take_damage(dmg, damage_texts, YELLOW, True, "magic")
                e.apply_stun(0.75)
                self.effects.append({"type": "stun_ring", "x": e.x, "y": e.y, "r": e.radius + 12, "timer": 0.4, "max_t": 0.4})
                self.spawn_particles(e.x, e.y, 8, YELLOW, 70, 200)

        self.effects.append({
            "type": "s3_shockwave", "x": self.x, "y": self.y,
            "r": pulse_r, "timer": 0.45, "max_t": 0.45
        })
        self.spawn_particles(self.x, self.y, 24, CYAN, 100, 300)

    def update(self, dt, keys, mouse_pos, enemies, damage_texts):
        mx, my = mouse_pos
        self.anim_time += dt
        self.ep = min(self.max_ep, self.ep + 2.0 * dt)

        for attr in ("aa_cd", "s1_cd", "s2_cd", "s3_cd", "s4_cd", "invuln_timer", "punch_anim"):
            v = getattr(self, attr)
            if v > 0:
                setattr(self, attr, max(0.0, v - dt))

        # สกิลติดตัว: เมื่อไม่ได้ต่อสู้ ได้รับโล่ 5% ของ Max HP
        if self.combat_timer > 0:
            self.combat_timer = max(0.0, self.combat_timer - dt)
        else:
            target_shield = self.max_hp * 0.05
            self.max_shield = target_shield
            if self.shield < target_shield:
                self.shield = min(target_shield, self.shield + (target_shield * 0.5) * dt)

        self.locked_target = self._find_nearest_enemy(enemies, self.aa_range)
        if self.s4_active_timer > 0:
            self.facing_angle = self.s4_angle
        elif self.aiming_skill or self.s4_aiming:
            self.facing_angle = math.atan2(my - self.y, mx - self.x)
        elif self.locked_target:
            self.facing_angle = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
        else:
            self.facing_angle = math.atan2(my - self.y, mx - self.x)

        # เคลื่อนที่ (ระหว่างใช้สกิล 3 หรือ 4 จะยืนอยู่กับที่ไปไหนไม่ได้)
        if self.s3_active_timer <= 0 and self.s4_active_timer <= 0:
            spd = self.base_speed * (0.5 if getattr(self, "slow_timer", 0) > 0 else 1.0)
            dx = (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT])
            dy = (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (keys[pygame.K_w] or keys[pygame.K_UP])
            self._is_moving = (dx != 0 or dy != 0)
            if self._is_moving:
                length = math.hypot(dx, dy)
                self.x = max(self.radius, min(WIDTH - self.radius, self.x + (dx / length) * spd * dt))
                self.y = max(self.radius, min(HEIGHT - self.radius, self.y + (dy / length) * spd * dt))

# ================= monk.py (ส่วนที่ 4 / 5) =================
        # อัปเดตสกิล 1: ปาระเบิดระยะ 10 โดนศัตรูหยุดทันที + สตั้น 1.5 วิ
        if self.s1_bomb is not None:
            b = self.s1_bomb
            b["trail"].append((b["x"], b["y"]))
            if len(b["trail"]) > 6:
                b["trail"].pop(0)
            step = b["speed"] * dt
            b["x"] += math.cos(b["ang"]) * step
            b["y"] += math.sin(b["ang"]) * step
            b["dist"] += step

            hit = any(math.hypot(e.x - b["x"], e.y - b["y"]) <= e.radius + 14 for e in enemies)
            if hit or b["dist"] >= b["max_dist"]:
                self._explode_bomb(b["x"], b["y"], enemies, damage_texts)
                self.s1_bomb = None

        # อัปเดตสกิล 2: ยิงสายดึงศัตรูเข้ามาหาเรา ดาเมจเวท 500 + สตั้น 1 วิ
        if self.s2_hook is not None:
            hk = self.s2_hook
            step = hk["speed"] * dt
            hk["x"] += math.cos(hk["ang"]) * step
            hk["y"] += math.sin(hk["ang"]) * step
            hk["dist"] += step

            hit_enemy = None
            for e in enemies:
                if math.hypot(e.x - hk["x"], e.y - hk["y"]) <= e.radius + 16:
                    hit_enemy = e
                    break

            if hit_enemy is not None:
                dmg = 500.0 * self.get_damage_multiplier()
                hit_enemy.take_damage(dmg, damage_texts, CYAN, True, "magic")
                hit_enemy.apply_stun(1.0)
                self.effects.append({"type": "pull_beam", "x1": self.x, "y1": self.y, "x2": hit_enemy.x, "y2": hit_enemy.y, "timer": 0.35, "max_t": 0.35})
                self.effects.append({"type": "stun_ring", "x": hit_enemy.x, "y": hit_enemy.y, "r": hit_enemy.radius + 14, "timer": 0.45, "max_t": 0.45})
                self.pulled_enemies.append({"enemy": hit_enemy, "timer": 0.22})
                self.spawn_particles(hit_enemy.x, hit_enemy.y, 18, CYAN, 80, 240)
                self.s2_hook = None
            elif hk["dist"] >= hk["max_dist"]:
                self.s2_hook = None

        # ดึงศัตรูที่โดนสกิล 2 เข้ามาประชิดตัวเราอย่างนุ่มนวล
        for pe in self.pulled_enemies[:]:
            pe["timer"] -= dt
            e = pe["enemy"]
            if e in enemies:
                ang_in = math.atan2(self.y - e.y, self.x - e.x)
                dist = math.hypot(self.x - e.x, self.y - e.y)
                stop_d = self.radius + e.radius + 8
                if dist > stop_d:
                    pull_spd = max(600.0, (dist - stop_d) / max(0.05, pe["timer"]))
                    e.x += math.cos(ang_in) * min(dist - stop_d, pull_spd * dt)
                    e.y += math.sin(ang_in) * min(dist - stop_d, pull_spd * dt)
            if pe["timer"] <= 0:
                self.pulled_enemies.remove(pe)

        # อัปเดตสกิล 3: ยืนอยู่กับที่ 5 วิ ปล่อยคลื่นสตั้นทุก 1 วิ
        if self.s3_active_timer > 0:
            self.s3_active_timer -= dt
            self.s3_tick_timer += dt
            if self.s3_tick_timer >= 1.0:
                self.s3_tick_timer -= 1.0
                self._trigger_s3_pulse(enemies, damage_texts)

        # อัปเดตสกิล 4: ยืนอยู่กับที่ 5 วิ ดูดศัตรูในกรวย 45 องศา รัศมี 6 และทำดาเมจเวททุก 0.5 วิ (วินาทีละ 500 = ครั้งละ 250)
        if self.s4_active_timer > 0:
            self.s4_active_timer -= dt
            self.s4_tick_timer -= dt
            cone_r = 6.0 * SCALE
            half_arc = math.radians(45) / 2

            # เอฟเฟกต์เส้นดูดเข้าหาตัว
            if random.random() < 0.75:
                ra = self.s4_angle + random.uniform(-half_arc, half_arc)
                rd = random.uniform(cone_r * 0.4, cone_r)
                sx = self.x + math.cos(ra) * rd
                sy = self.y + math.sin(ra) * rd
                self.effects.append({"type": "vortex_line", "x1": sx, "y1": sy, "x2": self.x, "y2": self.y, "timer": 0.18, "max_t": 0.18})

            do_dmg = False
            if self.s4_tick_timer <= 0:
                self.s4_tick_timer += 0.5
                do_dmg = True

            tick_dmg = 250.0 * self.get_damage_multiplier()
            for e in enemies:
                dist = math.hypot(e.x - self.x, e.y - self.y)
                if dist <= cone_r + e.radius:
                    ang_e = math.atan2(e.y - self.y, e.x - self.x)
                    if abs(self._angle_diff(ang_e, self.s4_angle)) <= half_arc:
                        # ดูดศัตรูเข้ามาหาเราเรื่อยๆ
                        if dist > self.radius + e.radius + 4:
                            pull_ang = math.atan2(self.y - e.y, self.x - e.x)
                            e.x += math.cos(pull_ang) * 230.0 * dt
                            e.y += math.sin(pull_ang) * 230.0 * dt
                        if do_dmg:
                            e.take_damage(tick_dmg, damage_texts, YELLOW, True, "magic")
                            self.spawn_particles(e.x, e.y, 6, YELLOW, 50, 160)

        for eff in self.effects[:]:
            eff["timer"] -= dt
            if eff["timer"] <= 0:
                self.effects.remove(eff)

        for p in self.particles[:]:
            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
            p["timer"] -= dt
            if p["timer"] <= 0:
                self.particles.remove(p)
# ================= monk.py (ส่วนที่ 5 / 5) =================
    def _draw_effects(self, surface):
        for eff in self.effects:
            ratio = max(0.0, eff["timer"] / eff.get("max_t", 0.3))
            etype = eff["type"]

            # เอฟเฟกต์การต่อยหมัดทองคำ
            if etype == "gold_punch":
                cx, cy = int(eff["x"]), int(eff["y"])
                r = int(eff["r"])
                rect = pygame.Rect(cx - r, cy - r, r * 2, r * 2)
                sa = -eff["ang"] - eff["arc"] / 2
                ea = -eff["ang"] + eff["arc"] / 2
                pygame.draw.arc(surface, YELLOW, rect, sa, ea, max(4, int(14 * ratio)))
                pygame.draw.arc(surface, WHITE, rect, sa + 0.1, ea - 0.1, max(2, int(6 * ratio)))

            # เอฟเฟกต์ปาระเบิด (S1)
            elif etype == "bomb_blast":
                cx, cy = int(eff["x"]), int(eff["y"])
                r = int(eff["r"] * (1.2 - 0.45 * ratio))
                pygame.draw.circle(surface, ORANGE, (cx, cy), r, max(3, int(12 * ratio)))
                pygame.draw.circle(surface, YELLOW, (cx, cy), int(r * 0.72), max(2, int(8 * ratio)))
                pygame.draw.circle(surface, WHITE, (cx, cy), int(r * 0.4), max(1, int(4 * ratio)))

            # เอฟเฟกต์การสตั้นบนตัวศัตรู
            elif etype == "stun_ring":
                cx, cy = int(eff["x"]), int(eff["y"])
                r = int(eff["r"])
                pygame.draw.ellipse(surface, YELLOW, (cx - r, cy - r // 2 - 14, r * 2, r), max(2, int(4 * ratio)))

            # เอฟเฟกต์การดึง (S2)
            elif etype == "pull_beam":
                pygame.draw.line(surface, CYAN, (eff["x1"], eff["y1"]), (eff["x2"], eff["y2"]), max(3, int(10 * ratio)))
                pygame.draw.line(surface, WHITE, (eff["x1"], eff["y1"]), (eff["x2"], eff["y2"]), max(1, int(4 * ratio)))

            # เอฟเฟกต์คลื่นสตั้นรอบตัว (S3)
            elif etype == "s3_shockwave":
                cx, cy = int(eff["x"]), int(eff["y"])
                r = int(eff["r"] * (1.15 - 0.4 * ratio))
                pygame.draw.circle(surface, YELLOW, (cx, cy), r, max(3, int(10 * ratio)))
                pygame.draw.circle(surface, CYAN, (cx, cy), int(r * 0.75), max(1, int(5 * ratio)))

            # เอฟเฟกต์เส้นลมดูด (S4)
            elif etype == "vortex_line":
                pygame.draw.line(surface, YELLOW, (eff["x1"], eff["y1"]), (eff["x2"], eff["y2"]), max(1, int(3 * ratio)))

        for p in self.particles:
            ratio = max(0.0, p["timer"] / p["max_t"])
            pygame.draw.circle(surface, p["col"], (int(p["x"]), int(p["y"])), max(1, int(p["r"] * ratio)))

    def draw(self, surface, mouse_pos):
        mx, my = mouse_pos
        pygame.draw.circle(surface, (75, 65, 40), (int(self.x), int(self.y)), int(self.aa_range), 1)

        if self.locked_target is not None:
            pygame.draw.circle(surface, YELLOW, (int(self.locked_target.x), int(self.locked_target.y)),
                               self.locked_target.radius + 5, 1)

        # เส้นเล็งเมาส์สำหรับ S1, S2 และกรวยเล็ง S4
        ang = math.atan2(my - self.y, mx - self.x)
        if self.aiming_skill == "S1":
            ex, ey = self.x + math.cos(ang) * (10.0 * SCALE), self.y + math.sin(ang) * (10.0 * SCALE)
            pygame.draw.line(surface, ORANGE, (self.x, self.y), (ex, ey), 3)
            pygame.draw.circle(surface, ORANGE, (int(ex), int(ey)), int(2.6 * SCALE), 2)
        elif self.aiming_skill == "S2":
            ex, ey = self.x + math.cos(ang) * (8.5 * SCALE), self.y + math.sin(ang) * (8.5 * SCALE)
            pygame.draw.line(surface, CYAN, (self.x, self.y), (ex, ey), 4)
            pygame.draw.circle(surface, CYAN, (int(ex), int(ey)), 12, 2)
        elif self.s4_aiming:
            cone_r = 6.0 * SCALE
            ha = math.radians(45) / 2
            p1 = (self.x + math.cos(ang - ha) * cone_r, self.y + math.sin(ang - ha) * cone_r)
            p2 = (self.x + math.cos(ang + ha) * cone_r, self.y + math.sin(ang + ha) * cone_r)
            pygame.draw.line(surface, YELLOW, (self.x, self.y), p1, 3)
            pygame.draw.line(surface, YELLOW, (self.x, self.y), p2, 3)
            rect = pygame.Rect(int(self.x - cone_r), int(self.y - cone_r), int(cone_r * 2), int(cone_r * 2))
            pygame.draw.arc(surface, YELLOW, rect, -ang - ha, -ang + ha, 3)

        # กรวยดูดพลังกำลังทำงาน (S4)
        if self.s4_active_timer > 0:
            cone_r = 6.0 * SCALE
            ha = math.radians(45) / 2
            p1 = (self.x + math.cos(self.s4_angle - ha) * cone_r, self.y + math.sin(self.s4_angle - ha) * cone_r)
            p2 = (self.x + math.cos(self.s4_angle + ha) * cone_r, self.y + math.sin(self.s4_angle + ha) * cone_r)
            pygame.draw.line(surface, YELLOW, (self.x, self.y), p1, 4)
            pygame.draw.line(surface, YELLOW, (self.x, self.y), p2, 4)
            rect = pygame.Rect(int(self.x - cone_r), int(self.y - cone_r), int(cone_r * 2), int(cone_r * 2))
            pygame.draw.arc(surface, ORANGE, rect, -self.s4_angle - ha, -self.s4_angle + ha, 4)

        self._draw_effects(surface)

        # วาดลูกระเบิดกำลังลอย (S1)
        if self.s1_bomb is not None:
            b = self.s1_bomb
            for i in range(len(b["trail"]) - 1):
                pygame.draw.line(surface, ORANGE, b["trail"][i], b["trail"][i + 1], 4)
            pygame.draw.circle(surface, RED, (int(b["x"]), int(b["y"])), 10)
            pygame.draw.circle(surface, YELLOW, (int(b["x"]), int(b["y"])), 10, 2)

        # วาดโซ่ดึงกำลังพุ่ง (S2)
        if self.s2_hook is not None:
            hk = self.s2_hook
            pygame.draw.line(surface, CYAN, (self.x, self.y), (hk["x"], hk["y"]), 5)
            pygame.draw.line(surface, WHITE, (self.x, self.y), (hk["x"], hk["y"]), 2)
            pygame.draw.circle(surface, YELLOW, (int(hk["x"]), int(hk["y"])), 9)

        atk_prog = 1.0 - (self.punch_anim / 0.22) if self.punch_anim > 0 else 0.0
        pose = "ult" if (self.s3_active_timer > 0 or self.s4_active_timer > 0) else None
        draw_chibi_hero_model(
            surface, self, "MONK", self.facing_angle,
            is_moving=getattr(self, "_is_moving", False),
            attack_prog=atk_prog, skill_pose=pose
        )

        # แถบโล่ติดตัวบนหัว
        if self.shield > 0 and self.max_shield > 0:
            bw = 46
            sr = max(0.0, min(1.0, self.shield / self.max_shield))
            pygame.draw.rect(surface, BLACK, (self.x - bw // 2, self.y - self.radius - 14, bw, 5))
            pygame.draw.rect(surface, CYAN, (self.x - bw // 2, self.y - self.radius - 14, bw * sr, 5))
