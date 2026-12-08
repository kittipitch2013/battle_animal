# ================= drake.py (ส่วนที่ 1 / 5) =================
import pygame
import math
import random
from settings import *
from hero_model_system import draw_chibi_hero_model


class Drake:
    def __init__(self, x, y, dmg_bonus=0.0, hp_bonus=0.0):
        self.x = x
        self.y = y
        self.radius = 22
        self.lv = 1
        self.base_dmg_bonus = dmg_bonus

        self.max_hp = 1600.0 * (1.0 + hp_bonus)
        self.hp = self.max_hp
        self.max_ep = 300.0
        self.ep = self.max_ep
        self.base_speed = 195
        self.invuln_timer = 0.0

        self.aa_range = 2.2 * SCALE
        self.aa_arc = math.radians(110)
        self.aa_cd = 0.0
        self.aa_base_interval = 1.0
        self.locked_target = None

        # [Passive] เกจสีแดงสูงสุด 20 แต้ม -> ไม่โดนตี 3 วิ ฟื้นฟู 1% Max HP ต่อแต้ม
        self.red_gauge = 0
        self.max_red_gauge = 20
        self.out_of_combat_timer = 0.0

        # ระบบโล่และสถานะป้องกัน
        self.shield = 0.0
        self.max_shield = 0.0
        self.iron_body_timer = 0.0
        self.immortal_timer = 0.0

        # คูลดาวน์สกิล Z, X, C, V
        self.s1_cd = 0.0
        self.s2_cd = 0.0
        self.s3_cd = 0.0
        self.s4_cd = 0.0
        self.aiming_skill = None
        self.s4_aiming = False

        # สกิล 1 (Z): ชาร์จดูด 1.5 วิ + ระเบิด 3 วง
        self.s1_charging_timer = 0.0

        # สกิล 2 (X): Ice Wall 4x2 ช่อง (HP 6000) + Ice Wall Stack ถาวรสูงสุด 10
        self.ice_wall = None
        self.ice_wall_stacks = 0

        # สกิล 3 (C): พุ่งทะลวง 0.5 วิ + ยกลอย
        self.s3_dash_timer = 0.0
        self.s3_dash_vx = 0.0
        self.s3_dash_vy = 0.0
        self.s3_hit_ids = set()

        # สกิล 4 (V): อัลติเมททุบพื้น 1-3 ครั้ง (หน่วง 1.0 วิ/ครั้ง)
        self.s4_slams_left = 0
        self.s4_slam_index = 0
        self.s4_slam_timer = 0.0

        # แอนิเมชันและเอฟเฟกต์
        self.anim_time = 0.0
        self.facing_angle = 0.0
        self.slash_anim = 0.0
        self.effects = []
        self.particles = []

    def get_damage_multiplier(self):
        return 1.0 + self.base_dmg_bonus

    def get_phys_bonus(self):
        return getattr(self, "phys_atk_bonus", 0.0) + getattr(self, "total_flat_atk", 0.0)

    def has_iron_body(self):
        return (self.iron_body_timer > 0 or self.immortal_timer > 0 or
                self.s1_charging_timer > 0 or self.s3_dash_timer > 0 or self.s4_slams_left > 0)

    def apply_stun(self, duration):
        if not self.has_iron_body():
            self.stun_timer = max(getattr(self, "stun_timer", 0.0), duration)

    def apply_slow(self, duration):
        if not self.has_iron_body():
            self.slow_timer = max(getattr(self, "slow_timer", 0.0), duration)

    def spawn_particles(self, x, y, count=12, col=RED, spd_min=60, spd_max=220, life=0.45):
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

    def _apply_enemy_knockup(self, e, dur):
        e.knockup_timer = dur
        e.knockup_max = dur
        e.freeze_timer = max(getattr(e, "freeze_timer", 0.0), dur)
