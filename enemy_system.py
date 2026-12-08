# ================= enemy_system.py (ส่วนที่ 1 / 20) =================
# ระบบศัตรูฉบับปรับสมดุลครั้งยิ่งใหญ่ — ครบทั้ง 5 โลก 19 เผ่า (262 ตัว)
# กติกาหลัก:
#   - เกราะ 1 หน่วย = ลดดาเมจ 0.01% (สูงสุด 85%)
#   - Slow = ลดเดิน 50% | Stun = ลดเดิน 96% | Freeze = หยุดนิ่ง 100%
import pygame
import math
import random
from settings import *
from model_enemy_system import draw_enemy_model

SCALE = globals().get("SCALE", 40)
WHITE = globals().get("WHITE", (255, 255, 255))
BLACK = globals().get("BLACK", (0, 0, 0))
GRAY = globals().get("GRAY", (120, 120, 130))
RED = globals().get("RED", (230, 60, 60))
GREEN = globals().get("GREEN", (60, 220, 100))
BLUE = globals().get("BLUE", (60, 130, 245))
YELLOW = globals().get("YELLOW", (250, 215, 60))
GOLD_BRIGHT = (255, 225, 105)
CYAN = globals().get("CYAN", (50, 225, 245))
ORANGE = globals().get("ORANGE", (255, 145, 40))
PURPLE = globals().get("PURPLE", (180, 80, 250))

ACTIVE_DAMAGE_TEXTS = None

try:
    from main import DamageText
