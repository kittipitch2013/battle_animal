# ==============================================================================
# ไฟล์: orb_system.py (ฉบับเต็ม - แบ่ง 5 ส่วน)
# ส่วนที่ 1/5: ข้อมูล 19 เผ่า, ค่าพลังลูกแก้วทั้ง 7 แบบ และสูตรคำนวณอัปเกรด Lv.1-10
# ==============================================================================
import random
import math
import pygame

# รายชื่อทั้ง 19 เผ่า (Key ตรงกับระบบ e.traits ใน main.py)
ALL_19_TRAITS = [
    ("traitless", "ไร้คุณสมบัติ", (180, 180, 180)),
    ("red",       "แดง",         (235, 75,  75)),
    ("black",     "ดำ",          (70,  70,  85)),
    ("angel",     "เทพ",         (255, 225, 100)),
    ("alien",     "เอเลี่ยน",    (80,  220, 235)),
    ("electric",  "สายฟ้า",      (255, 240, 60)),
    ("gold",      "ทอง",         (245, 190, 50)),
    ("water",     "น้ำ",         (70,  150, 255)),
    ("ice",       "น้ำแข็ง",     (160, 235, 255)),
    ("metal",     "โลหะ",        (165, 175, 190)),
    ("bone",      "กระดูก",      (230, 225, 205)),
    ("zombie",    "ซอมบี้",      (155, 85,  215)),
    ("star",      "ดาว",         (255, 140, 220)),
    ("king",      "คิง",         (255, 165, 45)),
    ("demon",     "ปีศาจ",       (195, 45,  95)),
    ("aku",       "อากุ",        (65,  105, 225)),
    ("relic",     "ซาก",         (110, 175, 95)),
    ("venom",     "เวน่อม",      (115, 225, 75)),
    ("ai",        "AI",          (0,   255, 190)),
]

TRAIT_NAME_MAP = {k: name for k, name, _ in ALL_19_TRAITS}
TRAIT_COLOR_MAP = {k: col for k, _, col in ALL_19_TRAITS}
ROMAN_RANKS = {1: "I", 2: "II", 3: "III", 4: "IV", 5: "V"}

# ตารางค่าพลังกลุ่มสเตตัส (ระดับ I - V)
STAT_ORB_VALUES = {
    "atk": [0.10, 0.25, 0.40, 0.85, 1.50],       # +10%, +25%, +40%, +85%, +150%
    "hp":  [0.20, 0.45, 0.75, 1.20, 2.00],       # +20%, +45%, +75%, +120%, +200%
    "def": [0.10, 0.175, 0.25, 0.40, 0.60],      # ลด 10%, 17.5%, 25%, 40%, 60%
}

# ค่าเริ่มต้น Lv.1 ของกลุ่มสถานะผิดปกติ (อัปเกรดได้สูงสุด Max 10 Lv ด้วยทอง)
CC_ORB_BASE = {
    "stun":      {"chance": 0.05, "dur": 0.5, "power": 0.0,  "base_gold": 500},
    "slow":      {"chance": 0.05, "dur": 1.0, "power": 0.25, "base_gold": 500}, # ลดความเร็ว 25%
    "weaken":    {"chance": 0.05, "dur": 1.0, "power": 0.25, "base_gold": 500}, # ลดดาเมจ 25%
    "knockback": {"chance": 0.05, "dur": 1.0, "power": 20.0, "base_gold": 500}, # ระยะผลัก +20
}

ORB_TYPE_NAMES = {
    "atk":       "โจมตีเผ่า",
    "hp":        "พลังชีวิตถาวร",
    "def":       "ลดดาเมจเผ่า",
    "stun":      "สตั๊นเผ่า",
    "slow":      "สโลว์เผ่า",
    "weaken":    "อ่อนแอเผ่า",
    "knockback": "ผลักเผ่า",
}


def get_cc_orb_stats(orb_type: str, level: int) -> dict:
    """คำนวณค่าพลังลูกแก้วสถานะที่เลเวลต่างๆ (Lv.1 - Max 10) เพิ่มขึ้น 20% ทบต้นต่อเลเวล"""
    level = max(1, min(10, int(level)))
    base = CC_ORB_BASE[orb_type]
    mult = 1.2 ** (level - 1)
    return {
        "chance": min(1.0, base["chance"] * mult),
        "dur":    round(base["dur"] * mult, 3),
        "power":  round(base["power"] * mult, 4),
    }


def get_cc_upgrade_cost(orb_type: str, current_level: int) -> int:
    """คำนวณค่าทองสำหรับอัปเกรดลูกแก้วสถานะ"""
    if current_level >= 10:
        return 0
    base_gold = CC_ORB_BASE[orb_type]["base_gold"]
    return int(base_gold * (1.5 ** (current_level - 1)))


def merge_cc_effects(base_eff: dict | None, orb_eff: dict, eff_type: str) -> dict:
    """รวมเอฟเฟกต์ติดตัวกับลูกแก้ว (กรณีเผ่าตรงกัน) และแยกทำงาน (กรณีคนละเผ่า)"""
    if not base_eff:
        return {
            "chance": orb_eff["chance"],
            "dur": orb_eff["dur"],
            "power": orb_eff["power"],
        }

    new_chance = min(1.0, base_eff.get("chance", 0.0) + orb_eff["chance"])
    new_dur = base_eff.get("dur", 0.0) + orb_eff["dur"]

    b_pow = base_eff.get("power", 0.0)
    o_pow = orb_eff["power"]
    if eff_type in ("slow", "weaken"):
        new_pow = min(0.95, b_pow + (b_pow * o_pow) if b_pow > 0 else o_pow)
    elif eff_type == "knockback":
        new_pow = b_pow + o_pow
    else:
        new_pow = 0.0

    return {"chance": new_chance, "dur": new_dur, "power": new_pow}
