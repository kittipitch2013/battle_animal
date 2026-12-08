# ================= treasure_menu_system.py (ส่วนที่ 1 / 7) =================
import pygame
import random
from settings import *

GOLD_BRIGHT = (255, 225, 105)

# 1. หีบสมบัติเปิดรับรางวัลทันที (สุ่มดรอปหลังจบด่านโอกาส 50%)
TREASURE_DB = {
    "tr_silver": {
        "id": "tr_silver",
        "name": "1. หีบสมบัติเงินโบราณ",
        "color": (200, 210, 225),
        "reward_type": "gold",
        "reward_amt": 250,
    },
    "tr_gold": {
        "id": "tr_gold",
        "name": "2. หีบสมบัติทองคำราชันย์",
        "color": (255, 200, 50),
        "reward_type": "gold",
        "reward_amt": 800,
    },
    "tr_diamond": {
        "id": "tr_diamond",
        "name": "3. หีบสมบัติผลึกเพชรนิรันดร์",
        "color": (70, 230, 255),
        "reward_type": "diamonds",
        "reward_amt": 30,
    },
}

# 2. สมบัติสะสมประจำโลก 1 - 5 (โลกละ 10 เซ็ต = รวม 50 เซ็ต, เซ็ตละสูงสุด 10 ชิ้น)
STAGE_RELIC_SETS = []


def _build_50_relic_sets():
    world_relic_defs = {
        1: [
            ("ตราสัญลักษณ์ผู้กล้า",       "+5% ดาเมจทั้งหมด/ชิ้น",                  {"dmg_pct": 0.05},      (120, 230, 150)),
            ("โล่ศิลาปราการเหล็ก",       "+6% Max HP/ชิ้น",                         {"hp_pct": 0.06},       (80, 185, 255)),
            ("นาฬิกาทรายกาลเวลา",       "-1% คูลดาวน์สกิล/ชิ้น",                   {"cdr": 0.01},          (190, 110, 255)),
            ("ขนนกวายุพัดพา",           "+8% ความเร็วโจมตี/ชิ้น",                  {"aspd_pct": 0.08},     (255, 195, 65)),
            ("แกนศิลาฟื้นฟูชีวิต",         "+25 เกราะ & +1.5 HP/วิ ต่อชิ้น",          {"armor_flat": 25.0, "hp_regen": 1.5}, (90, 235, 225)),
            ("เขี้ยวหมาป่าคมกริบ",        "+2% คริ & +8% แรงคริ/ชิ้น",               {"crit_rate": 0.02, "crit_dmg": 0.08}, (255, 85, 95)),
            ("เหรียญทองคำนำโชค",        "+10% โบนัสทองที่ได้รับ/ชิ้น",             {"gold_pct": 0.10},     (255, 225, 90)),
            ("ผลึกโลหิตแวมไพร์",         "+0.4% ดูดเลือดจากดาเมจ/ชิ้น",            {"lifesteal": 0.004},   (235, 65, 120)),
            ("หอกทะลวงเกราะเหล็ก",      "+1.5% เจาะเกราะกาย/เวทย์ ต่อชิ้น",         {"pen_pct": 0.015},     (110, 220, 255)),
            ("มงกุฎราชันย์โลกที่ 1",       "+12% ดาเมจ & +1% ลดดาเมจที่ได้รับ/ชิ้น",  {"dmg_pct": 0.12, "dmg_reduce": 0.01}, (255, 215, 70)),
        ],
        2: [
            ("หน้ากากฟาโรห์ทองคำ",       "+8% ดาเมจทั้งหมด/ชิ้น",                  {"dmg_pct": 0.08},      (245, 195, 75)),
            ("เกราะทรายนิรันดร์",         "+9% Max HP/ชิ้น",                         {"hp_pct": 0.09},       (225, 175, 90)),
            ("เข็มทิศพายุทะเลทราย",     "+4 ความเร็วเคลื่อนที่ & +8% ตีเร็ว/ชิ้น",   {"move_speed": 4.0, "aspd_pct": 0.08}, (255, 215, 100)),
            ("เหล็กในแมงป่องพิษ",       "+2.0% เจาะเกราะกาย/เวทย์ ต่อชิ้น",         {"pen_pct": 0.020},     (145, 225, 95)),
            ("จอกโลหิตสุริยัน",           "+0.5% ดูดเลือดจากดาเมจ/ชิ้น",            {"lifesteal": 0.005},   (240, 85, 95)),
            ("ศิลาจารึกพีระมิด",          "+45 เกราะ & +1.2% ลดดาเมจ/ชิ้น",          {"armor_flat": 45.0, "dmg_reduce": 0.012}, (195, 165, 110)),
            ("คทาสุริยเทพ",             "+3% คริ & +12% แรงคริ/ชิ้น",              {"crit_rate": 0.03, "crit_dmg": 0.12}, (255, 145, 55)),
            ("หีบสมบัติคาราวาน",         "+15% โบนัสทองที่ได้รับ/ชิ้น",             {"gold_pct": 0.15},     (255, 230, 85)),
            ("นาฬิกาทรายต้องสาป",       "-1% คูลดาวน์ & +3.0 HP/วิ ต่อชิ้น",         {"cdr": 0.01, "hp_regen": 3.0}, (195, 125, 245)),
            ("หัวใจฟาโรห์สุริยันทมิฬ",     "+18% ดาเมจ & +2% เจาะเกราะ/ชิ้น",         {"dmg_pct": 0.18, "pen_pct": 0.02}, (255, 200, 50)),
        ],
        3: [
            ("ชิปประมวลผลโอเมก้า",      "+12% ดาเมจทั้งหมด/ชิ้น",                 {"dmg_pct": 0.12},      (65, 215, 255)),
            ("เกราะนาโนไทเทเนียม",       "+12% Max HP & +65 เกราะ/ชิ้น",             {"hp_pct": 0.12, "armor_flat": 65.0}, (110, 185, 245)),
            ("บูสเตอร์ไอพ่นไซเบอร์",      "+6 ความเร็วเคลื่อนที่ & +12% ตีเร็ว/ชิ้น",  {"move_speed": 6.0, "aspd_pct": 0.12}, (85, 245, 225)),
            ("เลเซอร์เจาะเกราะควอนตัม",   "+2.5% เจาะเกราะกาย/เวทย์ ต่อชิ้น",         {"pen_pct": 0.025},     (165, 115, 255)),
            ("เครื่องดูดพลังงานชีวิต",     "+0.6% ดูดเลือด & +4.5 HP/วิ ต่อชิ้น",      {"lifesteal": 0.006, "hp_regen": 4.5}, (95, 245, 165)),
            ("โล่สนามแม่เหล็ก",          "+1.5% ลดดาเมจที่ได้รับ/ชิ้น",             {"dmg_reduce": 0.015},  (75, 165, 255)),
            ("เลนส์เล็งเป้าอัจฉริยะ",      "+3.5% คริ & +15% แรงคริ/ชิ้น",            {"crit_rate": 0.035, "crit_dmg": 0.15}, (255, 215, 75)),
            ("เหมืองขุดคริปโตจักรกล",     "+20% โบนัสทองที่ได้รับ/ชิ้น",             {"gold_pct": 0.20},     (255, 235, 95)),
            ("แกนเร่งเวลาอาร์เคน",        "-1.2% คูลดาวน์ & +12% ดาเมจ/ชิ้น",        {"cdr": 0.012, "dmg_pct": 0.12}, (185, 95, 255)),
            ("แกนกลางจักรพรรดิไซเบอร์",   "+25% ดาเมจ & +2.5% เจาะเกราะ/ชิ้น",       {"dmg_pct": 0.25, "pen_pct": 0.025}, (70, 235, 255)),
        ],
        4: [
            ("เขี้ยวอสูรแห่งอเวจี",        "+16% ดาเมจทั้งหมด/ชิ้น",                 {"dmg_pct": 0.16},      (255, 85, 65)),
            ("เกล็ดมังกรเพลิงกัลป์",       "+15% Max HP & +90 เกราะ/ชิ้น",             {"hp_pct": 0.15, "armor_flat": 90.0}, (245, 115, 55)),
            ("ปีกปีศาจความเร็วแสง",      "+8 ความเร็วเคลื่อนที่ & +15% ตีเร็ว/ชิ้น",  {"move_speed": 8.0, "aspd_pct": 0.15}, (255, 65, 115)),
            ("ตรีศูลทะลวงวิญญาณ",        "+3.0% เจาะเกราะกาย/เวทย์ ต่อชิ้น",         {"pen_pct": 0.030},     (235, 95, 185)),
            ("จอกโลหิตจอมมาร",          "+0.8% ดูดเลือด & +6.0 HP/วิ ต่อชิ้น",      {"lifesteal": 0.008, "hp_regen": 6.0}, (215, 40, 85)),
            ("เกราะหนามอเวจี",          "+1.8% ลดดาเมจที่ได้รับ/ชิ้น",             {"dmg_reduce": 0.018},  (185, 65, 65)),
            ("ดวงตาแห่งความคลั่ง",        "+4% คริ & +18% แรงคริ/ชิ้น",              {"crit_rate": 0.04, "crit_dmg": 0.18}, (255, 165, 55)),
            ("ขุมทรัพย์ใต้พิภพ",           "+25% โบนัสทองที่ได้รับ/ชิ้น",             {"gold_pct": 0.25},     (255, 215, 70)),
            ("นาฬิกาเพลิงนิรันดร์",        "-1.5% คูลดาวน์ & +16% ดาเมจ/ชิ้น",        {"cdr": 0.015, "dmg_pct": 0.16}, (245, 75, 145)),
            ("หัวใจจอมมารเพลิงอเวจี",     "+32% ดาเมจ & +0.8% ดูดเลือด/ชิ้น",        {"dmg_pct": 0.32, "lifesteal": 0.008}, (255, 70, 45)),
        ],
        5: [
            ("ดาบแสงแห่งทวยเทพ",        "+22% ดาเมจทั้งหมด/ชิ้น",                 {"dmg_pct": 0.22},      (255, 230, 105)),
            ("เกราะทองคำอมตะ",          "+20% Max HP & +120 เกราะ/ชิ้น",            {"hp_pct": 0.20, "armor_flat": 120.0}, (255, 215, 85)),
            ("ปีกวาลคิรีสวรรค์",           "+10 ความเร็วเคลื่อนที่ & +20% ตีเร็ว/ชิ้น", {"move_speed": 10.0, "aspd_pct": 0.20}, (120, 235, 255)),
            ("หอกพิพากษาทะลวงสวรรค์",    "+3.5% เจาะเกราะกาย/เวทย์ ต่อชิ้น",         {"pen_pct": 0.035},     (225, 145, 255)),
            ("น้ำพุศักดิ์สิทธิ์นิรันดร์",      "+1.0% ดูดเลือด & +8.5 HP/วิ ต่อชิ้น",      {"lifesteal": 0.010, "hp_regen": 8.5}, (110, 255, 180)),
            ("โล่บัลลังก์พระเจ้า",          "+2.2% ลดดาเมจที่ได้รับ/ชิ้น",             {"dmg_reduce": 0.022},  (255, 200, 75)),
            ("เนตรสวรรค์ไร้พ่าย",         "+5% คริ & +22% แรงคริ/ชิ้น",              {"crit_rate": 0.05, "crit_dmg": 0.22}, (255, 245, 120)),
            ("คลังสมบัติสรวงสวรรค์",      "+30% โบนัสทองที่ได้รับ/ชิ้น",             {"gold_pct": 0.30},     (255, 225, 80)),
            ("วงแหวนกาลเวลาอนันต์",      "-1.8% คูลดาวน์ & +22% ดาเมจ/ชิ้น",        {"cdr": 0.018, "dmg_pct": 0.22}, (135, 215, 255)),
            ("หัวใจพระเจ้าผู้สร้างอนันตกาล", "+45% ดาเมจ & +3.5% เจาะเกราะ/ชิ้น",       {"dmg_pct": 0.45, "pen_pct": 0.035}, (255, 240, 140)),
        ],
    }

    for w_num in range(1, 6):
        w_start = (w_num - 1) * 50 + 1
        for idx, (r_name, r_desc, r_stats, r_col) in enumerate(world_relic_defs[w_num]):
            s_min = w_start + idx * 5
            s_max = s_min + 4
            STAGE_RELIC_SETS.append({
                "id": f"rel_w{w_num}_{idx + 1}",
                "world": w_num,
                "name": f"{idx + 1}. {r_name}",
                "stages": (s_min, s_max),
                "max": 10,
                "color": r_col,
                "desc": f"ด่าน {s_min}-{s_max}: {r_desc}",
                "stats": r_stats,
            })


