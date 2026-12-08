# ================= gaja.py (ส่วนที่ 1 / 5) =================
import pygame
import math
import random
from settings import *
from hero_model_system import draw_chibi_hero_model


class Gaja:
    def __init__(self, x, y, dmg_bonus=0.0, hp_bonus=0.0):
        self.x = x
        self.y = y
        self.radius = 20
        self.lv = 1
        self.base_dmg_bonus = dmg_bonus

        # HP เริ่มต้น 1,500 + สกิลติดตัวเพิ่มเลือดสูงสุด 20%
        base_hp = 1500.0 * (1.0 + hp_bonus)
        self.max_hp = base_hp * 1.20
        self.hp = self.max_hp
        self.max_ep = 300.0
        self.ep = self.max_ep
        self.base_speed = 200
        self.invuln_timer = 0.0

        # โจมตีปกติเล็งอัตโนมัติ
        self.aa_cd = 0.0
        self.aa_base_interval = 1.0
        self.locked_target = None

        # ระบบ 2 ร่าง (ร่างปกติ vs ร่างแปลงร่างขี่ช้าง 30 วิ + โล่ 50% Max HP)
        self.elephant_form = False
        self.elephant_timer = 0.0
        self.shield = 0.0
        self.max_shield = 0.0

        # คูลดาวน์หลัก (ซิงก์อัตโนมัติตามร่างปัจจุบันเพื่อให้ UI อ่านค่าได้ตรง)
        self.s1_cd = 0.0
        self.s2_cd = 0.0
        self.s3_cd = 0.0
        self.s4_cd = 0.0

        # คูลดาวน์แยกอิสระของแต่ละร่าง
        self.human_s1_cd = 0.0
        self.human_s2_cd = 0.0
        self.human_s3_cd = 0.0
        self.ele_s1_cd = 0.0
        self.ele_s2_cd = 0.0
        self.ele_s3_cd = 0.0

        # ระบบเล็งสกิลเอง
        self.aiming_skill = None
        self.s4_aiming = False

        # สถานะสกิลร่างปกติ (นักรบ)
        self.s1_charging = False
        self.s1_charge_time = 0.0
        self.s1_empowered_timer = 0.0

        self.dash_timer = 0.0
        self.dash_vx = 0.0
        self.dash_vy = 0.0
        self.dash_hit_ids = set()

        self.chain_proj = None
        self.chain_bombs = []

        # สถานะสกิลร่างขี่ช้าง
        self.dive_timer = 0.0
        self.dive_vx = 0.0
        self.dive_vy = 0.0
        self.dive_tick_timer = 0.0

        self.iron_body_timer = 0.0
        self.ele_combo_step = 0
        self.ele_combo_timer = 0.0
        self.ele_combo_angle = 0.0

        self.ele_leap_proj = None

        # ตัวแปรแอนิเมชันและเอฟเฟกต์
        self.anim_time = 0.0
        self.facing_angle = 0.0
        self.attack_anim = 0.0
        self.trunk_swing_anim = 0.0
        self.effects = []
        self.particles = []

    def get_damage_multiplier(self):
        return 1.0 + self.base_dmg_bonus

    def get_aa_range(self):
        return (4.5 if self.elephant_form else 2.0) * SCALE

    def apply_stun(self, duration):
        if self.iron_body_timer <= 0:
            self.stun_timer = max(getattr(self, "stun_timer", 0.0), duration)

    def apply_slow(self, duration):
        if self.iron_body_timer <= 0:
            self.slow_timer = max(getattr(self, "slow_timer", 0.0), duration)

    def take_damage(self, amount):
        if self.invuln_timer > 0:
            return
        if self.shield > 0:
            absorbed = min(self.shield, amount)
            self.shield -= absorbed
            amount -= absorbed
            self.spawn_particles(self.x, self.y, 8, CYAN, 50, 150)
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

    def _sync_cooldowns(self):
        if self.elephant_form:
            self.s1_cd = self.ele_s1_cd
            self.s2_cd = self.ele_s2_cd
            self.s3_cd = self.ele_s3_cd
        else:
            self.s1_cd = self.human_s1_cd
            self.s2_cd = self.human_s2_cd
            self.s3_cd = self.human_s3_cd

    def _apply_weaken(self, enemy, pct, duration):
        enemy.weaken_pct = max(getattr(enemy, "weaken_pct", 0.0), pct)
        enemy.weaken_timer = max(getattr(enemy, "weaken_timer", 0.0), duration)
        if not getattr(enemy, "_gaja_weaken_hooked", False):
            enemy._gaja_weaken_hooked = True
            orig_update = enemy.update

            def wrapped_update(dt, player, *args, **kwargs):
                w_t = getattr(enemy, "weaken_timer", 0.0)
                if w_t > 0:
                    enemy.weaken_timer = max(0.0, w_t - dt)
                    orig_dmg = enemy.damage
                    enemy.damage = orig_dmg * max(0.1, 1.0 - getattr(enemy, "weaken_pct", 0.0))
                    orig_update(dt, player, *args, **kwargs)
                    enemy.damage = orig_dmg
                else:
                    enemy.weaken_pct = 0.0
                    orig_update(dt, player, *args, **kwargs)


            enemy.update = wrapped_update