# ==============================================================================
# ส่วนที่ 2/5: คลาสข้อมูลลูกแก้ว (OrbItem) และฟังก์ชันคำนวณตอนต่อสู้ (Combat Helpers)
# ==============================================================================

class OrbItem:
    """ข้อมูลลูกแก้ว 1 ชิ้น"""
    def __init__(self, orb_id: str, orb_type: str, trait: str = "traitless", rank: int = 1, level: int = 1):
        self.id = orb_id              # เช่น "atk_red_1", "stun_angel"
        self.orb_type = orb_type      # "atk", "hp", "def", "stun", "slow", "weaken", "knockback"
        self.trait = trait            # ชื่อเผ่า (ยกเว้น "hp" ที่เป็นถาวรไม่ผูกเผ่า)
        self.rank = rank              # 1..5 สำหรับ atk/hp/def
        self.level = level            # 1..10 สำหรับ stun/slow/weaken/knockback
        self.count = 1                # จำนวนที่มี (กลุ่มสถานะจำกัด 1 อันต่อ 1 เผ่า)

    def get_signature(self) -> str:
        """ใช้เช็กห้ามใส่ซ้ำในตัวละครเดียวกัน"""
        if self.orb_type == "hp":
            return "hp"
        return f"{self.orb_type}_{self.trait}"

    def get_display_name(self) -> str:
        t_name = TRAIT_NAME_MAP.get(self.trait, self.trait)
        if self.orb_type == "hp":
            return f"ลูกแก้วพลังชีวิตถาวร {ROMAN_RANKS.get(self.rank, 'I')}"
        elif self.orb_type in ("atk", "def"):
            return f"ลูกแก้ว{ORB_TYPE_NAMES[self.orb_type]} [{t_name}] {ROMAN_RANKS.get(self.rank, 'I')}"
        else:
            return f"ลูกแก้ว{ORB_TYPE_NAMES[self.orb_type]} [{t_name}] Lv.{self.level}"

    def get_stat_summary(self) -> str:
        if self.orb_type == "atk":
            val = STAT_ORB_VALUES["atk"][self.rank - 1] * 100
            return f"+ATK ต่อเผ่า{TRAIT_NAME_MAP.get(self.trait, '')} {val:.0f}%"
        elif self.orb_type == "hp":
            val = STAT_ORB_VALUES["hp"][self.rank - 1] * 100
            return f"+HP ถาวร {val:.0f}%"
        elif self.orb_type == "def":
            val = STAT_ORB_VALUES["def"][self.rank - 1] * 100
            return f"ลดดาเมจจากเผ่า{TRAIT_NAME_MAP.get(self.trait, '')} {val:.1f}%"
        else:
            st = get_cc_orb_stats(self.orb_type, self.level)
            if self.orb_type == "stun":
                return f"โอกาส {st['chance']*100:.1f}% สตั๊น {st['dur']:.2f}วิ"
            elif self.orb_type == "slow":
                return f"โอกาส {st['chance']*100:.1f}% สโลว์ {st['dur']:.2f}วิ (ลดเร็ว {st['power']*100:.1f}%)"
            elif self.orb_type == "weaken":
                return f"โอกาส {st['chance']*100:.1f}% อ่อนแอ {st['dur']:.2f}วิ (ลดดาเมจ {st['power']*100:.1f}%)"
            elif self.orb_type == "knockback":
                return f"โอกาส {st['chance']*100:.1f}% ผลัก {st['dur']:.2f}วิ (ระยะ +{st['power']:.1f})"
        return ""

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "orb_type": self.orb_type,
            "trait": self.trait,
            "rank": self.rank,
            "level": self.level,
            "count": self.count,
        }

    @classmethod
    def from_dict(cls, data: dict):
        obj = cls(
            orb_id=data["id"],
            orb_type=data["orb_type"],
            trait=data.get("trait", "traitless"),
            rank=data.get("rank", 1),
            level=data.get("level", 1),
        )
        obj.count = data.get("count", 1)
        return obj