_build_50_relic_sets()
# ================= treasure_menu_system.py (ส่วนที่ 2 / 7) =================
UPDATE_NEWS_LIST = [
    ("v4.0 — อัปเดตครั้งยิ่งใหญ่ 5 โลก 19 เผ่า (262 ชนิดสัตว์)", "เพิ่มระบบ 19 เผ่าสัตว์น่ารัก 32 ชนิด พร้อมสมุดภาพการ์ตูนและหน้าต่างสเตตัสเชิงลึก"),
    ("v3.0 — ขยายแผนที่ 5 โลก (250 ด่าน) + World VIP 10 ด่าน", "ปรับรูปแบบด่านให้ล็อกศัตรูตายตัวทุกด่าน พร้อมดันเจี้ยน VIP อ้างอิงจากทั้ง 5 โลก"),
    ("v2.9 — สมบัติสะสม 50 เซ็ต (โลกละ 10 เซ็ต)", "เพิ่มพลังพิเศษจากสมบัติ: ดูดเลือด เจาะเกราะ กายาเหล็กไหลลดดาเมจ และเพิ่มความเร็วเคลื่อนที่"),
    ("v2.8 — เพิ่ม 5 ฮีโร่ใหม่ (ครบ 30 ตัวละคร)", "Fenrir นายพรานหมาป่า, Eclipse สุริยันจันทรา, Behemoth อสูรเขมือบ, Portal จอมเวทมิติ, Raven ขนอีกาทมิฬ"),
    ("v2.3 — ระบบลูกสมุน 15 ตัว & การ์ดพลัง 60 ใบ", "อัปเกรดลูกสมุน การ์ดพลัง และอุปกรณ์สวมใส่ได้สูงสุด Lv.100"),
]

ACHIEVEMENTS_MILESTONES = [
    ("ach_time_1", "นักผจญภัยหน้าใหม่", "เล่นเกมสะสมครบ 5 นาที", "playtime", 300),
    ("ach_time_2", "ผู้พิทักษ์แห่งรัตติกาล", "เล่นเกมสะสมครบ 30 นาที", "playtime", 1800),
    ("ach_time_3", "ตำนานผู้ไม่หลับใหล", "เล่นเกมสะสมครบ 2 ชั่วโมง", "playtime", 7200),
    ("ach_kill_1", "นักล่ามอนสเตอร์", "กำจัดศัตรูสะสมครบ 250 ตัว", "kills", 250),
    ("ach_kill_2", "เพชฌฆาตไร้ปรานี", "กำจัดศัตรูสะสมครบ 2,500 ตัว", "kills", 2500),
    ("ach_boss_1", "ผู้ปราบบอส", "กำจัดบอสสะสมครบ 15 ตัว", "boss_kills", 15),
    ("ach_stage_1", "ผู้พิชิตโลกที่ 1", "ผ่านด่านสูงสุดถึงด่าน 50", "max_stage", 50),
    ("ach_stage_2", "ราชันย์แห่ง 5 โลก", "พิชิตด่านสุดท้ายของโลกที่ 5 (ด่าน 250)", "max_stage", 250),
]

