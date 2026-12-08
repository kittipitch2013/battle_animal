# ================= player.py (ส่วนที่ 1 / 7) =================
import pygame
import math
import random
from settings import *
from hero_model_system import draw_chibi_hero_model


class Player:
    def __init__(self, x, y, dmg_bonus_pct=0.0, hp_bonus_pct=0.0):
        self.x = x
        self.y = y
        self.radius = 22
        self.lv = 1
        self.tree_dmg_bonus = dmg_bonus_pct

        self.max_hp = 1000.0 * (1.0 + hp_bonus_pct)
        self.hp = self.max_hp
        self.max_ep = 250.0
        self.ep = 250.0
        self.base_speed = 10 * 22
        self.last_move_dir = (1.0, 0.0)

        self.aa_range = 5 * SCALE
        self.aa_cd = 0.0
        self.aa_base_interval = 1.0
        self.locked_target = None

        # [Passive] สะสมสูงสุด 5 Stack จากการฆ่าศัตรู
        self.stacks = 0
        self.passive_heal_timer = 0.0
        self.invuln_timer = 0.0

        # สกิล 1 (Z): หมุนดาบพายุ + เพิ่มความเร็วเคลื่อนที่ 10%
        self.s1_cd = 0.0
        self.s1_active_timer = 0.0
        self.s1_tick_timer = 0.0
        self.s1_heal_timer = 0.0

        # สกิล 2 (X): ปาดดาบจันทร์เสี้ยว + บัพ 5 วินาที (เพิ่มดาเมจสูงสุด 50% + True Damage)
        self.s2_cd = 0.0
        self.s2_charging = False
        self.s2_charge_timer = 0.0
        self.s2_aim_angle = 0.0
        self.s2_buff_timer = 0.0
        self.s2_buff_stacks = 0

        # สกิล 3 (C): พุ่งชนทะลวง + ใบ้ 1.5 วิ + สัญลักษณ์หัว 2 วิ (โดนแรงขึ้น 25%)
        self.s3_cd = 0.0
        self.s3_aiming = False
        self.s3_dash_timer = 0.0
        self.s3_dash_start = (0, 0)
        self.s3_dash_end = (0, 0)
        self.s3_marked_enemies = []

        # สกิล 4 (V): กระโดดไป (ยกลอย 0.75 วิ + True Dmg 750) และกระโดดกลับจุดเดิม (สตั้น 1.5 วิ + ดาเมจปกติ)
        # สกิล 4 (V): กระโดดทุบ 3 ครั้ง (ยกลอย) + รอ 1 วิ + กระโดดกลับจุดเดิม (สตั้น)
        self.s4_cd = 0.0
        self.s4_aiming = False
        self.s4_impact_timer = 0.0
        self.s4_state = "idle"
        self.s4_jump_count = 0
        self.s4_wait_timer = 0.0
        self.s4_jump_timer = 0.0
        self.s4_jump_dur = 0.35
        self.s4_origin = (x, y)
        self.s4_target = (x, y)
        self.s4_z_height = 0.0

        # ตัวแปรควบคุมการถือดาบและเอฟเฟกต์
        self.sword_angle = 0.0
        self.swing_timer = 0.0
        self.swing_dur = 0.2
        self.swing_start = 0.0
        self.swing_end = 0.0
        self.effects = []
        self.sparks = []
        self.afterimages = []
# ================= player.py (ส่วนที่ 2 / 7) =================
    def get_damage_multiplier(self):
        mult = 1.0 + self.tree_dmg_bonus
        if self.hp < self.max_hp * 0.25:
            mult += 0.10
        if self.s2_buff_timer > 0:
            mult += (self.s2_buff_stacks * 0.05)
        return mult

    def check_passive_reset(self):
        if self.stacks >= 5:
            self.stacks = 0
            self.s1_cd = 0.0
            self.s2_cd = 0.0
            self.s3_cd = 0.0
            self.s4_cd = 0.0
            self.spawn_sparks(self.x, self.y, count=20, color=CYAN, speed_min=90, speed_max=240)
            self.effects.append({
                "type": "passive_reset", "x": self.x, "y": self.y,
                "r": 55, "timer": 0.45, "max_t": 0.45
            })

    def deal_damage_to_enemy(self, enemy, raw_dmg, damage_texts, color=WHITE, is_crit=False, force_true=False):
        final_dmg = raw_dmg
        for entry in self.s3_marked_enemies:
            if entry["enemy"] == enemy and entry["timer"] > 0:
                final_dmg *= 1.25
                break

        is_true_dmg = force_true or (self.s2_buff_timer > 0)
        was_alive = enemy.hp > 0

        if is_true_dmg:
            enemy.hp = max(0, enemy.hp - final_dmg)
            if damage_texts is not None:
                damage_texts.append(DamageText(enemy.x, enemy.y - 18, final_dmg, WHITE))
            self.spawn_sparks(enemy.x, enemy.y, count=4, color=WHITE, speed_min=60, speed_max=150)
        else:
            enemy.take_damage(final_dmg, damage_texts, color, is_crit=is_crit)

        if was_alive and enemy.hp <= 0:
            self.stacks = min(5, self.stacks + 1)
            self.spawn_sparks(enemy.x, enemy.y, count=8, color=YELLOW, speed_min=60, speed_max=160)

    def spawn_sparks(self, x, y, count=10, color=YELLOW, speed_min=70, speed_max=220):
        for _ in range(count):
            a = random.uniform(0, math.pi * 2)
            spd = random.uniform(speed_min, speed_max)
            self.sparks.append({
                "x": x, "y": y,
                "vx": math.cos(a) * spd,
                "vy": math.sin(a) * spd,
                "r": random.randint(2, 5),
                "timer": random.uniform(0.2, 0.45),
                "max_t": 0.45,
                "col": color
            })

    def take_damage(self, amount):
        if self.s4_state != "idle":
            return
        if self.invuln_timer <= 0:
            self.hp = max(0, self.hp - amount)
            self.invuln_timer = 0.6

    def is_cc_immune(self):
        return getattr(self, "cc_immune_timer", 0.0) > 0 or self.s4_state != "idle"

    def apply_stun(self, duration, damage_texts=None):
        if self.is_cc_immune():
            if damage_texts is not None:
                damage_texts.append(DamageText(self.x, self.y - 25, "IMMUNE", YELLOW))
            return

        self.stun_timer = max(getattr(self, "stun_timer", 0.0), duration)
        for attr in ("s1_active_timer", "s1_punches_left", "s1_shots_left", "s2_charging",
                     "s2_active_timer", "s3_active_timer", "s4_active_timer", "s4_dash_timer",
                     "s4_slashes_left", "s4_aiming"):
            if hasattr(self, attr):
                setattr(self, attr, False if isinstance(getattr(self, attr), bool) else 0)

    def apply_slow(self, duration):
        if self.is_cc_immune():
            return
        self.slow_timer = max(getattr(self, "slow_timer", 0.0), duration)
