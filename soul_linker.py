# ================= soul_linker.py (ส่วนที่ 1 / 7) =================
import pygame
import math
import random
from settings import *
from hero_bridge import HeroBridgeMixin
from hero_model_system import draw_chibi_hero_model

UNIT_PX = 45

class SoulLinker(HeroBridgeMixin):
    def __init__(self, x, y, tree_dmg_bonus=0.0, tree_hp_bonus=0.0):
        self.name = "Soul Linker"
        self.role = "SUPPORT / MAGE"
        self.level = 1
        self.x = float(x)
        self.y = float(y)
        self.radius = 20
        self.color = (165, 95, 245)

        self.max_hp = 680
        self.hp = self.max_hp
        self.shield = 0.0
        self.max_shield = 0.0
        self.max_ep = 130
        self.ep = self.max_ep
        self.speed = 3.2

        self.atk_cd = 0.0
        self.cd = [0.0, 0.0, 0.0, 0.0]
        self.max_cd = [10.0, 6.0, 5.0, 25.0]
        self.ep_cost = [20, 20, 20, 50]

        self.facing_angle = 0.0
        self.passive_timer = 0.0
        self.aura_radius = 280.0

        self.s1_target = None
        self.s1_is_enemy = False
        self.s1_berserk_timer = 0.0
        self.s1_minion_prev_hp = None

        self.s2_target = None
        self.s2_is_enemy = False
        self.s2_evasion_timer = 0.0
        self.s2_minion_prev_hp = None

        self.s3_links = []
        self.s3_tick = 0.0

        self.wave_time = 0.0
        self.orb_flow = 0.0
        self.beams = []
        self.ritual_rings = []
        self.particles = []
        self._setup_bridge(tree_dmg_bonus, tree_hp_bonus, (20, 20, 20, 50))
# ================= soul_linker.py (ส่วนที่ 2 / 7) =================
    def _get_lv(self):
        return getattr(self, "lv", getattr(self, "level", 1))

    def spawn_soul_particles(self, x, y, count=12, color=(210, 150, 255), speed=150):
        for _ in range(count):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(speed * 0.35, speed)
            self.particles.append({
                "x": x, "y": y, "vx": math.cos(ang) * spd, "vy": math.sin(ang) * spd,
                "size": random.randint(2, 5), "color": color, "timer": random.uniform(0.3, 0.65)
            })

    def _apply_link_passive_trigger(self, unit, is_enemy):
        if not unit:
            return
        if not is_enemy:
            max_m = getattr(unit, "max_hp", unit.hp)
            unit.hp = min(max_m, unit.hp + max_m * 0.15)
            self.spawn_soul_particles(unit.x, unit.y, 10, (110, 255, 175), 140)
        else:
            dmg = (200.0 + self._get_lv() * 40.0) * (1.0 + self.tree_dmg_bonus)
            if hasattr(unit, "take_damage"):
                unit.take_damage(dmg)
            else:
                unit.hp -= dmg
            self.spawn_soul_particles(unit.x, unit.y, 10, (255, 110, 150), 150)

    def update_passive(self, dt, minions):
        # ระบบโล่สีขาวถาวร (Permanent Shield) รับดาเมจแทนเลือดจริง และไม่ลดลงตามเวลา
        if getattr(self, "shield", 0.0) > 0:
            prev_hp = getattr(self, "_prev_linker_hp", self.hp)
            if self.hp < prev_hp:
                dmg_taken = prev_hp - self.hp
                absorbed = min(self.shield, dmg_taken)
                self.shield -= absorbed
                self.hp = min(self.max_hp, self.hp + absorbed)
        self._prev_linker_hp = self.hp
        for m in minions:
            if getattr(m, "hp", 0) > 0:
                dist = math.hypot(m.x - self.x, m.y - self.y)
                if dist <= self.aura_radius:
                    if not hasattr(m, "_linker_base_spd"):
                        m._linker_base_spd = getattr(m, "speed", 180.0)
                    m.speed = m._linker_base_spd * 1.30
                else:
                    if hasattr(m, "_linker_base_spd"):
                        m.speed = m._linker_base_spd

        self.passive_timer += dt
        if self.passive_timer >= 3.0:
            self.passive_timer -= 3.0
            self_heal = 150.0 + (self.max_hp * 0.05)
            self.hp = min(self.max_hp, self.hp + self_heal)
            self.ritual_rings.append({"x": self.x, "y": self.y, "r": self.aura_radius, "color": (110, 255, 175), "timer": 0.45, "max_t": 0.45})
            self.spawn_soul_particles(self.x, self.y, 14, (120, 255, 170), 140)

            for m in minions:
                if getattr(m, "hp", 0) > 0 and math.hypot(m.x - self.x, m.y - self.y) <= self.aura_radius:
                    max_m_hp = getattr(m, "max_hp", m.hp)
                    m_heal = 150.0 + (max_m_hp * 0.05)
                    m.hp = min(max_m_hp, m.hp + m_heal)
                    self.beams.append({"x1": self.x, "y1": self.y, "x2": m.x, "y2": m.y,
                                       "color": (110, 255, 175), "w": 4, "timer": 0.30})
                    self.spawn_soul_particles(m.x, m.y, 10, (120, 255, 170), 120)