# ================= gaja.py (ส่วนที่ 2 / 5) =================
    def basic_attack(self, damage_texts, enemies):
        if self.aa_cd > 0 or self.dash_timer > 0 or self.dive_timer > 0:
            return
        aa_range = self.get_aa_range()
        target = self._find_nearest_enemy(enemies, aa_range)
        if not target:
            return

        self.aa_cd = self.aa_base_interval
        self.attack_anim = 0.25
        self.facing_angle = math.atan2(target.y - self.y, target.x - self.x)

        if not self.elephant_form:
            # ร่างปกติ: ทุบพื้น 200 + (60 * Lv) | หากมีบัฟชาร์จ S1 -> True Damage 1200 (ไม่คริ) + สตั้น 1 วิ
            if self.s1_empowered_timer > 0:
                self.s1_empowered_timer = 0.0
                for e in enemies:
                    if math.hypot(e.x - self.x, e.y - self.y) <= aa_range + e.radius:
                        e.take_damage(1200.0, damage_texts, YELLOW, False, "true")
                        e.apply_stun(1.0)
                        self.spawn_particles(e.x, e.y, 16, YELLOW, 90, 270)
                self.effects.append({
                    "type": "empowered_slam", "x": self.x, "y": self.y,
                    "r": aa_range, "timer": 0.42, "max_t": 0.42
                })
                self.spawn_particles(self.x, self.y, 28, ORANGE, 100, 320)
            else:
                dmg = (200.0 + 60.0 * self.lv) * self.get_damage_multiplier()
                for e in enemies:
                    if math.hypot(e.x - self.x, e.y - self.y) <= aa_range + e.radius:
                        e.take_damage(dmg, damage_texts, WHITE, False, "physical")
                        self.spawn_particles(e.x, e.y, 6, ORANGE)
                self.effects.append({
                    "type": "ground_slam", "x": self.x, "y": self.y,
                    "r": aa_range, "timer": 0.25, "max_t": 0.25, "col": ORANGE
                })
        else:
            # ร่างช้าง: เอางวงช้างฟาด 200 + (Lv * 100) ระยะ 4.5
            self.trunk_swing_anim = 0.28
            dmg = (200.0 + self.lv * 100.0) * self.get_damage_multiplier()
            for e in enemies:
                if math.hypot(e.x - self.x, e.y - self.y) <= aa_range + e.radius:
                    e.take_damage(dmg, damage_texts, WHITE, False, "physical")
                    self.spawn_particles(e.x, e.y, 8, CYAN)
            self.effects.append({
                "type": "trunk_sweep", "x": self.x, "y": self.y,
                "ang": self.facing_angle, "r": aa_range, "timer": 0.28, "max_t": 0.28, "col": CYAN
            })

    def toggle_aim(self, skill_name, cd, ep_cost):
        if cd <= 0 and self.ep >= ep_cost:
            self.aiming_skill = None if self.aiming_skill == skill_name else skill_name

    # ปุ่ม Z (สกิล 1 ทั้ง 2 ร่าง)
    def cast_skill_1(self):
        if not self.elephant_form:
            if self.s1_charging:
                if self.s1_charge_time >= 0.5:
                    self.s1_charging = False
                    self.s1_empowered_timer = 3.0
                    self.human_s1_cd = 10.0
                    self._sync_cooldowns()
                    self.spawn_particles(self.x, self.y, 18, YELLOW, 80, 220)
                return
            if self.human_s1_cd <= 0 and self.ep >= 20:
                self.ep -= 20
                self.s1_charging = True
                self.s1_charge_time = 0.0
        else:
            self.toggle_aim("S1", self.ele_s1_cd, 15)

    # ปุ่ม X (สกิล 2 ทั้ง 2 ร่าง)
    def cast_skill_2(self, enemies, damage_texts):
        if not self.elephant_form:
            self.toggle_aim("S2", self.human_s2_cd, 20)
        else:
            if self.ele_s2_cd > 0 or self.ep < 25:
                return
            self.ep -= 25
            self.ele_s2_cd = 8.0
            self._sync_cooldowns()
            self.iron_body_timer = 3.0
            self.stun_timer = 0.0
            self.slow_timer = 0.0

            slam_r = 2.5 * SCALE
            dmg = 400.0 * self.get_damage_multiplier()
            for e in enemies:
                if math.hypot(e.x - self.x, e.y - self.y) <= slam_r + e.radius:
                    e.take_damage(dmg, damage_texts, PURPLE, True, "magic")
                    e.apply_stun(1.0)
                    self.spawn_particles(e.x, e.y, 12, PURPLE)

            self.effects.append({
                "type": "ground_slam", "x": self.x, "y": self.y,
                "r": slam_r, "timer": 0.35, "max_t": 0.35, "col": PURPLE
            })
            self.spawn_particles(self.x, self.y, 24, YELLOW, 90, 270)

    # ปุ่ม C (สกิล 3 ทั้ง 2 ร่าง - เล็งเองทั้งคู่)
    def cast_skill_3(self):
        if not self.elephant_form:
            self.toggle_aim("S3", self.human_s3_cd, 30)
        else:
            self.toggle_aim("S3", self.ele_s3_cd, 40)

    # ปุ่ม V (สกิล 4: ร่างคนเรียกช้าง + โล่ 50% Max HP | ร่างช้างเล็งจุดกระโดดทุบคืนร่าง)
    def cast_skill_4(self):
        if not self.elephant_form:
            if self.s4_cd > 0 or self.ep < 60:
                return
            self.ep -= 60
            self.s4_cd = 50.0
            self.elephant_form = True
            self.elephant_timer = 30.0
            self.max_shield = self.max_hp * 0.50
            self.shield = self.max_shield

            self.ele_s1_cd = 0.0
            self.ele_s2_cd = 0.0
            self.ele_s3_cd = 0.0
            self.aiming_skill = None
            self.s4_aiming = False
            self.s1_charging = False
            self.s1_empowered_timer = 0.0
            self._sync_cooldowns()

            self.effects.append({
                "type": "summon_elephant", "x": self.x, "y": self.y,
                "r": 3.5 * SCALE, "timer": 0.55, "max_t": 0.55
            })
            self.spawn_particles(self.x, self.y, 34, YELLOW, 100, 330, 0.6)
        else:
            if self.ele_leap_proj is None:
                self.s4_aiming = not self.s4_aiming
                self.aiming_skill = None