TRIBE_THAI_NAMES = {
    "white": "เผ่าสีขาว (ไร้คุณสมบัติ)",
    "red": "เผ่าสีแดง (อึดถึก เกราะหนา)",
    "black": "เผ่าสีดำ (ว่องไว ตีรัว)",
    "gold": "เผ่าสีทอง (เพิ่มเกราะระยะสั้น)",
    "alien": "เผ่าเอเลี่ยน (บาเรียฟื้นฟูได้)",
    "thunder": "เผ่าสายฟ้า (ระเบิดสายฟ้า)",
    "metal": "เผ่าโลหะ (โดนตีเข้า 1 แพ้คริติคอล)",
    "god": "เผ่าเทพ (พรนางฟ้า เกิดใหม่ 1 รอบ)",
    "bone": "เผ่ากระดูก (ดูดเลือดเมื่อโจมตี)",
    "demon": "เผ่าปีศาจ (ลดเกราะ & ติดพิษ)",
    "star": "เผ่าดาว (วาร์ปเป้าหมายถอยหลัง)",
    "ai": "เผ่า AI (อมตะชั่วคราวเมื่อ HP < 50%)",
    "water": "เผ่าน้ำ (ฮีลตัวเองเป็นระยะ)",
    "zombie": "เผ่าซอมบี้ (มุดดินข้ามแนวหน้า)",
    "ice": "เผ่าน้ำแข็ง (แช่แข็ง Freeze 100%)",
    "venom": "เผ่า Venom (ล่องหนชั่วคราว)",
    "relic": "เผ่าซากวัตถุ (สถานะเชื่องช้า)",
    "king": "เผ่าคิง (คอมโบสกิลซ้อนทับ)",
    "aku": "เผ่าอากุ (สะท้อนดาเมจ + ลำแสงก่อนตาย)",
}

ENEMY_INDEX_DB = []
# ================= treasure_menu_system.py (ส่วนที่ 3 / 7) =================
def _describe_traits_detail(traits):
    """แปลสกิลและพาสซีฟทั้งหมดเป็นคำอธิบายเชิงลึกและคำอธิบายย่อ"""
    lines = []
    short_tags = []

    if traits.get("flying"):
        lines.append("• บินกลางอากาศ: เคลื่อนที่คล่องตัวสูง")
    if traits.get("metal"):
        lines.append("• เกราะเหล็กกล้า: รับดาเมจทุกชนิดเหลือ 1 หน่วย (ยกเว้นโดน คริติคอล เข้าเต็ม 100%)")
        short_tags.append("เข้า 1 (แพ้ทางคริ)")
    if "revive" in traits:
        lines.append(f"• พรจากนางฟ้า: เกิดใหม่ได้ {traits['revive']} รอบ (ฟื้น HP 100% หลังตาย 1.5 วิ)")
        short_tags.append("เกิดใหม่ 1 รอบ")
    if traits.get("survive"):
        lines.append("• ชีวิตรอด: เมื่อโดนดาเมจถึงตายครั้งแรกจะรอดเหลือ HP 1 (1 ครั้ง/ชีวิต)")
        short_tags.append("รอดตาย HP 1")
    if "barrier_regen" in traits:
        pct, wait_s = traits["barrier_regen"]
        lines.append(f"• บาเรียฟื้นฟู: ฟื้นฟูบาเรีย {int(pct*100)}%/วิ เมื่อไม่โดนโจมตี {wait_s:.1f} วินาที")
        short_tags.append("บาเรียฟื้นฟูได้")
    if "hp_regen" in traits:
        pct, iv = traits["hp_regen"]
        lines.append(f"• ฟื้นฟูพลังชีวิต: ฮีลตัวเอง {int(pct*100)}% ของ Max HP ทุกๆ {iv:.1f} วินาที")
        short_tags.append(f"ฮีล {int(pct*100)}%/{iv:.0f}วิ")
    if "lifesteal" in traits:
        lines.append(f"• ดูดเลือด: ฟื้นฟู HP {int(traits['lifesteal']*100)}% ของดาเมจที่ทำได้ทุกครั้ง")
        short_tags.append(f"ดูดเลือด {int(traits['lifesteal']*100)}%")
    if "immortal_50" in traits:
        dur, cd = traits["immortal_50"]
        lines.append(f"• ระบบป้องกัน AI: อมตะนาน {dur:.1f} วิ เมื่อ HP ต่ำกว่า 50% (คูลดาวน์ {cd:.0f} วิ)")
        short_tags.append(f"อมตะ {dur:.1f} วิ")
    if "stealth" in traits:
        dur, cd = traits["stealth"]
        lines.append(f"• ล่องหนเร้นกาย: หายตัวจากจอ {dur:.1f} วิ (โจมตีครั้งแรกหลุดล่องหน, คูลดาวน์ {cd:.0f} วิ)")
        short_tags.append(f"ล่องหน {dur:.1f} วิ")
    if "burrow" in traits:
        dist, dur = traits["burrow"]
        lines.append(f"• มุดดินข้ามแนวหน้า: มุดดินพุ่งทะลุไปด้านหลังระยะ {int(dist)} หน่วย (1 ครั้ง)")
        short_tags.append("มุดดิน 1 ครั้ง")
    if "reflect" in traits:
        lines.append(f"• สะท้อนดาเมจ: สะท้อนความเสียหาย {int(traits['reflect']*100)}% กลับใส่ผู้โจมตี")
        short_tags.append(f"สะท้อน {int(traits['reflect']*100)}%")
    if "death_beam" in traits:
        rng, pct = traits["death_beam"]
        lines.append(f"• ลำแสงก่อนตาย: ยิงลำแสงรัศมี {int(rng)} หน่วย สร้างดาเมจ {int(pct*100)}% Max HP (ไม่ถึงตาย)")
        short_tags.append("ลำแสงก่อนตาย")
    if "thunder_blast" in traits:
        ch, rad, mult = traits["thunder_blast"]
        lines.append(f"• ระเบิดสายฟ้า: โอกาส {int(ch*100)}% ระเบิดรัศมี {int(rad)} หน่วย ดาเมจเสริม {int(mult*100)}%")
        short_tags.append(f"ระเบิดสายฟ้า {int(ch*100)}%")
    if "armor_buff" in traits or "armor_regen" in traits:
        pct, dur, cd = traits.get("armor_buff") or traits.get("armor_regen")
        lines.append(f"• เสริมเกราะชั่วคราว: เพิ่มเกราะกายและเวท +{int(pct*100)}% นาน {dur:.1f} วิ (คูลดาวน์ {cd:.0f} วิ)")
        short_tags.append(f"เพิ่มเกราะ +{int(pct*100)}%")
    if "enrage_50" in traits:
        lines.append(f"• คลั่ง: เมื่อ HP < 50% เพิ่มดาเมจ {traits['enrage_50']:.1f} เท่าถาวร")
        short_tags.append("HP<50% ตีแรง 2 เท่า")
    if "enrage_75" in traits:
        lines.append(f"• โกรธเกรี้ยว: เมื่อ HP < 75% เพิ่มดาเมจ +{int((traits['enrage_75']-1)*100)}% ถาวร")
        short_tags.append("HP<75% ตีแรง +50%")
    if "crit" in traits:
        ch, mult = traits["crit"]
        lines.append(f"• ตีคริติคอล: โอกาส {int(ch*100)}% โจมตีแรง {mult:.1f} เท่า (200%)")
        short_tags.append(f"คริติคอล {int(ch*100)}%")
    if "wave" in traits:
        ch, rng = traits["wave"]
        lines.append(f"• ตีคลื่นทะลุ: โอกาส {int(ch*100)}% ปล่อยคลื่นพลังระยะ {int(rng)} หน่วย ทะลุแนวหน้า")
        short_tags.append(f"ตีคลื่น {int(ch*100)}%")
    if "freeze" in traits:
        ch, dur = traits["freeze"]
        lines.append(f"• แช่แข็ง (Freeze): โอกาส {int(ch*100)}% หยุดการเคลื่อนไหวและโจมตี 100% นาน {dur:.1f} วิ")
        short_tags.append(f"Freeze {int(ch*100)}%")
    if "stun" in traits:
        ch, dur = traits["stun"]
        lines.append(f"• สตั้น (Stun): โอกาส {int(ch*100)}% ลดความเร็วเคลื่อนที่ 96% นาน {dur:.1f} วิ")
        short_tags.append(f"สตั้น {int(ch*100)}%")
    if "slow" in traits:
        ch, dur = traits["slow"]
        lines.append(f"• สโลว์ (Slow): โอกาส {int(ch*100)}% ลดความเร็วเคลื่อนที่ 50% นาน {dur:.1f} วิ")
        short_tags.append(f"สโลว์ {int(ch*100)}%")
    if "sluggish" in traits:
        ch, dur, pct = traits["sluggish"]
        lines.append(f"• เชื่องช้า: โอกาส {int(ch*100)}% ลดความเร็วเดิน/ตี/คูลดาวน์ {int(pct*100)}% นาน {dur:.1f} วิ")
        short_tags.append(f"เชื่องช้า {int(ch*100)}%")
    if "knockup" in traits:
        ch, dur = traits["knockup"]
        lines.append(f"• ยกลอย: โอกาส {int(ch*100)}% ยกเป้าหมายลอยกลางอากาศนาน {dur:.1f} วิ")
        short_tags.append(f"ยกลอย {int(ch*100)}%")
    if "knockback" in traits:
        ch, dist = traits["knockback"]
        lines.append(f"• ผลักถอยหลัง: โอกาส {int(ch*100)}% กระแทกเป้าหมายถอยหลังระยะ {int(dist)} หน่วย")
        short_tags.append(f"ผลักถอย {int(ch*100)}%")
    if "silence" in traits:
        ch, dur = traits["silence"]
        lines.append(f"• ใบ้ (Silence): โอกาส {int(ch*100)}% ห้ามใช้สกิลทุกชนิดนาน {dur:.1f} วิ")
        short_tags.append(f"ใบ้ {int(ch*100)}%")
    if "poison" in traits:
        ch, dur, dps = traits["poison"]
        lines.append(f"• ติดพิษ: โอกาส {int(ch*100)}% สร้างดาเมจพิษ {int(dps):,}/วิ นาน {dur:.1f} วิ")
        short_tags.append(f"พิษ {int(dps):,}/วิ")
    if "armor_shred" in traits:
        ch, dur, pct = traits["armor_shred"]
        lines.append(f"• ลดเกราะ: โอกาส {int(ch*100)}% ลดเกราะกายและเวทลง {int(pct*100)}% นาน {dur:.1f} วิ")
        short_tags.append(f"ลดเกราะ {int(pct*100)}%")
    if "dmg_reduce" in traits:
        ch, dur, pct = traits["dmg_reduce"]
        lines.append(f"• ลดดาเมจ: โอกาส {int(ch*100)}% ทำให้เป้าหมายตีเบาลง {int(pct*100)}% นาน {dur:.1f} วิ")
        short_tags.append(f"ลดดาเมจ {int(pct*100)}%")
    if "warp" in traits:
        ch, dist = traits["warp"]
        lines.append(f"• วาร์ป: โอกาส {int(ch*100)}% วาร์ปเป้าหมายถอยหลังไป {int(dist)} หน่วย (ติดล็อก 1.0 วิ)")
        short_tags.append(f"วาร์ป {int(ch*100)}%")

    if not lines:
        lines.append("• โจมตีพื้นฐานตามปกติ (ไม่มีสกิลเอฟเฟกต์พิเศษ)")
    short_summary = " + ".join(short_tags) if short_tags else "โจมตีพื้นฐาน (ไม่มีเอฟเฟกต์พิเศษ)"
    return short_summary, lines


