# ================= minion_system.py (ส่วนที่ 1 / 25) =================
# ระบบลูกสมุน 300 ตัว (6 ระดับ: Common, Uncommon, Rare, Epic, Legendary, Mythical)
# รองรับ 19 เผ่า (Tribes), ระบบเกราะ, สถานะ CC และ Animation การเดิน/โจมตี
import pygame
import math
import random
from settings import *

SCALE = globals().get("SCALE", 40)
WIDTH = globals().get("WIDTH", 1280)
HEIGHT = globals().get("HEIGHT", 720)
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

MAX_MINION_LEVEL = 100

MINION_RARITY_COLS = {
    "Common": (190, 200, 215),
    "Uncommon": (70, 220, 120),
    "Rare": (70, 160, 255),
    "Epic": (200, 90, 255),
    "Legendary": (255, 195, 40),
    "Mythical": (255, 75, 115),
}

ALL_TRIBES = [
    "white", "red", "black", "gold", "alien", "thunder", "metal",
    "god", "bone", "demon", "star", "ai", "water", "zombie",
    "ice", "venom", "relic", "king", "aku"
]

TRIBE_TO_ORB_TRAIT = {
    "white": "traitless", "traitless": "traitless",
    "red": "red", "black": "black",
    "god": "angel", "angel": "angel",
    "alien": "alien",
    "thunder": "electric", "electric": "electric",
    "gold": "gold", "water": "water", "ice": "ice",
    "metal": "metal", "bone": "bone", "zombie": "zombie",
    "star": "star", "king": "king", "demon": "demon",
    "aku": "aku", "relic": "relic", "venom": "venom", "ai": "ai",
}

MINIONS_DB = {}


def _reg_minion(mid, name, rarity, hp, dmg, cd, spd_stat, rng, arc_deg, respawn,
                tribes=None, effects=None, skill=None, proj=1, color=WHITE,
                weapon="sword", model_tag="infantry", desc=""):
    MINIONS_DB[mid] = {
        "id": mid,
        "name": name,
        "rarity": rarity,
        "hp": float(hp),
        "dmg": float(dmg),
        "cd": float(cd),
        "speed": float(spd_stat) * 72.0,
        "range": float(rng),
        "arc": float(arc_deg),
        "respawn": float(respawn),
        "tribes": list(tribes) if tribes else [],
        "effects": list(effects) if effects else [],
        "skill": dict(skill) if skill else None,
        "proj": int(proj),
        "color": color,
        "weapon": weapon,
        "model_tag": model_tag,
        "desc": desc,
    }


# ---------------- ชุดที่ 1: ลูกสมุนลำดับที่ 1 – 15 (Common - สายพื้นฐาน) ----------------
_reg_minion("m_001", "1. พลทหารไม้กระบอง", "Common", 850, 65, 1.2, 2.10, 2.1, 30, 5.0,
            color=(175, 140, 105), weapon="club", model_tag="militia",
            desc="Common | ระยะใกล้ 2.1 (30°) | ตี 65/1.2วิ | HP 850 | เกิด 5วิ")
_reg_minion("m_002", "2. เด็กฝึกหัดดาบไม้", "Common", 900, 70, 1.0, 2.35, 2.2, 45, 5.0,
            color=(225, 225, 235), weapon="sword", model_tag="trainee",
            desc="Common | ระยะใกล้ 2.2 (45°) | ตี 70/1.0วิ | HP 900 | เกิด 5วิ")
_reg_minion("m_003", "3. ชาวนาถือคราด", "Common", 950, 75, 1.3, 1.95, 2.6, 15, 6.0,
            color=(210, 85, 85), weapon="spear", model_tag="peasant",
            desc="Common | ระยะใกล้ 2.6 (15°) | ตี 75/1.3วิ | HP 950 | เกิด 6วิ")
_reg_minion("m_004", "4. คนงานเหมืองพลั่วเหล็ก", "Common", 1100, 85, 1.4, 1.80, 2.3, 40, 6.0,
            color=(135, 140, 150), weapon="hammer", model_tag="miner",
            desc="Common | ระยะใกล้ 2.3 (40°) | ตี 85/1.4วิ | HP 1,100 | เกิด 6วิ")
_reg_minion("m_005", "5. ทหารยามหอกสั้น", "Common", 1150, 80, 1.1, 2.20, 2.8, 15, 6.0,
            color=(160, 170, 185), weapon="spear", model_tag="guard",
            desc="Common | ระยะใกล้ 2.8 (15°) | ตี 80/1.1วิ | HP 1,150 | เกิด 6วิ")
_reg_minion("m_006", "6. นักล่าสัตว์หนังสติ๊ก", "Common", 800, 60, 1.1, 2.50, 5.2, 0, 5.0,
            color=(105, 185, 115), weapon="bow", model_tag="hunter",
            desc="Common | ระยะไกล 5.2 (ยิงหิน 1 นัด) | ตี 60/1.1วิ | HP 800 | เกิด 5วิ")
_reg_minion("m_007", "7. เด็กปาหิน", "Common", 820, 65, 1.0, 2.75, 4.5, 0, 5.0,
            color=(180, 165, 145), weapon="throw", model_tag="kid",
            desc="Common | ระยะกลาง 4.5 (ขว้างหิน) | ตี 65/1.0วิ | HP 820 | เกิด 5วิ")
_reg_minion("m_008", "8. พลโล่ไม้", "Common", 1450, 60, 1.5, 1.50, 2.0, 50, 7.0,
            color=(165, 125, 85), weapon="shield", model_tag="tank",
            desc="Common | ระยะใกล้ 2.0 (50°) | ตี 60/1.5วิ | HP 1,450 | เกิด 7วิ")
_reg_minion("m_009", "9. นักรบขวานตัดฟืน", "Common", 1050, 95, 1.4, 2.05, 2.3, 45, 6.0,
            color=(195, 110, 75), weapon="axe", model_tag="woodcutter",
            desc="Common | ระยะใกล้ 2.3 (45°) | ตี 95/1.4วิ | HP 1,050 | เกิด 6วิ")
_reg_minion("m_010", "10. พลธนูฝึกหัด", "Common", 850, 70, 1.2, 2.40, 5.5, 0, 6.0,
            color=(130, 200, 130), weapon="bow", model_tag="archer",
            desc="Common | ระยะไกล 5.5 (ยิงธนู 1 นัด) | ตี 70/1.2วิ | HP 850 | เกิด 6วิ")
_reg_minion("m_011", "11. โจรลอบกัดมีดสั้น", "Common", 880, 75, 0.85, 3.20, 2.0, 25, 5.0,
            color=(95, 100, 115), weapon="dagger", model_tag="rogue",
            desc="Common | ระยะใกล้ 2.0 (25°) | ตี 75/0.85วิ | HP 880 | เกิด 5วิ")
_reg_minion("m_012", "12. นักบวชฝึกหัดไม้เท้า", "Common", 900, 70, 1.3, 2.15, 4.8, 0, 6.0,
            color=(180, 185, 200), weapon="staff", model_tag="priest",
            desc="Common | ระยะกลาง 4.8 (ลูกพลังแสง) | ตี 70/1.3วิ | HP 900 | เกิด 6วิ")
_reg_minion("m_013", "13. สุนัขล่าเนื้อ", "Common", 830, 72, 0.8, 3.80, 2.0, 20, 5.0,
            color=(155, 105, 65), weapon="claw", model_tag="beast",
            desc="Common | ระยะใกล้ 2.0 (20°) | ตี 72/0.8วิ | วิ่งไว 3.80 | HP 830 | เกิด 5วิ")
_reg_minion("m_014", "14. ทหารราบดาบเหล็ก", "Common", 1250, 90, 1.1, 2.25, 2.3, 45, 7.0,
            color=(110, 165, 235), weapon="sword", model_tag="footman",
            desc="Common | ระยะใกล้ 2.3 (45°) | ตี 90/1.1วิ | HP 1,250 | เกิด 7วิ")
_reg_minion("m_015", "15. พลหน้าไม้เบา", "Common", 920, 95, 1.5, 2.10, 5.8, 0, 7.0,
            color=(165, 145, 110), weapon="crossbow", model_tag="archer",
            desc="Common | ระยะไกล 5.8 (ยิงลูกดอก 1 นัด) | ตี 95/1.5วิ | HP 920 | เกิด 7วิ")
# ================= minion_system.py (ส่วนที่ 2 / 25) =================
# ---------------- ชุดที่ 2: ลูกสมุนลำดับที่ 16 – 30 (Common - สายพัฒนา) ----------------
_reg_minion("m_016", "16. ทหารหอกยาวแนวหน้า", "Common", 1300, 88, 1.15, 2.15, 3.0, 15, 7.0,
            color=(140, 165, 195), weapon="spear", model_tag="pikeman",
            desc="Common | ระยะใกล้ 3.0 (15°) | ตี 88/1.15วิ | HP 1,300 | เกิด 7วิ")
_reg_minion("m_017", "17. พลค้อนทุบหิน", "Common", 1400, 100, 1.45, 1.85, 2.2, 40, 7.0,
            color=(155, 130, 105), weapon="hammer", model_tag="miner",
            desc="Common | ระยะใกล้ 2.2 (40°) | ตี 100/1.45วิ | HP 1,400 | เกิด 7วิ")
_reg_minion("m_018", "18. นักธนูลาดตระเวน", "Common", 880, 78, 1.1, 2.65, 5.6, 0, 6.0,
            color=(95, 185, 125), weapon="bow", model_tag="scout",
            desc="Common | ระยะไกล 5.6 | ตี 78/1.1วิ | วิ่งไว 2.65 | HP 880 | เกิด 6วิ")
_reg_minion("m_019", "19. นักเวทฝึกหัดลูกไฟ", "Common", 860, 85, 1.3, 2.20, 5.0, 0, 6.0,
            color=(235, 125, 65), weapon="staff", model_tag="mage",
            desc="Common | ระยะกลาง 5.0 (ลูกไฟ) | ตี 85/1.3วิ | HP 860 | เกิด 6วิ")
_reg_minion("m_020", "20. พลโล่เหล็กกล้า", "Common", 1600, 68, 1.5, 1.55, 2.1, 50, 8.0,
            color=(150, 160, 175), weapon="shield", model_tag="tank",
            desc="Common | ระยะใกล้ 2.1 (50°) | ตี 68/1.5วิ | HP 1,600 | เกิด 8วิ")
_reg_minion("m_021", "21. มือมีดเงาจู่โจม", "Common", 910, 82, 0.8, 3.35, 2.0, 30, 6.0,
            color=(85, 95, 110), weapon="dual_dagger", model_tag="rogue",
            desc="Common | ระยะใกล้ 2.0 (30°) | ตี 82/0.8วิ | วิ่งไว 3.35 | HP 910 | เกิด 6วิ")
_reg_minion("m_022", "22. นักรบขวานศึก", "Common", 1200, 102, 1.35, 2.10, 2.4, 45, 7.0,
            color=(205, 95, 75), weapon="axe", model_tag="warrior",
            desc="Common | ระยะใกล้ 2.4 (45°) | ตี 102/1.35วิ | HP 1,200 | เกิด 7วิ")
_reg_minion("m_023", "23. พลปืนคาบศิลา", "Common", 940, 110, 1.6, 2.05, 5.8, 0, 7.0,
            color=(135, 140, 155), weapon="gun", model_tag="trooper",
            desc="Common | ระยะไกล 5.8 (ยิงกระสุน) | ตี 110/1.6วิ | HP 940 | เกิด 7วิ")
_reg_minion("m_024", "24. หมาป่าแห่งพงไพร", "Common", 890, 80, 0.78, 3.90, 2.1, 25, 6.0,
            color=(130, 135, 145), weapon="claw", model_tag="beast",
            desc="Common | ระยะใกล้ 2.1 (25°) | ตี 80/0.78วิ | วิ่งไว 3.90 | HP 890 | เกิด 6วิ")
_reg_minion("m_025", "25. นักบวชแห่งแสงอรุณ", "Common", 960, 76, 1.25, 2.25, 5.0, 0, 7.0,
            color=(245, 225, 135), weapon="staff", model_tag="priest",
            desc="Common | ระยะกลาง 5.0 | ตี 76/1.25วิ | HP 960 | เกิด 7วิ")
_reg_minion("m_026", "26. ทหารดาบใหญ่ฝึกหัด", "Common", 1350, 105, 1.4, 1.95, 2.5, 50, 8.0,
            color=(165, 175, 195), weapon="greatsword", model_tag="warrior",
            desc="Common | ระยะใกล้ 2.5 (50°) | ตี 105/1.4วิ | HP 1,350 | เกิด 8วิ")
_reg_minion("m_027", "27. นักเวทสายลม", "Common", 870, 80, 1.15, 2.40, 5.2, 0, 6.0,
            color=(115, 225, 185), weapon="staff", model_tag="mage",
            desc="Common | ระยะกลาง 5.2 | ตี 80/1.15วิ | HP 870 | เกิด 6วิ")
_reg_minion("m_028", "28. พลธนูเพลิง", "Common", 900, 88, 1.25, 2.35, 5.6, 0, 7.0,
            color=(245, 135, 65), weapon="bow", model_tag="archer",
            desc="Common | ระยะไกล 5.6 (ศรไฟ) | ตี 88/1.25วิ | HP 900 | เกิด 7วิ")
_reg_minion("m_029", "29. องครักษ์หอกเหล็ก", "Common", 1420, 92, 1.15, 2.20, 2.9, 20, 8.0,
            color=(175, 185, 205), weapon="spear", model_tag="guard",
            desc="Common | ระยะใกล้ 2.9 (20°) | ตี 92/1.15วิ | HP 1,420 | เกิด 8วิ")
_reg_minion("m_030", "30. จ่าสิบเอกดาบโล่", "Common", 1550, 96, 1.2, 2.15, 2.3, 45, 8.0,
            color=(195, 180, 125), weapon="sword", model_tag="knight",
            desc="Common | ระยะใกล้ 2.3 (45°) | ตี 96/1.2วิ | HP 1,550 | เกิด 8วิ")
# ================= minion_system.py (ส่วนที่ 3 / 25) =================
# ---------------- ชุดที่ 2 (ต่อ) & ชุดที่ 3: ลูกสมุนลำดับที่ 31 – 45 (Common - Uncommon) ----------------
_reg_minion("m_031", "31. นักแม่นปืนตาเหยี่ยว", "Common", 900, 85, 1.2, 2.45, 5.6, 0, 8.0,
            effects=[{"type": "crit", "chance": 0.12, "mult": 1.40}],
            color=(95, 175, 110), weapon="bow", model_tag="archer",
            desc="Common | ระยะไกล 5.6 | ติดตัว: โอกาส 12% ติดคริติคอล 140%")
_reg_minion("m_032", "32. นักล่ามือฉมัง", "Common", 950, 82, 1.1, 2.70, 4.8, 0, 7.0,
            effects=[{"type": "crit", "chance": 0.10, "mult": 1.50}],
            color=(135, 155, 105), weapon="throw", model_tag="hunter",
            desc="Common | ระยะกลาง 4.8 | ติดตัว: โอกาส 10% ติดคริติคอล 150%")
_reg_minion("m_033", "33. กองกำลังสำรองดาบคู่", "Common", 1020, 70, 0.75, 2.90, 2.1, 40, 8.0,
            skill={"type": "dash_slash", "cd": 6.0, "mult": 1.10},
            color=(110, 195, 215), weapon="dual_sword", model_tag="rogue",
            desc="Common | ตี 70/0.75วิ | สกิล: ทุก 6วิ พุ่งฟันดาบคู่สร้างดาเมจ 110% ATK")
_reg_minion("m_034", "34. พลปาระเบิดควัน", "Common", 920, 80, 1.3, 2.55, 4.5, 0, 8.0,
            skill={"type": "aoe_bomb", "cd": 7.0, "mult": 1.20, "aoe": 1.8},
            color=(150, 145, 165), weapon="throw", model_tag="bomber",
            desc="Common | ระยะกลาง 4.5 | สกิล: ทุก 7วิ ปาระเบิดดินปืนวงกว้าง 120% ATK")
_reg_minion("m_035", "35. ทหารม้าเดินเท้า", "Common", 1450, 95, 1.2, 2.30, 2.4, 50, 9.0,
            effects=[{"type": "armor_burst", "chance": 0.15, "cd": 8.0, "dur": 2.5, "val": 90.0}],
            color=(185, 165, 125), weapon="sword", model_tag="knight",
            desc="Common | ตี 95/1.2วิ | ติดตัว: เมื่อถูกตี โอกาส 15% เพิ่มเกราะ +90 นาน 2.5วิ (CD 8วิ)")
_reg_minion("m_036", "36. นักสู้ข้างถนน", "Common", 1120, 85, 0.8, 3.10, 2.0, 30, 8.0,
            effects=[{"type": "survive", "chance": 0.30, "cd": 15.0, "dur": 1.0}],
            color=(225, 175, 95), weapon="fist", model_tag="brawler",
            desc="Common | ตี 85/0.8วิ | ติดตัว: โอกาส 30% รอดตายเหลือ 1 HP นาน 1วิ (CD 15วิ)")
_reg_minion("m_037", "37. ผู้ถือธงกองทัพ", "Common", 1280, 78, 1.25, 2.25, 2.9, 20, 8.0,
            effects=[{"type": "low_hp_atk", "chance": 0.35, "hp_pct": 0.45, "cd": 10.0, "dur": 3.0, "val": 0.20}],
            color=(235, 195, 75), weapon="spear", model_tag="flagbearer",
            desc="Common | ตี 78/1.25วิ | ติดตัว: HP<45% โอกาส 35% เพิ่ม ATK +20% นาน 3วิ (CD 10วิ)")
_reg_minion("m_038", "38. นักเวทคลื่นกระแทก", "Common", 940, 88, 1.3, 2.20, 4.9, 0, 8.0,
            effects=[{"type": "wave", "chance": 0.20, "cd": 4.0}],
            color=(85, 185, 245), weapon="staff", model_tag="mage",
            desc="Common | ระยะกลาง 4.9 | ติดตัว: โอกาส 20% ปล่อยคลื่นเวททะลุเป้าหมาย (CD 4วิ)")
_reg_minion("m_039", "39. ทหารเกราะเหล็กหนัก", "Common", 1650, 95, 1.5, 1.35, 2.2, 40, 9.0,
            effects=[{"type": "armor_regen", "chance": 0.40, "interval": 7.0, "dur": 2.5, "val": 55.0}],
            color=(120, 125, 135), weapon="greatsword", model_tag="heavy",
            desc="Common | ตี 95/1.5วิ | ติดตัว: ทุก 7วิ โอกาส 40% ฟื้นฟูเกราะ 55 หน่วย นาน 2.5วิ")
_reg_minion("m_040", "40. พลแม่นหน้าไม้", "Common", 980, 105, 1.4, 2.15, 6.0, 0, 9.0,
            effects=[{"type": "crit", "chance": 0.15, "mult": 1.50}],
            color=(155, 175, 145), weapon="crossbow", model_tag="archer",
            desc="Common | ระยะไกล 6.0 | ติดตัว: โอกาส 15% ติดคริติคอล 150%")
_reg_minion("m_041", "41. นักรบปราบคนเถื่อน", "Uncommon", 1850, 125, 1.15, 2.45, 2.3, 45, 10.0,
            tribes=["white"],
            effects=[{"type": "massive_dmg", "tribes": ["white"], "chance": 0.25, "cd": 4.0, "dur": 2.5, "mult": 2.0}],
            skill={"type": "jump_smash", "cd": 6.0, "mult": 1.30},
            color=(140, 175, 230), weapon="greatsword", model_tag="warrior",
            desc="Uncommon | เก่ง White: โอกาส 25% ตีแรง x2 นาน 2.5วิ | สกิล: ทุก 6วิ กระโดดฟัน 130% ATK")
_reg_minion("m_042", "42. พลหอกเจาะเกราะแดง", "Uncommon", 1950, 130, 1.2, 2.30, 3.0, 15, 11.0,
            tribes=["red"],
            effects=[{"type": "armor_shred", "tribes": ["red"], "chance": 0.22, "cd": 5.0, "dur": 3.0, "val": 0.20}],
            skill={"type": "multi_thrust", "cd": 7.0, "mult": 1.50},
            color=(105, 185, 240), weapon="spear", model_tag="spearman",
            desc="Uncommon | เก่ง Red: โอกาส 22% ลดเกราะ 20% นาน 3วิ | สกิล: ทุก 7วิ แทงรัว 3 ครั้ง 150% ATK")
_reg_minion("m_043", "43. จอมเวทโซ่ตรวนเงา", "Uncommon", 1650, 120, 1.25, 2.35, 5.4, 0, 11.0,
            tribes=["black"],
            effects=[{"type": "slow", "tribes": ["black"], "chance": 0.25, "cd": 5.0, "dur": 2.5, "val": 0.35}],
            skill={"type": "aoe_circle", "cd": 8.0, "mult": 1.25, "aoe": 2.0},
            color=(230, 220, 185), weapon="staff", model_tag="mage",
            desc="Uncommon | เก่ง Black: โอกาส 25% Slow 35% นาน 2.5วิ | สกิล: ทุก 8วิ วงเวทใต้เท้า 125% ATK")
_reg_minion("m_044", "44. อัศวินโล่กันกระแทก", "Uncommon", 2400, 110, 1.4, 1.70, 2.1, 45, 12.0,
            tribes=["red"],
            effects=[{"type": "resist_tribe", "tribes": ["red"], "chance": 0.30, "cd": 8.0, "dur": 3.5, "val": 0.50}],
            skill={"type": "shield_bash", "cd": 7.0, "mult": 1.15, "kb": 80.0},
            color=(165, 175, 195), weapon="shield", model_tag="tank",
            desc="Uncommon | เก่ง Red: ถูกตีโอกาส 30% ลดดาเมจ 50% นาน 3.5วิ | สกิล: ทุก 7วิ กระแทกโล่ผลักศัตรู")
_reg_minion("m_045", "45. นักล่าค่าหัวทองคำ", "Uncommon", 1700, 135, 0.9, 3.30, 2.1, 30, 11.0,
            tribes=["gold"],
            effects=[{"type": "silence", "tribes": ["gold"], "chance": 0.20, "cd": 6.0, "dur": 2.0}],
            skill={"type": "warp_strike", "cd": 6.0, "mult": 1.40},
            color=(125, 130, 145), weapon="dual_dagger", model_tag="assassin",
            desc="Uncommon | เก่ง Gold: โอกาส 20% ใบ้ 2วิ | สกิล: ทุก 6วิ พุ่งวาร์ปฟันหลัง 140% ATK")
# ================= minion_system.py (ส่วนที่ 4 / 25) =================
# ---------------- ชุดที่ 3 (ต่อ) & ชุดที่ 4: ลูกสมุนลำดับที่ 46 – 60 (Uncommon) ----------------
_reg_minion("m_046", "46. พลปืนฉมวกเอเลี่ยน", "Uncommon", 1800, 140, 1.3, 2.25, 5.6, 0, 11.0,
            tribes=["alien"],
            effects=[
                {"type": "strong_against", "tribes": ["alien"], "chance": 0.25, "cd": 7.0, "dur": 3.0, "val": 0.35}],
            skill={"type": "pierce_shot", "cd": 8.0, "mult": 1.50},
            color=(80, 145, 225), weapon="gun", model_tag="trooper",
            desc="Uncommon | เก่ง Alien: โอกาส 25% ตีแรง+อึด 35% นาน 3วิ | สกิล: ทุก 8วิ ยิงฉมวกทะลุ 150% ATK")
_reg_minion("m_047", "47. องครักษ์สายลมพายุ", "Uncommon", 1900, 125, 1.05, 2.95, 2.4, 55, 11.0,
            tribes=["white", "black"],
            effects=[{"type": "knockback", "tribes": ["white", "black"], "chance": 0.18, "cd": 5.0, "kb": 60.0}],
            skill={"type": "whirlwind", "cd": 6.5, "mult": 1.30},
            color=(95, 215, 155), weapon="halberd", model_tag="vanguard",
            desc="Uncommon | เก่ง White,Black: โอกาส 18% ผลักถอยหลัง | สกิล: ทุก 6.5วิ ควงง้าวรอบตัว 130% ATK")
_reg_minion("m_048", "48. นักบวชพิษมรณะ", "Uncommon", 1680, 115, 1.2, 2.30, 4.7, 0, 11.0,
            tribes=["red"],
            effects=[
                {"type": "poison", "tribes": ["red"], "chance": 0.25, "cd": 5.0, "dur": 3.0, "dps": 40.0},
                {"type": "immune_poison", "chance": 0.35, "cd": 8.0, "dur": 4.0},
            ],
            skill={"type": "aoe_poison", "cd": 7.5, "mult": 1.20, "aoe": 2.0},
            color=(155, 95, 195), weapon="staff", model_tag="plague_priest",
            desc="Uncommon | เก่ง Red: ติดพิษ 40/วิ นาน 3วิ, กันพิษ 4วิ | สกิล: ทุก 7.5วิ หมอกพิษ 120% ATK")
_reg_minion("m_049", "49. นักรบคลั่งไร้สี", "Uncommon", 2150, 145, 1.1, 2.70, 2.3, 50, 12.0,
            effects=[
                {"type": "low_hp_atk", "chance": 0.35, "hp_pct": 0.45, "cd": 10.0, "dur": 3.5, "val": 0.30},
                {"type": "survive", "chance": 0.25, "cd": 18.0, "dur": 1.5},
            ],
            skill={"type": "dash_slash", "cd": 6.0, "mult": 1.55},
            color=(210, 110, 95), weapon="greatsword", model_tag="berserker",
            desc="Uncommon | ติดตัว: HP<45% ATK+30%, รอดตาย 1 HP (25%) | สกิล: ทุก 6วิ คำรามพุ่งฟัน 155% ATK")
_reg_minion("m_050", "50. ผู้พิทักษ์เกราะสายฟ้า", "Uncommon", 2250, 120, 1.25, 2.10, 2.2, 40, 12.0,
            tribes=["thunder"],
            effects=[
                {"type": "immune_stun", "chance": 0.35, "cd": 8.0, "dur": 3.5},
                {"type": "resist_tribe", "tribes": ["thunder"], "chance": 0.30, "cd": 8.0, "dur": 4.0, "val": 0.35},
            ],
            skill={"type": "aoe_slam", "cd": 7.0, "mult": 1.35, "aoe": 2.2},
            color=(245, 215, 65), weapon="hammer", model_tag="guardian",
            desc="Uncommon | เก่ง Thunder: กัน Stun 3.5วิ, ลดดาเมจ 35% 4วิ | สกิล: ทุก 7วิ ปักค้อนสายฟ้า 135% ATK")
_reg_minion("m_051", "51. ค้อนยักษ์ทุบโลหะ", "Uncommon", 2350, 150, 1.35, 1.85, 2.2, 40, 11.0,
            tribes=["metal"],
            effects=[{"type": "stun", "tribes": ["metal"], "chance": 0.18, "cd": 6.0, "dur": 1.5}],
            skill={"type": "aoe_slam", "cd": 7.0, "mult": 1.40, "aoe": 2.0},
            color=(175, 180, 190), weapon="hammer", model_tag="brute",
            desc="Uncommon | เก่ง Metal: โอกาส 18% Stun 1.5วิ | สกิล: ทุก 7วิ เงื้อค้อนทุบพื้น 140% ATK")
_reg_minion("m_052", "52. นักบวชปราบเทพ", "Uncommon", 1750, 130, 1.2, 2.30, 4.8, 0, 11.0,
            tribes=["god"],
            effects=[{"type": "silence", "tribes": ["god"], "chance": 0.22, "cd": 6.0, "dur": 2.5}],
            skill={"type": "pierce_shot", "cd": 7.5, "mult": 1.35},
            color=(205, 210, 225), weapon="staff", model_tag="cleric",
            desc="Uncommon | เก่ง God: โอกาส 22% ใบ้ 2.5วิ (ห้ามเกิดใหม่) | สกิล: ทุก 7.5วิ ลำแสงศักดิ์สิทธิ์ 135% ATK")
_reg_minion("m_053", "53. พลธนูเพลิงชำระกระดูก", "Uncommon", 1620, 140, 1.15, 2.50, 5.7, 0, 11.0,
            tribes=["bone"],
            effects=[{"type": "massive_dmg", "tribes": ["bone"], "chance": 0.25, "cd": 4.0, "dur": 2.5, "mult": 2.0}],
            skill={"type": "pierce_shot", "cd": 6.5, "mult": 1.45},
            color=(235, 110, 55), weapon="bow", model_tag="archer",
            desc="Uncommon | เก่ง Bone: โอกาส 25% ตีแรง x2 นาน 2.5วิ | สกิล: ทุก 6.5วิ ยิงศรอาบไฟ 145% ATK")
_reg_minion("m_054", "54. นักปราบปีศาจดาบเงิน", "Uncommon", 1920, 135, 1.05, 2.65, 2.4, 50, 11.0,
            tribes=["demon"],
            effects=[
                {"type": "strong_against", "tribes": ["demon"], "chance": 0.25, "cd": 7.0, "dur": 3.5, "val": 0.35}],
            skill={"type": "dash_slash", "cd": 6.0, "mult": 1.40},
            color=(125, 165, 225), weapon="sword", model_tag="hunter",
            desc="Uncommon | เก่ง Demon: โอกาส 25% ตีแรง+อึด 35% นาน 3.5วิ | สกิล: ทุก 6วิ พุ่งแทงดาบเงิน 140% ATK")
_reg_minion("m_055", "55. นักเวทตรึงดวงดาว", "Uncommon", 1680, 125, 1.25, 2.25, 5.5, 0, 11.0,
            tribes=["star"],
            effects=[{"type": "slow", "tribes": ["star"], "chance": 0.28, "cd": 5.0, "dur": 3.0, "val": 0.40}],
            skill={"type": "aoe_circle", "cd": 8.0, "mult": 1.30, "aoe": 2.2},
            color=(110, 130, 235), weapon="staff", model_tag="astrologer",
            desc="Uncommon | เก่ง Star: โอกาส 28% Slow 40% นาน 3วิ | สกิล: ทุก 8วิ บ่อแรงโน้มถ่วง 130% ATK")
_reg_minion("m_056", "56. แฮกเกอร์ปืนช็อตไฟฟ้า", "Uncommon", 1700, 130, 1.1, 2.60, 4.6, 0, 11.0,
            tribes=["ai"],
            effects=[{"type": "silence", "tribes": ["ai"], "chance": 0.24, "cd": 6.0, "dur": 2.5}],
            skill={"type": "pierce_shot", "cd": 7.0, "mult": 1.35},
            color=(75, 215, 245), weapon="gun", model_tag="hacker",
            desc="Uncommon | เก่ง AI: โอกาส 24% ใบ้ 2.5วิ (ห้ามอมตะ) | สกิล: ทุก 7วิ ยิงคลื่นแม่เหล็ก 135% ATK")
_reg_minion("m_057", "57. นักรบหอกสายฟ้าผ่า", "Uncommon", 1980, 135, 1.15, 2.40, 2.9, 20, 11.0,
            tribes=["water"],
            effects=[{"type": "massive_dmg", "tribes": ["water"], "chance": 0.22, "cd": 4.5, "dur": 2.5, "mult": 2.0}],
            skill={"type": "dash_slash", "cd": 6.5, "mult": 1.45},
            color=(245, 205, 75), weapon="spear", model_tag="trooper",
            desc="Uncommon | เก่ง Water: โอกาส 22% ตีแรง x2 นาน 2.5วิ | สกิล: ทุก 6.5วิ พุ่งแทงหอกสายฟ้า 145% ATK")
_reg_minion("m_058", "58. นักบวชเพลิงเผาศพ", "Uncommon", 1660, 125, 1.2, 2.35, 4.9, 0, 11.0,
            tribes=["zombie"],
            effects=[{"type": "knockup", "tribes": ["zombie"], "chance": 0.18, "cd": 6.0, "dur": 1.2}],
            skill={"type": "aoe_circle", "cd": 7.0, "mult": 1.35, "aoe": 2.0},
            color=(235, 130, 65), weapon="staff", model_tag="priest",
            desc="Uncommon | เก่ง Zombie: โอกาส 18% ยกลอย 1.2วิ | สกิล: ทุก 7วิ จุดเสาไฟพวยพุ่ง 135% ATK")
_reg_minion("m_059", "59. ทหารช่างพ่นไฟ", "Uncommon", 2050, 120, 0.95, 2.15, 3.4, 0, 12.0,
            tribes=["ice"],
            effects=[{"type": "armor_shred", "tribes": ["ice"], "chance": 0.25, "cd": 5.0, "dur": 3.5, "val": 0.25}],
            skill={"type": "aoe_circle", "cd": 6.5, "mult": 1.40, "aoe": 2.2},
            color=(225, 75, 65), weapon="gun", model_tag="sapper",
            desc="Uncommon | เก่ง Ice: โอกาส 25% ลดเกราะ 25% นาน 3.5วิ | สกิล: ทุก 6.5วิ พ่นลูกไฟใหญ่ 140% ATK")
_reg_minion("m_060", "60. หน่วยสอดแนมกล้องตรวจจับ", "Uncommon", 1720, 130, 1.0, 3.10, 5.3, 0, 11.0,
            tribes=["venom"],
            effects=[{"type": "silence", "tribes": ["venom"], "chance": 0.24, "cd": 6.0, "dur": 2.5}],
            skill={"type": "aoe_circle", "cd": 7.0, "mult": 1.30, "aoe": 2.0},
            color=(125, 205, 125), weapon="gun", model_tag="scout",
            desc="Uncommon | เก่ง Venom: โอกาส 24% ใบ้ 2.5วิ (ห้ามล่องหน) | สกิล: ทุก 7วิ ยิงพลุแฟลร์ 130% ATK")
# ================= minion_system.py (ส่วนที่ 5 / 25) =================
# ---------------- ชุดที่ 4 (ต่อ): ลูกสมุนลำดับที่ 61 – 75 (Uncommon) ----------------
_reg_minion("m_061", "61. นักโบราณคดีแส้หนัง", "Uncommon", 1820, 125, 1.1, 2.60, 3.6, 0, 11.0,
            tribes=["relic"],
            effects=[{"type": "knockback", "tribes": ["relic"], "chance": 0.25, "cd": 5.0, "kb": 80.0}],
            skill={"type": "whirlwind", "cd": 6.0, "mult": 1.35},
            color=(180, 135, 85), weapon="whip", model_tag="explorer",
            desc="Uncommon | เก่ง Relic: โอกาส 25% ผลักถอยหลัง 2 หน่วย | สกิล: ทุก 6วิ สะบัดแส้ฟาด 135% ATK")
_reg_minion("m_062", "62. พลโล่กันพิษ", "Uncommon", 2380, 115, 1.35, 1.80, 2.1, 40, 12.0,
            tribes=["demon"],
            effects=[{"type": "resist_tribe", "tribes": ["demon"], "chance": 0.28, "cd": 8.0, "dur": 4.0, "val": 0.50}],
            skill={"type": "shield_bash", "cd": 7.5, "mult": 1.20, "kb": 80.0},
            color=(135, 195, 155), weapon="shield", model_tag="tank",
            desc="Uncommon | เก่ง Demon: ถูกตีโอกาส 28% ลดดาเมจ 50% นาน 4วิ | สกิล: ทุก 7.5วิ กระแทกโล่ผลักศัตรู")
_reg_minion("m_063", "63. นักรบขวานคู่ทลายเกราะ", "Uncommon", 1960, 140, 1.1, 2.55, 2.2, 50, 11.0,
            tribes=["gold"],
            effects=[{"type": "armor_shred", "tribes": ["gold"], "chance": 0.24, "cd": 5.0, "dur": 3.5, "val": 0.25}],
            skill={"type": "jump_smash", "cd": 6.5, "mult": 1.50},
            color=(215, 95, 85), weapon="dual_axe", model_tag="warrior",
            desc="Uncommon | เก่ง Gold: โอกาส 24% ลดเกราะ 25% นาน 3.5วิ | สกิล: ทุก 6.5วิ กระโดดสับขวานคู่ 150% ATK")
_reg_minion("m_064", "64. พลปืนลูกซองกระสุนเงิน", "Uncommon", 1850, 155, 1.45, 2.20, 3.8, 0, 12.0,
            tribes=["zombie"],
            effects=[{"type": "knockback", "tribes": ["zombie"], "chance": 0.26, "cd": 5.0, "kb": 80.0}],
            skill={"type": "spread_shot", "cd": 7.0, "mult": 1.45},
            color=(175, 155, 130), weapon="gun", model_tag="cowboy",
            desc="Uncommon | เก่ง Zombie: โอกาส 26% ผลักถอยหลัง 2 หน่วย | สกิล: ทุก 7วิ ยิงลูกซองกระจาย 145% ATK")
_reg_minion("m_065", "65. นักเวทเข็มพิษ", "Uncommon", 1640, 120, 1.05, 2.45, 5.4, 0, 11.0,
            tribes=["water"],
            effects=[{"type": "poison", "tribes": ["water"], "chance": 0.25, "cd": 5.0, "dur": 3.5, "dps": 45.0}],
            skill={"type": "pierce_shot", "cd": 7.0, "mult": 1.30},
            color=(85, 195, 115), weapon="staff", model_tag="mage",
            desc="Uncommon | เก่ง Water: โอกาส 25% ติดพิษ 45/วิ นาน 3.5วิ | สกิล: ทุก 7วิ ยิงเข็มพิษเข้มข้น 130% ATK")
_reg_minion("m_066", "66. อัศวินดาบใหญ่ปราบโลหะ", "Uncommon", 2200, 145, 1.3, 2.05, 2.5, 55, 12.0,
            tribes=["metal"],
            effects=[{"type": "knockup", "tribes": ["metal"], "chance": 0.18, "cd": 6.0, "dur": 1.2}],
            skill={"type": "jump_smash", "cd": 7.0, "mult": 1.45},
            color=(150, 155, 175), weapon="greatsword", model_tag="knight",
            desc="Uncommon | เก่ง Metal: โอกาส 18% ยกลอย 1.2วิ | สกิล: ทุก 7วิ ตวัดดาบเสยขึ้นจากพื้น 145% ATK")
_reg_minion("m_067", "67. มือสังหารมีดสั้นพิษงู", "Uncommon", 1690, 130, 0.85, 3.35, 2.0, 30, 11.0,
            tribes=["white"],
            effects=[{"type": "poison", "tribes": ["white"], "chance": 0.24, "cd": 5.0, "dur": 3.0, "dps": 40.0}],
            skill={"type": "dash_slash", "cd": 6.0, "mult": 1.35},
            color=(75, 165, 105), weapon="dual_dagger", model_tag="assassin",
            desc="Uncommon | เก่ง White: โอกาส 24% ติดพิษ 40/วิ นาน 3วิ | สกิล: ทุก 6วิ พุ่งเฉือนรวดเร็ว 135% ATK")
_reg_minion("m_068", "68. นักบวชแสงสว่าง", "Uncommon", 1740, 125, 1.2, 2.30, 5.2, 0, 11.0,
            tribes=["bone"],
            effects=[{"type": "stun", "tribes": ["bone"], "chance": 0.18, "cd": 6.0, "dur": 1.5}],
            skill={"type": "aoe_circle", "cd": 7.5, "mult": 1.35, "aoe": 2.0},
            color=(250, 235, 155), weapon="staff", model_tag="priest",
            desc="Uncommon | เก่ง Bone: โอกาส 18% Stun 1.5วิ | สกิล: ทุก 7.5วิ เรียกลำแสงสว่างส่องลง 135% ATK")
_reg_minion("m_069", "69. ทหารเกราะต้านทานความเย็น", "Uncommon", 2150, 125, 1.25, 2.15, 2.2, 40, 11.0,
            tribes=["ice"],
            effects=[{"type": "strong_against", "tribes": ["ice"], "chance": 0.25, "cd": 7.0, "dur": 3.5, "val": 0.35}],
            skill={"type": "jump_smash", "cd": 7.0, "mult": 1.40},
            color=(215, 145, 85), weapon="club", model_tag="trooper",
            desc="Uncommon | เก่ง Ice: โอกาส 25% ตีแรง+อึด 35% นาน 3.5วิ | สกิล: ทุก 7วิ ฟาดกระบองติดไฟ 140% ATK")
_reg_minion("m_070", "70. นักเวทโซ่ตรวนวาร์ป", "Uncommon", 1670, 125, 1.25, 2.30, 5.3, 0, 11.0,
            tribes=["star"],
            effects=[{"type": "warp", "tribes": ["star"], "chance": 0.16, "cd": 7.0, "dist": 100.0}],
            skill={"type": "aoe_circle", "cd": 8.0, "mult": 1.30, "aoe": 2.2, "kb": 80.0},
            color=(165, 110, 225), weapon="staff", model_tag="mage",
            desc="Uncommon | เก่ง Star: โอกาส 16% วาร์ปถอยหลัง 2.5 หน่วย | สกิล: ทุก 8วิ ระเบิดวงแหวนเวท 130% ATK")
_reg_minion("m_071", "71. พลธนูหน้าไม้หนัก", "Uncommon", 1800, 150, 1.45, 1.95, 6.1, 0, 12.0,
            tribes=["alien"],
            effects=[{"type": "massive_dmg", "tribes": ["alien"], "chance": 0.22, "cd": 5.0, "dur": 2.5, "mult": 2.0}],
            skill={"type": "pierce_shot", "cd": 7.5, "mult": 1.50},
            color=(140, 155, 175), weapon="crossbow", model_tag="archer",
            desc="Uncommon | เก่ง Alien: โอกาส 22% ตีแรง x2 นาน 2.5วิ | สกิล: ทุก 7.5วิ ยิงลูกดอกเจาะทะลวง 150% ATK")
_reg_minion("m_072", "72. นักรบหอกยาวกันชน", "Uncommon", 2100, 130, 1.2, 2.10, 3.1, 15, 11.0,
            tribes=["black"],
            effects=[{"type": "stun", "tribes": ["black"], "chance": 0.18, "cd": 6.0, "dur": 1.5}],
            skill={"type": "dash_slash", "cd": 6.5, "mult": 1.40},
            color=(155, 165, 180), weapon="spear", model_tag="pikeman",
            desc="Uncommon | เก่ง Black: โอกาส 18% Stun 1.5วิ | สกิล: ทุก 6.5วิ ตั้งท่ารับแล้วแทงสวน 140% ATK")
_reg_minion("m_073", "73. ช่างซ่อมบำรุงค้อนประแจ", "Uncommon", 1950, 135, 1.25, 2.25, 2.2, 40, 11.0,
            tribes=["ai"],
            effects=[{"type": "armor_shred", "tribes": ["ai"], "chance": 0.25, "cd": 5.0, "dur": 3.5, "val": 0.25}],
            skill={"type": "jump_smash", "cd": 7.0, "mult": 1.40},
            color=(95, 165, 235), weapon="hammer", model_tag="engineer",
            desc="Uncommon | เก่ง AI: โอกาส 25% ลดเกราะ 25% นาน 3.5วิ | สกิล: ทุก 7วิ เหวี่ยงประแจยักษ์ฟาด 140% ATK")
_reg_minion("m_074", "74. นักล่าเงามืด", "Uncommon", 1730, 135, 0.95, 3.20, 2.1, 35, 11.0,
            tribes=["venom"],
            effects=[{"type": "slow", "tribes": ["venom"], "chance": 0.26, "cd": 5.0, "dur": 3.0, "val": 0.35}],
            skill={"type": "dash_slash", "cd": 6.0, "mult": 1.40},
            color=(95, 100, 115), weapon="dual_sword", model_tag="assassin",
            desc="Uncommon | เก่ง Venom: โอกาส 26% Slow 35% นาน 3วิ | สกิล: ทุก 6วิ พุ่งฟันไขว้ 140% ATK")
_reg_minion("m_075", "75. พลปืนใหญ่พกพา", "Uncommon", 1900, 160, 1.5, 1.90, 4.5, 0, 12.0,
            tribes=["relic"],
            effects=[{"type": "massive_dmg", "tribes": ["relic"], "chance": 0.22, "cd": 5.0, "dur": 2.5, "mult": 2.0}],
            skill={"type": "aoe_bomb", "cd": 8.0, "mult": 1.55, "aoe": 2.2},
            color=(165, 135, 105), weapon="cannon", model_tag="trooper",
            desc="Uncommon | เก่ง Relic: โอกาส 22% ตีแรง x2 นาน 2.5วิ | สกิล: ทุก 8วิ ยิงกระสุนดินระเบิด 155% ATK")
# ================= minion_system.py (ส่วนที่ 6 / 25) =================
# ---------------- ชุดที่ 5: ลูกสมุนลำดับที่ 76 – 90 (Uncommon - เก่ง 2 สี & Passive) ----------------
_reg_minion("m_076", "76. อัศวินปราบอสูร", "Uncommon", 2150, 140, 1.15, 2.40, 2.4, 50, 12.0,
            tribes=["demon", "bone"],
            effects=[{"type": "strong_against", "tribes": ["demon", "bone"], "chance": 0.24, "cd": 7.0, "dur": 3.5,
                      "val": 0.35}],
            skill={"type": "wave_slash", "cd": 7.0, "mult": 1.40},
            color=(225, 225, 240), weapon="sword", model_tag="paladin",
            desc="Uncommon | เก่ง Demon,Bone: ตีแรง+อึด 35% นาน 3.5วิ | สกิล: ทุก 7วิ ฟันคลื่นดาบแสง 140% ATK")
_reg_minion("m_077", "77. จอมเวทพายุน้ำแข็ง", "Uncommon", 1720, 130, 1.2, 2.35, 5.5, 0, 12.0,
            tribes=["red", "black"],
            effects=[{"type": "slow", "tribes": ["red", "black"], "chance": 0.26, "cd": 5.0, "dur": 3.0, "val": 0.35}],
            skill={"type": "aoe_circle", "cd": 7.5, "mult": 1.35, "aoe": 2.2},
            color=(115, 215, 250), weapon="staff", model_tag="mage",
            desc="Uncommon | เก่ง Red,Black: โอกาส 26% Slow 35% นาน 3วิ | สกิล: ทุก 7.5วิ เสาน้ำแข็งพุ่งขึ้น 135% ATK")
_reg_minion("m_078", "78. พลหอกทลายปราการ", "Uncommon", 2080, 138, 1.2, 2.25, 3.0, 20, 12.0,
            tribes=["gold", "metal"],
            effects=[{"type": "armor_shred", "tribes": ["gold", "metal"], "chance": 0.24, "cd": 5.0, "dur": 3.5,
                      "val": 0.25}],
            skill={"type": "dash_slash", "cd": 7.0, "mult": 1.50},
            color=(110, 115, 125), weapon="spear", model_tag="spearman",
            desc="Uncommon | เก่ง Gold,Metal: ลดเกราะ 25% นาน 3.5วิ | สกิล: ทุก 7วิ ชาร์จหอกพุ่งทะลวง 150% ATK")
_reg_minion("m_079", "79. นักรบค้อนสายฟ้าฟาด", "Uncommon", 2120, 142, 1.25, 2.20, 2.3, 45, 12.0,
            tribes=["water", "ai"],
            effects=[{"type": "stun", "tribes": ["water", "ai"], "chance": 0.18, "cd": 6.0, "dur": 1.5}],
            skill={"type": "aoe_slam", "cd": 7.0, "mult": 1.45, "aoe": 2.0},
            color=(245, 210, 70), weapon="hammer", model_tag="warrior",
            desc="Uncommon | เก่ง Water,AI: โอกาส 18% Stun 1.5วิ | สกิล: ทุก 7วิ ทุบค้อนปล่อยสายฟ้าช็อต 145% ATK")
_reg_minion("m_080", "80. นักล่าวิญญาณและปีศาจ", "Uncommon", 1700, 135, 1.15, 2.55, 5.8, 0, 12.0,
            tribes=["zombie", "venom"],
            effects=[{"type": "massive_dmg", "tribes": ["zombie", "venom"], "chance": 0.22, "cd": 5.0, "dur": 2.5,
                      "mult": 2.0}],
            skill={"type": "pierce_shot", "cd": 7.0, "mult": 1.40},
            color=(195, 225, 245), weapon="bow", model_tag="archer",
            desc="Uncommon | เก่ง Zombie,Venom: ตีแรง x2 นาน 2.5วิ | สกิล: ทุก 7วิ ยิงศรนำวิถีเรืองแสง 140% ATK")
_reg_minion("m_081", "81. นักบวชผนึกพลัง", "Uncommon", 1760, 125, 1.2, 2.30, 4.8, 0, 12.0,
            tribes=["god", "star"],
            effects=[{"type": "silence", "tribes": ["god", "star"], "chance": 0.22, "cd": 6.0, "dur": 2.5}],
            skill={"type": "pierce_shot", "cd": 7.5, "mult": 1.35},
            color=(245, 225, 120), weapon="staff", model_tag="priest",
            desc="Uncommon | เก่ง God,Star: โอกาส 22% ใบ้ 2.5วิ | สกิล: ทุก 7.5วิ กางยันต์ผนึกยิงแสง 135% ATK")
_reg_minion("m_082", "82. พลโล่เหล็กกล้าไร้พ่าย", "Uncommon", 2480, 115, 1.4, 1.75, 2.1, 45, 12.0,
            tribes=["thunder"],
            effects=[
                {"type": "resist_tribe", "tribes": ["thunder"], "chance": 0.28, "cd": 8.0, "dur": 4.0, "val": 0.50},
                {"type": "immune_stun", "chance": 0.30, "cd": 8.0, "dur": 3.5},
            ],
            skill={"type": "shield_bash", "cd": 7.5, "mult": 1.20, "kb": 80.0},
            color=(175, 185, 205), weapon="shield", model_tag="tank",
            desc="Uncommon | เก่ง Thunder: อึด 50% 4วิ, กัน Stun 3.5วิ | สกิล: ทุก 7.5วิ กระแทกโล่ผลักศัตรู")
_reg_minion("m_083", "83. นักดาบเพลิงพิษ", "Uncommon", 1880, 135, 1.05, 2.75, 2.3, 45, 12.0,
            tribes=["alien"],
            effects=[
                {"type": "poison", "tribes": ["alien"], "chance": 0.25, "cd": 5.0, "dur": 3.5, "dps": 45.0},
                {"type": "crit", "chance": 0.15, "mult": 1.50},
            ],
            skill={"type": "wave_slash", "cd": 6.5, "mult": 1.40},
            color=(85, 185, 115), weapon="katana", model_tag="assassin",
            desc="Uncommon | เก่ง Alien: ติดพิษ 45/วิ 3.5วิ, คริ 15% (150%) | สกิล: ทุก 6.5วิ ฟันพระจันทร์เสี้ยว 140% ATK")
_reg_minion("m_084", "84. จอมเวทน้ำแข็งนิรันดร์", "Uncommon", 1750, 128, 1.2, 2.30, 5.4, 0, 12.0,
            tribes=["ice"],
            effects=[
                {"type": "armor_shred", "tribes": ["ice"], "chance": 0.24, "cd": 5.0, "dur": 3.5, "val": 0.25},
                {"type": "immune_slow", "chance": 0.35, "cd": 8.0, "dur": 4.0},
            ],
            skill={"type": "pierce_shot", "cd": 7.5, "mult": 1.40},
            color=(145, 225, 255), weapon="staff", model_tag="mage",
            desc="Uncommon | เก่ง Ice: ลดเกราะ 25% 3.5วิ, กัน Slow 4วิ | สกิล: ทุก 7.5วิ หอกน้ำแข็งทะลุ 140% ATK")
_reg_minion("m_085", "85. มือปืนกระสุนเจาะเกราะ", "Uncommon", 1740, 145, 1.15, 2.65, 5.6, 0, 12.0,
            tribes=["metal"],
            effects=[
                {"type": "armor_shred", "tribes": ["metal"], "chance": 0.25, "cd": 5.0, "dur": 3.5, "val": 0.25},
                {"type": "immune_weaken", "chance": 0.30, "cd": 8.0, "dur": 4.0},
            ],
            skill={"type": "pierce_shot", "cd": 7.0, "mult": 1.50},
            color=(150, 125, 95), weapon="gun", model_tag="cowboy",
            desc="Uncommon | เก่ง Metal: ลดเกราะ 25% 3.5วิ, กันลดดาเมจ 4วิ | สกิล: ทุก 7วิ กระสุนเจาะเกราะ 150% ATK")
_reg_minion("m_086", "86. นักรบขวานยักษ์ทลายหิน", "Uncommon", 2180, 150, 1.3, 2.15, 2.3, 50, 12.0,
            tribes=["relic"],
            effects=[
                {"type": "knockup", "tribes": ["relic"], "chance": 0.18, "cd": 6.0, "dur": 1.2},
                {"type": "low_hp_atk", "chance": 0.35, "hp_pct": 0.45, "cd": 10.0, "dur": 3.5, "val": 0.30},
            ],
            skill={"type": "jump_smash", "cd": 7.0, "mult": 1.50},
            color=(175, 130, 95), weapon="axe", model_tag="berserker",
            desc="Uncommon | เก่ง Relic: ยกลอย 1.2วิ, HP<45% ATK+30% | สกิล: ทุก 7วิ เหวี่ยงขวานงัดขึ้น 150% ATK")
_reg_minion("m_087", "87. นักพรตต้านทานคำสาป", "Uncommon", 1920, 125, 1.1, 2.55, 2.2, 40, 12.0,
            tribes=["demon"],
            effects=[
                {"type": "silence", "tribes": ["demon"], "chance": 0.22, "cd": 6.0, "dur": 2.5},
                {"type": "immune_shred", "chance": 0.35, "cd": 8.0, "dur": 4.0},
            ],
            skill={"type": "aoe_slam", "cd": 6.5, "mult": 1.35, "aoe": 2.0, "kb": 60.0},
            color=(165, 125, 85), weapon="pole", model_tag="monk",
            desc="Uncommon | เก่ง Demon: ใบ้ 2.5วิ, กันลดเกราะ 4วิ | สกิล: ทุก 6.5วิ กระแทกพลองขับไล่ 135% ATK")
_reg_minion("m_088", "88. พลธนูตรึงมิติ", "Uncommon", 1710, 135, 1.15, 2.50, 5.8, 0, 12.0,
            tribes=["star"],
            effects=[
                {"type": "warp", "tribes": ["star"], "chance": 0.16, "cd": 7.0, "dist": 100.0},
                {"type": "immune_warp", "chance": 0.35, "cd": 8.0, "dur": 4.0},
            ],
            skill={"type": "pierce_shot", "cd": 7.0, "mult": 1.40},
            color=(145, 115, 225), weapon="bow", model_tag="archer",
            desc="Uncommon | เก่ง Star: วาร์ปถอย 2.5 หน่วย, กันวาร์ป 4วิ | สกิล: ทุก 7วิ ยิงศรพลังมิติ 140% ATK")
_reg_minion("m_089", "89. ทหารเกราะสะท้อนแสง", "Uncommon", 2250, 120, 1.25, 2.05, 2.2, 40, 12.0,
            tribes=["god"],
            effects=[
                {"type": "strong_against", "tribes": ["god"], "chance": 0.24, "cd": 7.0, "dur": 3.5, "val": 0.35},
                {"type": "immune_crit", "chance": 0.35, "cd": 8.0, "dur": 4.0},
            ],
            skill={"type": "shield_bash", "cd": 7.5, "mult": 1.30, "kb": 60.0},
            color=(235, 240, 250), weapon="shield", model_tag="knight",
            desc="Uncommon | เก่ง God: ตีแรง+อึด 35% 3.5วิ, กันคริ 4วิ | สกิล: ทุก 7.5วิ สะท้อนแสงโล่ 130% ATK")
_reg_minion("m_090", "90. นักรบคลื่นดาบไร้สี", "Uncommon", 1980, 135, 1.1, 2.65, 2.6, 60, 12.0,
            effects=[
                {"type": "wave", "chance": 0.30, "cd": 3.0},
                {"type": "crit", "chance": 0.15, "mult": 1.55},
            ],
            skill={"type": "wave_slash", "cd": 6.0, "mult": 1.45},
            color=(175, 180, 190), weapon="katana", model_tag="samurai",
            desc="Uncommon | ติดตัว: คลื่นดาบ 30%, คริ 15% (155%) | สกิล: ทุก 6วิ ตวัดคลื่นลมใหญ่ 145% ATK")
# ================= minion_system.py (ส่วนที่ 7 / 25) =================
# ---------------- ชุดที่ 5 (ต่อ) & ชุดที่ 6: ลูกสมุนลำดับที่ 91 – 105 (Uncommon - Rare) ----------------
_reg_minion("m_091", "91. อัศวินเกราะเหล็กป้อมปราการ", "Uncommon", 2450, 120, 1.35, 1.80, 2.1, 40, 12.0,
            effects=[
                {"type": "armor_regen", "chance": 0.45, "interval": 6.0, "dur": 2.5, "val": 65.0},
                {"type": "armor_burst", "chance": 0.22, "cd": 7.0, "dur": 2.5, "val": 110.0},
            ],
            skill={"type": "aoe_slam", "cd": 7.5, "mult": 1.25, "aoe": 2.0},
            color=(165, 175, 190), weapon="shield", model_tag="heavy",
            desc="Uncommon | ติดตัว: ฟื้นเกราะ 65 ทุก 6วิ, ถูกตีเกราะ+110 | สกิล: ทุก 7.5วิ กระแทกโล่ 125% ATK")
_reg_minion("m_092", "92. นักสู้ผู้ไม่ยอมจำนน", "Uncommon", 2050, 140, 0.95, 2.85, 2.1, 35, 12.0,
            effects=[
                {"type": "survive", "chance": 0.35, "cd": 16.0, "dur": 1.5},
                {"type": "low_hp_atk", "chance": 0.40, "hp_pct": 0.45, "cd": 10.0, "dur": 3.5, "val": 0.35},
            ],
            skill={"type": "multi_thrust", "cd": 6.0, "mult": 1.50},
            color=(225, 135, 85), weapon="fist", model_tag="brawler",
            desc="Uncommon | ติดตัว: รอดตาย 1 HP (35%), HP<45% ATK+35% | สกิล: ทุก 6วิ หมัดรัว 3 จังหวะ 150% ATK")
_reg_minion("m_093", "93. จอมเวทคลื่นพลังทำลาย", "Uncommon", 1730, 138, 1.25, 2.30, 5.0, 0, 12.0,
            effects=[
                {"type": "wave", "chance": 0.28, "cd": 3.5},
                {"type": "armor_burst", "chance": 0.20, "cd": 8.0, "dur": 2.5, "val": 95.0},
            ],
            skill={"type": "aoe_slam", "cd": 7.0, "mult": 1.40, "aoe": 2.2, "kb": 70.0},
            color=(80, 175, 240), weapon="staff", model_tag="mage",
            desc="Uncommon | ติดตัว: คลื่นเวท 28%, ถูกตีเกราะ+95 | สกิล: ทุก 7วิ ระเบิดคลื่นรอบไม้เท้า 140% ATK")
_reg_minion("m_094", "94. พลซุ่มยิงไร้สังกัด", "Uncommon", 1680, 155, 1.4, 2.35, 6.2, 0, 12.0,
            effects=[
                {"type": "crit", "chance": 0.18, "mult": 1.65},
                {"type": "low_hp_atk", "chance": 0.35, "hp_pct": 0.40, "cd": 10.0, "dur": 3.5, "val": 0.30},
            ],
            skill={"type": "pierce_shot", "cd": 7.5, "mult": 1.55},
            color=(115, 145, 115), weapon="sniper", model_tag="sniper",
            desc="Uncommon | ระยะไกล 6.2 | ติดตัว: คริ 18% (165%), HP<40% ATK+30% | สกิล: ทุก 7.5วิ ยิงจุดตาย 155% ATK")
_reg_minion("m_095", "95. นักรบดาบคู่พายุหมุน", "Uncommon", 1950, 125, 0.85, 3.15, 2.2, 55, 12.0,
            effects=[
                {"type": "wave", "chance": 0.25, "cd": 3.5},
                {"type": "survive", "chance": 0.30, "cd": 16.0, "dur": 1.5},
            ],
            skill={"type": "whirlwind", "cd": 6.0, "mult": 1.40},
            color=(105, 215, 145), weapon="dual_sword", model_tag="warrior",
            desc="Uncommon | ติดตัว: คลื่นดาบ 25%, รอดตาย 1 HP (30%) | สกิล: ทุก 6วิ หมุนตัวเป็นพายุ 140% ATK")
_reg_minion("m_096", "96. พลธนูยิงคู่ฝึกหัด", "Uncommon", 1720, 110, 1.25, 2.55, 5.7, 0, 12.0,
            tribes=["white", "zombie"], proj=2,
            effects=[{"type": "massive_dmg", "tribes": ["white", "zombie"], "chance": 0.22, "cd": 5.0, "dur": 2.5,
                      "mult": 2.0}],
            skill={"type": "spread_shot", "cd": 7.0, "mult": 1.30},
            color=(95, 175, 105), weapon="bow", model_tag="archer",
            desc="Uncommon | ยิง 2 นัด | เก่ง White,Zombie: ตีแรง x2 2.5วิ | สกิล: ทุก 7วิ ยิง 3 ดอกรูปพัด 130% ATK")
_reg_minion("m_097", "97. อัศวินค้อนทุบแผ่นดิน", "Uncommon", 2320, 145, 1.35, 1.95, 2.3, 45, 12.0,
            tribes=["red", "relic"],
            effects=[{"type": "knockup", "tribes": ["red", "relic"], "chance": 0.18, "cd": 6.0, "dur": 1.2}],
            skill={"type": "aoe_slam", "cd": 7.5, "mult": 1.45, "aoe": 2.2},
            color=(185, 145, 85), weapon="hammer", model_tag="knight",
            desc="Uncommon | เก่ง Red,Relic: โอกาส 18% ยกลอย 1.2วิ | สกิล: ทุก 7.5วิ ทุบค้อนแผ่นดินแยก 145% ATK")
_reg_minion("m_098", "98. นักเวทหมอกพิษสังหาร", "Uncommon", 1690, 125, 1.2, 2.35, 4.9, 0, 12.0,
            tribes=["gold", "water"],
            effects=[
                {"type": "poison", "tribes": ["gold", "water"], "chance": 0.25, "cd": 5.0, "dur": 3.5, "dps": 45.0}],
            skill={"type": "aoe_poison", "cd": 7.0, "mult": 1.35, "aoe": 2.0},
            color=(155, 85, 185), weapon="staff", model_tag="plague_priest",
            desc="Uncommon | เก่ง Gold,Water: ติดพิษ 45/วิ 3.5วิ | สกิล: ทุก 7วิ ปล่อยควันพิษ 135% ATK")
_reg_minion("m_099", "99. มือสังหารใบมีดเงียบ", "Uncommon", 1750, 138, 0.9, 3.35, 2.1, 30, 12.0,
            tribes=["king", "aku"],
            effects=[{"type": "silence", "tribes": ["king", "aku"], "chance": 0.20, "cd": 7.0, "dur": 2.0}],
            skill={"type": "dash_slash", "cd": 6.5, "mult": 1.45},
            color=(65, 65, 80), weapon="dual_dagger", model_tag="ninja",
            desc="Uncommon | เก่ง King,Aku: โอกาส 20% ใบ้ 2วิ | สกิล: ทุก 6.5วิ พุ่งแทงจุดตายจากเงา 145% ATK")
_reg_minion("m_100", "100. องครักษ์เกราะทองคำ", "Uncommon", 2420, 130, 1.25, 2.10, 2.3, 45, 13.0,
            tribes=["aku"],
            effects=[
                {"type": "resist_tribe", "tribes": ["aku"], "chance": 0.25, "cd": 8.0, "dur": 3.5, "val": 0.50},
                {"type": "immune_weaken", "chance": 0.30, "cd": 8.0, "dur": 4.0},
            ],
            skill={"type": "shield_bash", "cd": 7.5, "mult": 1.40, "kb": 80.0},
            color=(250, 210, 75), weapon="shield", model_tag="paladin",
            desc="Uncommon | เก่ง Aku: อึด 50% 3.5วิ, กันลดดาเมจ 4วิ | สกิล: ทุก 7.5วิ โล่ทองปล่อยคลื่นแสง 140% ATK")
_reg_minion("m_101", "101. อัศวินดาบเพลิงชำระ", "Rare", 3450, 225, 1.15, 2.45, 2.4, 50, 14.0,
            tribes=["white", "red"],
            effects=[{"type": "massive_dmg", "tribes": ["white", "red"], "chance": 0.25, "cd": 5.0, "dur": 3.0,
                      "mult": 2.0}],
            skill={"type": "whirlwind", "cd": 6.5, "mult": 1.55},
            color=(235, 105, 55), weapon="sword", model_tag="knight",
            desc="Rare | เก่ง White,Red: โอกาส 25% ตีแรง x2 นาน 3วิ | สกิล: ทุก 6.5วิ ฟันดาบเพลิงวงกว้าง 155% ATK")
_reg_minion("m_102", "102. จอมเวทหอกน้ำแข็ง", "Rare", 2950, 215, 1.2, 2.35, 5.6, 0, 14.0,
            tribes=["black", "gold"], proj=2,
            effects=[{"type": "slow", "tribes": ["black", "gold"], "chance": 0.28, "cd": 5.0, "dur": 3.5, "val": 0.40}],
            skill={"type": "aoe_circle", "cd": 7.0, "mult": 1.50, "aoe": 2.4},
            color=(95, 195, 250), weapon="staff", model_tag="mage",
            desc="Rare | ยิง 2 นัด | เก่ง Black,Gold: Slow 40% 3.5วิ | สกิล: ทุก 7วิ พายุลูกเห็บถล่ม 150% ATK")
_reg_minion("m_103", "103. พลหอกทะลวงเกราะหนัก", "Rare", 3600, 235, 1.25, 2.25, 3.1, 20, 15.0,
            tribes=["gold", "metal"],
            effects=[{"type": "armor_shred", "tribes": ["gold", "metal"], "chance": 0.26, "cd": 5.0, "dur": 4.0,
                      "val": 0.30}],
            skill={"type": "dash_slash", "cd": 7.0, "mult": 1.60},
            color=(145, 155, 175), weapon="halberd", model_tag="spearman",
            desc="Rare | เก่ง Gold,Metal: ลดเกราะ 30% นาน 4วิ | สกิล: ทุก 7วิ ควงง้าวแทงทะลวง 160% ATK")
_reg_minion("m_104", "104. มือปืนพลังงานพลาสมา", "Rare", 3050, 240, 1.2, 2.55, 5.8, 0, 15.0,
            tribes=["alien", "ai"],
            effects=[{"type": "strong_against", "tribes": ["alien", "ai"], "chance": 0.25, "cd": 7.0, "dur": 3.5,
                      "val": 0.35}],
            skill={"type": "pierce_shot", "cd": 7.5, "mult": 1.65},
            color=(65, 225, 255), weapon="gun", model_tag="cyber",
            desc="Rare | เก่ง Alien,AI: ตีแรง+อึด 35% 3.5วิ | สกิล: ทุก 7.5วิ ชาร์จลำแสงพลาสมา 165% ATK")
_reg_minion("m_105", "105. นักบวชผนึกสายฟ้า", "Rare", 3100, 220, 1.25, 2.30, 4.9, 0, 14.0,
            tribes=["thunder", "god"],
            effects=[{"type": "silence", "tribes": ["thunder", "god"], "chance": 0.24, "cd": 6.0, "dur": 3.0}],
            skill={"type": "aoe_circle", "cd": 7.0, "mult": 1.50, "aoe": 2.2},
            color=(245, 220, 105), weapon="staff", model_tag="priest",
            desc="Rare | เก่ง Thunder,God: โอกาส 24% ใบ้ 3วิ | สกิล: ทุก 7วิ วงแหวนยันต์รัดศัตรู 150% ATK")
# ================= minion_system.py (ส่วนที่ 8 / 25) =================
# ---------------- ชุดที่ 6 (ต่อ): ลูกสมุนลำดับที่ 106 – 120 (Rare) ----------------
_reg_minion("m_106", "106. นักรบค้อนทุบปฐพี", "Rare", 3850, 250, 1.35, 2.00, 2.4, 50, 15.0,
            tribes=["bone", "relic"],
            effects=[{"type": "knockup", "tribes": ["bone", "relic"], "chance": 0.20, "cd": 6.0, "dur": 1.3}],
            skill={"type": "aoe_slam", "cd": 7.5, "mult": 1.60, "aoe": 2.5},
            color=(165, 145, 125), weapon="hammer", model_tag="berserker",
            desc="Rare | เก่ง Bone,Relic: โอกาส 20% ยกลอย 1.3วิ | สกิล: ทุก 7.5วิ ทุบค้อนแผ่นดินไหว 160% ATK")
_reg_minion("m_107", "107. มือสังหารเขี้ยวพิษ", "Rare", 3000, 230, 0.9, 3.45, 2.1, 35, 14.0,
            tribes=["demon", "water"],
            effects=[
                {"type": "poison", "tribes": ["demon", "water"], "chance": 0.28, "cd": 5.0, "dur": 4.0, "dps": 75.0}],
            skill={"type": "dash_slash", "cd": 6.0, "mult": 1.55},
            color=(65, 195, 115), weapon="dual_dagger", model_tag="ninja",
            desc="Rare | เก่ง Demon,Water: ติดพิษ 75/วิ นาน 4วิ | สกิล: ทุก 6วิ พุ่งวาร์ปฟันไขว้ 155% ATK")
_reg_minion("m_108", "108. อัศวินโล่ปราการเหล็ก", "Rare", 4200, 200, 1.4, 1.80, 2.2, 45, 16.0,
            tribes=["star", "ice"],
            effects=[{"type": "resist_tribe", "tribes": ["star", "ice"], "chance": 0.28, "cd": 8.0, "dur": 4.0,
                      "val": 0.50}],
            skill={"type": "shield_bash", "cd": 7.5, "mult": 1.40, "kb": 80.0},
            color=(185, 200, 225), weapon="shield", model_tag="paladin",
            desc="Rare | เก่ง Star,Ice: อึด 50% 4วิ | สกิล: ทุก 7.5วิ กระแทกโล่ผลักถอยหลัง 2 หน่วย")
_reg_minion("m_109", "109. พลธนูเพลิงพิฆาตศพ", "Rare", 2980, 225, 1.15, 2.65, 5.9, 0, 14.0,
            tribes=["zombie", "venom"], proj=2,
            effects=[{"type": "stun", "tribes": ["zombie", "venom"], "chance": 0.20, "cd": 6.0, "dur": 1.5}],
            skill={"type": "aoe_bomb", "cd": 6.5, "mult": 1.55, "aoe": 2.2},
            color=(220, 75, 65), weapon="bow", model_tag="hunter",
            desc="Rare | ยิง 2 นัด | เก่ง Zombie,Venom: Stun 1.5วิ | สกิล: ทุก 6.5วิ ลูกธนูระเบิดแสง 155% ATK")
_reg_minion("m_110", "110. จอมเวทคลื่นแรงผลัก", "Rare", 3020, 220, 1.2, 2.40, 4.8, 0, 15.0,
            tribes=["king", "aku"],
            effects=[{"type": "knockback", "tribes": ["king", "aku"], "chance": 0.22, "cd": 5.5, "kb": 80.0}],
            skill={"type": "aoe_slam", "cd": 7.0, "mult": 1.50, "aoe": 2.4, "kb": 80.0},
            color=(215, 225, 240), weapon="staff", model_tag="mage",
            desc="Rare | เก่ง King,Aku: โอกาส 22% ผลักถอย 2 หน่วย | สกิล: ทุก 7วิ ระเบิดคลื่นอากาศ 150% ATK")
_reg_minion("m_111", "111. ซามูไรคลื่นดาบไร้พ่าย", "Rare", 3400, 240, 1.05, 2.85, 2.7, 65, 15.0,
            effects=[
                {"type": "wave", "chance": 0.30, "cd": 3.0},
                {"type": "crit", "chance": 0.20, "mult": 1.70},
            ],
            skill={"type": "wave_slash", "cd": 6.0, "mult": 1.65},
            color=(215, 55, 65), weapon="katana", model_tag="samurai",
            desc="Rare | ติดตัว: คลื่นดาบ 30%, คริ 20% (170%) | สกิล: ทุก 6วิ ฟันคลื่นกากบาท 165% ATK")
_reg_minion("m_112", "112. นักรบคลั่งผู้ไม่รู้จักตาย", "Rare", 3750, 255, 1.1, 2.75, 2.3, 50, 15.0,
            effects=[
                {"type": "survive", "chance": 0.35, "cd": 15.0, "dur": 1.5},
                {"type": "low_hp_atk", "chance": 0.40, "hp_pct": 0.50, "cd": 10.0, "dur": 4.0, "val": 0.40},
            ],
            skill={"type": "jump_smash", "cd": 6.5, "mult": 1.70},
            color=(175, 105, 75), weapon="dual_axe", model_tag="berserker",
            desc="Rare | ติดตัว: รอดตาย 1 HP (35%), HP<50% ATK+40% | สกิล: ทุก 6.5วิ กระโดดฟาดขวานคู่ 170% ATK")
_reg_minion("m_113", "113. อัศวินป้อมปราการทองคำ", "Rare", 4350, 210, 1.35, 1.85, 2.2, 45, 16.0,
            effects=[
                {"type": "armor_regen", "chance": 0.45, "interval": 6.0, "dur": 3.0, "val": 120.0},
                {"type": "armor_burst", "chance": 0.25, "cd": 7.0, "dur": 3.0, "val": 180.0},
            ],
            skill={"type": "aoe_slam", "cd": 7.5, "mult": 1.45, "aoe": 2.4},
            color=(250, 205, 65), weapon="shield", model_tag="paladin",
            desc="Rare | ติดตัว: ฟื้นเกราะ 120 ทุก 6วิ, ถูกตีเกราะ+180 | สกิล: ทุก 7.5วิ ปักโล่สร้างเกราะ 145% ATK")
_reg_minion("m_114", "114. พลซุ่มยิงมรณะไร้เงา", "Rare", 2900, 265, 1.45, 2.50, 6.3, 0, 15.0,
            effects=[
                {"type": "crit", "chance": 0.22, "mult": 1.80},
                {"type": "wave", "chance": 0.25, "cd": 4.0},
            ],
            skill={"type": "pierce_shot", "cd": 7.5, "mult": 1.75},
            color=(85, 95, 110), weapon="sniper", model_tag="sniper",
            desc="Rare | ระยะไกล 6.3 | ติดตัว: คริ 22% (180%), กระสุนทะลุ 25% | สกิล: ทุก 7.5วิ เล็งยิงจุดตาย 175% ATK")
_reg_minion("m_115", "115. นักสู้หมัดมังกรเหล็ก", "Rare", 3550, 220, 0.85, 3.15, 2.1, 40, 15.0,
            effects=[
                {"type": "armor_burst", "chance": 0.22, "cd": 7.0, "dur": 2.5, "val": 150.0},
                {"type": "survive", "chance": 0.30, "cd": 16.0, "dur": 1.5},
            ],
            skill={"type": "multi_thrust", "cd": 6.0, "mult": 1.65},
            color=(95, 95, 105), weapon="fist", model_tag="monk",
            desc="Rare | ติดตัว: ถูกตีเกราะ+150, รอดตาย 1 HP (30%) | สกิล: ทุก 6วิ หมัดมังกรรัว 4 ครั้ง 165% ATK")
_reg_minion("m_116", "116. อัศวินดาบเงินพิฆาต", "Rare", 3500, 230, 1.1, 2.55, 2.4, 50, 14.0,
            tribes=["bone", "zombie"],
            effects=[{"type": "strong_against", "tribes": ["bone", "zombie"], "chance": 0.25, "cd": 7.0, "dur": 3.5,
                      "val": 0.35}],
            skill={"type": "wave_slash", "cd": 6.5, "mult": 1.55},
            color=(215, 225, 240), weapon="sword", model_tag="paladin",
            desc="Rare | เก่ง Bone,Zombie: ตีแรง+อึด 35% 3.5วิ | สกิล: ทุก 6.5วิ กระโดดฟันคลื่นแสง 155% ATK")
_reg_minion("m_117", "117. นักเวทพายุสายฟ้า", "Rare", 2980, 225, 1.15, 2.45, 5.5, 0, 14.0,
            tribes=["water", "metal"], proj=2,
            effects=[{"type": "stun", "tribes": ["water", "metal"], "chance": 0.20, "cd": 6.0, "dur": 1.5}],
            skill={"type": "aoe_circle", "cd": 7.0, "mult": 1.55, "aoe": 2.3},
            color=(245, 215, 70), weapon="staff", model_tag="mage",
            desc="Rare | ยิง 2 นัด | เก่ง Water,Metal: Stun 1.5วิ | สกิล: ทุก 7วิ สายฟ้าผ่ากลางกลุ่ม 155% ATK")
_reg_minion("m_118", "118. มือปราบอสูรธนูเพลิง", "Rare", 3020, 230, 1.15, 2.65, 5.8, 0, 15.0,
            tribes=["demon", "aku"], proj=2,
            effects=[{"type": "massive_dmg", "tribes": ["demon", "aku"], "chance": 0.24, "cd": 5.0, "dur": 3.0,
                      "mult": 2.0}],
            skill={"type": "pierce_shot", "cd": 7.0, "mult": 1.60},
            color=(205, 55, 65), weapon="bow", model_tag="hunter",
            desc="Rare | ยิง 2 นัด | เก่ง Demon,Aku: ตีแรง x2 นาน 3วิ | สกิล: ทุก 7วิ ลูกธนูเพลิงทะลุ 160% ATK")
_reg_minion("m_119", "119. นักพรตผนึกวิญญาณ", "Rare", 3350, 215, 1.1, 2.60, 2.3, 45, 14.0,
            tribes=["venom", "star"],
            effects=[{"type": "silence", "tribes": ["venom", "star"], "chance": 0.24, "cd": 6.0, "dur": 3.0}],
            skill={"type": "whirlwind", "cd": 6.5, "mult": 1.50},
            color=(230, 225, 200), weapon="pole", model_tag="monk",
            desc="Rare | เก่ง Venom,Star: โอกาส 24% ใบ้ 3วิ | สกิล: ทุก 6.5วิ ควงพลองปล่อยยันต์ผนึก 150% ATK")
_reg_minion("m_120", "120. ทหารช่างปืนกรดกัดกร่อน", "Rare", 3250, 220, 1.15, 2.30, 4.2, 0, 14.0,
            tribes=["alien", "relic"],
            effects=[{"type": "armor_shred", "tribes": ["alien", "relic"], "chance": 0.26, "cd": 5.0, "dur": 4.0,
                      "val": 0.30}],
            skill={"type": "aoe_poison", "cd": 7.0, "mult": 1.55, "aoe": 2.2},
            color=(155, 235, 75), weapon="gun", model_tag="sapper",
            desc="Rare | ระยะกลาง 4.2 | เก่ง Alien,Relic: ลดเกราะ 30% 4วิ | สกิล: ทุก 7วิ ยิงกรดระเบิด 155% ATK")
# ================= minion_system.py (ส่วนที่ 9 / 25) =================
# ---------------- ชุดที่ 6 (ต่อ) & ชุดที่ 7: ลูกสมุนลำดับที่ 121 – 135 (Rare) ----------------
_reg_minion("m_121", "121. นักรบขวานพายุหมุน", "Rare", 3550, 235, 1.15, 2.50, 2.4, 60, 14.0,
            tribes=["white", "black"],
            effects=[{"type": "knockback", "tribes": ["white", "black"], "chance": 0.24, "cd": 5.0, "kb": 80.0}],
            skill={"type": "whirlwind", "cd": 6.5, "mult": 1.55},
            color=(95, 215, 155), weapon="axe", model_tag="warrior",
            desc="Rare | เก่ง White,Black: ผลักถอย 2 หน่วย | สกิล: ทุก 6.5วิ หมุนตัวควงขวานพายุ 155% ATK")
_reg_minion("m_122", "122. อัศวินเกราะต้านทานเวท", "Rare", 4100, 205, 1.35, 1.85, 2.2, 45, 16.0,
            tribes=["god", "king"],
            effects=[{"type": "resist_tribe", "tribes": ["god", "king"], "chance": 0.26, "cd": 8.0, "dur": 4.0,
                      "val": 0.50}],
            skill={"type": "shield_bash", "cd": 7.5, "mult": 1.45, "kb": 70.0},
            color=(195, 210, 235), weapon="shield", model_tag="paladin",
            desc="Rare | เก่ง God,King: อึด 50% 4วิ | สกิล: ทุก 7.5วิ กางโล่สะท้อนเวท 145% ATK")
_reg_minion("m_123", "123. จอมเวทคำสาปแช่แข็ง", "Rare", 2960, 220, 1.2, 2.35, 5.4, 0, 14.0,
            tribes=["red", "ice"],
            effects=[{"type": "slow", "tribes": ["red", "ice"], "chance": 0.28, "cd": 5.0, "dur": 3.5, "val": 0.40}],
            skill={"type": "aoe_circle", "cd": 7.0, "mult": 1.50, "aoe": 2.3},
            color=(155, 230, 255), weapon="staff", model_tag="mage",
            desc="Rare | เก่ง Red,Ice: Slow 40% นาน 3.5วิ | สกิล: ทุก 7วิ แช่แข็งพื้นที่ใต้เท้า 150% ATK")
_reg_minion("m_124", "124. มือสังหารมีดอาบพิษร้าย", "Rare", 3040, 228, 0.9, 3.40, 2.1, 35, 14.0,
            tribes=["ai", "metal"],
            effects=[{"type": "poison", "tribes": ["ai", "metal"], "chance": 0.26, "cd": 5.0, "dur": 4.0, "dps": 75.0}],
            skill={"type": "dash_slash", "cd": 6.0, "mult": 1.55},
            color=(85, 215, 125), weapon="dual_dagger", model_tag="assassin",
            desc="Rare | เก่ง AI,Metal: ติดพิษ 75/วิ นาน 4วิ | สกิล: ทุก 6วิ พุ่งแทงจุดอ่อน 155% ATK")
_reg_minion("m_125", "125. องครักษ์ค้อนพิพากษา", "Rare", 3700, 245, 1.3, 2.10, 2.3, 45, 15.0,
            tribes=["aku", "demon"],
            effects=[{"type": "stun", "tribes": ["aku", "demon"], "chance": 0.20, "cd": 6.0, "dur": 1.5}],
            skill={"type": "aoe_slam", "cd": 7.5, "mult": 1.60, "aoe": 2.3},
            color=(245, 200, 75), weapon="hammer", model_tag="paladin",
            desc="Rare | เก่ง Aku,Demon: Stun 1.5วิ | สกิล: ทุก 7.5วิ ทุบค้อนแสงศักดิ์สิทธิ์ 160% ATK")
_reg_minion("m_126", "126. อัศวินมังกรเงิน", "Rare", 3800, 245, 1.15, 2.50, 2.5, 55, 16.0,
            tribes=["red", "demon"],
            effects=[
                {"type": "massive_dmg", "tribes": ["red", "demon"], "chance": 0.24, "cd": 5.0, "dur": 3.0, "mult": 2.0},
                {"type": "immune_shred", "chance": 0.35, "cd": 8.0, "dur": 4.0},
                {"type": "immune_poison", "chance": 0.35, "cd": 8.0, "dur": 4.0},
            ],
            skill={"type": "wave_slash", "cd": 6.5, "mult": 1.65},
            color=(215, 225, 240), weapon="sword", model_tag="dragon_knight",
            desc="Rare | เก่ง Red,Demon: ตีแรง x2 3วิ, กันลดเกราะ+พิษ 4วิ | สกิล: ทุก 6.5วิ คลื่นมังกรเงิน 165% ATK")
_reg_minion("m_127", "127. จอมเวทผู้พิทักษ์กาลเวลา", "Rare", 3150, 230, 1.2, 2.40, 5.6, 0, 16.0,
            tribes=["star", "ai"], proj=2,
            effects=[
                {"type": "slow", "tribes": ["star", "ai"], "chance": 0.26, "cd": 5.0, "dur": 3.5, "val": 0.40},
                {"type": "warp", "tribes": ["star", "ai"], "chance": 0.18, "cd": 7.0, "dist": 100.0},
                {"type": "immune_warp", "chance": 0.35, "cd": 8.0, "dur": 4.0},
            ],
            skill={"type": "aoe_circle", "cd": 7.5, "mult": 1.60, "aoe": 2.4},
            color=(175, 125, 235), weapon="staff", model_tag="chrono_mage",
            desc="Rare | ยิง 2 นัด | เก่ง Star,AI: Slow 40%, วาร์ปถอย 2.5, กันวาร์ป | สกิล: ทุก 7.5วิ บิดเบือนเวลา 160% ATK")
_reg_minion("m_128", "128. ขุนพลโล่เหล็กทมิฬ", "Rare", 4450, 215, 1.35, 1.85, 2.2, 45, 16.0,
            tribes=["thunder", "aku"],
            effects=[
                {"type": "resist_tribe", "tribes": ["thunder", "aku"], "chance": 0.28, "cd": 8.0, "dur": 4.0,
                 "val": 0.50},
                {"type": "immune_stun", "chance": 0.35, "cd": 8.0, "dur": 4.0},
                {"type": "armor_regen", "chance": 0.40, "interval": 6.0, "dur": 3.0, "val": 110.0},
            ],
            skill={"type": "shield_bash", "cd": 7.5, "mult": 1.50, "kb": 80.0},
            color=(75, 80, 95), weapon="shield", model_tag="general",
            desc="Rare | เก่ง Thunder,Aku: อึด 50%, กัน Stun, ฟื้นเกราะ 110 | สกิล: ทุก 7.5วิ กระแทกโล่ยักษ์ 150% ATK")
_reg_minion("m_129", "129. พลซุ่มยิงกระสุนเวทมนตร์", "Rare", 3080, 255, 1.35, 2.55, 6.1, 0, 16.0,
            tribes=["metal", "gold"],
            effects=[
                {"type": "armor_shred", "tribes": ["metal", "gold"], "chance": 0.26, "cd": 5.0, "dur": 4.0,
                 "val": 0.30},
                {"type": "crit", "chance": 0.20, "mult": 1.75},
                {"type": "immune_weaken", "chance": 0.35, "cd": 8.0, "dur": 4.0},
            ],
            skill={"type": "pierce_shot", "cd": 7.0, "mult": 1.70},
            color=(95, 145, 225), weapon="sniper", model_tag="sniper",
            desc="Rare | ระยะไกล 6.1 | เก่ง Metal,Gold: ลดเกราะ 30%, คริ 20% (175%), กันลดดาเมจ | สกิล: กระสุนเจาะเกราะ 170%")
_reg_minion("m_130", "130. มือสังหารเงาจันทร์เสี้ยว", "Rare", 3120, 240, 0.85, 3.55, 2.2, 40, 16.0,
            tribes=["god", "king"],
            effects=[
                {"type": "silence", "tribes": ["god", "king"], "chance": 0.24, "cd": 6.0, "dur": 3.0},
                {"type": "crit", "chance": 0.22, "mult": 1.70},
                {"type": "survive", "chance": 0.30, "cd": 16.0, "dur": 1.5},
            ],
            skill={"type": "dash_slash", "cd": 6.0, "mult": 1.65},
            color=(115, 75, 165), weapon="dual_sword", model_tag="ninja",
            desc="Rare | เก่ง God,King: ใบ้ 3วิ, คริ 22% (170%), รอดตาย 1 HP | สกิล: ทุก 6วิ วาร์ปฟันจันทร์เสี้ยว 165% ATK")
_reg_minion("m_131", "131. นักรบศักดิ์สิทธิ์ผู้พิชิต", "Rare", 3750, 240, 1.15, 2.45, 2.4, 50, 16.0,
            tribes=["white", "black", "red", "gold"],
            effects=[
                {"type": "strong_against", "tribes": ["white", "black", "red", "gold"], "chance": 0.24, "cd": 7.0,
                 "dur": 3.5, "val": 0.35},
                {"type": "immune_slow", "chance": 0.35, "cd": 8.0, "dur": 4.0},
            ],
            skill={"type": "wave_slash", "cd": 6.5, "mult": 1.60},
            color=(225, 235, 250), weapon="sword", model_tag="paladin",
            desc="Rare | เก่ง 4 สี (White,Black,Red,Gold): ตีแรง+อึด 35%, กัน Slow | สกิล: คลื่นแสงกากบาท 160% ATK")
_reg_minion("m_132", "132. จอมเวทแห่งธาตุทั้งสี่", "Rare", 3100, 235, 1.2, 2.35, 5.7, 0, 16.0,
            tribes=["water", "ice", "thunder", "alien"], proj=2,
            effects=[
                {"type": "massive_dmg", "tribes": ["water", "ice", "thunder", "alien"], "chance": 0.22, "cd": 5.0,
                 "dur": 3.0, "mult": 2.0},
                {"type": "wave", "chance": 0.25, "cd": 4.0},
            ],
            skill={"type": "aoe_circle", "cd": 7.0, "mult": 1.60, "aoe": 2.4},
            color=(145, 195, 245), weapon="staff", model_tag="archmage",
            desc="Rare | ยิง 2 นัด | เก่ง Water,Ice,Thunder,Alien: ตีแรง x2, คลื่นธาตุ | สกิล: ระเบิดพลังธาตุ 160% ATK")
_reg_minion("m_133", "133. นักล่าปีศาจและอสูรกาย", "Rare", 3200, 245, 1.1, 2.75, 5.8, 0, 16.0,
            tribes=["bone", "demon", "zombie", "venom"], proj=2,
            effects=[
                {"type": "poison", "tribes": ["bone", "demon", "zombie", "venom"], "chance": 0.25, "cd": 5.0,
                 "dur": 4.0, "dps": 80.0},
                {"type": "immune_poison", "chance": 0.35, "cd": 8.0, "dur": 4.0},
            ],
            skill={"type": "spread_shot", "cd": 6.5, "mult": 1.60},
            color=(85, 95, 110), weapon="crossbow", model_tag="hunter",
            desc="Rare | ยิง 2 นัด | เก่ง Bone,Demon,Zombie,Venom: พิษ 80/วิ 4วิ, กันพิษ | สกิล: ห่าลูกธนูเงิน 160% ATK")
_reg_minion("m_134", "134. ขุนพลค้อนทำลายล้าง", "Rare", 4050, 255, 1.35, 2.05, 2.4, 50, 16.0,
            tribes=["metal", "relic", "ai"],
            effects=[
                {"type": "armor_shred", "tribes": ["metal", "relic", "ai"], "chance": 0.26, "cd": 5.0, "dur": 4.0,
                 "val": 0.30},
                {"type": "stun", "tribes": ["metal", "relic", "ai"], "chance": 0.18, "cd": 6.0, "dur": 1.5},
            ],
            skill={"type": "aoe_slam", "cd": 7.5, "mult": 1.65, "aoe": 2.4},
            color=(185, 135, 85), weapon="hammer", model_tag="general",
            desc="Rare | เก่ง Metal,Relic,AI: ลดเกราะ 30% 4วิ, Stun 1.5วิ | สกิล: ทุก 7.5วิ ทุบค้อนยักษ์ลงพื้น 165% ATK")
_reg_minion("m_135", "135. นักบวชผู้พิทักษ์สวรรค์", "Rare", 3250, 225, 1.2, 2.35, 5.0, 0, 16.0,
            tribes=["god", "star", "king", "aku"],
            effects=[
                {"type": "silence", "tribes": ["god", "star", "king", "aku"], "chance": 0.22, "cd": 6.0, "dur": 3.0},
                {"type": "immune_crit", "chance": 0.35, "cd": 8.0, "dur": 4.0},
            ],
            skill={"type": "aoe_circle", "cd": 7.0, "mult": 1.55, "aoe": 2.3},
            color=(250, 235, 145), weapon="staff", model_tag="high_priest",
            desc="Rare | เก่ง God,Star,King,Aku: ใบ้ 3วิ, กันคริ 4วิ | สกิล: ทุก 7วิ เรียกลำแสงสวรรค์ 155% ATK")
# ================= minion_system.py (ส่วนที่ 10 / 25) =================
# ---------------- ชุดที่ 7 (ต่อ): ลูกสมุนลำดับที่ 136 – 150 (Rare) ----------------
_reg_minion("m_136", "136. พลหอกพายุวายุ", "Rare", 3550, 235, 1.1, 2.75, 3.1, 25, 15.0,
            tribes=["white", "black", "zombie"],
            effects=[
                {"type": "knockback", "tribes": ["white", "black", "zombie"], "chance": 0.24, "cd": 5.0, "kb": 88.0},
                {"type": "low_hp_atk", "chance": 0.35, "hp_pct": 0.45, "cd": 10.0, "dur": 4.0, "val": 0.35},
            ],
            skill={"type": "dash_slash", "cd": 6.5, "mult": 1.60},
            color=(85, 205, 145), weapon="spear", model_tag="lancer",
            desc="Rare | เก่ง White,Black,Zombie: ผลัก 2.2 หน่วย, HP<45% ATK+35% | สกิล: ชาร์จหอกพายุหมุน 160% ATK")
_reg_minion("m_137", "137. จอมเวทอัคคีเผาผลาญ", "Rare", 3050, 245, 1.25, 2.35, 5.6, 0, 15.0,
            tribes=["ice", "bone", "relic"],
            effects=[
                {"type": "massive_dmg", "tribes": ["ice", "bone", "relic"], "chance": 0.24, "cd": 5.0, "dur": 3.0,
                 "mult": 2.0},
                {"type": "wave", "chance": 0.25, "cd": 4.0},
            ],
            skill={"type": "aoe_bomb", "cd": 7.0, "mult": 1.65, "aoe": 2.4},
            color=(235, 85, 45), weapon="staff", model_tag="archmage",
            desc="Rare | เก่ง Ice,Bone,Relic: ตีแรง x2 3วิ, คลื่นเพลิง 25% | สกิล: เรียกลูกอุกกาบาตไฟ 165% ATK")
_reg_minion("m_138", "138. อัศวินเกราะเหล็กกล้าไร้เทียมทาน", "Rare", 4300, 210, 1.35, 1.85, 2.2, 45, 16.0,
            tribes=["red", "demon", "venom"],
            effects=[
                {"type": "resist_tribe", "tribes": ["red", "demon", "venom"], "chance": 0.26, "cd": 8.0, "dur": 4.0,
                 "val": 0.50},
                {"type": "immune_poison", "chance": 0.35, "cd": 8.0, "dur": 4.0},
            ],
            skill={"type": "shield_bash", "cd": 7.5, "mult": 1.45, "kb": 75.0},
            color=(145, 195, 175), weapon="shield", model_tag="paladin",
            desc="Rare | เก่ง Red,Demon,Venom: อึด 50% 4วิ, กันพิษ 4วิ | สกิล: กระแทกโล่สร้างคลื่นป้องกัน 145% ATK")
_reg_minion("m_139", "139. มือปืนล่าค่าหัวอวกาศ", "Rare", 3100, 240, 1.15, 2.70, 5.8, 0, 15.0,
            tribes=["alien", "star", "ai"], proj=2,
            effects=[
                {"type": "strong_against", "tribes": ["alien", "star", "ai"], "chance": 0.24, "cd": 7.0, "dur": 3.5,
                 "val": 0.35},
                {"type": "immune_warp", "chance": 0.35, "cd": 8.0, "dur": 4.0},
            ],
            skill={"type": "pierce_shot", "cd": 7.0, "mult": 1.60},
            color=(85, 165, 240), weapon="dual_gun", model_tag="cyber",
            desc="Rare | ยิง 2 นัด | เก่ง Alien,Star,AI: ตีแรง+อึด 35%, กันวาร์ป | สกิล: กระสุนเลเซอร์ทะลุ 160% ATK")
_reg_minion("m_140", "140. นักรบขวานยักษ์พิฆาตเทพ", "Rare", 3850, 260, 1.35, 2.15, 2.5, 55, 16.0,
            tribes=["god", "king"],
            effects=[
                {"type": "massive_dmg", "tribes": ["god", "king"], "chance": 0.24, "cd": 5.0, "dur": 3.0, "mult": 2.0},
                {"type": "knockup", "tribes": ["god", "king"], "chance": 0.18, "cd": 6.0, "dur": 1.3},
                {"type": "low_hp_atk", "chance": 0.35, "hp_pct": 0.45, "cd": 10.0, "dur": 4.0, "val": 0.35},
            ],
            skill={"type": "jump_smash", "cd": 7.5, "mult": 1.70},
            color=(95, 85, 105), weapon="axe", model_tag="executioner",
            desc="Rare | เก่ง God,King: ตีแรง x2, ยกลอย 1.3วิ, HP<45% ATK+35% | สกิล: เหวี่ยงขวานเพชฌฆาต 170% ATK")
_reg_minion("m_141", "141. นักเวทหมอกมายา", "Rare", 3020, 225, 1.2, 2.45, 5.2, 0, 15.0,
            tribes=["black", "venom", "aku"],
            effects=[
                {"type": "silence", "tribes": ["black", "venom", "aku"], "chance": 0.24, "cd": 6.0, "dur": 3.0},
                {"type": "slow", "tribes": ["black", "venom", "aku"], "chance": 0.26, "cd": 5.0, "dur": 3.5,
                 "val": 0.40},
            ],
            skill={"type": "aoe_circle", "cd": 7.0, "mult": 1.55, "aoe": 2.3},
            color=(155, 115, 205), weapon="staff", model_tag="mage",
            desc="Rare | เก่ง Black,Venom,Aku: ใบ้ 3วิ, Slow 40% 3.5วิ | สกิล: คลื่นหมอกสะกดจิต 155% ATK")
_reg_minion("m_142", "142. อัศวินดาบคู่สายฟ้า", "Rare", 3450, 225, 0.9, 3.25, 2.3, 45, 15.0,
            tribes=["water", "metal", "ai"],
            effects=[
                {"type": "stun", "tribes": ["water", "metal", "ai"], "chance": 0.18, "cd": 6.0, "dur": 1.5},
                {"type": "crit", "chance": 0.18, "mult": 1.65},
            ],
            skill={"type": "multi_thrust", "cd": 6.0, "mult": 1.60},
            color=(245, 210, 75), weapon="dual_sword", model_tag="knight",
            desc="Rare | เก่ง Water,Metal,AI: Stun 1.5วิ, คริ 18% (165%) | สกิล: พุ่งตัวฟันสายฟ้าไขว้ 3 ครั้ง 160% ATK")
_reg_minion("m_143", "143. พลธนูพิษมรกต", "Rare", 3000, 230, 1.15, 2.65, 5.9, 0, 15.0,
            tribes=["gold", "bone", "zombie"], proj=2,
            effects=[
                {"type": "poison", "tribes": ["gold", "bone", "zombie"], "chance": 0.26, "cd": 5.0, "dur": 4.0,
                 "dps": 80.0},
                {"type": "armor_shred", "tribes": ["gold", "bone", "zombie"], "chance": 0.24, "cd": 5.0, "dur": 4.0,
                 "val": 0.25},
            ],
            skill={"type": "pierce_shot", "cd": 7.0, "mult": 1.60},
            color=(65, 205, 125), weapon="bow", model_tag="archer",
            desc="Rare | ยิง 2 นัด | เก่ง Gold,Bone,Zombie: พิษ 80/วิ 4วิ, ลดเกราะ 25% | สกิล: ลูกธนูอาบพิษเจาะเกราะ 160%")
_reg_minion("m_144", "144. องครักษ์โล่ศักดิ์สิทธิ์", "Rare", 4400, 210, 1.35, 1.85, 2.2, 45, 16.0,
            tribes=["demon", "aku"],
            effects=[
                {"type": "resist_tribe", "tribes": ["demon", "aku"], "chance": 0.28, "cd": 8.0, "dur": 4.0,
                 "val": 0.50},
                {"type": "immune_weaken", "chance": 0.35, "cd": 8.0, "dur": 4.0},
                {"type": "survive", "chance": 0.30, "cd": 16.0, "dur": 1.5},
            ],
            skill={"type": "shield_bash", "cd": 7.5, "mult": 1.50, "kb": 80.0},
            color=(245, 235, 185), weapon="shield", model_tag="paladin",
            desc="Rare | เก่ง Demon,Aku: อึด 50% 4วิ, กันลดดาเมจ, รอดตาย 1 HP | สกิล: โล่ปล่อยแสงศักดิ์สิทธิ์ 150% ATK")
_reg_minion("m_145", "145. จอมเวทแรงโน้มถ่วงบดขยี้", "Rare", 3080, 240, 1.25, 2.35, 5.4, 0, 15.0,
            tribes=["white", "relic", "ice"],
            effects=[
                {"type": "knockup", "tribes": ["white", "relic", "ice"], "chance": 0.18, "cd": 6.0, "dur": 1.3},
                {"type": "slow", "tribes": ["white", "relic", "ice"], "chance": 0.26, "cd": 5.0, "dur": 3.5,
                 "val": 0.40},
            ],
            skill={"type": "aoe_circle", "cd": 7.0, "mult": 1.60, "aoe": 2.3},
            color=(125, 85, 185), weapon="staff", model_tag="warlock",
            desc="Rare | เก่ง White,Relic,Ice: ยกลอย 1.3วิ, Slow 40% 3.5วิ | สกิล: บีบอัดแรงโน้มถ่วง 160% ATK")
_reg_minion("m_146", "146. นักรบหอกมังกรเพลิง", "Rare", 3650, 245, 1.15, 2.60, 3.1, 25, 16.0,
            tribes=["ice", "bone", "zombie", "venom"],
            effects=[
                {"type": "strong_against", "tribes": ["ice", "bone", "zombie", "venom"], "chance": 0.24, "cd": 7.0,
                 "dur": 3.5, "val": 0.35},
                {"type": "wave", "chance": 0.25, "cd": 4.0},
            ],
            skill={"type": "dash_slash", "cd": 6.5, "mult": 1.65},
            color=(235, 95, 55), weapon="spear", model_tag="dragon_knight",
            desc="Rare | เก่ง Ice,Bone,Zombie,Venom: ตีแรง+อึด 35%, คลื่นเพลิง | สกิล: พุ่งแทงหอกมังกรเพลิง 165% ATK")
_reg_minion("m_147", "147. พลปืนกลหนักเจาะเกราะ", "Rare", 3500, 195, 0.75, 1.95, 5.2, 0, 16.0,
            tribes=["metal", "alien", "ai"], proj=3,
            effects=[
                {"type": "armor_shred", "tribes": ["metal", "alien", "ai"], "chance": 0.24, "cd": 5.0, "dur": 4.0,
                 "val": 0.25},
                {"type": "knockback", "tribes": ["metal", "alien", "ai"], "chance": 0.20, "cd": 5.5, "kb": 72.0},
            ],
            skill={"type": "spread_shot", "cd": 7.5, "mult": 1.65},
            color=(135, 145, 160), weapon="gatling", model_tag="heavy",
            desc="Rare | ยิงรัว 3 นัด | เก่ง Metal,Alien,AI: ลดเกราะ 25%, ผลัก 1.8 หน่วย | สกิล: ระดมยิงชุดใหญ่ 165% ATK")
_reg_minion("m_148", "148. มือสังหารดาบเงาวิญญาณ", "Rare", 3150, 245, 0.9, 3.50, 2.2, 40, 16.0,
            tribes=["god", "star", "king"],
            effects=[
                {"type": "massive_dmg", "tribes": ["god", "star", "king"], "chance": 0.24, "cd": 5.0, "dur": 3.0,
                 "mult": 2.0},
                {"type": "silence", "tribes": ["god", "star", "king"], "chance": 0.22, "cd": 6.0, "dur": 3.0},
            ],
            skill={"type": "dash_slash", "cd": 6.0, "mult": 1.65},
            color=(125, 85, 175), weapon="dual_katana", model_tag="assassin",
            desc="Rare | เก่ง God,Star,King: ตีแรง x2 3วิ, ใบ้ 3วิ | สกิล: หายตัวพุ่งฟันตัดผ่าน 165% ATK")
_reg_minion("m_149", "149. นักบวชผู้ชำระล้างมลทิน", "Rare", 3300, 225, 1.2, 2.35, 5.0, 0, 16.0,
            tribes=["demon", "bone", "zombie", "aku"],
            effects=[
                {"type": "stun", "tribes": ["demon", "bone", "zombie", "aku"], "chance": 0.18, "cd": 6.0, "dur": 1.5},
                {"type": "immune_shred", "chance": 0.35, "cd": 8.0, "dur": 4.0},
            ],
            skill={"type": "aoe_circle", "cd": 7.0, "mult": 1.60, "aoe": 2.4},
            color=(250, 240, 185), weapon="staff", model_tag="high_priest",
            desc="Rare | เก่ง Demon,Bone,Zombie,Aku: Stun 1.5วิ, กันลดเกราะ 4วิ | สกิล: วงเวทแสงชำระล้าง 160% ATK")
_reg_minion("m_150", "150. ราชองครักษ์เกราะราชสีห์", "Rare", 4480, 235, 1.25, 2.15, 2.4, 50, 17.0,
            tribes=["king", "aku"],
            effects=[
                {"type": "strong_against", "tribes": ["king", "aku"], "chance": 0.26, "cd": 7.0, "dur": 3.5,
                 "val": 0.35},
                {"type": "immune_stun", "chance": 0.35, "cd": 8.0, "dur": 4.0},
                {"type": "armor_regen", "chance": 0.40, "interval": 6.0, "dur": 3.0, "val": 120.0},
            ],
            skill={"type": "wave_slash", "cd": 7.0, "mult": 1.65},
            color=(245, 195, 65), weapon="greatsword", model_tag="royal_guard",
            desc="Rare | เก่ง King,Aku: ตีแรง+อึด 35%, กัน Stun, ฟื้นเกราะ 120 | สกิล: คำรามฟันดาบราชสีห์ 165% ATK")
# ================= minion_system.py (ส่วนที่ 11 / 25) =================
# ---------------- ชุดที่ 8: ลูกสมุนลำดับที่ 151 – 165 (Epic - สายบุกทะลวงและควบคุมฝูงชน) ----------------
_reg_minion("m_151", "151. อัศวินมังกรเพลิงสุริยะ", "Epic", 6800, 380, 1.15, 2.60, 2.5, 55, 18.0,
            tribes=["white", "red", "ice", "zombie"],
            effects=[
                {"type": "massive_dmg", "tribes": ["white", "red", "ice", "zombie"], "chance": 0.26, "cd": 5.0,
                 "dur": 3.5, "mult": 2.0},
                {"type": "immune_slow", "chance": 0.35, "cd": 8.0, "dur": 4.0},
                {"type": "wave", "chance": 0.28, "cd": 3.5},
            ],
            skill={"type": "aoe_slam", "cd": 6.5, "mult": 1.80, "aoe": 2.5},
            color=(250, 165, 55), weapon="greatsword", model_tag="dragon_knight",
            desc="Epic | เก่ง White,Red,Ice,Zombie: ตีแรง x2, กัน Slow, คลื่นสุริยะ | สกิล: กระโดดระเบิดวงไฟ 180% ATK")
_reg_minion("m_152", "152. มหาจอมเวทพายุเหมันต์", "Epic", 5650, 360, 1.2, 2.45, 5.8, 0, 18.0,
            tribes=["black", "gold", "water", "relic"], proj=2,
            effects=[
                {"type": "slow", "tribes": ["black", "gold", "water", "relic"], "chance": 0.30, "cd": 5.0, "dur": 4.0,
                 "val": 0.45},
                {"type": "armor_shred", "tribes": ["black", "gold", "water", "relic"], "chance": 0.26, "cd": 5.0,
                 "dur": 4.0, "val": 0.30},
                {"type": "immune_stun", "chance": 0.35, "cd": 8.0, "dur": 4.0},
            ],
            skill={"type": "aoe_circle", "cd": 7.0, "mult": 1.75, "aoe": 2.6},
            color=(115, 215, 255), weapon="staff", model_tag="archmage",
            desc="Epic | ยิง 2 นัด | เก่ง Black,Gold,Water,Relic: Slow 45%, ลดเกราะ 30%, กัน Stun | สกิล: พายุหิมะ 175% ATK")
_reg_minion("m_153", "153. ขุนพลทลายปราการเหล็ก", "Epic", 7500, 410, 1.35, 2.15, 2.4, 50, 19.0,
            tribes=["metal", "gold", "alien", "ai"],
            effects=[
                {"type": "armor_shred", "tribes": ["metal", "gold", "alien", "ai"], "chance": 0.28, "cd": 5.0,
                 "dur": 4.0, "val": 0.35},
                {"type": "knockup", "tribes": ["metal", "gold", "alien", "ai"], "chance": 0.20, "cd": 6.0, "dur": 1.4},
                {"type": "low_hp_atk", "chance": 0.38, "hp_pct": 0.45, "cd": 10.0, "dur": 4.0, "val": 0.40},
            ],
            skill={"type": "aoe_slam", "cd": 7.5, "mult": 1.85, "aoe": 2.6},
            color=(95, 105, 120), weapon="hammer", model_tag="warlord",
            desc="Epic | เก่ง Metal,Gold,Alien,AI: ลดเกราะ 35%, ยกลอย 1.4วิ, HP<45% ATK+40% | สกิล: ทุบค้อนยักษ์ 185% ATK")
_reg_minion("m_154", "154. มือสังหารเงาอสรพิษ", "Epic", 5850, 375, 0.85, 3.75, 2.2, 40, 18.0,
            tribes=["demon", "bone", "venom", "star"],
            effects=[
                {"type": "poison", "tribes": ["demon", "bone", "venom", "star"], "chance": 0.28, "cd": 5.0, "dur": 4.0,
                 "dps": 120.0},
                {"type": "crit", "chance": 0.24, "mult": 1.80},
                {"type": "survive", "chance": 0.32, "cd": 16.0, "dur": 1.5},
            ],
            skill={"type": "multi_thrust", "cd": 6.0, "mult": 1.80},
            color=(65, 195, 125), weapon="dual_dagger", model_tag="assassin",
            desc="Epic | เก่ง Demon,Bone,Venom,Star: พิษ 120/วิ 4วิ, คริ 24% (180%), รอดตาย 1 HP | สกิล: วาร์ปฟันไขว้ 180%")
_reg_minion("m_155", "155. ราชองครักษ์โล่ศักดิ์สิทธิ์", "Epic", 8400, 330, 1.35, 1.90, 2.2, 45, 20.0,
            tribes=["god", "king", "aku", "demon"],
            effects=[
                {"type": "resist_tribe", "tribes": ["god", "king", "aku", "demon"], "chance": 0.28, "cd": 8.0,
                 "dur": 4.0, "val": 0.50},
                {"type": "immune_weaken", "chance": 0.35, "cd": 8.0, "dur": 4.0},
                {"type": "armor_regen", "chance": 0.42, "interval": 6.0, "dur": 3.0, "val": 200.0},
            ],
            skill={"type": "shield_bash", "cd": 7.5, "mult": 1.65, "kb": 85.0},
            color=(250, 235, 165), weapon="shield", model_tag="royal_guard",
            desc="Epic | เก่ง God,King,Aku,Demon: อึด 50%, กันลดดาเมจ, ฟื้นเกราะ 200 | สกิล: ปักโล่คลื่นแสง 165% ATK")
_reg_minion("m_156", "156. พลซุ่มยิงเลเซอร์สังหาร", "Epic", 5700, 420, 1.4, 2.65, 6.3, 0, 19.0,
            tribes=["alien", "star", "ai", "metal"],
            effects=[
                {"type": "strong_against", "tribes": ["alien", "star", "ai", "metal"], "chance": 0.26, "cd": 7.0,
                 "dur": 3.5, "val": 0.35},
                {"type": "crit", "chance": 0.22, "mult": 1.85},
                {"type": "immune_warp", "chance": 0.35, "cd": 8.0, "dur": 4.0},
            ],
            skill={"type": "pierce_shot", "cd": 7.5, "mult": 1.90},
            color=(235, 75, 95), weapon="sniper", model_tag="cyber",
            desc="Epic | ระยะไกล 6.3 | เก่ง Alien,Star,AI,Metal: ตีแรง+อึด 35%, คริ 22% (185%), กันวาร์ป | สกิล: เลเซอร์ 190%")
_reg_minion("m_157", "157. มหาปุโรหิตผนึกเทวะ", "Epic", 6000, 355, 1.2, 2.40, 5.0, 0, 19.0,
            tribes=["god", "thunder", "king", "aku"],
            effects=[
                {"type": "silence", "tribes": ["god", "thunder", "king", "aku"], "chance": 0.25, "cd": 6.0, "dur": 3.5},
                {"type": "immune_crit", "chance": 0.35, "cd": 8.0, "dur": 4.0},
                {"type": "armor_burst", "chance": 0.25, "cd": 7.0, "dur": 3.0, "val": 220.0},
            ],
            skill={"type": "aoe_circle", "cd": 7.0, "mult": 1.75, "aoe": 2.4},
            color=(250, 225, 115), weapon="staff", model_tag="high_priest",
            desc="Epic | เก่ง God,Thunder,King,Aku: ใบ้ 3.5วิ, กันคริ, ถูกตีเกราะ+220 | สกิล: วงเวทผนึกสวรรค์ 175% ATK")
_reg_minion("m_158", "158. ซามูไรคลื่นดาบสายฟ้า", "Epic", 6500, 385, 1.0, 3.10, 2.7, 65, 18.0,
            tribes=["water", "metal", "ai", "thunder"],
            effects=[
                {"type": "stun", "tribes": ["water", "metal", "ai", "thunder"], "chance": 0.20, "cd": 6.0, "dur": 1.5},
                {"type": "wave", "chance": 0.30, "cd": 3.5},
                {"type": "immune_stun", "chance": 0.35, "cd": 8.0, "dur": 4.0},
            ],
            skill={"type": "wave_slash", "cd": 6.0, "mult": 1.85},
            color=(95, 175, 250), weapon="katana", model_tag="samurai",
            desc="Epic | เก่ง Water,Metal,AI,Thunder: Stun 1.5วิ, คลื่นสายฟ้า 30%, กัน Stun | สกิล: ฟันสายฟ้ากากบาท 185%")
_reg_minion("m_159", "159. พลธนูเพลิงสวรรค์", "Epic", 5750, 370, 1.15, 2.75, 6.0, 0, 18.0,
            tribes=["bone", "zombie", "demon", "venom"], proj=2,
            effects=[
                {"type": "massive_dmg", "tribes": ["bone", "zombie", "demon", "venom"], "chance": 0.25, "cd": 5.0,
                 "dur": 3.5, "mult": 2.0},
                {"type": "immune_poison", "chance": 0.35, "cd": 8.0, "dur": 4.0},
                {"type": "crit", "chance": 0.22, "mult": 1.80},
            ],
            skill={"type": "aoe_bomb", "cd": 6.5, "mult": 1.80, "aoe": 2.5},
            color=(250, 210, 95), weapon="bow", model_tag="angel_archer",
            desc="Epic | ยิง 2 นัด | เก่ง Bone,Zombie,Demon,Venom: ตีแรง x2, กันพิษ, คริ 22% | สกิล: ห่าศรเพลิงสวรรค์ 180%")
_reg_minion("m_160", "160. นักรบคลั่งขวานโลหิต", "Epic", 7200, 405, 1.1, 2.85, 2.4, 55, 19.0,
            tribes=["white", "black", "red", "gold"],
            effects=[
                {"type": "strong_against", "tribes": ["white", "black", "red", "gold"], "chance": 0.25, "cd": 7.0,
                 "dur": 3.5, "val": 0.35},
                {"type": "low_hp_atk", "chance": 0.40, "hp_pct": 0.50, "cd": 10.0, "dur": 4.0, "val": 0.45},
                {"type": "survive", "chance": 0.32, "cd": 16.0, "dur": 1.5},
            ],
            skill={"type": "jump_smash", "cd": 6.5, "mult": 1.85},
            color=(205, 45, 55), weapon="dual_axe", model_tag="berserker",
            desc="Epic | เก่ง White,Black,Red,Gold: ตีแรง+อึด 35%, HP<50% ATK+45%, รอดตาย 1 HP | สกิล: สับขวานคู่ 185%")
_reg_minion("m_161", "161. จอมเวทบิดเบือนมิติ", "Epic", 5800, 365, 1.2, 2.45, 5.6, 0, 19.0,
            tribes=["star", "alien", "king", "aku"], proj=2,
            effects=[
                {"type": "warp", "tribes": ["star", "alien", "king", "aku"], "chance": 0.18, "cd": 7.0, "dist": 100.0},
                {"type": "silence", "tribes": ["star", "alien", "king", "aku"], "chance": 0.24, "cd": 6.0, "dur": 3.0},
                {"type": "immune_warp", "chance": 0.35, "cd": 8.0, "dur": 4.0},
            ],
            skill={"type": "aoe_circle", "cd": 7.5, "mult": 1.80, "aoe": 2.6},
            color=(145, 75, 225), weapon="staff", model_tag="warlock",
            desc="Epic | ยิง 2 นัด | เก่ง Star,Alien,King,Aku: วาร์ปถอย 2.5, ใบ้ 3วิ, กันวาร์ป | สกิล: เปิดหลุมดำ 180% ATK")
_reg_minion("m_162", "162. พลหอกมังกรวายุ", "Epic", 6750, 385, 1.1, 2.90, 3.2, 25, 18.0,
            tribes=["white", "black", "zombie", "venom"],
            effects=[
                {"type": "knockback", "tribes": ["white", "black", "zombie", "venom"], "chance": 0.25, "cd": 5.0,
                 "kb": 100.0},
                {"type": "slow", "tribes": ["white", "black", "zombie", "venom"], "chance": 0.28, "cd": 5.0, "dur": 3.5,
                 "val": 0.40},
                {"type": "wave", "chance": 0.28, "cd": 3.5},
            ],
            skill={"type": "dash_slash", "cd": 6.5, "mult": 1.80},
            color=(65, 215, 145), weapon="spear", model_tag="dragon_knight",
            desc="Epic | เก่ง White,Black,Zombie,Venom: ผลัก 2.5 หน่วย, Slow 40%, คลื่นพายุ | สกิล: แทงพายุหมุน 180%")
_reg_minion("m_163", "163. ทหารกลจักรสงคราม", "Epic", 7900, 350, 0.8, 2.05, 5.3, 0, 19.0,
            tribes=["metal", "relic", "ice", "bone"], proj=3,
            effects=[
                {"type": "armor_shred", "tribes": ["metal", "relic", "ice", "bone"], "chance": 0.26, "cd": 5.0,
                 "dur": 4.0, "val": 0.30}, {"type": "immune_shred", "chance": 0.35, "cd": 8.0, "dur": 4.0},
                {"type": "armor_regen", "chance": 0.40, "interval": 6.0, "dur": 3.0, "val": 180.0},
            ],
            skill={"type": "spread_shot", "cd": 7.5, "mult": 1.85},
            color=(165, 175, 190), weapon="gatling", model_tag="mech",
            desc="Epic | ยิงรัว 3 นัด | เก่ง Metal,Relic,Ice,Bone: ลดเกราะ 30%, กันลดเกราะ, ฟื้นเกราะ 180 | สกิล: ขีปนาวุธ 185%")
_reg_minion("m_164", "164. นักพรตอสูรพิษมรณะ", "Epic", 6150, 365, 1.05, 2.80, 2.3, 45, 18.0,
            tribes=["water", "gold", "red", "demon"],
            effects=[
                {"type": "poison", "tribes": ["water", "gold", "red", "demon"], "chance": 0.28, "cd": 5.0, "dur": 4.0,
                 "dps": 125.0},
                {"type": "immune_poison", "chance": 0.38, "cd": 8.0, "dur": 4.0},
                {"type": "armor_burst", "chance": 0.24, "cd": 7.0, "dur": 3.0, "val": 200.0},
            ],
            skill={"type": "aoe_poison", "cd": 6.5, "mult": 1.75, "aoe": 2.4},
            color=(135, 75, 175), weapon="pole", model_tag="monk",
            desc="Epic | เก่ง Water,Gold,Red,Demon: พิษ 125/วิ 4วิ, กันพิษ, ถูกตีเกราะ+200 | สกิล: คลื่นหมอกพิษ 175% ATK")
_reg_minion("m_165", "165. อัศวินเกราะเพชรนิรันดร์", "Epic", 8600, 340, 1.35, 1.90, 2.2, 45, 20.0,
            tribes=["ice", "thunder", "metal", "relic"],
            effects=[
                {"type": "resist_tribe", "tribes": ["ice", "thunder", "metal", "relic"], "chance": 0.28, "cd": 8.0,
                 "dur": 4.0, "val": 0.50},
                {"type": "immune_stun", "chance": 0.35, "cd": 8.0, "dur": 4.0},
                {"type": "immune_crit", "chance": 0.35, "cd": 8.0, "dur": 4.0},
            ],
            skill={"type": "shield_bash", "cd": 7.5, "mult": 1.65, "kb": 80.0},
            color=(175, 240, 255), weapon="shield", model_tag="paladin",
            desc="Epic | เก่ง Ice,Thunder,Metal,Relic: อึด 50%, กัน Stun, กันคริ | สกิล: กระแทกโล่เพชรสะท้อน 165% ATK")
# ================= minion_system.py (ส่วนที่ 12a / 25) =================
# ---------------- ชุดที่ 8 (ต่อ) & ชุดที่ 9: ลูกสมุนลำดับที่ 166 – 173 (Epic) ----------------
_reg_minion("m_166", "166. จอมเวทแรงโน้มถ่วงดาราจักร", "Epic", 5850, 380, 1.25, 2.45, 5.6, 0, 19.0,
            tribes=["star", "god", "relic", "white"], proj=2,
            effects=[
                {"type": "knockup", "tribes": ["star", "god", "relic", "white"], "chance": 0.20, "cd": 6.0, "dur": 1.4},
                {"type": "slow", "tribes": ["star", "god", "relic", "white"], "chance": 0.28, "cd": 5.0, "dur": 3.5,
                 "val": 0.40},
                {"type": "wave", "chance": 0.26, "cd": 4.0},
            ],
            skill={"type": "aoe_bomb", "cd": 7.5, "mult": 1.85, "aoe": 2.5},
            color=(85, 115, 225), weapon="staff", model_tag="astrologer",
            desc="Epic | ยิง 2 นัด | เก่ง Star,God,Relic,White: ยกลอย 1.4วิ, Slow 40%, คลื่นแรงโน้มถ่วง | สกิล: ดาวตก 185%")
_reg_minion("m_167", "167. มือสังหารดาบคู่จันทรา", "Epic", 6200, 370, 0.85, 3.65, 2.3, 45, 18.0,
            tribes=["black", "venom", "ai", "aku"],
            effects=[
                {"type": "strong_against", "tribes": ["black", "venom", "ai", "aku"], "chance": 0.25, "cd": 7.0,
                 "dur": 3.5, "val": 0.35},
                {"type": "crit", "chance": 0.24, "mult": 1.80},
                {"type": "immune_slow", "chance": 0.35, "cd": 8.0, "dur": 4.0},
            ],
            skill={"type": "wave_slash", "cd": 6.0, "mult": 1.80},
            color=(135, 145, 205), weapon="dual_sword", model_tag="assassin",
            desc="Epic | เก่ง Black,Venom,AI,Aku: ตีแรง+อึด 35%, คริ 24% (180%), กัน Slow | สกิล: ฟันจันทร์เสี้ยวคู่ 180%")
_reg_minion("m_168", "168. ขุนพลค้อนสายฟ้าพิฆาต", "Epic", 7400, 415, 1.3, 2.25, 2.4, 50, 19.0,
            tribes=["water", "metal", "ai", "king"],
            effects=[
                {"type": "stun", "tribes": ["water", "metal", "ai", "king"], "chance": 0.20, "cd": 6.0, "dur": 1.5},
                {"type": "massive_dmg", "tribes": ["water", "metal", "ai", "king"], "chance": 0.25, "cd": 5.0,
                 "dur": 3.5, "mult": 2.0},
                {"type": "low_hp_atk", "chance": 0.38, "hp_pct": 0.45, "cd": 10.0, "dur": 4.0, "val": 0.40},
            ],
            skill={"type": "aoe_slam", "cd": 7.0, "mult": 1.85, "aoe": 2.5},
            color=(250, 215, 65), weapon="hammer", model_tag="warlord",
            desc="Epic | เก่ง Water,Metal,AI,King: Stun 1.5วิ, ตีแรง x2, HP<45% ATK+40% | สกิล: ทุบค้อนสายฟ้าผ่า 185%")
_reg_minion("m_169", "169. พลธนูพิษมรณะไร้เงา", "Epic", 5700, 375, 1.15, 2.80, 6.0, 0, 18.0,
            tribes=["red", "gold", "alien", "demon"], proj=2,
            effects=[
                {"type": "poison", "tribes": ["red", "gold", "alien", "demon"], "chance": 0.28, "cd": 5.0, "dur": 4.0,
                 "dps": 125.0},
                {"type": "armor_shred", "tribes": ["red", "gold", "alien", "demon"], "chance": 0.25, "cd": 5.0,
                 "dur": 4.0, "val": 0.30},
                {"type": "survive", "chance": 0.30, "cd": 16.0, "dur": 1.5},
            ],
            skill={"type": "aoe_poison", "cd": 6.5, "mult": 1.80, "aoe": 2.4},
            color=(65, 185, 105), weapon="bow", model_tag="archer",
            desc="Epic | ยิง 2 นัด | เก่ง Red,Gold,Alien,Demon: พิษ 125/วิ, ลดเกราะ 30%, รอดตาย 1 HP | สกิล: ระเบิดหมอกพิษ 180%")
_reg_minion("m_170", "170. มหาปุโรหิตแสงนิรันดร์", "Epic", 6250, 360, 1.2, 2.40, 5.1, 0, 19.0,
            tribes=["demon", "bone", "zombie", "aku"],
            effects=[
                {"type": "silence", "tribes": ["demon", "bone", "zombie", "aku"], "chance": 0.25, "cd": 6.0,
                 "dur": 3.5},
                {"type": "stun", "tribes": ["demon", "bone", "zombie", "aku"], "chance": 0.18, "cd": 6.0, "dur": 1.5},
                {"type": "immune_poison", "chance": 0.35, "cd": 8.0, "dur": 4.0},
            ],
            skill={"type": "aoe_circle", "cd": 7.0, "mult": 1.80, "aoe": 2.5},
            color=(255, 250, 210), weapon="staff", model_tag="high_priest",
            desc="Epic | เก่ง Demon,Bone,Zombie,Aku: ใบ้ 3.5วิ, Stun 1.5วิ, กันพิษ | สกิล: เสาแสงชำระล้าง 180% ATK")
_reg_minion("m_171", "171. นักรบดาบยักษ์ทลายสวรรค์", "Epic", 7350, 425, 1.35, 2.25, 2.5, 55, 19.0,
            tribes=["god", "star", "king", "aku"],
            effects=[
                {"type": "massive_dmg", "tribes": ["god", "star", "king", "aku"], "chance": 0.25, "cd": 5.0, "dur": 3.5,
                 "mult": 2.0},
                {"type": "wave", "chance": 0.28, "cd": 3.5},
                {"type": "low_hp_atk", "chance": 0.38, "hp_pct": 0.45, "cd": 10.0, "dur": 4.0, "val": 0.40},
            ],
            skill={"type": "aoe_slam", "cd": 7.0, "mult": 1.90, "aoe": 2.6},
            color=(185, 55, 65), weapon="greatsword", model_tag="executioner",
            desc="Epic | เก่ง God,Star,King,Aku: ตีแรง x2, คลื่นดาบยักษ์, HP<45% ATK+40% | สกิล: กระโดดฟาดคลื่นทำลาย 190%")
_reg_minion("m_172", "172. อัศวินโล่สะท้อนเวทมนตร์", "Epic", 8250, 345, 1.3, 1.95, 2.2, 45, 20.0,
            tribes=["star", "alien", "god", "thunder"],
            effects=[
                {"type": "resist_tribe", "tribes": ["star", "alien", "god", "thunder"], "chance": 0.28, "cd": 8.0,
                 "dur": 4.0, "val": 0.50},
                {"type": "immune_warp", "chance": 0.35, "cd": 8.0, "dur": 4.0},
                {"type": "armor_regen", "chance": 0.40, "interval": 6.0, "dur": 3.0, "val": 190.0},
            ],
            skill={"type": "shield_bash", "cd": 7.5, "mult": 1.70, "kb": 80.0},
            color=(215, 205, 245), weapon="shield", model_tag="paladin",
            desc="Epic | เก่ง Star,Alien,God,Thunder: อึด 50%, กันวาร์ป, ฟื้นเกราะ 190 | สกิล: ชูโล่กระจกเวทสะท้อน 170%")
_reg_minion("m_173", "173. จอมเวทเพลิงนรกอเวจี", "Epic", 5800, 390, 1.25, 2.40, 5.6, 0, 19.0,
            tribes=["ice", "bone", "zombie", "relic"], proj=2,
            effects=[
                {"type": "massive_dmg", "tribes": ["ice", "bone", "zombie", "relic"], "chance": 0.25, "cd": 5.0,
                 "dur": 3.5, "mult": 2.0},
                {"type": "armor_shred", "tribes": ["ice", "bone", "zombie", "relic"], "chance": 0.25, "cd": 5.0,
                 "dur": 4.0, "val": 0.30},
                {"type": "crit", "chance": 0.20, "mult": 1.80},
            ],
            skill={"type": "aoe_circle", "cd": 7.0, "mult": 1.85, "aoe": 2.5},
            color=(215, 55, 45), weapon="staff", model_tag="warlock",
            desc="Epic | ยิง 2 นัด | เก่ง Ice,Bone,Zombie,Relic: ตีแรง x2, ลดเกราะ 30%, คริ 20% | สกิล: เสาเพลิงนรก 185%")
# ================= minion_system.py (ส่วนที่ 12b / 25) =================
_reg_minion("m_174", "174. มือปืนจักรกลสังหาร", "Epic", 6400, 355, 0.75, 2.45, 5.4, 0, 19.0,
            tribes=["ai", "metal", "alien", "venom"], proj=3,
            effects=[
                {"type": "silence", "tribes": ["ai", "metal", "alien", "venom"], "chance": 0.24, "cd": 6.0, "dur": 3.0},
                {"type": "knockback", "tribes": ["ai", "metal", "alien", "venom"], "chance": 0.22, "cd": 5.5,
                 "kb": 80.0},
                {"type": "immune_weaken", "chance": 0.35, "cd": 8.0, "dur": 4.0},
            ],
            skill={"type": "aoe_circle", "cd": 7.0, "mult": 1.80, "aoe": 2.4},
            color=(85, 195, 245), weapon="dual_gun", model_tag="cyber",
            desc="Epic | ยิงรัว 3 นัด | เก่ง AI,Metal,Alien,Venom: ใบ้ 3วิ, ผลัก 2 หน่วย, กันลดดาเมจ | สกิล: คลื่นแม่เหล็ก 180%")
_reg_minion("m_175", "175. ราชันย์นักสู้ไร้พ่าย", "Epic", 7100, 380, 0.85, 3.30, 2.2, 45, 19.0,
            tribes=["white", "black", "red", "king"],
            effects=[
                {"type": "knockup", "tribes": ["white", "black", "red", "king"], "chance": 0.20, "cd": 6.0, "dur": 1.4},
                {"type": "survive", "chance": 0.35, "cd": 15.0, "dur": 1.5},
                {"type": "armor_burst", "chance": 0.25, "cd": 7.0, "dur": 3.0, "val": 210.0},
            ],
            skill={"type": "multi_thrust", "cd": 6.0, "mult": 1.85},
            color=(245, 195, 65), weapon="fist", model_tag="martial_king",
            desc="Epic | เก่ง White,Black,Red,King: ยกลอย 1.4วิ, รอดตาย 1 HP (35%), เกราะ+210 | สกิล: หมัดมังกรคลั่ง 185%")
_reg_minion("m_176", "176. อัศวินมังกรทมิฬ", "Epic", 7450, 400, 1.15, 2.65, 2.5, 55, 20.0,
            tribes=["white", "black", "gold", "metal", "demon"],
            effects=[
                {"type": "strong_against", "tribes": ["white", "black", "gold", "metal", "demon"], "chance": 0.26,
                 "cd": 7.0, "dur": 3.5, "val": 0.35},
                {"type": "armor_shred", "tribes": ["white", "black", "gold", "metal", "demon"], "chance": 0.25,
                 "cd": 5.0, "dur": 4.0, "val": 0.30},
                {"type": "wave", "chance": 0.28, "cd": 3.5},
            ],
            skill={"type": "wave_slash", "cd": 6.5, "mult": 1.90},
            color=(95, 75, 135), weapon="greatsword", model_tag="dragon_knight",
            desc="Epic | เก่ง 5 สี (White,Black,Gold,Metal,Demon): ตีแรง+อึด 35%, ลดเกราะ 30%, คลื่นมังกร | สกิล: ฟันมังกร 190%")
_reg_minion("m_177", "177. มหาจอมเวทผู้ควบคุมเวลา", "Epic", 6000, 375, 1.2, 2.50, 5.8, 0, 20.0,
            tribes=["star", "alien", "ai", "king", "aku"], proj=2,
            effects=[
                {"type": "slow", "tribes": ["star", "alien", "ai", "king", "aku"], "chance": 0.30, "cd": 5.0,
                 "dur": 4.0, "val": 0.45},
                {"type": "warp", "tribes": ["star", "alien", "ai", "king", "aku"], "chance": 0.18, "cd": 7.0,
                 "dist": 100.0},
                {"type": "immune_warp", "chance": 0.35, "cd": 8.0, "dur": 4.0},
                {"type": "immune_stun", "chance": 0.35, "cd": 8.0, "dur": 4.0},
            ],
            skill={"type": "aoe_circle", "cd": 7.5, "mult": 1.85, "aoe": 2.6},
            color=(235, 205, 115), weapon="staff", model_tag="chrono_mage",
            desc="Epic | ยิง 2 นัด | เก่ง Star,Alien,AI,King,Aku: Slow 45%, วาร์ปถอย 2.5, กันวาร์ป+Stun | สกิล: หยุดเวลา 185%")
_reg_minion("m_178", "178. มือสังหารเงาพิฆาตเทพ", "Epic", 6300, 395, 0.85, 3.80, 2.2, 40, 20.0,
            tribes=["god", "king", "aku", "star", "demon"],
            effects=[
                {"type": "massive_dmg", "tribes": ["god", "king", "aku", "star", "demon"], "chance": 0.25, "cd": 5.0,
                 "dur": 3.5, "mult": 2.0},
                {"type": "silence", "tribes": ["god", "king", "aku", "star", "demon"], "chance": 0.24, "cd": 6.0,
                 "dur": 3.5},
                {"type": "crit", "chance": 0.25, "mult": 1.85},
                {"type": "survive", "chance": 0.32, "cd": 16.0, "dur": 1.5},
            ],
            skill={"type": "multi_thrust", "cd": 6.0, "mult": 1.90},
            color=(135, 105, 75), weapon="dual_dagger", model_tag="assassin",
            desc="Epic | เก่ง God,King,Aku,Star,Demon: ตีแรง x2, ใบ้ 3.5วิ, คริ 25%, รอดตาย 1 HP | สกิล: วาร์ปฟัน 4 ทิศ 190%")
_reg_minion("m_179", "179. ขุนพลป้อมปราการอมตะ", "Epic", 8900, 350, 1.35, 1.90, 2.3, 45, 21.0,
            tribes=["red", "thunder", "demon", "aku", "metal"],
            effects=[
                {"type": "resist_tribe", "tribes": ["red", "thunder", "demon", "aku", "metal"], "chance": 0.28,
                 "cd": 8.0, "dur": 4.0, "val": 0.50},
                {"type": "immune_shred", "chance": 0.35, "cd": 8.0, "dur": 4.0},
                {"type": "immune_weaken", "chance": 0.35, "cd": 8.0, "dur": 4.0},
                {"type": "armor_regen", "chance": 0.42, "interval": 6.0, "dur": 3.0, "val": 220.0},
            ],
            skill={"type": "shield_bash", "cd": 7.5, "mult": 1.75, "kb": 90.0},
            color=(245, 205, 85), weapon="shield", model_tag="general",
            desc="Epic | เก่ง Red,Thunder,Demon,Aku,Metal: อึด 50%, กันลดเกราะ+ดาเมจ, ฟื้นเกราะ 220 | สกิล: กำแพงคลื่น 175%")
_reg_minion("m_180", "180. พลธนูพายุสายฟ้าสวรรค์", "Epic", 5950, 390, 1.15, 2.80, 6.1, 0, 19.0,
            tribes=["water", "metal", "ai", "alien", "zombie"], proj=2,
            effects=[
                {"type": "stun", "tribes": ["water", "metal", "ai", "alien", "zombie"], "chance": 0.20, "cd": 6.0,
                 "dur": 1.5},
                {"type": "massive_dmg", "tribes": ["water", "metal", "ai", "alien", "zombie"], "chance": 0.25,
                 "cd": 5.0, "dur": 3.5, "mult": 2.0},
                {"type": "wave", "chance": 0.26, "cd": 4.0},
            ],
            skill={"type": "aoe_circle", "cd": 7.0, "mult": 1.85, "aoe": 2.5},
            color=(250, 220, 75), weapon="bow", model_tag="angel_archer",
            desc="Epic | ยิง 2 นัด | เก่ง Water,Metal,AI,Alien,Zombie: Stun 1.5วิ, ตีแรง x2, คลื่นสายฟ้า | สกิล: สายฟ้าผ่า 185%")
# ================= minion_system.py (ส่วนที่ 13a / 25) =================
# ---------------- ชุดที่ 9 (ต่อ): ลูกสมุนลำดับที่ 181 – 188 (Epic) ----------------
_reg_minion("m_181", "181. นักรบค้อนทุบดาราจักร", "Epic", 7600, 430, 1.35, 2.20, 2.5, 55, 20.0,
            tribes=["relic", "ice", "bone", "white", "star"],
            effects=[
                {"type": "knockup", "tribes": ["relic", "ice", "bone", "white", "star"], "chance": 0.20, "cd": 6.0,
                 "dur": 1.4},
                {"type": "armor_shred", "tribes": ["relic", "ice", "bone", "white", "star"], "chance": 0.26, "cd": 5.0,
                 "dur": 4.0, "val": 0.30},
                {"type": "low_hp_atk", "chance": 0.40, "hp_pct": 0.45, "cd": 10.0, "dur": 4.0, "val": 0.45},
            ],
            skill={"type": "aoe_slam", "cd": 7.5, "mult": 1.90, "aoe": 2.6},
            color=(135, 95, 195), weapon="hammer", model_tag="warlord",
            desc="Epic | เก่ง Relic,Ice,Bone,White,Star: ยกลอย 1.4วิ, ลดเกราะ 30%, HP<45% ATK+45% | สกิล: ทุบดาราจักร 190%")
_reg_minion("m_182", "182. จอมเวทพิษมรณะแห่งขุมนรก", "Epic", 5900, 370, 1.2, 2.45, 5.6, 0, 19.0,
            tribes=["water", "gold", "red", "black", "venom"], proj=2,
            effects=[
                {"type": "poison", "tribes": ["water", "gold", "red", "black", "venom"], "chance": 0.28, "cd": 5.0,
                 "dur": 4.0, "dps": 130.0},
                {"type": "slow", "tribes": ["water", "gold", "red", "black", "venom"], "chance": 0.28, "cd": 5.0,
                 "dur": 3.5, "val": 0.40},
                {"type": "immune_poison", "chance": 0.38, "cd": 8.0, "dur": 4.0},
            ],
            skill={"type": "aoe_poison", "cd": 7.0, "mult": 1.80, "aoe": 2.5},
            color=(65, 195, 95), weapon="staff", model_tag="warlock",
            desc="Epic | ยิง 2 นัด | เก่ง Water,Gold,Red,Black,Venom: พิษ 130/วิ 4วิ, Slow 40%, กันพิษ | สกิล: โคลนพิษ 180%")
_reg_minion("m_183", "183. พลหอกราชันย์มังกรทอง", "Epic", 7100, 395, 1.1, 2.85, 3.2, 25, 20.0,
            tribes=["king", "aku", "god", "demon", "white"],
            effects=[
                {"type": "strong_against", "tribes": ["king", "aku", "god", "demon", "white"], "chance": 0.26,
                 "cd": 7.0, "dur": 3.5, "val": 0.35},
                {"type": "knockback", "tribes": ["king", "aku", "god", "demon", "white"], "chance": 0.24, "cd": 5.0,
                 "kb": 100.0},
                {"type": "armor_burst", "chance": 0.25, "cd": 7.0, "dur": 3.0, "val": 220.0},
            ],
            skill={"type": "wave_slash", "cd": 6.5, "mult": 1.85},
            color=(250, 205, 65), weapon="spear", model_tag="dragon_knight",
            desc="Epic | เก่ง King,Aku,God,Demon,White: ตีแรง+อึด 35%, ผลัก 2.5 หน่วย, เกราะ+220 | สกิล: หอกมังกรทอง 185%")
_reg_minion("m_184", "184. มือปืนจักรกลถล่มปราการ", "Epic", 6750, 365, 0.75, 2.40, 5.6, 0, 20.0,
            tribes=["metal", "relic", "ai", "alien", "gold"], proj=3,
            effects=[
                {"type": "armor_shred", "tribes": ["metal", "relic", "ai", "alien", "gold"], "chance": 0.26, "cd": 5.0,
                 "dur": 4.0, "val": 0.30},
                {"type": "massive_dmg", "tribes": ["metal", "relic", "ai", "alien", "gold"], "chance": 0.24, "cd": 5.0,
                 "dur": 3.5, "mult": 2.0},
                {"type": "armor_regen", "chance": 0.40, "interval": 6.0, "dur": 3.0, "val": 190.0},
            ],
            skill={"type": "pierce_shot", "cd": 7.5, "mult": 1.90},
            color=(75, 135, 225), weapon="gatling", model_tag="mech",
            desc="Epic | ยิงรัว 3 นัด | เก่ง Metal,Relic,AI,Alien,Gold: ลดเกราะ 30%, ตีแรง x2, ฟื้นเกราะ 190 | สกิล: พลาสมา 190%")
_reg_minion("m_185", "185. ซามูไรดาบวิญญาณนิรันดร์", "Epic", 6650, 405, 1.0, 3.20, 2.7, 65, 19.0,
            tribes=["bone", "zombie", "demon", "aku", "venom"],
            effects=[
                {"type": "massive_dmg", "tribes": ["bone", "zombie", "demon", "aku", "venom"], "chance": 0.25,
                 "cd": 5.0, "dur": 3.5, "mult": 2.0},
                {"type": "wave", "chance": 0.30, "cd": 3.5},
                {"type": "crit", "chance": 0.24, "mult": 1.85},
            ],
            skill={"type": "wave_slash", "cd": 6.0, "mult": 1.90},
            color=(175, 225, 255), weapon="katana", model_tag="samurai",
            desc="Epic | เก่ง Bone,Zombie,Demon,Aku,Venom: ตีแรง x2, คลื่นวิญญาณ 30%, คริ 24% | สกิล: ฟันตัดวิญญาณ 190%")
_reg_minion("m_186", "186. มหาปุโรหิตผู้พิทักษ์จักรวาล", "Epic", 6350, 370, 1.2, 2.45, 5.2, 0, 20.0,
            tribes=["god", "star", "alien", "king", "aku"],
            effects=[
                {"type": "silence", "tribes": ["god", "star", "alien", "king", "aku"], "chance": 0.25, "cd": 6.0,
                 "dur": 3.5},
                {"type": "warp", "tribes": ["god", "star", "alien", "king", "aku"], "chance": 0.18, "cd": 7.0,
                 "dist": 100.0},
                {"type": "immune_warp", "chance": 0.35, "cd": 8.0, "dur": 4.0},
                {"type": "immune_crit", "chance": 0.35, "cd": 8.0, "dur": 4.0},
            ],
            skill={"type": "aoe_circle", "cd": 7.0, "mult": 1.85, "aoe": 2.6},
            color=(195, 135, 245), weapon="staff", model_tag="high_priest",
            desc="Epic | เก่ง God,Star,Alien,King,Aku: ใบ้ 3.5วิ, วาร์ปถอย 2.5, กันวาร์ป+คริ | สกิล: วงแหวนดาราจักร 185%")
_reg_minion("m_187", "187. อัศวินโล่เหมันต์นิรันดร์", "Epic", 8800, 345, 1.35, 1.90, 2.3, 45, 21.0,
            tribes=["red", "ice", "water", "thunder", "demon"],
            effects=[
                {"type": "resist_tribe", "tribes": ["red", "ice", "water", "thunder", "demon"], "chance": 0.28,
                 "cd": 8.0, "dur": 4.0, "val": 0.50},
                {"type": "slow", "tribes": ["red", "ice", "water", "thunder", "demon"], "chance": 0.28, "cd": 5.0,
                 "dur": 3.5, "val": 0.40},
                {"type": "immune_slow", "chance": 0.38, "cd": 8.0, "dur": 4.0},
                {"type": "armor_regen", "chance": 0.40, "interval": 6.0, "dur": 3.0, "val": 210.0},
            ],
            skill={"type": "aoe_slam", "cd": 7.5, "mult": 1.75, "aoe": 2.5},
            color=(115, 215, 255), weapon="shield", model_tag="paladin",
            desc="Epic | เก่ง Red,Ice,Water,Thunder,Demon: อึด 50%, Slow 40%, กัน Slow, ฟื้นเกราะ 210 | สกิล: โล่เหมันต์ 175%")
_reg_minion("m_188", "188. จอมยุทธ์หมัดพยัคฆ์คำราม", "Epic", 7050, 395, 0.85, 3.40, 2.2, 45, 19.0,
            tribes=["white", "black", "gold", "metal", "king"],
            effects=[
                {"type": "knockup", "tribes": ["white", "black", "gold", "metal", "king"], "chance": 0.20, "cd": 6.0,
                 "dur": 1.4},
                {"type": "crit", "chance": 0.24, "mult": 1.80},
                {"type": "survive", "chance": 0.32, "cd": 16.0, "dur": 1.5},
            ],
            skill={"type": "wave_slash", "cd": 6.0, "mult": 1.85},
            color=(245, 245, 255), weapon="fist", model_tag="martial_king",
            desc="Epic | เก่ง White,Black,Gold,Metal,King: ยกลอย 1.4วิ, คริ 24%, รอดตาย 1 HP | สกิล: หมัดพยัคฆ์ขาว 185%")
# ================= minion_system.py (ส่วนที่ 13b / 25) =================
_reg_minion("m_189", "189. พลซุ่มยิงกระสุนพิษมรณะ", "Epic", 5800, 415, 1.4, 2.65, 6.3, 0, 19.0,
            tribes=["zombie", "bone", "venom", "alien", "water"],
            effects=[
                {"type": "poison", "tribes": ["zombie", "bone", "venom", "alien", "water"], "chance": 0.28, "cd": 5.0,
                 "dur": 4.0, "dps": 135.0},
                {"type": "massive_dmg", "tribes": ["zombie", "bone", "venom", "alien", "water"], "chance": 0.24,
                 "cd": 5.0, "dur": 3.5, "mult": 2.0},
                {"type": "immune_poison", "chance": 0.35, "cd": 8.0, "dur": 4.0},
            ],
            skill={"type": "aoe_poison", "cd": 7.5, "mult": 1.90, "aoe": 2.5},
            color=(75, 195, 115), weapon="sniper", model_tag="sniper",
            desc="Epic | ระยะไกล 6.3 | เก่ง Zombie,Bone,Venom,Alien,Water: พิษ 135/วิ, ตีแรง x2, กันพิษ | สกิล: ระเบิดพิษ 190%")
_reg_minion("m_190", "190. จอมเวทอัสนีบาตทลายฟ้า", "Epic", 5950, 385, 1.2, 2.50, 5.8, 0, 19.0,
            tribes=["water", "metal", "ai", "thunder", "relic"], proj=2,
            effects=[
                {"type": "stun", "tribes": ["water", "metal", "ai", "thunder", "relic"], "chance": 0.20, "cd": 6.0,
                 "dur": 1.5},
                {"type": "wave", "chance": 0.28, "cd": 3.5},
                {"type": "immune_stun", "chance": 0.35, "cd": 8.0, "dur": 4.0},
            ],
            skill={"type": "aoe_circle", "cd": 7.0, "mult": 1.85, "aoe": 2.5},
            color=(105, 165, 250), weapon="staff", model_tag="archmage",
            desc="Epic | ยิง 2 นัด | เก่ง Water,Metal,AI,Thunder,Relic: Stun 1.5วิ, คลื่นสายฟ้า, กัน Stun | สกิล: พายุสายฟ้า 185%")
_reg_minion("m_191", "191. นักรบขวานยักษ์อสูรคลั่ง", "Epic", 7650, 435, 1.35, 2.25, 2.5, 55, 20.0,
            tribes=["god", "king", "aku", "white", "gold"],
            effects=[
                {"type": "massive_dmg", "tribes": ["god", "king", "aku", "white", "gold"], "chance": 0.25, "cd": 5.0,
                 "dur": 3.5, "mult": 2.0},
                {"type": "armor_shred", "tribes": ["god", "king", "aku", "white", "gold"], "chance": 0.25, "cd": 5.0,
                 "dur": 4.0, "val": 0.30},
                {"type": "low_hp_atk", "chance": 0.40, "hp_pct": 0.45, "cd": 10.0, "dur": 4.0, "val": 0.45},
            ],
            skill={"type": "aoe_slam", "cd": 7.0, "mult": 1.90, "aoe": 2.6},
            color=(175, 45, 55), weapon="axe", model_tag="executioner",
            desc="Epic | เก่ง God,King,Aku,White,Gold: ตีแรง x2, ลดเกราะ 30%, HP<45% ATK+45% | สกิล: คลื่นเพลิงดำ 190%")
_reg_minion("m_192", "192. มือสังหารใบมีดสุญญากาศ", "Epic", 6250, 390, 0.85, 3.80, 2.2, 40, 19.0,
            tribes=["star", "alien", "ai", "venom", "black"],
            effects=[
                {"type": "silence", "tribes": ["star", "alien", "ai", "venom", "black"], "chance": 0.24, "cd": 6.0,
                 "dur": 3.5},
                {"type": "warp", "tribes": ["star", "alien", "ai", "venom", "black"], "chance": 0.18, "cd": 7.0,
                 "dist": 100.0},
                {"type": "crit", "chance": 0.25, "mult": 1.85},
            ],
            skill={"type": "dash_slash", "cd": 6.0, "mult": 1.85},
            color=(95, 135, 225), weapon="dual_dagger", model_tag="assassin",
            desc="Epic | เก่ง Star,Alien,AI,Venom,Black: ใบ้ 3.5วิ, วาร์ปถอย 2.5, คริ 25% | สกิล: วาร์ปตัดมิติ 185%")
_reg_minion("m_193", "193. ราชองครักษ์เกราะเทพเจ้า", "Epic", 9100, 355, 1.35, 1.95, 2.3, 45, 21.0,
            tribes=["god", "demon", "aku", "king", "star"],
            effects=[
                {"type": "resist_tribe", "tribes": ["god", "demon", "aku", "king", "star"], "chance": 0.28, "cd": 8.0,
                 "dur": 4.0, "val": 0.50},
                {"type": "immune_crit", "chance": 0.35, "cd": 8.0, "dur": 4.0},
                {"type": "immune_stun", "chance": 0.35, "cd": 8.0, "dur": 4.0},
                {"type": "armor_regen", "chance": 0.42, "interval": 6.0, "dur": 3.0, "val": 230.0},
            ],
            skill={"type": "shield_bash", "cd": 7.5, "mult": 1.75, "kb": 85.0},
            color=(255, 240, 175), weapon="shield", model_tag="royal_guard",
            desc="Epic | เก่ง God,Demon,Aku,King,Star: อึด 50%, กันคริ+Stun, ฟื้นเกราะ 230 | สกิล: โล่เทพเจ้า 175%")
_reg_minion("m_194", "194. พลธนูเพลิงฟีนิกซ์", "Epic", 6000, 385, 1.15, 2.80, 6.1, 0, 20.0,
            tribes=["ice", "bone", "zombie", "venom", "relic"], proj=2,
            effects=[
                {"type": "massive_dmg", "tribes": ["ice", "bone", "zombie", "venom", "relic"], "chance": 0.25,
                 "cd": 5.0, "dur": 3.5, "mult": 2.0},
                {"type": "survive", "chance": 0.35, "cd": 15.0, "dur": 1.5},
                {"type": "wave", "chance": 0.26, "cd": 4.0},
            ],
            skill={"type": "aoe_bomb", "cd": 7.0, "mult": 1.85, "aoe": 2.5},
            color=(250, 115, 55), weapon="bow", model_tag="angel_archer",
            desc="Epic | ยิง 2 นัด | เก่ง Ice,Bone,Zombie,Venom,Relic: ตีแรง x2, คืนชีพ 1 HP, คลื่นฟีนิกซ์ | สกิล: ศรฟีนิกซ์ 185%")
_reg_minion("m_195", "195. จอมเวทคำสาปนิรันดร์", "Epic", 6050, 375, 1.2, 2.45, 5.6, 0, 20.0,
            tribes=["white", "gold", "god", "king", "aku"], proj=2,
            effects=[
                {"type": "silence", "tribes": ["white", "gold", "god", "king", "aku"], "chance": 0.25, "cd": 6.0,
                 "dur": 3.5},
                {"type": "armor_shred", "tribes": ["white", "gold", "god", "king", "aku"], "chance": 0.25, "cd": 5.0,
                 "dur": 4.0, "val": 0.30},
                {"type": "slow", "tribes": ["white", "gold", "god", "king", "aku"], "chance": 0.28, "cd": 5.0,
                 "dur": 3.5, "val": 0.40},
            ],
            skill={"type": "aoe_circle", "cd": 7.0, "mult": 1.80, "aoe": 2.5},
            color=(145, 65, 195), weapon="staff", model_tag="warlock",
            desc="Epic | ยิง 2 นัด | เก่ง White,Gold,God,King,Aku: ใบ้ 3.5วิ, ลดเกราะ 30%, Slow 40% | สกิล: วงเวทคำสาป 180%")
# ================= minion_system.py (ส่วนที่ 14a / 25) =================
_reg_minion("m_196", "196. พลหอกมังกรสายฟ้า", "Epic", 7000, 400, 1.1, 2.95, 3.2, 25, 20.0,
            tribes=["water", "metal", "ai", "alien", "thunder"],
            effects=[
                {"type": "stun", "tribes": ["water", "metal", "ai", "alien", "thunder"], "chance": 0.20, "cd": 6.0,
                 "dur": 1.5},
                {"type": "strong_against", "tribes": ["water", "metal", "ai", "alien", "thunder"], "chance": 0.25,
                 "cd": 7.0, "dur": 3.5, "val": 0.35},
                {"type": "crit", "chance": 0.22, "mult": 1.80},
            ],
            skill={"type": "dash_slash", "cd": 6.5, "mult": 1.85},
            color=(95, 175, 250), weapon="spear", model_tag="dragon_knight",
            desc="Epic | เก่ง 5 สี (Water,Metal,AI,Alien,Thunder): Stun, ตีแรง+อึด 35%, คริ 22% | สกิล: แทงมังกรสายฟ้า 185%")
_reg_minion("m_197", "197. ทหารกลจักรพิฆาต", "Epic", 8300, 370, 0.75, 2.10, 5.5, 0, 21.0,
            tribes=["metal", "relic", "ai", "alien", "bone"], proj=3,
            effects=[
                {"type": "armor_shred", "tribes": ["metal", "relic", "ai", "alien", "bone"], "chance": 0.26, "cd": 5.0,
                 "dur": 4.0, "val": 0.30},
                {"type": "knockback", "tribes": ["metal", "relic", "ai", "alien", "bone"], "chance": 0.22, "cd": 5.5,
                 "kb": 88.0},
                {"type": "immune_shred", "chance": 0.35, "cd": 8.0, "dur": 4.0},
                {"type": "armor_burst", "chance": 0.25, "cd": 7.0, "dur": 3.0, "val": 220.0},
            ],
            skill={"type": "aoe_bomb", "cd": 7.5, "mult": 1.90, "aoe": 2.6},
            color=(195, 65, 75), weapon="gatling", model_tag="mech",
            desc="Epic | ยิง 3 นัด | เก่ง 5 สี (Metal,Relic,AI,Alien,Bone): ลดเกราะ, ผลัก, กันลดเกราะ, เกราะ+220 | สกิล: ขีปนาวุธ 190%")
_reg_minion("m_198", "198. นักพรตมังกรพิษ", "Epic", 6450, 380, 1.05, 2.90, 2.3, 45, 19.0,
            tribes=["water", "gold", "red", "demon", "zombie"],
            effects=[
                {"type": "poison", "tribes": ["water", "gold", "red", "demon", "zombie"], "chance": 0.28, "cd": 5.0,
                 "dur": 4.0, "dps": 135.0},
                {"type": "immune_poison", "chance": 0.38, "cd": 8.0, "dur": 4.0},
                {"type": "survive", "chance": 0.32, "cd": 16.0, "dur": 1.5},
            ],
            skill={"type": "whirlwind", "cd": 6.5, "mult": 1.80},
            color=(65, 185, 105), weapon="pole", model_tag="monk",
            desc="Epic | เก่ง 5 สี (Water,Gold,Red,Demon,Zombie): พิษ 135/วิ, กันพิษ, รอดตาย 1 HP | สกิล: คลื่นมังกรพิษ 180%")
_reg_minion("m_199", "199. ซามูไรดาบเพลิงอสูร", "Epic", 6850, 415, 1.0, 3.25, 2.7, 65, 20.0,
            tribes=["white", "black", "ice", "bone", "god"],
            effects=[
                {"type": "massive_dmg", "tribes": ["white", "black", "ice", "bone", "god"], "chance": 0.25, "cd": 5.0,
                 "dur": 3.5, "mult": 2.0},
                {"type": "wave", "chance": 0.30, "cd": 3.5},
                {"type": "low_hp_atk", "chance": 0.40, "hp_pct": 0.45, "cd": 10.0, "dur": 4.0, "val": 0.45},
            ],
            skill={"type": "wave_slash", "cd": 6.0, "mult": 1.90},
            color=(215, 55, 65), weapon="katana", model_tag="samurai",
            desc="Epic | เก่ง 5 สี (White,Black,Ice,Bone,God): ตีแรง x2, คลื่นเพลิง, HP<45% ATK+45% | สกิล: ฟันเพลิงนรก 190%")
_reg_minion("m_200", "200. มหาขุนพลราชันย์สวรรค์", "Epic", 8500, 420, 1.25, 2.40, 2.5, 55, 21.0,
            tribes=["god", "demon", "king", "aku", "star"],
            effects=[
                {"type": "strong_against", "tribes": ["god", "demon", "king", "aku", "star"], "chance": 0.26, "cd": 7.0,
                 "dur": 3.5, "val": 0.35},
                {"type": "knockup", "tribes": ["god", "demon", "king", "aku", "star"], "chance": 0.20, "cd": 6.0,
                 "dur": 1.4},
                {"type": "immune_stun", "chance": 0.35, "cd": 8.0, "dur": 4.0},
                {"type": "armor_regen", "chance": 0.42, "interval": 6.0, "dur": 3.0, "val": 220.0},
            ],
            skill={"type": "wave_slash", "cd": 7.0, "mult": 1.90},
            color=(250, 215, 85), weapon="greatsword", model_tag="angel_general",
            desc="Epic | เก่ง 5 สี (God,Demon,King,Aku,Star): ตีแรง+อึด 35%, ยกลอย, กัน Stun, ฟื้นเกราะ | สกิล: คลื่นสวรรค์ 190%")
_reg_minion("m_201", "201. ราชันย์อัศวินมังกรสุริยะ", "Legendary", 11500, 580, 1.1, 2.80, 2.6, 60, 22.0,
            tribes=["white", "red", "ice", "bone", "zombie", "demon"],
            effects=[
                {"type": "massive_dmg", "tribes": ["white", "red", "ice", "bone", "zombie", "demon"], "chance": 0.26,
                 "cd": 5.0, "dur": 3.5, "mult": 2.0},
                {"type": "resist_tribe", "tribes": ["white", "red", "ice", "bone", "zombie", "demon"], "chance": 0.28,
                 "cd": 8.0, "dur": 4.0, "val": 0.50},
                {"type": "wave", "chance": 0.30, "cd": 3.5},
                {"type": "immune_slow", "chance": 0.38, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "aoe_slam", "cd": 6.5, "mult": 2.10, "aoe": 2.8},
            color=(255, 195, 55), weapon="greatsword", model_tag="dragon_king",
            desc="Legendary | เก่ง 6 สี: ตีแรง x2, อึด 50%, คลื่นสุริยะ, กัน Slow | สกิล: พุ่งฟันมังกรสุริยะ 210% ATK")
_reg_minion("m_202", "202. จักรพรรดินีเหมันต์นิรันดร์", "Legendary", 9800, 550, 1.15, 2.55, 6.0, 0, 22.0,
            tribes=["black", "gold", "water", "relic", "red", "thunder"], proj=3,
            effects=[
                {"type": "slow", "tribes": ["black", "gold", "water", "relic", "red", "thunder"], "chance": 0.30,
                 "cd": 5.0, "dur": 4.0, "val": 0.45},
                {"type": "armor_shred", "tribes": ["black", "gold", "water", "relic", "red", "thunder"], "chance": 0.28,
                 "cd": 5.0, "dur": 4.0, "val": 0.35},
                {"type": "immune_stun", "chance": 0.38, "cd": 8.0, "dur": 4.5},
                {"type": "crit", "chance": 0.24, "mult": 1.90},
            ],
            skill={"type": "aoe_circle", "cd": 7.0, "mult": 2.00, "aoe": 2.8},
            color=(135, 225, 255), weapon="staff", model_tag="frost_empress",
            desc="Legendary | ยิง 3 นัด | เก่ง 6 สี: Slow 45%, ลดเกราะ 35%, กัน Stun, คริ 24% | สกิล: เสาน้ำแข็งยักษ์ 200%")
_reg_minion("m_203", "203. มหาขุนพลค้อนทลายจักรวาล", "Legendary", 13200, 620, 1.35, 2.20, 2.5, 55, 23.0,
            tribes=["metal", "gold", "alien", "ai", "relic", "star"],
            effects=[
                {"type": "armor_shred", "tribes": ["metal", "gold", "alien", "ai", "relic", "star"], "chance": 0.28,
                 "cd": 5.0, "dur": 4.0, "val": 0.35},
                {"type": "knockup", "tribes": ["metal", "gold", "alien", "ai", "relic", "star"], "chance": 0.22,
                 "cd": 6.0, "dur": 1.5},
                {"type": "low_hp_atk", "chance": 0.40, "hp_pct": 0.50, "cd": 10.0, "dur": 4.5, "val": 0.45},
                {"type": "immune_shred", "chance": 0.38, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "aoe_slam", "cd": 7.5, "mult": 2.15, "aoe": 2.8},
            color=(125, 115, 145), weapon="hammer", model_tag="cosmos_warlord",
            desc="Legendary | เก่ง 6 สี: ลดเกราะ 35%, ยกลอย 1.5วิ, HP<50% ATK+45%, กันลดเกราะ | สกิล: ค้อนอุกกาบาต 215%")
# ================= minion_system.py (ส่วนที่ 14b / 25) =================
_reg_minion("m_204", "204. จ้าวมือสังหารเงามัจจุราช", "Legendary", 10200, 590, 0.8, 4.10, 2.3, 45, 22.0,
            tribes=["god", "king", "aku", "star", "demon", "venom"],
            effects=[
                {"type": "massive_dmg", "tribes": ["god", "king", "aku", "star", "demon", "venom"], "chance": 0.26,
                 "cd": 5.0, "dur": 3.5, "mult": 2.0},
                {"type": "silence", "tribes": ["god", "king", "aku", "star", "demon", "venom"], "chance": 0.25,
                 "cd": 6.0, "dur": 3.5},
                {"type": "crit", "chance": 0.26, "mult": 1.95},
                {"type": "survive", "chance": 0.35, "cd": 15.0, "dur": 1.5},
            ],
            skill={"type": "multi_thrust", "cd": 6.0, "mult": 2.15},
            color=(165, 55, 85), weapon="dual_scythe", model_tag="reaper",
            desc="Legendary | เก่ง 6 สี: ตีแรง x2, ใบ้ 3.5วิ, คริ 26% (195%), รอดตาย 1 HP | สกิล: วาร์ปฟัน 5 จังหวะ 215%")
_reg_minion("m_205", "205. มหาผู้พิทักษ์ปราการสวรรค์", "Legendary", 14500, 510, 1.35, 1.95, 2.3, 45, 24.0,
            tribes=["god", "king", "aku", "demon", "thunder", "metal"],
            effects=[
                {"type": "resist_tribe", "tribes": ["god", "king", "aku", "demon", "thunder", "metal"], "chance": 0.25,
                 "cd": 9.0, "dur": 3.5, "val": 0.80},
                {"type": "immune_weaken", "chance": 0.38, "cd": 8.0, "dur": 4.5},
                {"type": "immune_crit", "chance": 0.38, "cd": 8.0, "dur": 4.5},
                {"type": "armor_regen", "chance": 0.45, "interval": 6.0, "dur": 3.0, "val": 320.0},
            ],
            skill={"type": "shield_bash", "cd": 7.5, "mult": 1.90, "kb": 95.0},
            color=(255, 240, 175), weapon="shield", model_tag="angel_general",
            desc="Legendary | เก่ง 6 สี: โคตรอึด 80%, กันลดดาเมจ+คริ, ฟื้นเกราะ 320 | สกิล: ปักโล่สวรรค์ 190% ATK")
_reg_minion("m_206", "206. พลซุ่มยิงดาวตกสังหาร", "Legendary", 9600, 630, 1.4, 2.75, 6.4, 0, 23.0,
            tribes=["alien", "star", "ai", "metal", "gold", "relic"],
            effects=[
                {"type": "strong_against", "tribes": ["alien", "star", "ai", "metal", "gold", "relic"], "chance": 0.26,
                 "cd": 7.0, "dur": 4.0, "val": 0.35},
                {"type": "crit", "chance": 0.25, "mult": 2.00},
                {"type": "wave", "chance": 0.28, "cd": 4.0},
                {"type": "immune_warp", "chance": 0.38, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "pierce_shot", "cd": 7.5, "mult": 2.20},
            color=(245, 195, 75), weapon="sniper", model_tag="cyber_sniper",
            desc="Legendary | ระยะไกล 6.4 | เก่ง 6 สี: ตีแรง+อึด 35%, คริ 25% (200%), กระสุนทะลุ, กันวาร์ป | สกิล: ดาวตก 220%")
_reg_minion("m_207", "207. สังฆราชสูงสุดผู้ผนึกสวรรค์", "Legendary", 10400, 545, 1.2, 2.45, 5.3, 0, 23.0,
            tribes=["god", "king", "aku", "demon", "bone", "zombie"], proj=2,
            effects=[
                {"type": "silence", "tribes": ["god", "king", "aku", "demon", "bone", "zombie"], "chance": 0.26,
                 "cd": 6.0, "dur": 3.5},
                {"type": "stun", "tribes": ["god", "king", "aku", "demon", "bone", "zombie"], "chance": 0.20, "cd": 6.0,
                 "dur": 1.6},
                {"type": "immune_poison", "chance": 0.38, "cd": 8.0, "dur": 4.5},
                {"type": "armor_burst", "chance": 0.26, "cd": 7.0, "dur": 3.5, "val": 300.0},
            ],
            skill={"type": "aoe_circle", "cd": 7.0, "mult": 2.05, "aoe": 2.7},
            color=(255, 245, 185), weapon="staff", model_tag="pontiff",
            desc="Legendary | ยิง 2 นัด | เก่ง 6 สี: ใบ้, Stun 1.6วิ, กันพิษ, ถูกตีเกราะ+300 | สกิล: วงเวทผนึกสวรรค์ 205%")
_reg_minion("m_208", "208. ปรมาจารย์ดาบอัสนีคลั่ง", "Legendary", 11000, 585, 0.95, 3.45, 2.8, 65, 22.0,
            tribes=["water", "metal", "ai", "thunder", "alien", "gold"],
            effects=[
                {"type": "stun", "tribes": ["water", "metal", "ai", "thunder", "alien", "gold"], "chance": 0.22,
                 "cd": 6.0, "dur": 1.6},
                {"type": "wave", "chance": 0.32, "cd": 3.5},
                {"type": "immune_stun", "chance": 0.38, "cd": 8.0, "dur": 4.5},
                {"type": "crit", "chance": 0.24, "mult": 1.90},
            ],
            skill={"type": "wave_slash", "cd": 6.0, "mult": 2.10},
            color=(105, 185, 255), weapon="katana", model_tag="thunder_samurai",
            desc="Legendary | เก่ง 6 สี: Stun 1.6วิ, คลื่นอัสนี 32%, กัน Stun, คริ 24% | สกิล: ฟันสายฟ้ากากบาท 210%")
_reg_minion("m_209", "209. จักรพรรดิธนูเพลิงฟีนิกซ์", "Legendary", 9850, 575, 1.1, 2.95, 6.2, 0, 22.0,
            tribes=["ice", "bone", "zombie", "venom", "relic", "white"], proj=3,
            effects=[
                {"type": "massive_dmg", "tribes": ["ice", "bone", "zombie", "venom", "relic", "white"], "chance": 0.26,
                 "cd": 5.0, "dur": 3.5, "mult": 2.0},
                {"type": "survive", "chance": 0.35, "cd": 15.0, "dur": 1.5},
                {"type": "wave", "chance": 0.28, "cd": 4.0},
                {"type": "immune_poison", "chance": 0.38, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "aoe_bomb", "cd": 6.5, "mult": 2.10, "aoe": 2.8},
            color=(255, 135, 55), weapon="bow", model_tag="phoenix_archer",
            desc="Legendary | ยิง 3 นัด | เก่ง 6 สี: ตีแรง x2, คืนชีพ 1 HP, ศรทะลุ, กันพิษ | สกิล: ศรฟีนิกซ์ยักษ์ 210%")
_reg_minion("m_210", "210. จอมคลั่งขวานโลหิตอสูร", "Legendary", 12800, 615, 1.1, 2.95, 2.5, 60, 23.0,
            tribes=["white", "black", "red", "gold", "god", "king"],
            effects=[
                {"type": "strong_against", "tribes": ["white", "black", "red", "gold", "god", "king"], "chance": 0.26,
                 "cd": 7.0, "dur": 4.0, "val": 0.35},
                {"type": "low_hp_atk", "chance": 0.42, "hp_pct": 0.50, "cd": 10.0, "dur": 4.5, "val": 0.50},
                {"type": "survive", "chance": 0.35, "cd": 15.0, "dur": 1.5},
                {"type": "immune_weaken", "chance": 0.38, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "jump_smash", "cd": 6.5, "mult": 2.15},
            color=(215, 45, 55), weapon="dual_axe", model_tag="demon_overlord",
            desc="Legendary | เก่ง 6 สี: ตีแรง+อึด 35%, HP<50% ATK+50%, รอดตาย 1 HP, กันลดดาเมจ | สกิล: สับขวานอสูร 215%")
# ================= minion_system.py (ส่วนที่ 15a / 25) =================
_reg_minion("m_211", "211. จอมเวทแห่งห้วงมิติมืด", "Legendary", 10000, 565, 1.2, 2.55, 5.8, 0, 23.0,
            tribes=["star", "alien", "king", "aku", "god", "ai"], proj=2,
            effects=[
                {"type": "warp", "tribes": ["star", "alien", "king", "aku", "god", "ai"], "chance": 0.20, "cd": 7.0,
                 "dist": 120.0},
                {"type": "silence", "tribes": ["star", "alien", "king", "aku", "god", "ai"], "chance": 0.25, "cd": 6.0,
                 "dur": 3.5},
                {"type": "immune_warp", "chance": 0.38, "cd": 8.0, "dur": 4.5},
                {"type": "wave", "chance": 0.28, "cd": 4.0},
            ],
            skill={"type": "aoe_circle", "cd": 7.5, "mult": 2.10, "aoe": 2.8},
            color=(145, 75, 215), weapon="staff", model_tag="void_archmage",
            desc="Legendary | ยิง 2 นัด | เก่ง 6 สี: วาร์ปถอย 3, ใบ้ 3.5วิ, กันวาร์ป, คลื่นมิติ | สกิล: หลุมดำ 210%")
_reg_minion("m_212", "212. ราชันย์หอกมังกรวายุ", "Legendary", 11400, 585, 1.05, 3.15, 3.2, 30, 22.0,
            tribes=["white", "black", "zombie", "venom", "demon", "bone"],
            effects=[
                {"type": "knockback", "tribes": ["white", "black", "zombie", "venom", "demon", "bone"], "chance": 0.26,
                 "cd": 5.0, "kb": 112.0},
                {"type": "slow", "tribes": ["white", "black", "zombie", "venom", "demon", "bone"], "chance": 0.28,
                 "cd": 5.0, "dur": 3.5, "val": 0.45},
                {"type": "wave", "chance": 0.30, "cd": 3.5},
                {"type": "immune_slow", "chance": 0.38, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "dash_slash", "cd": 6.5, "mult": 2.10},
            color=(75, 225, 155), weapon="spear", model_tag="dragon_king",
            desc="Legendary | เก่ง 6 สี: ผลัก 2.8 หน่วย, Slow 45%, คลื่นพายุ, กัน Slow | สกิล: พายุหมุนยักษ์ 210%")
_reg_minion("m_213", "213. หุ่นรบจักรกลมหาประลัย", "Legendary", 13800, 540, 0.75, 2.15, 5.6, 0, 24.0,
            tribes=["metal", "relic", "ice", "bone", "ai", "alien"], proj=4,
            effects=[
                {"type": "armor_shred", "tribes": ["metal", "relic", "ice", "bone", "ai", "alien"], "chance": 0.28,
                 "cd": 5.0, "dur": 4.0, "val": 0.35},
                {"type": "knockback", "tribes": ["metal", "relic", "ice", "bone", "ai", "alien"], "chance": 0.24,
                 "cd": 5.5, "kb": 100.0},
                {"type": "immune_shred", "chance": 0.38, "cd": 8.0, "dur": 4.5},
                {"type": "armor_regen", "chance": 0.44, "interval": 6.0, "dur": 3.0, "val": 300.0},
            ],
            skill={"type": "aoe_bomb", "cd": 7.5, "mult": 2.15, "aoe": 2.8},
            color=(215, 135, 75), weapon="gatling", model_tag="titan_mech",
            desc="Legendary | ยิง 4 นัด | เก่ง 6 สี: ลดเกราะ 35%, ผลัก 2.5, กันลดเกราะ, ฟื้นเกราะ 300 | สกิล: ขีปนาวุธ 215%")
_reg_minion("m_214", "214. มหาปราชญ์พิษอสรพิษบรรพกาล", "Legendary", 10300, 555, 1.05, 2.95, 2.4, 50, 22.0,
            tribes=["water", "gold", "red", "demon", "zombie", "bone"],
            effects=[
                {"type": "poison", "tribes": ["water", "gold", "red", "demon", "zombie", "bone"], "chance": 0.30,
                 "cd": 5.0, "dur": 4.0, "dps": 185.0},
                {"type": "armor_shred", "tribes": ["water", "gold", "red", "demon", "zombie", "bone"], "chance": 0.26,
                 "cd": 5.0, "dur": 4.0, "val": 0.30},
                {"type": "immune_poison", "chance": 0.40, "cd": 8.0, "dur": 4.5},
                {"type": "armor_burst", "chance": 0.26, "cd": 7.0, "dur": 3.5, "val": 280.0},
            ],
            skill={"type": "whirlwind", "cd": 6.5, "mult": 2.05},
            color=(65, 215, 115), weapon="pole", model_tag="viper_sage",
            desc="Legendary | เก่ง 6 สี: พิษ 185/วิ, ลดเกราะ 30%, กันพิษ, เกราะ+280 | สกิล: พญางูพิษยักษ์ 205%")
_reg_minion("m_215", "215. อัศวินเกราะผลึกสุริยะ", "Legendary", 14200, 525, 1.35, 1.95, 2.3, 45, 24.0,
            tribes=["ice", "thunder", "metal", "relic", "aku", "demon"],
            effects=[
                {"type": "resist_tribe", "tribes": ["ice", "thunder", "metal", "relic", "aku", "demon"], "chance": 0.30,
                 "cd": 8.0, "dur": 4.0, "val": 0.50},
                {"type": "immune_stun", "chance": 0.38, "cd": 8.0, "dur": 4.5},
                {"type": "immune_crit", "chance": 0.38, "cd": 8.0, "dur": 4.5},
                {"type": "survive", "chance": 0.35, "cd": 15.0, "dur": 1.5},
            ],
            skill={"type": "shield_bash", "cd": 7.5, "mult": 1.95, "kb": 95.0},
            color=(255, 230, 125), weapon="shield", model_tag="crystal_paladin",
            desc="Legendary | เก่ง 6 สี: อึด 50%, กัน Stun+คริ, รอดตาย 1 HP | สกิล: โล่ผลึกสุริยะสะท้อนแสง 195%")
_reg_minion("m_216", "216. จอมเวทผู้บัญชาการดาราจักร", "Legendary", 10100, 580, 1.2, 2.55, 5.9, 0, 23.0,
            tribes=["star", "god", "relic", "white", "alien", "king"], proj=2,
            effects=[
                {"type": "knockup", "tribes": ["star", "god", "relic", "white", "alien", "king"], "chance": 0.22,
                 "cd": 6.0, "dur": 1.5},
                {"type": "slow", "tribes": ["star", "god", "relic", "white", "alien", "king"], "chance": 0.28,
                 "cd": 5.0, "dur": 4.0, "val": 0.45},
                {"type": "wave", "chance": 0.28, "cd": 4.0},
                {"type": "crit", "chance": 0.24, "mult": 1.90},
            ],
            skill={"type": "aoe_circle", "cd": 7.5, "mult": 2.15, "aoe": 2.8},
            color=(95, 145, 255), weapon="staff", model_tag="galaxy_mage",
            desc="Legendary | ยิง 2 นัด | เก่ง 6 สี: ยกลอย 1.5วิ, Slow 45%, คลื่นดาราจักร, คริ 24% | สกิล: ฝนดาวตก 215%")
_reg_minion("m_217", "217. จ้าวมือสังหารจันทราสีเลือด", "Legendary", 10500, 575, 0.8, 4.00, 2.3, 45, 22.0,
            tribes=["black", "venom", "ai", "aku", "red", "demon"],
            effects=[
                {"type": "strong_against", "tribes": ["black", "venom", "ai", "aku", "red", "demon"], "chance": 0.26,
                 "cd": 7.0, "dur": 4.0, "val": 0.35},
                {"type": "crit", "chance": 0.26, "mult": 1.95},
                {"type": "immune_slow", "chance": 0.38, "cd": 8.0, "dur": 4.5},
                {"type": "survive", "chance": 0.35, "cd": 15.0, "dur": 1.5},
            ],
            skill={"type": "wave_slash", "cd": 6.0, "mult": 2.10},
            color=(215, 55, 75), weapon="dual_sword", model_tag="blood_assassin",
            desc="Legendary | เก่ง 6 สี: ตีแรง+อึด 35%, คริ 26% (195%), กัน Slow, รอดตาย 1 HP | สกิล: พระจันทร์สีเลือด 210%")
_reg_minion("m_218", "218. เทพเจ้าสายฟ้าพิฆาตอสูร", "Legendary", 12900, 625, 1.3, 2.35, 2.5, 55, 23.0,
            tribes=["water", "metal", "ai", "king", "aku", "demon"],
            effects=[
                {"type": "stun", "tribes": ["water", "metal", "ai", "king", "aku", "demon"], "chance": 0.22, "cd": 6.0,
                 "dur": 1.6},
                {"type": "massive_dmg", "tribes": ["water", "metal", "ai", "king", "aku", "demon"], "chance": 0.26,
                 "cd": 5.0, "dur": 3.5, "mult": 2.0},
                {"type": "low_hp_atk", "chance": 0.40, "hp_pct": 0.50, "cd": 10.0, "dur": 4.5, "val": 0.45},
                {"type": "immune_stun", "chance": 0.38, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "aoe_slam", "cd": 7.0, "mult": 2.15, "aoe": 2.8},
            color=(255, 225, 85), weapon="hammer", model_tag="thunder_deity",
            desc="Legendary | เก่ง 6 สี: Stun 1.6วิ, ตีแรง x2, HP<50% ATK+45%, กัน Stun | สกิล: ค้อนอัสนีบาต 215%")
# ================= minion_system.py (ส่วนที่ 15b / 25) =================
_reg_minion("m_219", "219. พลธนูพิษมรณะจักรพรรดิ", "Legendary", 9750, 570, 1.1, 2.95, 6.2, 0, 22.0,
            tribes=["red", "gold", "alien", "demon", "water", "bone"], proj=3,
            effects=[
                {"type": "poison", "tribes": ["red", "gold", "alien", "demon", "water", "bone"], "chance": 0.30,
                 "cd": 5.0, "dur": 4.0, "dps": 190.0},
                {"type": "armor_shred", "tribes": ["red", "gold", "alien", "demon", "water", "bone"], "chance": 0.26,
                 "cd": 5.0, "dur": 4.0, "val": 0.30},
                {"type": "immune_poison", "chance": 0.38, "cd": 8.0, "dur": 4.5},
                {"type": "survive", "chance": 0.35, "cd": 15.0, "dur": 1.5},
            ],
            skill={"type": "aoe_poison", "cd": 6.5, "mult": 2.10, "aoe": 2.8},
            color=(75, 225, 135), weapon="bow", model_tag="venom_emperor",
            desc="Legendary | ยิง 3 นัด | เก่ง 6 สี: พิษ 190/วิ, ลดเกราะ 30%, กันพิษ, รอดตาย 1 HP | สกิล: ศรหมอกพิษ 210%")
_reg_minion("m_220", "220. มหาสังฆราชแสงพิพากษา", "Legendary", 10600, 555, 1.2, 2.50, 5.4, 0, 23.0,
            tribes=["demon", "bone", "zombie", "aku", "venom", "black"], proj=2,
            effects=[
                {"type": "silence", "tribes": ["demon", "bone", "zombie", "aku", "venom", "black"], "chance": 0.26,
                 "cd": 6.0, "dur": 3.5},
                {"type": "stun", "tribes": ["demon", "bone", "zombie", "aku", "venom", "black"], "chance": 0.20,
                 "cd": 6.0, "dur": 1.6},
                {"type": "immune_poison", "chance": 0.38, "cd": 8.0, "dur": 4.5},
                {"type": "immune_shred", "chance": 0.38, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "aoe_circle", "cd": 7.0, "mult": 2.10, "aoe": 2.8},
            color=(255, 250, 195), weapon="staff", model_tag="pontiff",
            desc="Legendary | ยิง 2 นัด | เก่ง 6 สี: ใบ้ 3.5วิ, Stun 1.6วิ, กันพิษ+ลดเกราะ | สกิล: เสาแสงพิพากษา 210%")
_reg_minion("m_221", "221. จอมดาบยักษ์ผ่ามิติ", "Legendary", 12700, 635, 1.35, 2.35, 2.6, 60, 23.0,
            tribes=["god", "star", "king", "aku", "alien", "ai"],
            effects=[
                {"type": "massive_dmg", "tribes": ["god", "star", "king", "aku", "alien", "ai"], "chance": 0.26,
                 "cd": 5.0, "dur": 3.5, "mult": 2.0},
                {"type": "wave", "chance": 0.30, "cd": 3.5},
                {"type": "low_hp_atk", "chance": 0.40, "hp_pct": 0.50, "cd": 10.0, "dur": 4.5, "val": 0.45},
                {"type": "immune_warp", "chance": 0.38, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "aoe_slam", "cd": 7.0, "mult": 2.20, "aoe": 2.8},
            color=(165, 95, 235), weapon="greatsword", model_tag="void_overlord",
            desc="Legendary | เก่ง 6 สี: ตีแรง x2, คลื่นผ่ามิติ, HP<50% ATK+45%, กันวาร์ป | สกิล: ฟาดรอยแยกมิติ 220%")
_reg_minion("m_222", "222. อัศวินโล่กระจกสวรรค์", "Legendary", 14000, 530, 1.3, 2.00, 2.3, 45, 24.0,
            tribes=["star", "alien", "god", "thunder", "king", "aku"],
            effects=[
                {"type": "resist_tribe", "tribes": ["star", "alien", "god", "thunder", "king", "aku"], "chance": 0.30,
                 "cd": 8.0, "dur": 4.0, "val": 0.50},
                {"type": "immune_warp", "chance": 0.38, "cd": 8.0, "dur": 4.5},
                {"type": "immune_weaken", "chance": 0.38, "cd": 8.0, "dur": 4.5},
                {"type": "armor_regen", "chance": 0.44, "interval": 6.0, "dur": 3.0, "val": 310.0},
            ],
            skill={"type": "shield_bash", "cd": 7.5, "mult": 2.00, "kb": 95.0},
            color=(235, 245, 255), weapon="shield", model_tag="mirror_paladin",
            desc="Legendary | เก่ง 6 สี: อึด 50%, กันวาร์ป+ลดดาเมจ, ฟื้นเกราะ 310 | สกิล: โล่กระจกสะท้อนแสง 200%")
_reg_minion("m_223", "223. จักรพรรดิเพลิงอเวจี", "Legendary", 9900, 595, 1.2, 2.50, 5.8, 0, 23.0,
            tribes=["ice", "bone", "zombie", "relic", "white", "gold"], proj=3,
            effects=[
                {"type": "massive_dmg", "tribes": ["ice", "bone", "zombie", "relic", "white", "gold"], "chance": 0.26,
                 "cd": 5.0, "dur": 3.5, "mult": 2.0},
                {"type": "armor_shred", "tribes": ["ice", "bone", "zombie", "relic", "white", "gold"], "chance": 0.26,
                 "cd": 5.0, "dur": 4.0, "val": 0.30},
                {"type": "crit", "chance": 0.24, "mult": 1.95},
                {"type": "wave", "chance": 0.28, "cd": 4.0},
            ],
            skill={"type": "aoe_bomb", "cd": 7.0, "mult": 2.15, "aoe": 2.8},
            color=(235, 65, 45), weapon="staff", model_tag="inferno_emperor",
            desc="Legendary | ยิง 3 นัด | เก่ง 6 สี: ตีแรง x2, ลดเกราะ 30%, คริ 24% (195%), คลื่นอเวจี | สกิล: อุกกาบาต 215%")
_reg_minion("m_224", "224. จักรกลพิฆาตโอเมก้า", "Legendary", 11800, 545, 0.75, 2.55, 5.7, 0, 23.0,
            tribes=["ai", "metal", "alien", "venom", "star", "relic"], proj=4,
            effects=[
                {"type": "silence", "tribes": ["ai", "metal", "alien", "venom", "star", "relic"], "chance": 0.25,
                 "cd": 6.0, "dur": 3.5},
                {"type": "knockback", "tribes": ["ai", "metal", "alien", "venom", "star", "relic"], "chance": 0.24,
                 "cd": 5.5, "kb": 100.0},
                {"type": "immune_weaken", "chance": 0.38, "cd": 8.0, "dur": 4.5},
                {"type": "armor_burst", "chance": 0.26, "cd": 7.0, "dur": 3.5, "val": 290.0},
            ],
            skill={"type": "pierce_shot", "cd": 7.0, "mult": 2.10},
            color=(245, 225, 135), weapon="dual_gun", model_tag="omega_mech",
            desc="Legendary | ยิง 4 นัด | เก่ง 6 สี: ใบ้ 3.5วิ, ผลัก 2.5, กันลดดาเมจ, เกราะ+290 | สกิล: ปืนใหญ่โอเมก้า 210%")
_reg_minion("m_225", "225. จักรพรรดินักสู้มังกรทอง", "Legendary", 12200, 585, 0.8, 3.60, 2.3, 50, 23.0,
            tribes=["white", "black", "red", "king", "gold", "metal"],
            effects=[
                {"type": "knockup", "tribes": ["white", "black", "red", "king", "gold", "metal"], "chance": 0.22,
                 "cd": 6.0, "dur": 1.5},
                {"type": "survive", "chance": 0.35, "cd": 15.0, "dur": 1.5},
                {"type": "armor_burst", "chance": 0.26, "cd": 7.0, "dur": 3.5, "val": 300.0},
                {"type": "crit", "chance": 0.24, "mult": 1.90},
            ],
            skill={"type": "multi_thrust", "cd": 6.0, "mult": 2.15},
            color=(255, 210, 65), weapon="fist", model_tag="dragon_emperor",
            desc="Legendary | เก่ง 6 สี: ยกลอย 1.5วิ, รอดตาย 1 HP, เกราะ+300, คริ 24% | สกิล: หมัดมังกรทองรัว 6 จังหวะ 215%")
# ================= minion_system.py (ส่วนที่ 16a / 25) =================
_reg_minion("m_226", "226. ราชันย์อัศวินมังกรทมิฬ", "Legendary", 12800, 610, 1.1, 2.85, 2.6, 60, 24.0,
            tribes=["white", "black", "gold", "metal", "demon", "aku", "king"],
            effects=[
                {"type": "strong_against", "tribes": ["white", "black", "gold", "metal", "demon", "aku", "king"],
                 "chance": 0.28, "cd": 7.0, "dur": 4.0, "val": 0.35},
                {"type": "armor_shred", "tribes": ["white", "black", "gold", "metal", "demon", "aku", "king"],
                 "chance": 0.26, "cd": 5.0, "dur": 4.0, "val": 0.35},
                {"type": "wave", "chance": 0.30, "cd": 3.5},
                {"type": "immune_shred", "chance": 0.38, "cd": 8.0, "dur": 4.5},
                {"type": "crit", "chance": 0.24, "mult": 1.95},
            ],
            skill={"type": "wave_slash", "cd": 6.5, "mult": 2.20},
            color=(65, 60, 75), weapon="greatsword", model_tag="obsidian_dragon",
            desc="Legendary | เก่ง 7 สี: ตีแรง+อึด 35%, ลดเกราะ 35%, คลื่นมังกรทมิฬ, กันลดเกราะ, คริ 24% | สกิล: 220%")
_reg_minion("m_227", "227. มหาจอมเวทผู้ควบคุมกาลเวลา", "Legendary", 10300, 575, 1.15, 2.65, 6.0, 0, 24.0,
            tribes=["star", "alien", "ai", "king", "aku", "god", "thunder"], proj=3,
            effects=[
                {"type": "slow", "tribes": ["star", "alien", "ai", "king", "aku", "god", "thunder"], "chance": 0.30,
                 "cd": 5.0, "dur": 4.0, "val": 0.45},
                {"type": "warp", "tribes": ["star", "alien", "ai", "king", "aku", "god", "thunder"], "chance": 0.20,
                 "cd": 7.0, "dist": 120.0},
                {"type": "silence", "tribes": ["star", "alien", "ai", "king", "aku", "god", "thunder"], "chance": 0.25,
                 "cd": 6.0, "dur": 3.5},
                {"type": "immune_warp", "chance": 0.38, "cd": 8.0, "dur": 4.5},
                {"type": "immune_stun", "chance": 0.38, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "aoe_circle", "cd": 7.5, "mult": 2.15, "aoe": 2.9},
            color=(235, 215, 135), weapon="staff", model_tag="chrono_archmage",
            desc="Legendary | ยิง 3 นัด | เก่ง 7 สี: Slow 45%, วาร์ปถอย 3, ใบ้, กันวาร์ป+Stun | สกิล: หยุดเวลา 215%")
_reg_minion("m_228", "228. จ้าวมือสังหารพิฆาตเทพเจ้า", "Legendary", 10700, 605, 0.8, 4.15, 2.3, 45, 24.0,
            tribes=["god", "king", "aku", "star", "demon", "venom", "black"],
            effects=[
                {"type": "massive_dmg", "tribes": ["god", "king", "aku", "star", "demon", "venom", "black"],
                 "chance": 0.26, "cd": 5.0, "dur": 3.5, "mult": 2.0},
                {"type": "silence", "tribes": ["god", "king", "aku", "star", "demon", "venom", "black"], "chance": 0.25,
                 "cd": 6.0, "dur": 3.5},
                {"type": "crit", "chance": 0.28, "mult": 2.00},
                {"type": "survive", "chance": 0.35, "cd": 15.0, "dur": 1.5},
                {"type": "immune_slow", "chance": 0.38, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "multi_thrust", "cd": 6.0, "mult": 2.20},
            color=(185, 145, 65), weapon="dual_sword", model_tag="deicide_assassin",
            desc="Legendary | เก่ง 7 สี: ตีแรง x2, ใบ้ 3.5วิ, คริ 28% (200%), รอดตาย 1 HP, กัน Slow | สกิล: ฟัน 6 ทิศ 220%")
_reg_minion("m_229", "229. มหาขุนพลป้อมปราการนิรันดร์", "Legendary", 14800, 540, 1.35, 1.95, 2.4, 50, 25.0,
            tribes=["red", "thunder", "demon", "aku", "metal", "god", "king"],
            effects=[
                {"type": "resist_tribe", "tribes": ["red", "thunder", "demon", "aku", "metal", "god", "king"],
                 "chance": 0.25, "cd": 9.0, "dur": 3.5, "val": 0.80},
                {"type": "immune_shred", "chance": 0.38, "cd": 8.0, "dur": 4.5},
                {"type": "immune_weaken", "chance": 0.38, "cd": 8.0, "dur": 4.5},
                {"type": "immune_crit", "chance": 0.38, "cd": 8.0, "dur": 4.5},
                {"type": "armor_regen", "chance": 0.45, "interval": 6.0, "dur": 3.0, "val": 350.0},
            ],
            skill={"type": "shield_bash", "cd": 7.5, "mult": 2.00, "kb": 100.0},
            color=(245, 225, 155), weapon="shield", model_tag="eternal_citadel",
            desc="Legendary | เก่ง 7 สี: โคตรอึด 80%, กันลดเกราะ+ลดดาเมจ+คริ, ฟื้นเกราะ 350 | สกิล: กำแพงคลื่น 200%")
_reg_minion("m_230", "230. จักรพรรดิธนูอัสนีบาต", "Legendary", 10000, 595, 1.1, 3.00, 6.3, 0, 24.0,
            tribes=["water", "metal", "ai", "alien", "zombie", "thunder", "gold"], proj=3,
            effects=[
                {"type": "stun", "tribes": ["water", "metal", "ai", "alien", "zombie", "thunder", "gold"],
                 "chance": 0.22, "cd": 6.0, "dur": 1.6},
                {"type": "massive_dmg", "tribes": ["water", "metal", "ai", "alien", "zombie", "thunder", "gold"],
                 "chance": 0.26, "cd": 5.0, "dur": 3.5, "mult": 2.0},
                {"type": "wave", "chance": 0.30, "cd": 4.0},
                {"type": "crit", "chance": 0.24, "mult": 1.95},
                {"type": "immune_stun", "chance": 0.38, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "aoe_circle", "cd": 7.0, "mult": 2.15, "aoe": 2.9},
            color=(255, 230, 85), weapon="bow", model_tag="thunder_emperor",
            desc="Legendary | ยิง 3 นัด | เก่ง 7 สี: Stun, ตีแรง x2, ศรทะลุ, คริ 24% (195%), กัน Stun | สกิล: พายุสายฟ้า 215%")
_reg_minion("m_231", "231. มหาราชันย์ค้อนทลายสวรรค์", "Legendary", 13500, 640, 1.35, 2.30, 2.6, 60, 24.0,
            tribes=["relic", "ice", "bone", "white", "star", "god", "king"],
            effects=[
                {"type": "knockup", "tribes": ["relic", "ice", "bone", "white", "star", "god", "king"], "chance": 0.22,
                 "cd": 6.0, "dur": 1.5},
                {"type": "armor_shred", "tribes": ["relic", "ice", "bone", "white", "star", "god", "king"],
                 "chance": 0.28, "cd": 5.0, "dur": 4.0, "val": 0.35},
                {"type": "massive_dmg", "tribes": ["relic", "ice", "bone", "white", "star", "god", "king"],
                 "chance": 0.26, "cd": 5.0, "dur": 3.5, "mult": 2.0},
                {"type": "low_hp_atk", "chance": 0.42, "hp_pct": 0.50, "cd": 10.0, "dur": 4.5, "val": 0.50},
                {"type": "immune_shred", "chance": 0.38, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "aoe_slam", "cd": 7.5, "mult": 2.20, "aoe": 2.9},
            color=(215, 75, 75), weapon="hammer", model_tag="heaven_shatter",
            desc="Legendary | เก่ง 7 สี: ยกลอย, ลดเกราะ 35%, ตีแรง x2, HP<50% ATK+50%, กันลดเกราะ | สกิล: 220%")
_reg_minion("m_232", "232. มหาจอมเวทพิษบรรพกาล", "Legendary", 10200, 570, 1.15, 2.60, 5.9, 0, 24.0,
            tribes=["water", "gold", "red", "black", "venom", "demon", "zombie"], proj=3,
            effects=[
                {"type": "poison", "tribes": ["water", "gold", "red", "black", "venom", "demon", "zombie"],
                 "chance": 0.30, "cd": 5.0, "dur": 4.0, "dps": 200.0},
                {"type": "slow", "tribes": ["water", "gold", "red", "black", "venom", "demon", "zombie"],
                 "chance": 0.28, "cd": 5.0, "dur": 4.0, "val": 0.45},
                {"type": "armor_shred", "tribes": ["water", "gold", "red", "black", "venom", "demon", "zombie"],
                 "chance": 0.26, "cd": 5.0, "dur": 4.0, "val": 0.30},
                {"type": "immune_poison", "chance": 0.40, "cd": 8.0, "dur": 4.5},
                {"type": "wave", "chance": 0.28, "cd": 4.0},
            ],
            skill={"type": "aoe_poison", "cd": 7.0, "mult": 2.15, "aoe": 2.9},
            color=(65, 215, 115), weapon="staff", model_tag="plague_archmage",
            desc="Legendary | ยิง 3 นัด | เก่ง 7 สี: พิษ 200/วิ, Slow 45%, ลดเกราะ 30%, กันพิษ, คลื่นพิษ | สกิล: 215%")
_reg_minion("m_233", "233. จักรพรรดิหอกมังกรสวรรค์", "Legendary", 12400, 605, 1.05, 3.10, 3.2, 30, 24.0,
            tribes=["king", "aku", "god", "demon", "white", "black", "star"],
            effects=[
                {"type": "strong_against", "tribes": ["king", "aku", "god", "demon", "white", "black", "star"],
                 "chance": 0.28, "cd": 7.0, "dur": 4.0, "val": 0.35},
                {"type": "knockback", "tribes": ["king", "aku", "god", "demon", "white", "black", "star"],
                 "chance": 0.26, "cd": 5.0, "kb": 112.0},
                {"type": "wave", "chance": 0.30, "cd": 3.5},
                {"type": "armor_burst", "chance": 0.28, "cd": 7.0, "dur": 3.5, "val": 320.0},
                {"type": "immune_stun", "chance": 0.38, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "dash_slash", "cd": 6.5, "mult": 2.20},
            color=(255, 215, 85), weapon="spear", model_tag="celestial_dragon",
            desc="Legendary | เก่ง 7 สี: ตีแรง+อึด 35%, ผลัก 2.8, คลื่นมังกร, เกราะ+320, กัน Stun | สกิล: 220%")
# ================= minion_system.py (ส่วนที่ 16b / 25) =================
_reg_minion("m_234", "234. มหาจักรกลสงครามอัลฟ่า", "Legendary", 14100, 565, 0.75, 2.25, 5.8, 0, 25.0,
            tribes=["metal", "relic", "ai", "alien", "gold", "ice", "bone"], proj=4,
            effects=[
                {"type": "armor_shred", "tribes": ["metal", "relic", "ai", "alien", "gold", "ice", "bone"],
                 "chance": 0.28, "cd": 5.0, "dur": 4.0, "val": 0.35},
                {"type": "massive_dmg", "tribes": ["metal", "relic", "ai", "alien", "gold", "ice", "bone"],
                 "chance": 0.26, "cd": 5.0, "dur": 3.5, "mult": 2.0},
                {"type": "knockback", "tribes": ["metal", "relic", "ai", "alien", "gold", "ice", "bone"],
                 "chance": 0.24, "cd": 5.5, "kb": 100.0},
                {"type": "armor_regen", "chance": 0.45, "interval": 6.0, "dur": 3.0, "val": 340.0},
                {"type": "immune_shred", "chance": 0.38, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "pierce_shot", "cd": 7.5, "mult": 2.20},
            color=(250, 240, 195), weapon="gatling", model_tag="alpha_mech",
            desc="Legendary | ยิง 4 นัด | เก่ง 7 สี: ลดเกราะ 35%, ตีแรง x2, ผลัก 2.5, ฟื้นเกราะ 340, กันลดเกราะ | สกิล: 220%")
_reg_minion("m_235", "235. ปรมาจารย์ซามูไรผ่าวิญญาณ", "Legendary", 11200, 615, 0.95, 3.50, 2.8, 65, 24.0,
            tribes=["bone", "zombie", "demon", "aku", "venom", "god", "king"],
            effects=[
                {"type": "massive_dmg", "tribes": ["bone", "zombie", "demon", "aku", "venom", "god", "king"],
                 "chance": 0.26, "cd": 5.0, "dur": 3.5, "mult": 2.0},
                {"type": "wave", "chance": 0.32, "cd": 3.5},
                {"type": "crit", "chance": 0.26, "mult": 2.00},
                {"type": "survive", "chance": 0.35, "cd": 15.0, "dur": 1.5},
                {"type": "immune_slow", "chance": 0.38, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "wave_slash", "cd": 6.0, "mult": 2.20},
            color=(175, 225, 255), weapon="katana", model_tag="soul_samurai",
            desc="Legendary | เก่ง 7 สี: ตีแรง x2, คลื่นวิญญาณ, คริ 26% (200%), รอดตาย 1 HP, กัน Slow | สกิล: 220%")
_reg_minion("m_236", "236. มหาสังฆราชผู้พิทักษ์จักรวาล", "Legendary", 10800, 565, 1.2, 2.55, 5.5, 0, 24.0,
            tribes=["god", "star", "alien", "king", "aku", "demon", "ai"], proj=2,
            effects=[
                {"type": "silence", "tribes": ["god", "star", "alien", "king", "aku", "demon", "ai"], "chance": 0.26,
                 "cd": 6.0, "dur": 3.5},
                {"type": "warp", "tribes": ["god", "star", "alien", "king", "aku", "demon", "ai"], "chance": 0.20,
                 "cd": 7.0, "dist": 120.0},
                {"type": "immune_warp", "chance": 0.38, "cd": 8.0, "dur": 4.5},
                {"type": "immune_crit", "chance": 0.38, "cd": 8.0, "dur": 4.5},
                {"type": "armor_burst", "chance": 0.28, "cd": 7.0, "dur": 3.5, "val": 310.0},
            ],
            skill={"type": "aoe_circle", "cd": 7.0, "mult": 2.15, "aoe": 2.9},
            color=(195, 145, 255), weapon="staff", model_tag="cosmic_pontiff",
            desc="Legendary | ยิง 2 นัด | เก่ง 7 สี: ใบ้, วาร์ปถอย 3, กันวาร์ป+คริ, เกราะ+310 | สกิล: ดาราจักร 215%")
_reg_minion("m_237", "237. จักรพรรดิอัศวินเหมันต์", "Legendary", 14600, 545, 1.35, 2.00, 2.4, 50, 25.0,
            tribes=["red", "ice", "water", "thunder", "demon", "bone", "zombie"],
            effects=[
                {"type": "resist_tribe", "tribes": ["red", "ice", "water", "thunder", "demon", "bone", "zombie"],
                 "chance": 0.30, "cd": 8.0, "dur": 4.0, "val": 0.50},
                {"type": "slow", "tribes": ["red", "ice", "water", "thunder", "demon", "bone", "zombie"],
                 "chance": 0.28, "cd": 5.0, "dur": 4.0, "val": 0.45},
                {"type": "immune_slow", "chance": 0.40, "cd": 8.0, "dur": 4.5},
                {"type": "immune_stun", "chance": 0.38, "cd": 8.0, "dur": 4.5},
                {"type": "armor_regen", "chance": 0.44, "interval": 6.0, "dur": 3.0, "val": 340.0},
            ],
            skill={"type": "aoe_slam", "cd": 7.5, "mult": 2.05, "aoe": 2.8},
            color=(125, 225, 255), weapon="shield", model_tag="frost_paladin",
            desc="Legendary | เก่ง 7 สี: อึด 50%, Slow 45%, กัน Slow+Stun, ฟื้นเกราะ 340 | สกิล: โล่เหมันต์ระเบิด 205%")
_reg_minion("m_238", "238. จ้าวยุทธจักรหมัดพยัคฆ์สวรรค์", "Legendary", 11800, 600, 0.8, 3.65, 2.3, 50, 24.0,
            tribes=["white", "black", "gold", "metal", "king", "aku", "red"],
            effects=[
                {"type": "knockup", "tribes": ["white", "black", "gold", "metal", "king", "aku", "red"], "chance": 0.22,
                 "cd": 6.0, "dur": 1.5},
                {"type": "knockback", "tribes": ["white", "black", "gold", "metal", "king", "aku", "red"],
                 "chance": 0.24, "cd": 5.0, "kb": 100.0},
                {"type": "crit", "chance": 0.26, "mult": 1.95},
                {"type": "survive", "chance": 0.35, "cd": 15.0, "dur": 1.5},
                {"type": "low_hp_atk", "chance": 0.40, "hp_pct": 0.50, "cd": 10.0, "dur": 4.5, "val": 0.45},
            ],
            skill={"type": "wave_slash", "cd": 6.0, "mult": 2.15},
            color=(250, 245, 225), weapon="fist", model_tag="tiger_master",
            desc="Legendary | เก่ง 7 สี: ยกลอย, ผลัก 2.5, คริ 26% (195%), รอดตาย 1 HP, HP<50% ATK+45% | สกิล: 215%")
_reg_minion("m_239", "239. พลซุ่มยิงมฤตยูชีวภาพ", "Legendary", 9800, 630, 1.4, 2.80, 6.4, 0, 24.0,
            tribes=["zombie", "bone", "venom", "alien", "water", "red", "demon"],
            effects=[
                {"type": "poison", "tribes": ["zombie", "bone", "venom", "alien", "water", "red", "demon"],
                 "chance": 0.30, "cd": 5.0, "dur": 4.0, "dps": 200.0},
                {"type": "massive_dmg", "tribes": ["zombie", "bone", "venom", "alien", "water", "red", "demon"],
                 "chance": 0.26, "cd": 5.0, "dur": 3.5, "mult": 2.0},
                {"type": "crit", "chance": 0.25, "mult": 2.00},
                {"type": "immune_poison", "chance": 0.40, "cd": 8.0, "dur": 4.5},
                {"type": "wave", "chance": 0.28, "cd": 4.0},
            ],
            skill={"type": "aoe_poison", "cd": 7.5, "mult": 2.20, "aoe": 2.8},
            color=(75, 215, 115), weapon="sniper", model_tag="bio_sniper",
            desc="Legendary | ระยะไกล 6.4 | เก่ง 7 สี: พิษ 200/วิ, ตีแรง x2, คริ 25% (200%), กันพิษ, ทะลุ | สกิล: 220%")
_reg_minion("m_240", "240. จอมเวทมหาอัสนีบาต", "Legendary", 10100, 590, 1.15, 2.65, 6.0, 0, 24.0,
            tribes=["water", "metal", "ai", "thunder", "relic", "alien", "star"], proj=3,
            effects=[
                {"type": "stun", "tribes": ["water", "metal", "ai", "thunder", "relic", "alien", "star"],
                 "chance": 0.22, "cd": 6.0, "dur": 1.6},
                {"type": "massive_dmg", "tribes": ["water", "metal", "ai", "thunder", "relic", "alien", "star"],
                 "chance": 0.26, "cd": 5.0, "dur": 3.5, "mult": 2.0},
                {"type": "wave", "chance": 0.30, "cd": 3.5},
                {"type": "immune_stun", "chance": 0.38, "cd": 8.0, "dur": 4.5},
                {"type": "crit", "chance": 0.24, "mult": 1.95},
            ],
            skill={"type": "aoe_circle", "cd": 7.0, "mult": 2.15, "aoe": 2.9},
            color=(250, 225, 75), weapon="staff", model_tag="thunder_archmage",
            desc="Legendary | ยิง 3 นัด | เก่ง 7 สี: Stun, ตีแรง x2, คลื่นสายฟ้า, กัน Stun, คริ 24% | สกิล: พายุอัสนี 215%")
# ================= minion_system.py (ส่วนที่ 17a / 25) =================
_reg_minion("m_241", "241. ราชันย์อสูรขวานทมิฬ", "Legendary", 13400, 645, 1.35, 2.40, 2.6, 60, 24.0,
            tribes=["god", "king", "aku", "white", "gold", "star", "metal"],
            effects=[
                {"type": "massive_dmg", "tribes": ["god", "king", "aku", "white", "gold", "star", "metal"],
                 "chance": 0.26, "cd": 5.0, "dur": 3.5, "mult": 2.0},
                {"type": "armor_shred", "tribes": ["god", "king", "aku", "white", "gold", "star", "metal"],
                 "chance": 0.26, "cd": 5.0, "dur": 4.0, "val": 0.35},
                {"type": "low_hp_atk", "chance": 0.42, "hp_pct": 0.50, "cd": 10.0, "dur": 4.5, "val": 0.50},
                {"type": "survive", "chance": 0.35, "cd": 15.0, "dur": 1.5},
                {"type": "immune_weaken", "chance": 0.38, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "aoe_slam", "cd": 7.0, "mult": 2.20, "aoe": 2.9},
            color=(195, 45, 65), weapon="axe", model_tag="dark_sovereign",
            desc="Legendary | เก่ง 7 สี: ตีแรง x2, ลดเกราะ 35%, HP<50% ATK+50%, รอดตาย 1 HP, กันลดดาเมจ | สกิล: 220%")
_reg_minion("m_242", "242. จ้าวมือสังหารสุญญากาศ", "Legendary", 10600, 600, 0.8, 4.20, 2.3, 45, 24.0,
            tribes=["star", "alien", "ai", "venom", "black", "god", "king"],
            effects=[
                {"type": "silence", "tribes": ["star", "alien", "ai", "venom", "black", "god", "king"], "chance": 0.25,
                 "cd": 6.0, "dur": 3.5},
                {"type": "warp", "tribes": ["star", "alien", "ai", "venom", "black", "god", "king"], "chance": 0.20,
                 "cd": 7.0, "dist": 120.0},
                {"type": "crit", "chance": 0.28, "mult": 2.00},
                {"type": "immune_warp", "chance": 0.38, "cd": 8.0, "dur": 4.5},
                {"type": "survive", "chance": 0.35, "cd": 15.0, "dur": 1.5},
            ],
            skill={"type": "multi_thrust", "cd": 6.0, "mult": 2.15},
            color=(95, 165, 245), weapon="dual_dagger", model_tag="void_assassin",
            desc="Legendary | เก่ง 7 สี: ใบ้, วาร์ปถอย 3, คริ 28% (200%), กันวาร์ป, รอดตาย 1 HP | สกิล: ตัดมิติ 6 จังหวะ 215%")
_reg_minion("m_243", "243. มหาผู้พิทักษ์เกราะเทวทูต", "Legendary", 14900, 550, 1.35, 2.00, 2.4, 50, 25.0,
            tribes=["god", "demon", "aku", "king", "star", "bone", "zombie"],
            effects=[
                {"type": "resist_tribe", "tribes": ["god", "demon", "aku", "king", "star", "bone", "zombie"],
                 "chance": 0.25, "cd": 9.0, "dur": 3.5, "val": 0.80},
                {"type": "immune_crit", "chance": 0.38, "cd": 8.0, "dur": 4.5},
                {"type": "immune_stun", "chance": 0.38, "cd": 8.0, "dur": 4.5},
                {"type": "immune_poison", "chance": 0.38, "cd": 8.0, "dur": 4.5},
                {"type": "armor_regen", "chance": 0.45, "interval": 6.0, "dur": 3.0, "val": 360.0},
            ],
            skill={"type": "shield_bash", "cd": 7.5, "mult": 2.05, "kb": 100.0},
            color=(255, 245, 195), weapon="shield", model_tag="archangel",
            desc="Legendary | เก่ง 7 สี: โคตรอึด 80%, กันคริ+Stun+พิษ, ฟื้นเกราะ 360 | สกิล: โล่เทวทูตปล่อยแสง 205%")
_reg_minion("m_244", "244. จักรพรรดิธนูสุริยะ", "Legendary", 10150, 600, 1.1, 3.00, 6.3, 0, 24.0,
            tribes=["ice", "bone", "zombie", "venom", "relic", "black", "demon"], proj=3,
            effects=[
                {"type": "massive_dmg", "tribes": ["ice", "bone", "zombie", "venom", "relic", "black", "demon"],
                 "chance": 0.26, "cd": 5.0, "dur": 3.5, "mult": 2.0},
                {"type": "survive", "chance": 0.35, "cd": 15.0, "dur": 1.5},
                {"type": "wave", "chance": 0.30, "cd": 4.0},
                {"type": "crit", "chance": 0.24, "mult": 1.95},
                {"type": "immune_slow", "chance": 0.38, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "aoe_bomb", "cd": 7.0, "mult": 2.20, "aoe": 2.9},
            color=(255, 175, 55), weapon="bow", model_tag="solar_emperor",
            desc="Legendary | ยิง 3 นัด | เก่ง 7 สี: ตีแรง x2, คืนชีพ 1 HP, ศรทะลุ, คริ 24%, กัน Slow | สกิล: ศรสุริยะยักษ์ 220%")
_reg_minion("m_245", "245. จอมพลมังกรสุริยัน", "Legendary", 13200, 640, 1.1, 2.85, 2.7, 60, 24.0,
            tribes=["white", "black", "red", "gold", "ice", "bone"],
            effects=[
                {"type": "massive_dmg", "tribes": ["white", "black", "red", "gold", "ice", "bone"], "chance": 0.25,
                 "cd": 5.0, "dur": 3.5, "mult": 3.5},
                {"type": "wave", "chance": 0.30, "cd": 3.5},
                {"type": "immune_slow", "chance": 0.38, "cd": 8.0, "dur": 4.0},
            ],
            skill={"type": "wave_slash", "cd": 6.5, "mult": 2.05},
            color=(255, 155, 55), weapon="greatsword", model_tag="dragon_marshal",
            desc="Legendary | เก่ง 6 สี: ตีแรง x3.5 3.5วิ, คลื่นมังกรสุริยัน 30%, กัน Slow 4วิ | สกิล: พุ่งฟันระเบิดเพลิง 205%")
_reg_minion("m_246", "246. มหาจอมเวทผู้ควบคุมมิติเวลา", "Legendary", 11400, 610, 1.15, 2.65, 6.0, 0, 24.0,
            tribes=["star", "alien", "ai", "god", "king", "aku"], proj=2,
            effects=[
                {"type": "warp", "tribes": ["star", "alien", "ai", "god", "king", "aku"], "chance": 0.18, "cd": 7.0,
                 "dist": 112.0},
                {"type": "slow", "tribes": ["star", "alien", "ai", "god", "king", "aku"], "chance": 0.30, "cd": 5.0,
                 "dur": 4.0, "val": 0.45},
                {"type": "immune_warp", "chance": 0.38, "cd": 8.0, "dur": 4.0},
            ],
            skill={"type": "aoe_circle", "cd": 7.0, "mult": 2.00, "aoe": 2.8},
            color=(185, 115, 245), weapon="staff", model_tag="chrono_archmage",
            desc="Legendary | ยิง 2 นัด | เก่ง 6 สี: วาร์ปถอย 2.8, Slow 45% 4วิ, กันวาร์ป 4วิ | สกิล: หลุมแรงโน้มถ่วง 200%")
_reg_minion("m_247", "247. อัศวินปราการเหล็กกล้านิรันดร์", "Legendary", 15200, 560, 1.3, 2.00, 2.4, 50, 25.0,
            tribes=["aku", "demon", "king", "thunder", "metal", "red"],
            effects=[
                {"type": "resist_tribe", "tribes": ["aku", "demon", "king", "thunder", "metal", "red"], "chance": 0.26,
                 "cd": 8.0, "dur": 4.0, "val": 0.80},
                {"type": "immune_shred", "chance": 0.38, "cd": 8.0, "dur": 4.0},
                {"type": "armor_regen", "chance": 0.42, "interval": 6.0, "dur": 3.0, "val": 300.0},
            ],
            skill={"type": "shield_bash", "cd": 7.5, "mult": 1.90, "kb": 95.0},
            color=(215, 225, 245), weapon="shield", model_tag="eternal_citadel",
            desc="Legendary | เก่ง 6 สี: โคตรอึด 80% 4วิ, กันลดเกราะ 4วิ, ฟื้นเกราะ 300 | สกิล: กระแทกโล่ยักษ์ 190%")
_reg_minion("m_248", "248. มือสังหารเงาพิษบรรพกาล", "Legendary", 11800, 650, 0.85, 4.10, 2.3, 45, 24.0,
            tribes=["water", "gold", "red", "black", "venom", "demon"],
            effects=[
                {"type": "poison", "tribes": ["water", "gold", "red", "black", "venom", "demon"], "chance": 0.28,
                 "cd": 5.0, "dur": 4.0, "dps": 175.0},
                {"type": "silence", "tribes": ["water", "gold", "red", "black", "venom", "demon"], "chance": 0.25,
                 "cd": 6.0, "dur": 3.5},
                {"type": "crit", "chance": 0.25, "mult": 1.90},
            ],
            skill={"type": "aoe_poison", "cd": 6.0, "mult": 2.05, "aoe": 2.6},
            color=(65, 205, 125), weapon="dual_dagger", model_tag="venom_assassin",
            desc="Legendary | เก่ง 6 สี: พิษ 175/วิ 4วิ, ใบ้ 3.5วิ, คริ 25% (190%) | สกิล: วาร์ปฟัน 4 ครั้งระเบิดพิษ 205%")
# ================= minion_system.py (ส่วนที่ 17b / 25) =================
_reg_minion("m_249", "249. พลธนูอัสนีบาตพิฆาตสวรรค์", "Legendary", 11600, 660, 1.1, 3.05, 6.2, 0, 24.0,
            tribes=["water", "metal", "ai", "alien", "thunder", "zombie"], proj=3,
            effects=[
                {"type": "stun", "tribes": ["water", "metal", "ai", "alien", "thunder", "zombie"], "chance": 0.20,
                 "cd": 6.0, "dur": 1.5},
                {"type": "strong_against", "tribes": ["water", "metal", "ai", "alien", "thunder", "zombie"],
                 "chance": 0.26, "cd": 7.0, "dur": 3.5, "val": 0.35},
                {"type": "wave", "chance": 0.28, "cd": 3.5},
            ],
            skill={"type": "aoe_circle", "cd": 6.5, "mult": 2.05, "aoe": 2.8},
            color=(115, 195, 255), weapon="bow", model_tag="thunder_archer",
            desc="Legendary | ยิง 3 นัด | เก่ง 6 สี: Stun 1.5วิ, ตีแรง+อึด 35%, ศรสายฟ้าทะลุ | สกิล: อัสนีบาตผ่า 205%")
_reg_minion("m_250", "250. ราชันย์ขุนพลผู้พิทักษ์บัลลังก์", "Legendary", 14800, 680, 1.15, 2.75, 2.7, 60, 25.0,
            tribes=["god", "demon", "king", "aku", "star", "relic"],
            effects=[
                {"type": "strong_against", "tribes": ["god", "demon", "king", "aku", "star", "relic"], "chance": 0.28,
                 "cd": 7.0, "dur": 4.0, "val": 0.35},
                {"type": "knockup", "tribes": ["god", "demon", "king", "aku", "star", "relic"], "chance": 0.20,
                 "cd": 6.0, "dur": 1.4},
                {"type": "immune_stun", "chance": 0.38, "cd": 8.0, "dur": 4.5},
                {"type": "survive", "chance": 0.35, "cd": 16.0, "dur": 1.5},
            ],
            skill={"type": "wave_slash", "cd": 6.5, "mult": 2.10},
            color=(255, 215, 75), weapon="greatsword", model_tag="throne_general",
            desc="Legendary | เก่ง 6 สี: ตีแรง+อึด 35%, ยกลอย 1.4วิ, กัน Stun, รอดตาย 1 HP | สกิล: คลื่นแสงทอง 210%")
_reg_minion("m_251", "251. จักรพรรดิมังกรสุริยันนิรันดร์", "Mythical", 16500, 820, 1.1, 2.95, 2.8, 65, 26.0,
            tribes=["white", "black", "red", "gold", "ice", "bone", "zombie"],
            effects=[
                {"type": "massive_dmg", "tribes": ["white", "black", "red", "gold", "ice", "bone", "zombie"],
                 "chance": 0.26, "cd": 5.0, "dur": 3.5, "mult": 3.5},
                {"type": "armor_shred", "tribes": ["white", "black", "red", "gold", "ice", "bone", "zombie"],
                 "chance": 0.28, "cd": 5.0, "dur": 4.0, "val": 0.40},
                {"type": "wave", "chance": 0.32, "cd": 3.5},
                {"type": "immune_stun", "chance": 0.38, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "wave_slash", "cd": 6.5, "mult": 2.20},
            color=(255, 195, 55), weapon="greatsword", model_tag="mythic_dragon",
            desc="Mythical | เก่ง 7 สี: ตีแรง x3.5, ลดเกราะ 40%, คลื่นมังกรสุริยัน 32%, กัน Stun | สกิล: 220% ATK")
_reg_minion("m_252", "252. เทพธิดาแห่งกาลเวลาและดาราจักร", "Mythical", 13800, 780, 1.15, 2.75, 6.2, 0, 26.0,
            tribes=["star", "alien", "ai", "god", "king", "aku", "venom"], proj=3,
            effects=[
                {"type": "slow", "tribes": ["star", "alien", "ai", "god", "king", "aku", "venom"], "chance": 0.32,
                 "cd": 5.0, "dur": 4.0, "val": 0.50},
                {"type": "warp", "tribes": ["star", "alien", "ai", "god", "king", "aku", "venom"], "chance": 0.20,
                 "cd": 7.0, "dist": 120.0},
                {"type": "silence", "tribes": ["star", "alien", "ai", "god", "king", "aku", "venom"], "chance": 0.26,
                 "cd": 6.0, "dur": 3.5},
                {"type": "immune_warp", "chance": 0.40, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "aoe_circle", "cd": 7.0, "mult": 2.15, "aoe": 3.0},
            color=(135, 165, 255), weapon="staff", model_tag="cosmos_goddess",
            desc="Mythical | ยิง 3 นัด | เก่ง 7 สี: Slow 50%, วาร์ปถอย 3, ใบ้, กันวาร์ป | สกิล: หยุดเวลา+ดาวตก 215%")
_reg_minion("m_253", "253. ราชันย์อสูรคลั่งแห่งขุมนรก", "Mythical", 17200, 890, 1.25, 2.60, 2.6, 60, 27.0,
            tribes=["god", "king", "aku", "white", "gold", "metal", "relic"],
            effects=[
                {"type": "massive_dmg", "tribes": ["god", "king", "aku", "white", "gold", "metal", "relic"],
                 "chance": 0.26, "cd": 5.0, "dur": 3.5, "mult": 3.5},
                {"type": "knockup", "tribes": ["god", "king", "aku", "white", "gold", "metal", "relic"], "chance": 0.22,
                 "cd": 6.0, "dur": 1.5},
                {"type": "low_hp_atk", "chance": 0.42, "hp_pct": 0.50, "cd": 10.0, "dur": 4.5, "val": 0.55},
                {"type": "survive", "chance": 0.35, "cd": 16.0, "dur": 1.5},
            ],
            skill={"type": "aoe_slam", "cd": 6.5, "mult": 2.25, "aoe": 3.0},
            color=(215, 45, 65), weapon="dual_axe", model_tag="abyss_overlord",
            desc="Mythical | เก่ง 7 สี: ตีแรง x3.5, ยกลอย 1.5วิ, HP<50% ATK+55%, รอดตาย 1 HP | สกิล: สับขวานอสูร 225%")
_reg_minion("m_254", "254. มหาปราการเทพเจ้าไร้พ่าย", "Mythical", 19500, 700, 1.35, 2.00, 2.4, 50, 28.0,
            tribes=["aku", "demon", "king", "thunder", "metal", "red", "venom"],
            effects=[
                {"type": "resist_tribe", "tribes": ["aku", "demon", "king", "thunder", "metal", "red", "venom"],
                 "chance": 0.28, "cd": 8.0, "dur": 4.5, "val": 0.80},
                {"type": "immune_shred", "chance": 0.40, "cd": 8.0, "dur": 4.5},
                {"type": "immune_weaken", "chance": 0.40, "cd": 8.0, "dur": 4.5},
                {"type": "armor_regen", "chance": 0.45, "interval": 6.0, "dur": 3.0, "val": 400.0},
            ],
            skill={"type": "shield_bash", "cd": 7.5, "mult": 2.00, "kb": 105.0},
            color=(255, 245, 195), weapon="shield", model_tag="deity_bastion",
            desc="Mythical | เก่ง 7 สี: โคตรอึด 80%, กันลดเกราะ+ลดดาเมจ, ฟื้นเกราะ 400 | สกิล: กำแพงคลื่น 200% ATK")
_reg_minion("m_255", "255. มัจจุราชเงาตัดวิญญาณ", "Mythical", 14200, 840, 0.8, 4.40, 2.4, 50, 26.0,
            tribes=["god", "star", "king", "aku", "bone", "zombie", "demon"],
            effects=[
                {"type": "massive_dmg", "tribes": ["god", "star", "king", "aku", "bone", "zombie", "demon"],
                 "chance": 0.26, "cd": 5.0, "dur": 3.5, "mult": 3.5},
                {"type": "silence", "tribes": ["god", "star", "king", "aku", "bone", "zombie", "demon"], "chance": 0.26,
                 "cd": 6.0, "dur": 3.5},
                {"type": "crit", "chance": 0.28, "mult": 2.00},
                {"type": "survive", "chance": 0.35, "cd": 16.0, "dur": 1.5},
            ],
            skill={"type": "multi_thrust", "cd": 5.5, "mult": 2.25},
            color=(145, 75, 195), weapon="scythe", model_tag="soul_reaper",
            desc="Mythical | เก่ง 7 สี: ตีแรง x3.5, ใบ้ 3.5วิ, คริ 28% (200%), รอดตาย 1 HP | สกิล: วาร์ปเคียว 5 ครั้ง 225%")
# ================= minion_system.py (ส่วนที่ 18a / 25) =================
_reg_minion("m_256", "256. จักรพรรดิอัสนีบาตสวรรค์", "Mythical", 15800, 830, 1.0, 3.30, 2.8, 65, 26.0,
            tribes=["water", "metal", "ai", "alien", "thunder", "relic", "gold"],
            effects=[
                {"type": "stun", "tribes": ["water", "metal", "ai", "alien", "thunder", "relic", "gold"],
                 "chance": 0.22, "cd": 6.0, "dur": 1.6},
                {"type": "strong_against", "tribes": ["water", "metal", "ai", "alien", "thunder", "relic", "gold"],
                 "chance": 0.28, "cd": 7.0, "dur": 4.0, "val": 0.35},
                {"type": "wave", "chance": 0.32, "cd": 3.5},
                {"type": "immune_stun", "chance": 0.40, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "wave_slash", "cd": 6.0, "mult": 2.20},
            color=(115, 185, 255), weapon="katana", model_tag="thunder_emperor",
            desc="Mythical | เก่ง 7 สี: Stun 1.6วิ, ตีแรง+อึด 35%, คลื่นสายฟ้า 32%, กัน Stun | สกิล: คลื่นอัสนี 220%")
_reg_minion("m_257", "257. เทพเจ้าแห่งธาตุและสรรพสิ่ง", "Mythical", 14500, 810, 1.15, 2.70, 6.1, 0, 27.0,
            tribes=["red", "water", "ice", "thunder", "metal", "relic", "white"], proj=3,
            effects=[
                {"type": "massive_dmg", "tribes": ["red", "water", "ice", "thunder", "metal", "relic", "white"],
                 "chance": 0.26, "cd": 5.0, "dur": 3.5, "mult": 3.5},
                {"type": "slow", "tribes": ["red", "water", "ice", "thunder", "metal", "relic", "white"],
                 "chance": 0.30, "cd": 5.0, "dur": 4.0, "val": 0.45},
                {"type": "armor_shred", "tribes": ["red", "water", "ice", "thunder", "metal", "relic", "white"],
                 "chance": 0.28, "cd": 5.0, "dur": 4.0, "val": 0.35},
                {"type": "wave", "chance": 0.30, "cd": 3.5},
            ],
            skill={"type": "aoe_circle", "cd": 7.0, "mult": 2.20, "aoe": 3.0},
            color=(195, 235, 255), weapon="staff", model_tag="elemental_god",
            desc="Mythical | ยิง 3 นัด | เก่ง 7 สี: ตีแรง x3.5, Slow 45%, ลดเกราะ 35%, คลื่นธาตุ | สกิล: ระเบิดธาตุ 220%")
_reg_minion("m_258", "258. จักรกลสังหารอภิมหาประลัย", "Mythical", 18800, 790, 0.75, 2.20, 5.8, 0, 28.0,
            tribes=["metal", "relic", "ai", "alien", "star", "bone", "gold"], proj=4,
            effects=[
                {"type": "armor_shred", "tribes": ["metal", "relic", "ai", "alien", "star", "bone", "gold"],
                 "chance": 0.28, "cd": 5.0, "dur": 4.0, "val": 0.40},
                {"type": "knockback", "tribes": ["metal", "relic", "ai", "alien", "star", "bone", "gold"],
                 "chance": 0.25, "cd": 5.0, "kb": 112.0},
                {"type": "immune_shred", "chance": 0.40, "cd": 8.0, "dur": 4.5},
                {"type": "armor_regen", "chance": 0.45, "interval": 6.0, "dur": 3.0, "val": 380.0},
            ],
            skill={"type": "pierce_shot", "cd": 7.5, "mult": 2.25},
            color=(255, 225, 145), weapon="gatling", model_tag="omega_titan",
            desc="Mythical | ยิง 4 นัด | เก่ง 7 สี: ลดเกราะ 40%, ผลัก 2.8, กันลดเกราะ, ฟื้นเกราะ 380 | สกิล: ปืนใหญ่ 225%")
_reg_minion("m_259", "259. ราชินีอสรพิษพิษนิรันดร์", "Mythical", 14600, 800, 1.05, 3.20, 5.5, 0, 26.0,
            tribes=["water", "gold", "red", "black", "venom", "demon", "zombie"], proj=3,
            effects=[
                {"type": "poison", "tribes": ["water", "gold", "red", "black", "venom", "demon", "zombie"],
                 "chance": 0.30, "cd": 5.0, "dur": 4.5, "dps": 220.0},
                {"type": "slow", "tribes": ["water", "gold", "red", "black", "venom", "demon", "zombie"],
                 "chance": 0.30, "cd": 5.0, "dur": 4.0, "val": 0.45},
                {"type": "immune_poison", "chance": 0.40, "cd": 8.0, "dur": 4.5},
                {"type": "crit", "chance": 0.25, "mult": 1.95},
            ],
            skill={"type": "aoe_poison", "cd": 6.5, "mult": 2.15, "aoe": 2.9},
            color=(65, 225, 135), weapon="staff", model_tag="serpent_queen",
            desc="Mythical | ยิง 3 นัด | เก่ง 7 สี: พิษ 220/วิ 4.5วิ, Slow 45%, กันพิษ, คริ 25% | สกิล: พญางูพิษ 215%")
_reg_minion("m_260", "260. จอมยุทธ์มังกรสวรรค์ไร้พ่าย", "Mythical", 16200, 815, 0.8, 3.85, 2.4, 50, 26.0,
            tribes=["white", "black", "red", "gold", "metal", "king", "aku"],
            effects=[
                {"type": "knockup", "tribes": ["white", "black", "red", "gold", "metal", "king", "aku"], "chance": 0.22,
                 "cd": 6.0, "dur": 1.5},
                {"type": "strong_against", "tribes": ["white", "black", "red", "gold", "metal", "king", "aku"],
                 "chance": 0.28, "cd": 7.0, "dur": 4.0, "val": 0.35},
                {"type": "survive", "chance": 0.35, "cd": 16.0, "dur": 1.5},
                {"type": "armor_burst", "chance": 0.28, "cd": 7.0, "dur": 3.5, "val": 380.0},
            ],
            skill={"type": "wave_slash", "cd": 6.0, "mult": 2.20},
            color=(255, 225, 95), weapon="fist", model_tag="sky_dragon_master",
            desc="Mythical | เก่ง 7 สี: ยกลอย 1.5วิ, ตีแรง+อึด 35%, รอดตาย 1 HP, เกราะ+380 | สกิล: ฝ่ามือมังกร 220%")
_reg_minion("m_261", "261. พลธนูสุริยเทพอัคนี", "Mythical", 14000, 850, 1.15, 3.00, 6.4, 0, 26.0,
            tribes=["ice", "bone", "zombie", "venom", "demon", "aku", "relic"], proj=3,
            effects=[
                {"type": "massive_dmg", "tribes": ["ice", "bone", "zombie", "venom", "demon", "aku", "relic"],
                 "chance": 0.26, "cd": 5.0, "dur": 3.5, "mult": 3.5},
                {"type": "wave", "chance": 0.30, "cd": 3.5},
                {"type": "crit", "chance": 0.26, "mult": 1.95},
                {"type": "immune_slow", "chance": 0.40, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "aoe_bomb", "cd": 6.5, "mult": 2.20, "aoe": 3.0},
            color=(255, 165, 55), weapon="bow", model_tag="apollo_archer",
            desc="Mythical | ยิง 3 นัด | เก่ง 7 สี: ตีแรง x3.5, ศรเพลิงทะลุ, คริ 26%, กัน Slow | สกิล: ฝนเพลิงสุริยะ 220%")
_reg_minion("m_262", "262. ราชันย์เหมันต์นิรันดร์กาล", "Mythical", 16800, 790, 1.2, 2.55, 2.6, 60, 27.0,
            tribes=["red", "water", "ice", "thunder", "demon", "gold", "black"],
            effects=[
                {"type": "slow", "tribes": ["red", "water", "ice", "thunder", "demon", "gold", "black"], "chance": 0.32,
                 "cd": 5.0, "dur": 4.0, "val": 0.50},
                {"type": "resist_tribe", "tribes": ["red", "water", "ice", "thunder", "demon", "gold", "black"],
                 "chance": 0.28, "cd": 8.0, "dur": 4.5, "val": 0.80},
                {"type": "immune_slow", "chance": 0.40, "cd": 8.0, "dur": 4.5},
                {"type": "armor_regen", "chance": 0.42, "interval": 6.0, "dur": 3.0, "val": 360.0},
            ],
            skill={"type": "aoe_slam", "cd": 7.0, "mult": 2.15, "aoe": 2.9},
            color=(145, 235, 255), weapon="greatsword", model_tag="winter_sovereign",
            desc="Mythical | เก่ง 7 สี: Slow 50%, โคตรอึด 80%, กัน Slow, ฟื้นเกราะ 360 | สกิล: ปักดาบแช่แข็ง 215%")
_reg_minion("m_263", "263. มหาปุโรหิตผู้พิพากษาสวรรค์", "Mythical", 14800, 785, 1.15, 2.65, 5.5, 0, 27.0,
            tribes=["god", "demon", "aku", "king", "star", "bone", "zombie"], proj=2,
            effects=[
                {"type": "silence", "tribes": ["god", "demon", "aku", "king", "star", "bone", "zombie"], "chance": 0.26,
                 "cd": 6.0, "dur": 3.5},
                {"type": "stun", "tribes": ["god", "demon", "aku", "king", "star", "bone", "zombie"], "chance": 0.22,
                 "cd": 6.0, "dur": 1.6},
                {"type": "immune_crit", "chance": 0.40, "cd": 8.0, "dur": 4.5},
                {"type": "survive", "chance": 0.35, "cd": 16.0, "dur": 1.5},
            ],
            skill={"type": "aoe_circle", "cd": 7.0, "mult": 2.20, "aoe": 3.0},
            color=(255, 250, 195), weapon="staff", model_tag="judgment_priest",
            desc="Mythical | ยิง 2 นัด | เก่ง 7 สี: ใบ้ 3.5วิ, Stun 1.6วิ, กันคริ, รอดตาย 1 HP | สกิล: เสาแสงพิพากษา 220%")
# ================= minion_system.py (ส่วนที่ 18b / 25) =================
_reg_minion("m_264", "264. พลหอกมังกรจักรวาล", "Mythical", 16400, 835, 1.05, 3.15, 3.2, 30, 27.0,
            tribes=["star", "alien", "ai", "god", "king", "aku", "metal"],
            effects=[
                {"type": "strong_against", "tribes": ["star", "alien", "ai", "god", "king", "aku", "metal"],
                 "chance": 0.28, "cd": 7.0, "dur": 4.0, "val": 0.35},
                {"type": "knockback", "tribes": ["star", "alien", "ai", "god", "king", "aku", "metal"], "chance": 0.25,
                 "cd": 5.0, "kb": 112.0},
                {"type": "wave", "chance": 0.32, "cd": 3.5},
                {"type": "immune_warp", "chance": 0.40, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "dash_slash", "cd": 6.5, "mult": 2.20},
            color=(175, 125, 255), weapon="spear", model_tag="cosmic_dragon",
            desc="Mythical | เก่ง 7 สี: ตีแรง+อึด 35%, ผลัก 2.8, คลื่นจักรวาล, กันวาร์ป | สกิล: พุ่งแทงทะลวง 220%")
_reg_minion("m_265", "265. พลซุ่มยิงปฏิสสาร", "Mythical", 13900, 920, 1.35, 2.80, 6.5, 0, 27.0,
            tribes=["alien", "star", "ai", "metal", "relic", "gold", "white"],
            effects=[
                {"type": "massive_dmg", "tribes": ["alien", "star", "ai", "metal", "relic", "gold", "white"],
                 "chance": 0.26, "cd": 5.0, "dur": 3.5, "mult": 3.5},
                {"type": "armor_shred", "tribes": ["alien", "star", "ai", "metal", "relic", "gold", "white"],
                 "chance": 0.28, "cd": 5.0, "dur": 4.0, "val": 0.40},
                {"type": "crit", "chance": 0.26, "mult": 2.00},
                {"type": "immune_weaken", "chance": 0.40, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "pierce_shot", "cd": 7.5, "mult": 2.30},
            color=(145, 95, 225), weapon="sniper", model_tag="antimatter_sniper",
            desc="Mythical | ระยะไกล 6.5 | เก่ง 7 สี: ตีแรง x3.5, ลดเกราะ 40%, คริ 26% (200%), กันลดดาเมจ | สกิล: 230%")
_reg_minion("m_266", "266. ราชันย์ปีศาจโลหิตบรรพกาล", "Mythical", 17500, 870, 1.15, 2.85, 2.7, 60, 27.0,
            tribes=["white", "gold", "god", "king", "water", "ice", "metal"],
            effects=[
                {"type": "massive_dmg", "tribes": ["white", "gold", "god", "king", "water", "ice", "metal"],
                 "chance": 0.26, "cd": 5.0, "dur": 3.5, "mult": 3.5},
                {"type": "poison", "tribes": ["white", "gold", "god", "king", "water", "ice", "metal"], "chance": 0.28,
                 "cd": 5.0, "dur": 4.0, "dps": 210.0},
                {"type": "low_hp_atk", "chance": 0.42, "hp_pct": 0.50, "cd": 10.0, "dur": 4.5, "val": 0.55},
                {"type": "survive", "chance": 0.35, "cd": 16.0, "dur": 1.5},
            ],
            skill={"type": "wave_slash", "cd": 6.5, "mult": 2.20},
            color=(195, 35, 55), weapon="greatsword", model_tag="blood_demon_king",
            desc="Mythical | เก่ง 7 สี: ตีแรง x3.5, พิษ 210/วิ, HP<50% ATK+55%, รอดตาย 1 HP | สกิล: คลื่นโลหิต 220%")
_reg_minion("m_267", "267. เทพเจ้าแห่งสงครามและการพิชิต", "Mythical", 18000, 880, 1.2, 2.75, 2.6, 60, 28.0,
            tribes=["black", "red", "gold", "metal", "demon", "king", "aku"],
            effects=[
                {"type": "strong_against", "tribes": ["black", "red", "gold", "metal", "demon", "king", "aku"],
                 "chance": 0.28, "cd": 7.0, "dur": 4.0, "val": 0.35},
                {"type": "knockup", "tribes": ["black", "red", "gold", "metal", "demon", "king", "aku"], "chance": 0.22,
                 "cd": 6.0, "dur": 1.5},
                {"type": "immune_stun", "chance": 0.40, "cd": 8.0, "dur": 4.5},
                {"type": "armor_burst", "chance": 0.28, "cd": 7.0, "dur": 3.5, "val": 400.0},
            ],
            skill={"type": "aoe_slam", "cd": 6.5, "mult": 2.25, "aoe": 3.0},
            color=(235, 165, 65), weapon="greatsword", model_tag="war_god",
            desc="Mythical | เก่ง 7 สี: ตีแรง+อึด 35%, ยกลอย 1.5วิ, กัน Stun, เกราะ+400 | สกิล: กระโดดทุบสงคราม 225%")
_reg_minion("m_268", "268. มหาจอมเวทแห่งความว่างเปล่า", "Mythical", 14300, 825, 1.15, 2.65, 6.0, 0, 27.0,
            tribes=["god", "star", "alien", "ai", "venom", "king", "aku"], proj=2,
            effects=[
                {"type": "warp", "tribes": ["god", "star", "alien", "ai", "venom", "king", "aku"], "chance": 0.20,
                 "cd": 7.0, "dist": 120.0},
                {"type": "silence", "tribes": ["god", "star", "alien", "ai", "venom", "king", "aku"], "chance": 0.26,
                 "cd": 6.0, "dur": 3.5},
                {"type": "armor_shred", "tribes": ["god", "star", "alien", "ai", "venom", "king", "aku"],
                 "chance": 0.28, "cd": 5.0, "dur": 4.0, "val": 0.35},
                {"type": "immune_warp", "chance": 0.40, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "aoe_circle", "cd": 7.0, "mult": 2.20, "aoe": 3.0},
            color=(125, 55, 185), weapon="staff", model_tag="void_archmage",
            desc="Mythical | ยิง 2 นัด | เก่ง 7 สี: วาร์ปถอย 3, ใบ้, ลดเกราะ 35%, กันวาร์ป | สกิล: หลุมดำมิติ 220%")
_reg_minion("m_269", "269. ราชันย์ซามูไรวิญญาณเทพ", "Mythical", 15600, 855, 0.95, 3.45, 2.8, 70, 27.0,
            tribes=["bone", "zombie", "demon", "aku", "venom", "white", "black"],
            effects=[
                {"type": "massive_dmg", "tribes": ["bone", "zombie", "demon", "aku", "venom", "white", "black"],
                 "chance": 0.26, "cd": 5.0, "dur": 3.5, "mult": 3.5},
                {"type": "wave", "chance": 0.34, "cd": 3.5},
                {"type": "crit", "chance": 0.28, "mult": 2.00},
                {"type": "survive", "chance": 0.35, "cd": 16.0, "dur": 1.5},
            ],
            skill={"type": "wave_slash", "cd": 6.0, "mult": 2.25},
            color=(215, 235, 255), weapon="katana", model_tag="deity_samurai",
            desc="Mythical | เก่ง 7 สี: ตีแรง x3.5, คลื่นวิญญาณเทพ 34%, คริ 28% (200%), รอดตาย 1 HP | สกิล: 225% ATK")
_reg_minion("m_270", "270. มหาเทพผู้พิทักษ์ปฐพี", "Mythical", 19200, 740, 1.35, 2.05, 2.5, 55, 28.0,
            tribes=["thunder", "metal", "relic", "red", "ice", "water", "alien"],
            effects=[
                {"type": "resist_tribe", "tribes": ["thunder", "metal", "relic", "red", "ice", "water", "alien"],
                 "chance": 0.28, "cd": 8.0, "dur": 4.5, "val": 0.80},
                {"type": "knockup", "tribes": ["thunder", "metal", "relic", "red", "ice", "water", "alien"],
                 "chance": 0.22, "cd": 6.0, "dur": 1.5},
                {"type": "immune_stun", "chance": 0.40, "cd": 8.0, "dur": 4.5},
                {"type": "armor_regen", "chance": 0.45, "interval": 6.0, "dur": 3.0, "val": 420.0},
            ],
            skill={"type": "aoe_slam", "cd": 7.5, "mult": 2.10, "aoe": 3.0},
            color=(95, 195, 135), weapon="hammer", model_tag="gaia_god",
            desc="Mythical | เก่ง 7 สี: โคตรอึด 80%, ยกลอย 1.5วิ, กัน Stun, ฟื้นเกราะ 420 | สกิล: ค้อนปฐพีแผ่นดินแยก 210%")
# ================= minion_system.py (ส่วนที่ 19a / 25) =================
_reg_minion("m_271", "271. เทพธิดาแห่งแสงและปาฏิหาริย์", "Mythical", 15000, 790, 1.15, 2.75, 5.8, 0, 27.0,
            tribes=["demon", "bone", "zombie", "aku", "venom", "black", "star"], proj=2,
            effects=[
                {"type": "massive_dmg", "tribes": ["demon", "bone", "zombie", "aku", "venom", "black", "star"],
                 "chance": 0.26, "cd": 5.0, "dur": 3.5, "mult": 3.5},
                {"type": "silence", "tribes": ["demon", "bone", "zombie", "aku", "venom", "black", "star"],
                 "chance": 0.26, "cd": 6.0, "dur": 3.5},
                {"type": "immune_poison", "chance": 0.40, "cd": 8.0, "dur": 4.5},
                {"type": "survive", "chance": 0.35, "cd": 16.0, "dur": 1.5},
            ],
            skill={"type": "aoe_circle", "cd": 7.0, "mult": 2.20, "aoe": 3.0},
            color=(255, 245, 195), weapon="staff", model_tag="light_goddess",
            desc="Mythical | ยิง 2 นัด | เก่ง 7 สี: ตีแรง x3.5, ใบ้ 3.5วิ, กันพิษ, รอดตาย 1 HP | สกิล: ลำแสงปาฏิหาริย์ 220%")
_reg_minion("m_272", "272. จักรพรรดิมังกรเหมันต์บรรพกาล", "Mythical", 17000, 810, 1.15, 2.80, 2.8, 65, 27.0,
            tribes=["red", "water", "ice", "thunder", "metal", "relic", "gold"],
            effects=[
                {"type": "slow", "tribes": ["red", "water", "ice", "thunder", "metal", "relic", "gold"], "chance": 0.32,
                 "cd": 5.0, "dur": 4.0, "val": 0.50},
                {"type": "armor_shred", "tribes": ["red", "water", "ice", "thunder", "metal", "relic", "gold"],
                 "chance": 0.28, "cd": 5.0, "dur": 4.0, "val": 0.35},
                {"type": "wave", "chance": 0.32, "cd": 3.5},
                {"type": "immune_slow", "chance": 0.40, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "wave_slash", "cd": 6.5, "mult": 2.20},
            color=(135, 225, 255), weapon="greatsword", model_tag="frost_dragon",
            desc="Mythical | เก่ง 7 สี: Slow 50%, ลดเกราะ 35%, คลื่นมังกรเหมันต์, กัน Slow | สกิล: แช่แข็งแนวหน้า 220%")
_reg_minion("m_273", "273. มือสังหารเงาจักรพรรดิ", "Mythical", 14500, 860, 0.8, 4.50, 2.3, 45, 27.0,
            tribes=["god", "king", "aku", "star", "alien", "ai", "venom"],
            effects=[
                {"type": "strong_against", "tribes": ["god", "king", "aku", "star", "alien", "ai", "venom"],
                 "chance": 0.28, "cd": 7.0, "dur": 4.0, "val": 0.35},
                {"type": "silence", "tribes": ["god", "king", "aku", "star", "alien", "ai", "venom"], "chance": 0.26,
                 "cd": 6.0, "dur": 3.5},
                {"type": "crit", "chance": 0.28, "mult": 2.00},
                {"type": "survive", "chance": 0.35, "cd": 16.0, "dur": 1.5},
            ],
            skill={"type": "multi_thrust", "cd": 5.5, "mult": 2.25},
            color=(95, 85, 115), weapon="dual_sword", model_tag="imperial_assassin",
            desc="Mythical | เก่ง 7 สี: ตีแรง+อึด 35%, ใบ้ 3.5วิ, คริ 28% (200%), รอดตาย 1 HP | สกิล: ฟันเงา 6 ครั้ง 225%")
_reg_minion("m_274", "274. เทพเจ้าแห่งสายฟ้าและพายุ", "Mythical", 16000, 845, 1.05, 3.20, 5.9, 0, 27.0,
            tribes=["water", "metal", "ai", "alien", "thunder", "zombie", "bone"], proj=3,
            effects=[
                {"type": "stun", "tribes": ["water", "metal", "ai", "alien", "thunder", "zombie", "bone"],
                 "chance": 0.22, "cd": 6.0, "dur": 1.6},
                {"type": "massive_dmg", "tribes": ["water", "metal", "ai", "alien", "thunder", "zombie", "bone"],
                 "chance": 0.26, "cd": 5.0, "dur": 3.5, "mult": 3.5},
                {"type": "wave", "chance": 0.32, "cd": 3.5},
                {"type": "immune_stun", "chance": 0.40, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "aoe_circle", "cd": 6.5, "mult": 2.25, "aoe": 3.0},
            color=(250, 220, 75), weapon="staff", model_tag="storm_god",
            desc="Mythical | ยิง 3 นัด | เก่ง 7 สี: Stun 1.6วิ, ตีแรง x3.5, คลื่นสายฟ้า, กัน Stun | สกิล: พายุสายฟ้า 225%")
_reg_minion("m_275", "275. ราชันย์จักรกลเทพเจ้า", "Mythical", 18500, 820, 0.8, 2.40, 6.0, 0, 28.0,
            tribes=["metal", "relic", "ai", "alien", "star", "god", "aku"], proj=4,
            effects=[
                {"type": "armor_shred", "tribes": ["metal", "relic", "ai", "alien", "star", "god", "aku"],
                 "chance": 0.28, "cd": 5.0, "dur": 4.0, "val": 0.40},
                {"type": "strong_against", "tribes": ["metal", "relic", "ai", "alien", "star", "god", "aku"],
                 "chance": 0.28, "cd": 7.0, "dur": 4.0, "val": 0.35},
                {"type": "immune_shred", "chance": 0.40, "cd": 8.0, "dur": 4.5},
                {"type": "armor_regen", "chance": 0.45, "interval": 6.0, "dur": 3.0, "val": 400.0},
            ],
            skill={"type": "pierce_shot", "cd": 7.0, "mult": 2.25},
            color=(250, 235, 175), weapon="gatling", model_tag="mecha_deity",
            desc="Mythical | ยิง 4 นัด | เก่ง 7 สี: ลดเกราะ 40%, ตีแรง+อึด 35%, กันลดเกราะ, ฟื้นเกราะ 400 | สกิล: 225%")
_reg_minion("m_276", "276. มหาเทพมังกรทองคำบรรพกาล", "Mythical", 18200, 880, 1.05, 3.10, 2.9, 70, 28.0,
            tribes=["white", "black", "red", "gold", "metal", "god", "king", "aku"],
            effects=[
                {"type": "massive_dmg", "tribes": ["white", "black", "red", "gold", "metal", "god", "king", "aku"],
                 "chance": 0.28, "cd": 5.0, "dur": 4.0, "mult": 3.5},
                {"type": "strong_against", "tribes": ["white", "black", "red", "gold", "metal", "god", "king", "aku"],
                 "chance": 0.28, "cd": 7.0, "dur": 4.0, "val": 0.35},
                {"type": "wave", "chance": 0.34, "cd": 3.5},
                {"type": "immune_stun", "chance": 0.40, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "wave_slash", "cd": 6.0, "mult": 2.30},
            color=(255, 215, 55), weapon="greatsword", model_tag="golden_dragon_god",
            desc="Mythical | เก่ง 8 สี: ตีแรง x3.5, ตีแรง+อึด 35%, คลื่นมังกรทอง, กัน Stun | สกิล: คลื่นมังกรทอง 230%")
_reg_minion("m_277", "277. ราชินีแห่งดวงดาวและเอกภพ", "Mythical", 15200, 860, 1.1, 2.90, 6.4, 0, 28.0,
            tribes=["star", "alien", "ai", "god", "king", "aku", "venom", "relic"], proj=3,
            effects=[
                {"type": "slow", "tribes": ["star", "alien", "ai", "god", "king", "aku", "venom", "relic"],
                 "chance": 0.32, "cd": 5.0, "dur": 4.0, "val": 0.50},
                {"type": "warp", "tribes": ["star", "alien", "ai", "god", "king", "aku", "venom", "relic"],
                 "chance": 0.22, "cd": 7.0, "dist": 120.0},
                {"type": "silence", "tribes": ["star", "alien", "ai", "god", "king", "aku", "venom", "relic"],
                 "chance": 0.28, "cd": 6.0, "dur": 3.5},
                {"type": "immune_warp", "chance": 0.40, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "aoe_circle", "cd": 6.5, "mult": 2.30, "aoe": 3.2},
            color=(165, 135, 255), weapon="staff", model_tag="star_empress",
            desc="Mythical | ยิง 3 นัด | เก่ง 8 สี: Slow 50%, วาร์ปถอย 3, ใบ้, กันวาร์ป | สกิล: ซูเปอร์โนวา 230%")
# ================= minion_system.py (ส่วนที่ 19b / 25) =================
_reg_minion("m_278", "278. จอมอสูรบรรพกาลกลืนกินสวรรค์", "Mythical", 18600, 940, 1.2, 2.75, 2.8, 65, 29.0,
            tribes=["god", "king", "aku", "white", "gold", "metal", "ice", "water"],
            effects=[
                {"type": "massive_dmg", "tribes": ["god", "king", "aku", "white", "gold", "metal", "ice", "water"],
                 "chance": 0.28, "cd": 5.0, "dur": 4.0, "mult": 3.5},
                {"type": "armor_shred", "tribes": ["god", "king", "aku", "white", "gold", "metal", "ice", "water"],
                 "chance": 0.28, "cd": 5.0, "dur": 4.0, "val": 0.40},
                {"type": "low_hp_atk", "chance": 0.45, "hp_pct": 0.50, "cd": 10.0, "dur": 4.5, "val": 0.60},
                {"type": "survive", "chance": 0.38, "cd": 16.0, "dur": 1.5},
            ],
            skill={"type": "aoe_slam", "cd": 6.0, "mult": 2.35, "aoe": 3.1},
            color=(185, 35, 55), weapon="greatsword", model_tag="primordial_fiend",
            desc="Mythical | เก่ง 8 สี: ตีแรง x3.5, ลดเกราะ 40%, HP<50% ATK+60%, รอดตาย 1 HP | สกิล: กลืนกินสวรรค์ 235%")
_reg_minion("m_279", "279. ปราการเทพเจ้าอมตะนิรันดร์กาล", "Mythical", 20000, 760, 1.3, 2.10, 2.5, 55, 30.0,
            tribes=["aku", "demon", "king", "god", "thunder", "metal", "red", "venom"],
            effects=[
                {"type": "resist_tribe", "tribes": ["aku", "demon", "king", "god", "thunder", "metal", "red", "venom"],
                 "chance": 0.30, "cd": 8.0, "dur": 4.5, "val": 0.80},
                {"type": "immune_shred", "chance": 0.42, "cd": 8.0, "dur": 4.5},
                {"type": "immune_weaken", "chance": 0.42, "cd": 8.0, "dur": 4.5},
                {"type": "armor_regen", "chance": 0.48, "interval": 6.0, "dur": 3.0, "val": 500.0},
            ],
            skill={"type": "shield_bash", "cd": 7.0, "mult": 2.15, "kb": 110.0},
            color=(255, 245, 205), weapon="shield", model_tag="immortal_citadel",
            desc="Mythical | HP 20,000 | เก่ง 8 สี: โคตรอึด 80%, กันลดเกราะ+ลดดาเมจ, ฟื้นเกราะ 500 | สกิล: โล่อมตะ 215%")
_reg_minion("m_280", "280. จักรพรรดิเงาผู้พิชิตความตาย", "Mythical", 15800, 900, 0.8, 4.75, 2.5, 55, 28.0,
            tribes=["god", "star", "king", "aku", "bone", "zombie", "demon", "venom"],
            effects=[
                {"type": "massive_dmg", "tribes": ["god", "star", "king", "aku", "bone", "zombie", "demon", "venom"],
                 "chance": 0.28, "cd": 5.0, "dur": 4.0, "mult": 3.5},
                {"type": "silence", "tribes": ["god", "star", "king", "aku", "bone", "zombie", "demon", "venom"],
                 "chance": 0.28, "cd": 6.0, "dur": 3.5},
                {"type": "crit", "chance": 0.30, "mult": 2.10},
                {"type": "survive", "chance": 0.38, "cd": 16.0, "dur": 1.5},
            ],
            skill={"type": "multi_thrust", "cd": 5.5, "mult": 2.35},
            color=(125, 65, 175), weapon="dual_sword", model_tag="shadow_emperor",
            desc="Mythical | เก่ง 8 สี: ตีแรง x3.5, ใบ้ 3.5วิ, คริ 30% (210%), รอดตาย 1 HP | สกิล: ฟันเงา 7 ครั้ง 235%")
_reg_minion("m_281", "281. เทพเจ้าแห่งสายฟ้าและการพิพากษา", "Mythical", 17000, 890, 1.0, 3.45, 2.9, 70, 28.0,
            tribes=["water", "metal", "ai", "alien", "thunder", "relic", "gold", "king"],
            effects=[
                {"type": "stun", "tribes": ["water", "metal", "ai", "alien", "thunder", "relic", "gold", "king"],
                 "chance": 0.24, "cd": 6.0, "dur": 1.6},
                {"type": "strong_against",
                 "tribes": ["water", "metal", "ai", "alien", "thunder", "relic", "gold", "king"], "chance": 0.28,
                 "cd": 7.0, "dur": 4.0, "val": 0.35},
                {"type": "wave", "chance": 0.34, "cd": 3.5},
                {"type": "immune_stun", "chance": 0.42, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "aoe_circle", "cd": 6.0, "mult": 2.30, "aoe": 3.1},
            color=(255, 225, 85), weapon="spear", model_tag="judgment_thunder",
            desc="Mythical | เก่ง 8 สี: Stun 1.6วิ, ตีแรง+อึด 35%, คลื่นสายฟ้า, กัน Stun | สกิล: สายฟ้าพิพากษา 230%")
_reg_minion("m_282", "282. มหาจอมเวทผู้สร้างสรรพสิ่ง", "Mythical", 15500, 875, 1.15, 2.80, 6.3, 0, 28.0,
            tribes=["white", "black", "red", "water", "ice", "thunder", "metal", "relic"], proj=3,
            effects=[
                {"type": "massive_dmg",
                 "tribes": ["white", "black", "red", "water", "ice", "thunder", "metal", "relic"], "chance": 0.28,
                 "cd": 5.0, "dur": 4.0, "mult": 3.5},
                {"type": "armor_shred",
                 "tribes": ["white", "black", "red", "water", "ice", "thunder", "metal", "relic"], "chance": 0.28,
                 "cd": 5.0, "dur": 4.0, "val": 0.40},
                {"type": "wave", "chance": 0.32, "cd": 3.5},
                {"type": "immune_crit", "chance": 0.42, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "aoe_circle", "cd": 6.5, "mult": 2.30, "aoe": 3.2},
            color=(245, 240, 205), weapon="staff", model_tag="creation_archmage",
            desc="Mythical | ยิง 3 นัด | เก่ง 8 สี: ตีแรง x3.5, ลดเกราะ 40%, คลื่นปฐมกาล, กันคริ | สกิล: ระเบิดสรรพสิ่ง 230%")
_reg_minion("m_283", "283. พลซุ่มยิงทำลายล้างจักรวาล", "Mythical", 14800, 980, 1.35, 2.95, 6.5, 0, 29.0,
            tribes=["alien", "star", "ai", "metal", "relic", "gold", "king", "aku"],
            effects=[
                {"type": "massive_dmg", "tribes": ["alien", "star", "ai", "metal", "relic", "gold", "king", "aku"],
                 "chance": 0.28, "cd": 5.0, "dur": 4.0, "mult": 3.5},
                {"type": "armor_shred", "tribes": ["alien", "star", "ai", "metal", "relic", "gold", "king", "aku"],
                 "chance": 0.28, "cd": 5.0, "dur": 4.0, "val": 0.40},
                {"type": "crit", "chance": 0.28, "mult": 2.10},
                {"type": "immune_weaken", "chance": 0.42, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "pierce_shot", "cd": 7.0, "mult": 2.40},
            color=(250, 205, 85), weapon="sniper", model_tag="universe_sniper",
            desc="Mythical | ระยะไกล 6.5 | เก่ง 8 สี: ตีแรง x3.5, ลดเกราะ 40%, คริ 28% (210%), กันลดดาเมจ | สกิล: 240%")
_reg_minion("m_284", "284. ราชินีพิษมรณะบรรพกาล", "Mythical", 15600, 850, 1.05, 3.30, 5.8, 0, 28.0,
            tribes=["water", "gold", "red", "black", "venom", "demon", "zombie", "bone"], proj=3,
            effects=[
                {"type": "poison", "tribes": ["water", "gold", "red", "black", "venom", "demon", "zombie", "bone"],
                 "chance": 0.32, "cd": 5.0, "dur": 4.5, "dps": 260.0},
                {"type": "slow", "tribes": ["water", "gold", "red", "black", "venom", "demon", "zombie", "bone"],
                 "chance": 0.32, "cd": 5.0, "dur": 4.0, "val": 0.50},
                {"type": "immune_poison", "chance": 0.42, "cd": 8.0, "dur": 4.5},
                {"type": "crit", "chance": 0.26, "mult": 2.00},
            ],
            skill={"type": "aoe_poison", "cd": 6.5, "mult": 2.25, "aoe": 3.1},
            color=(65, 225, 135), weapon="staff", model_tag="toxin_empress",
            desc="Mythical | ยิง 3 นัด | เก่ง 8 สี: พิษ 260/วิ 4.5วิ, Slow 50%, กันพิษ, คริ 26% | สกิล: คลื่นพิษ 225%")
_reg_minion("m_285", "285. ราชันย์นักสู้เทพมังกร", "Mythical", 17800, 875, 0.8, 4.10, 2.5, 55, 28.0,
            tribes=["white", "black", "red", "gold", "metal", "king", "aku", "god"],
            effects=[
                {"type": "knockup", "tribes": ["white", "black", "red", "gold", "metal", "king", "aku", "god"],
                 "chance": 0.24, "cd": 6.0, "dur": 1.5},
                {"type": "strong_against", "tribes": ["white", "black", "red", "gold", "metal", "king", "aku", "god"],
                 "chance": 0.28, "cd": 7.0, "dur": 4.0, "val": 0.35},
                {"type": "survive", "chance": 0.38, "cd": 16.0, "dur": 1.5},
                {"type": "armor_burst", "chance": 0.30, "cd": 7.0, "dur": 3.5, "val": 450.0},
            ],
            skill={"type": "multi_thrust", "cd": 6.0, "mult": 2.35},
            color=(255, 220, 85), weapon="fist", model_tag="dragon_god_martial",
            desc="Mythical | เก่ง 8 สี: ยกลอย, ตีแรง+อึด 35%, รอดตาย 1 HP, เกราะ+450 | สกิล: หมัดเทพมังกร 8 จังหวะ 235%")
# ================= minion_system.py (ส่วนที่ 20a / 25) =================
_reg_minion("m_286", "286. มหาเทพแห่งการพิพากษาและแสงสว่าง", "Mythical", 16500, 860, 1.1, 2.90, 6.1, 0, 29.0,
            tribes=["demon", "bone", "zombie", "aku", "venom", "black", "star", "king"], proj=3,
            effects=[
                {"type": "massive_dmg", "tribes": ["demon", "bone", "zombie", "aku", "venom", "black", "star", "king"],
                 "chance": 0.28, "cd": 5.0, "dur": 4.0, "mult": 3.5},
                {"type": "silence", "tribes": ["demon", "bone", "zombie", "aku", "venom", "black", "star", "king"],
                 "chance": 0.28, "cd": 6.0, "dur": 3.5},
                {"type": "stun", "tribes": ["demon", "bone", "zombie", "aku", "venom", "black", "star", "king"],
                 "chance": 0.22, "cd": 6.0, "dur": 1.6},
                {"type": "immune_crit", "chance": 0.42, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "aoe_circle", "cd": 6.5, "mult": 2.30, "aoe": 3.2},
            color=(255, 245, 185), weapon="staff", model_tag="supreme_light_god",
            desc="Mythical | ยิง 3 นัด | เก่ง 8 สี: ตีแรง x3.5, ใบ้, Stun 1.6วิ, กันคริ | สกิล: ลำแสงพิพากษา 230%")
_reg_minion("m_287", "287. จักรพรรดิซามูไรผ่าจักรวาล", "Mythical", 16800, 920, 0.95, 3.70, 3.0, 75, 29.0,
            tribes=["white", "black", "red", "gold", "metal", "god", "demon", "aku"],
            effects=[
                {"type": "massive_dmg", "tribes": ["white", "black", "red", "gold", "metal", "god", "demon", "aku"],
                 "chance": 0.28, "cd": 5.0, "dur": 4.0, "mult": 3.5},
                {"type": "wave", "chance": 0.36, "cd": 3.5},
                {"type": "crit", "chance": 0.30, "mult": 2.10},
                {"type": "survive", "chance": 0.38, "cd": 16.0, "dur": 1.5},
            ],
            skill={"type": "wave_slash", "cd": 6.0, "mult": 2.35},
            color=(235, 185, 255), weapon="katana", model_tag="universe_samurai",
            desc="Mythical | เก่ง 8 สี: ตีแรง x3.5, คลื่นผ่าจักรวาล 36%, คริ 30% (210%), รอดตาย 1 HP | สกิล: 235%")
_reg_minion("m_288", "288. จักรกลเทพเจ้าอภิมหาทำลายล้าง", "Mythical", 19600, 880, 0.75, 2.50, 6.2, 0, 30.0,
            tribes=["metal", "relic", "ai", "alien", "star", "gold", "bone", "zombie"], proj=4,
            effects=[
                {"type": "armor_shred", "tribes": ["metal", "relic", "ai", "alien", "star", "gold", "bone", "zombie"],
                 "chance": 0.28, "cd": 5.0, "dur": 4.0, "val": 0.40},
                {"type": "knockback", "tribes": ["metal", "relic", "ai", "alien", "star", "gold", "bone", "zombie"],
                 "chance": 0.26, "cd": 5.0, "kb": 120.0},
                {"type": "immune_shred", "chance": 0.42, "cd": 8.0, "dur": 4.5},
                {"type": "armor_regen", "chance": 0.48, "interval": 6.0, "dur": 3.0, "val": 480.0},
            ],
            skill={"type": "pierce_shot", "cd": 7.0, "mult": 2.35},
            color=(255, 235, 175), weapon="gatling", model_tag="ultimate_mecha",
            desc="Mythical | ยิง 4 นัด | เก่ง 8 สี: ลดเกราะ 40%, ผลัก 3, กันลดเกราะ, ฟื้นเกราะ 480 | สกิล: ปืนใหญ่ 235%")
_reg_minion("m_289", "289. ราชันย์มังกรเหมันต์และวารีนิรันดร์", "Mythical", 18400, 850, 1.1, 2.95, 2.9, 65, 29.0,
            tribes=["red", "water", "ice", "thunder", "demon", "metal", "relic", "white"],
            effects=[
                {"type": "slow", "tribes": ["red", "water", "ice", "thunder", "demon", "metal", "relic", "white"],
                 "chance": 0.32, "cd": 5.0, "dur": 4.0, "val": 0.50},
                {"type": "resist_tribe",
                 "tribes": ["red", "water", "ice", "thunder", "demon", "metal", "relic", "white"], "chance": 0.30,
                 "cd": 8.0, "dur": 4.5, "val": 0.80},
                {"type": "immune_slow", "chance": 0.42, "cd": 8.0, "dur": 4.5},
                {"type": "armor_regen", "chance": 0.45, "interval": 6.0, "dur": 3.0, "val": 450.0},
            ],
            skill={"type": "wave_slash", "cd": 6.5, "mult": 2.30},
            color=(95, 215, 255), weapon="trident", model_tag="tide_dragon",
            desc="Mythical | เก่ง 8 สี: Slow 50%, โคตรอึด 80%, กัน Slow, ฟื้นเกราะ 450 | สกิล: สึนามิน้ำแข็งยักษ์ 230%")
_reg_minion("m_290", "290. เทพธิดาแห่งโชคชะตาและการทำลายล้าง", "Mythical", 15800, 910, 1.15, 2.95, 6.4, 0, 29.0,
            tribes=["god", "star", "king", "aku", "demon", "alien", "ai", "venom"], proj=3,
            effects=[
                {"type": "massive_dmg", "tribes": ["god", "star", "king", "aku", "demon", "alien", "ai", "venom"],
                 "chance": 0.28, "cd": 5.0, "dur": 4.0, "mult": 3.5},
                {"type": "silence", "tribes": ["god", "star", "king", "aku", "demon", "alien", "ai", "venom"],
                 "chance": 0.28, "cd": 6.0, "dur": 3.5},
                {"type": "crit", "chance": 0.28, "mult": 2.10},
                {"type": "immune_warp", "chance": 0.42, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "aoe_circle", "cd": 6.5, "mult": 2.35, "aoe": 3.2},
            color=(215, 165, 95), weapon="staff", model_tag="fate_goddess",
            desc="Mythical | ยิง 3 นัด | เก่ง 8 สี: ตีแรง x3.5, ใบ้ 3.5วิ, คริ 28% (210%), กันวาร์ป | สกิล: วงล้อโชคชะตา 235%")
_reg_minion("m_291", "291. มหาขุนพลสวรรค์ผู้พิชิตทุกเผ่าพันธุ์", "Mythical", 18800, 930, 1.1, 3.15, 2.9, 70, 29.0,
            tribes=["white", "black", "red", "gold", "demon", "bone", "zombie", "god", "king"],
            effects=[
                {"type": "strong_against",
                 "tribes": ["white", "black", "red", "gold", "demon", "bone", "zombie", "god", "king"], "chance": 0.30,
                 "cd": 7.0, "dur": 4.0, "val": 0.35},
                {"type": "knockup",
                 "tribes": ["white", "black", "red", "gold", "demon", "bone", "zombie", "god", "king"], "chance": 0.24,
                 "cd": 6.0, "dur": 1.5},
                {"type": "wave", "chance": 0.35, "cd": 3.5},
                {"type": "immune_stun", "chance": 0.42, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "aoe_slam", "cd": 6.0, "mult": 2.35, "aoe": 3.2},
            color=(255, 225, 105), weapon="greatsword", model_tag="celestial_conqueror",
            desc="Mythical | เก่ง 9 สี: ตีแรง+อึด 35%, ยกลอย 1.5วิ, คลื่นสวรรค์, กัน Stun | สกิล: ฟาดคลื่นแสงพิชิต 235%")
_reg_minion("m_292", "292. ราชันย์อสูรบรรพกาลแห่งความมืดมิด", "Mythical", 19000, 960, 1.15, 2.95, 2.9, 70, 30.0,
            tribes=["white", "gold", "god", "king", "star", "water", "ice", "metal", "relic"],
            effects=[
                {"type": "massive_dmg",
                 "tribes": ["white", "gold", "god", "king", "star", "water", "ice", "metal", "relic"], "chance": 0.28,
                 "cd": 5.0, "dur": 4.0, "mult": 3.5},
                {"type": "armor_shred",
                 "tribes": ["white", "gold", "god", "king", "star", "water", "ice", "metal", "relic"], "chance": 0.28,
                 "cd": 5.0, "dur": 4.0, "val": 0.40},
                {"type": "low_hp_atk", "chance": 0.45, "hp_pct": 0.50, "cd": 10.0, "dur": 4.5, "val": 0.60},
                {"type": "survive", "chance": 0.40, "cd": 16.0, "dur": 1.5},
            ],
            skill={"type": "wave_slash", "cd": 6.0, "mult": 2.40},
            color=(135, 35, 75), weapon="greatsword", model_tag="darkness_overlord",
            desc="Mythical | เก่ง 9 สี: ตีแรง x3.5, ลดเกราะ 40%, HP<50% ATK+60%, รอดตาย 1 HP | สกิล: คลื่นอสูรกลืนกิน 240%")
_reg_minion("m_293", "293. เทพธิดาแห่งปฐมกาลและนิรันดร", "Mythical", 16600, 900, 1.1, 3.00, 6.4, 0, 30.0,
            tribes=["demon", "bone", "zombie", "aku", "venom", "black", "star", "alien", "ai"], proj=3,
            effects=[
                {"type": "massive_dmg",
                 "tribes": ["demon", "bone", "zombie", "aku", "venom", "black", "star", "alien", "ai"], "chance": 0.28,
                 "cd": 5.0, "dur": 4.0, "mult": 3.5},
                {"type": "silence",
                 "tribes": ["demon", "bone", "zombie", "aku", "venom", "black", "star", "alien", "ai"], "chance": 0.28,
                 "cd": 6.0, "dur": 3.5},
                {"type": "slow", "tribes": ["demon", "bone", "zombie", "aku", "venom", "black", "star", "alien", "ai"],
                 "chance": 0.32, "cd": 5.0, "dur": 4.0, "val": 0.50},
                {"type": "immune_poison", "chance": 0.45, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "aoe_circle", "cd": 6.5, "mult": 2.35, "aoe": 3.3},
            color=(255, 250, 215), weapon="staff", model_tag="genesis_goddess",
            desc="Mythical | ยิง 3 นัด | เก่ง 9 สี: ตีแรง x3.5, ใบ้, Slow 50%, กันพิษ | สกิล: แสงปฐมกาลชำระล้าง 235%")
# ================= minion_system.py (ส่วนที่ 20b / 25) =================
_reg_minion("m_294", "294. มหาปราการจักรวาลไร้เทียมทาน", "Mythical", 20000, 820, 1.25, 2.25, 2.6, 60, 30.0,
            tribes=["aku", "demon", "king", "god", "star", "thunder", "metal", "red", "venom"],
            effects=[
                {"type": "resist_tribe",
                 "tribes": ["aku", "demon", "king", "god", "star", "thunder", "metal", "red", "venom"], "chance": 0.30,
                 "cd": 8.0, "dur": 4.5, "val": 0.80},
                {"type": "immune_shred", "chance": 0.45, "cd": 8.0, "dur": 4.5},
                {"type": "immune_weaken", "chance": 0.45, "cd": 8.0, "dur": 4.5},
                {"type": "armor_regen", "chance": 0.50, "interval": 6.0, "dur": 3.0, "val": 550.0},
            ],
            skill={"type": "shield_bash", "cd": 6.5, "mult": 2.25, "kb": 120.0},
            color=(255, 240, 185), weapon="shield", model_tag="cosmic_bastion",
            desc="Mythical | HP 20,000 | เก่ง 9 สี: โคตรอึด 80%, กันลดเกราะ+ลดดาเมจ, ฟื้นเกราะ 550 | สกิล: กำแพงจักรวาล 225%")
_reg_minion("m_295", "295. มัจจุราชจักรพรรดิแห่งความว่างเปล่า", "Mythical", 16800, 950, 0.8, 4.90, 2.6, 60, 29.0,
            tribes=["god", "star", "king", "aku", "bone", "zombie", "demon", "venom", "ai"],
            effects=[
                {"type": "massive_dmg",
                 "tribes": ["god", "star", "king", "aku", "bone", "zombie", "demon", "venom", "ai"], "chance": 0.28,
                 "cd": 5.0, "dur": 4.0, "mult": 3.5},
                {"type": "silence", "tribes": ["god", "star", "king", "aku", "bone", "zombie", "demon", "venom", "ai"],
                 "chance": 0.28, "cd": 6.0, "dur": 3.5},
                {"type": "crit", "chance": 0.32, "mult": 2.15},
                {"type": "survive", "chance": 0.40, "cd": 16.0, "dur": 1.5},
            ],
            skill={"type": "multi_thrust", "cd": 5.5, "mult": 2.40},
            color=(155, 75, 215), weapon="scythe", model_tag="void_reaper",
            desc="Mythical | เก่ง 9 สี: ตีแรง x3.5, ใบ้ 3.5วิ, คริ 32% (215%), รอดตาย 1 HP | สกิล: วาร์ปเคียว 8 ครั้ง 240%")
_reg_minion("m_296", "296. มหาเทพมังกรอัสนีบาตและสุริยัน", "Mythical", 18500, 940, 1.0, 3.60, 3.0, 75, 30.0,
            tribes=["water", "metal", "ai", "alien", "thunder", "ice", "bone", "zombie", "aku"],
            effects=[
                {"type": "stun", "tribes": ["water", "metal", "ai", "alien", "thunder", "ice", "bone", "zombie", "aku"],
                 "chance": 0.24, "cd": 6.0, "dur": 1.6},
                {"type": "massive_dmg",
                 "tribes": ["water", "metal", "ai", "alien", "thunder", "ice", "bone", "zombie", "aku"], "chance": 0.28,
                 "cd": 5.0, "dur": 4.0, "mult": 3.5},
                {"type": "wave", "chance": 0.36, "cd": 3.5},
                {"type": "immune_stun", "chance": 0.45, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "wave_slash", "cd": 6.0, "mult": 2.40},
            color=(255, 205, 65), weapon="greatsword", model_tag="thunder_sun_dragon",
            desc="Mythical | เก่ง 9 สี: Stun 1.6วิ, ตีแรง x3.5, คลื่นมังกรอัสนีสุริยัน, กัน Stun | สกิล: ระเบิดสายฟ้าเพลิง 240%")
_reg_minion("m_297", "297. พลซุ่มยิงพิพากษาเอกภพ", "Mythical", 15800, 1000, 1.3, 3.10, 6.5, 0, 30.0,
            tribes=["alien", "star", "ai", "metal", "relic", "gold", "king", "aku", "god"],
            effects=[
                {"type": "massive_dmg",
                 "tribes": ["alien", "star", "ai", "metal", "relic", "gold", "king", "aku", "god"], "chance": 0.28,
                 "cd": 5.0, "dur": 4.0, "mult": 3.5},
                {"type": "armor_shred",
                 "tribes": ["alien", "star", "ai", "metal", "relic", "gold", "king", "aku", "god"], "chance": 0.28,
                 "cd": 5.0, "dur": 4.0, "val": 0.40},
                {"type": "crit", "chance": 0.30, "mult": 2.20},
                {"type": "immune_weaken", "chance": 0.45, "cd": 8.0, "dur": 4.5},
            ],
            skill={"type": "pierce_shot", "cd": 6.5, "mult": 2.45},
            color=(255, 230, 115), weapon="sniper", model_tag="judgment_sniper",
            desc="Mythical | ATK 1,000 | เก่ง 9 สี: ตีแรง x3.5, ลดเกราะ 40%, คริ 30% (220%), กันลดดาเมจ | สกิล: 245% ATK")
_reg_minion("m_298", "298. ราชันย์แห่งธาตุและสรรพชีวิต", "Mythical", 17500, 920, 1.1, 3.10, 6.3, 0, 30.0,
            tribes=["white", "black", "red", "water", "ice", "thunder", "metal", "relic", "venom"], proj=3,
            effects=[
                {"type": "strong_against",
                 "tribes": ["white", "black", "red", "water", "ice", "thunder", "metal", "relic", "venom"],
                 "chance": 0.30, "cd": 7.0, "dur": 4.0, "val": 0.35},
                {"type": "slow",
                 "tribes": ["white", "black", "red", "water", "ice", "thunder", "metal", "relic", "venom"],
                 "chance": 0.32, "cd": 5.0, "dur": 4.0, "val": 0.50},
                {"type": "poison",
                 "tribes": ["white", "black", "red", "water", "ice", "thunder", "metal", "relic", "venom"],
                 "chance": 0.30, "cd": 5.0, "dur": 4.5, "dps": 280.0},
                {"type": "wave", "chance": 0.35, "cd": 3.5},
            ],
            skill={"type": "aoe_circle", "cd": 6.5, "mult": 2.40, "aoe": 3.4},
            color=(145, 245, 195), weapon="staff", model_tag="life_sovereign",
            desc="Mythical | ยิง 3 นัด | เก่ง 9 สี: ตีแรง+อึด 35%, Slow 50%, พิษ 280/วิ, คลื่นสรรพธาตุ | สกิล: 240%")
_reg_minion("m_299", "299. จักรพรรดิอสูรและเทพเจ้าผู้หลอมรวม", "Mythical", 19500, 980, 1.05, 3.50, 3.1, 80, 30.0,
            tribes=["god", "demon", "king", "aku", "star", "white", "black", "red", "gold", "metal"],
            effects=[
                {"type": "massive_dmg",
                 "tribes": ["god", "demon", "king", "aku", "star", "white", "black", "red", "gold", "metal"],
                 "chance": 0.30, "cd": 5.0, "dur": 4.0, "mult": 3.5},
                {"type": "strong_against",
                 "tribes": ["god", "demon", "king", "aku", "star", "white", "black", "red", "gold", "metal"],
                 "chance": 0.30, "cd": 7.0, "dur": 4.0, "val": 0.35},
                {"type": "wave", "chance": 0.38, "cd": 3.5},
                {"type": "survive", "chance": 0.40, "cd": 16.0, "dur": 1.5},
            ],
            skill={"type": "wave_slash", "cd": 6.0, "mult": 2.45},
            color=(255, 115, 185), weapon="dual_sword", model_tag="fused_emperor",
            desc="Mythical | เก่ง 10 สี: ตีแรง x3.5, ตีแรง+อึด 35%, คลื่นแสงความมืด, รอดตาย 1 HP | สกิล: หลอมรวม 245%")
_reg_minion("m_300", "300. พระผู้สร้างสูงสุดแห่งจุดเริ่มต้นและจุดจบ", "Mythical", 20000, 1000, 1.0, 3.80, 3.2, 90, 30.0,
            tribes=ALL_TRIBES,
            effects=[
                {"type": "strong_against", "tribes": ALL_TRIBES, "chance": 0.30, "cd": 7.0, "dur": 4.5, "val": 0.35},
                {"type": "massive_dmg", "tribes": ALL_TRIBES, "chance": 0.28, "cd": 5.0, "dur": 4.0, "mult": 3.5},
                {"type": "wave", "chance": 0.40, "cd": 3.5},
                {"type": "armor_regen", "chance": 0.50, "interval": 6.0, "dur": 3.0, "val": 600.0},
            ],
            skill={"type": "wave_slash", "cd": 6.0, "mult": 2.50},
            color=(255, 240, 155), weapon="greatsword", model_tag="supreme_creator",
            desc="Mythical | เก่งครบทุก 19 เผ่า! ตีแรง x3.5, ตีแรง+อึด 35%, คลื่นปฐมกาล, ฟื้นเกราะ 600 | สกิล: อัลฟาโอเมกา 250%")
# ================= minion_system.py (ส่วนที่ 21 / 25) =================
def _apply_minion_effects_to_enemy(attacker, enemy, raw_dmg, damage_texts, is_crit=False, force_wave=False, is_basic_attack=True):
    """คำนวณดาเมจตามเผ่า 19 สี, ผลของลูกแก้ว และส่งสถานะ CC/ดีบัฟ ให้ศัตรูใน enemy_system.py"""
    e_tribe = getattr(enemy, "tribe", "white")
    orb_trait = TRIBE_TO_ORB_TRAIT.get(e_tribe, e_tribe)
    mult = 1.0
    for item in getattr(attacker, "tribe_dmg_buffs", []):
        if isinstance(item, dict):
            b_tribes = item.get("tribes", [])
            b_mult = item.get("mult", 0.0)
        elif isinstance(item, (tuple, list)) and len(item) >= 2:
            b_tribes, b_mult = item[0], item[1]
        else:
            continue
        if e_tribe in b_tribes:
            mult = max(mult, b_mult)

    # ทริกเกอร์เอฟเฟกต์เมื่อโจมตี (On-Hit Effects)
    for idx, eff in enumerate(attacker.effects):
        etype = eff.get("type")
        target_tribes = eff.get("tribes")
        if target_tribes and e_tribe not in target_tribes:
            continue
        if attacker.eff_cds.get(idx, 0.0) > 0:
            continue
        if random.random() > eff.get("chance", 0.0):
            continue

        cd_val = float(eff.get("cd", 5.0))
        dur_val = float(eff.get("dur", 3.0))
        attacker.eff_cds[idx] = cd_val

        if etype == "massive_dmg":
            m_val = float(eff.get("mult", 2.0))
            mult = max(mult, m_val)
            attacker.tribe_dmg_buffs.append((target_tribes or ALL_TRIBES, m_val, dur_val))
        elif etype == "strong_against":
            v_val = float(eff.get("val", 0.35))
            mult = max(mult, 1.0 + v_val)
            attacker.tribe_dmg_buffs.append((target_tribes or ALL_TRIBES, 1.0 + v_val, dur_val))
            attacker.tribe_res_buffs.append((target_tribes or ALL_TRIBES, v_val, dur_val))
        elif etype == "stun" and hasattr(enemy, "apply_stun"):
            enemy.apply_stun(dur_val)
        elif etype == "slow" and hasattr(enemy, "apply_slow"):
            enemy.apply_slow(dur_val)
        elif etype == "knockup" and hasattr(enemy, "apply_knockup"):
            enemy.apply_knockup(dur_val)
        elif etype == "silence":
            enemy.silence_timer = max(getattr(enemy, "silence_timer", 0.0), dur_val)
        elif etype == "poison" and hasattr(enemy, "apply_poison"):
            enemy.apply_poison(dur_val, float(eff.get("dps", 50.0)))
        elif etype == "armor_shred":
            sh_val = float(eff.get("val", 0.25))
            enemy.armor_shred = max(getattr(enemy, "armor_shred", 0.0), sh_val)
            enemy.armor_shred_timer = max(getattr(enemy, "armor_shred_timer", 0.0), dur_val)
        elif etype == "knockback" and hasattr(enemy, "apply_knockback"):
            enemy.apply_knockback(attacker.x, attacker.y, float(eff.get("kb", 80.0)))
        elif etype == "warp":
            ang_w = math.atan2(enemy.y - attacker.y, enemy.x - attacker.x)
            w_dist = float(eff.get("dist", 100.0))
            enemy.x = max(enemy.radius, min(WIDTH - enemy.radius, enemy.x + math.cos(ang_w) * w_dist))
            enemy.y = max(enemy.radius, min(HEIGHT - enemy.radius, enemy.y + math.sin(ang_w) * w_dist))

    # คำนวณผลของลูกแก้วที่ลูกสมุนสวมใส่อยู่ (+ATK ทำงานทั้งตีปกติและสกิล / สถานะทำงานเฉพาะตีปกติ)
    equipped_orbs = getattr(attacker, "_equipped_orbs", [])
    if equipped_orbs:
        from orb_system import STAT_ORB_VALUES, get_cc_orb_stats
        for o in equipped_orbs:
            if o.orb_type == "atk" and o.trait == orb_trait:
                mult += STAT_ORB_VALUES["atk"][o.rank - 1]

        if is_basic_attack:
            for o in equipped_orbs:
                if o.orb_type not in ("stun", "slow", "weaken", "knockback") or o.trait != orb_trait:
                    continue
                st = get_cc_orb_stats(o.orb_type, o.level)
                if random.random() <= st["chance"]:
                    dur, power = st["dur"], st["power"]
                    if o.orb_type == "stun" and hasattr(enemy, "apply_stun"):
                        enemy.apply_stun(dur)
                    elif o.orb_type == "slow" and hasattr(enemy, "apply_slow"):
                        enemy.apply_slow(dur)
                        enemy.slow_factor = max(getattr(enemy, "slow_factor", 0.0), power)
                    elif o.orb_type == "weaken":
                        enemy.weaken_timer = max(getattr(enemy, "weaken_timer", 0.0), dur)
                        enemy.weaken_pct = max(getattr(enemy, "weaken_pct", 0.0), power)
                    elif o.orb_type == "knockback" and hasattr(enemy, "apply_knockback"):
                        enemy.apply_knockback(attacker.x, attacker.y, 60.0 + power)

    final_dmg = raw_dmg * mult
    hit_col = GOLD_BRIGHT if mult > 1.0 else attacker.color
    return enemy.take_damage(final_dmg, damage_texts, color=hit_col, is_crit=is_crit)


class MinionBullet:
    def __init__(self, x, y, angle, damage, speed=560, max_range=8.0, color=CYAN, radius=6,
                 proj_style="orb", aoe_radius=0.0, pierce=False, is_crit=False, owner=None, is_basic_attack=True):
        self.is_basic_attack = bool(is_basic_attack)
        self.x = float(x)
        self.y = float(y)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.damage = float(damage)
        self.color = color
        self.radius = radius
        self.proj_style = proj_style
        self.aoe_radius = float(aoe_radius)
        self.pierce = bool(pierce)
        self.is_crit = bool(is_crit)
        self.owner = owner
        self.hit_ids = set()
        self.life = (max_range * SCALE) / max(1.0, speed)

    def _hit_target(self, enemy, damage_texts):
        if self.owner is not None:
            _apply_minion_effects_to_enemy(self.owner, enemy, self.damage, damage_texts, is_crit=self.is_crit,
                                           is_basic_attack=self.is_basic_attack)
        else:
            enemy.take_damage(self.damage, damage_texts, color=self.color, is_crit=self.is_crit)

    def update(self, dt, enemies, damage_texts):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt
        for e in enemies:
            if id(e) in self.hit_ids:
                continue
            if math.hypot(e.x - self.x, e.y - self.y) <= self.radius + getattr(e, "radius", 18):
                self.hit_ids.add(id(e))
                if self.aoe_radius > 0:
                    for sub_e in enemies:
                        if math.hypot(sub_e.x - self.x, sub_e.y - self.y) <= self.aoe_radius + getattr(sub_e, "radius", 18):
                            self._hit_target(sub_e, damage_texts)
                else:
                    self._hit_target(e, damage_texts)
                if not self.pierce:
                    self.life = 0
                    break

    def draw(self, surface):
        ix, iy = int(self.x), int(self.y)
        ang = math.atan2(self.vy, self.vx)
        if self.proj_style == "arrow":
            tx, ty = ix + math.cos(ang) * 14, iy + math.sin(ang) * 14
            bx, by = ix - math.cos(ang) * 12, iy - math.sin(ang) * 12
            pygame.draw.line(surface, self.color, (bx, by), (tx, ty), 3)
            p1 = (tx - math.cos(ang - 0.5) * 7, ty - math.sin(ang - 0.5) * 7)
            p2 = (tx - math.cos(ang + 0.5) * 7, ty - math.sin(ang + 0.5) * 7)
            pygame.draw.polygon(surface, WHITE, [(tx, ty), p1, p2])
        elif self.proj_style == "wave":
            pts = []
            for k in range(-3, 4):
                a = ang + k * 0.25
                r = self.radius + 10
                pts.append((ix + math.cos(a) * r, iy + math.sin(a) * r))
            if len(pts) >= 2:
                pygame.draw.lines(surface, self.color, False, pts, 4)
                pygame.draw.lines(surface, WHITE, False, pts, 2)
        elif self.proj_style == "laser":
            tx, ty = ix + math.cos(ang) * 18, iy + math.sin(ang) * 18
            bx, by = ix - math.cos(ang) * 18, iy - math.sin(ang) * 18
            pygame.draw.line(surface, self.color, (bx, by), (tx, ty), 5)
            pygame.draw.line(surface, WHITE, (bx, by), (tx, ty), 2)
        else:
            pygame.draw.circle(surface, self.color, (ix, iy), self.radius + 2)
            pygame.draw.circle(surface, WHITE, (ix, iy), max(2, self.radius - 1))
# ================= minion_system.py (ส่วนที่ 22a / 25) =================
class ActiveMinion:
    def __init__(self, mid, lv, x, y):
        info = MINIONS_DB[mid]
        self.mid = mid
        self.name = info["name"]
        self.rarity = info["rarity"]
        self.lv = lv
        mult = 1.0 + (lv - 1) * 0.20

        self.max_hp = info["hp"] * mult
        self.hp = self.max_hp
        self.dmg = info["dmg"] * mult
        self.base_cd = info["cd"]
        self.range_px = info["range"] * SCALE
        self.arc_deg = info["arc"]
        self.respawn_max = info["respawn"]
        self.speed = info["speed"]
        self.color = info["color"]
        self.weapon = info["weapon"]
        self.model_tag = info["model_tag"]
        self.proj_count = info["proj"]
        self.effects = info["effects"]
        self.skill = info["skill"]
        self.radius = 20 if self.rarity in ("Legendary", "Mythical") else 16

        self.x = float(x)
        self.y = float(y)
        self.alive = True
        self.respawn_timer = 0.0
        self.atk_cd = 0.0
        self.facing_ang = 0.0

        # ระบบเกราะและบัฟ
        self.armor_hp = 0.0
        self.max_armor_hp = 0.0
        self.immortal_timer = 0.0
        self.eff_cds = {}
        self.eff_intervals = {}
        self.tribe_dmg_buffs = []
        self.tribe_res_buffs = []
        self.atk_buff_timer = 0.0
        self.atk_buff_mult = 1.0
        self.skill_cd = self.skill["cd"] * 0.5 if self.skill else 0.0

        # ตัวแปรสถานะ CC ที่รับจาก enemy_system.py
        self.freeze_timer = 0.0
        self.stun_timer = 0.0
        self.slow_timer = 0.0
        self.knockup_timer = 0.0
        self.silence_timer = 0.0
        self.poison_timer = 0.0
        self.poison_dps = 0.0
        self.armor_shred_timer = 0.0
        self.armor_shred_pct = 0.0
        self.weaken_timer = 0.0
        self.weaken_pct = 0.0
        self.sluggish_timer = 0.0
        self.sluggish_pct = 0.0
        self.freeze_immune_timer = 0.0
        self.stun_immune_timer = 0.0
        self.slow_immune_timer = 0.0
        self.knockup_immune_timer = 0.0
        self.silence_immune_timer = 0.0
        self.warp_immune_timer = 0.0

        # ตัวแปร Animation การเดิน & โจมตี
        self.walk_phase = random.uniform(0.0, 6.28)
        self.is_moving = False
        self.atk_anim_timer = 0.0
        self.atk_anim_dur = 0.28
        self.slash_fx = []

    def apply_stun(self, dur):
        if not self._has_immune("immune_stun"):
            self.stun_timer = max(self.stun_timer, float(dur))

    def apply_slow(self, dur):
        if not self._has_immune("immune_slow"):
            self.slow_timer = max(self.slow_timer, float(dur))

    def _has_immune(self, imm_type):
        for idx, eff in enumerate(self.effects):
            if eff.get("type") == imm_type:
                if self.eff_cds.get(idx, 0.0) <= 0 and random.random() < eff.get("chance", 0.0):
                    self.eff_cds[idx] = float(eff.get("cd", 8.0))
                    return True
        return False

    def take_damage_from_enemy(self, raw_dmg, enemy=None):
        if self.immortal_timer > 0:
            return 0.0
        dmg = float(raw_dmg)
        if self.weaken_timer > 0:
            dmg *= (1.0 + self.weaken_pct)

        e_tribe = getattr(enemy, "tribe", "white") if enemy else "white"
        orb_trait = TRIBE_TO_ORB_TRAIT.get(e_tribe, e_tribe)
        for r_tribes, r_val, _ in self.tribe_res_buffs:
            if e_tribe in r_tribes:
                dmg *= (1.0 - r_val)

        # ลดความเสียหายจากลูกแก้ว Defense เฉพาะเผ่า
        equipped_orbs = getattr(self, "_equipped_orbs", [])
        if equipped_orbs:
            from orb_system import STAT_ORB_VALUES
            def_red = sum(STAT_ORB_VALUES["def"][o.rank - 1] for o in equipped_orbs if
                          o.orb_type == "def" and o.trait == orb_trait)
            if def_red > 0:
                dmg *= (1.0 - min(0.90, def_red))

        # ทริกเกอร์ Passive เมื่อถูกโจมตี
        for idx, eff in enumerate(self.effects):
            etype = eff.get("type")
            if self.eff_cds.get(idx, 0.0) > 0:
                continue
            if etype == "resist_tribe" and e_tribe in eff.get("tribes", []):
                if random.random() < eff.get("chance", 0.0):
                    self.eff_cds[idx] = float(eff.get("cd", 8.0))
                    val = float(eff.get("val", 0.50))
                    self.tribe_res_buffs.append((eff.get("tribes", []), val, float(eff.get("dur", 4.0))))
                    dmg *= (1.0 - val)
            elif etype == "armor_burst":
                if random.random() < eff.get("chance", 0.0):
                    self.eff_cds[idx] = float(eff.get("cd", 7.0))
                    add_arm = float(eff.get("val", 80.0)) * (1.0 + (self.lv - 1) * 0.15)
                    self.armor_hp += add_arm
                    self.max_armor_hp = max(self.max_armor_hp, self.armor_hp)
            elif etype == "low_hp_atk" and self.hp < self.max_hp * eff.get("hp_pct", 0.45):
                if random.random() < eff.get("chance", 0.0):
                    self.eff_cds[idx] = float(eff.get("cd", 10.0))
                    self.atk_buff_timer = float(eff.get("dur", 3.5))
                    self.atk_buff_mult = 1.0 + float(eff.get("val", 0.30))

        # ดูดซับด้วยเกราะก่อนเข้า HP
        if self.armor_hp > 0:
            ab = min(self.armor_hp, dmg)
            self.armor_hp -= ab
            dmg -= ab

        self.hp -= max(0.0, dmg)

        # เช็ก Passive รอดชีวิต 1 HP
        if self.hp <= 0:
            for idx, eff in enumerate(self.effects):
                if eff.get("type") == "survive" and self.eff_cds.get(idx, 0.0) <= 0:
                    if random.random() < eff.get("chance", 0.0):
                        self.eff_cds[idx] = float(eff.get("cd", 16.0))
                        self.hp = 1.0
                        self.immortal_timer = float(eff.get("dur", 1.5))
                        self.slash_fx.append(
                            {"type": "ring", "x": self.x, "y": self.y, "r": 36, "col": GOLD_BRIGHT, "t": 0.4})
                        break

        if self.hp <= 0:
            self.hp = 0
            self.alive = False
            self.respawn_timer = self.respawn_max
        return dmg
# ================= minion_system.py (ส่วนที่ 22b / 25) =================
    def update(self, dt, player, enemies, damage_texts, minion_bullets):
        self.is_moving = False
        if self.atk_anim_timer > 0:
            self.atk_anim_timer = max(0.0, self.atk_anim_timer - dt)

        for fx in self.slash_fx[:]:
            fx["t"] -= dt
            if fx["t"] <= 0:
                self.slash_fx.remove(fx)

        if not self.alive:
            self.respawn_timer -= dt
            if self.respawn_timer <= 0:
                self.alive = True
                self.hp = self.max_hp
                self.armor_hp = 0.0
                self.x = player.x + random.uniform(-40, 40)
                self.y = player.y + random.uniform(-40, 40)
            return

        # นับถอยหลังคูลดาวน์และบัฟต่างๆ
        for k in list(self.eff_cds.keys()):
            if self.eff_cds[k] > 0:
                self.eff_cds[k] = max(0.0, self.eff_cds[k] - dt)
        if self.immortal_timer > 0:
            self.immortal_timer = max(0.0, self.immortal_timer - dt)
        if self.atk_buff_timer > 0:
            self.atk_buff_timer = max(0.0, self.atk_buff_timer - dt)
            if self.atk_buff_timer <= 0:
                self.atk_buff_mult = 1.0
        if self.atk_cd > 0:
            self.atk_cd -= dt
        if self.skill_cd > 0:
            self.skill_cd -= dt

        self.tribe_dmg_buffs = [(tr, m, t - dt) for (tr, m, t) in self.tribe_dmg_buffs if t - dt > 0]
        self.tribe_res_buffs = [(tr, v, t - dt) for (tr, v, t) in self.tribe_res_buffs if t - dt > 0]

        # พาสซีฟฟื้นฟูเกราะตามรอบเวลา
        for idx, eff in enumerate(self.effects):
            if eff.get("type") == "armor_regen":
                self.eff_intervals[idx] = self.eff_intervals.get(idx, 0.0) + dt
                if self.eff_intervals[idx] >= eff.get("interval", 6.0):
                    self.eff_intervals[idx] = 0.0
                    if random.random() < eff.get("chance", 0.0):
                        add_a = float(eff.get("val", 50.0)) * (1.0 + (self.lv - 1) * 0.15)
                        self.armor_hp += add_a
                        self.max_armor_hp = max(self.max_armor_hp, self.armor_hp)
                        self.slash_fx.append({"type": "ring", "x": self.x, "y": self.y, "r": 28, "col": CYAN, "t": 0.3})

        # อัปเดตสถานะ CC ที่ได้รับ
        if self.poison_timer > 0:
            self.poison_timer -= dt
            self.hp -= self.poison_dps * dt
            if self.hp <= 0:
                self.hp = 0
                self.alive = False
                self.respawn_timer = self.respawn_max
                return
        if self.silence_timer > 0:
            self.silence_timer -= dt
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

        # ค้นหาเป้าหมายที่ใกล้ที่สุด
        target = None
        best_dist = 999999.0
        for e in enemies:
            if getattr(e, "is_stealthed", False) or getattr(e, "is_burrowing", False):
                continue
            d = math.hypot(e.x - self.x, e.y - self.y)
            if d < best_dist:
                best_dist = d
                target = e

        if target is not None:
            dx, dy = target.x - self.x, target.y - self.y
            dist = math.hypot(dx, dy)
            self.facing_ang = math.atan2(dy, dx)
            stop_dist = max(26.0, self.range_px * 0.88)

            if dist > stop_dist and dist > 0:
                self.x += (dx / dist) * spd * dt
                self.y += (dy / dist) * spd * dt
                self.is_moving = True
                self.walk_phase += dt * (spd * 0.065)
            else:
                if self.skill and self.skill_cd <= 0 and self.silence_timer <= 0 and self.stun_timer <= 0:
                    self._perform_skill(target, enemies, damage_texts, minion_bullets)
                elif self.atk_cd <= 0 and self.stun_timer <= 0:
                    self._perform_attack(target, enemies, damage_texts, minion_bullets)
        else:
            dx, dy = player.x - self.x, player.y - self.y
            dist = math.hypot(dx, dy)
            if dist > 68.0 and dist > 0:
                self.facing_ang = math.atan2(dy, dx)
                self.x += (dx / dist) * spd * dt
                self.y += (dy / dist) * spd * dt
                self.is_moving = True
                self.walk_phase += dt * (spd * 0.065)

        for e in enemies:
            if math.hypot(e.x - self.x, e.y - self.y) <= self.radius + getattr(e, "radius", 18) + 4:
                e_dps = getattr(e, "dmg", 50.0) * 0.50
                self.take_damage_from_enemy(e_dps * dt, e)
                if not self.alive:
                    break
# ================= minion_system.py (ส่วนที่ 23a / 25) =================
    def _roll_crit_and_wave(self, base_dmg):
        dmg = base_dmg * self.atk_buff_mult
        is_crit = False
        has_wave = False
        for idx, eff in enumerate(self.effects):
            etype = eff.get("type")
            if etype == "crit" and random.random() < eff.get("chance", 0.0):
                dmg *= float(eff.get("mult", 1.5))
                is_crit = True
            elif etype == "wave" and self.eff_cds.get(idx, 0.0) <= 0:
                if random.random() < eff.get("chance", 0.0):
                    self.eff_cds[idx] = float(eff.get("cd", 3.5))
                    has_wave = True
        return dmg, is_crit, has_wave

    def _perform_attack(self, target, enemies, damage_texts, minion_bullets):
        self.atk_cd = self.base_cd
        self.atk_anim_timer = self.atk_anim_dur
        ang = math.atan2(target.y - self.y, target.x - self.x)
        self.facing_ang = ang
        dmg, is_crit, has_wave = self._roll_crit_and_wave(self.dmg)

        if self.arc_deg > 0:
            half_rad = math.radians(max(15.0, self.arc_deg * 0.5))
            self.slash_fx.append(
                {"type": "cone", "x": self.x, "y": self.y, "ang": ang, "half": half_rad, "r": self.range_px,
                 "col": self.color, "t": 0.22})
            for e in enemies:
                if math.hypot(e.x - self.x, e.y - self.y) <= self.range_px + getattr(e, "radius", 18):
                    a_diff = abs((math.atan2(e.y - self.y, e.x - self.x) - ang + math.pi) % (2 * math.pi) - math.pi)
                    if a_diff <= half_rad + 0.25:
                        _apply_minion_effects_to_enemy(self, e, dmg, damage_texts, is_crit=is_crit, is_basic_attack=True)
            if has_wave:
                minion_bullets.append(
                    MinionBullet(self.x, self.y, ang, dmg * 0.85, speed=620, max_range=4.5, color=self.color, radius=10,
                                 proj_style="wave", pierce=True, is_crit=is_crit, owner=self, is_basic_attack=True))
        else:
            style = "arrow" if self.weapon in ("bow", "crossbow") else (
                "laser" if self.weapon in ("sniper", "gatling") else "orb")
            if has_wave:
                style = "wave"
            count = max(1, self.proj_count)
            spread = 0.14
            for i in range(count):
                off = (i - (count - 1) * 0.5) * spread
                minion_bullets.append(
                    MinionBullet(self.x, self.y, ang + off, dmg / (1.0 if count == 1 else count * 0.75), speed=640,
                                 max_range=self.range_px / SCALE + 0.8, color=self.color, radius=6, proj_style=style,
                                 pierce=has_wave, is_crit=is_crit, owner=self, is_basic_attack=True))

    def _perform_skill(self, target, enemies, damage_texts, minion_bullets):
        sk = self.skill
        self.skill_cd = float(sk.get("cd", 7.0))
        self.atk_cd = self.base_cd * 0.6
        self.atk_anim_timer = self.atk_anim_dur * 1.2
        ang = math.atan2(target.y - self.y, target.x - self.x)
        self.facing_ang = ang
        stype = sk.get("type", "aoe_slam")
        s_dmg = self.dmg * float(sk.get("mult", 1.5)) * self.atk_buff_mult

        if stype in ("dash_slash", "warp_strike"):
            dash_d = min(140.0, math.hypot(target.x - self.x, target.y - self.y))
            self.x += math.cos(ang) * dash_d
            self.y += math.sin(ang) * dash_d
            self.slash_fx.append(
                {"type": "ring", "x": self.x, "y": self.y, "r": self.range_px + 15, "col": GOLD_BRIGHT, "t": 0.3})
            for e in enemies:
                if math.hypot(e.x - self.x, e.y - self.y) <= self.range_px + getattr(e, "radius", 18) + 12:
                    _apply_minion_effects_to_enemy(self, e, s_dmg, damage_texts, is_crit=True, is_basic_attack=False)
        elif stype in ("aoe_slam", "jump_smash", "whirlwind", "shield_bash"):
            aoe_r = float(sk.get("aoe", 2.5)) * SCALE
            kb_v = float(sk.get("kb", 0.0))
            self.slash_fx.append({"type": "ring", "x": self.x, "y": self.y, "r": aoe_r, "col": self.color, "t": 0.35})
            for e in enemies:
                if math.hypot(e.x - self.x, e.y - self.y) <= aoe_r + getattr(e, "radius", 18):
                    _apply_minion_effects_to_enemy(self, e, s_dmg, damage_texts, is_basic_attack=False)
                    if kb_v > 0 and hasattr(e, "apply_knockback"):
                        e.apply_knockback(self.x, self.y, kb_v)
        elif stype in ("aoe_circle", "aoe_bomb", "aoe_poison"):
            aoe_r = float(sk.get("aoe", 2.5)) * SCALE
            self.slash_fx.append({"type": "ring", "x": target.x, "y": target.y, "r": aoe_r,
                                  "col": GREEN if stype == "aoe_poison" else ORANGE, "t": 0.4})
            for e in enemies:
                if math.hypot(e.x - target.x, e.y - target.y) <= aoe_r + getattr(e, "radius", 18):
                    _apply_minion_effects_to_enemy(self, e, s_dmg, damage_texts, is_basic_attack=False)
                    if stype == "aoe_poison" and hasattr(e, "apply_poison"):
                        e.apply_poison(3.5, s_dmg * 0.25)
        elif stype in ("pierce_shot", "wave_slash", "multi_thrust", "spread_shot"):
            cnt = 3 if stype == "spread_shot" else 1
            for i in range(cnt):
                off = (i - 1) * 0.18 if cnt > 1 else 0.0
                minion_bullets.append(MinionBullet(self.x, self.y, ang + off, s_dmg, speed=720,
                                                   max_range=max(5.5, self.range_px / SCALE + 1.5), color=GOLD_BRIGHT,
                                                   radius=11, proj_style="wave" if stype == "wave_slash" else "laser",
                                                   pierce=(stype != "spread_shot"), is_crit=True, owner=self, is_basic_attack=False))

    def draw(self, surface):
        if not self.alive:
            return
        draw_minion_model(surface, self)
# ================= minion_system.py (ส่วนที่ 23b / 25) =================
def draw_minion_model(surface, m):
    now_t = pygame.time.get_ticks() * 0.008
    for fx in m.slash_fx:
        if fx["type"] == "ring":
            pygame.draw.circle(surface, fx["col"], (int(fx["x"]), int(fx["y"])), int(fx["r"]), 3)
        elif fx["type"] == "cone":
            pts = [(fx["x"], fx["y"])]
            for i in range(9):
                a = fx["ang"] - fx["half"] + (2 * fx["half"] * i / 8)
                pts.append((fx["x"] + math.cos(a) * fx["r"], fx["y"] + math.sin(a) * fx["r"]))
            pygame.draw.polygon(surface, fx["col"], pts, 2)

    bob_y = abs(math.sin(m.walk_phase)) * -4.0 if m.is_moving else math.sin(now_t) * -1.2
    foot_swing = math.sin(m.walk_phase) * 6.5 if m.is_moving else 0.0

    atk_prog = 0.0
    if m.atk_anim_timer > 0 and m.atk_anim_dur > 0:
        atk_prog = 1.0 - (m.atk_anim_timer / m.atk_anim_dur)

    ang = m.facing_ang
    ux, uy = math.cos(ang), math.sin(ang)
    px_perp, py_perp = -uy, ux

    lunge = 0.0
    if atk_prog > 0:
        if m.weapon in ("bow", "crossbow", "gun", "dual_gun", "sniper", "gatling", "cannon"):
            lunge = -math.sin(atk_prog * math.pi) * 4.5
        else:
            lunge = math.sin(atk_prog * math.pi) * 9.0

    ix = int(m.x + ux * lunge)
    iy = int(m.y + uy * lunge + bob_y)
    r = m.radius

    pygame.draw.ellipse(surface, (15, 15, 20), (int(m.x) - r, int(m.y) + r - 4, r * 2, 8))
    for side in (-1, 1):
        f_off = foot_swing * side
        fx_pos = int(m.x + px_perp * side * (r * 0.45) + ux * f_off)
        fy_pos = int(m.y + r * 0.65 + uy * f_off)
        pygame.draw.circle(surface, (45, 45, 55), (fx_pos, fy_pos), 4)

    if m.rarity in ("Epic", "Legendary", "Mythical"):
        flap = math.sin(now_t * 2.2) * 5.0
        wing_span = r + (16 if m.rarity == "Mythical" else 11)
        wing_col = GOLD_BRIGHT if m.rarity == "Mythical" else m.color
        for side in (-1, 1):
            wx = ix + px_perp * side * wing_span - ux * 6
            wy = iy + py_perp * side * wing_span - uy * 6 + flap
            pygame.draw.polygon(surface, wing_col, [(ix, iy), (wx, wy), (ix - ux * 10, iy - uy * 10)])
        if m.rarity == "Mythical":
            pygame.draw.circle(surface, GOLD_BRIGHT, (ix, iy), r + 6, 1)

    pygame.draw.circle(surface, m.color, (ix, iy), r)
    bd_col = GOLD_BRIGHT if (m.immortal_timer > 0 or m.atk_buff_timer > 0) else WHITE
    pygame.draw.circle(surface, bd_col, (ix, iy), r, 2)

    swing_ang = ang
    thrust_off = 0.0
    if atk_prog > 0:
        if m.weapon in ("spear", "trident", "pole", "dagger", "dual_dagger", "fist"):
            thrust_off = math.sin(atk_prog * math.pi) * 18.0
        elif m.weapon in ("bow", "crossbow", "gun", "dual_gun", "sniper", "gatling", "cannon"):
            thrust_off = -math.sin(atk_prog * math.pi) * 6.0
        else:
            swing_ang = ang - 1.15 + (atk_prog * 2.3)

    wux, wuy = math.cos(swing_ang), math.sin(swing_ang)
    hand_x = ix + px_perp * (r * 0.55) + wux * (4.0 + thrust_off)
    hand_y = iy + py_perp * (r * 0.55) + wuy * (4.0 + thrust_off)

    if atk_prog > 0:
        if m.weapon in ("sword", "greatsword", "katana", "cleaver", "axe", "hammer", "club", "scythe", "dual_sword", "dual_axe"):
            arc_r = r + 22
            trail_pts = []
            for k in range(6):
                ta = swing_ang - (k * 0.16)
                trail_pts.append((ix + math.cos(ta) * arc_r, iy + math.sin(ta) * arc_r))
            if len(trail_pts) >= 2:
                pygame.draw.lines(surface, GOLD_BRIGHT if m.rarity in ("Legendary", "Mythical") else WHITE, False, trail_pts, 3)
        elif m.weapon in ("gun", "dual_gun", "sniper", "gatling", "cannon") and atk_prog < 0.45:
            mz_x = int(hand_x + wux * (r + 18))
            mz_y = int(hand_y + wuy * (r + 18))
            pygame.draw.circle(surface, YELLOW, (mz_x, mz_y), 7)
            pygame.draw.circle(surface, WHITE, (mz_x, mz_y), 3)
        elif m.weapon in ("staff", "lute") and atk_prog < 0.6:
            st_x = int(hand_x + wux * (r + 14))
            st_y = int(hand_y + wuy * (r + 14))
            pygame.draw.circle(surface, m.color, (st_x, st_y), int(6 + atk_prog * 12), 2)

    if m.weapon in ("sword", "greatsword", "katana", "cleaver"):
        w_len = r + (18 if m.weapon == "greatsword" else 13)
        w_col = GOLD_BRIGHT if m.rarity in ("Legendary", "Mythical") else WHITE
        pygame.draw.line(surface, w_col, (hand_x, hand_y), (hand_x + wux * w_len, hand_y + wuy * w_len),
                         4 if m.weapon == "greatsword" else 3)
    elif m.weapon in ("dual_sword", "dual_dagger", "dual_axe", "fist"):
        for side in (-1, 1):
            hx = ix + px_perp * side * (r * 0.65) + wux * (4.0 + thrust_off)
            hy = iy + py_perp * side * (r * 0.65) + wuy * (4.0 + thrust_off)
            pygame.draw.line(surface, WHITE, (hx, hy), (hx + wux * (r + 9), hy + wuy * (r + 9)), 3)
    elif m.weapon in ("spear", "trident", "pole", "halberd"):
        pygame.draw.line(surface, CYAN, (hand_x - wux * 6, hand_y - wuy * 6),
                         (hand_x + wux * (r + 20), hand_y + wuy * (r + 20)), 3)
    elif m.weapon in ("axe", "hammer", "club", "scythe"):
        tip_x, tip_y = hand_x + wux * (r + 14), hand_y + wuy * (r + 14)
        pygame.draw.line(surface, (165, 125, 80), (hand_x, hand_y), (tip_x, tip_y), 3)
        pygame.draw.circle(surface, GRAY if m.weapon == "club" else ORANGE, (int(tip_x), int(tip_y)), 6)
    elif m.weapon == "shield":
        s1 = (ix + ux * (r + 3) + px_perp * 11, iy + uy * (r + 3) + py_perp * 11)
        s2 = (ix + ux * (r + 3) - px_perp * 11, iy + uy * (r + 3) - py_perp * 11)
        pygame.draw.line(surface, GOLD_BRIGHT, s1, s2, 6)
    elif m.weapon in ("bow", "crossbow"):
        arc_rect = pygame.Rect(ix - r - 5, iy - r - 5, (r + 5) * 2, (r + 5) * 2)
        pygame.draw.arc(surface, (210, 165, 85), arc_rect, -ang - 0.85, -ang + 0.85, 3)
    elif m.weapon in ("gun", "dual_gun", "sniper", "gatling", "cannon"):
        g_len = r + (18 if m.weapon == "sniper" else 13)
        pygame.draw.line(surface, (70, 75, 90), (hand_x, hand_y), (hand_x + wux * g_len, hand_y + wuy * g_len), 5)
    elif m.weapon in ("staff", "lute"):
        tip_x, tip_y = hand_x + wux * (r + 13), hand_y + wuy * (r + 13)
        pygame.draw.line(surface, (180, 140, 85), (hand_x, hand_y), (tip_x, tip_y), 3)
        pygame.draw.circle(surface, m.color, (int(tip_x), int(tip_y)), 5)

    for side in (-1, 1):
        ex = ix + ux * (r * 0.45) + px_perp * side * 4
        ey = iy + uy * (r * 0.45) + py_perp * side * 4
        pygame.draw.circle(surface, BLACK, (int(ex), int(ey)), 2)

    if m.rarity in ("Legendary", "Mythical"):
        crown = [(ix - 8, iy - r - 2), (ix - 4, iy - r - 9), (ix, iy - r - 4), (ix + 4, iy - r - 9),
                 (ix + 8, iy - r - 2)]
        pygame.draw.polygon(surface, GOLD_BRIGHT, crown)

    bw = max(32, r * 2)
    bx, by = ix - bw // 2, iy - r - 12
    pygame.draw.rect(surface, (30, 30, 35), (bx, by, bw, 4))
    hr = max(0.0, min(1.0, m.hp / max(1.0, m.max_hp)))
    pygame.draw.rect(surface, GREEN, (bx, by, int(bw * hr), 4))
    if m.armor_hp > 0:
        ar = max(0.0, min(1.0, m.armor_hp / max(1.0, m.max_armor_hp)))
        pygame.draw.rect(surface, CYAN, (bx, by - 4, int(bw * ar), 3))
# ================= minion_system.py (ส่วนที่ 24a / 25) =================
class MinionSystem:
    def __init__(self):
        self.owned = {}
        self.equipped = []
        self.max_equip = 10
        self.selected_id = "m_001"
        self.last_roll_minion = None
        self.ui_filter = "ALL"
        self.ui_page = 0

    def roll_gacha(self, menu):
        cost = 15
        if getattr(menu, "diamonds", 0) < cost:
            return None
        menu.diamonds -= cost

        # เรตสุ่ม 6 ระดับ: Common 44%, Uncommon 28%, Rare 16%, Epic 8%, Legendary 3.2%, Mythical 0.8%
        r = random.random()
        if r <= 0.44:
            rar = "Common"
        elif r <= 0.72:
            rar = "Uncommon"
        elif r <= 0.88:
            rar = "Rare"
        elif r <= 0.96:
            rar = "Epic"
        elif r <= 0.992:
            rar = "Legendary"
        else:
            rar = "Mythical"

        pool = [m for m in MINIONS_DB.values() if m["rarity"] == rar]
        if not pool:
            pool = list(MINIONS_DB.values())
        picked = random.choice(pool)
        mid = picked["id"]
        if mid not in self.owned:
            self.owned[mid] = {"count": 1, "lv": 1}
        else:
            self.owned[mid]["count"] += 1

        self.last_roll_minion = picked
        self.selected_id = mid
        return picked

    def toggle_equip(self, mid):
        if mid not in self.owned:
            return
        limit = getattr(self, "max_equip", 10)
        if mid in self.equipped:
            self.equipped.remove(mid)
        elif len(self.equipped) < limit:
            self.equipped.append(mid)
# ================= minion_system.py (ส่วนที่ 24b / 25) =================
    def get_upgrade_cost(self, lv):
        req_dupes = 1 + (lv // 20)
        req_gold = 350 + lv * 50
        return req_dupes, req_gold

    def upgrade_minion(self, mid, menu):
        if mid not in self.owned:
            return
        data = self.owned[mid]
        if data["lv"] >= MAX_MINION_LEVEL:
            return
        req_d, req_g = self.get_upgrade_cost(data["lv"])
        if data["count"] >= req_d and menu.gold >= req_g:
            data["count"] -= req_d
            menu.gold -= req_g
            data["lv"] += 1

    def spawn_active_minions(self, x, y, orbs_sys=None):
        active_list = []
        limit = getattr(self, "max_equip", 10)
        valid_ids = [mid for mid in self.equipped[:limit] if mid in self.owned and mid in MINIONS_DB]
        total = max(1, len(valid_ids))
        for idx, mid in enumerate(valid_ids):
            lv = self.owned[mid]["lv"]
            ang = idx * (2 * math.pi / total)
            dist_r = 56 if total > 5 else 48
            m_unit = ActiveMinion(mid, lv, x + math.cos(ang) * dist_r, y + math.sin(ang) * dist_r)
            if orbs_sys is not None:
                eq_orbs = orbs_sys.get_equipped_orbs_for_minion(mid, lv)
                orbs_sys.apply_orbs_to_unit_stats(m_unit, eq_orbs)
            active_list.append(m_unit)
        return active_list

    def to_dict(self):
        return {"owned": self.owned, "equipped": self.equipped}

    def from_dict(self, d):
        if isinstance(d, dict):
            self.owned = d.get("owned", {})
            limit = getattr(self, "max_equip", 10)
            self.equipped = [m for m in d.get("equipped", []) if m in MINIONS_DB][:limit]

    def _wrap_text(self, text, font, max_w):
        words = text.split(" ")
        lines, cur = [], ""
        for word in words:
            test = (cur + " " + word).strip()
            if font.size(test)[0] <= max_w:
                cur = test
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def handle_ui_action(self, act, val):
        if act == "FILTER_RARITY":
            self.ui_filter = val
            self.ui_page = 0
        elif act == "PAGE_PREV":
            self.ui_page = max(0, self.ui_page - 1)
        elif act == "PAGE_NEXT":
            self.ui_page += 1
        elif act == "PICK_MINION":
            self.selected_id = val
        elif act == "TOGGLE_MINION":
            self.toggle_equip(val)
# ================= minion_system.py (ส่วนที่ 25 / 25) =================
    def draw_minion_screen(self, surface, mouse_pos, menu):
        w, h = surface.get_size()
        surface.fill((18, 20, 27))
        btns = []

        limit = getattr(self, "max_equip", 10)
        pygame.draw.rect(surface, (28, 30, 38), (0, 0, w, 58))
        pygame.draw.line(surface, (60, 70, 90), (0, 58), (w, 58), 2)
        surface.blit(
            font_lg.render(f"ค่ายฝึก & จัดทีมลูกสมุน ({len(MINIONS_DB)} ตัว | สูงสุด {limit} ตัว)", True, YELLOW),
            (20, 13))
        top_r = font_sm.render(
            f"Gold: {menu.gold} | เพชร: {getattr(menu, 'diamonds', 0)} | ทีม: {len(self.equipped)}/{limit}", True, CYAN)
        surface.blit(top_r, (w - top_r.get_width() - 20, 20))

        filters = ["ALL", "Common", "Uncommon", "Rare", "Epic", "Legendary", "Mythical"]
        fx = 22
        for f_name in filters:
            fw = 96 if f_name != "ALL" else 68
            f_rect = pygame.Rect(fx, 66, fw, 28)
            is_act = (self.ui_filter == f_name)
            f_col = MINION_RARITY_COLS.get(f_name, CYAN)
            pygame.draw.rect(surface, (50, 60, 80) if is_act else (28, 32, 42), f_rect, border_radius=6)
            pygame.draw.rect(surface, f_col if is_act else GRAY, f_rect, 2 if is_act else 1, border_radius=6)
            lbl = font_sm.render("ทั้งหมด" if f_name == "ALL" else f_name, True, f_col if is_act else WHITE)
            surface.blit(lbl, (f_rect.centerx - lbl.get_width() // 2, f_rect.centery - lbl.get_height() // 2))
            btns.append(("FILTER_RARITY", f_name, f_rect))
            fx += fw + 6

        filtered_ids = [mid for mid, info in MINIONS_DB.items() if
                        self.ui_filter == "ALL" or info["rarity"] == self.ui_filter]
        per_page = 15
        total_pages = max(1, (len(filtered_ids) + per_page - 1) // per_page)
        self.ui_page = max(0, min(self.ui_page, total_pages - 1))
        page_ids = filtered_ids[self.ui_page * per_page: (self.ui_page + 1) * per_page]

        left_x, left_y = 22, 102
        cols = 3
        gap_x, gap_y = 9, 8
        left_area_w = int(w * 0.62)
        card_w = (left_area_w - gap_x * (cols - 1)) // cols
        card_h = max(84, (h - left_y - 102 - gap_y * 4) // 5)

        for idx, mid in enumerate(page_ids):
            c_i = idx % cols
            r_i = idx // cols
            cx = left_x + c_i * (card_w + gap_x)
            cy = left_y + r_i * (card_h + gap_y)
            rect = pygame.Rect(cx, cy, card_w, card_h)

            info = MINIONS_DB[mid]
            own = self.owned.get(mid)
            r_col = MINION_RARITY_COLS.get(info["rarity"], WHITE)
            is_sel = (self.selected_id == mid)
            is_eq = (mid in self.equipped)

            bg = (46, 54, 72) if is_sel else ((32, 38, 50) if own else (22, 24, 30))
            pygame.draw.rect(surface, bg, rect, border_radius=8)
            pygame.draw.rect(surface, YELLOW if is_sel else (r_col if own else GRAY), rect, 3 if is_sel else 2,
                             border_radius=8)

            pygame.draw.circle(surface, info["color"] if own else GRAY, (cx + 20, cy + 25), 11)
            pygame.draw.circle(surface, WHITE, (cx + 20, cy + 25), 11, 1)

            surface.blit(font_sm.render(info["name"][:18], True, r_col if own else GRAY), (cx + 38, cy + 6))
            surface.blit(
                font_sm.render(f"[{info['rarity']}] เกิด {int(info['respawn'])}วิ", True, WHITE if own else GRAY),
                (cx + 38, cy + 24))

            if own:
                surface.blit(font_sm.render(f"Lv.{own['lv']}/100 | ซ้ำ: {own['count']}", True, GREEN),
                             (cx + 10, cy + 46))
            else:
                surface.blit(font_sm.render("ยังไม่ได้รับ", True, RED), (cx + 10, cy + 46))

            if is_eq:
                slot_no = self.equipped.index(mid) + 1
                surface.blit(font_sm.render(f"[ร่วมรบช่อง {slot_no}]", True, YELLOW), (cx + 10, cy + 64))

            btns.append(("PICK_MINION", mid, rect))

        nav_y = h - 92
        prev_rect = pygame.Rect(left_x, nav_y, 110, 30)
        next_rect = pygame.Rect(left_x + left_area_w - 110, nav_y, 110, 30)
        pygame.draw.rect(surface, (55, 65, 85) if self.ui_page > 0 else (30, 32, 40), prev_rect, border_radius=6)
        pygame.draw.rect(surface, (55, 65, 85) if self.ui_page < total_pages - 1 else (30, 32, 40), next_rect,
                         border_radius=6)
        surface.blit(font_sm.render("< ก่อนหน้า", True, WHITE), (prev_rect.x + 22, prev_rect.y + 6))
        surface.blit(font_sm.render("ถัดไป >", True, WHITE), (next_rect.x + 30, next_rect.y + 6))
        pg_lbl = font_sm.render(f"หน้า {self.ui_page + 1} / {total_pages} ({len(filtered_ids)} ตัว)", True, CYAN)
        surface.blit(pg_lbl, (left_x + left_area_w // 2 - pg_lbl.get_width() // 2, nav_y + 6))
        btns.append(("PAGE_PREV", None, prev_rect))
        btns.append(("PAGE_NEXT", None, next_rect))

        right_x = left_x + left_area_w + 16
        right_w = w - right_x - 22
        panel = pygame.Rect(right_x, 66, right_w, h - 130)
        pygame.draw.rect(surface, (26, 30, 40), panel, border_radius=12)

        cur_info = MINIONS_DB.get(self.selected_id, MINIONS_DB["m_001"])
        own = self.owned.get(self.selected_id)
        r_col = MINION_RARITY_COLS.get(cur_info["rarity"], WHITE)
        pygame.draw.rect(surface, r_col, panel, 2, border_radius=12)

        surface.blit(font_lg.render(cur_info["name"], True, r_col), (right_x + 18, panel.y + 14))
        surface.blit(
            font_md.render(f"ระดับ: {cur_info['rarity']}  |  เกิดใหม่: {int(cur_info['respawn'])} วิ", True, YELLOW),
            (right_x + 18, panel.y + 50))

        t_str = "ทุกเผ่า (19 สี)" if len(cur_info["tribes"]) >= 19 else (
            ", ".join(cur_info["tribes"]).upper() if cur_info["tribes"] else "ไม่มี")
        surface.blit(font_sm.render(f"ชนะทางเผ่า: {t_str[:38]}", True, ORANGE), (right_x + 18, panel.y + 82))

        from lang_system import translate_text
        desc_tr = translate_text(cur_info["desc"], getattr(menu, "language", "TH"))
        desc_lines = self._wrap_text(desc_tr, font_sm, right_w - 36)
        for di, line in enumerate(desc_lines[:5]):
            surface.blit(font_sm.render(line, True, WHITE), (right_x + 18, panel.y + 108 + di * 21))

        if own:
            cur_lv = own["lv"]
            mult = 1.0 + (cur_lv - 1) * 0.20
            cur_hp = cur_info["hp"] * mult
            cur_dmg = cur_info["dmg"] * mult
            surface.blit(
                font_md.render(f"เลเวล: Lv.{cur_lv} / {MAX_MINION_LEVEL} ({100 + (cur_lv - 1) * 20}%)", True, CYAN),
                (right_x + 18, panel.y + 224))
            surface.blit(font_sm.render(f"HP: {cur_hp:.0f} | ATK: {cur_dmg:.0f} | ซ้ำ: {own['count']}", True, GREEN),
                         (right_x + 18, panel.y + 254))

            # ปุ่มติดตั้งลูกแก้วให้ลูกสมุน (Lv.<20 ใส่ได้ 1 ช่อง | Lv.20+ ใส่ได้ 2 ช่อง)
            max_orb_slots = 2 if cur_lv >= 20 else 1
            orb_btn = pygame.Rect(right_x + 18, panel.bottom - 176, right_w - 36, 44)
            pygame.draw.rect(surface, (0, 145, 170), orb_btn, border_radius=8)
            pygame.draw.rect(surface, (140, 255, 250), orb_btn, 2, border_radius=8)
            ot_lbl = font_md.render(f"ลูกแก้ว ORB (สูงสุด {max_orb_slots} ช่อง)", True, WHITE)
            surface.blit(ot_lbl,
                         (orb_btn.centerx - ot_lbl.get_width() // 2, orb_btn.centery - ot_lbl.get_height() // 2))
            btns.append(("OPEN_MINION_ORB", (self.selected_id, cur_lv), orb_btn))

            limit = getattr(self, "max_equip", 10)
            is_eq = (self.selected_id in self.equipped)
            can_eq = is_eq or len(self.equipped) < limit
            eq_btn = pygame.Rect(right_x + 18, panel.bottom - 122, right_w - 36, 46)

            pygame.draw.rect(surface, (200, 70, 70) if is_eq else ((60, 195, 95) if can_eq else GRAY), eq_btn,
                             border_radius=8)
            pygame.draw.rect(surface, WHITE, eq_btn, 2, border_radius=8)
            et = font_md.render("ถอดออกจากทีม" if is_eq else f"ส่งลงสนามรบ (สูงสุด {limit} ตัว)", True, WHITE)
            surface.blit(et, (eq_btn.centerx - et.get_width() // 2, eq_btn.centery - et.get_height() // 2))
            btns.append(("TOGGLE_MINION", self.selected_id, eq_btn))

            req_d, req_g = self.get_upgrade_cost(cur_lv)
            up_btn = pygame.Rect(right_x + 18, panel.bottom - 64, right_w - 36, 46)
            can_up = (cur_lv < MAX_MINION_LEVEL and own["count"] >= req_d and menu.gold >= req_g)
            pygame.draw.rect(surface, (65, 135, 235) if can_up else (55, 60, 75), up_btn, border_radius=8)
            pygame.draw.rect(surface, WHITE, up_btn, 1, border_radius=8)
            ut_str = "MAX LEVEL (100)" if cur_lv >= MAX_MINION_LEVEL else f"อัปเกรด Lv.{cur_lv + 1} ({req_d}ตัวซ้ำ + {req_g}G)"
            ut = font_sm.render(ut_str, True, WHITE if can_up else GRAY)
            surface.blit(ut, (up_btn.centerx - ut.get_width() // 2, up_btn.centery - ut.get_height() // 2))
            btns.append(("UPGRADE_MINION", self.selected_id, up_btn))
        else:
            surface.blit(font_md.render("ยังไม่มีลูกสมุนตัวนี้", True, RED), (right_x + 18, panel.y + 230))
            surface.blit(font_sm.render("สุ่มรับได้จากตู้ GACHA (ใช้ 15 เพชร)", True, GRAY),
                         (right_x + 18, panel.y + 258))

        back_rect = pygame.Rect(w // 2 - 110, h - 54, 220, 42)
        pygame.draw.rect(surface, (80, 85, 100), back_rect, border_radius=8)
        pygame.draw.rect(surface, WHITE, back_rect, 2, border_radius=8)
        bt = font_md.render("กลับหน้าหลัก", True, WHITE)
        surface.blit(bt, (back_rect.centerx - bt.get_width() // 2, back_rect.centery - bt.get_height() // 2))
        btns.append(("BACK", None, back_rect))

        return btns

