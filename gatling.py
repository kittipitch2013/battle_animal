# ================= gatling.py (ส่วนที่ 1 / 5) =================
import pygame
import math
import random
from settings import *
from hero_model_system import draw_chibi_hero_model


class Gatling:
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
        self.base_speed = 200
        self.invuln_timer = 0.0

        # โจมตีปกติเล็งอัตโนมัติ: ระยะ 8 ยิงรัวมาก
        self.aa_range = 8.0 * SCALE
        self.aa_cd = 0.0
        self.aa_base_interval = 0.22
        self.locked_target = None

        # สกิลติดตัว: เก็บ Stack สูงสุด 50
        self.stacks = 0
        self.max_stacks = 200

        # คูลดาวน์และการเล็ง (S3 เล็งเอง ที่เหลือกดใช้ทันที)
        self.s1_cd = 0.0
        self.s2_cd = 0.0
        self.s3_cd = 0.0
        self.s4_cd = 0.0
        self.aiming_skill = None
        self.s4_aiming = False

        # บัฟสกิล 1: วิ่งไว 20+(stack*0.5)% + ตีไว 10+(stack*0.25)% นาน 3 วิ
        self.s1_timer = 0.0
        self.s1_spd_bonus = 0.0
        self.s1_aspd_bonus = 0.0

        # สกิล 2: โหมดยิงเลเซอร์ ดาเมจ x3 แต่ยิงช้า นาน 5 วิ
        self.laser_timer = 0.0

        # สกิล 3: ยิงปืนกลรูปกรวย 45 องศา รัศมี 8 นาน 4-6 วิ ตาม Stack + ลดเกราะ 20%
        self.s3_active_timer = 0.0
        self.s3_tick_timer = 0.0
        self.s3_angle = 0.0

        # สกิล 4: ใช้ 50 Stack -> Iron Body + วิ่งไว 30% + ตีไว 50% + ดาเมจ x4 + ดูดเลือด 10% นาน 8 วิ
        self.s4_timer = 0.0

        # กระสุนและเอฟเฟกต์
        self.bullets = []
        self.anim_time = 0.0
        self.facing_angle = 0.0
        self.barrel_spin = 0.0
        self.effects = []
        self.particles = []

    def get_damage_multiplier(self):
        mult = 1.0 + self.base_dmg_bonus
        if self.s4_timer > 0:
            mult *= 4.0
        return mult

    def get_current_aa_interval(self):
        aspd_bonus = 0.0
        if self.s1_timer > 0:
            aspd_bonus += self.s1_aspd_bonus
        if self.s4_timer > 0:
            aspd_bonus += 0.50
        interval = self.aa_base_interval / (1.0 + aspd_bonus)
        if self.laser_timer > 0:
            interval *= 4.2  # โหมดเลเซอร์ยิงช้าลงแต่แรง x3
        return interval

    def apply_stun(self, duration):
        if self.s4_timer <= 0:
            self.stun_timer = max(getattr(self, "stun_timer", 0.0), duration)

    def apply_slow(self, duration):
        if self.s4_timer <= 0:
            self.slow_timer = max(getattr(self, "slow_timer", 0.0), duration)

    def take_damage(self, amount):
        if self.invuln_timer <= 0:
            self.hp = max(0.0, self.hp - amount)
            self.invuln_timer = 0.35

    def spawn_particles(self, x, y, count=10, col=YELLOW, spd_min=60, spd_max=220, life=0.4):
        for _ in range(count):
            a = random.uniform(0, math.pi * 2)
            spd = random.uniform(spd_min, spd_max)
            self.particles.append({
                "x": x, "y": y,
                "vx": math.cos(a) * spd,
                "vy": math.sin(a) * spd,
                "r": random.randint(2, 4),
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

    def _gain_stack(self, amount=1):
        self.stacks = min(self.max_stacks, self.stacks + amount)
# ================= gatling.py (ส่วนที่ 2 / 5) =================
    def _deal_damage(self, enemy, dmg, damage_texts, col=WHITE, is_crit=False, dmg_type="physical"):
        dealt = enemy.take_damage(dmg, damage_texts, col, is_crit, dmg_type)
        if self.s4_timer > 0 and dealt > 0:
            self.hp = min(self.max_hp, self.hp + dealt * 0.10)
        return dealt

    def _apply_armor_shred(self, enemy, duration=1.0):
        if not getattr(enemy, "_gatling_shred_init", False):
            enemy._gatling_shred_init = True
            enemy._orig_phys_def = getattr(enemy, "phys_def", 0.0)
            enemy._orig_mag_def = getattr(enemy, "mag_def", 0.0)
        enemy._shred_timer = max(getattr(enemy, "_shred_timer", 0.0), duration)
        enemy.phys_def = enemy._orig_phys_def * 0.80
        enemy.mag_def = enemy._orig_mag_def * 0.80

    # โจมตีปกติเล็งอัตโนมัติ: ปืนกลแกตลิ่ง 100 + Lv*20 (หรือโหมดเลเซอร์ x3)
    def basic_attack(self, damage_texts, enemies):
        if self.aa_cd > 0:
            return
        target = self._find_nearest_enemy(enemies, self.aa_range)
        if not target:
            return

        self.aa_cd = self.get_current_aa_interval()
        self.barrel_spin += 1.4
        ang = math.atan2(target.y - self.y, target.x - self.x)
        self.facing_angle = ang
        base_dmg = (100.0 + self.lv * 20.0) * self.get_damage_multiplier()

        if self.laser_timer > 0:
            # โหมดเลเซอร์: ดาเมจ x3 ยิงทะลุเป็นเส้นตรงระยะ 8
            laser_dmg = base_dmg * 3.0
            ex = self.x + math.cos(ang) * self.aa_range
            ey = self.y + math.sin(ang) * self.aa_range
            hit_any = False
            for e in enemies:
                dx, dy = e.x - self.x, e.y - self.y
                proj = dx * math.cos(ang) + dy * math.sin(ang)
                if 0 <= proj <= self.aa_range + e.radius:
                    perp_d = abs(-dx * math.sin(ang) + dy * math.cos(ang))
                    if perp_d <= e.radius + 12:
                        self._deal_damage(e, laser_dmg, damage_texts, RED, True, "magic")
                        self.spawn_particles(e.x, e.y, 8, RED, 70, 200)
                        hit_any = True
            if hit_any:
                self._gain_stack(1)
            self.effects.append({
                "type": "laser_beam", "x1": self.x + math.cos(ang) * 24, "y1": self.y + math.sin(ang) * 24,
                "x2": ex, "y2": ey, "timer": 0.18, "max_t": 0.18
            })
        else:
            # โหมดปืนกลแกตลิ่งปกติ: ยิงกระสุนรัวเร็ว
            spread = random.uniform(-0.06, 0.06)
            b_ang = ang + spread
            mx = self.x + math.cos(ang) * 26
            my = self.y + math.sin(ang) * 26
            self.bullets.append({
                "x": mx, "y": my, "ang": b_ang,
                "speed": 1050.0, "dist": 0.0, "max_dist": self.aa_range,
                "dmg": base_dmg
            })
            self.effects.append({"type": "muzzle_flash", "x": mx, "y": my, "ang": ang, "timer": 0.08, "max_t": 0.08})

    # สกิล 1 (Z): เพิ่มความเร็วเคลื่อนที่ 20+(stack*0.5)% + เร็วตี 10+(stack*0.25)% นาน 3 วิ (CD 8, EP 20)
    def cast_skill_1(self):
        if self.s1_cd > 0 or self.ep < 20:
            return
        self.ep -= 20
        self.s1_cd = 8.0
        self.s1_timer = 3.0
        self.s1_spd_bonus = (20.0 + self.stacks * 0.125) / 100.0
        self.s1_aspd_bonus = (10.0 + self.stacks * 0.067) / 100.0
        self.effects.append({"type": "buff_ring", "x": self.x, "y": self.y, "r": 2.2 * SCALE, "timer": 0.35, "max_t": 0.35, "col": CYAN})
        self.spawn_particles(self.x, self.y, 18, CYAN, 80, 220)

    # สกิล 2 (X): เปลี่ยนโหมดเป็นเลเซอร์ ดาเมจ x3 ยิงช้า นาน 5 วิ (CD 8, EP 20)
    def cast_skill_2(self):
        if self.s2_cd > 0 or self.ep < 20:
            return
        self.ep -= 20
        self.s2_cd = 8.0
        self.laser_timer = 5.0
        self.effects.append({"type": "buff_ring", "x": self.x, "y": self.y, "r": 2.2 * SCALE, "timer": 0.35, "max_t": 0.35, "col": RED})
        self.spawn_particles(self.x, self.y, 20, RED, 80, 240)

    # สกิล 3 (C): เปิดเล็งกราดยิงรูปกรวย 45 องศา รัศมี 8 (CD 18, EP 35)
    def cast_skill_3(self):
        if self.s3_cd <= 0 and self.ep >= 35 and self.s3_active_timer <= 0:
            self.aiming_skill = None if self.aiming_skill == "S3" else "S3"

    def execute_aimed_skill(self, mouse_pos):
        if self.aiming_skill == "S3" and self.s3_cd <= 0 and self.ep >= 35:
            mx, my = mouse_pos
            self.ep -= 35
            self.s3_cd = 18.0
            # ระยะเวลาต่ำสุด 4 วิ สูงสุด 6 วิ ตาม Stack (0-50)
            self.s3_active_timer = 4.0 + (self.stacks / 200.0) * 2.0
            self.s3_tick_timer = 0.0
            self.s3_angle = math.atan2(my - self.y, mx - self.x)
            self.facing_angle = self.s3_angle
            self.spawn_particles(self.x, self.y, 20, ORANGE, 80, 240)
        self.aiming_skill = None

    # สกิล 4 (V): ต้องมี 50 Stack จึงกดได้ -> รีเซ็ต Stack เหลือ 0 + บัฟ 5 อย่าง 8 วิ (CD 40, EP 80)
    def cast_skill_4(self):
        if self.s4_cd > 0 or self.ep < 80 or self.stacks < 200:
            return
        self.ep -= 80
        self.s4_cd = 40.0
        self.stacks = 0
        self.s4_timer = 8.0
        self.stun_timer = 0.0
        self.slow_timer = 0.0
        self.effects.append({"type": "buff_ring", "x": self.x, "y": self.y, "r": 3.2 * SCALE, "timer": 0.5, "max_t": 0.5, "col": YELLOW})
        self.spawn_particles(self.x, self.y, 34, YELLOW, 100, 320, 0.6)
# ================= gatling.py (ส่วนที่ 3 / 5) =================
    def update(self, dt, keys, mouse_pos, enemies, damage_texts):
        mx, my = mouse_pos
        self.anim_time += dt
        self.ep = min(self.max_ep, self.ep + 2.0 * dt)

        for attr in ("aa_cd", "s1_cd", "s2_cd", "s3_cd", "s4_cd", "invuln_timer",
                     "s1_timer", "laser_timer", "s4_timer"):
            v = getattr(self, attr)
            if v > 0:
                setattr(self, attr, max(0.0, v - dt))

        if self.s4_timer > 0:
            self.stun_timer = 0.0
            self.slow_timer = 0.0

        # คืนค่าเกราะศัตรูเมื่อหมดระยะลดเกราะ
        for e in enemies:
            st = getattr(e, "_shred_timer", 0.0)
            if st > 0:
                e._shred_timer = max(0.0, st - dt)
                if e._shred_timer <= 0:
                    e.phys_def = getattr(e, "_orig_phys_def", 0.0)
                    e.mag_def = getattr(e, "_orig_mag_def", 0.0)

        self.locked_target = self._find_nearest_enemy(enemies, self.aa_range)
        if self.s3_active_timer > 0:
            self.facing_angle = math.atan2(my - self.y, mx - self.x)
            self.s3_angle = self.facing_angle
            self.barrel_spin += 28.0 * dt
        elif self.aiming_skill == "S3":
            self.facing_angle = math.atan2(my - self.y, mx - self.x)
        elif self.locked_target:
            self.facing_angle = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
        else:
            self.facing_angle = math.atan2(my - self.y, mx - self.x)

        # เคลื่อนที่ (รวมโบนัสความเร็วจากสกิล 1 และสกิล 4)
        spd_mult = 1.0
        if self.s1_timer > 0:
            spd_mult += self.s1_spd_bonus
        if self.s4_timer > 0:
            spd_mult += 0.30
        if getattr(self, "slow_timer", 0) > 0 and self.s4_timer <= 0:
            spd_mult *= 0.5

        spd = self.base_speed * spd_mult
        dx = (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT])
        dy = (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (keys[pygame.K_w] or keys[pygame.K_UP])
        self._is_moving = (dx != 0 or dy != 0)
        if self._is_moving:
            length = math.hypot(dx, dy)
            self.x = max(self.radius, min(WIDTH - self.radius, self.x + (dx / length) * spd * dt))
            self.y = max(self.radius, min(HEIGHT - self.radius, self.y + (dy / length) * spd * dt))

        # อัปเดตกระสุนปืนกลแกตลิ่ง
        for b in self.bullets[:]:
            step = b["speed"] * dt
            b["x"] += math.cos(b["ang"]) * step
            b["y"] += math.sin(b["ang"]) * step
            b["dist"] += step

            hit = False
            for e in enemies:
                if math.hypot(e.x - b["x"], e.y - b["y"]) <= e.radius + 8:
                    self._deal_damage(e, b["dmg"], damage_texts, YELLOW if self.s4_timer > 0 else WHITE, self.s4_timer > 0, "physical")
                    self._gain_stack(1)
                    self.spawn_particles(b["x"], b["y"], 4, YELLOW, 40, 140, 0.2)
                    hit = True
                    break
            if hit or b["dist"] >= b["max_dist"]:
                self.bullets.remove(b)

        # อัปเดตสกิล 3: ยิงปืนกลรูปกรวย 45 องศา รัศมี 8 ทำดาเมจ 150 + Lv*20 ทุก 0.5 วิ + ลดเกราะ 20%
        if self.s3_active_timer > 0:
            self.s3_active_timer -= dt
            self.s3_tick_timer -= dt
            cone_r = 8.0 * SCALE
            half_arc = math.radians(45) / 2

            # ยิงกระสุนเอฟเฟกต์รัวๆ ในกรวย
            if random.random() < 0.85:
                ra = self.s3_angle + random.uniform(-half_arc, half_arc)
                mx_p = self.x + math.cos(self.s3_angle) * 24
                my_p = self.y + math.sin(self.s3_angle) * 24
                ex_p = self.x + math.cos(ra) * cone_r
                ey_p = self.y + math.sin(ra) * cone_r
                self.effects.append({"type": "cone_tracer", "x1": mx_p, "y1": my_p, "x2": ex_p, "y2": ey_p, "timer": 0.1, "max_t": 0.1})

            if self.s3_tick_timer <= 0:
                self.s3_tick_timer += 0.5
                dmg = (150.0 + self.lv * 20.0) * self.get_damage_multiplier()
                hit_any = False
                for e in enemies:
                    if math.hypot(e.x - self.x, e.y - self.y) <= cone_r + e.radius:
                        ang_e = math.atan2(e.y - self.y, e.x - self.x)
                        if abs(self._angle_diff(ang_e, self.s3_angle)) <= half_arc:
                            self._apply_armor_shred(e, 1.0)
                            self._deal_damage(e, dmg, damage_texts, ORANGE, True, "physical")
                            self.spawn_particles(e.x, e.y, 6, ORANGE, 60, 180)
                            hit_any = True
                if hit_any:
                    self._gain_stack(1)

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
# ================= gatling.py (ส่วนที่ 4 / 5) =================
    def _draw_gatling_gun(self, surface):
        ang = self.facing_angle
        cos_a, sin_a = math.cos(ang), math.sin(ang)
        perp = ang + math.pi / 2
        cp, sp = math.cos(perp), math.sin(perp)

        gx = self.x + cos_a * 14
        gy = self.y + sin_a * 14
        tip_x = gx + cos_a * 22
        tip_y = gy + sin_a * 22

        # ตัวเรือนปืนกลแกตลิ่ง
        pygame.draw.line(surface, (70, 75, 85), (self.x, self.y), (gx, gy), 10)
        # ลำกล้องหมุน 3 แฉก
        barrel_col = RED if self.laser_timer > 0 else (YELLOW if self.s4_timer > 0 else (150, 160, 175))
        for k in range(3):
            off = math.sin(self.barrel_spin + k * (math.pi * 2 / 3)) * 5
            bx1 = gx + cp * off
            by1 = gy + sp * off
            bx2 = tip_x + cp * off
            by2 = tip_y + sp * off
            pygame.draw.line(surface, barrel_col, (bx1, by1), (bx2, by2), 3)

    def _draw_effects(self, surface):
        for b in self.bullets:
            tx = b["x"] - math.cos(b["ang"]) * 16
            ty = b["y"] - math.sin(b["ang"]) * 16
            col = YELLOW if self.s4_timer > 0 else ORANGE
            pygame.draw.line(surface, col, (tx, ty), (b["x"], b["y"]), 4)
            pygame.draw.circle(surface, WHITE, (int(b["x"]), int(b["y"])), 3)

        for eff in self.effects:
            ratio = max(0.0, eff["timer"] / eff.get("max_t", 0.2))
            etype = eff["type"]

            if etype == "laser_beam":
                pygame.draw.line(surface, RED, (eff["x1"], eff["y1"]), (eff["x2"], eff["y2"]), max(4, int(14 * ratio)))
                pygame.draw.line(surface, YELLOW, (eff["x1"], eff["y1"]), (eff["x2"], eff["y2"]), max(2, int(7 * ratio)))
                pygame.draw.line(surface, WHITE, (eff["x1"], eff["y1"]), (eff["x2"], eff["y2"]), max(1, int(3 * ratio)))

            elif etype == "cone_tracer":
                pygame.draw.line(surface, ORANGE, (eff["x1"], eff["y1"]), (eff["x2"], eff["y2"]), 2)

            elif etype == "muzzle_flash":
                pygame.draw.circle(surface, YELLOW, (int(eff["x"]), int(eff["y"])), int(9 * ratio))

            elif etype == "buff_ring":
                cx, cy = int(eff["x"]), int(eff["y"])
                r = int(eff["r"] * (1.15 - 0.4 * ratio))
                pygame.draw.circle(surface, eff["col"], (cx, cy), r, max(2, int(8 * ratio)))

        for p in self.particles:
            ratio = max(0.0, p["timer"] / p["max_t"])
            pygame.draw.circle(surface, p["col"], (int(p["x"]), int(p["y"])), max(1, int(p["r"] * ratio)))
# ================= gatling.py (ส่วนที่ 5 / 5) =================
    def draw(self, surface, mouse_pos):
        mx, my = mouse_pos
        pygame.draw.circle(surface, (60, 65, 75), (int(self.x), int(self.y)), int(self.aa_range), 1)

        if self.locked_target is not None:
            pygame.draw.circle(surface, RED if self.laser_timer > 0 else YELLOW,
                               (int(self.locked_target.x), int(self.locked_target.y)),
                               self.locked_target.radius + 5, 1)

        # เส้นเล็งกรวย S3 หรือพื้นที่กรวยกำลังยิง S3
        cone_r = 8.0 * SCALE
        ha = math.radians(45) / 2
        if self.aiming_skill == "S3":
            ang = math.atan2(my - self.y, mx - self.x)
            p1 = (self.x + math.cos(ang - ha) * cone_r, self.y + math.sin(ang - ha) * cone_r)
            p2 = (self.x + math.cos(ang + ha) * cone_r, self.y + math.sin(ang + ha) * cone_r)
            pygame.draw.line(surface, ORANGE, (self.x, self.y), p1, 3)
            pygame.draw.line(surface, ORANGE, (self.x, self.y), p2, 3)
            rect = pygame.Rect(int(self.x - cone_r), int(self.y - cone_r), int(cone_r * 2), int(cone_r * 2))
            pygame.draw.arc(surface, ORANGE, rect, -ang - ha, -ang + ha, 3)
        elif self.s3_active_timer > 0:
            p1 = (self.x + math.cos(self.s3_angle - ha) * cone_r, self.y + math.sin(self.s3_angle - ha) * cone_r)
            p2 = (self.x + math.cos(self.s3_angle + ha) * cone_r, self.y + math.sin(self.s3_angle + ha) * cone_r)
            pygame.draw.line(surface, YELLOW, (self.x, self.y), p1, 3)
            pygame.draw.line(surface, YELLOW, (self.x, self.y), p2, 3)
            rect = pygame.Rect(int(self.x - cone_r), int(self.y - cone_r), int(cone_r * 2), int(cone_r * 2))
            pygame.draw.arc(surface, RED, rect, -self.s3_angle - ha, -self.s3_angle + ha, 3)

        self._draw_effects(surface)

        # ออร่าสกิล 4 (บัฟเต็มรูปแบบ) และสกิล 1
        if self.s4_timer > 0:
            spin = self.anim_time * 8.0
            rect = pygame.Rect(int(self.x - 30), int(self.y - 30), 60, 60)
            pygame.draw.arc(surface, YELLOW, rect, spin, spin + 2.4, 4)
            pygame.draw.arc(surface, RED, rect, spin + math.pi, spin + math.pi + 2.4, 4)
        elif self.s1_timer > 0:
            pygame.draw.circle(surface, CYAN, (int(self.x), int(self.y)), self.radius + 6, 2)

        atk_prog = 0.5 if (self.aa_cd > 0.1 or self.s3_active_timer > 0) else 0.0
        pose = "ult" if self.s4_timer > 0 else None
        draw_chibi_hero_model(
            surface, self, "GATLING", self.facing_angle,
            is_moving=getattr(self, "_is_moving", False),
            attack_prog=atk_prog, skill_pose=pose
        )

        # แสดงจำนวน Stack บนหัว (0/50)
        st_col = YELLOW if self.stacks >= 200 else CYAN
        st_txt = font_sm.render(f"STACK {self.stacks}/200" + (" [ULT READY!]" if self.stacks >= 50 else ""), True, st_col)
        surface.blit(st_txt, (self.x - st_txt.get_width() // 2, self.y - self.radius - 24))