def _build_full_262_index():
    try:
        from enemy_system import EXTRA_ENEMY_SPECS
    except Exception:
        return
    TRIBE_TAG_TH = {
        "white": "เผ่าขาว", "red": "เผ่าแดง", "black": "เผ่าดำ", "gold": "เผ่าทอง",
        "alien": "เผ่าเอเลี่ยน", "thunder": "เผ่าสายฟ้า", "metal": "เผ่าโลหะ", "god": "เผ่าเทพ",
        "bone": "เผ่ากระดูก", "demon": "เผ่าปีศาจ", "star": "เผ่าดาว", "ai": "เผ่า AI",
        "water": "เผ่าน้ำ", "zombie": "เผ่าซอมบี้", "ice": "เผ่าน้ำแข็ง", "venom": "เผ่า Venom",
        "relic": "เผ่าซากวัตถุ", "king": "เผ่าคิง", "aku": "เผ่าอากุ",
    }
    idx_num = 1
    for eid, sp in EXTRA_ENEMY_SPECS.items():
        w_num = sp.get("world", 1)
        tribe = sp.get("tribe", "white")
        tribe_tag = TRIBE_TAG_TH.get(tribe, tribe.upper())
        traits = sp.get("traits", {})
        atk_cd = float(traits.get("fast_atk", 1.15))
        aps = round(1.0 / max(0.1, atk_cd), 2)
        short_sk, detail_lines = _describe_traits_detail(traits)

        ENEMY_INDEX_DB.append({
            "id": eid,
            "num": idx_num,
            "name": f"{idx_num}. {sp['name']} [{tribe_tag}]",
            "raw_name": sp["name"],
            "world": w_num,
            "tribe": tribe,
            "tribe_name": TRIBE_THAI_NAMES.get(tribe, tribe),
            "animal": sp.get("animal", "chicken"),
            "radius": sp.get("radius", 20),
            "tier": f"BOSS - W{w_num}" if sp.get("is_boss") else f"W{w_num}",
            "is_boss": bool(sp.get("is_boss")),
            "color": sp["color"],
            "max_hp": int(sp["max_hp"]),
            "barrier": int(sp.get("barrier", 0)),
            "dmg": int(sp["dmg"]),
            "atk_cd": atk_cd,
            "aps": aps,
            "range": int(sp["range"]),
            "speed": int(sp["speed"]),
            "phys_def": int(sp["phys_def"]),
            "mag_def": int(sp["mag_def"]),
            "gold": int(sp.get("gold", 15)),
            "hp": f"{int(sp['max_hp']):,}",
            "def": f"{int(sp['phys_def'])} / {int(sp['mag_def'])}",
            "skill": short_sk,
            "detail_lines": detail_lines,
        })
        idx_num += 1


