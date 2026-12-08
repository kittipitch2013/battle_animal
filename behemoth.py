# ================= behemoth.py (ส่วนที่ 1 / 5) =================
import pygame
import math
import random
from settings import *
from hero_model_system import draw_chibi_hero_model

GOLD_BRIGHT = globals().get("GOLD_BRIGHT", (255, 225, 105))

try:
    from main import DamageText
except Exception:
    class DamageText:
        def __init__(self, x, y, amount, color=WHITE, is_crit=False):
            self.x, self.y, self.amount, self.color, self.is_crit = x, y, amount, color, is_crit
            self.timer = 0.75
        def update(self, dt): self.y -= 40 * dt; self.timer -= dt
        def draw(self, surface): pass


class AnchorProjectile:
    def __init__(self, x, y, angle, damage, max_range=7.5, speed=820, owner=None):
        self.x = float(x)
        self.y = float(y)
        self.angle = angle
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.damage = float(damage)
        self.radius = 16
        self.owner = owner
        self.life = (max_range * SCALE) / max(1.0, speed)

    def update(self, dt, enemies, damage_texts):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt

        hit_enemy = None
        for e in enemies:
            if math.hypot(e.x - self.x, e.y - self.y) <= self.radius + e.radius:
                hit_enemy = e
                break

        if hit_enemy is not None:
            # ดึงศัตรูทุกตัวที่อยู่ในรัศมีวงกลม 0.75 ช่อง รอบจุดที่สมอปักกลับมาหาตัวพร้อมกัน
            grab_r = 0.75 * SCALE
            gx, gy = hit_enemy.x, hit_enemy.y
            for e in enemies:
                if math.hypot(e.x - gx, e.y - gy) <= grab_r + e.radius:
                    e.take_damage(self.damage, damage_texts, GOLD_BRIGHT)
                    e.apply_slow(2.0)
                    if self.owner is not None:
                        ang_back = math.atan2(self.owner.y - e.y, self.owner.x - e.x)
                        dist_now = math.hypot(self.owner.x - e.x, self.owner.y - e.y)
                        pull_dist = max(0.0, dist_now - (self.owner.radius + e.radius + 10))
                        e.x = max(e.radius, min(WIDTH - e.radius, e.x + math.cos(ang_back) * pull_dist))
                        e.y = max(e.radius, min(HEIGHT - e.radius, e.y + math.sin(ang_back) * pull_dist))
            if self.owner is not None:
                self.owner.effects.append({"type": "quake_ring", "x": gx, "y": gy, "r": grab_r + 12, "col": GOLD_BRIGHT, "timer": 0.28, "max_t": 0.28})
                self.owner.spawn_sparks(gx, gy, count=12, col=GOLD_BRIGHT)
            self.life = 0

    def draw(self, surface):
        if self.owner is not None:
            pygame.draw.line(surface, (165, 175, 190),
                             (int(self.owner.x), int(self.owner.y)), (int(self.x), int(self.y)), 4)
        ix, iy = int(self.x), int(self.y)
        pygame.draw.circle(surface, GOLD_BRIGHT, (ix, iy), 14, 4)
        pygame.draw.line(surface, WHITE, (ix - 13, iy), (ix + 13, iy), 3)