# ================= drake.py (ส่วนที่ 2 / 5) =================
    def take_damage(self, amount, dmg_type="physical"):
        if self.invuln_timer > 0:
            return
        # เก็บเกจสีแดงสูงสุด 20 แต้ม และรีเซ็ตเวลารอ 3 วิ
        self.red_gauge = min(self.max_red_gauge, self.red_gauge + 1)
        self.out_of_combat_timer = 0.0

        # อมตะระหว่างร่ายสกิลอัลติเมท (V)
        if self.immortal_timer > 0 or self.s4_slams_left > 0:
            self.invuln_timer = 0.2
            self.spawn_particles(self.x, self.y, 6, YELLOW, 50, 140)
            return

        # [1] True Damage -> ทะลุเกราะและทะลุโล่ เข้า HP เต็มๆ ทันที
        if dmg_type == "true":
            self._last_dmg_is_true = True  # แจ้ง main.py ไม่ให้โล่สีขาวดึงเลือดคืน
            self.hp = max(0.0, self.hp - amount)
            self.invuln_timer = 0.35
            return

        self._last_dmg_is_true = False

        # [2] คำนวณเกราะ (100 เกราะ = ลดดาเมจ 1% สูงสุด 90%)
        armor = getattr(self, "mag_def", 0.0) if dmg_type == "magic" else getattr(self, "phys_def", 0.0)
        reduction = min(0.90, max(0.0, (armor / 100.0) * 0.01))
        final_dmg = amount * (1.0 - reduction)

        # [3] ดูดซับดาเมจที่เหลือด้วยโล่ก่อนเข้า HP
        if self.shield > 0:
            absorbed = min(self.shield, final_dmg)
            self.shield -= absorbed
            final_dmg -= absorbed
            self.spawn_particles(self.x, self.y, 6, CYAN, 50, 140)
            if final_dmg <= 0:
                self.invuln_timer = 0.25
                return

        self.hp = max(0.0, self.hp - final_dmg)
        self.invuln_timer = 0.35
    def add_shield(self, amount):
        self.shield += amount
        self.max_shield = max(self.max_shield, self.shield)

    def basic_attack(self, damage_texts, enemies):
        # ล็อกโจมตีปกติระหว่างร่ายสกิล 1, 3, 4
        if self.aa_cd > 0 or self.s1_charging_timer > 0 or self.s3_dash_timer > 0 or self.s4_slams_left > 0:
            return
        target = self._find_nearest_enemy(enemies, self.aa_range)
        if not target:
            return

        self.aa_cd = self.aa_base_interval
        self.slash_anim = 0.22
        ang = math.atan2(target.y - self.y, target.x - self.x)
        self.facing_angle = ang

        dmg = (140.0 + self.lv * 40.0 + self.get_phys_bonus() * 0.8) * self.get_damage_multiplier()
        for e in enemies:
            if math.hypot(e.x - self.x, e.y - self.y) <= self.aa_range + e.radius:
                if abs(self._angle_diff(math.atan2(e.y - self.y, e.x - self.x), ang)) <= self.aa_arc / 2:
                    e.take_damage(dmg, damage_texts, WHITE, False, "physical")
                    self.spawn_particles(e.x, e.y, 6, ORANGE)

        self.effects.append({
            "type": "front_slash", "x": self.x, "y": self.y,
            "ang": ang, "r": self.aa_range, "arc": self.aa_arc, "timer": 0.22, "max_t": 0.22
        })

    # สกิล 1 (Z): ปักหลักชาร์จดูด 1.5 วิ (โล่ + Iron Body + เดินไม่ได้) ก่อนระเบิด 3 วง + Stun 1.5 วิ + รีเซ็ต CD สกิล C
    def cast_skill_1(self, *args, **kwargs):
        if self.s1_cd > 0 or self.ep < 25 or self.s4_slams_left > 0 or self.s1_charging_timer > 0:
            return
        self.ep -= 25
        self.s1_cd = 10.0
        self.s1_charging_timer = 1.5
        self.iron_body_timer = 1.6
        self.add_shield(450.0 + self.max_hp * 0.10)
        self.spawn_particles(self.x, self.y, 18, ORANGE, 60, 200)

    def _finish_skill_1_explosion(self, enemies, damage_texts):
        r_inner = 1.0 * SCALE
        r_mid = 3.5 * SCALE
        r_outer = 5.0 * SCALE
        mult = self.get_damage_multiplier()
        p_bonus = self.get_phys_bonus()

        hit_any = False
        for e in enemies:
            dist = max(0.0, math.hypot(e.x - self.x, e.y - self.y) - e.radius)
            if dist <= r_outer:
                hit_any = True
                if dist <= r_inner:
                    dmg = (500.0 + self.lv * 100.0 + p_bonus * 1.1) * mult
                    col = RED
                elif dist <= r_mid:
                    dmg = (350.0 + self.lv * 80.0 + p_bonus * 0.9) * mult
                    col = ORANGE
                else:
                    dmg = (200.0 + self.lv * 50.0 + p_bonus * 0.7) * mult
                    col = YELLOW
                e.take_damage(dmg, damage_texts, col, True, "physical")
                e.apply_stun(1.5)
                self.spawn_particles(e.x, e.y, 10, col)

        if hit_any:
            self.s3_cd = 0.0

        self.effects.append({
            "type": "aura_pulse", "x": self.x, "y": self.y,
            "r": r_outer, "timer": 0.45, "max_t": 0.45, "col": ORANGE
        })
        self.spawn_particles(self.x, self.y, 35, ORANGE, 100, 320, 0.55)