_build_full_262_index()
# ================= treasure_menu_system.py (ส่วนที่ 4 / 7) =================
class TreasureMenuSystem:
    def __init__(self):
        self.show_hub = False
        self.sub_page = None           # None, "TREASURE", "INDEX", "ACHIEVEMENT", "NEWS"
        self.treasure_tab = "CHEST"    # "CHEST" หรือ "RELIC"
        self.relic_world_tab = 1       # 1..5
        self.treasures = {
            "tr_silver": 0,
            "tr_gold": 0,
            "tr_diamond": 0,
        }
        self.relics = {r["id"]: 0 for r in STAGE_RELIC_SETS}
        self.last_stage_drop = None
        self.last_open_msg = ""
        self.index_page = 0
        self.selected_enemy_detail = None

        self.total_playtime = 0.0
        self.total_kills = 0
        self.total_boss_kills = 0
        self.highest_stage = 1

    def update_playtime(self, dt):
        self.total_playtime += dt

    def format_playtime(self):
        sec = int(self.total_playtime)
        hrs = sec // 3600
        mins = (sec % 3600) // 60
        secs = sec % 60
        return f"{hrs:02d} ชม. {mins:02d} นาที {secs:02d} วินาที"

    def roll_stage_treasure(self, stage_num=1):
        self.last_stage_drop = None
        if random.random() > 0.50:
            return None

        r_val = random.uniform(0.0, 90.0)
        if r_val < 50.0:
            picked_id = "tr_silver"
        elif r_val < 85.0:
            picked_id = "tr_gold"
        else:
            picked_id = "tr_diamond"

        self.treasures[picked_id] = self.treasures.get(picked_id, 0) + 1
        drop_names = [TREASURE_DB[picked_id]["name"]]

        for r_set in STAGE_RELIC_SETS:
            s_min, s_max = r_set["stages"]
            if s_min <= stage_num <= s_max:
                rid = r_set["id"]
                cur = self.relics.get(rid, 0)
                if cur < r_set["max"]:
                    self.relics[rid] = cur + 1
                    drop_names.append(f"{r_set['name']} ({cur + 1}/{r_set['max']})")
                break

        self.last_stage_drop = " + ".join(drop_names)
        return picked_id

    def get_relic_bonuses(self):
        totals = {
            "dmg_pct": 0.0,
            "hp_pct": 0.0,
            "cdr": 0.0,
            "aspd_pct": 0.0,
            "armor_flat": 0.0,
            "hp_regen": 0.0,
            "crit_rate": 0.0,
            "crit_dmg": 0.0,
            "gold_pct": 0.0,
            "lifesteal": 0.0,
            "pen_pct": 0.0,
            "dmg_reduce": 0.0,
            "move_speed": 0.0,
        }
        for r_set in STAGE_RELIC_SETS:
            cnt = min(r_set["max"], self.relics.get(r_set["id"], 0))
            if cnt > 0:
                for sk, sv in r_set["stats"].items():
                    totals[sk] = totals.get(sk, 0.0) + sv * cnt
        totals["cdr"] = min(0.45, totals["cdr"])
        totals["dmg_reduce"] = min(0.45, totals["dmg_reduce"])
        totals["lifesteal"] = min(0.25, totals["lifesteal"])
        return totals

    def open_treasure(self, tid, menu):
        if self.treasures.get(tid, 0) <= 0:
            return False
        info = TREASURE_DB.get(tid)
        if not info:
            return False
        self.treasures[tid] -= 1
        if info["reward_type"] == "gold":
            menu.gold += info["reward_amt"]
            self.last_open_msg = f"เปิด {info['name']} ได้รับ +{info['reward_amt']} Gold!"
        else:
            menu.diamonds += info["reward_amt"]
            self.last_open_msg = f"เปิด {info['name']} ได้รับ +{info['reward_amt']} เพชร!"
        return True

    def open_all_treasures(self, menu):
        total_g, total_d, opened = 0, 0, 0
        for tid, cnt in list(self.treasures.items()):
            if cnt > 0 and tid in TREASURE_DB:
                info = TREASURE_DB[tid]
                opened += cnt
                if info["reward_type"] == "gold":
                    total_g += info["reward_amt"] * cnt
                else:
                    total_d += info["reward_amt"] * cnt
                self.treasures[tid] = 0
        if opened > 0:
            menu.gold += total_g
            menu.diamonds += total_d
            self.last_open_msg = f"เปิดสมบัติทั้งหมด {opened} หีบ: รับ +{total_g} Gold และ +{total_d} เพชร!"
            return True
        return False

    def total_treasure_count(self):
        return sum(self.treasures.values())

    def to_dict(self):
        return {
            "treasures": dict(self.treasures),
            "relics": dict(self.relics),
            "total_playtime": self.total_playtime,
            "total_kills": self.total_kills,
            "total_boss_kills": self.total_boss_kills,
            "highest_stage": self.highest_stage,
        }

    def from_dict(self, d):
        if isinstance(d, dict):
            if "treasures" in d:
                for k in self.treasures:
                    self.treasures[k] = int(d["treasures"].get(k, 0))
            if "relics" in d:
                for r_set in STAGE_RELIC_SETS:
                    rid = r_set["id"]
                    self.relics[rid] = max(0, min(r_set["max"], int(d["relics"].get(rid, 0))))
            self.total_playtime = float(d.get("total_playtime", 0.0))
            self.total_kills = int(d.get("total_kills", 0))
            self.total_boss_kills = int(d.get("total_boss_kills", 0))
            self.highest_stage = int(d.get("highest_stage", 1))