def apply_unit_orb_attack_effects(attacker, enemy, base_damage: float, is_basic_attack: bool) -> float:
    """
    ใช้ได้ทั้งกับฮีโร่ (Hero) และลูกสมุน (Minion):
    - +ATK เฉพาะเผ่า: ทำงานทั้งโจมตีปกติ และ 4 สกิลหลัก
    - สถานะผิดปกติ (Stun, Slow, Weaken, Knockback): ทำงานเฉพาะการโจมตีปกติ (Basic Attack) เท่านั้น!
    """
    equipped_orbs = getattr(attacker, "_equipped_orbs", [])
    if not equipped_orbs:
        return base_damage

    raw_traits = getattr(enemy, "traits", {})
    if isinstance(raw_traits, dict):
        enemy_traits = raw_traits
    elif isinstance(raw_traits, (list, tuple, set)):
        enemy_traits = {str(t): True for t in raw_traits}
    elif isinstance(raw_traits, str):
        enemy_traits = {raw_traits: True}
    else:
        enemy_traits = {}

    tribe_name = getattr(enemy, "tribe", "")
    if tribe_name == "white" or not tribe_name:
        enemy_traits["traitless"] = True
    elif tribe_name == "god":
        enemy_traits["angel"] = True
    elif tribe_name == "thunder":
        enemy_traits["electric"] = True
    else:
        enemy_traits[tribe_name] = True
    final_damage = base_damage

    # 1. +ATK เฉพาะเผ่า (ส่งผลทั้งโจมตีปกติและสกิล)
    atk_bonus_mult = 0.0
    for o in equipped_orbs:
        if o.orb_type == "atk" and enemy_traits.get(o.trait, False):
            atk_bonus_mult += STAT_ORB_VALUES["atk"][o.rank - 1]
    final_damage *= (1.0 + atk_bonus_mult)

    # 2. สถานะผิดปกติ: 4 สกิลจะไม่มีเอฟเฟกต์พวกนี้ (เฉพาะโจมตีปกติเท่านั้น)
    if not is_basic_attack:
        return final_damage

    for o in equipped_orbs:
        if o.orb_type not in ("stun", "slow", "weaken", "knockback"):
            continue
        if not enemy_traits.get(o.trait, False):
            continue

        orb_eff = get_cc_orb_stats(o.orb_type, o.level)
        innate_map = getattr(attacker, "innate_trait_cc", {})
        innate_eff = innate_map.get(o.orb_type, {}).get(o.trait)
        final_eff = merge_cc_effects(innate_eff, orb_eff, o.orb_type)

        if random.random() <= final_eff["chance"]:
            dur = final_eff["dur"]
            power = final_eff["power"]
            if o.orb_type == "stun":
                enemy.stun_timer = max(getattr(enemy, "stun_timer", 0.0), dur)
            elif o.orb_type == "slow":
                enemy.slow_timer = max(getattr(enemy, "slow_timer", 0.0), dur)
                enemy.slow_factor = max(getattr(enemy, "slow_factor", 0.0), power)
            elif o.orb_type == "weaken":
                enemy.weaken_timer = max(getattr(enemy, "weaken_timer", 0.0), dur)
                enemy.weaken_factor = max(getattr(enemy, "weaken_factor", 0.0), power)
            elif o.orb_type == "knockback":
                enemy.kb_timer = max(getattr(enemy, "kb_timer", 0.0), 0.35)
                dx = enemy.x - attacker.x
                dy = enemy.y - attacker.y
                dist = max(1.0, math.hypot(dx, dy))
                ux, uy = dx / dist, dy / dist
                enemy.x += ux * min(90.0, power * 0.5)
                enemy.y += uy * min(90.0, power * 0.5)
                enemy.kb_vx = ux * (280.0 + power * 2.5)
                enemy.kb_vy = uy * (280.0 + power * 2.5)

    return final_damage


def calculate_unit_orb_damage_reduction(defender, attacker_enemy, incoming_damage: float) -> float:
    """คำนวณลดความเสียหายจากลูกแก้ว Defense เฉพาะเผ่า (ใช้ได้ทั้งฮีโร่และลูกสมุน)"""
    equipped_orbs = getattr(defender, "_equipped_orbs", [])
    if not equipped_orbs:
        return incoming_damage

    attacker_traits = dict(getattr(attacker_enemy, "traits", {}))
    atk_tribe = getattr(attacker_enemy, "tribe", "")
    if atk_tribe == "white" or not atk_tribe:
        attacker_traits["traitless"] = True
    elif atk_tribe == "god":
        attacker_traits["angel"] = True
    elif atk_tribe == "thunder":
        attacker_traits["electric"] = True
    else:
        attacker_traits[atk_tribe] = True
    total_reduce = 0.0
    for o in equipped_orbs:
        if o.orb_type == "def" and attacker_traits.get(o.trait, False):
            total_reduce += STAT_ORB_VALUES["def"][o.rank - 1]
    total_reduce = min(0.90, total_reduce)
    return incoming_damage * (1.0 - total_reduce)
# ==============================================================================
# ส่วนที่ 3/5: ระบบจัดการคลังลูกแก้ว การสวมใส่ และช่องทางได้รับ 4 วิธี (OrbSystem)
# ==============================================================================