# ================= drake.py (ส่วนที่ 3 / 5) =================
    # สกิล 2 (X): สร้าง Ice Wall ขนาด 4x2 ช่อง (HP 6000) ขวางศัตรู & บังกระสุน + พังระเบิด True Dmg 1500 รัศมี 5
    def cast_skill_2(self, target_pos=None, enemies=None, damage_texts=None):
        if self.s2_cd > 0 or self.ep < 30 or self.s4_slams_left > 0:
            return
        self.ep -= 30
        self.s2_cd = 11.0

        if target_pos is not None:
            tx, ty = target_pos
            ang = math.atan2(ty - self.y, tx - self.x)
            dist = min(4.5 * SCALE, math.hypot(tx - self.x, ty - self.y))
            wx = self.x + math.cos(ang) * dist
            wy = self.y + math.sin(ang) * dist
        else:
            ang = self.facing_angle
            wx = self.x + math.cos(ang) * (2.5 * SCALE)
            wy = self.y + math.sin(ang) * (2.5 * SCALE)

        # ตั้งฉากกับทิศที่เล็ง (กว้าง 4 ช่อง = 160px, หนา 2 ช่อง = 80px)
        self.ice_wall = {
            "x": wx, "y": wy,
            "angle": ang,
            "w": 4.0 * SCALE,
            "h": 2.0 * SCALE,
            "hp": 6000.0,
            "max_hp": 6000.0,
            "hit_cd": 0.0
        }
        self.effects.append({
            "type": "aura_pulse", "x": wx, "y": wy,
            "r": 2.2 * SCALE, "timer": 0.35, "max_t": 0.35, "col": CYAN
        })
        self.spawn_particles(wx, wy, 24, CYAN, 70, 220)

    def _trigger_ice_wall_explosion(self, wall, enemies, damage_texts):
        boom_r = 5.0 * SCALE
        dmg = 1500.0  # True Damage คงที่ 1,500
        hit_any = False
        for e in enemies:
            if math.hypot(e.x - wall["x"], e.y - wall["y"]) <= boom_r + e.radius:
                hit_any = True
                e.take_damage(dmg, damage_texts, CYAN, True, "true")
                self.spawn_particles(e.x, e.y, 12, CYAN)
        if hit_any:
            self.s3_cd = 0.0
        self.effects.append({
            "type": "wall_boom", "x": wall["x"], "y": wall["y"],
            "r": boom_r, "timer": 0.5, "max_t": 0.5, "col": CYAN
        })
        self.spawn_particles(wall["x"], wall["y"], 40, CYAN, 110, 340, 0.6)

    # สกิล 3 (C): พุ่ง 0.5 วิ ระยะ 4 + (Stack * 0.2) + โล่ + Iron Body + ยกลอย (ใช้ระหว่างร่ายอัลติได้!)
    def cast_skill_3(self, target_pos=None, enemies=None, damage_texts=None):
        if self.s3_cd > 0 or self.ep < 25 or self.s1_charging_timer > 0:
            return
        self.ep -= 25
        self.s3_cd = 9.0

        if target_pos is not None:
            tx, ty = target_pos
            ang = math.atan2(ty - self.y, tx - self.x)
        else:
            ang = self.facing_angle

        self.facing_angle = ang
        dash_tiles = 4.0 + (self.ice_wall_stacks * 0.2)
        dist_px = dash_tiles * SCALE
        self.s3_dash_timer = 0.5
        self.s3_dash_vx = math.cos(ang) * (dist_px / 0.5)
        self.s3_dash_vy = math.sin(ang) * (dist_px / 0.5)
        self.s3_hit_ids.clear()

        self.iron_body_timer = max(self.iron_body_timer, 0.6)
        self.add_shield(500.0 + self.lv * 100.0 + self.max_hp * 0.10)
        self.spawn_particles(self.x, self.y, 16, CYAN, 80, 240)

    # สกิล 4 (V): อัลติเมททุบพื้น 1-3 ครั้งตาม Stack (หน่วง 1.0 วิ/ครั้ง) + อมตะ + Iron Body
    def cast_skill_4(self, *args, **kwargs):
        if self.s4_cd > 0 or self.ep < 50 or self.s4_slams_left > 0:
            return
        self.ep -= 50
        self.s4_cd = 35.0
        self.s1_charging_timer = 0.0

        # คำนวณจำนวนครั้งทุบพื้นตาม Ice Wall Stack (0-4: 1 ครั้ง, 5-9: 2 ครั้ง, 10: 3 ครั้ง)
        if self.ice_wall_stacks >= 10:
            total_slams = 3
        elif self.ice_wall_stacks >= 5:
            total_slams = 2
        else:
            total_slams = 1

        self.ice_wall_stacks = 0
        self.s4_slams_left = total_slams
        self.s4_slam_index = 0
        self.s4_slam_timer = 0.0
        self.immortal_timer = total_slams * 1.0 + 0.3
        self.iron_body_timer = self.immortal_timer