# ================= soul_linker.py (ส่วนที่ 3 / 7) =================
    def basic_attack(self, tx, ty, enemies):
        if self.atk_cd > 0:
            return
        self.atk_cd = 0.85
        self.facing_angle = math.atan2(ty - self.y, tx - self.x)
        target, min_d = None, 65.0
        for e in enemies:
            if getattr(e, "hp", 0) > 0:
                d = math.hypot(e.x - tx, e.y - ty)
                if d <= min_d:
                    min_d, target = d, e
        if target:
            dmg = (140 + self._get_lv() * 40) * (1.0 + self.tree_dmg_bonus)
            target.hp -= dmg
            tip_x = self.x + math.cos(self.facing_angle) * 28
            tip_y = self.y + math.sin(self.facing_angle) * 28
            self.beams.append({"x1": tip_x, "y1": tip_y, "x2": target.x, "y2": target.y,
                               "color": (215, 140, 255), "w": 7, "timer": 0.24})
            self.ritual_rings.append({"x": target.x, "y": target.y, "r": 32, "color": (225, 150, 255), "timer": 0.25, "max_t": 0.25})
            self.spawn_soul_particles(target.x, target.y, 10, (220, 160, 255), 150)

    def _find_nearest_unit(self, tx, ty, enemies, minions, max_snap=100.0):
        best_unit, is_enemy, best_d = None, False, max_snap
        for e in enemies:
            if getattr(e, "hp", 0) > 0:
                d = math.hypot(e.x - tx, e.y - ty)
                if d < best_d:
                    best_unit, is_enemy, best_d = e, True, d
        for m in minions:
            if getattr(m, "hp", 0) > 0:
                d = math.hypot(m.x - tx, m.y - ty)
                if d < best_d:
                    best_unit, is_enemy, best_d = m, False, d
        return best_unit, is_enemy

    def cast_skill_1(self, tx, ty, enemies, minions):
        if self.cd[0] > 0 or self.ep < self.ep_cost[0]:
            return
        unit, is_enemy = self._find_nearest_unit(tx, ty, enemies, minions)
        if not unit:
            return
        self.ep -= self.ep_cost[0]
        self.cd[0] = self.max_cd[0]
        self.s1_target = unit
        self.s1_is_enemy = is_enemy

        self._apply_link_passive_trigger(unit, is_enemy)
        col = (255, 65, 65) if is_enemy else (255, 215, 70)
        self.ritual_rings.append({"x": unit.x, "y": unit.y, "r": 50, "color": col, "timer": 0.45, "max_t": 0.45})

        if is_enemy:
            self.s1_berserk_timer = 3.0
            unit.berserk_timer = 3.0
            unit.dmg_mult = 1.50
            self.spawn_soul_particles(unit.x, unit.y, 18, (255, 60, 60), 180)
        else:
            unit.atk_speed_mult = 2.20
            unit._z_link_hit_count = 0
            unit._z_link_atk_cd_prev = getattr(unit, "atk_cd", getattr(unit, "attack_cd", 0.0))
            self.spawn_soul_particles(unit.x, unit.y, 18, (255, 220, 80), 180)