# ================= treasure_menu_system.py (ส่วนที่ 5 / 7) =================
    def draw_menu_hub_popup(self, surface, mouse_pos):
        w, h = surface.get_size()
        overlay = pygame.Surface((w, h), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 185))
        surface.blit(overlay, (0, 0))

        box = pygame.Rect(w // 2 - 235, h // 2 - 235, 470, 470)
        pygame.draw.rect(surface, (28, 32, 44), box, border_radius=16)
        pygame.draw.rect(surface, GOLD_BRIGHT, box, 3, border_radius=16)

        t = font_lg.render("เมนูเพิ่มเติม (MENU)", True, GOLD_BRIGHT)
        surface.blit(t, (box.centerx - t.get_width() // 2, box.y + 18))

        t_cnt = self.total_treasure_count()
        tr_lbl = f"1. คลังสมบัติ ({t_cnt} หีบรอเปิด)" if t_cnt > 0 else "1. คลังสมบัติ & สมบัติ 50 เซ็ต (5 โลก)"

        items_btn = [
            ("OPEN_TREASURE", tr_lbl, (235, 165, 45)),
            ("OPEN_INDEX", f"2. สมุดภาพศัตรู ({len(ENEMY_INDEX_DB)} ชนิด)", (65, 185, 240)),
            ("OPEN_ACHIEVEMENT", "3. ความสำเร็จ & เวลาเล่น", (255, 120, 160)),
            ("OPEN_NEWS", "4. ข่าวสารการอัปเดต (News)", (80, 210, 130)),
            ("OPEN_SETTINGS", "5. ตั้งค่าเกม (Settings)", (140, 110, 235)),
            ("CLOSE_MENU", "ปิดหน้าต่าง", (165, 55, 55)),
        ]

        btns = []
        for idx, (act_id, lbl, col) in enumerate(items_btn):
            r = pygame.Rect(box.x + 35, box.y + 68 + idx * 62, 400, 50)
            hover = r.collidepoint(mouse_pos)
            draw_c = tuple(min(255, c + 28) for c in col) if hover else col
            pygame.draw.rect(surface, draw_c, r, border_radius=10)
            pygame.draw.rect(surface, WHITE, r, 2 if hover else 1, border_radius=10)
            ts = font_md.render(lbl, True, WHITE)
            surface.blit(ts, (r.centerx - ts.get_width() // 2, r.centery - ts.get_height() // 2))
            btns.append((act_id, r))

        return btns

    def draw_treasure_screen(self, surface, mouse_pos, menu):
        w, h = surface.get_size()
        surface.fill((18, 21, 28))
        btns = []

        pygame.draw.rect(surface, (28, 32, 42), (0, 0, w, 60))
        pygame.draw.line(surface, (70, 85, 110), (0, 60), (w, 60), 2)
        surface.blit(font_lg.render("คลังสมบัติ & สมบัติสะสม 5 โลก (50 เซ็ต)", True, GOLD_BRIGHT), (28, 14))
        top_r = font_md.render(f"Gold: {menu.gold}   |   เพชร: {menu.diamonds}", True, CYAN)
        surface.blit(top_r, (w - top_r.get_width() - 30, 18))

        t1_rect = pygame.Rect(40, 68, (w - 95) // 2, 36)
        t2_rect = pygame.Rect(55 + (w - 95) // 2, 68, (w - 95) // 2, 36)
        is_c = (self.treasure_tab == "CHEST")

        pygame.draw.rect(surface, (52, 62, 86) if is_c else (28, 32, 42), t1_rect, border_radius=8)
        pygame.draw.rect(surface, GOLD_BRIGHT if is_c else GRAY, t1_rect, 2 if is_c else 1, border_radius=8)
        s1 = font_md.render(f"1. หีบสมบัติเปิดรับรางวัล ({self.total_treasure_count()} หีบ)", True, GOLD_BRIGHT if is_c else WHITE)
        surface.blit(s1, (t1_rect.centerx - s1.get_width() // 2, t1_rect.centery - s1.get_height() // 2))
        btns.append(("TR_TAB", "CHEST", t1_rect))

        pygame.draw.rect(surface, (52, 62, 86) if not is_c else (28, 32, 42), t2_rect, border_radius=8)
        pygame.draw.rect(surface, CYAN if not is_c else GRAY, t2_rect, 2 if not is_c else 1, border_radius=8)
        s2 = font_md.render("2. สมบัติสะสมเพิ่มพลังถาวร (50 เซ็ต / โลก 1-5)", True, CYAN if not is_c else WHITE)
        surface.blit(s2, (t2_rect.centerx - s2.get_width() // 2, t2_rect.centery - s2.get_height() // 2))
        btns.append(("TR_TAB", "RELIC", t2_rect))

        if is_c:
            card_w = (w - 120) // 3
            card_h = 335
            start_x = 40
            card_y = 122

            for idx, tid in enumerate(["tr_silver", "tr_gold", "tr_diamond"]):
                info = TREASURE_DB[tid]
                cnt = self.treasures.get(tid, 0)
                col = info["color"]
                cx = start_x + idx * (card_w + 20)
                rect = pygame.Rect(cx, card_y, card_w, card_h)

                pygame.draw.rect(surface, (28, 33, 45), rect, border_radius=14)
                pygame.draw.rect(surface, col, rect, 3 if cnt > 0 else 1, border_radius=14)

                bx, by = rect.centerx, card_y + 78
                pygame.draw.rect(surface, col, (bx - 36, by - 22, 72, 46), border_radius=8)
                pygame.draw.rect(surface, WHITE, (bx - 36, by - 22, 72, 46), 2, border_radius=8)
                pygame.draw.line(surface, (30, 30, 40), (bx - 36, by - 2), (bx + 36, by - 2), 3)
                pygame.draw.rect(surface, GOLD_BRIGHT, (bx - 8, by - 9, 16, 16), border_radius=3)

                nm_s = font_md.render(info["name"], True, col)
                surface.blit(nm_s, (rect.centerx - nm_s.get_width() // 2, card_y + 122))

                rw_str = f"รางวัล: +{info['reward_amt']} {'Gold' if info['reward_type'] == 'gold' else 'เพชร'}"
                rw_s = font_md.render(rw_str, True, YELLOW)
                surface.blit(rw_s, (rect.centerx - rw_s.get_width() // 2, card_y + 156))

                cnt_s = font_lg.render(f"คงเหลือ: {cnt} หีบ", True, GREEN if cnt > 0 else GRAY)
                surface.blit(cnt_s, (rect.centerx - cnt_s.get_width() // 2, card_y + 194))

                open_btn = pygame.Rect(cx + 30, rect.bottom - 65, card_w - 60, 46)
                pygame.draw.rect(surface, (55, 190, 95) if cnt > 0 else (55, 60, 72), open_btn, border_radius=10)
                pygame.draw.rect(surface, WHITE, open_btn, 1, border_radius=10)
                ot = font_md.render("เปิดสมบัติ 1 หีบ" if cnt > 0 else "ไม่มีหีบสมบัติ", True, WHITE if cnt > 0 else GRAY)
                surface.blit(ot, (open_btn.centerx - ot.get_width() // 2, open_btn.centery - ot.get_height() // 2))
                if cnt > 0:
                    btns.append(("OPEN_ONE_TR", tid, open_btn))

            if self.last_open_msg:
                msg_s = font_md.render(self.last_open_msg, True, GOLD_BRIGHT)
                surface.blit(msg_s, (w // 2 - msg_s.get_width() // 2, h - 135))

            all_btn = pygame.Rect(w // 2 + 20, h - 78, 240, 50)
            has_any = self.total_treasure_count() > 0
            pygame.draw.rect(surface, (235, 155, 45) if has_any else (55, 60, 72), all_btn, border_radius=12)
            pygame.draw.rect(surface, WHITE, all_btn, 2, border_radius=12)
            at = font_md.render("เปิดสมบัติทั้งหมด", True, WHITE if has_any else GRAY)
            surface.blit(at, (all_btn.centerx - at.get_width() // 2, all_btn.centery - at.get_height() // 2))
            if has_any:
                btns.append(("OPEN_ALL_TR", None, all_btn))
        else:
            w_tab_w = (w - 80 - 32) // 5
            for wn in range(1, 6):
                wx = 40 + (wn - 1) * (w_tab_w + 8)
                w_rect = pygame.Rect(wx, 112, w_tab_w, 32)
                is_cur_w = (self.relic_world_tab == wn)
                pygame.draw.rect(surface, (52, 65, 92) if is_cur_w else (26, 30, 42), w_rect, border_radius=8)
                pygame.draw.rect(surface, GOLD_BRIGHT if is_cur_w else GRAY, w_rect, 2 if is_cur_w else 1, border_radius=8)
                ws = font_sm.render(f"WORLD {wn} (10 เซ็ต)", True, GOLD_BRIGHT if is_cur_w else WHITE)
                surface.blit(ws, (w_rect.centerx - ws.get_width() // 2, w_rect.centery - ws.get_height() // 2))
                btns.append(("REL_WORLD", wn, w_rect))

            world_sets = [r for r in STAGE_RELIC_SETS if r["world"] == self.relic_world_tab]
            cols = 2
            cw = (w - 100) // 2
            ch = 88
            for idx, r_set in enumerate(world_sets):
                c_i = idx % cols
                r_i = idx // cols
                rx = 40 + c_i * (cw + 20)
                ry = 152 + r_i * (ch + 8)
                rect = pygame.Rect(rx, ry, cw, ch)

                cnt = self.relics.get(r_set["id"], 0)
                mx = r_set["max"]
                col = r_set["color"]
                is_full = (cnt >= mx)

                pygame.draw.rect(surface, (28, 34, 48) if cnt > 0 else (22, 25, 34), rect, border_radius=10)
                pygame.draw.rect(surface, GOLD_BRIGHT if is_full else (col if cnt > 0 else GRAY), rect, 2, border_radius=10)

                surface.blit(font_md.render(r_set["name"], True, col if cnt > 0 else GRAY), (rx + 14, ry + 8))
                cnt_lbl = font_md.render(f"{cnt} / {mx}" + (" (MAX)" if is_full else ""), True, GOLD_BRIGHT if is_full else (GREEN if cnt > 0 else RED))
                surface.blit(cnt_lbl, (rect.right - cnt_lbl.get_width() - 14, ry + 8))

                surface.blit(font_sm.render(r_set["desc"], True, WHITE if cnt > 0 else GRAY), (rx + 14, ry + 34))

                bar_w = cw - 28
                pygame.draw.rect(surface, (40, 45, 58), (rx + 14, ry + 62, bar_w, 12), border_radius=5)
                if cnt > 0:
                    pygame.draw.rect(surface, GOLD_BRIGHT if is_full else col, (rx + 14, ry + 62, int(bar_w * (cnt / mx)), 12), border_radius=5)

        back_btn = pygame.Rect(w // 2 - (250 if is_c else 110), h - 78, 220, 50)
        pygame.draw.rect(surface, (85, 90, 105), back_btn, border_radius=12)
        pygame.draw.rect(surface, WHITE, back_btn, 2, border_radius=12)
        bt = font_md.render("กลับหน้าหลัก", True, WHITE)
        surface.blit(bt, (back_btn.centerx - bt.get_width() // 2, back_btn.centery - bt.get_height() // 2))
        btns.append(("BACK_LOBBY", None, back_btn))

        return btns
# ================= treasure_menu_system.py (ส่วนที่ 6 / 7) =================
    def _draw_index_cartoon_icon(self, surface, cx, cy, info, scale_mult=1.0):
        """วาดโมเดลการ์ตูนสัตว์ในสมุดภาพ (ไม่มีหลอดเลือด)"""
        try:
            from model_enemy_system import (
                _shade_color, _draw_base_body, _dispatch_animal_shape,
                _draw_tribe_overlays, _draw_animal_eyes
            )
            r = max(14, int(min(26, info["radius"]) * scale_mult))
            col = info["color"]
            dark = _shade_color(col, 0.68)
            light = _shade_color(col, 1.25)
            tribe = info["tribe"]
            animal = info["animal"]
            eid = info["id"]
            is_boss = info["is_boss"]

            _draw_base_body(surface, cx, cy, r, col, tribe, is_boss, False)
            _dispatch_animal_shape(surface, cx, cy, r, col, dark, light, animal, eid, tribe, is_boss)
            _draw_tribe_overlays(surface, cx, cy, r, tribe, is_boss)
            _draw_animal_eyes(surface, cx, cy, r, tribe, animal)
        except Exception:
            pygame.draw.circle(surface, info["color"], (cx, cy), int(22 * scale_mult))
            pygame.draw.circle(surface, WHITE, (cx, cy), int(22 * scale_mult), 2)

    def _draw_enemy_detail_modal(self, surface, mouse_pos, info):
        """หน้าต่าง Pop-up แสดงข้อมูลเชิงลึกของศัตรูที่กดเลือก"""
        w, h = surface.get_size()
        btns = []

        overlay = pygame.Surface((w, h), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        surface.blit(overlay, (0, 0))

        mw = min(820, w - 80)
        mh = min(560, h - 60)
        mx = w // 2 - mw // 2
        my = h // 2 - mh // 2
        box = pygame.Rect(mx, my, mw, mh)
        col = info["color"]

        pygame.draw.rect(surface, (24, 28, 38), box, border_radius=16)
        pygame.draw.rect(surface, GOLD_BRIGHT if info["is_boss"] else col, box, 3, border_radius=16)

        badge_txt = " [BOSS ประจำเผ่า]" if info["is_boss"] else f" [โลกที่ {info['world']}]"
        title_s = font_lg.render(f"{info['raw_name']}{badge_txt}", True, GOLD_BRIGHT if info["is_boss"] else col)
        surface.blit(title_s, (mx + 26, my + 16))
        sub_s = font_sm.render(f"สังกัด: {info['tribe_name']}", True, CYAN)
        surface.blit(sub_s, (mx + 26, my + 50))

        icon_box = pygame.Rect(mx + 26, my + 80, 175, 175)
        pygame.draw.rect(surface, (18, 21, 30), icon_box, border_radius=14)
        pygame.draw.rect(surface, col, icon_box, 2, border_radius=14)
        self._draw_index_cartoon_icon(surface, icon_box.centerx, icon_box.centery + 6, info, scale_mult=1.85)

        sx = mx + 220
        sy = my + 80
        sw = mw - 246
        stat_panel = pygame.Rect(sx, sy, sw, 175)
        pygame.draw.rect(surface, (30, 35, 48), stat_panel, border_radius=12)
        pygame.draw.rect(surface, (70, 82, 105), stat_panel, 1, border_radius=12)

        p_red = min(85.0, info["phys_def"] * 0.01)
        m_red = min(85.0, info["mag_def"] * 0.01)
        hp_str = f"{info['max_hp']:,}" + (f" (+บาเรีย {info['barrier']:,})" if info["barrier"] > 0 else "")
        atk_type = "โจมตีระยะไกล" if info["range"] >= 130 else "โจมตีระยะประชิด"

        stat_rows = [
            (f"พลังชีวิต (HP): {hp_str}", GREEN),
            (f"พลังโจมตี: {info['dmg']:,} / ครั้ง   ({atk_type} ระยะ {info['range']})", ORANGE),
            (f"ความเร็วโจมตี: {info['aps']} ครั้ง / วินาที   (คูลดาวน์ตี {info['atk_cd']:.2f} วิ)", YELLOW),
            (f"เกราะกายภาพ: {info['phys_def']} (-{p_red:.2f}%)   |   เกราะเวท: {info['mag_def']} (-{m_red:.2f}%)", CYAN),
            (f"ความเร็วเคลื่อนที่: {info['speed']}   |   รางวัลพื้นฐาน: +{info['gold']:,} Gold", WHITE),
        ]
        for idx_r, (r_txt, r_col) in enumerate(stat_rows):
            surface.blit(font_sm.render(r_txt, True, r_col), (sx + 16, sy + 12 + idx_r * 31))

        sk_box = pygame.Rect(mx + 26, my + 270, mw - 52, mh - 345)
        pygame.draw.rect(surface, (28, 33, 45), sk_box, border_radius=12)
        pygame.draw.rect(surface, GOLD_BRIGHT, sk_box, 1, border_radius=12)
        surface.blit(font_md.render("รายละเอียดสกิล & ความสามารถพิเศษทั้งหมด:", True, GOLD_BRIGHT), (sk_box.x + 16, sk_box.y + 10))

        for idx_l, line_txt in enumerate(info["detail_lines"][:6]):
            surface.blit(font_sm.render(line_txt, True, WHITE), (sk_box.x + 18, sk_box.y + 42 + idx_l * 26))

        close_btn = pygame.Rect(mx + mw // 2 - 110, my + mh - 58, 220, 44)
        hover_c = close_btn.collidepoint(mouse_pos)
        pygame.draw.rect(surface, (205, 65, 65) if hover_c else (165, 50, 50), close_btn, border_radius=10)
        pygame.draw.rect(surface, WHITE, close_btn, 2, border_radius=10)
        ct = font_md.render("ปิดหน้าต่าง [X]", True, WHITE)
        surface.blit(ct, (close_btn.centerx - ct.get_width() // 2, close_btn.centery - ct.get_height() // 2))
        btns.append(("IDX_CLOSE_DETAIL", None, close_btn))
        return btns

    def draw_enemy_index_screen(self, surface, mouse_pos):
        w, h = surface.get_size()
        surface.fill((18, 21, 28))
        btns = []

        pygame.draw.rect(surface, (28, 32, 42), (0, 0, w, 60))
        pygame.draw.line(surface, (70, 85, 110), (0, 60), (w, 60), 2)
        surface.blit(font_lg.render(f"สมุดภาพศัตรู & บอสทั้งหมด ({len(ENEMY_INDEX_DB)} ชนิด)", True, CYAN), (28, 14))
        hint_s = font_sm.render("(คลิกที่การ์ดเพื่อดูสเตตัสเชิงลึก & ความเร็วโจมตี)", True, GOLD_BRIGHT)
        if hint_s.get_width() > w // 2 - 40:
            hint_s = pygame.transform.smoothscale(hint_s, (w // 2 - 40, hint_s.get_height()))
        surface.blit(hint_s, (w - hint_s.get_width() - 28, 20))

        per_page = 6
        total_pages = max(1, (len(ENEMY_INDEX_DB) + per_page - 1) // per_page)
        self.index_page = max(0, min(total_pages - 1, self.index_page))
        page_items = ENEMY_INDEX_DB[self.index_page * per_page : (self.index_page + 1) * per_page]

        cols = 2
        card_w = (w - 100) // 2
        card_h = 138
        for idx, info in enumerate(page_items):
            c_i = idx % cols
            r_i = idx // cols
            cx = 40 + c_i * (card_w + 20)
            cy = 78 + r_i * (card_h + 14)
            rect = pygame.Rect(cx, cy, card_w, card_h)

            col = info["color"]
            is_hover = (self.selected_enemy_detail is None) and rect.collidepoint(mouse_pos)
            pygame.draw.rect(surface, (36, 43, 58) if is_hover else (28, 33, 45), rect, border_radius=12)
            pygame.draw.rect(surface, GOLD_BRIGHT if is_hover else col, rect, 3 if is_hover else 2, border_radius=12)

            icon_bg = pygame.Rect(cx + 12, cy + 14, 64, 64)
            pygame.draw.rect(surface, (20, 24, 34), icon_bg, border_radius=10)
            pygame.draw.rect(surface, (60, 70, 90), icon_bg, 1, border_radius=10)
            self._draw_index_cartoon_icon(surface, icon_bg.centerx, icon_bg.centery + 3, info, scale_mult=0.95)

            max_top_w = card_w - 104
            t_s = font_md.render(f"{info['name']}  [{info['tier']}]", True, col)
            if t_s.get_width() > max_top_w:
                t_s = pygame.transform.smoothscale(t_s, (max_top_w, t_s.get_height()))
            surface.blit(t_s, (cx + 88, cy + 14))

            st_s = font_sm.render(f"HP: {info['hp']}   |   ดาเมจ: {info['dmg']:,}   |   เกราะ: {info['def']}", True, YELLOW)
            if st_s.get_width() > max_top_w:
                st_s = pygame.transform.smoothscale(st_s, (max_top_w, st_s.get_height()))
            surface.blit(st_s, (cx + 88, cy + 44))

            sk_s = font_sm.render(f"สกิล: {info['skill']}", True, WHITE)
            if sk_s.get_width() > card_w - 36:
                sk_s = pygame.transform.smoothscale(sk_s, (card_w - 36, sk_s.get_height()))
            surface.blit(sk_s, (cx + 18, cy + 92))

            if self.selected_enemy_detail is None:
                btns.append(("IDX_OPEN_DETAIL", info, rect))

        if self.selected_enemy_detail is not None:
            return self._draw_enemy_detail_modal(surface, mouse_pos, self.selected_enemy_detail)

        prev_btn = pygame.Rect(40, h - 75, 150, 48)
        pygame.draw.rect(surface, (50, 60, 80) if self.index_page > 0 else (30, 32, 40), prev_btn, border_radius=10)
        pygame.draw.rect(surface, WHITE, prev_btn, 1, border_radius=10)
        pt = font_sm.render("< หน้าก่อนหน้า", True, WHITE if self.index_page > 0 else GRAY)
        surface.blit(pt, (prev_btn.centerx - pt.get_width() // 2, prev_btn.centery - pt.get_height() // 2))
        if self.index_page > 0:
            btns.append(("IDX_PREV", None, prev_btn))

        pg_s = font_md.render(f"หน้า {self.index_page + 1} / {total_pages}", True, YELLOW)
        surface.blit(pg_s, (w // 2 - pg_s.get_width() // 2, h - 64))

        next_btn = pygame.Rect(w - 190, h - 75, 150, 48)
        pygame.draw.rect(surface, (50, 60, 80) if self.index_page < total_pages - 1 else (30, 32, 40), next_btn, border_radius=10)
        pygame.draw.rect(surface, WHITE, next_btn, 1, border_radius=10)
        nt = font_sm.render("หน้าถัดไป >", True, WHITE if self.index_page < total_pages - 1 else GRAY)
        surface.blit(nt, (next_btn.centerx - nt.get_width() // 2, next_btn.centery - nt.get_height() // 2))
        if self.index_page < total_pages - 1:
            btns.append(("IDX_NEXT", None, next_btn))

        back_btn = pygame.Rect(w // 2 - 110, h - 132, 220, 44)
        pygame.draw.rect(surface, (165, 55, 55), back_btn, border_radius=10)
        pygame.draw.rect(surface, WHITE, back_btn, 2, border_radius=10)
        bt = font_md.render("กลับหน้าหลัก", True, WHITE)
        surface.blit(bt, (back_btn.centerx - bt.get_width() // 2, back_btn.centery - bt.get_height() // 2))
        btns.append(("BACK_LOBBY", None, back_btn))

        return btns
# ================= treasure_menu_system.py (ส่วนที่ 7 / 7) =================
    def draw_achievement_screen(self, surface, mouse_pos, stages):
        w, h = surface.get_size()
        surface.fill((18, 21, 28))
        btns = []

        self.highest_stage = max(self.highest_stage, getattr(stages, "unlocked_stage", 1))

        pygame.draw.rect(surface, (28, 32, 42), (0, 0, w, 60))
        pygame.draw.line(surface, (70, 85, 110), (0, 60), (w, 60), 2)
        surface.blit(font_lg.render("ความสำเร็จ & สถิติเวลาเล่น (Achievements & Stats)", True, GOLD_BRIGHT), (28, 14))

        stat_box = pygame.Rect(40, 72, w - 80, 58)
        pygame.draw.rect(surface, (28, 34, 48), stat_box, border_radius=12)
        pygame.draw.rect(surface, CYAN, stat_box, 2, border_radius=12)
        st_line = (
            f"เวลาเล่นสะสม: {self.format_playtime()}    |    "
            f"กำจัดศัตรู: {self.total_kills} ตัว    |    "
            f"ปราบบอส: {self.total_boss_kills} ตัว    |    "
            f"ด่านสูงสุด: {self.highest_stage}/250"
        )
        st_s = font_md.render(st_line, True, WHITE)
        surface.blit(st_s, (stat_box.centerx - st_s.get_width() // 2, stat_box.centery - st_s.get_height() // 2))

        cols = 2
        cw = (w - 100) // 2
        ch = 105
        stat_map = {
            "playtime": int(self.total_playtime),
            "kills": self.total_kills,
            "boss_kills": self.total_boss_kills,
            "max_stage": self.highest_stage,
        }

        for idx, (_, title, desc, key, target_val) in enumerate(ACHIEVEMENTS_MILESTONES):
            c_i = idx % cols
            r_i = idx // cols
            ax = 40 + c_i * (cw + 20)
            ay = 144 + r_i * (ch + 10)
            rect = pygame.Rect(ax, ay, cw, ch)

            cur_val = stat_map.get(key, 0)
            done = (cur_val >= target_val)
            col = GOLD_BRIGHT if done else CYAN

            pygame.draw.rect(surface, (30, 38, 52) if done else (24, 27, 36), rect, border_radius=10)
            pygame.draw.rect(surface, col if done else GRAY, rect, 2, border_radius=10)

            status_txt = "สำเร็จแล้ว ✓" if done else f"{min(cur_val, target_val)} / {target_val}"
            surface.blit(font_md.render(title, True, GOLD_BRIGHT if done else WHITE), (ax + 16, ay + 10))
            st_lbl = font_md.render(status_txt, True, GREEN if done else YELLOW)
            surface.blit(st_lbl, (rect.right - st_lbl.get_width() - 16, ay + 10))
            surface.blit(font_sm.render(desc, True, CYAN if done else GRAY), (ax + 16, ay + 42))

            bar_w = cw - 32
            pygame.draw.rect(surface, (42, 48, 62), (ax + 16, ay + 72, bar_w, 12), border_radius=5)
            ratio = min(1.0, cur_val / max(1, target_val))
            if ratio > 0:
                pygame.draw.rect(surface, GREEN if done else CYAN, (ax + 16, ay + 72, int(bar_w * ratio), 12), border_radius=5)

        back_btn = pygame.Rect(w // 2 - 110, h - 72, 220, 48)
        pygame.draw.rect(surface, (85, 90, 105), back_btn, border_radius=12)
        pygame.draw.rect(surface, WHITE, back_btn, 2, border_radius=12)
        bt = font_md.render("กลับหน้าหลัก", True, WHITE)
        surface.blit(bt, (back_btn.centerx - bt.get_width() // 2, back_btn.centery - bt.get_height() // 2))
        btns.append(("BACK_LOBBY", None, back_btn))

        return btns

    def draw_news_screen(self, surface, mouse_pos):
        w, h = surface.get_size()
        surface.fill((18, 21, 28))
        btns = []

        # แถบหัวข้อด้านบน
        pygame.draw.rect(surface, (28, 32, 42), (0, 0, w, 60))
        pygame.draw.line(surface, (70, 85, 110), (0, 60), (w, 60), 2)
        surface.blit(font_lg.render("ข่าวสารการอัปเดตเกม (PATCH NOTES)", True, GREEN), (28, 14))

        # ช่องบันทึกประวัติการอัปเดต (เพิ่มเวอร์ชันใหม่ในอนาคตต่อท้ายในลิสต์นี้ได้เลย)
        patch_channels = [
            (
                "Version 1.0.0  •  [เริ่มพึ่งอัปเดตมา]",
                "เปิดเกมให้บริการอย่างเป็นทางการ!",
                "• ต่อจากนี้ทุกครั้งที่มีการอัปเดตระบบใหม่ จะแจ้งรายละเอียดทั้งหมดในช่องนี้",
                GOLD_BRIGHT
            ),
        ]

        slot_w = w - 120
        slot_h = 128
        for idx, (ver_head, line1, line2, border_c) in enumerate(patch_channels):
            sx = 60
            sy = 88 + idx * (slot_h + 16)
            box = pygame.Rect(sx, sy, slot_w, slot_h)

            # วาดกรอบช่องอัปเดต
            pygame.draw.rect(surface, (26, 31, 44), box, border_radius=14)
            pygame.draw.rect(surface, border_c if idx == 0 else CYAN, box, 2, border_radius=14)

            # แถบป้ายเวอร์ชันด้านบนของช่อง
            badge_rect = pygame.Rect(sx + 18, sy + 14, 340, 32)
            pygame.draw.rect(surface, (42, 48, 66), badge_rect, border_radius=8)
            surface.blit(font_md.render(ver_head, True, border_c), (badge_rect.x + 12, badge_rect.y + 4))

            # รายละเอียดสิ่งที่อัปเกรด/อัปเดตในช่อง
            surface.blit(font_md.render(line1, True, GREEN), (sx + 22, sy + 56))
            surface.blit(font_sm.render(line2, True, WHITE), (sx + 22, sy + 90))

        # ปุ่มกลับหน้าหลักด้านล่าง
        back_btn = pygame.Rect(w // 2 - 110, h - 68, 220, 48)
        hover = back_btn.collidepoint(mouse_pos)
        pygame.draw.rect(surface, (85, 95, 115) if hover else (60, 65, 80), back_btn, border_radius=10)
        pygame.draw.rect(surface, WHITE, back_btn, 2, border_radius=10)
        bt = font_md.render("กลับหน้าหลัก", True, WHITE)
        surface.blit(bt, (back_btn.centerx - bt.get_width() // 2, back_btn.centery - bt.get_height() // 2))
        btns.append(("BACK_LOBBY", None, back_btn))

        return btns