class OrbSystem:
    """จัดการคลังลูกแก้ว การสวมใส่ของฮีโร่ 30 ตัว และลูกสมุนทั้งหมด"""
    def __init__(self):
        self.inventory: dict[str, OrbItem] = {}
        # เก็บเซ็ตลูกแก้วของฮีโร่ทั้ง 30 ตัวแยกอิสระ: {hero_idx (0..29): [orb_id_1, orb_id_2, orb_id_3]}
        self.hero_equipped: dict[int, list[str | None]] = {i: [None, None, None] for i in range(30)}
        # เก็บเซ็ตลูกแก้วของลูกสมุนแยกตาม ID/ชื่อลูกสมุน: {minion_id: [orb_id_1, orb_id_2]}
        self.minion_equipped: dict[str, list[str | None]] = {}

    def add_orb(self, orb_type: str, trait: str = "traitless", rank: int = 1, level: int = 1) -> tuple[OrbItem, int]:
        """
        เพิ่มลูกแก้วเข้าคลัง:
        - กลุ่มสถานะ (stun/slow/weaken/knockback) มีได้ 1 อันต่อ 1 เผ่า -> ถ้าซ้ำจะคืนค่าทองชดเชยให้
        - กลุ่มสเตตัส (atk/hp/def) เก็บซ้ำได้ และสามารถใส่ซ้ำในลูกสมุนทุกตัวได้
        คืนค่า: (OrbItem, gold_refund)
        """
        if orb_type == "hp":
            trait = "traitless"
            orb_id = f"hp_{rank}"
        elif orb_type in ("atk", "def"):
            orb_id = f"{orb_type}_{trait}_{rank}"
        else:
            orb_id = f"{orb_type}_{trait}"

        if orb_id in self.inventory:
            existing = self.inventory[orb_id]
            existing.count += 1
            return existing, 0

        new_orb = OrbItem(orb_id, orb_type, trait, rank=rank, level=level)
        self.inventory[orb_id] = new_orb
        return new_orb, 0

    def upgrade_cc_orb(self, orb_id: str, player_gold: int) -> tuple[bool, int, str]:
        """อัปเกรดลูกแก้วสถานะด้วยทอง (Max Lv.10)"""
        orb = self.inventory.get(orb_id)
        if not orb or orb.orb_type not in ("stun", "slow", "weaken", "knockback"):
            return False, player_gold, "ลูกแก้วชนิดนี้อัปเกรดไม่ได้"
        if orb.level >= 10:
            return False, player_gold, "เลเวลสูงสุดแล้ว (Max Lv.10)"

        cost = get_cc_upgrade_cost(orb.orb_type, orb.level)
        if player_gold < cost:
            return False, player_gold, f"ทองไม่พอ (ต้องการ {cost:,})"

        orb.level += 1
        return True, player_gold - cost, f"อัปเกรดสำเร็จ! {orb.get_display_name()}"

    def get_total_equipped_count(self, orb_id: str) -> int:
        """นับจำนวนตัวละคร (ฮีโร่ + ลูกสมุน) ที่กำลังสวมใส่ลูกแก้วรหัสนี้อยู่ทั้งหมด"""
        used = 0
        for slots in self.hero_equipped.values():
            used += slots.count(orb_id)
        for slots in self.minion_equipped.values():
            used += slots.count(orb_id)
        return used

    def equip_hero_orb(self, hero_idx: int, slot_idx: int, orb_id: str | None) -> tuple[bool, str]:
        """ติดตั้งลูกแก้วให้ฮีโร่ (ใส่ได้ 3 ชิ้น ห้ามซ้ำในตัวเดียวกัน แต่ซ้ำข้ามตัวได้)"""
        if hero_idx not in self.hero_equipped:
            self.hero_equipped[hero_idx] = [None, None, None]
        slots = self.hero_equipped[hero_idx]
        if not (0 <= slot_idx < 3):
            return False, "ช่องสวมใส่ไม่ถูกต้อง"

        if orb_id is None:
            slots[slot_idx] = None
            return True, "ถอดลูกแก้วเรียบร้อย"

        orb = self.inventory.get(orb_id)
        if not orb:
            return False, "ไม่พบลูกแก้วในคลัง"

        new_sig = orb.get_signature()
        for idx, eq_id in enumerate(slots):
            if idx != slot_idx and eq_id and eq_id in self.inventory:
                if self.inventory[eq_id].get_signature() == new_sig:
                    return False, "ห้ามใส่ลูกแก้วชนิดและเผ่าเดียวกันซ้ำในตัวเดียว"

        slots[slot_idx] = orb_id
        return True, f"สวมใส่ {orb.get_display_name()} สำเร็จ"

    def get_minion_max_slots(self, minion_level: int) -> int:
        """ลูกสมุน Lv.20 ขึ้นไปใส่ได้ 2 อัน, ต่ำกว่า Lv.20 ใส่ได้ 1 อัน"""
        return 2 if minion_level >= 20 else 1

    def equip_minion_orb(self, minion_id: str, minion_level: int, slot_idx: int, orb_id: str | None) -> tuple[bool, str]:
        """ติดตั้งลูกแก้วให้ลูกสมุน (ใส่ซ้ำข้ามตัวลูกสมุนทุกตัวได้)"""
        max_slots = self.get_minion_max_slots(minion_level)
        if slot_idx >= max_slots:
            return False, "ลูกสมุนต้อง Lv.20 ขึ้นไปจึงจะปลดล็อกช่องที่ 2"

        if minion_id not in self.minion_equipped:
            self.minion_equipped[minion_id] = [None, None]
        slots = self.minion_equipped[minion_id]

        if orb_id is None:
            slots[slot_idx] = None
            return True, "ถอดลูกแก้วเรียบร้อย"

        orb = self.inventory.get(orb_id)
        if not orb:
            return False, "ไม่พบลูกแก้วในคลัง"

        new_sig = orb.get_signature()
        for idx in range(max_slots):
            eq_id = slots[idx]
            if idx != slot_idx and eq_id and eq_id in self.inventory:
                if self.inventory[eq_id].get_signature() == new_sig:
                    return False, "ห้ามใส่ลูกแก้วซ้ำในลูกสมุนตัวเดียวกัน"

        slots[slot_idx] = orb_id
        return True, f"สวมใส่ {orb.get_display_name()} ให้ลูกสมุนสำเร็จ"

    def get_equipped_orbs_for_hero(self, hero_idx: int) -> list[OrbItem]:
        slots = self.hero_equipped.get(hero_idx, [None, None, None])
        return [self.inventory[oid] for oid in slots if oid and oid in self.inventory]

    def get_equipped_orbs_for_minion(self, minion_id: str, minion_level: int) -> list[OrbItem]:
        max_slots = self.get_minion_max_slots(minion_level)
        slots = self.minion_equipped.get(minion_id, [None, None])[:max_slots]
        return [self.inventory[oid] for oid in slots if oid and oid in self.inventory]

    def apply_orbs_to_unit_stats(self, unit, equipped_orbs: list[OrbItem]):
        """นำลูกแก้วที่ใส่ไปผูกกับตัวละคร/ลูกสมุน และบวกค่า +HP ถาวร"""
        unit._equipped_orbs = equipped_orbs
        hp_mult = sum(STAT_ORB_VALUES["hp"][o.rank - 1] for o in equipped_orbs if o.orb_type == "hp")
        if hp_mult > 0 and hasattr(unit, "max_hp"):
            unit.max_hp = int(unit.max_hp * (1.0 + hp_mult))
            if hasattr(unit, "hp"):
                unit.hp = unit.max_hp

    # --- ช่องทางได้รับลูกแก้ว 4 วิธี ---
    def roll_stage_drop(self, stage_traits: list[str] | None = None) -> tuple[OrbItem | None, int]:
        """วิธีที่ 1: ผ่านด่าน มีโอกาส 10% ในการดรอป"""
        if random.random() > 0.10:
            return None, 0
        trait = random.choice(stage_traits) if stage_traits else random.choice([t[0] for t in ALL_19_TRAITS])
        orb_type = random.choices(
            ["atk", "hp", "def", "stun", "slow", "weaken", "knockback"],
            weights=[22, 22, 22, 8.5, 8.5, 8.5, 8.5],
            k=1
        )[0]
        rank = random.choices([1, 2, 3, 4, 5], weights=[50, 30, 14, 5, 1], k=1)[0]
        return self.add_orb(orb_type, trait=trait, rank=rank, level=1)

    def grant_from_shop_iap(self, orb_type: str, trait: str = "traitless", rank: int = 3) -> tuple[OrbItem, int]:
        """วิธีที่ 2: เติมเงิน / ร้านค้า"""
        return self.add_orb(orb_type, trait=trait, rank=rank, level=1)

    def roll_gacha_orb(self) -> tuple[OrbItem, int]:
        """วิธีที่ 3: สุ่มกาชาลูกแก้ว"""
        trait = random.choice([t[0] for t in ALL_19_TRAITS])
        orb_type = random.choices(
            ["atk", "hp", "def", "stun", "slow", "weaken", "knockback"],
            weights=[20, 20, 20, 10, 10, 10, 10],
            k=1
        )[0]
        rank = random.choices([1, 2, 3, 4, 5], weights=[30, 35, 22, 10, 3], k=1)[0]
        return self.add_orb(orb_type, trait=trait, rank=rank, level=1)

    def grant_quest_reward(self, rank: int = 2) -> tuple[OrbItem, int]:
        """วิธีที่ 4: ทำเควสสำเร็จ"""
        trait = random.choice([t[0] for t in ALL_19_TRAITS])
        orb_type = random.choice(["atk", "hp", "def", "stun", "slow", "weaken", "knockback"])
        return self.add_orb(orb_type, trait=trait, rank=rank, level=1)

    def to_dict(self) -> dict:
        return {
            "inventory": {k: v.to_dict() for k, v in self.inventory.items()},
            "hero_equipped": {str(k): v for k, v in self.hero_equipped.items()},
            "minion_equipped": self.minion_equipped,
        }

    def from_dict(self, data: dict):
        if not data:
            return
        self.inventory = {k: OrbItem.from_dict(v) for k, v in data.get("inventory", {}).items()}
        raw_hero = data.get("hero_equipped", {})
        for i in range(30):
            self.hero_equipped[i] = raw_hero.get(str(i), [None, None, None])
        self.minion_equipped = data.get("minion_equipped", {})