# ================= player.py (ส่วนที่ 3 / 7) =================
    def update(self, dt, keys, mouse_pos, enemies, damage_texts, joy_vec=(0.0, 0.0)):
        mx, my = mouse_pos
        self.anim_time = getattr(self, "anim_time", 0.0) + dt
        self.ep = min(self.max_ep, self.ep + 2.0 * dt)

        if self.invuln_timer > 0: self.invuln_timer -= dt
        if self.aa_cd > 0: self.aa_cd -= dt
        if self.s1_cd > 0: self.s1_cd -= dt
        if self.s2_cd > 0: self.s2_cd -= dt
        if self.s3_cd > 0: self.s3_cd -= dt
        if self.s4_cd > 0: self.s4_cd -= dt
        if self.s3_dash_timer > 0: self.s3_dash_timer -= dt
        if self.s4_impact_timer > 0: self.s4_impact_timer -= dt

        if self.s2_buff_timer > 0:
            self.s2_buff_timer -= dt
            if self.s2_buff_timer <= 0:
                self.s2_buff_stacks = 0

        for entry in self.s3_marked_enemies[:]:
            entry["timer"] -= dt
            if entry["timer"] <= 0 or entry["enemy"].hp <= 0:
                self.s3_marked_enemies.remove(entry)

        # อัปเดตแอนิเมชันศัตรูที่ถูกยกลอย (ลอยขึ้นแล้วหล่นลงมาที่เดิม)
        if not hasattr(self, "knocked_up_enemies"):
            self.knocked_up_enemies = []

        for ku in self.knocked_up_enemies[:]:
            e = ku["enemy"]
            if e.hp <= 0:
                self.knocked_up_enemies.remove(ku)
                continue

            # คืนค่า y จริงก่อนคำนวณเฟรมใหม่ เพื่อไม่ให้ตำแหน่งเลื่อน
            e.y += ku["last_offset"]
            ku["timer"] -= dt

            if ku["timer"] <= 0:
                ku["last_offset"] = 0.0
                self.knocked_up_enemies.remove(ku)
            else:
                prog = 1.0 - (ku["timer"] / ku["dur"])
                offset = math.sin(prog * math.pi) * ku["height"]
                e.y -= offset
                ku["last_offset"] = offset
                e.stun_timer = max(getattr(e, "stun_timer", 0.0), 0.05)

        is_low_hp = self.hp < self.max_hp * 0.25
        if is_low_hp:
            self.passive_heal_timer += dt
            if self.passive_heal_timer >= 2.0:
                self.hp = min(self.max_hp, self.hp + self.max_hp * 0.01)
                self.passive_heal_timer = 0.0

        self.is_leaping = (self.s4_state != "idle")

        # จัดการแอนิเมชันกระโดดทุบ 3 ครั้ง + รอ 1 วิ + กระโดดกลับจุดเดิม
        if self.s4_state == "wait":
            self.s4_z_height = 0.0
            self.s4_wait_timer -= dt
            if self.s4_wait_timer <= 0:
                if self.s4_jump_count < 3:
                    self.s4_state = "jump_out"
                    self.s4_jump_timer = 0.0
                    self.effects.append({
                        "type": "jump_arc", "x1": self.x, "y1": self.y,
                        "x2": self.s4_target[0], "y2": self.s4_target[1],
                        "timer": 0.45, "max_t": 0.45
                    })
                else:
                    self.s4_state = "jump_back"
                    self.s4_jump_timer = 0.0
                    self.effects.append({
                        "type": "jump_arc", "x1": self.x, "y1": self.y,
                        "x2": self.s4_origin[0], "y2": self.s4_origin[1],
                        "timer": 0.45, "max_t": 0.45
                    })

        elif self.s4_state in ("jump_out", "jump_back"):
            self.s4_jump_timer += dt
            t = min(1.0, self.s4_jump_timer / self.s4_jump_dur)
            start_pt = self.s4_origin if (self.s4_state == "jump_out" and self.s4_jump_count == 0) else self.s4_target
            end_pt = self.s4_target if self.s4_state == "jump_out" else self.s4_origin

            self.x = start_pt[0] + (end_pt[0] - start_pt[0]) * t
            self.y = start_pt[1] + (end_pt[1] - start_pt[1]) * t
            self.s4_z_height = math.sin(t * math.pi) * 95.0
            self.sword_angle += 20.0 * dt

            if int(self.s4_jump_timer * 60) % 2 == 0:
                self.afterimages.append({
                    "x": self.x, "y": self.y - self.s4_z_height,
                    "col": CYAN if self.s4_state == "jump_out" else YELLOW,
                    "timer": 0.2, "max_t": 0.2
                })

            if t >= 1.0:
                self.s4_z_height = 0.0
                self.s4_impact_timer = 0.35
                aoe_radius = 3.0 * SCALE

                if self.s4_state == "jump_out":
                    self.s4_jump_count += 1
                    self.effects.append({
                        "type": "earthshatter_true", "x": self.x, "y": self.y,
                        "r": aoe_radius, "timer": 0.6, "max_t": 0.6
                    })
                    self.spawn_sparks(self.x, self.y, count=26, color=CYAN, speed_min=110, speed_max=310)
                    self.spawn_sparks(self.x, self.y, count=16, color=WHITE, speed_min=90, speed_max=230)

                    jump_out_true_dmg = 1200.0 + (self.lv * 150.0)
                    for e in enemies:
                        if math.hypot(e.x - self.x, e.y - self.y) <= aoe_radius + e.radius:
                            self.deal_damage_to_enemy(e, jump_out_true_dmg, damage_texts, CYAN, is_crit=True,
                                                      force_true=True)
                            e.stun_timer = max(getattr(e, "stun_timer", 0.0), 0.75)

                            existing = next((item for item in self.knocked_up_enemies if item["enemy"] == e), None)
                            if existing:
                                e.y += existing["last_offset"]
                                existing["timer"] = 0.75
                                existing["dur"] = 0.75
                                existing["last_offset"] = 0.0
                            else:
                                self.knocked_up_enemies.append({
                                    "enemy": e, "timer": 0.75, "dur": 0.75,
                                    "height": 58.0, "last_offset": 0.0
                                })

                            self.effects.append({
                                "type": "status_tag", "enemy": e, "kind": "knockup",
                                "timer": 0.75, "max_t": 0.75
                            })

                    self.s4_state = "wait"
                    self.s4_wait_timer = 1.0
                else:
                    self.effects.append({
                        "type": "earthshatter_stun", "x": self.x, "y": self.y,
                        "r": aoe_radius, "timer": 0.6, "max_t": 0.6
                    })
                    self.spawn_sparks(self.x, self.y, count=24, color=YELLOW, speed_min=100, speed_max=280)
                    self.spawn_sparks(self.x, self.y, count=14, color=ORANGE, speed_min=80, speed_max=210)

                    base_ret_dmg = (950 + (self.lv * 300)) * self.get_damage_multiplier()
                    for e in enemies:
                        if math.hypot(e.x - self.x, e.y - self.y) <= aoe_radius + e.radius:
                            self.deal_damage_to_enemy(e, base_ret_dmg, damage_texts, YELLOW, is_crit=True,
                                                      force_true=False)
                            if hasattr(e, "apply_stun"):
                                e.apply_stun(1.5)
                            else:
                                e.stun_timer = max(getattr(e, "stun_timer", 0.0), 1.5)
                            self.effects.append({
                                "type": "status_tag", "enemy": e, "kind": "stun",
                                "timer": 1.5, "max_t": 1.5
                            })

                    self.s4_state = "idle"
                    self.s4_jump_count = 0
                    self.is_leaping = False

        # ================= player.py (ส่วนที่ 4 / 7) =================
        # คำนวณความเร็วเคลื่อนที่ (สกิล 1 เพิ่มความเร็วเคลื่อนที่ 10%)
        speed = self.base_speed * (1.20 if is_low_hp else 1.0)
        if self.s1_active_timer > 0:
            speed *= 1.10
        if self.s2_charging:
            speed *= 0.5

        move_x, move_y = joy_vec[0], joy_vec[1]
        if move_x == 0 and move_y == 0:
            if keys[pygame.K_w]: move_y -= 1
            if keys[pygame.K_s]: move_y += 1
            if keys[pygame.K_a]: move_x -= 1
            if keys[pygame.K_d]: move_x += 1

        self._is_moving = (move_x != 0 or move_y != 0) and (self.s4_state == "idle")
        if self._is_moving:
            length = math.hypot(move_x, move_y)
            self.last_move_dir = (move_x / length, move_y / length)
            self.x += (move_x / length) * speed * dt
            self.y += (move_y / length) * speed * dt
            self.x = max(self.radius, min(WIDTH - self.radius, self.x))
            self.y = max(self.radius, min(HEIGHT - self.radius, self.y))

        self.locked_target = None
        min_dist = self.aa_range
        for e in enemies:
            d = math.hypot(e.x - self.x, e.y - self.y)
            if d <= min_dist:
                min_dist = d
                self.locked_target = e

        if self.s1_active_timer > 0:
            self.sword_angle += 28.0 * dt
        elif self.swing_timer > 0:
            self.swing_timer = max(0.0, self.swing_timer - dt)
            prog = 1.0 - (self.swing_timer / max(0.01, self.swing_dur))
            self.sword_angle = self.swing_start + (self.swing_end - self.swing_start) * prog
        elif self.s2_charging:
            self.sword_angle = self.s2_aim_angle - 1.35
        elif self.s4_state == "idle":
            if self.locked_target is not None:
                self.sword_angle = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
            else:
                self.sword_angle = math.atan2(self.last_move_dir[1], self.last_move_dir[0])

        # สกิล 1: หมุนดาบพายุ (เพิ่มดาเมจแรงขึ้น)
        if self.s1_active_timer > 0:
            self.s1_active_timer -= dt
            self.s1_tick_timer -= dt
            self.s1_heal_timer -= dt

            if self.s1_heal_timer <= 0:
                self.s1_heal_timer += 1.0
                heal_amount = self.max_hp * 0.05
                self.hp = min(self.max_hp, self.hp + heal_amount)
                damage_texts.append(DamageText(self.x, self.y - 15, heal_amount, GREEN))

            if self.s1_tick_timer <= 0:
                self.s1_tick_timer = 0.5
                s1_radius = 3 * SCALE
                base_dmg = 150 + (self.lv * 75)
                final_dmg = base_dmg * self.get_damage_multiplier()

                self.effects.append({
                    "type": "spin_slash", "x": self.x, "y": self.y,
                    "r": s1_radius, "ang": self.sword_angle, "timer": 0.28, "max_t": 0.28
                })

                for e in enemies:
                    if math.hypot(e.x - self.x, e.y - self.y) <= s1_radius + e.radius:
                        self.deal_damage_to_enemy(e, final_dmg, damage_texts, YELLOW)
                        self.spawn_sparks(e.x, e.y, count=5, color=YELLOW)

        # สกิล 2: ปาดดาบจันทร์เสี้ยว (เพิ่มดาเมจแรงขึ้น + บัพ 5 วินาที)
        if self.s2_charging:
            if self.locked_target is not None:
                self.s2_aim_angle = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
            elif joy_vec != (0.0, 0.0):
                self.s2_aim_angle = math.atan2(joy_vec[1], joy_vec[0])
            else:
                self.s2_aim_angle = math.atan2(my - self.y, mx - self.x)

            self.s2_charge_timer -= dt
            if self.s2_charge_timer <= 0:
                self.s2_charging = False
                s2_radius = 4 * SCALE
                base_dmg = 450 + (self.lv * 180)
                final_dmg = base_dmg * self.get_damage_multiplier()

                self.swing_dur = 0.26
                self.swing_timer = 0.26
                self.swing_start = self.s2_aim_angle - math.pi * 0.65
                self.swing_end = self.s2_aim_angle + math.pi * 0.65
                self.effects.append({
                    "type": "wave_slash", "x": self.x, "y": self.y,
                    "ang": self.s2_aim_angle, "r": s2_radius, "timer": 0.42, "max_t": 0.42
                })
                self.spawn_sparks(self.x + math.cos(self.s2_aim_angle) * 60,
                                  self.y + math.sin(self.s2_aim_angle) * 60, count=18, color=ORANGE)
                self.spawn_sparks(self.x + math.cos(self.s2_aim_angle) * 75,
                                  self.y + math.sin(self.s2_aim_angle) * 75, count=12, color=WHITE)

                hit_count = 0
                for e in enemies:
                    dist = math.hypot(e.x - self.x, e.y - self.y)
                    if dist <= s2_radius + e.radius:
                        angle_to_enemy = math.atan2(e.y - self.y, e.x - self.x)
                        diff = (angle_to_enemy - self.s2_aim_angle + math.pi) % (2 * math.pi) - math.pi
                        if abs(diff) <= math.pi / 2:
                            hit_count += 1
                            self.deal_damage_to_enemy(e, final_dmg, damage_texts, ORANGE, is_crit=True)

                if hit_count > 0:
                    self.s2_buff_stacks = min(10, hit_count)
                    self.s2_buff_timer = 5.0

        for eff in self.effects[:]:
            eff["timer"] -= dt
            if eff["timer"] <= 0:
                self.effects.remove(eff)

        for sp in self.sparks[:]:
            sp["x"] += sp["vx"] * dt
            sp["y"] += sp["vy"] * dt
            sp["timer"] -= dt
            if sp["timer"] <= 0:
                self.sparks.remove(sp)

        for img in self.afterimages[:]:
            img["timer"] -= dt
            if img["timer"] <= 0:
                self.afterimages.remove(img)