except Exception:
    class DamageText:
        def __init__(self, x, y, amount, color=WHITE, is_crit=False):
            self.x, self.y, self.amount, self.color, self.is_crit = x, y, amount, color, is_crit
            self.timer = 0.75
            self.vy = -55.0 if is_crit else -40.0
        def update(self, dt):
            self.y += self.vy * dt
            self.vy *= 0.94
            self.timer -= dt
        def draw(self, surface):
            if self.timer <= 0:
                return
            txt_str = f"{int(max(1, round(self.amount)))}!" if self.is_crit else f"{int(max(1, round(self.amount)))}"
            font_use = font_md if self.is_crit else font_sm
            surf = font_use.render(txt_str, True, self.color)
            surface.blit(surf, (int(self.x - surf.get_width() // 2), int(self.y)))



def calc_armor_mitigation(armor_val):
    """เกราะ 1 หน่วย ลดดาเมจ 0.01% (สูงสุดไม่เกิน 85%)"""
    red_pct = min(0.85, max(0.0, float(armor_val) * 0.0001))
    return 1.0 - red_pct


def apply_cc_to_target(target_obj, effect_type, duration, extra_val=0.0):
    """จัดการสถานะ CC ทั้ง Player และ Minion ตามกติกาใหม่"""
    if target_obj is None:
        return
    dur = float(duration)
    if effect_type == "freeze":
        if getattr(target_obj, "freeze_immune_timer", 0.0) <= 0:
            target_obj.freeze_timer = max(getattr(target_obj, "freeze_timer", 0.0), dur)
            target_obj.freeze_immune_timer = 3.0
    elif effect_type == "stun":
        if getattr(target_obj, "stun_immune_timer", 0.0) <= 0:
            if hasattr(target_obj, "apply_stun"):
                target_obj.apply_stun(dur)
            else:
                target_obj.stun_timer = max(getattr(target_obj, "stun_timer", 0.0), dur)
            target_obj.stun_immune_timer = 2.8
    elif effect_type == "slow":
        if getattr(target_obj, "slow_immune_timer", 0.0) <= 0:
            if hasattr(target_obj, "apply_slow"):
                target_obj.apply_slow(dur)
            else:
                target_obj.slow_timer = max(getattr(target_obj, "slow_timer", 0.0), dur)
            target_obj.slow_immune_timer = 2.2
    elif effect_type == "knockup":
        if getattr(target_obj, "knockup_immune_timer", 0.0) <= 0:
            target_obj.knockup_timer = max(getattr(target_obj, "knockup_timer", 0.0), dur)
            target_obj.knockup_max = dur
            target_obj.freeze_timer = max(getattr(target_obj, "freeze_timer", 0.0), dur)
            target_obj.knockup_immune_timer = 2.5
    elif effect_type == "silence":
        if getattr(target_obj, "silence_immune_timer", 0.0) <= 0:
            target_obj.silence_timer = max(getattr(target_obj, "silence_timer", 0.0), dur)
            target_obj.silence_immune_timer = 3.2
    elif effect_type == "poison":
        target_obj.poison_timer = max(getattr(target_obj, "poison_timer", 0.0), dur)
        target_obj.poison_dps = max(getattr(target_obj, "poison_dps", 0.0), float(extra_val))
    elif effect_type == "armor_shred":
        target_obj.armor_shred_timer = max(getattr(target_obj, "armor_shred_timer", 0.0), dur)
        target_obj.armor_shred_pct = max(getattr(target_obj, "armor_shred_pct", 0.0), min(0.60, float(extra_val)))
    elif effect_type == "dmg_reduce":
        target_obj.weaken_timer = max(getattr(target_obj, "weaken_timer", 0.0), dur)
        target_obj.weaken_pct = max(getattr(target_obj, "weaken_pct", 0.0), min(0.50, float(extra_val)))
    elif effect_type == "sluggish":
        target_obj.sluggish_timer = max(getattr(target_obj, "sluggish_timer", 0.0), dur)
        target_obj.sluggish_pct = max(getattr(target_obj, "sluggish_pct", 0.0), min(0.35, float(extra_val)))
    elif effect_type == "warp":
        if getattr(target_obj, "warp_immune_timer", 0.0) <= 0:
            target_obj.freeze_timer = max(getattr(target_obj, "freeze_timer", 0.0), dur)
            target_obj.warp_immune_timer = 4.0
# ================= enemy_system.py (ส่วนที่ 2 / 20) =================
class EnemyBullet:
    def __init__(self, x, y, angle, damage, speed=460, max_range=6.0, color=YELLOW,
                 radius=6, aoe_radius=0.0, dmg_type="physical", target_pos=None,
                 knockback_dist=0.0, on_hit_effects=None, pierce=False, menu_ref=None):
        self.x = float(x)
        self.y = float(y)
        self.angle = angle
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.damage = float(damage)
        self.radius = radius
        self.aoe_radius = float(aoe_radius)
        self.color = color
        self.dmg_type = dmg_type
        self.knockback_dist = float(knockback_dist)
        self.on_hit_effects = list(on_hit_effects) if on_hit_effects else []
        self.pierce = bool(pierce)
        self.hit_ids = set()
        self.menu_ref = menu_ref
        self.life = (max_range * SCALE) / max(1.0, speed)
        if target_pos is not None and not pierce:
            tx, ty = target_pos
            dist = math.hypot(tx - x, ty - y)
            self.life = min(self.life, dist / max(1.0, speed))

    def _apply_hit_to_player(self, player, dmg_val):
        if getattr(player, "is_invisible", False) or getattr(player, "sub_immortal_timer", 0.0) > 0:
            return
        base_def = getattr(player, "mag_def" if self.dmg_type == "magic" else "phys_def", 0.0)
        shred = getattr(player, "armor_shred_pct", 0.0) if getattr(player, "armor_shred_timer", 0.0) > 0 else 0.0
        eff_def = max(0.0, base_def * (1.0 - shred))

        c_cache = getattr(player, "_card_stats_cache", {})
        ist_cache = getattr(player, "item_stats", {})
        tree_red = getattr(self.menu_ref, "get_tree_dmg_reduce_bonus", lambda: 0.0)() if self.menu_ref else 0.0
        raw_reduce = c_cache.get("dmg_reduce", 0.0) + c_cache.get("damage_reduce", 0.0) + ist_cache.get("dmg_reduce", 0.0) + tree_red
        dmg_reduce_cap = min(0.85, max(0.0, raw_reduce))

        mitigated = dmg_val * calc_armor_mitigation(eff_def) * (1.0 - dmg_reduce_cap)
        final_dmg = max(1.0, mitigated)
        if hasattr(player, "take_damage"):
            player.take_damage(final_dmg)
        else:
            player.hp -= final_dmg

        if self.knockback_dist > 0:
            kb_px = min(160.0, self.knockback_dist * 0.45)
            player.x = max(player.radius, min(WIDTH - player.radius, player.x + math.cos(self.angle) * kb_px))
            player.y = max(player.radius, min(HEIGHT - player.radius, player.y + math.sin(self.angle) * kb_px))

        for eff in self.on_hit_effects:
            etype_eff = eff.get("type")
            if etype_eff == "warp":
                w_px = min(180.0, eff.get("dist", 250.0) * 0.45)
                player.x = max(player.radius, min(WIDTH - player.radius, player.x + math.cos(self.angle) * w_px))
                player.y = max(player.radius, min(HEIGHT - player.radius, player.y + math.sin(self.angle) * w_px))
            apply_cc_to_target(player, etype_eff, eff.get("dur", 1.5), eff.get("val", 0.0))
# ================= enemy_system.py (ส่วนที่ 3 / 20) =================
    def _apply_hit_to_minion(self, m_obj, dmg_val):
        m_obj.hp -= max(1.0, dmg_val)
        if self.knockback_dist > 0:
            kb_px = min(140.0, self.knockback_dist * 0.40)
            m_obj.x = max(m_obj.radius, min(WIDTH - m_obj.radius, m_obj.x + math.cos(self.angle) * kb_px))
            m_obj.y = max(m_obj.radius, min(HEIGHT - m_obj.radius, m_obj.y + math.sin(self.angle) * kb_px))
        for eff in self.on_hit_effects:
            apply_cc_to_target(m_obj, eff.get("type"), eff.get("dur", 1.5), eff.get("val", 0.0))
        if m_obj.hp <= 0:
            m_obj.hp = 0
            m_obj.alive = False
            m_obj.respawn_timer = m_obj.respawn_max

    def update(self, dt, player, active_minions=None):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt

        alive_minions = [m for m in (active_minions or []) if getattr(m, "alive", False)]

        if self.aoe_radius > 0:
            hit_any = (math.hypot(player.x - self.x, player.y - self.y) <= self.radius + player.radius)
            if not hit_any:
                for m in alive_minions:
                    if math.hypot(m.x - self.x, m.y - self.y) <= self.radius + m.radius:
                        hit_any = True
                        break
            if hit_any or self.life <= 0:
                self.life = 0
                if math.hypot(player.x - self.x, player.y - self.y) <= self.aoe_radius + player.radius:
                    self._apply_hit_to_player(player, self.damage)
                for m in alive_minions:
                    if math.hypot(m.x - self.x, m.y - self.y) <= self.aoe_radius + m.radius:
                        self._apply_hit_to_minion(m, self.damage)
        else:
            if id(player) not in self.hit_ids and math.hypot(player.x - self.x, player.y - self.y) <= self.radius + player.radius:
                self.hit_ids.add(id(player))
                self._apply_hit_to_player(player, self.damage)
                if not self.pierce:
                    self.life = 0
                    return
            for m in alive_minions:
                if id(m) not in self.hit_ids and math.hypot(m.x - self.x, m.y - self.y) <= self.radius + m.radius:
                    self.hit_ids.add(id(m))
                    self._apply_hit_to_minion(m, self.damage)
                    if not self.pierce:
                        self.life = 0
                        return

    def draw(self, surface):
        ix, iy = int(self.x), int(self.y)
        pygame.draw.circle(surface, self.color, (ix, iy), self.radius)
        pygame.draw.circle(surface, WHITE, (ix, iy), self.radius, 2)
# ================= enemy_system.py (ส่วนที่ 4 / 20) =================
# ฐานข้อมูลศัตรู 19 เผ่า (โลกที่ 1 - โลกที่ 5) ฉบับปรับสมดุลครั้งยิ่งใหญ่
EXTRA_ENEMY_SPECS = {}

TRIBE_COLORS = {
    "white":   (235, 240, 245),  # 1. ขาว (ไร้คุณสมบัติ)
    "red":     (225, 65, 65),    # 2. แดง (อึดถึก เกราะหนา)
    "black":   (65, 70, 82),     # 3. ดำ (ว่องไว ตีรัว)
    "gold":    (255, 205, 55),   # 4. ทอง (เพิ่มเกราะระยะสั้น)
    "alien":   (110, 245, 135),  # 5. เอเลี่ยน (บาเรียฟื้นฟูได้)
    "thunder": (115, 130, 255),  # 6. สายฟ้า (ระเบิดสายฟ้า)
    "metal":   (165, 175, 185),  # 7. โลหะ (เข้า 1 แพ้ทางคริ)
    "god":     (255, 248, 195),  # 8. เทพ (เกิดใหม่ 1 รอบ)
    "bone":    (215, 205, 180),  # 9. กระดูก (ดูดเลือด)
    "demon":   (165, 25, 45),    # 10. ปีศาจ (ลดเกราะ + พิษ)
    "star":    (245, 245, 255),  # 11. ดาว (วาร์ปศัตรู)
    "ai":      (60, 210, 255),   # 12. AI (อมตะชั่วคราว)
    "water":   (55, 145, 245),   # 13. น้ำ (ฮีลตัวเองเป็นระยะ)
    "zombie":  (145, 75, 185),   # 14. ซอมบี้ (มุดดินข้ามแนวหน้า)
    "ice":     (135, 230, 255),  # 15. น้ำแข็ง (Freeze 100%)
    "venom":   (245, 115, 40),   # 16. Venom (ล่องหนชั่วคราว)
    "relic":   (85, 125, 95),    # 17. ซากวัตถุ (เชื่องช้า)
    "king":    (245, 185, 45),   # 18. คิง (คอมโบสกิลซ้อนทับ)
    "aku":     (95, 35, 125),    # 19. อากุ (สะท้อนดาเมจ + ลำแสงก่อนตาย)
}

ANIMAL_RADIUS = {
    "butterfly": 14, "chicken": 15, "frog": 16, "bird": 16, "cat": 17,
    "rabbit": 17, "snake": 17, "dog": 18, "monkey": 18, "sheep": 19,
    "goat": 19, "deer": 19, "koala": 19, "squid": 20, "seal": 21,
    "pig": 21, "crab": 21, "turtle": 22, "kangaroo": 22, "cow": 23,
    "buffalo": 24, "bull": 24, "giraffe": 24, "panda": 25, "tiger": 25,
    "bear": 26, "gorilla": 27, "rhino": 28, "lion": 28, "hippo": 30,
    "elephant": 34, "boss": 50
}


def _reg_tribe(world_num, tribe_key, rows):
    col = TRIBE_COLORS.get(tribe_key, WHITE)
    for (eid, name, animal, hp, dmg, rng, pdef, mdef, spd, gold_xp, barrier, is_boss, traits) in rows:
        t_keys = [k for k in traits.keys() if k not in ("flying", "fast_atk")]
        sk_tag = t_keys[0] if t_keys else tribe_key
        EXTRA_ENEMY_SPECS[eid] = {
            "name": name,
            "world": world_num,
            "tribe": tribe_key,
            "animal": animal,
            "max_hp": float(hp),
            "dmg": float(dmg),
            "range": float(rng),
            "phys_def": float(pdef),
            "mag_def": float(mdef),
            "speed": float(spd),
            "gold": int(gold_xp),
            "barrier": float(barrier),
            "radius": ANIMAL_RADIUS.get(animal, 20),
            "color": col,
            "is_boss": bool(is_boss),
            "skill": sk_tag,
            "skill_cd": 0.0,
            "traits": dict(traits),
        }
# ================= enemy_system.py (ส่วนที่ 5 / 20) =================
# 🌍 โลกที่ 1 : 1. เผ่าไร้คุณสมบัติ (สีขาว) — 20 ตัว
_reg_tribe(1, "white", [
    ("w1_white_1",  "ไก่สีขาว",     "chicken",   2000,  110,  60,  0,   0,  130, 12,  0, False, {}),
    ("w1_white_2",  "ผีเสื้อสีขาว",  "butterfly", 1600,  95,   120, 0,   5,  145, 12,  0, False, {"flying": True}),
    ("w1_white_3",  "กบสีขาว",      "frog",      3000,  135,  80,  5,   0,  125, 16,  0, False, {}),
    ("w1_white_4",  "นกสีขาว",      "bird",      2600,  145,  180, 0,   5,  150, 16,  0, False, {"flying": True}),
    ("w1_white_5",  "แมวสีขาว",     "cat",       3600,  175,  70,  5,   5,  140, 20,  0, False, {}),
    ("w1_white_6",  "หมาสีขาว",     "dog",       5000,  200,  80,  10,  5,  135, 25,  0, False, {}),
    ("w1_white_7",  "งูสีขาว",      "snake",     4400,  230,  90,  5,   10, 135, 25,  0, False, {}),
    ("w1_white_8",  "แกะสีขาว",     "sheep",     6400,  170,  70,  15,  10, 115, 30,  0, False, {}),
    ("w1_white_9",  "แพะสีขาว",     "goat",      6000,  210,  80,  12,  8,  125, 30,  0, False, {}),
    ("w1_white_10", "กวางสีขาว",    "deer",      5600,  225,  90,  10,  10, 140, 32,  0, False, {}),
    ("w1_white_11", "โคอาล่าสีขาว",  "koala",     7000,  200,  80,  15,  15, 110, 35,  0, False, {}),
    ("w1_white_12", "วัวสีขาว",      "cow",       11000, 270,  90,  25,  10, 110, 50,  0, False, {}),
    ("w1_white_13", "ยีราฟสีขาว",   "giraffe",   9600,  250,  240, 15,  20, 115, 50,  0, False, {}),
    ("w1_white_14", "จิงโจ้สีขาว",   "kangaroo",  12000, 320,  90,  20,  15, 135, 60,  0, False, {}),
    ("w1_white_15", "ฮิปโปสีขาว",    "hippo",     17000, 290,  80,  35,  20, 95,  75,  0, False, {}),
    ("w1_white_16", "กอริลล่าสีขาว", "gorilla",   19000, 410,  100, 30,  15, 115, 90,  0, False, {}),
    ("w1_white_17", "แพนด้าสีขาว",   "panda",     22000, 370,  90,  35,  25, 105, 100, 0, False, {}),
    ("w1_white_18", "หมีสีขาว",     "bear",      24000, 440,  100, 35,  20, 110, 110, 0, False, {}),
    ("w1_white_19", "ช้างสีขาว",     "elephant",  36000, 510,  120, 50,  30, 90,  160, 0, False, {}),
    ("w1_white_20", "พญานาคสีขาว",  "boss",      65000, 680,  260, 45,  60, 95,  350, 0, True,  {}),
])
# ================= enemy_system.py (ส่วนที่ 6 / 20) =================
# 🌍 โลกที่ 1 : 2. เผ่าสีแดง — 17 ตัว
_reg_tribe(1, "red", [
    ("w1_red_1",  "ไก่แดง",      "chicken",  5000,   140, 60,  25,  10,  85,  22,  0, False, {}),
    ("w1_red_2",  "กระต่ายแดง",  "rabbit",   6400,   165, 70,  30,  15,  90,  28,  0, False, {}),
    ("w1_red_3",  "แมวแดง",     "cat",      8000,   205, 70,  35,  15,  92,  35,  0, False, {"slow": (0.25, 2.5)}),
    ("w1_red_4",  "ลิงแดง",      "monkey",   9000,   225, 140, 35,  20,  95,  40,  0, False, {"silence": (0.30, 2.0)}),
    ("w1_red_5",  "งูแดง",      "snake",    10000,  255, 90,  40,  25,  92,  45,  0, False, {"poison": (0.35, 4.0, 90)}),
    ("w1_red_6",  "ปลาหมึกแดง",  "squid",    13000,  240, 160, 45,  35,  88,  55,  0, False, {"dmg_reduce": (0.30, 3.0, 0.25)}),
    ("w1_red_7",  "โคอาล่าแดง",  "koala",    16000,  300, 180, 55,  30,  85,  72,  0, False, {"wave": (0.35, 250)}),
    ("w1_red_8",  "แมวน้ำแดง",   "seal",     18000,  285, 80,  65,  30,  82,  75,  0, False, {}),
    ("w1_red_9",  "หมูแดง",      "pig",      22000,  330, 80,  75,  35,  80,  90,  0, False, {}),
    ("w1_red_10", "ปูแดง",       "crab",     26000,  315, 80,  95,  40,  78,  110, 0, False, {"survive": True}),
    ("w1_red_11", "ยีราฟแดง",    "giraffe",  24000,  360, 250, 60,  45,  85,  105, 0, False, {}),
    ("w1_red_12", "แรดแดง",      "rhino",    36000,  410, 90,  110, 45,  80,  150, 0, False, {"armor_regen": (0.50, 3.0, 10.0)}),
    ("w1_red_13", "กระทิงแดง",   "bull",     34000,  465, 90,  100, 40,  85,  145, 0, False, {"knockback": (0.30, 120)}),
    ("w1_red_14", "เสือแดง",     "tiger",    40000,  520, 100, 95,  50,  92,  170, 0, False, {}),
    ("w1_red_15", "สิงโตแดง",    "lion",     56000,  580, 120, 120, 65,  88,  240, 0, False, {"knockup": (0.35, 1.2)}),
    ("w1_red_16", "ช้างแดง",     "elephant", 70000,  610, 120, 150, 70,  72,  300, 0, False, {}),
    ("w1_red_17", "มังกรแดง",    "boss",     115000, 820, 280, 180, 120, 80,  580, 0, True,  {"wave": (0.40, 350), "knockback": (0.40, 150)}),
])
# ================= enemy_system.py (ส่วนที่ 7 / 20) =================
# 🌍 โลกที่ 1 : 3. เผ่าสีดำ — 16 ตัว & 4. เผ่าสีทอง — 13 ตัว
_reg_tribe(1, "black", [
    ("w1_black_1",  "ไก่ดำ",      "chicken",  4400,  120, 60,  10, 15,  195, 24,  0, False, {"fast_atk": 0.55}),
    ("w1_black_2",  "นกดำ",      "bird",     5200,  140, 180, 10, 20,  210, 28,  0, False, {"fast_atk": 0.60, "flying": True}),
    ("w1_black_3",  "ลิงดำ",      "monkey",   9000,  165, 130, 20, 25,  185, 45,  0, False, {"fast_atk": 0.65, "dmg_reduce": (0.25, 2.5, 0.30)}),
    ("w1_black_4",  "หมาดำ",     "dog",      9600,  185, 80,  25, 20,  195, 46,  0, False, {"fast_atk": 0.55}),
    ("w1_black_5",  "งูดำ",      "snake",    8400,  195, 90,  15, 30,  190, 45,  0, False, {"fast_atk": 0.60, "poison": (0.25, 3.0, 80)}),
    ("w1_black_6",  "แกะดำ",     "sheep",    12000, 175, 75,  30, 25,  175, 62,  0, False, {"fast_atk": 0.65, "knockup": (0.20, 1.0)}),
    ("w1_black_7",  "แพะดำ",     "goat",     11600, 195, 80,  28, 25,  185, 62,  0, False, {"fast_atk": 0.65, "knockback": (0.25, 100)}),
    ("w1_black_8",  "จิงโจ้ดำ",   "kangaroo", 17000, 235, 90,  35, 30,  195, 82,  0, False, {"fast_atk": 0.50}),
    ("w1_black_9",  "วัวดำ",      "cow",      22000, 255, 90,  45, 30,  185, 98,  0, False, {"fast_atk": 0.60}),
    ("w1_black_10", "กระทิงดำ",   "bull",     23000, 275, 90,  45, 35,  185, 105, 0, False, {"fast_atk": 0.60, "slow": (0.30, 3.0)}),
    ("w1_black_11", "เสือดำ",     "tiger",    20000, 310, 100, 35, 40,  205, 100, 0, False, {"fast_atk": 0.55, "crit": (0.25, 2.0)}),
    ("w1_black_12", "หมีดำ",     "bear",     28000, 295, 100, 50, 40,  175, 125, 0, False, {"fast_atk": 0.65, "armor_shred": (0.30, 3.0, 0.35)}),
    ("w1_black_13", "กอริลล่าดำ", "gorilla",  30000, 335, 100, 55, 35,  180, 135, 0, False, {"fast_atk": 0.55}),
    ("w1_black_14", "สิงโตดำ",    "lion",     36000, 385, 110, 60, 50,  190, 165, 0, False, {"fast_atk": 0.55}),
    ("w1_black_15", "ช้างดำ",     "elephant", 48000, 370, 120, 75, 55,  160, 220, 0, False, {"enrage_50": 2.0}),
    ("w1_black_16", "มังกรดำ",    "boss",     90000, 520, 260, 90, 110, 165, 520, 0, True,  {"fast_atk": 0.65, "wave": (0.35, 320), "stun": (0.25, 1.5)}),
])

_reg_tribe(1, "gold", [
    ("w1_gold_1",  "หมาทอง",      "dog",      12000,  310, 80,  50,  50,  130, 88,  0, False, {"armor_buff": (0.60, 2.5, 8.0)}),
    ("w1_gold_2",  "แมวทอง",      "cat",      11000,  345, 70,  45,  55,  140, 85,  0, False, {"armor_buff": (0.60, 2.5, 8.0), "crit": (0.25, 2.0)}),
    ("w1_gold_3",  "กระต่ายทอง",  "rabbit",   13000,  295, 80,  50,  60,  135, 98,  0, False, {"armor_buff": (0.60, 2.5, 8.0), "poison": (0.35, 4.0, 120)}),
    ("w1_gold_4",  "หมูทอง",      "pig",      22000,  405, 80,  75,  65,  115, 140, 0, False, {"armor_buff": (0.60, 2.5, 8.0)}),
    ("w1_gold_5",  "แกะทอง",      "sheep",    24000,  385, 75,  80,  75,  115, 150, 0, False, {"armor_buff": (0.60, 2.5, 8.0)}),
    ("w1_gold_6",  "เต่าสีทอง",   "turtle",   32000,  330, 70,  120, 100, 95,  195, 0, False, {"armor_buff": (0.80, 3.0, 8.0), "survive": True}),
    ("w1_gold_7",  "ยีราฟสีทอง",  "giraffe",  30000,  475, 250, 75,  95,  120, 195, 0, False, {"armor_buff": (0.60, 2.5, 8.0), "armor_regen": (0.50, 3.0, 10.0)}),
    ("w1_gold_8",  "แรดสีทอง",    "rhino",    44000,  540, 90,  130, 90,  105, 260, 0, False, {"armor_buff": (0.60, 2.5, 8.0), "dmg_reduce": (0.35, 3.0, 0.35)}),
    ("w1_gold_9",  "กระทิงสีทอง", "bull",     42000,  610, 150, 115, 95,  115, 250, 0, False, {"armor_buff": (0.60, 2.5, 8.0), "wave": (0.40, 280)}),
    ("w1_gold_10", "กอริลล่าทอง", "gorilla",  50000,  680, 100, 125, 100, 115, 290, 0, False, {"armor_buff": (0.60, 2.5, 8.0)}),
    ("w1_gold_11", "ฮิปโปทอง",    "hippo",    56000,  580, 85,  140, 110, 95,  325, 0, False, {"armor_buff": (0.60, 2.5, 8.0)}),
    ("w1_gold_12", "ช้างทอง",     "elephant", 72000,  750, 120, 160, 130, 90,  410, 0, False, {"armor_buff": (0.60, 2.5, 8.0), "knockback": (0.35, 140)}),
    ("w1_gold_13", "มังกรสีทอง",  "boss",     125000, 950, 280, 190, 190, 95,  880, 0, True,  {"armor_buff": (0.60, 3.0, 8.0), "silence": (0.40, 3.0), "freeze": (0.30, 1.5)}),
])
# ================= enemy_system.py (ส่วนที่ 8 / 20) =================
# 🌍 โลกที่ 2 : 5. เผ่าเอเลี่ยน (สีเขียวอ่อน) — 19 ตัว
_reg_tribe(2, "alien", [
    ("w2_alien_1",  "ไก่เอเลี่ยน",     "chicken",   16000,  360,  60,  40,  70,  130, 125, 6000,  False, {"barrier_regen": (0.08, 3.0), "dmg_reduce": (0.30, 2.5, 0.30)}),
    ("w2_alien_2",  "ผีเสื้อเอเลี่ยน",  "butterfly", 15000,  345,  130, 35,  80,  145, 130, 5000,  False, {"barrier_regen": (0.08, 3.0), "freeze": (0.25, 1.2), "flying": True}),
    ("w2_alien_3",  "นกเอเลี่ยน",      "bird",      18000,  430,  200, 45,  85,  150, 135, 7000,  False, {"barrier_regen": (0.08, 3.0), "flying": True}),
    ("w2_alien_4",  "แมวเอเลี่ยน",     "cat",       22000,  495,  75,  55,  90,  140, 155, 8000,  False, {"barrier_regen": (0.08, 3.0)}),
    ("w2_alien_5",  "แกะเอเลี่ยน",     "sheep",     28000,  465,  80,  70,  100, 115, 190, 12000, False, {"barrier_regen": (0.08, 3.0)}),
    ("w2_alien_6",  "แพะเอเลี่ยน",     "goat",      29000,  515,  80,  70,  100, 125, 195, 12000, False, {"barrier_regen": (0.08, 3.0)}),
    ("w2_alien_7",  "แมวน้ำเอเลี่ยน",   "seal",      36000,  530,  85,  85,  115, 110, 235, 16000, False, {"barrier_regen": (0.08, 3.0), "slow": (0.35, 3.0)}),
    ("w2_alien_8",  "จิงโจ้เอเลี่ยน",   "kangaroo",  44000,  660,  95,  95,  125, 135, 280, 18000, False, {"barrier_regen": (0.08, 3.0), "knockback": (0.35, 130)}),
    ("w2_alien_9",  "วัวเอเลี่ยน",      "cow",       52000,  695,  90,  110, 130, 110, 320, 22000, False, {"barrier_regen": (0.08, 3.0)}),
    ("w2_alien_10", "ควายเอเลี่ยน",    "buffalo",   56000,  760,  90,  115, 135, 105, 345, 24000, False, {"barrier_regen": (0.08, 3.0)}),
    ("w2_alien_11", "ปูเอเลี่ยน",       "crab",      50000,  630,  80,  140, 150, 95,  360, 30000, False, {"barrier_regen": (0.08, 3.0), "survive": True}),
    ("w2_alien_12", "กระทิงเอเลี่ยน",   "bull",      60000,  855,  95,  120, 140, 115, 380, 26000, False, {"barrier_regen": (0.08, 3.0)}),
    ("w2_alien_13", "แรดเอเลี่ยน",      "rhino",     72000,  825,  95,  145, 160, 100, 445, 36000, False, {"barrier_regen": (0.08, 3.0)}),
    ("w2_alien_14", "หมีเอเลี่ยน",     "bear",      76000,  920,  100, 135, 165, 110, 470, 32000, False, {"barrier_regen": (0.08, 3.0), "enrage_75": 1.5}),
    ("w2_alien_15", "กอริลล่าเอเลี่ยน", "gorilla",   80000,  1020, 105, 140, 165, 115, 490, 34000, False, {"barrier_regen": (0.08, 3.0)}),
    ("w2_alien_16", "เสือเอเลี่ยน",     "tiger",     70000,  1080, 105, 125, 160, 130, 460, 30000, False, {"barrier_regen": (0.08, 3.0), "knockback": (0.40, 150)}),
    ("w2_alien_17", "ฮิปโปเอเลี่ยน",    "hippo",     96000,  890,  90,  165, 180, 95,  580, 44000, False, {"barrier_regen": (0.08, 3.0), "armor_shred": (0.35, 3.5, 0.40)}),
    ("w2_alien_18", "สิงโตเอเลี่ยน",    "lion",      104000, 1180, 120, 170, 200, 120, 650, 50000, False, {"barrier_regen": (0.08, 3.0), "silence": (0.40, 3.0)}),
    ("w2_alien_19", "UFO",             "boss",      185000, 1480, 320, 220, 300, 100, 1350, 90000, True, {"barrier_regen": (0.08, 3.0), "knockup": (0.45, 1.5), "wave": (0.45, 380), "flying": True}),
])
# ================= enemy_system.py (ส่วนที่ 9 / 20) =================
# 🌍 โลกที่ 2 : 6. เผ่าสายฟ้า — 14 ตัว & 7. เผ่าโลหะ — 12 ตัว
_reg_tribe(2, "thunder", [
    ("w2_thunder_1",  "ไก่สายฟ้า",     "chicken",  12000,  580,  65,  25,  60,  88,  125, 0, False, {"fast_atk": 0.70, "thunder_blast": (0.15, 80, 0.70)}),
    ("w2_thunder_2",  "กบสายฟ้า",      "frog",     16000,  680,  85,  30,  70,  88,  145, 0, False, {"fast_atk": 0.70, "thunder_blast": (0.20, 80, 0.70)}),
    ("w2_thunder_3",  "นกสายฟ้า",      "bird",     17000,  745,  210, 30,  80,  95,  155, 0, False, {"fast_atk": 0.70, "thunder_blast": (0.20, 80, 0.70), "slow": (0.25, 2.0), "flying": True}),
    ("w2_thunder_4",  "แมวสายฟ้า",     "cat",      20000,  910,  75,  40,  85,  95,  180, 0, False, {"fast_atk": 0.65, "thunder_blast": (0.25, 80, 0.75), "crit": (0.20, 2.0)}),
    ("w2_thunder_5",  "งูสายฟ้า",      "snake",    22000,  980,  95,  40,  95,  92,  195, 0, False, {"fast_atk": 0.65, "thunder_blast": (0.25, 80, 0.75)}),
    ("w2_thunder_6",  "ลิงสายฟ้า",     "monkey",   26000,  945,  150, 50,  100, 92,  220, 0, False, {"fast_atk": 0.65, "thunder_blast": (0.30, 80, 0.75), "silence": (0.30, 2.5)}),
    ("w2_thunder_7",  "จิงโจ้สายฟ้า",  "kangaroo", 32000,  1180, 95,  60,  110, 95,  265, 0, False, {"fast_atk": 0.65, "thunder_blast": (0.30, 90, 0.80)}),
    ("w2_thunder_8",  "กวางสายฟ้า",    "deer",     30000,  1110, 90,  55,  105, 95,  250, 0, False, {"fast_atk": 0.65, "thunder_blast": (0.25, 85, 0.75)}),
    ("w2_thunder_9",  "เสือสายฟ้า",    "tiger",    40000,  1450, 105, 70,  130, 98,  320, 0, False, {"fast_atk": 0.60, "thunder_blast": (0.35, 85, 0.80), "stun": (0.25, 1.2)}),
    ("w2_thunder_10", "กระทิงสายฟ้า",  "bull",     48000,  1550, 95,  85,  135, 85,  375, 0, False, {"fast_atk": 0.65, "thunder_blast": (0.35, 90, 0.80)}),
    ("w2_thunder_11", "กอริลล่าสายฟ้า","gorilla",  56000,  1720, 105, 95,  150, 88,  430, 0, False, {"fast_atk": 0.65, "thunder_blast": (0.40, 95, 0.85)}),
    ("w2_thunder_12", "สิงโตสายฟ้า",   "lion",     64000,  1920, 120, 105, 170, 90,  495, 0, False, {"fast_atk": 0.60, "thunder_blast": (0.45, 95, 0.85), "armor_shred": (0.35, 3.0, 0.40)}),
    ("w2_thunder_13", "ช้างสายฟ้า",    "elephant", 80000,  2050, 130, 130, 190, 78,  605, 0, False, {"fast_atk": 0.65, "thunder_blast": (0.50, 100, 0.90)}),
    ("w2_thunder_14", "มังกรสายฟ้า",   "boss",     130000, 2550, 300, 160, 260, 82,  1250,0, True,  {"fast_atk": 0.65, "thunder_blast": (0.60, 110, 1.00), "stun": (0.35, 1.5), "wave": (0.40, 350)}),
])

_reg_tribe(2, "metal", [
    ("w2_metal_1",  "ไก่โลหะ",     "chicken",  8,  410,  60,  999, 999, 135, 140, 0, False, {"metal": True}),
    ("w2_metal_2",  "แมวโลหะ",     "cat",      12, 550,  75,  999, 999, 145, 175, 0, False, {"metal": True}),
    ("w2_metal_3",  "หมาโลหะ",     "dog",      15, 620,  80,  999, 999, 140, 210, 0, False, {"metal": True}),
    ("w2_metal_4",  "งูโลหะ",      "snake",    14, 690,  90,  999, 999, 140, 210, 0, False, {"metal": True, "poison": (0.35, 4.0, 240)}),
    ("w2_metal_5",  "ปูโลหะ",      "crab",     22, 650,  80,  999, 999, 105, 290, 0, False, {"metal": True, "survive": True}),
    ("w2_metal_6",  "เต่าโลหะ",    "turtle",   26, 580,  75,  999, 999, 95,  320, 0, False, {"metal": True}),
    ("w2_metal_7",  "จิงโจ้โลหะ",  "kangaroo", 25, 860,  95,  999, 999, 140, 320, 0, False, {"metal": True, "knockback": (0.35, 140)}),
    ("w2_metal_8",  "วัวโลหะ",     "cow",      32, 930,  90,  999, 999, 115, 390, 0, False, {"metal": True}),
    ("w2_metal_9",  "แรดโลหะ",     "rhino",    40, 1040, 95,  999, 999, 105, 480, 0, False, {"metal": True, "stun": (0.30, 1.5)}),
    ("w2_metal_10", "กอริลล่าโลหะ","gorilla",  45, 1210, 105, 999, 999, 120, 550, 0, False, {"metal": True}),
    ("w2_metal_11", "ฮิปโปโลหะ",   "hippo",    58, 1110, 90,  999, 999, 95,  690, 0, False, {"metal": True}),
    ("w2_metal_12", "ช้างโลหะ",    "boss",     75, 1420, 120, 999, 999, 90,  1180,0, True,  {"metal": True, "wave": (0.45, 320), "knockback": (0.45, 160)}),
])
# ================= enemy_system.py (ส่วนที่ 10 / 20) =================
# 🌍 โลกที่ 2 : 8. เผ่าเทพ — 14 ตัว
_reg_tribe(2, "god", [
    ("w2_god_1",  "ผีเสื้อเทพ",  "butterfly", 18000,  515,  140, 50,  110, 145, 175, 0, False, {"revive": 1, "flying": True}),
    ("w2_god_2",  "นกเทพ",      "bird",      22000,  620,  220, 60,  120, 150, 205, 0, False, {"revive": 1, "flying": True}),
    ("w2_god_3",  "แกะเทพ",     "sheep",     30000,  585,  80,  85,  135, 115, 265, 0, False, {"revive": 1, "armor_buff": (0.60, 2.5, 8.0)}),
    ("w2_god_4",  "กวางเทพ",    "deer",      32000,  725,  95,  85,  140, 140, 280, 0, False, {"revive": 1}),
    ("w2_god_5",  "ม้า/วัวเทพ", "cow",       44000,  830,  95,  110, 155, 120, 360, 0, False, {"revive": 1}),
    ("w2_god_6",  "ยีราฟเทพ",   "giraffe",   48000,  900,  270, 105, 170, 120, 400, 0, False, {"revive": 1, "dmg_reduce": (0.35, 3.0, 0.35)}),
    ("w2_god_7",  "จิงโจ้เทพ",  "kangaroo",  52000,  1000, 100, 120, 165, 135, 440, 0, False, {"revive": 1}),
    ("w2_god_8",  "กอริลล่าเทพ","gorilla",   64000,  1210, 110, 140, 180, 115, 525, 0, False, {"revive": 1, "knockup": (0.35, 1.3)}),
    ("w2_god_9",  "แรดเทพ",     "rhino",     76000,  1140, 100, 165, 195, 105, 615, 0, False, {"revive": 1}),
    ("w2_god_10", "เสือเทพ",    "tiger",     70000,  1350, 110, 145, 190, 130, 580, 0, False, {"revive": 1, "crit": (0.30, 2.0)}),
    ("w2_god_11", "ฮิปโปเทพ",   "hippo",     90000,  1175, 95,  180, 210, 95,  725, 0, False, {"revive": 1}),
    ("w2_god_12", "สิงโตเทพ",   "lion",      100000, 1520, 125, 190, 230, 120, 810, 0, False, {"revive": 1, "silence": (0.40, 3.0)}),
    ("w2_god_13", "ช้างเทพ",    "elephant",  120000, 1620, 130, 220, 250, 90,  975, 0, False, {"revive": 1}),
    ("w2_god_14", "พญานาคเทพ",  "boss",      175000, 1920, 320, 240, 320, 100, 1750,0, True,  {"revive": 1, "wave": (0.45, 380), "dmg_buff": (0.40, 4.0)}),
])
# ================= enemy_system.py (ส่วนที่ 11 / 20) =================
# 🌍 โลกที่ 3 : 9. เผ่ากระดูก — 13 ตัว & 10. เผ่าปีศาจ — 14 ตัว
_reg_tribe(3, "bone", [
    ("w3_bone_1",  "ไก่กระดูก",     "chicken",  44000,  780,  65,  110, 90,  135, 340,  0, False, {"lifesteal": 0.30}),
    ("w3_bone_2",  "หมากระดูก",     "dog",      60000,  950,  80,  135, 110, 140, 435,  0, False, {"lifesteal": 0.35}),
    ("w3_bone_3",  "งูกระดูก",      "snake",    56000,  1060, 95,  125, 120, 140, 415,  0, False, {"lifesteal": 0.40, "poison": (0.35, 4.0, 320)}),
    ("w3_bone_4",  "นกกระดูก",      "bird",     52000,  1000, 220, 115, 125, 150, 395,  0, False, {"lifesteal": 0.30, "flying": True}),
    ("w3_bone_5",  "แพะกระดูก",     "goat",     76000,  1120, 85,  160, 130, 125, 530,  0, False, {"lifesteal": 0.35}),
    ("w3_bone_6",  "จิงโจ้กระดูก",  "kangaroo", 90000,  1340, 95,  180, 145, 135, 615,  0, False, {"lifesteal": 0.40, "knockback": (0.35, 140)}),
    ("w3_bone_7",  "วัวกระดูก",     "cow",      110000, 1400, 95,  210, 160, 115, 740,  0, False, {"lifesteal": 0.40}),
    ("w3_bone_8",  "หมีกระดูก",     "bear",     130000, 1620, 105, 235, 180, 110, 870,  0, False, {"lifesteal": 0.45, "armor_shred": (0.35, 3.5, 0.40)}),
    ("w3_bone_9",  "เสือกระดูก",    "tiger",    120000, 1790, 110, 215, 185, 130, 825,  0, False, {"lifesteal": 0.50, "crit": (0.30, 2.0)}),
    ("w3_bone_10", "กอริลล่ากระดูก","gorilla",  144000, 1850, 110, 250, 190, 115, 955,  0, False, {"lifesteal": 0.45}),
    ("w3_bone_11", "แรดกระดูก",     "rhino",    170000, 1740, 100, 290, 210, 105, 1110, 0, False, {"lifesteal": 0.40}),
    ("w3_bone_12", "ช้างกระดูก",    "elephant", 220000, 2080, 130, 340, 240, 90,  1430, 0, False, {"lifesteal": 0.50}),
    ("w3_bone_13", "มังกรกระดูก",   "boss",     320000, 2550, 300, 380, 320, 95,  2350, 0, True,  {"lifesteal": 0.60, "dmg_reduce": (0.40, 3.5, 0.40), "wave": (0.45, 380)}),
])

_reg_tribe(3, "demon", [
    ("w3_demon_1",  "แมวปีศาจ",     "cat",      80000,  720,  80,  220, 200, 95,  510,  0, False, {"fast_atk": 1.35, "armor_shred": (0.40, 3.5, 0.40), "poison": (0.40, 4.0, 300)}),
    ("w3_demon_2",  "แพะปีศาจ",     "goat",     104000, 840,  85,  250, 220, 92,  635,  0, False, {"fast_atk": 1.35, "armor_shred": (0.40, 3.5, 0.40), "poison": (0.40, 4.0, 325)}),
    ("w3_demon_3",  "หมูปีศาจ",     "pig",      130000, 920,  85,  280, 240, 88,  775,  0, False, {"fast_atk": 1.35, "armor_shred": (0.40, 3.5, 0.40), "poison": (0.40, 4.0, 350)}),
    ("w3_demon_4",  "งูปีศาจ",      "snake",    116000, 980,  100, 260, 250, 95,  710,  0, False, {"fast_atk": 1.35, "armor_shred": (0.45, 3.5, 0.40), "poison": (0.45, 4.0, 360), "silence": (0.35, 3.0)}),
    ("w3_demon_5",  "ปูปีศาจ",      "crab",     150000, 890,  85,  330, 270, 82,  890,  0, False, {"fast_atk": 1.35, "armor_shred": (0.40, 3.5, 0.40), "poison": (0.40, 4.0, 360), "survive": True}),
    ("w3_demon_6",  "วัวปีศาจ",     "cow",      176000, 1060, 95,  350, 280, 88,  1040, 0, False, {"fast_atk": 1.35, "armor_shred": (0.45, 3.5, 0.45), "poison": (0.45, 4.0, 375)}),
    ("w3_demon_7",  "กระทิงปีศาจ",  "bull",     190000, 1180, 100, 370, 290, 90,  1120, 0, False, {"fast_atk": 1.35, "armor_shred": (0.45, 3.5, 0.45), "poison": (0.45, 4.0, 390), "knockback": (0.35, 150)}),
    ("w3_demon_8",  "หมีปีศาจ",     "bear",     220000, 1240, 105, 400, 320, 88,  1290, 0, False, {"fast_atk": 1.35, "armor_shred": (0.45, 3.5, 0.45), "poison": (0.45, 4.0, 400)}),
    ("w3_demon_9",  "กอริลล่าปีศาจ","gorilla",  240000, 1320, 110, 420, 330, 90,  1420, 0, False, {"fast_atk": 1.35, "armor_shred": (0.45, 3.5, 0.45), "poison": (0.45, 4.0, 425)}),
    ("w3_demon_10", "แรดปีศาจ",     "rhino",    280000, 1260, 100, 470, 360, 85,  1640, 0, False, {"fast_atk": 1.35, "armor_shred": (0.45, 3.5, 0.45), "poison": (0.45, 4.0, 440), "armor_buff": (0.70, 3.0, 9.0)}),
    ("w3_demon_11", "ฮิปโปปีศาจ",   "hippo",    320000, 1290, 95,  510, 390, 80,  1850, 0, False, {"fast_atk": 1.35, "armor_shred": (0.50, 4.0, 0.50), "poison": (0.50, 4.0, 450)}),
    ("w3_demon_12", "สิงโตปีศาจ",   "lion",     300000, 1460, 120, 480, 400, 92,  1780, 0, False, {"fast_atk": 1.35, "armor_shred": (0.50, 4.0, 0.50), "poison": (0.50, 4.0, 465), "stun": (0.30, 1.5)}),
    ("w3_demon_13", "ช้างปีศาจ",    "elephant", 380000, 1520, 130, 560, 440, 75,  2220, 0, False, {"fast_atk": 1.35, "armor_shred": (0.50, 4.0, 0.50), "poison": (0.50, 4.0, 480)}),
    ("w3_demon_14", "มังกรปีศาจ",   "boss",     550000, 1890, 300, 650, 550, 82,  3400, 0, True,  {"fast_atk": 1.30, "armor_shred": (0.55, 4.0, 0.55), "poison": (0.55, 4.0, 600), "wave": (0.45, 400), "knockup": (0.40, 1.5)}),
])
# ================= enemy_system.py (ส่วนที่ 12 / 20) =================
# 🌍 โลกที่ 3 : 11. เผ่าดาว — 13 ตัว & 12. เผ่า AI — 13 ตัว
_reg_tribe(3, "star", [
    ("w3_star_1",  "ผีเสื้อดาว",  "butterfly", 50000,  840,  140, 120, 180, 145, 405,  0, False, {"warp": (0.20, 250), "flying": True}),
    ("w3_star_2",  "กระต่ายดาว",  "rabbit",    60000,  930,  80,  140, 190, 140, 455,  0, False, {"warp": (0.20, 250)}),
    ("w3_star_3",  "นกดาว",      "bird",      64000,  1010, 230, 145, 210, 150, 490,  0, False, {"warp": (0.25, 250), "slow": (0.30, 3.0), "flying": True}),
    ("w3_star_4",  "แมวดาว",     "cat",       72000,  1120, 80,  160, 220, 140, 540,  0, False, {"warp": (0.25, 280)}),
    ("w3_star_5",  "แกะดาว",     "sheep",     90000,  1040, 80,  190, 240, 115, 645,  0, False, {"warp": (0.25, 280)}),
    ("w3_star_6",  "แมวน้ำดาว",   "seal",      100000, 1150, 90,  210, 255, 110, 720,  0, False, {"warp": (0.30, 300)}),
    ("w3_star_7",  "จิงโจ้ดาว",  "kangaroo",  116000, 1380, 100, 230, 270, 135, 825,  0, False, {"warp": (0.30, 300), "knockup": (0.35, 1.3)}),
    ("w3_star_8",  "ยีราฟดาว",   "giraffe",   124000, 1440, 280, 240, 290, 120, 890,  0, False, {"warp": (0.35, 300), "silence": (0.35, 3.0)}),
    ("w3_star_9",  "แพนด้าดาว",  "panda",     150000, 1520, 100, 280, 310, 105, 1050, 0, False, {"warp": (0.35, 320)}),
    ("w3_star_10", "เสือดาว",    "tiger",     140000, 1740, 110, 265, 320, 130, 1010, 0, False, {"warp": (0.40, 320), "crit": (0.30, 2.0)}),
    ("w3_star_11", "กอริลล่าดาว","gorilla",   170000, 1850, 110, 300, 340, 115, 1185, 0, False, {"warp": (0.40, 350)}),
    ("w3_star_12", "ช้างดาว",    "elephant",  230000, 2020, 130, 370, 400, 90,  1590, 0, False, {"warp": (0.45, 380)}),
    ("w3_star_13", "พญานาคดาว",  "boss",      340000, 2450, 320, 420, 520, 100, 2650, 0, True,  {"warp": (0.55, 420), "freeze": (0.35, 1.5), "wave": (0.45, 400)}),
])

_reg_tribe(3, "ai", [
    ("w3_ai_1",  "ไก่ AI",     "chicken",  48000,  900,  65,  160, 160, 135, 415,  0, False, {"immortal_50": (1.5, 15.0)}),
    ("w3_ai_2",  "หมา AI",     "dog",      68000,  1100, 85,  190, 190, 140, 530,  0, False, {"immortal_50": (1.5, 15.0)}),
    ("w3_ai_3",  "นก AI",      "bird",     64000,  1150, 240, 180, 200, 150, 510,  0, False, {"immortal_50": (1.5, 15.0), "flying": True}),
    ("w3_ai_4",  "ลิง AI",     "monkey",   80000,  1240, 160, 210, 220, 130, 615,  0, False, {"immortal_50": (2.0, 15.0), "silence": (0.35, 3.0)}),
    ("w3_ai_5",  "งู AI",      "snake",    76000,  1320, 100, 200, 225, 140, 595,  0, False, {"immortal_50": (2.0, 15.0)}),
    ("w3_ai_6",  "ปู AI",      "crab",     110000, 1260, 85,  270, 260, 95,  805,  0, False, {"immortal_50": (2.5, 15.0), "armor_regen": (0.60, 3.0, 10.0)}),
    ("w3_ai_7",  "จิงโจ้ AI",  "kangaroo", 120000, 1520, 100, 280, 270, 135, 880,  0, False, {"immortal_50": (2.0, 15.0)}),
    ("w3_ai_8",  "วัว AI",     "cow",      150000, 1600, 95,  320, 300, 115, 1080, 0, False, {"immortal_50": (2.5, 15.0)}),
    ("w3_ai_9",  "แรด AI",     "rhino",    180000, 1680, 100, 360, 330, 105, 1270, 0, False, {"immortal_50": (2.5, 15.0), "knockback": (0.35, 150)}),
    ("w3_ai_10", "เสือ AI",    "tiger",    160000, 1900, 110, 330, 330, 130, 1165, 0, False, {"immortal_50": (2.0, 15.0), "armor_shred": (0.35, 3.5, 0.45)}),
    ("w3_ai_11", "กอริลล่า AI","gorilla",  190000, 2020, 110, 370, 350, 115, 1355, 0, False, {"immortal_50": (2.5, 15.0)}),
    ("w3_ai_12", "ช้าง AI",    "elephant", 260000, 2180, 130, 450, 420, 90,  1820, 0, False, {"immortal_50": (3.0, 16.0)}),
    ("w3_ai_13", "มังกร AI",   "boss",     380000, 2650, 320, 520, 520, 95,  2980, 0, True,  {"immortal_50": (3.5, 16.0), "stun": (0.35, 1.5), "wave": (0.45, 400)}),
])
# ================= enemy_system.py (ส่วนที่ 13 / 20) =================
# 🌍 โลกที่ 3 : 13. เผ่าน้ำ — 13 ตัว & 🌍 โลกที่ 4 : 14. เผ่าซอมบี้ — 14 ตัว
_reg_tribe(3, "water", [
    ("w3_water_1",  "กบน้ำ",      "frog",     64000,  930,  85,  140, 180, 125, 475,  0, False, {"hp_regen": (0.05, 4.0)}),
    ("w3_water_2",  "ปลาหมึกน้ำ",  "squid",    84000,  1060, 190, 170, 220, 115, 605,  0, False, {"hp_regen": (0.05, 4.0), "slow": (0.35, 3.0)}),
    ("w3_water_3",  "แมวน้ำน้ำ",   "seal",     100000, 1150, 90,  200, 240, 110, 710,  0, False, {"hp_regen": (0.06, 4.0)}),
    ("w3_water_4",  "ปูน้ำ",      "crab",     120000, 1120, 85,  250, 260, 95,  825,  0, False, {"hp_regen": (0.06, 4.0), "armor_buff": (0.65, 3.0, 9.0)}),
    ("w3_water_5",  "เต่าน้ำ",    "turtle",   150000, 1040, 80,  300, 300, 88,  995,  0, False, {"hp_regen": (0.08, 4.0)}),
    ("w3_water_6",  "งูน้ำ",      "snake",    110000, 1340, 100, 210, 260, 140, 785,  0, False, {"hp_regen": (0.05, 4.0), "poison": (0.40, 4.0, 420)}),
    ("w3_water_7",  "ควายน้ำ",    "buffalo",  164000, 1480, 95,  290, 310, 105, 1110, 0, False, {"hp_regen": (0.06, 4.0)}),
    ("w3_water_8",  "ยีราฟน้ำ",   "giraffe",  156000, 1540, 270, 270, 320, 120, 1080, 0, False, {"hp_regen": (0.06, 4.0)}),
    ("w3_water_9",  "หมีน้ำ",     "bear",     190000, 1710, 105, 320, 350, 110, 1290, 0, False, {"hp_regen": (0.07, 4.0)}),
    ("w3_water_10", "ฮิปโปน้ำ",   "hippo",    230000, 1620, 95,  380, 390, 95,  1535, 0, False, {"hp_regen": (0.08, 4.0), "knockback": (0.40, 160)}),
    ("w3_water_11", "สิงโตน้ำ",   "lion",     210000, 1900, 120, 350, 380, 120, 1430, 0, False, {"hp_regen": (0.07, 4.0)}),
    ("w3_water_12", "ช้างน้ำ",    "elephant", 290000, 2060, 130, 440, 450, 90,  1930, 0, False, {"hp_regen": (0.08, 4.0)}),
    ("w3_water_13", "พญานาคน้ำ",  "boss",     410000, 2550, 330, 500, 580, 95,  3100, 0, True,  {"hp_regen": (0.10, 4.0), "wave": (0.45, 420), "dmg_reduce": (0.40, 3.5, 0.40)}),
])

_reg_tribe(4, "zombie", [
    ("w4_zombie_1",  "ไก่ซอมบี้",     "chicken",  130000, 1650, 65,  260, 220, 125, 950,  0, False, {"burrow": (250, 1.2)}),
    ("w4_zombie_2",  "หมาซอมบี้",     "dog",      170000, 1950, 85,  310, 260, 130, 1220, 0, False, {"burrow": (280, 1.2)}),
    ("w4_zombie_3",  "แมวซอมบี้",     "cat",      160000, 2100, 80,  290, 270, 130, 1165, 0, False, {"burrow": (280, 1.2), "crit": (0.30, 2.0)}),
    ("w4_zombie_4",  "งูซอมบี้",      "snake",    180000, 2250, 100, 320, 290, 130, 1290, 0, False, {"burrow": (280, 1.2), "poison": (0.40, 4.0, 650)}),
    ("w4_zombie_5",  "แพะซอมบี้",     "goat",     220000, 2150, 85,  370, 320, 115, 1535, 0, False, {"burrow": (300, 1.5)}),
    ("w4_zombie_6",  "หมูซอมบี้",     "pig",      270000, 2350, 85,  430, 360, 105, 1855, 0, False, {"burrow": (300, 1.5)}),
    ("w4_zombie_7",  "จิงโจ้ซอมบี้",  "kangaroo", 300000, 2720, 100, 460, 390, 125, 2065, 0, False, {"burrow": (320, 1.5), "knockup": (0.35, 1.4)}),
    ("w4_zombie_8",  "วัวซอมบี้",     "cow",      370000, 2850, 95,  540, 440, 105, 2490, 0, False, {"burrow": (320, 1.5)}),
    ("w4_zombie_9",  "หมีซอมบี้",     "bear",     440000, 3220, 110, 610, 500, 100, 2915, 0, False, {"burrow": (320, 1.5), "armor_shred": (0.40, 3.5, 0.45)}),
    ("w4_zombie_10", "กอริลล่าซอมบี้","gorilla",  480000, 3480, 110, 650, 530, 105, 3180, 0, False, {"burrow": (350, 1.5)}),
    ("w4_zombie_11", "แรดซอมบี้",     "rhino",    560000, 3350, 100, 740, 580, 95,  3655, 0, False, {"burrow": (350, 1.5), "survive": True}),
    ("w4_zombie_12", "ฮิปโปซอมบี้",   "hippo",    64000, 3300, 95,  820, 640, 88,  4130, 0, False, {"burrow": (350, 1.8)}),
    ("w4_zombie_13", "ช้างซอมบี้",    "elephant", 760000, 3850, 130, 920, 720, 82,  4875, 0, False, {"burrow": (380, 1.8)}),
    ("w4_zombie_14", "มังกรซอมบี้",   "boss",     1050000,4750, 310, 1100,950, 88,  7450, 0, True,  {"burrow": (400, 1.8), "silence": (0.45, 3.5), "poison": (0.45, 4.0, 850), "wave": (0.45, 420)}),
])
# ================= enemy_system.py (ส่วนที่ 14 / 20) =================
# 🌍 โลกที่ 4 : 15. เผ่าน้ำแข็ง — 13 ตัว & 16. เผ่า Venom — 12 ตัว
_reg_tribe(4, "ice", [
    ("w4_ice_1",  "ผีเสื้อน้ำแข็ง", "butterfly", 120000, 1550, 150, 240, 340, 140, 1005, 0, False, {"freeze": (0.25, 1.2), "flying": True}),
    ("w4_ice_2",  "กบน้ำแข็ง",     "frog",      150000, 1720, 90,  280, 380, 120, 1185, 0, False, {"freeze": (0.25, 1.2)}),
    ("w4_ice_3",  "นกน้ำแข็ง",     "bird",      160000, 1900, 240, 290, 400, 145, 1270, 0, False, {"freeze": (0.30, 1.2), "slow": (0.35, 3.0), "flying": True}),
    ("w4_ice_4",  "แมวน้ำแข็ง",    "cat",       190000, 2150, 80,  330, 440, 135, 1480, 0, False, {"freeze": (0.30, 1.3)}),
    ("w4_ice_5",  "แมวน้ำน้ำแข็ง",  "seal",      250000, 2220, 90,  410, 500, 105, 1885, 0, False, {"freeze": (0.30, 1.3)}),
    ("w4_ice_6",  "แกะน้ำแข็ง",    "sheep",     260000, 2100, 85,  430, 520, 110, 1950, 0, False, {"freeze": (0.30, 1.3), "armor_buff": (0.70, 3.0, 9.0)}),
    ("w4_ice_7",  "กวางน้ำแข็ง",   "deer",      280000, 2480, 95,  450, 550, 135, 2095, 0, False, {"freeze": (0.35, 1.4)}),
    ("w4_ice_8",  "แพนด้าน้ำแข็ง", "panda",     380000, 2720, 105, 560, 650, 100, 2755, 0, False, {"freeze": (0.35, 1.4)}),
    ("w4_ice_9",  "หมีน้ำแข็ง",    "bear",      460000, 3100, 110, 640, 730, 105, 3285, 0, False, {"freeze": (0.40, 1.5), "armor_shred": (0.40, 3.5, 0.45)}),
    ("w4_ice_10", "เสือน้ำแข็ง",   "tiger",     420000, 3350, 110, 590, 700, 125, 3070, 0, False, {"freeze": (0.40, 1.5), "crit": (0.35, 2.0)}),
    ("w4_ice_11", "แรดน้ำแข็ง",    "rhino",     540000, 3220, 100, 720, 800, 100, 3815, 0, False, {"freeze": (0.40, 1.5)}),
    ("w4_ice_12", "ช้างน้ำแข็ง",   "elephant",  720000, 3720, 130, 880, 950, 85,  4980, 0, False, {"freeze": (0.45, 1.6)}),
    ("w4_ice_13", "มังกรน้ำแข็ง",  "boss",      1020000,4600, 320, 1050,1250,90,  7950, 0, True,  {"freeze": (0.55, 1.8), "wave": (0.45, 420), "dmg_reduce": (0.45, 3.5, 0.45)}),
])

_reg_tribe(4, "venom", [
    ("w4_venom_1",  "ไก่ Venom",     "chicken",  124000, 1800, 65,  250, 300, 140, 1040, 0, False, {"stealth": (2.5, 11.0)}),
    ("w4_venom_2",  "งู Venom",      "snake",    170000, 2300, 100, 310, 370, 145, 1355, 0, False, {"stealth": (3.0, 11.0), "poison": (0.45, 4.0, 750)}),
    ("w4_venom_3",  "แมว Venom",     "cat",      180000, 2480, 80,  320, 380, 145, 1430, 0, False, {"stealth": (3.0, 11.0), "crit": (0.35, 2.0)}),
    ("w4_venom_4",  "ลิง Venom",     "monkey",   220000, 2400, 160, 370, 430, 135, 1695, 0, False, {"stealth": (2.5, 11.0), "silence": (0.40, 3.0)}),
    ("w4_venom_5",  "ปลาหมึก Venom", "squid",    240000, 2550, 200, 390, 460, 120, 1855, 0, False, {"stealth": (3.2, 12.0)}),
    ("w4_venom_6",  "จิงโจ้ Venom",  "kangaroo", 310000, 2980, 100, 480, 530, 140, 2330, 0, False, {"stealth": (3.0, 11.0)}),
    ("w4_venom_7",  "กวาง Venom",    "deer",     290000, 2850, 95,  460, 510, 145, 2205, 0, False, {"stealth": (3.0, 11.0)}),
    ("w4_venom_8",  "เสือ Venom",    "tiger",    400000, 3600, 110, 570, 640, 135, 2965, 0, False, {"stealth": (3.2, 12.0), "armor_shred": (0.40, 3.5, 0.50)}),
    ("w4_venom_9",  "กอริลล่า Venom","gorilla",  460000, 3720, 110, 640, 700, 120, 3340, 0, False, {"stealth": (3.0, 11.0)}),
    ("w4_venom_10", "สิงโต Venom",   "lion",     540000, 4100, 125, 720, 790, 125, 3920, 0, False, {"stealth": (3.2, 12.0)}),
    ("w4_venom_11", "ช้าง Venom",    "elephant", 700000, 4250, 130, 860, 920, 95,  4925, 0, False, {"stealth": (3.2, 12.0)}),
    ("w4_venom_12", "พญานาค Venom",  "boss",     980000, 5000, 330, 1000,1200,100, 7650, 0, True,  {"stealth": (4.0, 13.0), "poison": (0.50, 4.0, 1000), "wave": (0.45, 450)}),
])
# ================= enemy_system.py (ส่วนที่ 15 / 20) =================
# 🌍 โลกที่ 5 : 17. เผ่าซากวัตถุ / Relic — 13 ตัว & 18. เผ่าคิง — 12 ตัว
_reg_tribe(5, "relic", [
    ("w5_relic_1",  "ไก่ซากวัตถุ",     "chicken",  360000,  3100, 70,  650,  600,  105, 2650,  0, False, {"sluggish": (0.35, 3.0, 0.25)}),
    ("w5_relic_2",  "หมาซากวัตถุ",     "dog",      480000,  3650, 85,  780,  720,  110, 3390,  0, False, {"sluggish": (0.35, 3.0, 0.25)}),
    ("w5_relic_3",  "งูซากวัตถุ",      "snake",    440000,  3980, 105, 730,  700,  110, 3180,  0, False, {"sluggish": (0.40, 3.0, 0.25), "poison": (0.45, 4.0, 1100)}),
    ("w5_relic_4",  "นกซากวัตถุ",      "bird",     420000,  3850, 250, 700,  680,  120, 3020,  0, False, {"sluggish": (0.40, 3.0, 0.25), "flying": True}),
    ("w5_relic_5",  "ปูซากวัตถุ",      "crab",     640000,  3750, 85,  980,  880,  85,  4345,  0, False, {"sluggish": (0.40, 3.5, 0.28), "armor_regen": (0.70, 3.0, 10.0)}),
    ("w5_relic_6",  "เต่าซากวัตถุ",    "turtle",   760000,  3550, 80,  1120, 1000, 80,  5085,  0, False, {"sluggish": (0.45, 3.5, 0.28)}),
    ("w5_relic_7",  "จิงโจ้ซากวัตถุ",  "kangaroo", 800000,  4650, 100, 1150, 1050, 105, 5405,  0, False, {"sluggish": (0.45, 3.5, 0.28), "knockback": (0.40, 160)}),
    ("w5_relic_8",  "วัวซากวัตถุ",     "cow",      960000,  4850, 95,  1320, 1200, 95,  6360,  0, False, {"sluggish": (0.45, 3.5, 0.30)}),
    ("w5_relic_9",  "ยีราฟซากวัตถุ",   "giraffe",  900000,  5100, 290, 1250, 1180, 100, 6040,  0, False, {"sluggish": (0.45, 3.5, 0.30), "silence": (0.40, 3.5)}),
    ("w5_relic_10", "กอริลล่าซากวัตถุ","gorilla",  1160000, 5750, 115, 1520, 1380, 95,  7630,  0, False, {"sluggish": (0.50, 4.0, 0.32)}),
    ("w5_relic_11", "แรดซากวัตถุ",     "rhino",    1360000, 5500, 105, 1720, 1550, 88,  8900,  0, False, {"sluggish": (0.50, 4.0, 0.32)}),
    ("w5_relic_12", "ช้างซากวัตถุ",    "elephant", 1700000, 6400, 135, 2050, 1850, 78,  11130, 0, False, {"sluggish": (0.55, 4.0, 0.35)}),
    ("w5_relic_13", "มังกรซากวัตถุ",   "boss",     2500000, 7700, 340, 2600, 2400, 82,  16950, 0, True,  {"sluggish": (0.65, 4.5, 0.35), "armor_shred": (0.50, 4.0, 0.50), "wave": (0.45, 480)}),
])

_reg_tribe(5, "king", [
    ("w5_king_1",  "แมวคิง",     "cat",      500000,  4200, 85,  850,  850,  135, 3815,  0, False, {"slow": (0.45, 3.5), "armor_shred": (0.45, 3.5, 0.45)}),
    ("w5_king_2",  "ลิงคิง",     "monkey",   600000,  4450, 170, 950,  950,  125, 4450,  0, False, {"silence": (0.45, 3.5), "dmg_reduce": (0.45, 3.5, 0.40)}),
    ("w5_king_3",  "แพะคิง",     "goat",     680000,  4650, 90,  1050, 1050, 120, 4980,  0, False, {"knockback": (0.45, 160), "slow": (0.45, 3.5)}),
    ("w5_king_4",  "จิงโจ้คิง",  "kangaroo", 840000,  5300, 105, 1220, 1220, 130, 6040,  0, False, {"knockup": (0.45, 1.5), "armor_shred": (0.45, 3.5, 0.45)}),
    ("w5_king_5",  "กระทิงคิง",  "bull",     1040000, 5750, 105, 1450, 1450, 115, 7310,  0, False, {"stun": (0.40, 1.5), "knockback": (0.40, 180)}),
    ("w5_king_6",  "ยีราฟคิง",   "giraffe",  960000,  5500, 290, 1350, 1400, 120, 6890,  0, False, {"silence": (0.50, 3.5), "sluggish": (0.50, 3.5, 0.30)}),
    ("w5_king_7",  "หมีคิง",     "bear",     1240000, 6200, 115, 1650, 1650, 110, 8690,  0, False, {"armor_shred": (0.50, 4.0, 0.50), "poison": (0.50, 4.0, 1300)}),
    ("w5_king_8",  "เสือคิง",    "tiger",    1160000, 6850, 115, 1550, 1600, 130, 8265,  0, False, {"silence": (0.45, 3.5), "stun": (0.45, 1.5)}),
    ("w5_king_9",  "กอริลล่าคิง","gorilla",  1400000, 7100, 115, 1820, 1820, 115, 9750,  0, False, {"knockup": (0.50, 1.5), "dmg_reduce": (0.50, 4.0, 0.45)}),
    ("w5_king_10", "สิงโตคิง",   "lion",     1700000, 7750, 130, 2150, 2150, 120, 11870, 0, False, {"silence": (0.45, 4.0), "freeze": (0.45, 1.6)}),
    ("w5_king_11", "ช้างคิง",    "elephant", 2000000, 8000, 140, 2450, 2450, 90,  13780, 0, False, {"stun": (0.45, 1.6), "wave": (0.45, 450), "armor_shred": (0.45, 4.0, 0.50)}),
    ("w5_king_12", "มังกรคิง",   "boss",     3000000, 9300, 350, 3100, 3100, 95,  21200, 0, True,  {"silence": (0.55, 4.0), "freeze": (0.55, 1.8), "sluggish": (0.55, 4.5, 0.35)}),
])
# ================= enemy_system.py (ส่วนที่ 16 / 20) =================
# 🌍 โลกที่ 5 : 19. เผ่าอากุ (Aku) — สะท้อนดาเมจ + ลำแสงก่อนตาย (ไม่ถึงตาย) — 13 ตัว
_reg_tribe(5, "aku", [
    ("w5_aku_1",  "ไก่ อากุ",     "chicken",  440000,  4000,  70,  750,  900,  130, 3600,  0, False, {"reflect": 0.15, "death_beam": (120, 0.55)}),
    ("w5_aku_2",  "หมา อากุ",     "dog",      600000,  4650,  85,  920,  1100, 135, 4660,  0, False, {"reflect": 0.15, "death_beam": (120, 0.55)}),
    ("w5_aku_3",  "แมว อากุ",     "cat",      560000,  5100,  80,  880,  1050, 135, 4400,  0, False, {"reflect": 0.15, "death_beam": (120, 0.55), "crit": (0.35, 2.0)}),
    ("w5_aku_4",  "งู อากุ",      "snake",    640000,  5450,  105, 960,  1150, 135, 4980,  0, False, {"reflect": 0.15, "death_beam": (120, 0.55), "poison": (0.45, 4.0, 1400)}),
    ("w5_aku_5",  "ปู อากุ",      "crab",     840000,  5100,  90,  1250, 1350, 95,  6250,  0, False, {"reflect": 0.18, "death_beam": (130, 0.60), "survive": True}),
    ("w5_aku_6",  "จิงโจ้ อากุ",  "kangaroo", 960000,  6100,  105, 1320, 1480, 130, 7100,  0, False, {"reflect": 0.18, "death_beam": (130, 0.60)}),
    ("w5_aku_7",  "กระทิง อากุ",  "bull",     1160000, 6550,  105, 1550, 1680, 115, 8480,  0, False, {"reflect": 0.18, "death_beam": (130, 0.60)}),
    ("w5_aku_8",  "หมี อากุ",     "bear",     1360000, 6950,  115, 1750, 1880, 105, 9750,  0, False, {"reflect": 0.20, "death_beam": (140, 0.65)}),
    ("w5_aku_9",  "เสือ อากุ",    "tiger",    1280000, 7550,  115, 1650, 1820, 125, 9325,  0, False, {"reflect": 0.20, "death_beam": (140, 0.65), "armor_shred": (0.45, 4.0, 0.50)}),
    ("w5_aku_10", "กอริลล่า อากุ","gorilla",  1560000, 8000,  120, 1950, 2100, 110, 11130, 0, False, {"reflect": 0.22, "death_beam": (140, 0.65)}),
    ("w5_aku_11", "สิงโต อากุ",   "lion",     1840000, 8650,  130, 2250, 2400, 115, 13140, 0, False, {"reflect": 0.22, "death_beam": (150, 0.70)}),
    ("w5_aku_12", "ช้าง อากุ",    "elephant", 2300000, 9100,  140, 2650, 2800, 88,  16100, 0, False, {"reflect": 0.25, "death_beam": (150, 0.70)}),
    ("w5_aku_13", "พญานาค อากุ",  "boss",     3500000, 10600, 360, 3400, 3800, 92,  25500, 0, True,  {"reflect": 0.28, "death_beam": (200, 0.80), "silence": (0.50, 4.0), "knockup": (0.50, 1.8)}),
])
# ================= enemy_system.py (ส่วนที่ 17 / 20) =================
class Enemy:
    def __init__(self, x, y, etype, wave, stage_num=1, menu_ref=None):
        self.x, self.y = float(x), float(y)
        self.etype = etype
        self.menu_ref = menu_ref
        self.stun_timer = 0.0
        self.slow_timer = 0.0
        self.burn_timer = 0.0
        self.burn_dps = 12.0
        self.poison_timer = 0.0
        self.armor_shred = 0.0
        self.freeze_timer = 0.0
        self.frost_timer = 0.0
        self.snow_timer = 0.0
        self.armor_mult = 1.0
        self.dmg_mult = 1.0
        self.atk_speed_mult = 1.0
        self.phys_def = 0.0
        self.mag_def = 0.0
        self.lifesteal_pct = 0.0
        self.attack_range = 0.0
        self.bullets = []
        self.explosions = []
        self.is_boss = False

        # ตัวแปรเฉพาะระบบ 19 เผ่า
        self.tribe = "white"
        self.animal = "chicken"
        self.traits = {}
        self.shield_hp = 0.0
        self.max_shield_hp = 0.0
        self.no_hit_timer = 0.0
        self.survive_used = False
        self.revives_left = 0
        self.revive_delay = 0.0
        self.immortal_timer = 0.0
        self.immortal_cd = 0.0
        self.armor_buff_timer = 0.0
        self.armor_buff_cd = random.uniform(2.0, 5.0)
        self.regen_cd = 4.0
        self.is_stealthed = False
        self.stealth_timer = 0.0
        self.stealth_cd = random.uniform(2.0, 5.0)
        self.burrow_used = False
        self.is_burrowing = False
        self.burrow_timer = 0.0
        self.burrow_vx = 0.0
        self.burrow_vy = 0.0
        self.death_beam_fired = False

        local_stage = ((max(1, stage_num) - 1) % 50) + 1
        stage_mult = 1.0 + (local_stage - 1) * 0.045
        wave_mult = 1.0 + (max(1, wave) - 1) * 0.04

        if etype in EXTRA_ENEMY_SPECS:
            sp = EXTRA_ENEMY_SPECS[etype]
            self.tribe = sp["tribe"]
            self.animal = sp["animal"]
            self.traits = dict(sp["traits"])
            self.is_boss = bool(sp["is_boss"])

            b_mult = 1.0 + (local_stage - 1) * 0.025 if self.is_boss else stage_mult
            self.max_hp = sp["max_hp"] * b_mult * wave_mult
            self.dmg = sp["dmg"] * (1.0 + (local_stage - 1) * 0.035) * (1.0 + (max(1, wave) - 1) * 0.025)
            self.speed = sp["speed"]
            self.radius = sp["radius"]
            self.color = sp["color"]
            self.phys_def = sp["phys_def"]
            self.mag_def = sp["mag_def"]
            self.attack_range = sp["range"]
            self.gold_reward = sp["gold"]

            if sp["barrier"] > 0:
                self.max_shield_hp = sp["barrier"] * b_mult
                self.shield_hp = self.max_shield_hp
            if "revive" in self.traits:
                self.revives_left = int(self.traits["revive"])
            if "lifesteal" in self.traits:
                self.lifesteal_pct = float(self.traits["lifesteal"])
            if "reflect" in self.traits:
                self.thorn_pct = float(self.traits["reflect"])
        else:
            self.max_hp = (2000 + (wave - 1) * 120) * stage_mult
            self.speed = 120
            self.dmg = 120 * stage_mult
            self.radius = 18
            self.color = WHITE
            self.gold_reward = 15

        self.radius = int(self.radius * 2)  # ขยายขนาดศัตรู x2
        self.damage = self.dmg
        self.hp = self.max_hp
        self.atk_cd = 0.0
        self.atk_anim_timer = 0.0
        self.atk_anim_max = 0.55
        self.atk_angle = 0.0

    # ================= enemy_system.py (ส่วนที่ 18 / 20) =================
    def take_damage(self, amount, damage_texts=None, color=WHITE, is_crit=False, dmg_type="physical", *args, **kwargs):
        # สถานะอมตะ (เผ่า AI) หรือกำลังมุดดิน (เผ่าซอมบี้) หรือรอเกิดใหม่ (เผ่าเทพ)
        if self.immortal_timer > 0 or self.is_burrowing or self.revive_delay > 0:
            return 0.0

        self.no_hit_timer = 0.0

        # เผ่าโลหะ: โดนตีเข้า 1 หน่วยเสมอ (ยกเว้นคริติคอลเข้าเต็ม 100%)
        if self.traits.get("metal", False):
            dmg = max(1.0, float(amount)) if is_crit else 1.0
        elif dmg_type == "true":
            dmg = max(1.0, float(amount))
        else:
            armor = self.mag_def if dmg_type == "magic" else self.phys_def
            eff_armor = max(0.0, armor * getattr(self, "armor_mult", 1.0) * (1.0 - self.armor_shred))
            dmg = max(1.0, float(amount) * calc_armor_mitigation(eff_armor))

        # ดูดซับด้วยบาเรีย (เผ่าเอเลี่ยน)
        if getattr(self, "shield_hp", 0.0) > 0:
            absorbed = min(self.shield_hp, dmg)
            self.shield_hp -= absorbed
            dmg -= absorbed

        self.hp -= dmg

        # พาสซีฟ ชีวิตรอด (เหลือ HP 1 ครั้งแรก)
        if self.hp <= 0 and self.traits.get("survive", False) and not self.survive_used:
            self.survive_used = True
            self.hp = 1.0

        # พาสซีฟ เกิดใหม่ 1 รอบ (เผ่าเทพ)
        if self.hp <= 0 and self.revives_left > 0:
            self.revives_left -= 1
            self.hp = 1.0
            self.revive_delay = 1.5

        target_dt_list = damage_texts if isinstance(damage_texts, list) else ACTIVE_DAMAGE_TEXTS
        if isinstance(target_dt_list, list):
            target_dt_list.append(DamageText(self.x, self.y - self.radius, max(1.0, dmg), color=color, is_crit=is_crit))
        return dmg

    def apply_slow(self, duration=2.0, *args, **kwargs):
        self.slow_timer = max(self.slow_timer, float(duration))

    def apply_stun(self, duration=1.0, *args, **kwargs):
        self.stun_timer = max(self.stun_timer, float(duration))

    def apply_knockup(self, duration=0.4, *args, **kwargs):
        self.freeze_timer = max(self.freeze_timer, float(duration))

    def apply_root(self, duration=1.5, *args, **kwargs):
        self.freeze_timer = max(self.freeze_timer, float(duration))

    def apply_burn(self, duration=3.0, dps=12.0, *args, **kwargs):
        self.burn_timer = max(self.burn_timer, float(duration))
        self.burn_dps = max(self.burn_dps, float(dps))

    def apply_bleed(self, duration=3.0, dps=10.0, *args, **kwargs):
        self.apply_burn(duration, dps)

    def apply_poison(self, duration=3.0, dps=10.0, *args, **kwargs):
        self.poison_timer = max(self.poison_timer, float(duration))
        self.burn_timer = max(self.burn_timer, float(duration))
        self.burn_dps = max(self.burn_dps, float(dps))

    def apply_knockback(self, src_x, src_y, dist=40.0):
        dx, dy = self.x - src_x, self.y - src_y
        d = math.hypot(dx, dy)
        if d > 0.001:
            self.x += (dx / d) * dist
            self.y += (dy / d) * dist

    def apply_status(self, status_type, duration=2.0, *args, **kwargs):
        st = str(status_type).lower()
        if "freeze" in st or "knockup" in st or "root" in st:
            self.freeze_timer = max(self.freeze_timer, float(duration))
        elif "stun" in st:
            self.apply_stun(duration)
        elif "slow" in st or "chill" in st:
            self.apply_slow(duration)
        elif "burn" in st or "fire" in st or "ignite" in st or "bleed" in st:
            self.apply_burn(duration)
        elif "poison" in st:
            self.apply_poison(duration)

    def _deal_melee_hit(self, player, target_obj, raw_dmg, knockback_dist=0.0, on_hit_effects=None):
        if target_obj is player:
            if getattr(player, "sub_immortal_timer", 0.0) > 0:
                return 0.0
            base_def = getattr(player, "phys_def", 0.0)
            shred = getattr(player, "armor_shred_pct", 0.0) if getattr(player, "armor_shred_timer", 0.0) > 0 else 0.0
            eff_def = max(0.0, base_def * (1.0 - shred))

            c_cache = getattr(player, "_card_stats_cache", {})
            ist_cache = getattr(player, "item_stats", {})
            tree_red = getattr(self.menu_ref, "get_tree_dmg_reduce_bonus", lambda: 0.0)() if self.menu_ref else 0.0
            raw_reduce = c_cache.get("dmg_reduce", 0.0) + c_cache.get("damage_reduce", 0.0) + ist_cache.get("dmg_reduce", 0.0) + tree_red
            dmg_reduce_cap = min(0.85, max(0.0, raw_reduce))

            mitigated = raw_dmg * calc_armor_mitigation(eff_def) * (1.0 - dmg_reduce_cap)
            dealt = max(1.0, mitigated)
            if hasattr(player, "take_damage"):
                player.take_damage(dealt)
            else:
                player.hp -= dealt
            if knockback_dist > 0:
                ang_kb = math.atan2(player.y - self.y, player.x - self.x)
                kb_px = min(160.0, knockback_dist * 0.45)
                player.x = max(player.radius, min(WIDTH - player.radius, player.x + math.cos(ang_kb) * kb_px))
                player.y = max(player.radius, min(HEIGHT - player.radius, player.y + math.sin(ang_kb) * kb_px))
            for eff in (on_hit_effects or []):
                etype_eff = eff.get("type")
                if etype_eff == "warp":
                    ang_w = math.atan2(player.y - self.y, player.x - self.x)
                    w_px = min(180.0, eff.get("dist", 250.0) * 0.45)
                    player.x = max(player.radius, min(WIDTH - player.radius, player.x + math.cos(ang_w) * w_px))
                    player.y = max(player.radius, min(HEIGHT - player.radius, player.y + math.sin(ang_w) * w_px))
                apply_cc_to_target(player, etype_eff, eff.get("dur", 1.5), eff.get("val", 0.0))
            return dealt
        else:
            dealt = max(1.0, raw_dmg)
            target_obj.hp -= dealt
            if knockback_dist > 0:
                ang_kb = math.atan2(target_obj.y - self.y, target_obj.x - self.x)
                kb_px = min(140.0, knockback_dist * 0.40)
                target_obj.x = max(target_obj.radius, min(WIDTH - target_obj.radius, target_obj.x + math.cos(ang_kb) * kb_px))
                target_obj.y = max(target_obj.radius, min(HEIGHT - target_obj.radius, target_obj.y + math.sin(ang_kb) * kb_px))
            for eff in (on_hit_effects or []):
                apply_cc_to_target(target_obj, eff.get("type"), eff.get("dur", 1.5), eff.get("val", 0.0))
            if target_obj.hp <= 0:
                target_obj.hp = 0
                target_obj.alive = False
                target_obj.respawn_timer = target_obj.respawn_max
            return dealt
# ================= enemy_system.py (ส่วนที่ 19 / 20) =================
    def _fire_aku_death_beam(self, player, active_minions):
        """ลำแสงก่อนตายของเผ่าอากุ (ไม่ถึงตาย เหลือ HP ขั้นต่ำ 1)"""
        if self.death_beam_fired or "death_beam" not in self.traits:
            return
        self.death_beam_fired = True
        rng_val, hp_pct = self.traits["death_beam"]
        beam_r = max(90.0, float(rng_val) * 0.85)
        self.explosions.append({"x": self.x, "y": self.y, "r": beam_r, "timer": 0.45, "col": PURPLE})

        if not getattr(player, "is_invisible", False) and getattr(player, "sub_immortal_timer", 0.0) <= 0:
            if math.hypot(player.x - self.x, player.y - self.y) <= beam_r + player.radius:
                if getattr(player, "aku_beam_immune_timer", 0.0) <= 0:
                    raw_cut = player.max_hp * float(hp_pct)
                    player.hp = max(1.0, player.hp - raw_cut)
                    player.aku_beam_immune_timer = 1.5

        for m in (active_minions or []):
            if getattr(m, "alive", False) and math.hypot(m.x - self.x, m.y - self.y) <= beam_r + m.radius:
                m.hp = max(1.0, m.hp - m.max_hp * float(hp_pct))

    def update(self, dt, player, active_minions=None):
        if self.atk_cd > 0:
            self.atk_cd -= dt
        if getattr(self, "atk_anim_timer", 0.0) > 0:
            self.atk_anim_timer = max(0.0, self.atk_anim_timer - dt)
        if self.burn_timer > 0:
            self.burn_timer -= dt
            self.hp -= self.burn_dps * dt

        for b in self.bullets[:]:
            b.update(dt, player, active_minions)
            if b.life <= 0:
                if b.aoe_radius > 0:
                    self.explosions.append({"x": b.x, "y": b.y, "r": b.aoe_radius, "timer": 0.4, "col": b.color})
                self.bullets.remove(b)

        for exp in self.explosions[:]:
            exp["timer"] -= dt
            if exp["timer"] <= 0:
                self.explosions.remove(exp)

        # ตรวจสอบก่อนตาย (ชีวิตรอด / เกิดใหม่ / ลำแสงอากุ)
        if self.hp <= 0:
            if self.traits.get("survive", False) and not self.survive_used:
                self.survive_used = True
                self.hp = 1.0
            elif self.revives_left > 0:
                self.revives_left -= 1
                self.hp = 1.0
                self.revive_delay = 1.5
            else:
                self._fire_aku_death_beam(player, active_minions)
                return

        # จังหวะรอเกิดใหม่ (เผ่าเทพ)
        if self.revive_delay > 0:
            self.revive_delay -= dt
            if self.revive_delay <= 0:
                self.hp = self.max_hp
                self.explosions.append({"x": self.x, "y": self.y, "r": self.radius + 20, "timer": 0.4, "col": GOLD_BRIGHT})
            return

        # อมตะชั่วคราวเมื่อ HP < 50% (เผ่า AI)
        if "immortal_50" in self.traits:
            dur, cd = self.traits["immortal_50"]
            if self.immortal_timer > 0:
                self.immortal_timer -= dt
            else:
                if self.immortal_cd > 0:
                    self.immortal_cd -= dt
                elif self.hp < self.max_hp * 0.50:
                    self.immortal_timer = float(dur)
                    self.immortal_cd = float(cd)

        # ฟื้นฟูบาเรียเมื่อไม่โดนตี 3 วิ (เผ่าเอเลี่ยน)
        if "barrier_regen" in self.traits and self.max_shield_hp > 0:
            regen_pct, wait_sec = self.traits["barrier_regen"]
            self.no_hit_timer += dt
            if self.no_hit_timer >= wait_sec and self.shield_hp < self.max_shield_hp:
                self.shield_hp = min(self.max_shield_hp, self.shield_hp + self.max_shield_hp * regen_pct * dt)

        # ฮีลตัวเองเป็นระยะ (เผ่าน้ำ)
        if "hp_regen" in self.traits:
            hp_pct, interval = self.traits["hp_regen"]
            self.regen_cd -= dt
            if self.regen_cd <= 0:
                self.regen_cd = interval
                if self.hp < self.max_hp:
                    self.hp = min(self.max_hp, self.hp + self.max_hp * hp_pct)
                    self.explosions.append({"x": self.x, "y": self.y, "r": self.radius + 14, "timer": 0.3, "col": CYAN})

        # บัฟเกราะระยะสั้น & ฟื้นฟูเกราะ (ทอง / แดง / AI / น้ำ / ซากวัตถุ)
        if self.armor_buff_timer > 0:
            self.armor_buff_timer -= dt
            if self.armor_buff_timer <= 0:
                self.armor_mult = 1.0
        else:
            b_key = "armor_buff" if "armor_buff" in self.traits else ("armor_regen" if "armor_regen" in self.traits else None)
            if b_key:
                pct_b, dur_b, cd_b = self.traits[b_key]
                self.armor_buff_cd -= dt
                if self.armor_buff_cd <= 0:
                    self.armor_mult = 1.0 + pct_b
                    self.armor_buff_timer = dur_b
                    self.armor_buff_cd = cd_b

        # ล่องหนชั่วคราว (เผ่า Venom)
        if "stealth" in self.traits:
            dur, cd = self.traits["stealth"]
            if self.is_stealthed:
                self.stealth_timer -= dt
                if self.stealth_timer <= 0:
                    self.is_stealthed = False
                    self.stealth_cd = float(cd)
            else:
                self.stealth_cd -= dt
                if self.stealth_cd <= 0 and self.hp > 0:
                    self.is_stealthed = True
                    self.stealth_timer = float(dur)

        # มุดดินข้ามแนวหน้า 1 ครั้ง (เผ่าซอมบี้)
        if "burrow" in self.traits and not self.burrow_used and not self.is_burrowing:
            b_dist, b_dur = self.traits["burrow"]
            if math.hypot(player.x - self.x, player.y - self.y) <= 320.0:
                self.burrow_used = True
                self.is_burrowing = True
                self.burrow_timer = float(b_dur)
                ang_b = math.atan2(player.y - self.y, player.x - self.x)
                move_px = min(260.0, float(b_dist) * 0.65)
                self.burrow_vx = (math.cos(ang_b) * move_px) / max(0.1, float(b_dur))
                self.burrow_vy = (math.sin(ang_b) * move_px) / max(0.1, float(b_dur))

        if self.is_burrowing:
            self.burrow_timer -= dt
            self.x = max(self.radius, min(WIDTH - self.radius, self.x + self.burrow_vx * dt))
            self.y = max(self.radius, min(HEIGHT - self.radius, self.y + self.burrow_vy * dt))
            if self.burrow_timer <= 0:
                self.is_burrowing = False
            return

        # สถานะควบคุม (CC) ฝั่งศัตรู: Freeze 100% | Stun ลดเดิน 96% | Slow ลดเดิน 50%
        if self.freeze_timer > 0:
            self.freeze_timer -= dt
            return

        spd = self.speed
        if self.stun_timer > 0:
            self.stun_timer -= dt
            spd *= 0.04
        elif self.slow_timer > 0:
            self.slow_timer -= dt
            spd *= 0.50

        if self.snow_timer > 0:
            self.snow_timer -= dt
            spd *= 0.65

        # ค้นหาเป้าหมาย (Player หรือ Minion ที่ใกล้ที่สุด)
        target_obj = None
        best_dist = 999999.0
        if not getattr(player, "is_invisible", False):
            best_dist = math.hypot(player.x - self.x, player.y - self.y)
            target_obj = player

        for m in (active_minions or []):
            if getattr(m, "alive", False):
                d_m = math.hypot(m.x - self.x, m.y - self.y)
                if d_m < best_dist:
                    best_dist = d_m
                    target_obj = m

        if target_obj is None:
            cx, cy = WIDTH * 0.5, HEIGHT * 0.5
            dx, dy = cx - self.x, cy - self.y
            d_c = math.hypot(dx, dy)
            if d_c > 20:
                self.x += (dx / d_c) * (spd * 0.6) * dt
                self.y += (dy / d_c) * (spd * 0.6) * dt
            return

        dx, dy = target_obj.x - self.x, target_obj.y - self.y
        dist = math.hypot(dx, dy)
        reach = self.radius + target_obj.radius + max(0.0, self.attack_range - 55.0)

        if getattr(self, "frost_timer", 0.0) > 0:
            self.frost_timer -= dt
        elif dist > reach and dist > 0:
            self.x += (dx / dist) * spd * dt
            self.y += (dy / dist) * spd * dt
        elif self.atk_cd <= 0 and self.stun_timer <= 0:
            self._perform_attack(dy, dx, player, target_obj)
# ================= enemy_system.py (ส่วนที่ 20 / 20) =================
    def _build_on_hit_effects(self):
        effs = []
        kb_dist = 0.0
        t = self.traits

        if "slow" in t and random.random() < t["slow"][0]:
            effs.append({"type": "slow", "dur": t["slow"][1]})
        if "stun" in t and random.random() < t["stun"][0]:
            effs.append({"type": "stun", "dur": t["stun"][1]})
        if "freeze" in t and random.random() < t["freeze"][0]:
            effs.append({"type": "freeze", "dur": t["freeze"][1]})
        if "knockup" in t and random.random() < t["knockup"][0]:
            effs.append({"type": "knockup", "dur": t["knockup"][1]})
        if "silence" in t and random.random() < t["silence"][0]:
            effs.append({"type": "silence", "dur": t["silence"][1]})
        if "poison" in t and random.random() < t["poison"][0]:
            effs.append({"type": "poison", "dur": t["poison"][1], "val": t["poison"][2]})
        if "armor_shred" in t and random.random() < t["armor_shred"][0]:
            effs.append({"type": "armor_shred", "dur": t["armor_shred"][1], "val": t["armor_shred"][2]})
        if "dmg_reduce" in t and random.random() < t["dmg_reduce"][0]:
            effs.append({"type": "dmg_reduce", "dur": t["dmg_reduce"][1], "val": t["dmg_reduce"][2]})
        if "sluggish" in t and random.random() < t["sluggish"][0]:
            effs.append({"type": "sluggish", "dur": t["sluggish"][1], "val": t["sluggish"][2]})
        if "warp" in t and random.random() < t["warp"][0]:
            effs.append({"type": "warp", "dur": 1.0, "dist": t["warp"][1]})
        if "knockback" in t and random.random() < t["knockback"][0]:
            kb_dist = float(t["knockback"][1])

        return effs, kb_dist

    def _perform_attack(self, dy, dx, player, target_obj):
        ang = math.atan2(dy, dx)
        self.atk_angle = ang
        self.atk_anim_max = 0.55
        self.atk_anim_timer = 0.55

        if self.is_stealthed:
            self.is_stealthed = False
            self.stealth_timer = 0.0
            self.stealth_cd = float(self.traits.get("stealth", (3.0, 11.0))[1])

        atk_dmg = self.dmg
        if "enrage_50" in self.traits and self.hp < self.max_hp * 0.50:
            atk_dmg *= self.traits["enrage_50"]
        elif "enrage_75" in self.traits and self.hp < self.max_hp * 0.75:
            atk_dmg *= self.traits["enrage_75"]

        if "crit" in self.traits and random.random() < self.traits["crit"][0]:
            atk_dmg *= self.traits["crit"][1]

        effs, kb_dist = self._build_on_hit_effects()

        base_cd = self.traits.get("fast_atk", 1.15)
        if self.snow_timer > 0:
            base_cd *= 1.8
        self.atk_cd = base_cd

        if "wave" in self.traits and random.random() < self.traits["wave"][0]:
            w_rng = max(4.5, float(self.traits["wave"][1]) / 55.0)
            self.bullets.append(EnemyBullet(
                self.x, self.y, ang, atk_dmg, speed=540, max_range=w_rng,
                color=CYAN if self.is_boss else self.color, radius=14, dmg_type="magic",
                knockback_dist=kb_dist, on_hit_effects=effs, pierce=True, menu_ref=self.menu_ref
            ))
            return

        if "thunder_blast" in self.traits and random.random() < self.traits["thunder_blast"][0]:
            _, b_rad, b_mult = self.traits["thunder_blast"]
            self.bullets.append(EnemyBullet(
                self.x, self.y, ang, atk_dmg * (1.0 + b_mult * 0.5), speed=580,
                max_range=max(2.5, self.attack_range / 55.0 + 1.0), color=(140, 165, 255),
                radius=10, aoe_radius=max(65.0, float(b_rad) * 0.85), dmg_type="magic",
                target_pos=(target_obj.x, target_obj.y), on_hit_effects=effs, menu_ref=self.menu_ref
            ))
            return

        if self.attack_range >= 130.0:
            self.bullets.append(EnemyBullet(
                self.x, self.y, ang, atk_dmg, speed=490,
                max_range=max(4.0, self.attack_range / 50.0), color=self.color,
                radius=9 if self.is_boss else 7, knockback_dist=kb_dist,
                on_hit_effects=effs, menu_ref=self.menu_ref
            ))
        else:
            dealt_dmg = self._deal_melee_hit(player, target_obj, atk_dmg, knockback_dist=kb_dist, on_hit_effects=effs)
            if self.lifesteal_pct > 0 and self.hp < self.max_hp and dealt_dmg > 0:
                self.hp = min(self.max_hp, self.hp + dealt_dmg * self.lifesteal_pct)

    def draw(self, surface):
        for exp in self.explosions:
            c_exp = exp.get("col", ORANGE)
            pygame.draw.circle(surface, c_exp, (int(exp["x"]), int(exp["y"])), int(exp["r"]), 4)
            pygame.draw.circle(surface, WHITE, (int(exp["x"]), int(exp["y"])), int(exp["r"] * 0.65), 2)

        for b in self.bullets:
            b.draw(surface)

        if self.is_stealthed:
            return

        ix, iy = int(self.x), int(self.y)
        r = self.radius

        if self.is_burrowing:
            pygame.draw.ellipse(surface, (55, 35, 70), (ix - r, iy + r // 2, r * 2, r // 2))
            return

        if self.immortal_timer > 0:
            pygame.draw.circle(surface, CYAN, (ix, iy), r + 6, 3)

        if self.tribe == "metal":
            pts = [(ix + math.cos(k * math.pi / 3) * (r + 2), iy + math.sin(k * math.pi / 3) * (r + 2)) for k in range(6)]
            pygame.draw.polygon(surface, self.color, pts)
            pygame.draw.polygon(surface, WHITE, pts, 2)
        elif self.is_boss:
            pygame.draw.circle(surface, self.color, (ix, iy), r)
            pygame.draw.circle(surface, GOLD_BRIGHT, (ix, iy), r + 4, 3)
            crown = [(ix - 16, iy - r - 4), (ix - 10, iy - r - 16), (ix, iy - r - 8), (ix + 10, iy - r - 16), (ix + 16, iy - r - 4)]
            pygame.draw.polygon(surface, GOLD_BRIGHT, crown)
        else:
            pygame.draw.circle(surface, self.color, (ix, iy), r)
            bd_col = GOLD_BRIGHT if self.armor_buff_timer > 0 else WHITE
            pygame.draw.circle(surface, bd_col, (ix, iy), r, 2)

        if self.tribe == "god":
            pygame.draw.ellipse(surface, GOLD_BRIGHT, (ix - r // 2, iy - r - 8, r, 6), 2)
        elif self.tribe == "star":
            pygame.draw.circle(surface, YELLOW, (ix, iy - r - 6), 4)
        elif self.tribe == "demon":
            pygame.draw.line(surface, RED, (ix - r // 2, iy - r + 2), (ix - r // 2 - 5, iy - r - 8), 3)
            pygame.draw.line(surface, RED, (ix + r // 2, iy - r + 2), (ix + r // 2 + 5, iy - r - 8), 3)

        eye_col = CYAN if self.tribe == "ai" else (RED if self.tribe in ("demon", "aku", "zombie") else YELLOW)
        pygame.draw.circle(surface, eye_col, (ix - int(r * 0.3), iy - 3), max(2, r // 7))
        pygame.draw.circle(surface, eye_col, (ix + int(r * 0.3), iy - 3), max(2, r // 7))

        bw = max(30, r * 2)
        bx, by = ix - bw // 2, iy - r - 12
        pygame.draw.rect(surface, (35, 35, 40), (bx, by, bw, 5))
        ratio = max(0.0, min(1.0, self.hp / max(1.0, self.max_hp)))
        pygame.draw.rect(surface, RED if self.is_boss else GREEN, (bx, by, int(bw * ratio), 5))

        if getattr(self, "shield_hp", 0.0) > 0:
            s_ratio = max(0.0, min(1.0, self.shield_hp / max(1.0, self.max_shield_hp)))
            pygame.draw.rect(surface, CYAN, (bx, by - 5, int(bw * s_ratio), 4))

    def draw(self, surface):
        ko_t = getattr(self, "knockup_timer", 0.0)
        if ko_t > 0:
            max_ko = max(0.01, getattr(self, "knockup_max", 0.85))
            prog = max(0.0, min(1.0, 1.0 - (ko_t / max_ko)))
            lift_h = math.sin(prog * math.pi) * 65.0
            orig_y = self.y
            # วาดเงาบนพื้นด้านล่างแทนร่างที่ลอยขึ้นไป
            pygame.draw.ellipse(surface, (20, 25, 35),
                                (int(self.x - self.radius), int(orig_y + self.radius - 6), self.radius * 2, 10))
            pygame.draw.ellipse(surface, CYAN,
                                (int(self.x - self.radius - 4), int(orig_y + self.radius - 8), (self.radius + 4) * 2,
                                 14), 1)
            # ยกตำแหน่งตัวจริงขึ้นกลางอากาศแล้ววาดโมเดลจริง
            self.y = orig_y - lift_h
            draw_enemy_model(surface, self)
            self.y = orig_y
        else:
            draw_enemy_model(surface, self)