# ================= drake.py (ส่วนที่ 4 / 5) =================
    def _is_point_in_ice_wall(self, px, py, pad=0.0):
        w = self.ice_wall
        if w is None:
            return False
        dx = px - w["x"]
        dy = py - w["y"]
        cos_a = math.cos(-w["angle"])
        sin_a = math.sin(-w["angle"])
        # แปลงพิกัดเข้าแกนกำแพง (แกน X ท้องถิ่น = ความหนา 2 ช่อง, แกน Y ท้องถิ่น = ความกว้าง 4 ช่อง)
        lx = dx * cos_a - dy * sin_a
        ly = dx * sin_a + dy * cos_a
        return abs(lx) <= (w["h"] * 0.5 + pad) and abs(ly) <= (w["w"] * 0.5 + pad)

    def _update_ice_wall(self, dt, enemies, damage_texts):
        w = self.ice_wall
        if w is None:
            return
        if w["hit_cd"] > 0:
            w["hit_cd"] -= dt

        cos_a = math.cos(-w["angle"])
        sin_a = math.sin(-w["angle"])
        half_thick = w["h"] * 0.5
        half_wide = w["w"] * 0.5

        for e in enemies:
            # 1. กันไม่ให้ศัตรูเดินทะลุ Ice Wall + ตีกำแพงเมื่อประชิด
            dx = e.x - w["x"]
            dy = e.y - w["y"]
            lx = dx * cos_a - dy * sin_a
            ly = dx * sin_a + dy * cos_a
            lim_x = half_thick + e.radius
            lim_y = half_wide + e.radius

            if abs(lx) < lim_x and abs(ly) < lim_y:
                pen_x = lim_x - abs(lx)
                pen_y = lim_y - abs(ly)
                if pen_x < pen_y:
                    lx = lim_x if lx >= 0 else -lim_x
                else:
                    ly = lim_y if ly >= 0 else -lim_y
                inv_c = math.cos(w["angle"])
                inv_s = math.sin(w["angle"])
                e.x = w["x"] + (lx * inv_c - ly * inv_s)
                e.y = w["y"] + (lx * inv_s + ly * inv_c)

                if w["hit_cd"] <= 0:
                    w["hit_cd"] = 0.45
                    w["hp"] -= getattr(e, "damage", 100.0)
                    self.ice_wall_stacks = min(10, self.ice_wall_stacks + 1)
                    self.spawn_particles(w["x"], w["y"], 5, CYAN, 40, 130, 0.3)

            # 2. ดักกระสุนโจมตีระยะไกลของศัตรูที่พุ่งชนกำแพง
            for b in getattr(e, "bullets", [])[:]:
                if self._is_point_in_ice_wall(b.x, b.y, getattr(b, "radius", 6)):
                    w["hp"] -= getattr(b, "damage", 100.0)
                    self.ice_wall_stacks = min(10, self.ice_wall_stacks + 1)
                    self.spawn_particles(b.x, b.y, 6, CYAN, 50, 150, 0.3)
                    b.life = 0

        if w["hp"] <= 0:
            self._trigger_ice_wall_explosion(w, enemies, damage_texts)
            self.ice_wall = None

    def update(self, dt, keys, mouse_pos, enemies, damage_texts):
        mx, my = mouse_pos
        self.anim_time += dt
        self.ep = min(self.max_ep, self.ep + 2.5 * dt)

        for attr in ("aa_cd", "s1_cd", "s2_cd", "s3_cd", "s4_cd", "invuln_timer",
                     "slash_anim", "iron_body_timer", "immortal_timer"):
            v = getattr(self, attr)
            if v > 0:
                setattr(self, attr, max(0.0, v - dt))

        if self.has_iron_body():
            self.stun_timer = 0.0
            self.slow_timer = 0.0

        if self.shield <= 0:
            self.max_shield = 0.0

        # [Passive] ไม่โดนโจมตีครบ 3 วินาที -> สลายเกจสีแดงเพื่อฟื้นฟู 1% Max HP ต่อแต้ม (สูงสุด 20%)
        if self.red_gauge > 0:
            self.out_of_combat_timer += dt
            if self.out_of_combat_timer >= 3.0:
                heal_pct = self.red_gauge * 0.01
                heal_amt = self.max_hp * heal_pct
                self.red_gauge = 0
                self.out_of_combat_timer = 0.0
                if self.hp < self.max_hp:
                    self.hp = min(self.max_hp, self.hp + heal_amt)
                    damage_texts.append(DamageText(self.x, self.y - 26, heal_amt, GREEN))
                self.effects.append({"type": "aura_pulse", "x": self.x, "y": self.y, "r": 2.2 * SCALE, "timer": 0.4, "max_t": 0.4, "col": GREEN})
                self.spawn_particles(self.x, self.y, 20, GREEN, 60, 180, 0.45)

        # สกิล 1 (Z): ชาร์จดูดศัตรูรัศมี 3.5 ช่องเข้าศูนย์กลาง 1.5 วิ
        if self.s1_charging_timer > 0:
            self.s1_charging_timer -= dt
            pull_r = 3.5 * SCALE
            for e in enemies:
                dx = self.x - e.x
                dy = self.y - e.y
                dist = math.hypot(dx, dy)
                if 15.0 < dist <= pull_r + e.radius:
                    e.x += (dx / dist) * 165.0 * dt
                    e.y += (dy / dist) * 165.0 * dt
            if self.s1_charging_timer <= 0:
                self._finish_skill_1_explosion(enemies, damage_texts)

        # สกิล 3 (C): พุ่งทะลวง 0.5 วิ + ยกลอย + ดาเมจกายภาพ 400 + Lv*90
        if self.s3_dash_timer > 0:
            self.s3_dash_timer -= dt
            self.x = max(self.radius, min(WIDTH - self.radius, self.x + self.s3_dash_vx * dt))
            self.y = max(self.radius, min(HEIGHT - self.radius, self.y + self.s3_dash_vy * dt))
            dmg_s3 = (400.0 + self.lv * 90.0 + self.get_phys_bonus() * 1.0) * self.get_damage_multiplier()
            for e in enemies:
                if id(e) not in self.s3_hit_ids and math.hypot(e.x - self.x, e.y - self.y) <= self.radius + e.radius + 14:
                    self.s3_hit_ids.add(id(e))
                    e.take_damage(dmg_s3, damage_texts, CYAN, True, "physical")
                    self._apply_enemy_knockup(e, 0.75)
                    self.spawn_particles(e.x, e.y, 12, CYAN)

        # สกิล 4 (V): ทุบพื้น 1-3 ครั้ง (หน่วง 1.0 วิ/ครั้ง) -> ครั้ง 1 Stun 1วิ | ครั้ง 2 Stun 1วิ | ครั้ง 3 ยกลอย 0.75วิ
        if self.s4_slams_left > 0:
            self.s4_slam_timer -= dt
            if self.s4_slam_timer <= 0:
                self.s4_slam_timer = 1.0
                self.s4_slams_left -= 1
                self.s4_slam_index += 1
                slam_r = 4.2 * SCALE
                dmg_s4 = (300.0 + self.lv * 50.0 + self.get_phys_bonus() * 0.3) * self.get_damage_multiplier()
                for e in enemies:
                    if math.hypot(e.x - self.x, e.y - self.y) <= slam_r + e.radius:
                        e.take_damage(dmg_s4, damage_texts, YELLOW, True, "physical")
                        if self.s4_slam_index in (1, 2):
                            e.apply_stun(1.0)
                        else:
                            self._apply_enemy_knockup(e, 0.75)
                self.effects.append({"type": "wall_boom", "x": self.x, "y": self.y, "r": slam_r, "timer": 0.45, "max_t": 0.45, "col": YELLOW})
                self.spawn_particles(self.x, self.y, 32, YELLOW, 100, 320, 0.5)

        self._update_ice_wall(dt, enemies, damage_texts)

        self.locked_target = self._find_nearest_enemy(enemies, self.aa_range)
        if self.s3_dash_timer <= 0:
            if self.locked_target:
                self.facing_angle = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
            else:
                self.facing_angle = math.atan2(my - self.y, mx - self.x)

        # เดินไม่ได้ระหว่างชาร์จสกิล 1, พุ่งสกิล 3, หรือร่ายอัลติเมทสกิล 4
        self._is_moving = False
        if self.s1_charging_timer <= 0 and self.s3_dash_timer <= 0 and self.s4_slams_left <= 0:
            spd = self.base_speed * (0.5 if (getattr(self, "slow_timer", 0) > 0 and not self.has_iron_body()) else 1.0)
            dx = (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT])
            dy = (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (keys[pygame.K_w] or keys[pygame.K_UP])
            self._is_moving = (dx != 0 or dy != 0)
            if self._is_moving:
                length = math.hypot(dx, dy)
                self.x = max(self.radius, min(WIDTH - self.radius, self.x + (dx / length) * spd * dt))
                self.y = max(self.radius, min(HEIGHT - self.radius, self.y + (dy / length) * spd * dt))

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
# ================= drake.py (ส่วนที่ 5 / 5) =================
    def _draw_ice_wall(self, surface):
        w = self.ice_wall
        if w is None:
            return
        wx, wy = int(w["x"]), int(w["y"])
        ang = w["angle"]
        hw, hh = w["h"] * 0.5, w["w"] * 0.5  # หนา 2 ช่อง x กว้าง 4 ช่อง
        cos_a, sin_a = math.cos(ang), math.sin(ang)

        corners = []
        for lx, ly in [(-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)]:
            px = wx + (lx * cos_a - ly * sin_a)
            py = wy + (lx * sin_a + ly * cos_a)
            corners.append((px, py))

        pygame.draw.polygon(surface, (85, 195, 245), corners)
        pygame.draw.polygon(surface, WHITE, corners, 3)

        # แถบเลือด Ice Wall (6,000 HP)
        hr = max(0.0, w["hp"] / max(1.0, w["max_hp"]))
        pygame.draw.rect(surface, BLACK, (wx - 34, wy - 48, 68, 7))
        pygame.draw.rect(surface, CYAN, (wx - 34, wy - 48, 68 * hr, 7))
        hp_txt = font_sm.render(f"{int(w['hp'])}", True, WHITE)
        surface.blit(hp_txt, (wx - hp_txt.get_width() // 2, wy - 64))

    def _draw_effects(self, surface):
        for eff in self.effects:
            ratio = max(0.0, eff["timer"] / eff.get("max_t", 0.3))
            etype = eff["type"]

            if etype == "front_slash":
                cx, cy = int(eff["x"]), int(eff["y"])
                r = int(eff["r"])
                rect = pygame.Rect(cx - r, cy - r, r * 2, r * 2)
                sa = -eff["ang"] - eff["arc"] / 2
                ea = -eff["ang"] + eff["arc"] / 2
                pygame.draw.arc(surface, ORANGE, rect, sa, ea, max(3, int(11 * ratio)))
                pygame.draw.arc(surface, WHITE, rect, sa + 0.15, ea - 0.15, max(1, int(4 * ratio)))

            elif etype in ("aura_pulse", "wall_boom"):
                cx, cy = int(eff["x"]), int(eff["y"])
                max_r = int(eff["r"])
                cur_r = int(max_r * (1.15 - 0.4 * ratio))
                col = eff.get("col", PURPLE)
                pygame.draw.circle(surface, col, (cx, cy), cur_r, max(2, int(10 * ratio)))
                pygame.draw.circle(surface, WHITE, (cx, cy), int(cur_r * 0.72), max(1, int(5 * ratio)))

        for p in self.particles:
            ratio = max(0.0, p["timer"] / p["max_t"])
            pygame.draw.circle(surface, p["col"], (int(p["x"]), int(p["y"])), max(1, int(p["r"] * ratio)))

    def draw(self, surface, mouse_pos):
        pygame.draw.circle(surface, (60, 50, 55), (int(self.x), int(self.y)), int(self.aa_range), 1)

        if self.locked_target is not None:
            pygame.draw.circle(surface, ORANGE, (int(self.locked_target.x), int(self.locked_target.y)),
                               self.locked_target.radius + 5, 1)

        # วงดูดชาร์จสกิล 1 (3 วง: 1 / 3.5 / 5 ช่อง)
        if self.s1_charging_timer > 0:
            ix, iy = int(self.x), int(self.y)
            pygame.draw.circle(surface, YELLOW, (ix, iy), int(5.0 * SCALE), 1)
            pygame.draw.circle(surface, ORANGE, (ix, iy), int(3.5 * SCALE), 3)
            pygame.draw.circle(surface, RED, (ix, iy), int(1.0 * SCALE), 2)

        self._draw_effects(surface)
        self._draw_ice_wall(surface)

        # ออร่าสถานะอมตะ / Iron Body
        if self.immortal_timer > 0 or self.s4_slams_left > 0:
            spin = self.anim_time * 7.0
            rect = pygame.Rect(int(self.x - 32), int(self.y - 32), 64, 64)
            pygame.draw.arc(surface, YELLOW, rect, spin, spin + 2.4, 4)
            pygame.draw.arc(surface, WHITE, rect, spin + math.pi, spin + math.pi + 2.4, 4)
            im_txt = font_sm.render("IMMORTAL & IRON BODY", True, YELLOW)
            surface.blit(im_txt, (self.x - im_txt.get_width() // 2, self.y - 56))
        elif self.has_iron_body():
            pygame.draw.circle(surface, CYAN, (int(self.x), int(self.y)), self.radius + 7, 3)

        atk_prog = 1.0 - (self.slash_anim / 0.22) if self.slash_anim > 0 else 0.0
        pose = (
            "ult" if self.s4_slams_left > 0 else
            "dash" if self.s3_dash_timer > 0 else None
        )

        # คำนวณความสูงเอฟเฟกต์การกระโดดขึ้นฟ้า (สกิล C พุ่งโค้ง และ สกิล V กระโดดทุบพื้น)
        jump_z = 0.0
        orig_y = self.y
        if self.s3_dash_timer > 0:
            j_prog = 1.0 - (self.s3_dash_timer / 0.5)
            jump_z = math.sin(j_prog * math.pi) * 52.0
        elif self.s4_slams_left > 0 and self.s4_slam_timer > 0:
            j_prog = 1.0 - (self.s4_slam_timer / 1.0)
            jump_z = math.sin(j_prog * math.pi) * 65.0

        if jump_z > 1.0:
            # วาดเงาและวงคลื่นลมบนพื้นด้านล่างขณะที่ตัวลอยอยู่กลางอากาศ
            pygame.draw.ellipse(surface, (15, 20, 30), (int(self.x - 18), int(orig_y + 12), 36, 12))
            ring_col = YELLOW if self.s4_slams_left > 0 else CYAN
            pygame.draw.ellipse(surface, ring_col, (int(self.x - 24), int(orig_y + 10), 48, 16), 2)
            self.y = orig_y - jump_z

        draw_chibi_hero_model(
            surface, self, "DRAKE", self.facing_angle,
            is_moving=getattr(self, "_is_moving", False),
            attack_prog=atk_prog, skill_pose=pose
        )
        self.y = orig_y

        # แถบโล่สีฟ้าบนหัว
        if self.shield > 0 and self.max_shield > 0:
            bw = 48
            sr = max(0.0, min(1.0, self.shield / self.max_shield))
            pygame.draw.rect(surface, BLACK, (self.x - bw // 2, self.y - self.radius - 14, bw, 5))
            pygame.draw.rect(surface, CYAN, (self.x - bw // 2, self.y - self.radius - 14, bw * sr, 5))

        # แสดงเกจสีแดง (0-20) และ Ice Wall Stack (0-10)
        info_parts = []
        if self.red_gauge > 0:
            wait_s = max(0.0, 3.0 - self.out_of_combat_timer)
            info_parts.append(f"RAGE:{self.red_gauge}/20 ({wait_s:.1f}s)")
        if self.ice_wall_stacks > 0:
            info_parts.append(f"ICE:{self.ice_wall_stacks}/10")
        if info_parts:
            st_txt = font_sm.render(" | ".join(info_parts), True, CYAN if self.ice_wall_stacks > 0 else RED)
            surface.blit(st_txt, (self.x - st_txt.get_width() // 2, self.y + self.radius + 6))