# ================= player.py (ส่วนที่ 5 / 7) =================
    def basic_attack(self, damage_texts):
        if self.aa_cd <= 0 and self.locked_target is not None and self.s4_state == "idle":
            self.aa_cd = self.aa_base_interval
            base_dmg = 220 + (self.lv * 130)
            final_dmg = base_dmg * self.get_damage_multiplier()
            self.deal_damage_to_enemy(self.locked_target, final_dmg, damage_texts, WHITE)

            ang = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
            self.swing_dur = 0.18
            self.swing_timer = 0.18
            self.swing_start = ang - 0.9
            self.swing_end = ang + 0.9
            self.effects.append({
                "type": "aa_slash",
                "x": self.locked_target.x, "y": self.locked_target.y,
                "ang": ang, "timer": 0.22, "max_t": 0.22
            })
            self.spawn_sparks(self.locked_target.x, self.locked_target.y, count=6, color=CYAN, speed_min=50, speed_max=140)

    def cast_skill_1(self):
        if self.s1_cd <= 0 and self.ep >= 10:
            self.ep -= 10
            self.s1_cd = 6.5
            self.s1_active_timer = 3.0
            self.s1_tick_timer = 0.0
            self.s1_heal_timer = 1.0
            self.check_passive_reset()

    def cast_skill_2(self):
        if self.s2_cd <= 0 and self.ep >= 20 and not self.s2_charging:
            self.ep -= 20
            self.s2_cd = 8.0
            self.s2_charging = True
            self.s2_charge_timer = 0.75
            self.check_passive_reset()

    def cast_skill_3(self, target_pos, enemies, damage_texts):
        if self.s3_cd <= 0 and self.ep >= 35:
            self.ep -= 35
            self.s3_cd = 10.5
            self.s3_aiming = False
            self.s3_dash_timer = 0.4
            self.check_passive_reset()

            mx, my = target_pos
            angle = math.atan2(my - self.y, mx - self.x)
            dash_dist = 5 * SCALE

            start_x, start_y = self.x, self.y
            end_x = max(self.radius, min(WIDTH - self.radius, start_x + math.cos(angle) * dash_dist))
            end_y = max(self.radius, min(HEIGHT - self.radius, start_y + math.sin(angle) * dash_dist))

            for step in (0.25, 0.5, 0.75):
                self.afterimages.append({
                    "x": start_x + (end_x - start_x) * step,
                    "y": start_y + (end_y - start_y) * step,
                    "col": PURPLE, "timer": 0.32, "max_t": 0.32
                })

            self.s3_dash_start = (start_x, start_y)
            self.s3_dash_end = (end_x, end_y)
            self.x, self.y = end_x, end_y

            self.swing_dur = 0.22
            self.swing_timer = 0.22
            self.swing_start = angle - 1.2
            self.swing_end = angle + 1.2
            self.effects.append({
                "type": "dash_slash", "x1": start_x, "y1": start_y,
                "x2": end_x, "y2": end_y, "ang": angle, "timer": 0.42, "max_t": 0.42
            })

            base_dmg = 500 + (self.lv * 110)
            final_dmg = base_dmg * self.get_damage_multiplier()

            steps = 15
            hit_enemies = set()
            for i in range(steps + 1):
                t = i / steps
                px = start_x + (end_x - start_x) * t
                py = start_y + (end_y - start_y) * t
                for e in enemies:
                    if e not in hit_enemies and math.hypot(e.x - px, e.y - py) <= self.radius + e.radius + 15:
                        hit_enemies.add(e)
                        self.deal_damage_to_enemy(e, final_dmg, damage_texts, PURPLE, is_crit=True)

                        # ติดใบ้ 1.5 วินาที + สัญลักษณ์บนหัว 2.0 วินาที (โดนดาเมจแรงขึ้น 25%)
                        if hasattr(e, "apply_silence"):
                            e.apply_silence(1.5)
                        elif hasattr(e, "silence_timer"):
                            e.silence_timer = max(getattr(e, "silence_timer", 0.0), 1.5)

                        found_mark = False
                        for entry in self.s3_marked_enemies:
                            if entry["enemy"] == e:
                                entry["timer"] = 2.0
                                found_mark = True
                                break
                        if not found_mark:
                            self.s3_marked_enemies.append({"enemy": e, "timer": 2.0})

                        self.effects.append({"type": "cross_cut", "x": e.x, "y": e.y, "timer": 0.35, "max_t": 0.35})
                        self.spawn_sparks(e.x, e.y, count=12, color=PURPLE)

    def execute_skill_4(self, target_pos, enemies, damage_texts):
        if self.s4_cd <= 0 and self.ep >= 50 and self.s4_state == "idle":
            self.ep -= 50
            self.s4_cd = 30.0
            self.s4_aiming = False
            self.check_passive_reset()

            tx, ty = target_pos
            max_dist = 12 * SCALE
            dx = tx - self.x
            dy = ty - self.y
            dist = math.hypot(dx, dy)
            if dist > max_dist:
                dest_x = self.x + (dx / dist) * max_dist
                dest_y = self.y + (dy / dist) * max_dist
            else:
                dest_x, dest_y = tx, ty

            dest_x = max(self.radius, min(WIDTH - self.radius, dest_x))
            dest_y = max(self.radius, min(HEIGHT - self.radius, dest_y))

            self.s4_origin = (self.x, self.y)
            self.s4_target = (dest_x, dest_y)
            self.s4_jump_count = 0
            self.s4_wait_timer = 0.0
            self.s4_state = "jump_out"
            self.s4_jump_timer = 0.0
            self.effects.append({
                "type": "jump_arc", "x1": self.x, "y1": self.y,
                "x2": dest_x, "y2": dest_y, "timer": 0.75, "max_t": 0.75
            })