# ================= gaja.py (ส่วนที่ 3 / 5) =================
    def execute_aimed_skill(self, mouse_pos):
        mx, my = mouse_pos
        ang = math.atan2(my - self.y, mx - self.x)
        self.facing_angle = ang

        if not self.elephant_form:
            if self.aiming_skill == "S2" and self.human_s2_cd <= 0 and self.ep >= 20:
                self.ep -= 20
                self.human_s2_cd = 10.0
                self._sync_cooldowns()
                dist = 4.0 * SCALE
                self.dash_timer = 0.25
                self.dash_vx = math.cos(ang) * (dist / 0.25)
                self.dash_vy = math.sin(ang) * (dist / 0.25)
                self.dash_hit_ids.clear()
                self.spawn_particles(self.x, self.y, 14, ORANGE, 80, 220)

            elif self.aiming_skill == "S3" and self.human_s3_cd <= 0 and self.ep >= 30 and self.chain_proj is None:
                self.ep -= 30
                self.human_s3_cd = 12.0
                self._sync_cooldowns()
                self.chain_proj = {
                    "x": self.x, "y": self.y, "ang": ang,
                    "speed": 920.0, "dist": 0.0, "max_dist": 8.0 * SCALE
                }
        else:
            if self.aiming_skill == "S1" and self.ele_s1_cd <= 0 and self.ep >= 15:
                self.ep -= 15
                self.ele_s1_cd = 11.0
                self._sync_cooldowns()
                dist = 15.5 * SCALE
                self.dive_timer = 0.5
                self.dive_tick_timer = 0.0
                self.dive_vx = math.cos(ang) * (dist / 0.5)
                self.dive_vy = math.sin(ang) * (dist / 0.5)
                self.invuln_timer = max(self.invuln_timer, 0.5)
                self.effects.append({
                    "type": "water_splash", "x": self.x, "y": self.y,
                    "r": 5.0 * SCALE, "timer": 0.45, "max_t": 0.45
                })
                self.spawn_particles(self.x, self.y, 26, BLUE, 90, 270)

            elif self.aiming_skill == "S3" and self.ele_s3_cd <= 0 and self.ep >= 40:
                self.ep -= 40
                self.ele_s3_cd = 10.0
                self._sync_cooldowns()
                self.ele_combo_step = 1
                self.ele_combo_timer = 0.0
                self.ele_combo_angle = ang

        self.aiming_skill = None

    def execute_skill_4(self, mouse_pos, enemies, damage_texts):
        if self.elephant_form and self.s4_aiming and self.ele_leap_proj is None:
            mx, my = mouse_pos
            self.s4_aiming = False
            self.ele_leap_proj = {
                "sx": self.x, "sy": self.y,
                "tx": mx, "ty": my,
                "timer": 0.75, "max_t": 0.75
            }
            self.spawn_particles(self.x, self.y, 22, YELLOW, 90, 260)

    def _revert_to_human(self):
        self.elephant_form = False
        self.elephant_timer = 0.0
        self.shield = 0.0
        self.max_shield = 0.0
        self.aiming_skill = None
        self.s4_aiming = False
        self.ele_combo_step = 0
        self.dive_timer = 0.0
        self._sync_cooldowns()

    def update(self, dt, keys, mouse_pos, enemies, damage_texts):
        mx, my = mouse_pos
        self.anim_time += dt
        self.ep = min(self.max_ep, self.ep + 2.0 * dt)

        for attr in ("aa_cd", "s4_cd", "human_s1_cd", "human_s2_cd", "human_s3_cd",
                     "ele_s1_cd", "ele_s2_cd", "ele_s3_cd", "invuln_timer",
                     "attack_anim", "trunk_swing_anim", "s1_empowered_timer", "iron_body_timer"):
            v = getattr(self, attr)
            if v > 0:
                setattr(self, attr, max(0.0, v - dt))

        if self.iron_body_timer > 0:
            self.stun_timer = 0.0
            self.slow_timer = 0.0

        if self.elephant_form:
            self.elephant_timer -= dt
            if self.elephant_timer <= 0:
                self._revert_to_human()
                self.spawn_particles(self.x, self.y, 22, CYAN, 70, 210)

        self._sync_cooldowns()

        if self.s1_charging:
            self.s1_charge_time += dt
            if random.random() < 0.6:
                self.spawn_particles(self.x, self.y, 1, YELLOW, 30, 90, 0.3)
            if self.s1_charge_time >= 3.0:
                self.s1_charging = False
                self.s1_empowered_timer = 3.0
                self.human_s1_cd = 10.0
                self._sync_cooldowns()
                self.spawn_particles(self.x, self.y, 22, YELLOW, 80, 250)

        self.locked_target = self._find_nearest_enemy(enemies, self.get_aa_range())
        if self.aiming_skill or self.s4_aiming:
            self.facing_angle = math.atan2(my - self.y, mx - self.x)
        elif self.locked_target:
            self.facing_angle = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
        else:
            self.facing_angle = math.atan2(my - self.y, mx - self.x)