# ================= behemoth.py (ส่วนที่ 2 / 5) =================
class Behemoth:
    def __init__(self, x, y, dmg_bonus_pct=0.0, hp_bonus_pct=0.0):
        self.x = float(x)
        self.y = float(y)
        self.base_radius = 24
        self.radius = 24
        self.lv = 1
        self.tree_dmg_bonus = dmg_bonus_pct

        self.max_hp = 1600.0 * (1.0 + hp_bonus_pct)
        self.hp = self.max_hp
        self.max_ep = 260.0
        self.ep = 260.0
        self.base_speed = 190

        self.devour_stacks = 0
        self.aa_cd = 0.0
        self.locked_target = None

        self.s1_cd = 0.0
        self.s2_cd = 0.0
        self.s3_cd = 0.0
        self.s4_cd = 0.0

        # S2 กลิ้งพุ่งไปข้างหน้า 4.5 ช่อง ใน 0.5 วิ + ใบ้ 1.5 วิ
        self.roll_s2_timer = 0.0
        self.roll_s2_vx = 0.0
        self.roll_s2_vy = 0.0
        self.roll_s2_hit_ids = set()

        # S3 เขมือบหมู่รูปกรวย 45° รัศมี 3.5 ช่อง (เก็บลิสต์ศัตรูที่อมไว้ทั้งหมด)
        self.swallowed_enemies = []
        self.swallow_timer = 0.0
        self.swallow_tick = 0.0
        self._active_swallow_hp_bonus = 0.0

        # S4 Ultimate กลิ้งชนกระดอน 90 องศา 8 วิ ความเร็ว 5 ช่อง/วิ
        self.ult_timer = 0.0
        self.ult_dir_angle = 0.0
        self.ult_hit_cds = {}

        self.projectiles = []
        self.effects = []
        self.sparks = []
        self.anim_time = 0.0
        self.facing_angle = 0.0
        self.slam_anim = 0.0

    @property
    def swallowed_enemy(self):
        return self.swallowed_enemies if self.swallowed_enemies else None

    def get_damage_multiplier(self):
        return 1.0 + self.tree_dmg_bonus

    def get_size_scale(self):
        # ขยายขนาดตัวตามจำนวนที่กินถาวร + จำนวนศัตรูที่กำลังอมอยู่ในท้อง
        perm_grow = min(0.55, self.devour_stacks * 0.015)
        swallow_grow = len(self.swallowed_enemies) * 0.08
        ult_mult = 1.25 if self.ult_timer > 0 else 1.0
        return (1.0 + perm_grow + swallow_grow) * ult_mult

    @property
    def aa_range(self):
        return 2.8 * SCALE * self.get_size_scale()

    def add_devour_stack(self):
        self.devour_stacks += 1
        self.max_hp += 25.0
        self.hp = min(self.max_hp, self.hp + 25.0)

    def _sync_swallow_hp_bonus(self):
        # อมศัตรู 1 ตัว ได้ Max HP เพิ่มขึ้น +25 หน่วยต่อตัว
        target_bonus = len(self.swallowed_enemies) * 25.0
        diff = target_bonus - self._active_swallow_hp_bonus
        if diff != 0:
            self.max_hp = max(100.0, self.max_hp + diff)
            if diff > 0:
                self.hp = min(self.max_hp, self.hp + diff)
            else:
                self.hp = min(self.max_hp, self.hp)
            self._active_swallow_hp_bonus = target_bonus

    def _apply_silence_to_enemy(self, enemy, duration=1.5):
        if hasattr(enemy, "apply_silence"):
            enemy.apply_silence(duration)
        else:
            enemy.silence_timer = max(getattr(enemy, "silence_timer", 0.0), duration)
            for cd_attr in ("aa_cd", "attack_cd", "shoot_cd", "skill_cd", "s1_cd", "s2_cd", "s3_cd", "s4_cd", "summon_cd"):
                if hasattr(enemy, cd_attr):
                    setattr(enemy, cd_attr, max(getattr(enemy, cd_attr), duration))

    def spawn_sparks(self, x, y, count=8, col=ORANGE):
        for _ in range(count):
            a = random.uniform(0, math.pi * 2)
            spd = random.uniform(55, 175)
            self.sparks.append({
                "x": x, "y": y, "vx": math.cos(a) * spd, "vy": math.sin(a) * spd,
                "r": random.randint(2, 4), "timer": 0.28, "max_t": 0.28, "col": col
            })

    def take_damage(self, amount):
        self.hp = max(0, self.hp - amount)

    def apply_stun(self, duration, damage_texts=None):
        if self.ult_timer > 0 or self.roll_s2_timer > 0:
            return
        self.stun_timer = max(getattr(self, "stun_timer", 0.0), duration)

    def apply_slow(self, duration):
        if self.ult_timer > 0 or self.roll_s2_timer > 0:
            return
        self.slow_timer = max(getattr(self, "slow_timer", 0.0), duration)

    def _find_nearest_enemy(self, enemies, max_range):
        nearest, min_d = None, max_range
        for e in enemies:
            d = math.hypot(e.x - self.x, e.y - self.y)
            if d <= min_d:
                min_d, nearest = d, e
        return nearest