# ================= player.py (ส่วนที่ 6 / 7) =================
    def _draw_knight_sword(self, surface, hand_x, hand_y, angle, blade_len=56, glow_col=None):
        cos_a, sin_a = math.cos(angle), math.sin(angle)
        perp = angle + math.pi / 2
        cp, sp = math.cos(perp), math.sin(perp)

        pommel = (hand_x - cos_a * 12, hand_y - sin_a * 12)
        pygame.draw.line(surface, (110, 70, 35), pommel, (hand_x, hand_y), 5)
        pygame.draw.circle(surface, YELLOW, (int(pommel[0]), int(pommel[1])), 4)

        tip = (hand_x + cos_a * blade_len, hand_y + sin_a * blade_len)
        if glow_col:
            pygame.draw.line(surface, glow_col, (hand_x, hand_y), tip, 11)

        b_left = (hand_x + cos_a * 4 + cp * 5, hand_y + sin_a * 4 + sp * 5)
        b_right = (hand_x + cos_a * 4 - cp * 5, hand_y + sin_a * 4 - sp * 5)
        pygame.draw.polygon(surface, (185, 210, 235), [b_left, tip, b_right])
        pygame.draw.line(surface, WHITE, (hand_x + cos_a * 4, hand_y + sin_a * 4), tip, 2)

        g1 = (hand_x + cp * 12, hand_y + sp * 12)
        g2 = (hand_x - cp * 12, hand_y - sp * 12)
        pygame.draw.line(surface, YELLOW, g1, g2, 5)

    def _draw_debuff_icons(self, surface):
        # วาดสัญลักษณ์ใบ้ + โดนดาเมจแรงขึ้น 25% เหนือหัวศัตรูที่โดนสกิล 3
        for entry in self.s3_marked_enemies:
            e = entry["enemy"]
            if e.hp <= 0:
                continue
            cx, cy = int(e.x), int(e.y - e.radius - 26)
            pulse = 1.0 + 0.12 * math.sin(self.anim_time * 14.0)
            r = int(12 * pulse)

            pygame.draw.circle(surface, (45, 10, 65), (cx, cy), r + 2)
            pygame.draw.circle(surface, PURPLE, (cx, cy), r, 2)
            pygame.draw.line(surface, WHITE, (cx - 6, cy - 6), (cx + 6, cy + 6), 3)
            pygame.draw.line(surface, WHITE, (cx - 6, cy + 6), (cx + 6, cy - 6), 3)
            pygame.draw.polygon(surface, ORANGE, [(cx, cy - r - 9), (cx - 5, cy - r - 2), (cx + 5, cy - r - 2)])

        # วาดสัญลักษณ์ยกลอยและสตั้นเหนือหัวศัตรูจากสกิล 4
        for eff in self.effects:
            if eff["type"] == "status_tag":
                e = eff["enemy"]
                if e.hp <= 0:
                    continue
                cx, cy = int(e.x), int(e.y - e.radius - 24)
                if eff["kind"] == "knockup":
                    for i in range(2):
                        off_y = int(((self.anim_time * 40 + i * 8) % 14))
                        pygame.draw.line(surface, CYAN, (cx - 7, cy - off_y), (cx, cy - 7 - off_y), 3)
                        pygame.draw.line(surface, CYAN, (cx + 7, cy - off_y), (cx, cy - 7 - off_y), 3)
                elif eff["kind"] == "stun":
                    orbit_r = 12
                    pygame.draw.ellipse(surface, YELLOW, (cx - orbit_r, cy - 4, orbit_r * 2, 8), 2)
                    for k in range(3):
                        ang = self.anim_time * 7.0 + k * (2 * math.pi / 3)
                        sx = cx + int(math.cos(ang) * orbit_r)
                        sy = cy + int(math.sin(ang) * 4)
                        pygame.draw.circle(surface, WHITE, (sx, sy), 3)

    def _draw_skill_effects(self, surface):
        for img in self.afterimages:
            ratio = max(0.0, img["timer"] / img["max_t"])
            r = max(4, int(self.radius * ratio))
            pygame.draw.circle(surface, img["col"], (int(img["x"]), int(img["y"])), r, 2)

        for eff in self.effects:
            ratio = max(0.0, eff["timer"] / eff.get("max_t", 0.3))
            etype = eff["type"]

            if etype == "passive_reset":
                cx, cy = int(eff["x"]), int(eff["y"])
                r = int(eff["r"] * (1.4 - 0.5 * ratio))
                pygame.draw.circle(surface, CYAN, (cx, cy), r, max(1, int(5 * ratio)))
                pygame.draw.circle(surface, WHITE, (cx, cy), int(r * 0.7), max(1, int(3 * ratio)))

            elif etype == "aa_slash":
                r = 38
                rect = pygame.Rect(int(eff["x"] - r), int(eff["y"] - r), r * 2, r * 2)
                sa = -eff["ang"] - 1.1
                ea = -eff["ang"] + 1.1
                pygame.draw.arc(surface, CYAN, rect, sa, ea, max(2, int(8 * ratio)))
                pygame.draw.arc(surface, WHITE, rect, sa + 0.2, ea - 0.2, max(1, int(4 * ratio)))

            elif etype == "spin_slash":
                cx, cy = int(eff["x"]), int(eff["y"])
                r = int(eff["r"] * (1.05 - 0.1 * ratio))
                rect = pygame.Rect(cx - r, cy - r, r * 2, r * 2)
                for k in range(3):
                    sa = -eff["ang"] + k * (2 * math.pi / 3)
                    pygame.draw.arc(surface, YELLOW, rect, sa, sa + 1.3, max(2, int(7 * ratio)))
                    pygame.draw.arc(surface, WHITE, rect, sa + 0.2, sa + 1.1, max(1, int(3 * ratio)))

            elif etype == "wave_slash":
                expand = 1.0 + (1.0 - ratio) * 0.28
                for mult_r, col, thick in [(1.05, ORANGE, 12), (0.92, YELLOW, 8), (0.78, WHITE, 5), (0.62, CYAN, 2)]:
                    r = int(eff["r"] * mult_r * expand)
                    rect = pygame.Rect(int(eff["x"] - r), int(eff["y"] - r), r * 2, r * 2)
                    sa = -eff["ang"] - math.pi / 2
                    ea = -eff["ang"] + math.pi / 2
                    pygame.draw.arc(surface, col, rect, sa, ea, max(1, int(thick * ratio)))

            elif etype == "dash_slash":
                pygame.draw.line(surface, PURPLE, (eff["x1"], eff["y1"]), (eff["x2"], eff["y2"]), max(2, int(24 * ratio)))
                pygame.draw.line(surface, WHITE, (eff["x1"], eff["y1"]), (eff["x2"], eff["y2"]), max(1, int(8 * ratio)))
                for step in (0.25, 0.5, 0.75):
                    gx = eff["x1"] + (eff["x2"] - eff["x1"]) * step
                    gy = eff["y1"] + (eff["y2"] - eff["y1"]) * step
                    pygame.draw.circle(surface, (170, 80, 240), (int(gx), int(gy)), int(self.radius * ratio), 2)

            elif etype == "cross_cut":
                cx, cy = int(eff["x"]), int(eff["y"])
                sz = int(30 * (1.2 - 0.3 * ratio))
                w_line = max(1, int(5 * ratio))
                pygame.draw.line(surface, PURPLE, (cx - sz, cy - sz), (cx + sz, cy + sz), w_line + 2)
                pygame.draw.line(surface, WHITE, (cx - sz, cy - sz), (cx + sz, cy + sz), w_line)
                pygame.draw.line(surface, PURPLE, (cx - sz, cy + sz), (cx + sz, cy - sz), w_line + 2)
                pygame.draw.line(surface, WHITE, (cx - sz, cy + sz), (cx + sz, cy - sz), w_line)