# ==============================================================================
# ส่วนที่ 4/5: หน้าต่าง UI จัดการลูกแก้ว (OrbModalUI - การเปิดปิด, ตัวกรอง และ Event)
# ==============================================================================

class OrbModalUI:
    """หน้าต่าง Pop-up สำหรับสวมใส่ ถอด และอัปเกรดลูกแก้ว (รองรับฮีโร่ 30 ตัว และลูกสมุน)"""
    def __init__(self, orb_system: OrbSystem):
        self.orb_sys = orb_system
        self.visible = False
        self.target_mode = "hero"      # "hero" หรือ "minion"
        self.target_hero_idx = 0       # 0..29
        self.target_minion_id = ""
        self.target_minion_lv = 1
        self.selected_slot = 0
        self.scroll_y = 0
        self.status_msg = ""
        self.status_timer = 0.0

        # ระบบตัวกรอง (Filter)
        self.show_filter_popup = False
        self.filter_type = "ALL"       # "ALL", "atk", "def", "hp", "stun", "slow", "weaken", "knockback"
        self.filter_trait = "ALL"      # "ALL" หรือ key จาก ALL_19_TRAITS
        self.filter_rank = 0           # 0 = ทั้งหมด, 1..5 = ระดับ I..V
        self._filter_btn_rect = pygame.Rect(0, 0, 0, 0)
        self._filter_click_items = []

    def open_for_hero(self, hero_idx: int):
        """เปิดหน้าต่างลูกแก้วสำหรับฮีโร่คนที่เลือก (0-29)"""
        self.visible = True
        self.target_mode = "hero"
        self.target_hero_idx = hero_idx
        self.selected_slot = 0
        self.scroll_y = 0
        self.status_msg = ""
        self.show_filter_popup = False

    def open_for_minion(self, minion_id: str, minion_lv: int):
        """เปิดหน้าต่างลูกแก้วสำหรับลูกสมุน"""
        self.visible = True
        self.target_mode = "minion"
        self.target_minion_id = minion_id
        self.target_minion_lv = minion_lv
        self.selected_slot = 0
        self.scroll_y = 0
        self.status_msg = ""
        self.show_filter_popup = False

    def _get_filtered_orbs(self) -> list[OrbItem]:
        """คืนค่ารายการลูกแก้วในคลังที่ผ่านเงื่อนไขตัวกรอง"""
        res = []
        for orb in self.orb_sys.inventory.values():
            if self.filter_type != "ALL" and orb.orb_type != self.filter_type:
                continue
            if self.filter_trait != "ALL" and orb.trait != self.filter_trait:
                continue
            if self.filter_rank != 0 and orb.rank != self.filter_rank:
                continue
            res.append(orb)
        return res

    def update(self, dt: float):
        if self.status_timer > 0:
            self.status_timer = max(0.0, self.status_timer - dt)

    def handle_event(self, event, screen_w: int, screen_h: int, player_gold: int) -> tuple[bool, int]:
        """จัดการการคลิกและการเลื่อนเมาส์ในหน้าต่างลูกแก้ว คืนค่า (consumed, updated_gold)"""
        if not self.visible:
            return False, player_gold

        panel_w, panel_h = min(760, screen_w - 40), min(520, screen_h - 40)
        px, py = (screen_w - panel_w) // 2, (screen_h - panel_h) // 2

        if event.type == pygame.MOUSEWHEEL:
            if not self.show_filter_popup:
                self.scroll_y = max(0, self.scroll_y - event.y * 28)
            return True, player_gold

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos

            # หากหน้าต่างเลือกตัวกรองเปิดอยู่
            if self.show_filter_popup:
                for kind, val, rect in self._filter_click_items:
                    if rect.collidepoint(mx, my):
                        if kind == "RANK":
                            self.filter_rank = val
                        elif kind == "TYPE":
                            self.filter_type = val
                        elif kind == "TRAIT":
                            self.filter_trait = val
                        elif kind == "RESET":
                            self.filter_type = "ALL"
                            self.filter_trait = "ALL"
                            self.filter_rank = 0
                        elif kind == "CLOSE":
                            self.show_filter_popup = False
                        self.scroll_y = 0
                        return True, player_gold
                return True, player_gold

            # ปุ่มเปิดหน้าต่างตัวกรอง
            if self._filter_btn_rect.collidepoint(mx, my):
                self.show_filter_popup = True
                return True, player_gold

            close_rect = pygame.Rect(px + panel_w - 44, py + 10, 34, 34)
            if close_rect.collidepoint(mx, my) or not pygame.Rect(px, py, panel_w, panel_h).collidepoint(mx, my):
                self.visible = False
                return True, player_gold

            max_slots = 3 if self.target_mode == "hero" else self.orb_sys.get_minion_max_slots(self.target_minion_lv)
            for s in range(max_slots):
                slot_rect = pygame.Rect(px + 20 + s * 235, py + 58, 225, 68)
                if slot_rect.collidepoint(mx, my):
                    self.selected_slot = s
                    return True, player_gold

                unequip_rect = pygame.Rect(slot_rect.right - 52, slot_rect.y + 6, 46, 22)
                if unequip_rect.collidepoint(mx, my):
                    if self.target_mode == "hero":
                        _, msg = self.orb_sys.equip_hero_orb(self.target_hero_idx, s, None)
                    else:
                        _, msg = self.orb_sys.equip_minion_orb(self.target_minion_id, self.target_minion_lv, s, None)
                    self.status_msg, self.status_timer = msg, 2.5
                    return True, player_gold

            list_area = pygame.Rect(px + 20, py + 140, panel_w - 40, panel_h - 185)
            if list_area.collidepoint(mx, my):
                orbs_list = self._get_filtered_orbs()
                for idx, orb in enumerate(orbs_list):
                    row_y = list_area.y + idx * 54 - self.scroll_y
                    row_rect = pygame.Rect(list_area.x, row_y, list_area.w, 48)
                    if not row_rect.colliderect(list_area):
                        continue

                    if orb.orb_type in ("stun", "slow", "weaken", "knockback") and orb.level < 10:
                        upg_rect = pygame.Rect(row_rect.right - 210, row_rect.y + 8, 115, 32)
                        if upg_rect.collidepoint(mx, my):
                            _, player_gold, msg = self.orb_sys.upgrade_cc_orb(orb.id, player_gold)
                            self.status_msg, self.status_timer = msg, 2.5
                            return True, player_gold

                    eq_rect = pygame.Rect(row_rect.right - 88, row_rect.y + 8, 80, 32)
                    if eq_rect.collidepoint(mx, my):
                        if self.target_mode == "hero":
                            _, msg = self.orb_sys.equip_hero_orb(self.target_hero_idx, self.selected_slot, orb.id)
                        else:
                            _, msg = self.orb_sys.equip_minion_orb(
                                self.target_minion_id, self.target_minion_lv, self.selected_slot, orb.id
                            )
                        self.status_msg, self.status_timer = msg, 2.5
                        return True, player_gold

        return True, player_gold