# ================= soul_linker.py (ส่วนที่ 4 / 7) =================
    def cast_skill_2(self, tx, ty, enemies, minions):
        if self.cd[1] > 0 or self.ep < self.ep_cost[1]:
            return
        unit, is_enemy = self._find_nearest_unit(tx, ty, enemies, minions)
        if not unit:
            return
        self.ep -= self.ep_cost[1]
        self.cd[1] = self.max_cd[1]
        self.s2_target = unit
        self.s2_is_enemy = is_enemy

        self._apply_link_passive_trigger(unit, is_enemy)
        col = (110, 210, 255) if is_enemy else (95, 255, 195)
        self.ritual_rings.append({"x": unit.x, "y": unit.y, "r": 50, "color": col, "timer": 0.45, "max_t": 0.45})

        if is_enemy:
            unit.armor_mult = 0.30
            unit.freeze_timer = max(getattr(unit, "freeze_timer", 0.0), 2.5)
            unit.stun_timer = max(getattr(unit, "stun_timer", 0.0), 2.5)
            if hasattr(unit, "apply_freeze"):
                unit.apply_freeze(2.5)
            self.spawn_soul_particles(unit.x, unit.y, 18, (110, 220, 255), 170)
        else:
            unit.bonus_armor = getattr(unit, "bonus_armor", 0) + 1000
            if hasattr(unit, "phys_def"):
                unit.phys_def += 1000
            if hasattr(unit, "mag_def"):
                unit.mag_def += 1000
            self.s2_evasion_timer = 4.0
            self.s2_minion_prev_hp = unit.hp
            # มอบโล่สีขาว 30% Max HP ให้ Soul Linker และมินเนียนเป้าหมาย
            self.max_shield = self.max_hp * 0.30
            self.shield = self.max_shield
            unit.shield = getattr(unit, "shield", 0.0) + getattr(unit, "max_hp", unit.hp) * 0.30
            self.spawn_soul_particles(unit.x, unit.y, 18, (95, 255, 195), 170)

    def cast_skill_3(self, tx, ty, enemies, minions):
        if self.cd[2] > 0 or self.ep < self.ep_cost[2]:
            return
        unit, is_enemy = self._find_nearest_unit(tx, ty, enemies, minions)
        if not unit:
            return
        for item in self.s3_links:
            if item.get("unit") is unit:
                return

        self.ep -= self.ep_cost[2]
        self.cd[2] = self.max_cd[2]
        if len(self.s3_links) >= 2:
            self.s3_links.pop(0)
        self.s3_links.append({"unit": unit, "is_enemy": is_enemy})

        self._apply_link_passive_trigger(unit, is_enemy)
        self.ritual_rings.append({"x": unit.x, "y": unit.y, "r": 52, "color": (255, 225, 90), "timer": 0.45, "max_t": 0.45})
        self.spawn_soul_particles(unit.x, unit.y, 18, (255, 225, 90), 180)
# ================= soul_linker.py (ส่วนที่ 5 / 7) =================
    def can_cast_ult(self):
        self.s3_links = [lk for lk in self.s3_links if getattr(lk.get("unit"), "hp", 0) > 0]
        return len(self.s3_links) >= 1

    def cast_skill_4(self):
        if self.cd[3] > 0 or self.ep < self.ep_cost[3] or not self.can_cast_ult():
            return
        self.ep -= self.ep_cost[3]
        self.cd[3] = self.max_cd[3]

        linked_minions = [lk["unit"] for lk in self.s3_links if not lk["is_enemy"] and getattr(lk["unit"], "hp", 0) > 0]
        linked_enemies = [lk["unit"] for lk in self.s3_links if lk["is_enemy"] and getattr(lk["unit"], "hp", 0) > 0]

        m_cnt = len(linked_minions)
        e_cnt = len(linked_enemies)
        self.ritual_rings.append({"x": self.x, "y": self.y, "r": 100, "color": (255, 215, 80), "timer": 0.65, "max_t": 0.65})

        def _deal_pct_dmg(enemy_u, pct):
            raw_dmg = getattr(enemy_u, "max_hp", enemy_u.hp) * pct
            max_cap = 6000.0 + (self._get_lv() * 1500.0)
            final_dmg = min(raw_dmg, max_cap) * (1.0 + self.tree_dmg_bonus)
            if hasattr(enemy_u, "take_damage"):
                enemy_u.take_damage(final_dmg)
            else:
                enemy_u.hp -= final_dmg
            self.beams.append({"x1": self.x, "y1": self.y, "x2": enemy_u.x, "y2": enemy_u.y, "color": (255, 55, 95), "w": 13, "timer": 0.6})
            self.ritual_rings.append({"x": enemy_u.x, "y": enemy_u.y, "r": 68, "color": (255, 55, 95), "timer": 0.55, "max_t": 0.55})
            self.spawn_soul_particles(enemy_u.x, enemy_u.y, 26, (255, 65, 105), 220)

        def _heal_pct_minion(minion_u, pct):
            max_m = getattr(minion_u, "max_hp", minion_u.hp)
            minion_u.hp = min(max_m, minion_u.hp + max_m * pct)
            self.beams.append({"x1": self.x, "y1": self.y, "x2": minion_u.x, "y2": minion_u.y, "color": (95, 255, 165), "w": 13, "timer": 0.6})
            self.ritual_rings.append({"x": minion_u.x, "y": minion_u.y, "r": 68, "color": (95, 255, 165), "timer": 0.55, "max_t": 0.55})
            self.spawn_soul_particles(minion_u.x, minion_u.y, 26, (105, 255, 175), 220)

        if m_cnt == 1 and e_cnt == 0:
            _heal_pct_minion(linked_minions[0], 0.40)
        elif m_cnt == 2 and e_cnt == 0:
            for m in linked_minions:
                _heal_pct_minion(m, 0.25)
        elif e_cnt == 1 and m_cnt == 0:
            _deal_pct_dmg(linked_enemies[0], 0.60)
        elif e_cnt == 2 and m_cnt == 0:
            for e in linked_enemies:
                _deal_pct_dmg(e, 0.35)
        elif e_cnt == 1 and m_cnt == 1:
            _deal_pct_dmg(linked_enemies[0], 0.40)
            _heal_pct_minion(linked_minions[0], 0.30)