# ================= player.py (ส่วนที่ 7 / 7) =================
            elif etype == "jump_arc":
                pts = []
                for i in range(17):
                    t = i / 16.0
                    px = eff["x1"] + (eff["x2"] - eff["x1"]) * t
                    py = eff["y1"] + (eff["y2"] - eff["y1"]) * t - math.sin(t * math.pi) * 95.0
                    pts.append((int(px), int(py)))
                if len(pts) >= 2:
                    pygame.draw.lines(surface, CYAN, False, pts, max(1, int(4 * ratio)))

            elif etype == "earthshatter_true":
                cx, cy = int(eff["x"]), int(eff["y"])
                r1 = int(eff["r"] * (1.18 - 0.42 * ratio))
                r2 = int(eff["r"] * 0.75 * (1.2 - 0.45 * ratio))
                pygame.draw.circle(surface, CYAN, (cx, cy), r1, max(2, int(11 * ratio)))
                pygame.draw.circle(surface, WHITE, (cx, cy), r2, max(1, int(6 * ratio)))
                for k in range(10):
                    crack_a = k * (math.pi / 5) + 0.15
                    in_p = (cx + math.cos(crack_a) * 16, cy + math.sin(crack_a) * 16)
                    out_p = (cx + math.cos(crack_a) * (r1 * 0.94), cy + math.sin(crack_a) * (r1 * 0.94))
                    pygame.draw.line(surface, CYAN, in_p, out_p, max(2, int(6 * ratio)))
                    pygame.draw.line(surface, WHITE, in_p, out_p, max(1, int(2 * ratio)))

            elif etype == "earthshatter_stun":
                cx, cy = int(eff["x"]), int(eff["y"])
                r1 = int(eff["r"] * (1.15 - 0.4 * ratio))
                r2 = int(eff["r"] * 0.68 * (1.2 - 0.45 * ratio))
                pygame.draw.circle(surface, YELLOW, (cx, cy), r1, max(2, int(10 * ratio)))
                pygame.draw.circle(surface, ORANGE, (cx, cy), r2, max(1, int(6 * ratio)))
                for k in range(8):
                    crack_a = k * (math.pi / 4)
                    in_p = (cx + math.cos(crack_a) * 18, cy + math.sin(crack_a) * 18)
                    out_p = (cx + math.cos(crack_a) * (r1 * 0.92), cy + math.sin(crack_a) * (r1 * 0.92))
                    pygame.draw.line(surface, YELLOW, in_p, out_p, max(2, int(5 * ratio)))

        for sp in self.sparks:
            ratio = max(0.0, sp["timer"] / sp["max_t"])
            pygame.draw.circle(surface, sp["col"], (int(sp["x"]), int(sp["y"])), max(1, int(sp["r"] * ratio)))

    def draw(self, surface, mouse_pos):
        mx, my = mouse_pos
        pygame.draw.circle(surface, (45, 45, 55), (int(self.x), int(self.y)), self.aa_range, 1)

        # วาดเงาบนพื้นใต้ตัวศัตรูที่กำลังถูกยกลอย
        for ku in getattr(self, "knocked_up_enemies", []):
            e = ku["enemy"]
            if e.hp > 0 and ku["last_offset"] > 0:
                ground_y = int(e.y + ku["last_offset"] + e.radius * 0.6)
                sh_r = max(8, int(e.radius * (1.0 - ku["last_offset"] / 120.0)))
                pygame.draw.ellipse(surface, (18, 18, 25), (int(e.x - sh_r), ground_y - sh_r // 2, sh_r * 2, sh_r))

        self._draw_skill_effects(surface)
        self._draw_debuff_icons(surface)

        # ออร่าบัพ True Damage + โบนัสดาเมจ 5 วินาทีจากสกิล 2
        if self.s2_buff_timer > 0:
            aura_r = int(self.radius + 10 + 3 * math.sin(self.anim_time * 12.0))
            pygame.draw.circle(surface, ORANGE, (int(self.x), int(self.y)), aura_r, 2)
            pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y)), aura_r - 4, 1)

        if self.s2_charging:
            s2_r = 4 * SCALE
            rect = pygame.Rect(self.x - s2_r, self.y - s2_r, s2_r * 2, s2_r * 2)
            start_ang = -self.s2_aim_angle - math.pi / 2
            end_ang = -self.s2_aim_angle + math.pi / 2
            pygame.draw.arc(surface, ORANGE, rect, start_ang, end_ang, 4)
            p1 = (self.x + math.cos(self.s2_aim_angle - math.pi / 2) * s2_r,
                  self.y + math.sin(self.s2_aim_angle - math.pi / 2) * s2_r)
            p2 = (self.x + math.cos(self.s2_aim_angle + math.pi / 2) * s2_r,
                  self.y + math.sin(self.s2_aim_angle + math.pi / 2) * s2_r)
            pygame.draw.line(surface, ORANGE, (self.x, self.y), p1, 2)
            pygame.draw.line(surface, ORANGE, (self.x, self.y), p2, 2)

        if getattr(self, "s3_aiming", False):
            dash_dist = 5 * SCALE
            ang = math.atan2(my - self.y, mx - self.x)
            end_x = max(self.radius, min(WIDTH - self.radius, self.x + math.cos(ang) * dash_dist))
            end_y = max(self.radius, min(HEIGHT - self.radius, self.y + math.sin(ang) * dash_dist))
            pygame.draw.line(surface, PURPLE, (int(self.x), int(self.y)), (int(end_x), int(end_y)), 4)
            pygame.draw.circle(surface, PURPLE, (int(end_x), int(end_y)), self.radius + 6, 2)

        if self.s4_aiming:
            max_r = 12 * SCALE
            pygame.draw.circle(surface, CYAN, (int(self.x), int(self.y)), max_r, 1)
            dx = mx - self.x
            dy = my - self.y
            dist = math.hypot(dx, dy)
            aim_x = self.x + (dx / dist) * max_r if dist > max_r else mx
            aim_y = self.y + (dy / dist) * max_r if dist > max_r else my
            pygame.draw.circle(surface, CYAN, (int(aim_x), int(aim_y)), int(3.0 * SCALE), 2)

        if self.s1_active_timer > 0:
            s1_r = int(3 * SCALE)
            pygame.draw.circle(surface, YELLOW, (int(self.x), int(self.y)), s1_r, 3)
            pygame.draw.circle(surface, ORANGE, (int(self.x), int(self.y)), int(s1_r * 0.72), 2)
            for i in range(4):
                ang = self.sword_angle + (i * math.pi / 2)
                arc_rect = pygame.Rect(int(self.x - s1_r), int(self.y - s1_r), s1_r * 2, s1_r * 2)
                pygame.draw.arc(surface, WHITE, arc_rect, -ang, -ang + 0.75, 4)

        # วาดเงาบนพื้นตอนกระโดดสกิล 4
        if self.s4_z_height > 0:
            shadow_r = max(8, int(self.radius * (1.0 - self.s4_z_height / 180.0)))
            pygame.draw.ellipse(surface, (20, 20, 28), (int(self.x - shadow_r), int(self.y - shadow_r // 2), shadow_r * 2, shadow_r))

        atk_prog = 1.0 - (self.swing_timer / max(0.01, self.swing_dur)) if self.swing_timer > 0 else 0.0
        pose = (
            "spin" if self.s1_active_timer > 0 else
            "charge" if self.s2_charging else
            "dash" if self.s3_dash_timer > 0 else
            "ult" if (self.s4_impact_timer > 0 or self.s4_state != "idle") else None
        )

        orig_y = self.y
        self.y = orig_y - self.s4_z_height
        draw_chibi_hero_model(
            surface, self, "KAELEN", self.sword_angle,
            is_moving=getattr(self, "_is_moving", False),
            attack_prog=atk_prog, skill_pose=pose
        )
        self.y = orig_y

        if self.locked_target is not None:
            tx, ty = int(self.locked_target.x), int(self.locked_target.y)
            pygame.draw.circle(surface, YELLOW, (tx, ty), self.locked_target.radius + 6, 2)

        if self.stacks > 0:
            stack_col = CYAN if self.stacks >= 5 else YELLOW
            stack_txt = font_md.render(f"Passive: {self.stacks}/5", True, stack_col)
            surface.blit(stack_txt, (self.x - stack_txt.get_width() // 2, self.y - 48 - self.s4_z_height))

        if self.s2_buff_timer > 0:
            buff_pct = self.s2_buff_stacks * 5
            buff_txt = font_md.render(f"TRUE DMG +{buff_pct}% ({self.s2_buff_timer:.1f}s)", True, ORANGE)
            surface.blit(buff_txt, (self.x - buff_txt.get_width() // 2, self.y - 68 - self.s4_z_height))