# ==============================================================================
# ส่วนที่ 5/5: การวาดหน้าต่าง UI (OrbModalUI.draw) และปุ่มกดสำหรับหน้าฮีโร่ 30 ตัว
# ==============================================================================

    def _draw_filter_overlay(self, surface: pygame.Surface, px: int, py: int, panel_w: int, panel_h: int,
                             font: pygame.font.Font, small_font: pygame.font.Font):
        self._filter_click_items = []
        ov = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        ov.fill((8, 10, 16, 200))
        surface.blit(ov, (0, 0))

        fw, fh = panel_w - 20, panel_h - 16
        fx, fy = px + 10, py + 8
        f_panel = pygame.Rect(fx, fy, fw, fh)
        pygame.draw.rect(surface, (24, 29, 42), f_panel, border_radius=12)
        pygame.draw.rect(surface, (0, 235, 220), f_panel, 2, border_radius=12)

        surface.blit(font.render("ตัวกรองลูกแก้ว (ความสามารถ / เผ่า / สี)", True, (255, 225, 105)), (fx + 18, fy + 12))

        # หมวด 1: สี / ระดับ (Rank)
        y_cur = fy + 46
        surface.blit(small_font.render("1. สี / ระดับ:", True, (170, 200, 240)), (fx + 18, y_cur))
        y_cur += 22
        rank_opts = [
            (0, "ทั้งหมด", (190, 195, 205)),
            (1, "I (ขาว)", (240, 240, 245)),
            (2, "II (เขียว)", (85, 230, 125)),
            (3, "III (ฟ้า)", (75, 185, 255)),
            (4, "IV (ม่วง)", (195, 105, 255)),
            (5, "V (ทอง)", (255, 185, 50)),
        ]
        rx = fx + 18
        for r_val, r_name, r_col in rank_opts:
            btn = pygame.Rect(rx, y_cur, 108, 28)
            active = (self.filter_rank == r_val)
            pygame.draw.rect(surface, (55, 70, 95) if active else (34, 40, 54), btn, border_radius=6)
            pygame.draw.rect(surface, r_col if active else (80, 90, 110), btn, 2 if active else 1, border_radius=6)
            ts = small_font.render(r_name, True, r_col)
            surface.blit(ts, (btn.centerx - ts.get_width() // 2, btn.centery - ts.get_height() // 2))
            self._filter_click_items.append(("RANK", r_val, btn))
            rx += 114

        # หมวด 2: ความสามารถ
        y_cur += 36
        surface.blit(small_font.render("2. ความสามารถ:", True, (170, 200, 240)), (fx + 18, y_cur))
        y_cur += 22
        type_opts = [
            ("ALL", "ทั้งหมด"), ("atk", "โจมตีเผ่า"), ("def", "ลดดาเมจเผ่า"), ("hp", "HP ถาวร"),
            ("stun", "สตั๊นเผ่า"), ("slow", "สโลว์เผ่า"), ("weaken", "อ่อนแอเผ่า"), ("knockback", "ผลักเผ่า"),
        ]
        tx, ty = fx + 18, y_cur
        for idx, (t_id, t_name) in enumerate(type_opts):
            if idx > 0 and idx % 4 == 0:
                tx = fx + 18
                ty += 31
            btn = pygame.Rect(tx, ty, 166, 26)
            active = (self.filter_type == t_id)
            pygame.draw.rect(surface, (45, 115, 165) if active else (34, 40, 54), btn, border_radius=6)
            pygame.draw.rect(surface, (0, 235, 220) if active else (80, 90, 110), btn, 2 if active else 1, border_radius=6)
            ts = small_font.render(t_name, True, (255, 255, 255))
            surface.blit(ts, (btn.centerx - ts.get_width() // 2, btn.centery - ts.get_height() // 2))
            self._filter_click_items.append(("TYPE", t_id, btn))
            tx += 172

        # หมวด 3: เผ่า (19 เผ่า)
        y_cur = ty + 34
        surface.blit(small_font.render("3. เผ่า (19 เผ่า):", True, (170, 200, 240)), (fx + 18, y_cur))
        y_cur += 22
        trait_opts = [("ALL", "ทุกเผ่า", (200, 205, 215))] + list(ALL_19_TRAITS)
        gx, gy = fx + 18, y_cur
        for idx, (tr_id, tr_name, tr_col) in enumerate(trait_opts):
            if idx > 0 and idx % 5 == 0:
                gx = fx + 18
                gy += 29
            btn = pygame.Rect(gx, gy, 134, 25)
            active = (self.filter_trait == tr_id)
            pygame.draw.rect(surface, (65, 60, 45) if active else (34, 40, 54), btn, border_radius=5)
            pygame.draw.rect(surface, tr_col if active else (75, 85, 105), btn, 2 if active else 1, border_radius=5)
            ts = small_font.render(tr_name, True, tr_col if active else (225, 230, 240))
            surface.blit(ts, (btn.centerx - ts.get_width() // 2, btn.centery - ts.get_height() // 2))
            self._filter_click_items.append(("TRAIT", tr_id, btn))
            gx += 139

        # ปุ่มล้างตัวกรอง & ปุ่มตกลง
        reset_btn = pygame.Rect(fx + fw // 2 - 185, f_panel.bottom - 44, 170, 34)
        pygame.draw.rect(surface, (165, 55, 55), reset_btn, border_radius=8)
        pygame.draw.rect(surface, (255, 255, 255), reset_btn, 1, border_radius=8)
        rt = small_font.render("ล้างตัวกรอง", True, (255, 255, 255))
        surface.blit(rt, (reset_btn.centerx - rt.get_width() // 2, reset_btn.centery - rt.get_height() // 2))
        self._filter_click_items.append(("RESET", None, reset_btn))

        done_btn = pygame.Rect(fx + fw // 2 + 15, f_panel.bottom - 44, 170, 34)
        pygame.draw.rect(surface, (45, 165, 85), done_btn, border_radius=8)
        pygame.draw.rect(surface, (255, 255, 255), done_btn, 1, border_radius=8)
        dt_s = small_font.render("ตกลง / ดูผลลัพธ์", True, (255, 255, 255))
        surface.blit(dt_s, (done_btn.centerx - dt_s.get_width() // 2, done_btn.centery - dt_s.get_height() // 2))
        self._filter_click_items.append(("CLOSE", None, done_btn))
    def draw(self, surface: pygame.Surface, font: pygame.font.Font, small_font: pygame.font.Font, player_gold: int):
        if not self.visible:
            return
        sw, sh = surface.get_size()
        overlay = pygame.Surface((sw, sh), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 175))
        surface.blit(overlay, (0, 0))

        panel_w, panel_h = min(760, sw - 40), min(520, sh - 40)
        px, py = (sw - panel_w) // 2, (sh - panel_h) // 2
        pygame.draw.rect(surface, (28, 32, 46), (px, py, panel_w, panel_h), border_radius=12)
        pygame.draw.rect(surface, (110, 160, 255), (px, py, panel_w, panel_h), 2, border_radius=12)

        title = (
            f"จัดการลูกแก้ว - ฮีโร่ #{self.target_hero_idx + 1}"
            if self.target_mode == "hero"
            else f"จัดการลูกแก้ว - ลูกสมุน (Lv.{self.target_minion_lv})"
        )
        surface.blit(font.render(title, True, (255, 240, 160)), (px + 20, py + 14))

        # ปุ่ม "ตัวกรอง" ด้านซ้ายของข้อความ ทอง:
        has_filter = (self.filter_type != "ALL" or self.filter_trait != "ALL" or self.filter_rank != 0)
        self._filter_btn_rect = pygame.Rect(px + panel_w - 315, py + 12, 110, 30)
        pygame.draw.rect(surface, (45, 130, 210) if has_filter else (48, 56, 76), self._filter_btn_rect, border_radius=7)
        pygame.draw.rect(surface, (255, 225, 105) if has_filter else (130, 160, 210), self._filter_btn_rect, 2 if has_filter else 1, border_radius=7)
        f_txt = small_font.render("ตัวกรอง (เปิด)" if has_filter else "ตัวกรอง", True, (255, 255, 255))
        surface.blit(f_txt, (self._filter_btn_rect.centerx - f_txt.get_width() // 2,
                             self._filter_btn_rect.centery - f_txt.get_height() // 2))

        surface.blit(small_font.render(f"ทอง: {player_gold:,}", True, (255, 215, 70)), (px + panel_w - 190, py + 18))

        close_rect = pygame.Rect(px + panel_w - 44, py + 10, 34, 34)
        pygame.draw.rect(surface, (200, 60, 60), close_rect, border_radius=6)
        surface.blit(font.render("X", True, (255, 255, 255)), (close_rect.x + 10, close_rect.y + 4))

        max_slots = 3 if self.target_mode == "hero" else self.orb_sys.get_minion_max_slots(self.target_minion_lv)
        cur_slots = (
            self.orb_sys.hero_equipped.get(self.target_hero_idx, [None, None, None])
            if self.target_mode == "hero"
            else self.orb_sys.minion_equipped.get(self.target_minion_id, [None, None])
        )
        for s in range(max_slots):
            slot_rect = pygame.Rect(px + 20 + s * 235, py + 58, 225, 68)
            border_col = (255, 215, 80) if s == self.selected_slot else (90, 100, 130)
            pygame.draw.rect(surface, (40, 46, 66), slot_rect, border_radius=8)
            pygame.draw.rect(surface, border_col, slot_rect, 2, border_radius=8)

            oid = cur_slots[s] if s < len(cur_slots) else None
            orb = self.orb_sys.inventory.get(oid) if oid else None
            surface.blit(small_font.render(f"ช่องที่ {s + 1}", True, (170, 190, 230)), (slot_rect.x + 8, slot_rect.y + 6))
            if orb:
                surface.blit(small_font.render(orb.get_display_name(), True, (255, 255, 255)), (slot_rect.x + 8, slot_rect.y + 28))
                surface.blit(small_font.render(orb.get_stat_summary(), True, (140, 240, 170)), (slot_rect.x + 8, slot_rect.y + 46))
                unequip_rect = pygame.Rect(slot_rect.right - 52, slot_rect.y + 6, 46, 22)
                pygame.draw.rect(surface, (160, 65, 65), unequip_rect, border_radius=4)
                surface.blit(small_font.render("ถอด", True, (255, 255, 255)), (unequip_rect.x + 10, unequip_rect.y + 2))
            else:
                surface.blit(small_font.render("- ว่าง -", True, (130, 135, 150)), (slot_rect.x + 8, slot_rect.y + 34))

        list_area = pygame.Rect(px + 20, py + 140, panel_w - 40, panel_h - 185)
        pygame.draw.rect(surface, (20, 24, 34), list_area, border_radius=8)
        surface.set_clip(list_area)

        orbs_list = self._get_filtered_orbs()
        if not orbs_list:
            empty_msg = (
                "ไม่พบลูกแก้วที่ตรงกับตัวกรองที่เลือก"
                if self.orb_sys.inventory
                else "ยังไม่มีลูกแก้วในคลัง (หาได้จากด่าน 10%, กาชา, เควส, ร้านค้า)"
            )
            surface.blit(
                small_font.render(empty_msg, True, (160, 165, 180)),
                (list_area.x + 20, list_area.y + 20),
            )
        else:
            for idx, orb in enumerate(orbs_list):
                row_y = list_area.y + idx * 54 - self.scroll_y
                row_rect = pygame.Rect(list_area.x + 4, row_y + 2, list_area.w - 8, 48)
                if not row_rect.colliderect(list_area):
                    continue
                pygame.draw.rect(surface, (35, 40, 56), row_rect, border_radius=6)
                t_col = TRAIT_COLOR_MAP.get(orb.trait, (200, 200, 200))
                pygame.draw.circle(surface, t_col, (row_rect.x + 18, row_rect.centery), 10)

                name_with_cnt = f"{orb.get_display_name()}  (มี x{orb.count})"
                surface.blit(small_font.render(name_with_cnt, True, (255, 255, 255)), (row_rect.x + 36, row_rect.y + 5))
                surface.blit(small_font.render(orb.get_stat_summary(), True, (150, 220, 255)),
                             (row_rect.x + 36, row_rect.y + 25))

                if orb.orb_type in ("stun", "slow", "weaken", "knockback") and orb.level < 10:
                    cost = get_cc_upgrade_cost(orb.orb_type, orb.level)
                    upg_rect = pygame.Rect(row_rect.right - 210, row_rect.y + 8, 115, 32)
                    pygame.draw.rect(surface, (205, 145, 35), upg_rect, border_radius=5)
                    surface.blit(small_font.render(f"อัป {cost:,}G", True, (20, 20, 20)), (upg_rect.x + 12, upg_rect.y + 7))

                eq_rect = pygame.Rect(row_rect.right - 88, row_rect.y + 8, 80, 32)
                pygame.draw.rect(surface, (55, 165, 95), eq_rect, border_radius=5)
                surface.blit(small_font.render("สวมใส่", True, (255, 255, 255)), (eq_rect.x + 18, eq_rect.y + 7))

        surface.set_clip(None)

        if self.status_timer > 0 and self.status_msg:
            surface.blit(small_font.render(self.status_msg, True, (255, 230, 110)), (px + 20, py + panel_h - 32))

        if self.show_filter_popup:
            self._draw_filter_overlay(surface, px, py, panel_w, panel_h, font, small_font)


def draw_hero_orb_button(surface: pygame.Surface, rect: pygame.Rect, font: pygame.font.Font, equipped_count: int):
    """ฟังก์ชันช่วยวาดปุ่ม 'ลูกแก้ว (x/3)' ในหน้าเลือก/จัดการฮีโร่ทั้ง 30 ตัว"""
    pygame.draw.rect(surface, (70, 115, 210), rect, border_radius=10)
    pygame.draw.rect(surface, (170, 210, 255), rect, 2, border_radius=10)
    label = font.render(f"ลูกแก้ว ({equipped_count}/3)", True, (255, 255, 255))
    surface.blit(label, label.get_rect(center=rect.center))