# ================= gaja.py (ส่วนที่ 4 / 5) =================
        # 1. พุ่ง 4 ก้าว 0.25 วิ (S2 ร่างคน)
        if self.dash_timer > 0:
            self.dash_timer -= dt
            self.x = max(self.radius, min(WIDTH - self.radius, self.x + self.dash_vx * dt))
            self.y = max(self.radius, min(HEIGHT - self.radius, self.y + self.dash_vy * dt))
            dmg = (200.0 + self.lv * 50.0) * self.get_damage_multiplier()
            wk_pct = (20.0 + self.lv * 2.0) / 100.0
            for e in enemies:
                if id(e) not in self.dash_hit_ids and math.hypot(e.x - self.x, e.y - self.y) <= self.radius + e.radius + 14:
                    self.dash_hit_ids.add(id(e))
                    e.take_damage(dmg, damage_texts, ORANGE, False, "physical")
                    e.apply_slow(4.0)
                    self._apply_weaken(e, wk_pct, 4.0)
                    self.spawn_particles(e.x, e.y, 12, ORANGE)
            self.effects.append({
                "type": "dash_afterimage", "x": self.x, "y": self.y,
                "r": self.radius, "timer": 0.18, "max_t": 0.18
            })

        # 2. มุดน้ำเป็นเส้นตรง 15.5 ในเวลา 0.5 วิ (S1 ร่างช้าง)
        elif self.dive_timer > 0:
            self.dive_timer -= dt
            self.x = max(self.radius, min(WIDTH - self.radius, self.x + self.dive_vx * dt))
            self.y = max(self.radius, min(HEIGHT - self.radius, self.y + self.dive_vy * dt))
            dive_r = 5.0 * SCALE
            self.dive_tick_timer -= dt
            if self.dive_tick_timer <= 0:
                self.dive_tick_timer = 0.25
                tick_dmg = ((110.0 + self.lv * 40.0) * 0.5) * self.get_damage_multiplier()
                for e in enemies:
                    if math.hypot(e.x - self.x, e.y - self.y) <= dive_r + e.radius:
                        e.take_damage(tick_dmg, damage_texts, CYAN, False, "magic")
                self.effects.append({
                    "type": "water_ripple", "x": self.x, "y": self.y,
                    "r": dive_r, "timer": 0.3, "max_t": 0.3
                })
                self.spawn_particles(self.x, self.y, 6, CYAN, 50, 150)

            if self.dive_timer <= 0:
                for e in enemies:
                    if math.hypot(e.x - self.x, e.y - self.y) <= dive_r + e.radius:
                        e.apply_slow(2.0)
                self.effects.append({
                    "type": "water_splash", "x": self.x, "y": self.y,
                    "r": dive_r, "timer": 0.5, "max_t": 0.5
                })
                self.spawn_particles(self.x, self.y, 30, CYAN, 100, 310)

        # 3. เคลื่อนที่ปกติ
        else:
            spd = self.base_speed * (1.30 if self.iron_body_timer > 0 else 1.0)
            if getattr(self, "slow_timer", 0) > 0 and self.iron_body_timer <= 0:
                spd *= 0.5
            dx = (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT])
            dy = (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (keys[pygame.K_w] or keys[pygame.K_UP])
            self._is_moving = (dx != 0 or dy != 0)
            if self._is_moving:
                length = math.hypot(dx, dy)
                self.x = max(self.radius, min(WIDTH - self.radius, self.x + (dx / length) * spd * dt))
                self.y = max(self.radius, min(HEIGHT - self.radius, self.y + (dy / length) * spd * dt))


        # โซ่ตรวน S3 ร่างคน
        if self.chain_proj is not None:
            cp = self.chain_proj
            step = cp["speed"] * dt
            cp["x"] += math.cos(cp["ang"]) * step
            cp["y"] += math.sin(cp["ang"]) * step
            cp["dist"] += step

            hit_enemy = None
            for e in enemies:
                if math.hypot(e.x - cp["x"], e.y - cp["y"]) <= e.radius + 14:
                    hit_enemy = e
                    break

            if hit_enemy is not None:
                dmg = (250.0 + self.lv * 60.0) * self.get_damage_multiplier()
                hit_enemy.take_damage(dmg, damage_texts, PURPLE, True, "magic")
                hit_enemy.apply_stun(1.5)
                ang_to_e = math.atan2(hit_enemy.y - self.y, hit_enemy.x - self.x)
                self.x = max(self.radius, min(WIDTH - self.radius, hit_enemy.x - math.cos(ang_to_e) * (self.radius + hit_enemy.radius + 4)))
                self.y = max(self.radius, min(HEIGHT - self.radius, hit_enemy.y - math.sin(ang_to_e) * (self.radius + hit_enemy.radius + 4)))
                self.chain_bombs.append({"target": hit_enemy, "x": hit_enemy.x, "y": hit_enemy.y, "timer": 1.5})
                self.spawn_particles(hit_enemy.x, hit_enemy.y, 18, PURPLE, 80, 250)
                self.chain_proj = None
            elif cp["dist"] >= cp["max_dist"]:
                self.chain_proj = None

        # ระเบิดโซ่หลังครบ 1.5 วิ (รัศมี 2.5 ดาเมจเวท 300 + Lv*80)
        for bomb in self.chain_bombs[:]:
            bomb["timer"] -= dt
            if bomb["target"] in enemies:
                bomb["x"], bomb["y"] = bomb["target"].x, bomb["target"].y
            if bomb["timer"] <= 0:
                boom_r = 2.5 * SCALE
                boom_dmg = (300.0 + self.lv * 80.0) * self.get_damage_multiplier()
                for e in enemies:
                    if math.hypot(e.x - bomb["x"], e.y - bomb["y"]) <= boom_r + e.radius:
                        e.take_damage(boom_dmg, damage_texts, PURPLE, True, "magic")
                        self.spawn_particles(e.x, e.y, 10, PURPLE)
                self.effects.append({
                    "type": "chain_boom", "x": bomb["x"], "y": bomb["y"],
                    "r": boom_r, "timer": 0.4, "max_t": 0.4
                })
                self.spawn_particles(bomb["x"], bomb["y"], 26, PURPLE, 100, 290)
                self.chain_bombs.remove(bomb)

        # คอมโบ 3 จังหวะ S3 ร่างช้าง (สะบัดงวง -> แทงงา -> สะบัดงวง)
        if self.ele_combo_step > 0:
            self.ele_combo_timer -= dt
            if self.ele_combo_timer <= 0:
                mult = self.get_damage_multiplier()
                ang = self.ele_combo_angle
                self.trunk_swing_anim = 0.22
                if self.ele_combo_step in (1, 3):
                    r = 3.0 * SCALE
                    dmg = (200.0 + 60.0 * self.lv) * mult
                    for e in enemies:
                        if math.hypot(e.x - self.x, e.y - self.y) <= r + e.radius:
                            e.take_damage(dmg, damage_texts, CYAN, False, "physical")
                            self.spawn_particles(e.x, e.y, 8, CYAN)
                    self.effects.append({
                        "type": "trunk_sweep", "x": self.x, "y": self.y,
                        "ang": ang, "r": r, "timer": 0.25, "max_t": 0.25, "col": YELLOW
                    })
                    self.ele_combo_timer = 0.22
                    self.ele_combo_step = 2 if self.ele_combo_step == 1 else 0
                elif self.ele_combo_step == 2:
                    reach = 2.8 * SCALE
                    dmg = 450.0 * mult
                    for e in enemies:
                        if math.hypot(e.x - self.x, e.y - self.y) <= reach + e.radius:
                            diff = (math.atan2(e.y - self.y, e.x - self.x) - ang + math.pi) % (2 * math.pi) - math.pi
                            if abs(diff) <= math.radians(40):
                                e.take_damage(dmg, damage_texts, ORANGE, True, "physical")
                                self.spawn_particles(e.x, e.y, 12, ORANGE)
                    self.effects.append({
                        "type": "tusk_thrust", "x": self.x, "y": self.y,
                        "ang": ang, "r": reach, "timer": 0.25, "max_t": 0.25
                    })
                    self.ele_combo_timer = 0.22
                    self.ele_combo_step = 3

        # S4 ร่างช้าง: ปล่อยช้างลอยกลางอากาศ 0.75 วิ -> True DMG 600 (ไม่คูณ) + สตั้น 2 วิ รัศมี 6 -> คืนร่างเดิม
        if self.ele_leap_proj is not None:
            lp = self.ele_leap_proj
            lp["timer"] -= dt
            if lp["timer"] <= 0:
                tx, ty = lp["tx"], lp["ty"]
                boom_r = 6.0 * SCALE
                for e in enemies:
                    if math.hypot(e.x - tx, e.y - ty) <= boom_r + e.radius:
                        e.take_damage(600.0, damage_texts, YELLOW, True, "true")
                        e.apply_stun(2.0)
                        self.spawn_particles(e.x, e.y, 14, YELLOW)
                self.effects.append({
                    "type": "elephant_drop", "x": tx, "y": ty,
                    "r": boom_r, "timer": 0.55, "max_t": 0.55
                })
                self.spawn_particles(tx, ty, 38, YELLOW, 120, 360, 0.6)
                self.ele_leap_proj = None
                self._revert_to_human()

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
# ================= gaja.py (ส่วนที่ 5 / 5) =================
    def _draw_effects(self, surface):
        for eff in self.effects:
            ratio = max(0.0, eff["timer"] / eff.get("max_t", 0.3))
            etype = eff["type"]

            if etype in ("ground_slam", "empowered_slam", "chain_boom", "summon_elephant", "elephant_drop"):
                cx, cy = int(eff["x"]), int(eff["y"])
                max_r = int(eff["r"])
                cur_r = int(max_r * (1.15 - 0.45 * ratio))
                col = eff.get("col", YELLOW if etype != "chain_boom" else PURPLE)
                pygame.draw.circle(surface, col, (cx, cy), cur_r, max(2, int(10 * ratio)))
                pygame.draw.circle(surface, WHITE, (cx, cy), int(cur_r * 0.7), max(1, int(5 * ratio)))

            elif etype == "trunk_sweep":
                cx, cy = int(eff["x"]), int(eff["y"])
                r = int(eff["r"])
                rect = pygame.Rect(cx - r, cy - r, r * 2, r * 2)
                sa = -eff["ang"] - 1.4
                ea = -eff["ang"] + 1.4
                pygame.draw.arc(surface, eff["col"], rect, sa, ea, max(3, int(12 * ratio)))
                pygame.draw.arc(surface, WHITE, rect, sa + 0.2, ea - 0.2, max(1, int(4 * ratio)))

            elif etype == "tusk_thrust":
                cx, cy = eff["x"], eff["y"]
                ang = eff["ang"]
                perp = ang + math.pi / 2
                for side in (-14, 14):
                    sx = cx + math.cos(perp) * side
                    sy = cy + math.sin(perp) * side
                    ex = sx + math.cos(ang) * eff["r"]
                    ey = sy + math.sin(ang) * eff["r"]
                    pygame.draw.line(surface, YELLOW, (sx, sy), (ex, ey), max(2, int(8 * ratio)))
                    pygame.draw.line(surface, WHITE, (sx, sy), (ex, ey), max(1, int(3 * ratio)))

            elif etype in ("water_ripple", "water_splash"):
                cx, cy = int(eff["x"]), int(eff["y"])
                r = int(eff["r"] * (1.1 - 0.3 * ratio))
                pygame.draw.circle(surface, BLUE, (cx, cy), r, max(2, int(9 * ratio)))
                pygame.draw.circle(surface, CYAN, (cx, cy), int(r * 0.65), max(1, int(5 * ratio)))

            elif etype == "dash_afterimage":
                pygame.draw.circle(surface, ORANGE, (int(eff["x"]), int(eff["y"])), int(eff["r"] * ratio), 2)

        for p in self.particles:
            ratio = max(0.0, p["timer"] / p["max_t"])
            pygame.draw.circle(surface, p["col"], (int(p["x"]), int(p["y"])), max(1, int(p["r"] * ratio)))

    def _draw_elephant_character(self, surface):
        ele_r = 28
        ang = self.facing_angle
        perp = ang + math.pi / 2

        # หูช้างซ้าย-ขวา
        for side in (-1, 1):
            ear_x = self.x + math.cos(perp) * (side * 24) - math.cos(ang) * 4
            ear_y = self.y + math.sin(perp) * (side * 24) - math.sin(ang) * 4
            pygame.draw.circle(surface, (80, 95, 115), (int(ear_x), int(ear_y)), 12)
            pygame.draw.circle(surface, YELLOW, (int(ear_x), int(ear_y)), 12, 1)

        # ลำตัวช้างศึก
        pygame.draw.circle(surface, (95, 110, 130), (int(self.x), int(self.y)), ele_r)
        pygame.draw.circle(surface, YELLOW, (int(self.x), int(self.y)), ele_r, 3)

        # งวงช้าง (สะบัดตามแอนิเมชันฟาด)
        swing = math.sin(self.trunk_swing_anim * 22.0) * 0.65 if self.trunk_swing_anim > 0 else 0.0
        t_ang = ang + swing
        t_start = (self.x + math.cos(ang) * 18, self.y + math.sin(ang) * 18)
        t_end = (t_start[0] + math.cos(t_ang) * 28, t_start[1] + math.sin(t_ang) * 28)
        pygame.draw.line(surface, (115, 130, 150), t_start, t_end, 9)
        pygame.draw.circle(surface, CYAN, (int(t_end[0]), int(t_end[1])), 5)

        # งาช้างคู่หน้า
        for side in (-13, 13):
            bx = self.x + math.cos(perp) * side + math.cos(ang) * 16
            by = self.y + math.sin(perp) * side + math.sin(ang) * 16
            tx = bx + math.cos(ang) * 22
            ty = by + math.sin(ang) * 22
            pygame.draw.line(surface, WHITE, (bx, by), (tx, ty), 5)

        # ขุนศึกบนหลังช้าง
        pygame.draw.circle(surface, (215, 120, 40), (int(self.x), int(self.y)), 13)
        pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y)), 13, 2)

        if self.iron_body_timer > 0:
            pygame.draw.circle(surface, YELLOW, (int(self.x), int(self.y)), ele_r + 8, 3)
            ib_txt = font_sm.render("IRON BODY", True, YELLOW)
            surface.blit(ib_txt, (self.x - ib_txt.get_width() // 2, self.y - ele_r - 36))

        if self.shield > 0 and self.max_shield > 0:
            bw = 58
            sr = max(0.0, min(1.0, self.shield / self.max_shield))
            pygame.draw.rect(surface, BLACK, (self.x - bw // 2, self.y - ele_r - 16, bw, 6))
            pygame.draw.rect(surface, CYAN, (self.x - bw // 2, self.y - ele_r - 16, bw * sr, 6))

    def draw(self, surface, mouse_pos):
        mx, my = mouse_pos
        aa_r = int(self.get_aa_range())
        pygame.draw.circle(surface, (65, 55, 45), (int(self.x), int(self.y)), aa_r, 1)

        if self.locked_target is not None:
            pygame.draw.circle(surface, YELLOW, (int(self.locked_target.x), int(self.locked_target.y)),
                               self.locked_target.radius + 5, 1)

        # เส้นเล็งเมาส์สำหรับสกิลเล็งเอง
        ang = math.atan2(my - self.y, mx - self.x)
        if self.aiming_skill == "S2":
            ex, ey = self.x + math.cos(ang) * (4.0 * SCALE), self.y + math.sin(ang) * (4.0 * SCALE)
            pygame.draw.line(surface, ORANGE, (self.x, self.y), (ex, ey), 5)
            pygame.draw.circle(surface, ORANGE, (int(ex), int(ey)), 12, 2)
        elif self.aiming_skill == "S3":
            rng = (3.0 if self.elephant_form else 8.0) * SCALE
            ex, ey = self.x + math.cos(ang) * rng, self.y + math.sin(ang) * rng
            pygame.draw.line(surface, PURPLE if not self.elephant_form else YELLOW, (self.x, self.y), (ex, ey), 4)
            pygame.draw.circle(surface, CYAN, (int(ex), int(ey)), 12, 2)
        elif self.aiming_skill == "S1" and self.elephant_form:
            ex, ey = self.x + math.cos(ang) * (15.5 * SCALE), self.y + math.sin(ang) * (15.5 * SCALE)
            pygame.draw.line(surface, CYAN, (self.x, self.y), (ex, ey), 6)
            pygame.draw.circle(surface, BLUE, (int(ex), int(ey)), int(5.0 * SCALE), 1)
        elif self.s4_aiming and self.elephant_form:
            pygame.draw.circle(surface, YELLOW, (int(mx), int(my)), int(6.0 * SCALE), 2)
            pygame.draw.circle(surface, RED, (int(mx), int(my)), 10, 2)

        self._draw_effects(surface)

        # โซ่ตรวนกำลังพุ่ง
        if self.chain_proj is not None:
            cp = self.chain_proj
            pygame.draw.line(surface, PURPLE, (self.x, self.y), (cp["x"], cp["y"]), 5)
            pygame.draw.line(surface, WHITE, (self.x, self.y), (cp["x"], cp["y"]), 2)
            pygame.draw.circle(surface, CYAN, (int(cp["x"]), int(cp["y"])), 8)

        # วงระเบิดโซ่ 1.5 วิ
        for bomb in self.chain_bombs:
            r_prog = int((1.0 - bomb["timer"] / 1.5) * (2.5 * SCALE))
            pygame.draw.circle(surface, PURPLE, (int(bomb["x"]), int(bomb["y"])), int(2.5 * SCALE), 2)
            pygame.draw.circle(surface, YELLOW, (int(bomb["x"]), int(bomb["y"])), max(4, r_prog), 2)

        # ช้างกระโดดลอยกลางอากาศ (S4 ร่างช้าง)
        if self.ele_leap_proj is not None:
            lp = self.ele_leap_proj
            t_prog = 1.0 - (lp["timer"] / lp["max_t"])
            cur_x = lp["sx"] + (lp["tx"] - lp["sx"]) * t_prog
            cur_y = lp["sy"] + (lp["ty"] - lp["sy"]) * t_prog - math.sin(t_prog * math.pi) * 110
            pygame.draw.circle(surface, RED, (int(lp["tx"]), int(lp["ty"])), int(6.0 * SCALE), 2)
            pygame.draw.circle(surface, YELLOW, (int(cur_x), int(cur_y)), 28)
            pygame.draw.circle(surface, WHITE, (int(cur_x), int(cur_y)), 28, 3)

        # วาดตัวละครหลัก
        if self.dive_timer > 0:
            pygame.draw.circle(surface, CYAN, (int(self.x), int(self.y)), 18, 3)
            pygame.draw.circle(surface, BLUE, (int(self.x), int(self.y)), 10)
        elif self.elephant_form:
            self._draw_elephant_character(surface)
        else:
            atk_prog = 1.0 - (self.attack_anim / 0.25) if self.attack_anim > 0 else 0.0
            pose = "charge" if self.s1_charging else ("dash" if self.dash_timer > 0 else None)
            draw_chibi_hero_model(
                surface, self, "GAJA", self.facing_angle,
                is_moving=getattr(self, "_is_moving", False),
                attack_prog=atk_prog, skill_pose=pose
            )
            if self.s1_charging:
                prog = min(1.0, self.s1_charge_time / 3.0)
                rect = pygame.Rect(int(self.x - 28), int(self.y - 28), 56, 56)
                pygame.draw.arc(surface, YELLOW, rect, 0, prog * math.pi * 2, 4)
                c_txt = font_sm.render(f"CHARGE {self.s1_charge_time:.1f}s", True, YELLOW)
                surface.blit(c_txt, (self.x - c_txt.get_width() // 2, self.y - 44))
            elif self.s1_empowered_timer > 0:
                pygame.draw.circle(surface, YELLOW, (int(self.x), int(self.y)), self.radius + 7, 3)
                r_txt = font_sm.render("TRUE DMG READY!", True, YELLOW)
                surface.blit(r_txt, (self.x - r_txt.get_width() // 2, self.y - 44))