# ================= soul_linker.py (ส่วนที่ 6 / 7) =================
    def update(self, dt, keys, enemies, minions, width=1200, height=800):
        self.atk_cd = max(0.0, self.atk_cd - dt)
        for i in range(4):
            self.cd[i] = max(0.0, self.cd[i] - dt)
        self.wave_time += dt * 8.5
        self.orb_flow = (self.orb_flow + 1.4 * dt) % 1.0
        self.update_passive(dt, minions)

        mx, my = pygame.mouse.get_pos()
        self.facing_angle = math.atan2(my - self.y, mx - self.x)

        dx = keys[pygame.K_d] - keys[pygame.K_a]
        dy = keys[pygame.K_s] - keys[pygame.K_w]
        self._is_moving = (dx != 0 or dy != 0)
        if self._is_moving:
            n = math.hypot(dx, dy)
            self.x = max(self.radius, min(width - self.radius, self.x + (dx / n) * self.speed))
            self.y = max(self.radius, min(height - self.radius, self.y + (dy / n) * self.speed))

        max_tether = 580.0

        if self.s1_target:
            if getattr(self.s1_target, "hp", 0) <= 0 or math.hypot(self.s1_target.x - self.x, self.s1_target.y - self.y) > max_tether:
                if self.s1_is_enemy:
                    self.s1_target.dmg_mult = 1.0
                    self.s1_target.berserk_timer = 0.0
                else:
                    self.s1_target.atk_speed_mult = 1.0
                self.s1_target = None
            else:
                if self.s1_is_enemy:
                    if self.s1_berserk_timer > 0:
                        self.s1_berserk_timer = max(0.0, self.s1_berserk_timer - dt)
                        self.s1_target.berserk_timer = self.s1_berserk_timer
                        self.s1_target.dmg_mult = 1.50
                        other_e = None
                        best_ed = 450.0
                        for oe in enemies:
                            if oe is not self.s1_target and getattr(oe, "hp", 0) > 0:
                                d_oe = math.hypot(oe.x - self.s1_target.x, oe.y - self.s1_target.y)
                                if d_oe < best_ed:
                                    best_ed, other_e = d_oe, oe
                        if other_e:
                            ang_b = math.atan2(other_e.y - self.s1_target.y, other_e.x - self.s1_target.x)
                            b_spd = getattr(self.s1_target, "speed", 120.0) * 1.35
                            self.s1_target.x += math.cos(ang_b) * b_spd * dt
                            self.s1_target.y += math.sin(ang_b) * b_spd * dt
                            if best_ed <= (getattr(self.s1_target, "radius", 20) + getattr(other_e, "radius", 20) + 12):
                                self.s1_target._berserk_hit_cd = getattr(self.s1_target, "_berserk_hit_cd", 0.0) - dt
                                if self.s1_target._berserk_hit_cd <= 0:
                                    self.s1_target._berserk_hit_cd = 0.55
                                    b_dmg = getattr(self.s1_target, "damage", 35.0) * 1.50
                                    other_e.hp -= b_dmg
                                    self.spawn_soul_particles(other_e.x, other_e.y, 8, (255, 65, 65), 150)
                    else:
                        self.s1_target.dmg_mult = 0.40
                else:
                    cur_cd = getattr(self.s1_target, "atk_cd", getattr(self.s1_target, "attack_cd", 0.0))
                    prev_cd = getattr(self.s1_target, "_z_link_atk_cd_prev", 0.0)
                    if cur_cd > prev_cd + 0.05:
                        self.s1_target._z_link_hit_count = getattr(self.s1_target, "_z_link_hit_count", 0) + 1
                        if self.s1_target._z_link_hit_count % 3 == 0:
                            nearest_e, min_ed = None, 320.0
                            for e in enemies:
                                if getattr(e, "hp", 0) > 0:
                                    d_e = math.hypot(e.x - self.s1_target.x, e.y - self.s1_target.y)
                                    if d_e < min_ed:
                                        min_ed, nearest_e = d_e, e
                            if nearest_e:
                                m_dmg = getattr(self.s1_target, "damage", getattr(self.s1_target, "dmg", 60.0)) * 1.50
                                nearest_e.hp -= m_dmg
                                self.ritual_rings.append({"x": nearest_e.x, "y": nearest_e.y, "r": 38, "color": (255, 215, 60), "timer": 0.3, "max_t": 0.3})
                                self.spawn_soul_particles(nearest_e.x, nearest_e.y, 12, (255, 225, 80), 170)
                    self.s1_target._z_link_atk_cd_prev = cur_cd

        if self.s2_target:
            if getattr(self.s2_target, "hp", 0) <= 0 or math.hypot(self.s2_target.x - self.x, self.s2_target.y - self.y) > max_tether:
                if self.s2_is_enemy:
                    self.s2_target.armor_mult = 1.0
                self.s2_target = None
            elif not self.s2_is_enemy and self.s2_evasion_timer > 0:
                self.s2_evasion_timer = max(0.0, self.s2_evasion_timer - dt)
                prev_m_hp = getattr(self, "s2_minion_prev_hp", self.s2_target.hp)
                if self.s2_target.hp < prev_m_hp:
                    lost_hp = prev_m_hp - self.s2_target.hp
                    if random.random() < 0.50:
                        self.s2_target.hp = min(getattr(self.s2_target, "max_hp", prev_m_hp), self.s2_target.hp + lost_hp)
                        self.spawn_soul_particles(self.s2_target.x, self.s2_target.y, 8, (140, 245, 255), 140)
                self.s2_minion_prev_hp = self.s2_target.hp

        self.s3_links = [lk for lk in self.s3_links if getattr(lk["unit"], "hp", 0) > 0 and math.hypot(lk["unit"].x - self.x, lk["unit"].y - self.y) <= max_tether]
        if self.s3_links:
            self.s3_tick += dt
            if self.s3_tick >= 0.5:
                self.s3_tick -= 0.5
                for lk in self.s3_links:
                    u = lk["unit"]
                    if lk["is_enemy"]:
                        dot_dmg = (75.0 + self._get_lv() * 15.0) * (1.0 + self.tree_dmg_bonus)
                        u.hp -= dot_dmg
                        self.spawn_soul_particles(u.x, u.y, 6, (255, 90, 120), 130)
                    else:
                        max_m = getattr(u, "max_hp", u.hp)
                        u.hp = min(max_m, u.hp + 200.0)
                        self.spawn_soul_particles(u.x, u.y, 6, (100, 255, 165), 130)

        for b in self.beams[:]:
            b["timer"] -= dt
            if b["timer"] <= 0:
                self.beams.remove(b)
        for rg in self.ritual_rings[:]:
            rg["timer"] -= dt
            if rg["timer"] <= 0:
                self.ritual_rings.remove(rg)
        for pt in self.particles[:]:
            pt["x"] += pt["vx"] * dt
            pt["y"] += pt["vy"] * dt
            pt["timer"] -= dt
            if pt["timer"] <= 0:
                self.particles.remove(pt)