# ================= behemoth.py (ส่วนที่ 3 / 5) =================
    def _spit_swallowed_enemies(self, enemies, damage_texts):
        if not self.swallowed_enemies:
            return
        spit_list = list(self.swallowed_enemies)
        self.swallowed_enemies.clear()
        self.swallow_timer = 0.0
        self._sync_swallow_hp_bonus()
        # เริ่มนับคูลดาวน์สกิล 3 (14 วิ) หลังจากคายศัตรูออกมาเรียบร้อยแล้ว
        self.s3_cd = 14.0

        ang = self.facing_angle
        spit_dist = 4.2 * SCALE * self.get_size_scale()
        land_x = max(40.0, min(WIDTH - 40.0, self.x + math.cos(ang) * spit_dist))
        land_y = max(40.0, min(HEIGHT - 40.0, self.y + math.sin(ang) * spit_dist))

        for idx, se in enumerate(spit_list):
            spread_a = ang + (idx - len(spit_list) / 2.0) * 0.35
            se.x = max(se.radius, min(WIDTH - se.radius, land_x + math.cos(spread_a) * 24))
            se.y = max(se.radius, min(HEIGHT - se.radius, land_y + math.sin(spread_a) * 24))
            if se not in enemies and se.hp > 0:
                enemies.append(se)

        aoe_r = 2.5 * SCALE * self.get_size_scale()
        dmg = (160 + self.lv * 35 + len(spit_list) * 45) * self.get_damage_multiplier()
        for e in enemies:
            if math.hypot(e.x - land_x, e.y - land_y) <= aoe_r + e.radius:
                e.apply_stun(1.25)
                e.take_damage(dmg, damage_texts, ORANGE)
        self.effects.append({"type": "quake_ring", "x": land_x, "y": land_y, "r": aoe_r, "col": ORANGE, "timer": 0.32, "max_t": 0.32})
        self.spawn_sparks(land_x, land_y, count=14, col=ORANGE)

    def _bounce_90_deg(self, old_angle, hit_normal_angle=None):
        # กระดอนชิ่งเปลี่ยนทิศทางแบบทำมุม 90 องศา (+90° หรือ -90°)
        turn = (math.pi / 2.0) if random.random() < 0.5 else -(math.pi / 2.0)
        new_ang = old_angle + turn
        if hit_normal_angle is not None:
            # ตรวจสอบให้มุมใหม่พุ่งออกจากกำแพง/เป้าหมายไม่ย้อนกลับเข้าไปชนซ้ำ
            if math.cos(new_ang) * math.cos(hit_normal_angle) + math.sin(new_ang) * math.sin(hit_normal_angle) < 0:
                new_ang = old_angle - turn
        return new_ang

    def update(self, dt, keys, mouse_pos, enemies, damage_texts):
        mx, my = mouse_pos
        self.anim_time += dt
        self.ep = min(self.max_ep, self.ep + 2.5 * dt)

        sc = self.get_size_scale()
        self.radius = int(self.base_radius * sc)

        # คูลดาวน์ของสกิล 3 (s3_cd) จะหยุดนิ่งไม่นับถอยหลังระหว่างกำลังอมศัตรูอยู่
        cd_list = ["aa_cd", "s1_cd", "s2_cd", "s4_cd", "ult_timer", "slam_anim"]
        if not self.swallowed_enemies:
            cd_list.append("s3_cd")
        for attr in cd_list:
            val = getattr(self, attr)
            if val > 0:
                setattr(self, attr, max(0.0, val - dt))

        # อัปเดตศัตรูที่ถูกกลืนในท้อง (S3 Swallow Whole)
        if self.swallowed_enemies:
            self.swallow_timer -= dt
            self.swallow_tick -= dt
            if self.swallow_tick <= 0:
                self.swallow_tick += 0.5
                tdmg = (100 + self.lv * 25) * self.get_damage_multiplier()
                dead_inside = []
                for se in self.swallowed_enemies:
                    se.take_damage(tdmg, damage_texts, GREEN, dmg_type="true")
                    if se.hp <= 0:
                        dead_inside.append(se)
                if dead_inside:
                    for d_e in dead_inside:
                        self.swallowed_enemies.remove(d_e)
                        self.add_devour_stack()
                    self._sync_swallow_hp_bonus()
                    if not self.swallowed_enemies:
                        self.swallow_timer = 0.0
                        self.s3_cd = 14.0

            if self.swallowed_enemies and self.swallow_timer <= 0:
                self._spit_swallowed_enemies(enemies, damage_texts)

        # [S2] กลิ้งพุ่งไปข้างหน้าระยะ 4.5 ช่อง ใน 0.5 วิ + ใบ้ 1.5 วิ
        if self.roll_s2_timer > 0:
            self.roll_s2_timer -= dt
            self.x = max(self.radius, min(WIDTH - self.radius, self.x + self.roll_s2_vx * dt))
            self.y = max(self.radius, min(HEIGHT - self.radius, self.y + self.roll_s2_vy * dt))
            dmg = ((190 + self.lv * 40) + self.max_hp * 0.04) * self.get_damage_multiplier()
            for e in enemies:
                if id(e) not in self.roll_s2_hit_ids and math.hypot(e.x - self.x, e.y - self.y) <= self.radius + e.radius + 14:
                    self.roll_s2_hit_ids.add(id(e))
                    prev_hp = e.hp
                    e.take_damage(dmg, damage_texts, ORANGE)
                    self._apply_silence_to_enemy(e, duration=1.5)
                    if prev_hp > 0 and e.hp <= 0:
                        self.add_devour_stack()
                    self.spawn_sparks(e.x, e.y, count=8, col=PURPLE)

        # [S4 Ultimate] กลิ้งพุ่ง 8 วิ ความเร็ว 5 ช่อง/วิ ชนขอบหรือชนศัตรูเด้งทำมุม 90° + True Dmg 650 + Knockup 0.75 วิ
        elif self.ult_timer > 0:
            for eid in list(self.ult_hit_cds.keys()):
                self.ult_hit_cds[eid] -= dt
                if self.ult_hit_cds[eid] <= 0:
                    del self.ult_hit_cds[eid]

            roll_spd = 5.0 * SCALE
            self.facing_angle = self.ult_dir_angle
            nx = self.x + math.cos(self.ult_dir_angle) * roll_spd * dt
            ny = self.y + math.sin(self.ult_dir_angle) * roll_spd * dt

            bounced_wall = False
            normal_ang = None
            if nx <= self.radius:
                nx = float(self.radius)
                bounced_wall, normal_ang = True, 0.0
            elif nx >= WIDTH - self.radius:
                nx = float(WIDTH - self.radius)
                bounced_wall, normal_ang = True, math.pi
            if ny <= self.radius:
                ny = float(self.radius)
                bounced_wall, normal_ang = True, math.pi / 2.0
            elif ny >= HEIGHT - self.radius:
                ny = float(HEIGHT - self.radius)
                bounced_wall, normal_ang = True, -math.pi / 2.0

            self.x, self.y = nx, ny
            if bounced_wall:
                self.ult_dir_angle = self._bounce_90_deg(self.ult_dir_angle, normal_ang)
                self.spawn_sparks(self.x, self.y, count=8, col=GOLD_BRIGHT)

            for e in enemies:
                if id(e) not in self.ult_hit_cds and math.hypot(e.x - self.x, e.y - self.y) <= self.radius + e.radius + 8:
                    self.ult_hit_cds[id(e)] = 0.45
                    prev_hp = e.hp
                    e.take_damage(650.0, damage_texts, GOLD_BRIGHT, dmg_type="true")
                    if hasattr(e, "apply_knockup"):
                        e.apply_knockup(0.75)
                    else:
                        e.apply_stun(0.75)
                    if prev_hp > 0 and e.hp <= 0:
                        self.add_devour_stack()

                    # กระดอนชิ่งทำมุม 90 องศาเมื่อชนศัตรู
                    away_ang = math.atan2(self.y - e.y, self.x - e.x)
                    self.ult_dir_angle = self._bounce_90_deg(self.ult_dir_angle, away_ang)
                    self.effects.append({"type": "quake_ring", "x": e.x, "y": e.y, "r": self.radius + 26, "col": RED, "timer": 0.25, "max_t": 0.25})
                    self.spawn_sparks(e.x, e.y, count=12, col=RED)
                    break

        else:
            self.locked_target = self._find_nearest_enemy(enemies, self.aa_range)
            if self.locked_target is not None:
                self.facing_angle = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
            else:
                self.facing_angle = math.atan2(my - self.y, mx - self.x)

            # วิ่งช้าลง 2% ต่อ 1 ตัวที่กำลังอมอยู่ในท้อง
            swallow_slow = min(0.70, len(self.swallowed_enemies) * 0.02)
            speed = self.base_speed * (1.0 - swallow_slow)
            if getattr(self, "slow_timer", 0.0) > 0:
                speed *= 0.5
            move_x = (1 if keys[pygame.K_d] else 0) - (1 if keys[pygame.K_a] else 0)
            move_y = (1 if keys[pygame.K_s] else 0) - (1 if keys[pygame.K_w] else 0)
            self._is_moving = (move_x != 0 or move_y != 0)
            if self._is_moving:
                ln = math.hypot(move_x, move_y)
                self.x = max(self.radius, min(WIDTH - self.radius, self.x + (move_x / ln) * speed * dt))
                self.y = max(self.radius, min(HEIGHT - self.radius, self.y + (move_y / ln) * speed * dt))

        for p in self.projectiles[:]:
            p.update(dt, enemies, damage_texts)
            if p.life <= 0:
                self.projectiles.remove(p)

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
# ================= behemoth.py (ส่วนที่ 4 / 5) =================
    def basic_attack(self, damage_texts, enemies=None):
        if self.aa_cd <= 0 and self.locked_target is not None:
            self.aa_cd = 0.88
            self.slam_anim = 0.22
            enemies = enemies or []
            sc = self.get_size_scale()
            ang = math.atan2(self.locked_target.y - self.y, self.locked_target.x - self.x)
            hit_x = self.x + math.cos(ang) * (2.1 * SCALE * sc)
            hit_y = self.y + math.sin(ang) * (2.1 * SCALE * sc)
            aoe_r = 1.8 * SCALE * sc
            dmg = ((135 + self.lv * 40) + self.max_hp * 0.03) * self.get_damage_multiplier()
            for e in enemies:
                if math.hypot(e.x - hit_x, e.y - hit_y) <= aoe_r + e.radius:
                    prev_hp = e.hp
                    e.take_damage(dmg, damage_texts, ORANGE)
                    if prev_hp > 0 and e.hp <= 0:
                        self.add_devour_stack()
            self.effects.append({"type": "quake_ring", "x": hit_x, "y": hit_y, "r": aoe_r, "col": GOLD_BRIGHT, "timer": 0.25, "max_t": 0.25})
            self.spawn_sparks(hit_x, hit_y, count=8, col=GOLD_BRIGHT)

    def cast_skill_1(self, target_pos, enemies, damage_texts):
        # [Z] โยนสมอเรือกระชากรวบรัศมี 0.75 ช่อง
        if self.s1_cd <= 0 and self.ep >= 25:
            self.ep -= 25
            self.s1_cd = 8.0
            tx, ty = target_pos
            ang = math.atan2(ty - self.y, tx - self.x)
            self.facing_angle = ang
            dmg = (230 + self.lv * 50) * self.get_damage_multiplier()
            self.projectiles.append(AnchorProjectile(
                self.x, self.y, ang, dmg, max_range=7.5 * self.get_size_scale(), owner=self
            ))

    def cast_skill_2(self, target_pos, enemies, damage_texts):
        # [X] กลิ้งพุ่งไปข้างหน้าระยะ 4.5 ช่อง เป็นเวลา 0.5 วิ + ทำให้ศัตรูติดใบ้ 1.5 วิ
        if self.s2_cd <= 0 and self.ep >= 30:
            self.ep -= 30
            self.s2_cd = 9.0
            tx, ty = target_pos
            ang = math.atan2(ty - self.y, tx - self.x)
            self.facing_angle = ang
            self.roll_s2_timer = 0.5
            spd = (4.5 * SCALE) / 0.5
            self.roll_s2_vx = math.cos(ang) * spd
            self.roll_s2_vy = math.sin(ang) * spd
            self.roll_s2_hit_ids.clear()
            self.spawn_sparks(self.x, self.y, count=10, col=ORANGE)

    def cast_skill_3(self, target_pos, enemies, damage_texts):
        # [C] กดซ้ำเพื่อคายศัตรูทั้งหมดออกมา / กดครั้งแรกเขมือบทุกตัวในกรวย 45° รัศมี 3.5 ช่อง
        if self.swallowed_enemies:
            self._spit_swallowed_enemies(enemies, damage_texts)
            return

        if self.s3_cd <= 0 and self.ep >= 40:
            tx, ty = target_pos
            aim_ang = math.atan2(ty - self.y, tx - self.x)
            self.facing_angle = aim_ang
            cone_r = 3.5 * SCALE * self.get_size_scale()
            half_cone = math.radians(45.0 / 2.0)

            caught = []
            for e in (enemies or []):
                dx, dy = e.x - self.x, e.y - self.y
                dist = math.hypot(dx, dy)
                if dist <= cone_r + e.radius:
                    ang_e = math.atan2(dy, dx)
                    diff = (ang_e - aim_ang + math.pi) % (2 * math.pi) - math.pi
                    if abs(diff) <= half_cone + 0.15:
                        caught.append(e)

            if caught:
                self.ep -= 40
                # คูลดาวน์ยังไม่เริ่มนับจนกว่าจะคายศัตรูออกมา
                self.s3_cd = 0.0
                self.swallowed_enemies = caught
                self.swallow_timer = 2.5
                self.swallow_tick = 0.5
                for e in caught:
                    if e in enemies:
                        enemies.remove(e)
                self._sync_swallow_hp_bonus()
                self.effects.append({"type": "quake_ring", "x": self.x, "y": self.y, "r": cone_r, "col": GREEN, "timer": 0.35, "max_t": 0.35})
                self.spawn_sparks(self.x, self.y, count=14, col=GREEN)

    def cast_skill_4(self, target_pos=None, enemies=None, damage_texts=None):
        # [V] Ultimate กลิ้งพุ่ง 8 วิ ความเร็ว 5 ช่อง/วิ ชนกระดอน 90° + True Dmg 650 + Knockup 0.75 วิ
        if self.s4_cd <= 0 and self.ep >= 80:
            self.ep -= 80
            self.s4_cd = 38.0
            if target_pos is not None:
                tx, ty = target_pos
                if math.hypot(tx - self.x, ty - self.y) > 5:
                    self.facing_angle = math.atan2(ty - self.y, tx - self.x)
            self.ult_timer = 8.0
            self.ult_dir_angle = self.facing_angle
            self.ult_hit_cds.clear()
            self.effects.append({"type": "quake_ring", "x": self.x, "y": self.y, "r": 3.5 * SCALE, "col": RED, "timer": 0.4, "max_t": 0.4})