# ================= soul_linker.py (ส่วนที่ 7 / 7) =================
    def _draw_wave_tether(self, screen, x1, y1, x2, y2, color, width=3, reverse_flow=False):
        pts = []
        dx, dy = x2 - x1, y2 - y1
        dist = max(1.0, math.hypot(dx, dy))
        nx, ny = -dy / dist, dx / dist
        for i in range(15):
            t = i / 14.0
            amp = math.sin(t * math.pi) * 9.0 * math.sin(self.wave_time + t * 11.0)
            pts.append((int(x1 + dx * t + nx * amp), int(y1 + dy * t + ny * amp)))
        pygame.draw.lines(screen, color, False, pts, width)

        for step in (0.0, 0.5):
            ft = (self.orb_flow + step) % 1.0
            if reverse_flow:
                ft = 1.0 - ft
            amp = math.sin(ft * math.pi) * 9.0 * math.sin(self.wave_time + ft * 11.0)
            ox = int(x1 + dx * ft + nx * amp)
            oy = int(y1 + dy * ft + ny * amp)
            pygame.draw.circle(screen, color, (ox, oy), 6)
            pygame.draw.circle(screen, (255, 255, 255), (ox, oy), 3)

        r_ring = 22
        pygame.draw.circle(screen, color, (int(x2), int(y2)), r_ring, 2)
        for k in range(3):
            a = self.wave_time * 0.4 + k * (math.tau / 3)
            pygame.draw.circle(screen, (255, 255, 255), (int(x2 + math.cos(a) * r_ring), int(y2 + math.sin(a) * r_ring)), 3)

    def draw(self, screen):
        pygame.draw.circle(screen, (95, 195, 145), (int(self.x), int(self.y)), int(self.aura_radius), 1)

        for rg in self.ritual_rings:
            prog = 1.0 - (rg["timer"] / rg["max_t"])
            pygame.draw.circle(screen, rg["color"], (int(rg["x"]), int(rg["y"])), int(rg["r"] * prog) + 8, 3)

        if self.s1_target:
            col = (255, 55, 55) if (self.s1_is_enemy and self.s1_berserk_timer > 0) else ((255, 110, 160) if self.s1_is_enemy else (255, 215, 70))
            self._draw_wave_tether(screen, self.x, self.y, self.s1_target.x, self.s1_target.y, col, 3, reverse_flow=self.s1_is_enemy)
        if self.s2_target:
            col = (110, 215, 255) if self.s2_is_enemy else (95, 255, 195)
            self._draw_wave_tether(screen, self.x, self.y, self.s2_target.x, self.s2_target.y, col, 4, reverse_flow=self.s2_is_enemy)

        for lk in self.s3_links:
            u = lk["unit"]
            self._draw_wave_tether(screen, self.x, self.y, u.x, u.y, (255, 220, 80), 4, reverse_flow=lk["is_enemy"])
        if len(self.s3_links) == 2:
            lk1, lk2 = self.s3_links
            u1, u2 = lk1["unit"], lk2["unit"]
            self._draw_wave_tether(screen, u1.x, u1.y, u2.x, u2.y, (255, 245, 160), 3, reverse_flow=False)

        for b in self.beams:
            pygame.draw.line(screen, b["color"], (b["x1"], b["y1"]), (b["x2"], b["y2"]), b["w"])
            pygame.draw.line(screen, (255, 255, 255), (b["x1"], b["y1"]), (b["x2"], b["y2"]), max(2, b["w"] // 3))

        for pt in self.particles:
            pygame.draw.circle(screen, pt["color"], (int(pt["x"]), int(pt["y"])), pt["size"])

        ring_col = (255, 220, 80) if self.can_cast_ult() else (140, 90, 200)
        pygame.draw.circle(screen, ring_col, (int(self.x), int(self.y)), self.radius + 6, 3 if self.can_cast_ult() else 1)
        atk_prog = 0.7 if self.atk_cd > 0.6 else 0.0
        pose = "ult" if len(self.beams) > 0 else None
        draw_chibi_hero_model(
            screen, self, "LINKER", self.facing_angle,
            is_moving=getattr(self, "_is_moving", False),
            attack_prog=atk_prog, skill_pose=pose
        )
        if getattr(self, "shield", 0.0) > 0:
            sh_r = int(self.radius + 14 + math.sin(self.wave_time * 0.8) * 1.5)
            sh_surf = pygame.Surface((sh_r * 2 + 4, sh_r * 2 + 4), pygame.SRCALPHA)
            pygame.draw.circle(sh_surf, (235, 225, 255, 65), (sh_r + 2, sh_r + 2), sh_r)
            pygame.draw.circle(sh_surf, (255, 255, 255, 215), (sh_r + 2, sh_r + 2), sh_r, 3)
            screen.blit(sh_surf, (int(self.x) - sh_r - 2, int(self.y) - sh_r - 2))