# ================= behemoth.py (ส่วนที่ 5 / 5) =================
    def _draw_giant_anchor(self, surface):
        if self.ult_timer > 0 or self.roll_s2_timer > 0:
            return
        ang = self.facing_angle + (0.6 if self.slam_anim > 0 else 0.0)
        ca, sa = math.cos(ang), math.sin(ang)
        pa, psa = math.cos(ang + 1.57), math.sin(ang + 1.57)
        r = self.radius
        hx = self.x + ca * (r + 14)
        hy = self.y + sa * (r + 14)
        pygame.draw.line(surface, (150, 160, 175), (int(self.x), int(self.y)), (int(hx), int(hy)), 6)
        pygame.draw.line(surface, GOLD_BRIGHT, (hx + pa * 13, hy + psa * 13), (hx - pa * 13, hy - psa * 13), 4)
        pygame.draw.circle(surface, GOLD_BRIGHT, (int(hx), int(hy)), 8, 2)

    def _draw_effects(self, surface):
        for eff in self.effects:
            ratio = max(0.0, eff["timer"] / eff.get("max_t", 0.3))
            pygame.draw.circle(surface, eff["col"], (int(eff["x"]), int(eff["y"])), int(eff["r"]), max(2, int(6 * ratio)))

        for sp in self.sparks:
            ratio = max(0.0, sp["timer"] / sp["max_t"])
            pygame.draw.circle(surface, sp["col"], (int(sp["x"]), int(sp["y"])), max(1, int(sp["r"] * ratio)))

    def draw(self, surface, mouse_pos):
        pygame.draw.circle(surface, (75, 55, 50), (int(self.x), int(self.y)), int(self.aa_range), 1)
        if self.locked_target is not None:
            pygame.draw.circle(surface, ORANGE, (int(self.locked_target.x), int(self.locked_target.y)),
                               self.locked_target.radius + 5, 1)

        self._draw_effects(surface)
        for p in self.projectiles:
            p.draw(surface)

        ix, iy = int(self.x), int(self.y)
        is_rolling = (self.ult_timer > 0 or self.roll_s2_timer > 0)
        body_col = (145, 55, 45) if self.ult_timer > 0 else ((135, 90, 55) if self.roll_s2_timer > 0 else (115, 75, 65))
        rim_col = RED if self.ult_timer > 0 else (ORANGE if self.roll_s2_timer > 0 else GOLD_BRIGHT)

        pygame.draw.circle(surface, body_col, (ix, iy), self.radius)
        pygame.draw.circle(surface, rim_col, (ix, iy), self.radius, 3)

        if is_rolling:
            pygame.draw.circle(surface, body_col, (ix, iy), self.radius)
            pygame.draw.circle(surface, rim_col, (ix, iy), self.radius, 3)
            spin = self.anim_time * 16.0
            for k in range(3):
                a = spin + k * (2 * math.pi / 3.0)
                p1 = (ix + math.cos(a) * (self.radius * 0.8), iy + math.sin(a) * (self.radius * 0.8))
                p2 = (ix - math.cos(a) * (self.radius * 0.8), iy - math.sin(a) * (self.radius * 0.8))
                pygame.draw.line(surface, GOLD_BRIGHT, p1, p2, 3)
        else:
            atk_prog = 1.0 - (self.slam_anim / 0.22) if self.slam_anim > 0 else 0.0
            pose = "charge" if self.swallowed_enemies else None
            draw_chibi_hero_model(
                surface, self, "BEHEMOTH", self.facing_angle,
                is_moving=getattr(self, "_is_moving", False),
                attack_prog=atk_prog, skill_pose=pose,
                scale=self.get_size_scale()
            )

