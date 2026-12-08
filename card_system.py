# ================= card_system.py (ส่วนที่ 1 / 8) =================
import pygame
import random
import math
import json
import os
from settings import *

CARDS_DB = {
    # --- Common (18 ใบ: เดิม 10 + ใหม่ 8) ---
    "c_01": {"id": "c_01", "name": "การ์ดคมดาบเริ่มต้น", "rarity": "Common", "desc": "+6% ดาเมจทั้งหมด / Lv", "stat": "dmg_pct", "val": 0.06},
    "c_02": {"id": "c_02", "name": "การ์ดเกราะหนังสัตว์", "rarity": "Common", "desc": "+100 Max HP / Lv", "stat": "max_hp", "val": 100.0},
    "c_03": {"id": "c_03", "name": "การ์ดสายลมว่องไว", "rarity": "Common", "desc": "+6% ความเร็วโจมตี / Lv", "stat": "aspd_pct", "val": 0.06},
    "c_04": {"id": "c_04", "name": "การ์ดรองเท้าเบา", "rarity": "Common", "desc": "+15 ความเร็วเดิน / Lv", "stat": "move_speed", "val": 15.0},
    "c_05": {"id": "c_05", "name": "การ์ดบ่อน้ำจิต", "rarity": "Common", "desc": "+25 Max EP / Lv", "stat": "max_ep", "val": 25.0},
    "c_06": {"id": "c_06", "name": "การ์ดฟื้นฟูกาย", "rarity": "Common", "desc": "+1.2 HP / วินาที / Lv", "stat": "hp_regen", "val": 1.2},
    "c_07": {"id": "c_07", "name": "การ์ดฟื้นฟูพลัง", "rarity": "Common", "desc": "+1.0 EP / วินาที / Lv", "stat": "ep_regen", "val": 1.0},
    "c_08": {"id": "c_08", "name": "การ์ดสายตาคม", "rarity": "Common", "desc": "+3% อัตราคริติคอล / Lv", "stat": "crit_rate", "val": 0.03},
    "c_09": {"id": "c_09", "name": "การ์ดถุงทองนำโชค", "rarity": "Common", "desc": "+15% โบนัสทองที่ได้รับ / Lv", "stat": "gold_pct", "val": 0.15},
    "c_10": {"id": "c_10", "name": "การ์ดโล่ไม้โอ๊ค", "rarity": "Common", "desc": "+25 เกราะกายภาพ & เวทย์ / Lv", "stat": "armor_flat", "val": 25.0},
    "c_27": {"id": "c_27", "name": "การ์ดมีดสั้นฝึกหัด", "rarity": "Common", "desc": "+12 ATK กายภาพ / Lv", "stat": "phys_atk", "val": 12.0},
    "c_28": {"id": "c_28", "name": "การ์ดคทาไม้เริ่มต้น", "rarity": "Common", "desc": "+15 พลังเวทย์ / Lv", "stat": "mag_atk", "val": 15.0},
    "c_29": {"id": "c_29", "name": "การ์ดเขี้ยวหมาป่า", "rarity": "Common", "desc": "+8% ความแรงคริติคอล / Lv", "stat": "crit_dmg", "val": 0.08},
    "c_30": {"id": "c_30", "name": "การ์ดเสื้อคลุมทนทาน", "rarity": "Common", "desc": "+3% ลดความเสียหาย / Lv", "stat": "dmg_reduce", "val": 0.03},
    "c_31": {"id": "c_31", "name": "การ์ดหินเจาะเกราะ", "rarity": "Common", "desc": "+4% เจาะเกราะศัตรู / Lv", "stat": "pen_pct", "val": 0.04},
    "c_32": {"id": "c_32", "name": "การ์ดเข็มกลัดนาฬิกา", "rarity": "Common", "desc": "+2% ลดคูลดาวน์สกิล / Lv", "stat": "cdr", "val": 0.02},
    "c_33": {"id": "c_33", "name": "การ์ดถ้วยโลหิตจาง", "rarity": "Common", "desc": "+1.5% ดูดเลือดจากดาเมจ / Lv", "stat": "lifesteal", "val": 0.015},
    "c_34": {"id": "c_34", "name": "การ์ดเข็มขัดนักรบ", "rarity": "Common", "desc": "+60 Max HP & +15 Max EP / Lv", "stat": "c_belt", "val": 1.0},

    # --- Uncommon (15 ใบ: เดิม 9 + ใหม่ 6) ---
    "c_11": {"id": "c_11", "name": "การ์ดพละกำลังยักษ์", "rarity": "Uncommon", "desc": "+10% ดาเมจทั้งหมด / Lv", "stat": "dmg_pct", "val": 0.10},
    "c_12": {"id": "c_12", "name": "การ์ดโลหิตมังกร", "rarity": "Uncommon", "desc": "+180 Max HP / Lv", "stat": "max_hp", "val": 180.0},
    "c_13": {"id": "c_13", "name": "การ์ดพายุคลั่ง", "rarity": "Uncommon", "desc": "+10% ความเร็วโจมตี / Lv", "stat": "aspd_pct", "val": 0.10},
    "c_14": {"id": "c_14", "name": "การ์ดเขี้ยวสังหาร", "rarity": "Uncommon", "desc": "+12% ความแรงคริติคอล / Lv", "stat": "crit_dmg", "val": 0.12},
    "c_15": {"id": "c_15", "name": "การ์ดเร่งกระแสเวลา", "rarity": "Uncommon", "desc": "+4% ลดคูลดาวน์สกิล / Lv", "stat": "cdr", "val": 0.04},
    "c_16": {"id": "c_16", "name": "การ์ดเขี้ยวดูดเลือด", "rarity": "Uncommon", "desc": "+3% ดูดเลือดจากดาเมจ / Lv", "stat": "lifesteal", "val": 0.03},
    "c_17": {"id": "c_17", "name": "การ์ดเจาะเกราะเหล็ก", "rarity": "Uncommon", "desc": "+8% เจาะเกราะศัตรู / Lv", "stat": "pen_pct", "val": 0.08},
    "c_18": {"id": "c_18", "name": "การ์ดวงแหวนเพลิง", "rarity": "Uncommon", "desc": "เผาศัตรูรอบตัว 12 ดาเมจ/วิ / Lv", "stat": "burn_aura", "val": 12.0},
    "c_19": {"id": "c_19", "name": "การ์ดไอเย็นเยือกแข็ง", "rarity": "Uncommon", "desc": "ลดความเร็วศัตรูรอบตัว 20% / Lv", "stat": "frost_aura", "val": 0.20},
    "c_35": {"id": "c_35", "name": "การ์ดดาบเหล็กกล้า", "rarity": "Uncommon", "desc": "+28 ATK กายภาพ / Lv", "stat": "phys_atk", "val": 28.0},
    "c_36": {"id": "c_36", "name": "การ์ดตำราเวทย์มนตร์", "rarity": "Uncommon", "desc": "+35 พลังเวทย์ / Lv", "stat": "mag_atk", "val": 35.0},
    "c_37": {"id": "c_37", "name": "การ์ดเกราะเกล็ดศิลา", "rarity": "Uncommon", "desc": "+55 เกราะกายภาพ & เวทย์ / Lv", "stat": "armor_flat", "val": 55.0},
    "c_38": {"id": "c_38", "name": "การ์ดปีกนกนางแอ่น", "rarity": "Uncommon", "desc": "+28 ความเร็วเดิน / Lv", "stat": "move_speed", "val": 28.0},
    "c_39": {"id": "c_39", "name": "การ์ดเหรียญทองคำขาว", "rarity": "Uncommon", "desc": "+25% โบนัสทองที่ได้รับ / Lv", "stat": "gold_pct", "val": 0.25},
    "c_40": {"id": "c_40", "name": "การ์ดโล่สะท้อนหนาม", "rarity": "Uncommon", "desc": "+5% ลดความเสียหาย / Lv", "stat": "dmg_reduce", "val": 0.05},
}
# ================= card_system.py (ส่วนที่ 2 / 8) =================
CARDS_DB.update({
    # --- Rare (12 ใบ: เดิม 7 + ใหม่ 5) ---
    "c_20": {"id": "c_20", "name": "การ์ดจิตสังหารไร้ปรานี", "rarity": "Rare", "desc": "+14% ดาเมจ & +5% คริ / Lv", "stat": "assassin", "val": 1.0},
    "c_21": {"id": "c_21", "name": "การ์ดป้อมปราการเหล็ก", "rarity": "Rare", "desc": "+260 Max HP & +3 HP/วิ / Lv", "stat": "fortress", "val": 1.0},
    "c_22": {"id": "c_22", "name": "การ์ดราชันย์แวมไพร์", "rarity": "Rare", "desc": "+5% ดูดเลือด & +8% ดาเมจ / Lv", "stat": "vampire", "val": 1.0},
    "c_23": {"id": "c_23", "name": "การ์ดนักปราชญ์อมตะ", "rarity": "Rare", "desc": "+6% ลดคูลดาวน์ & +2.5 EP/วิ / Lv", "stat": "sage", "val": 1.0},
    "c_24": {"id": "c_24", "name": "การ์ดสายฟ้าฟาด", "rarity": "Rare", "desc": "ช็อตศัตรูรอบตัว 25 ดาเมจ/วิ / Lv", "stat": "shock_aura", "val": 25.0},
    "c_25": {"id": "c_25", "name": "การ์ดวิญญาณนักล่า", "rarity": "Rare", "desc": "ฆ่าศัตรูฟื้น 25 HP & 10 EP / Lv", "stat": "kill_heal", "val": 1.0},
    "c_26": {"id": "c_26", "name": "การ์ดปีกเทพวายุ", "rarity": "Rare", "desc": "+12% ความเร็วโจมตี & +25 เดินเร็ว / Lv", "stat": "wind_god", "val": 1.0},
    "c_41": {"id": "c_41", "name": "การ์ดจอมขมังเวทย์", "rarity": "Rare", "desc": "+65 พลังเวทย์ & +10% ดาเมจเวทย์ / Lv", "stat": "arch_caster", "val": 1.0},
    "c_42": {"id": "c_42", "name": "การ์ดนักรบคลั่งเลือด", "rarity": "Rare", "desc": "+45 ATK & +12% ความเร็วโจมตี / Lv", "stat": "berserker", "val": 1.0},
    "c_43": {"id": "c_43", "name": "การ์ดผู้พิทักษ์ศักดิ์สิทธิ์", "rarity": "Rare", "desc": "+90 เกราะกาย/เวทย์ & +6% ลดดาเมจ / Lv", "stat": "paladin", "val": 1.0},
    "c_44": {"id": "c_44", "name": "การ์ดเพชฌฆาตเงา", "rarity": "Rare", "desc": "+6% คริ & +22% แรงคริติคอล / Lv", "stat": "executioner", "val": 1.0},
    "c_45": {"id": "c_45", "name": "การ์ดพ่อค้ามหาเศรษฐี", "rarity": "Rare", "desc": "+40% โบนัสทอง & +20 เดินเร็ว / Lv", "stat": "merchant", "val": 1.0},

    # --- Epic (10 ใบ: เดิม 6 + ใหม่ 4) ---
    "ep_1": {
        "id": "ep_1", "name": "การ์ดนักรบวายุคลั่ง", "rarity": "Epic",
        "desc": "+50 ATK, +20% ตีเร็ว | ตีเก็บStack(สูงสุด4): เดิน+1% ตีเร็ว+2%/ขั้น (ไม่ตี1วิลดทีละ1)",
        "stat": "ep_wind_warrior", "val": 1.0
    },
    "ep_2": {
        "id": "ep_2", "name": "การ์ดจอมเวทย์มหาปราชญ์", "rarity": "Epic",
        "desc": "+150 พลังเวทย์ | สกิลติดตัว: เพิ่มพลังเวทย์อีก +12%",
        "stat": "ep_arch_mage", "val": 1.0
    },
    "ep_3": {
        "id": "ep_3", "name": "การ์ดเคียวโลหิตแวมไพร์", "rarity": "Epic",
        "desc": "+12% ดูดเลือด, +40 ATK | ติดตัว: ตีศัตรูเพิ่มดูดเลือด +10% นาน 3วิ (CD 8วิ)",
        "stat": "ep_blood_scythe", "val": 1.0
    },
    "ep_4": {
        "id": "ep_4", "name": "การ์ดผู้พิทักษ์ชีวิตนิรันดร์", "rarity": "Epic",
        "desc": "+450 HP, +120 เกราะกาย/เวทย์ | ติดตัว: โดนตีฟื้นเลือด 40/วิ นาน 3วิ (CD 8วิ)",
        "stat": "ep_life_guardian", "val": 1.0
    },
    "ep_5": {
        "id": "ep_5", "name": "การ์ดบ่อน้ำมนตราศักดิ์สิทธิ์", "rarity": "Epic",
        "desc": "+300 Max EP, +5 EP/วิ | ติดตัว: ฟื้นฟู +1% Max EP ทุกๆ 2 วินาที",
        "stat": "ep_mana_spring", "val": 1.0
    },
    "ep_6": {
        "id": "ep_6", "name": "การ์ดป้อมปราการเหล็กกล้า", "rarity": "Epic",
        "desc": "+400 เกราะกาย/เวทย์ | ลดดาเมจ 10% | โดนตีรับเกราะเพิ่ม +600 นาน 4วิ (CD 12วิ)",
        "stat": "ep_iron_bastion", "val": 1.0
    },
    "ep_7": {
        "id": "ep_7", "name": "การ์ดนักฆ่าเงามรณะ", "rarity": "Epic",
        "desc": "+12% คริ, +35% แรงคริ | ติดตัว: โจมตีศัตรูทำให้เคลื่อนที่เร็ว +25% นาน 2วิ (CD 6วิ)",
        "stat": "ep_shadow_assassin", "val": 1.0
    },
    "ep_8": {
        "id": "ep_8", "name": "การ์ดอัศวินเพลิงพิโรธ", "rarity": "Epic",
        "desc": "+60 ATK, +300 Max HP | ติดตัว: เผาศัตรูรอบตัว 35 ดาเมจ/วิ",
        "stat": "ep_flame_knight", "val": 1.0
    },
    "ep_9": {
        "id": "ep_9", "name": "การ์ดนักบวชแห่งแสง", "rarity": "Epic",
        "desc": "+8% ลดคูลดาวน์, +4 HP/วิ | ติดตัว: กด [F] ฟื้นฟู 25% Max HP & EP ทันที (CD 30วิ)",
        "stat": "ep_light_priest", "val": 1.0
    },
    "ep_10": {
        "id": "ep_10", "name": "การ์ดจอมทัพสายฟ้า", "rarity": "Epic",
        "desc": "+25% ตีเร็ว, +30 เดินเร็ว | ติดตัว: ช็อตศัตรูรอบตัว 40 ดาเมจ/วิ และสโลว์ศัตรู 25%",
        "stat": "ep_thunder_lord", "val": 1.0
    },

    # --- Legendary (7 ใบ: เดิม 4 + ใหม่ 3) ---
    "lg_1": {
        "id": "lg_1", "name": "การ์ดเทพเจ้าแห่งสงคราม", "rarity": "Legendary",
        "desc": "+200 ATK, +5% CDR, +15% ตีเร็ว | เลือด 0 อมตะ 1.5วิ & ดูดเลือด +10% (CD 60วิ)",
        "stat": "lg_war_god", "val": 1.0
    },
    "lg_2": {
        "id": "lg_2", "name": "การ์ดเกราะสะท้อนเทวะ", "rarity": "Legendary",
        "desc": "+200 เกราะกาย/เวทย์, +800 Max HP | ติดตัว: โดนตีสะท้อน True Damage 5% กลับไป",
        "stat": "lg_thorn_god", "val": 1.0
    },
    "lg_3": {
        "id": "lg_3", "name": "การ์ดโล่ศักดิ์สิทธิ์แห่งสวรรค์", "rarity": "Legendary",
        "desc": "+120 ATK, +10% CDR | โดนตีลดดาเมจ 10% 2วิ (CD 5วิ) | กด [F] ลดดาเมจ 50% 10วิ (CD 90วิ)",
        "stat": "lg_heaven_shield", "val": 1.0
    },
    "lg_4": {
        "id": "lg_4", "name": "การ์ดจอมทำลายล้างไร้ขีดจำกัด", "rarity": "Legendary",
        "desc": "+10% เจาะเกราะ, +5% ลดเกราะ | ตี+1 / ฆ่า+5 Stack (สูงสุด 100): ดาเมจ+2% เจาะเกราะ+0.1%/ขั้น",
        "stat": "lg_destroyer", "val": 1.0
    },
    "lg_5": {
        "id": "lg_5", "name": "การ์ดจักรพรรดิแห่งกาลเวลา", "rarity": "Legendary",
        "desc": "+15% CDR, +100 พลังเวทย์, +500 Max EP | กด [F] รีเซ็ตคูลดาวน์สกิลทั้งหมดทันที (CD 45วิ)",
        "stat": "lg_time_emperor", "val": 1.0
    },
    "lg_6": {
        "id": "lg_6", "name": "การ์ดราชันย์มังกรอมตะ", "rarity": "Legendary",
        "desc": "+1,200 Max HP, +150 ATK, +8% ดูดเลือด | เลือดต่ำกว่า 30% ฟื้นฟู 8% Max HP/วิ นาน 4วิ (CD 45วิ)",
        "stat": "lg_dragon_king", "val": 1.0
    },
    "lg_7": {
        "id": "lg_7", "name": "การ์ดเทพธิดาแห่งโชคชะตา", "rarity": "Legendary",
        "desc": "+100% โบนัสทอง, +15% คริ, +40% แรงคริ | ฆ่าศัตรูมีโอกาส 20% รับโบนัสทอง +50 ทันที",
        "stat": "lg_fortune_goddess", "val": 1.0
    },
})

CARD_RARITY_COLS = {
    "Common": (190, 200, 215),
    "Uncommon": (70, 220, 120),
    "Rare": (70, 160, 255),
    "Epic": (200, 90, 255),
    "Legendary": (255, 195, 40),
}

MAX_CARD_LEVEL = 100
# ================= card_system.py (ส่วนที่ 3 / 8) =================
def get_card_stat_preview(cid, lv):
    """คืนค่าข้อความสรุปค่าสถานะจริงของการ์ดที่เลเวลที่กำหนด"""
    info = CARDS_DB.get(cid)
    if not info:
        return ""
    sk = info["stat"]
    val = info["val"]
    mult = 1.0 + (lv - 1) * 0.20

    single_fmt = {
        "dmg_pct": lambda m: f"ดาเมจ +{val * m * 100:.1f}%",
        "max_hp": lambda m: f"Max HP +{val * m:.0f}",
        "aspd_pct": lambda m: f"ตีเร็ว +{val * m * 100:.1f}%",
        "move_speed": lambda m: f"เดินเร็ว +{val * m:.1f}",
        "max_ep": lambda m: f"Max EP +{val * m:.0f}",
        "hp_regen": lambda m: f"ฟื้น HP +{val * m:.2f}/วิ",
        "ep_regen": lambda m: f"ฟื้น EP +{val * m:.2f}/วิ",
        "crit_rate": lambda m: f"คริ +{val * m * 100:.1f}%",
        "crit_dmg": lambda m: f"แรงคริ +{val * m * 100:.1f}%",
        "gold_pct": lambda m: f"ทอง +{val * m * 100:.1f}%",
        "armor_flat": lambda m: f"เกราะกาย/เวท +{val * m:.0f}",
        "cdr": lambda m: f"ลดคูลดาวน์ +{val * m * 100:.1f}%",
        "lifesteal": lambda m: f"ดูดเลือด +{val * m * 100:.1f}%",
        "pen_pct": lambda m: f"เจาะเกราะ +{val * m * 100:.1f}%",
        "phys_atk": lambda m: f"ATK กายภาพ +{val * m:.0f}",
        "mag_atk": lambda m: f"พลังเวทย์ +{val * m:.0f}",
        "dmg_reduce": lambda m: f"ลดดาเมจ +{val * m * 100:.1f}%",
        "burn_aura": lambda m: f"เผารอบตัว {val * m:.1f} ดาเมจ/วิ",
        "frost_aura": lambda m: f"สโลว์รอบตัว {val * m * 100:.1f}%",
        "shock_aura": lambda m: f"ช็อตรอบตัว {val * m:.1f} ดาเมจ/วิ",
        "kill_heal": lambda m: f"ฆ่าฟื้น +{25 * m:.0f} HP / +{10 * m:.0f} EP",
        "c_belt": lambda m: f"Max HP +{60 * m:.0f}, Max EP +{15 * m:.0f}",
        "assassin": lambda m: f"ดาเมจ +{14 * m:.1f}%, คริ +{5 * m:.1f}%",
        "fortress": lambda m: f"Max HP +{260 * m:.0f}, ฟื้น HP +{3 * m:.1f}/วิ",
        "vampire": lambda m: f"ดูดเลือด +{5 * m:.1f}%, ดาเมจ +{8 * m:.1f}%",
        "sage": lambda m: f"ลด CD +{6 * m:.1f}%, ฟื้น EP +{2.5 * m:.2f}/วิ",
        "wind_god": lambda m: f"ตีเร็ว +{12 * m:.1f}%, เดินเร็ว +{25 * m:.1f}",
        "arch_caster": lambda m: f"พลังเวทย์ +{65 * m:.0f}, ดาเมจเวทย์ +{10 * m:.1f}%",
        "berserker": lambda m: f"ATK +{45 * m:.0f}, ตีเร็ว +{12 * m:.1f}%",
        "paladin": lambda m: f"เกราะ +{90 * m:.0f}, ลดดาเมจ +{6 * m:.1f}%",
        "executioner": lambda m: f"คริ +{6 * m:.1f}%, แรงคริ +{22 * m:.1f}%",
        "merchant": lambda m: f"ทอง +{40 * m:.1f}%, เดินเร็ว +{20 * m:.1f}",
        "ep_wind_warrior": lambda m: f"ATK +{50 * m:.0f}, ตีเร็ว +{20 * m:.1f}%",
        "ep_arch_mage": lambda m: f"พลังเวท +{150 * m:.0f} (+12%)",
        "ep_blood_scythe": lambda m: f"ดูดเลือด +{12 * m:.1f}%, ATK +{40 * m:.0f}",
        "ep_life_guardian": lambda m: f"Max HP +{450 * m:.0f}, เกราะ +{120 * m:.0f}",
        "ep_mana_spring": lambda m: f"Max EP +{300 * m:.0f}, ฟื้น EP +{5 * m:.1f}/วิ",
        "ep_iron_bastion": lambda m: f"เกราะ +{400 * m:.0f}, ลดดาเมจ 10%",
        "ep_shadow_assassin": lambda m: f"คริ +{12 * m:.1f}%, แรงคริ +{35 * m:.1f}%",
        "ep_flame_knight": lambda m: f"ATK +{60 * m:.0f}, Max HP +{300 * m:.0f}, เผา {35 * m:.1f}/วิ",
        "ep_light_priest": lambda m: f"ลด CD +{8 * m:.1f}%, ฟื้น HP +{4 * m:.1f}/วิ",
        "ep_thunder_lord": lambda m: f"ตีเร็ว +{25 * m:.1f}%, เดินเร็ว +{30 * m:.1f}, ช็อต {40 * m:.1f}/วิ",
        "lg_war_god": lambda m: f"ATK +{200 * m:.0f}, ลด CD +{5 * m:.1f}%, ตีเร็ว +{15 * m:.1f}%",
        "lg_thorn_god": lambda m: f"เกราะ +{200 * m:.0f}, Max HP +{800 * m:.0f}",
        "lg_heaven_shield": lambda m: f"ATK +{120 * m:.0f}, ลด CD +{10 * m:.1f}%",
        "lg_destroyer": lambda m: f"เจาะเกราะ +{10 * m:.1f}%, ลดเกราะ +{5 * m:.1f}%",
        "lg_time_emperor": lambda m: f"ลด CD +{15 * m:.1f}%, พลังเวทย์ +{100 * m:.0f}, Max EP +{500 * m:.0f}",
        "lg_dragon_king": lambda m: f"Max HP +{1200 * m:.0f}, ATK +{150 * m:.0f}, ดูดเลือด +{8 * m:.1f}%",
        "lg_fortune_goddess": lambda m: f"ทอง +{100 * m:.1f}%, คริ +{15 * m:.1f}%, แรงคริ +{40 * m:.1f}%",
    }
    fn = single_fmt.get(sk)
    return fn(mult) if fn else f"ตัวคูณพลัง x{mult:.2f}"
# ================= card_system.py (ส่วนที่ 4 / 8) =================
class CardSystem:
    def __init__(self):
        self.owned = {}      # cid -> {"count": int, "lv": int (1..100)}
        self.equipped = []   # สวมใส่สูงสุดตาม max_equip
        self.max_equip = 6
        self.selected_card_id = "c_01"
        self.last_roll_card = None
        self.page = 0
        self.filter_rarity = "ALL"

    def roll_gacha(self, menu):
        cost = 20
        if getattr(menu, "diamonds", 0) < cost:
            return None
        menu.diamonds -= cost

        # Common 49%, Uncommon 30%, Rare 15%, Epic 5%, Legendary 1%
        r = random.random()
        if r <= 0.49:
            rar = "Common"
        elif r <= 0.79:
            rar = "Uncommon"
        elif r <= 0.94:
            rar = "Rare"
        elif r <= 0.99:
            rar = "Epic"
        else:
            rar = "Legendary"

        pool = [c for c in CARDS_DB.values() if c["rarity"] == rar]
        picked = random.choice(pool)
        cid = picked["id"]
        if cid not in self.owned:
            self.owned[cid] = {"count": 1, "lv": 1}
        else:
            self.owned[cid]["count"] += 1

        self.last_roll_card = picked
        self.selected_card_id = cid
        return picked

    def toggle_equip(self, cid):
        if cid not in self.owned:
            return
        limit = getattr(self, "max_equip", 6)
        if cid in self.equipped:
            self.equipped.remove(cid)
        elif len(self.equipped) < limit:
            self.equipped.append(cid)
    def get_upgrade_cost(self, lv):
        fixed_cards = {1: 1, 2: 2, 3: 3, 4: 5}
        req_cards = fixed_cards.get(lv, 1 + lv + (lv // 2))
        req_gold = 500 + lv * 100
        return req_cards, req_gold

    def upgrade_card(self, cid, menu):
        if cid not in self.owned:
            return False
        data = self.owned[cid]
        if data["lv"] >= MAX_CARD_LEVEL:
            return False
        req_c, req_g = self.get_upgrade_cost(data["lv"])
        if data["count"] >= req_c and menu.gold >= req_g:
            data["count"] -= req_c
            menu.gold -= req_g
            data["lv"] += 1
            return True
        return False

    def get_equipped_stats(self):
        st = {
            "dmg_pct": 0.0, "max_hp": 0.0, "aspd_pct": 0.0, "move_speed": 0.0,
            "max_ep": 0.0, "hp_regen": 0.0, "ep_regen": 0.0, "crit_rate": 0.0,
            "crit_dmg": 0.0, "gold_pct": 0.0, "armor_flat": 0.0, "cdr": 0.0,
            "lifesteal": 0.0, "pen_pct": 0.0, "burn_aura": 0.0, "frost_aura": 0.0,
            "shock_aura": 0.0, "kill_heal": 0.0,
            "phys_atk": 0.0, "mag_atk": 0.0, "mag_pct": 0.0, "dmg_reduce": 0.0,
            "armor_shred_pct": 0.0,
            "ep_wind_warrior": 0.0, "ep_blood_scythe": 0.0, "ep_life_guardian": 0.0,
            "ep_mana_spring": 0.0, "ep_iron_bastion": 0.0,
            "ep_shadow_assassin": 0.0, "ep_flame_knight": 0.0,
            "ep_light_priest": 0.0, "ep_thunder_lord": 0.0,
            "lg_war_god": 0.0, "lg_thorn_god": 0.0, "lg_heaven_shield": 0.0, "lg_destroyer": 0.0,
            "lg_time_emperor": 0.0, "lg_dragon_king": 0.0, "lg_fortune_goddess": 0.0,
        }
        for cid in self.equipped:
            if cid not in self.owned or cid not in CARDS_DB:
                continue
            lv = self.owned[cid]["lv"]
            lv_mult = 1.0 + (lv - 1) * 0.20
            sk = CARDS_DB[cid]["stat"]
            val = CARDS_DB[cid]["val"]

            if sk in ("dmg_pct", "max_hp", "aspd_pct", "move_speed", "max_ep", "hp_regen",
                      "ep_regen", "crit_rate", "crit_dmg", "gold_pct", "armor_flat", "cdr",
                      "lifesteal", "pen_pct", "burn_aura", "frost_aura", "shock_aura", "kill_heal",
                      "phys_atk", "mag_atk"):
                st[sk] += val * lv_mult
            elif sk == "dmg_reduce":
                st["dmg_reduce"] = min(0.80, st["dmg_reduce"] + val * lv_mult)
            elif sk == "c_belt":
                st["max_hp"] += 60.0 * lv_mult
                st["max_ep"] += 15.0 * lv_mult
            elif sk == "assassin":
                st["dmg_pct"] += 0.14 * lv_mult
                st["crit_rate"] += 0.05 * lv_mult
            elif sk == "fortress":
                st["max_hp"] += 260.0 * lv_mult
                st["hp_regen"] += 3.0 * lv_mult
            elif sk == "vampire":
                st["lifesteal"] += 0.05 * lv_mult
                st["dmg_pct"] += 0.08 * lv_mult
            elif sk == "sage":
                st["cdr"] += 0.06 * lv_mult
                st["ep_regen"] += 2.5 * lv_mult
            elif sk == "wind_god":
                st["aspd_pct"] += 0.12 * lv_mult
                st["move_speed"] += 25.0 * lv_mult
            elif sk == "arch_caster":
                st["mag_atk"] += 65.0 * lv_mult
                st["mag_pct"] += 0.10 * lv_mult
            elif sk == "berserker":
                st["phys_atk"] += 45.0 * lv_mult
                st["aspd_pct"] += 0.12 * lv_mult
            elif sk == "paladin":
                st["armor_flat"] += 90.0 * lv_mult
                st["dmg_reduce"] = min(0.80, st["dmg_reduce"] + 0.06 * lv_mult)
            elif sk == "executioner":
                st["crit_rate"] += 0.06 * lv_mult
                st["crit_dmg"] += 0.22 * lv_mult
            elif sk == "merchant":
                st["gold_pct"] += 0.40 * lv_mult
                st["move_speed"] += 20.0 * lv_mult
            elif sk == "ep_wind_warrior":
                st["phys_atk"] += 50.0 * lv_mult
                st["aspd_pct"] += 0.20 * lv_mult
                st["ep_wind_warrior"] = max(st["ep_wind_warrior"], lv_mult)
            elif sk == "ep_arch_mage":
                st["mag_atk"] += 150.0 * lv_mult
                st["mag_pct"] += 0.12 * lv_mult
            elif sk == "ep_blood_scythe":
                st["lifesteal"] += 0.12 * lv_mult
                st["phys_atk"] += 40.0 * lv_mult
                st["ep_blood_scythe"] = max(st["ep_blood_scythe"], lv_mult)
            elif sk == "ep_life_guardian":
                st["max_hp"] += 450.0 * lv_mult
                st["armor_flat"] += 120.0 * lv_mult
                st["ep_life_guardian"] = max(st["ep_life_guardian"], lv_mult)
            elif sk == "ep_mana_spring":
                st["max_ep"] += 300.0 * lv_mult
                st["ep_regen"] += 5.0 * lv_mult
                st["ep_mana_spring"] = max(st["ep_mana_spring"], lv_mult)
            elif sk == "ep_iron_bastion":
                st["armor_flat"] += 400.0 * lv_mult
                st["dmg_reduce"] = min(0.80, st["dmg_reduce"] + 0.10)
                st["ep_iron_bastion"] = max(st["ep_iron_bastion"], lv_mult)
            elif sk == "ep_shadow_assassin":
                st["crit_rate"] += 0.12 * lv_mult
                st["crit_dmg"] += 0.35 * lv_mult
                st["ep_shadow_assassin"] = max(st["ep_shadow_assassin"], lv_mult)
            elif sk == "ep_flame_knight":
                st["phys_atk"] += 60.0 * lv_mult
                st["max_hp"] += 300.0 * lv_mult
                st["burn_aura"] += 35.0 * lv_mult
                st["ep_flame_knight"] = max(st["ep_flame_knight"], lv_mult)
            elif sk == "ep_light_priest":
                st["cdr"] += 0.08 * lv_mult
                st["hp_regen"] += 4.0 * lv_mult
                st["ep_light_priest"] = max(st["ep_light_priest"], lv_mult)
            elif sk == "ep_thunder_lord":
                st["aspd_pct"] += 0.25 * lv_mult
                st["move_speed"] += 30.0 * lv_mult
                st["shock_aura"] += 40.0 * lv_mult
                st["frost_aura"] += 0.25 * lv_mult
                st["ep_thunder_lord"] = max(st["ep_thunder_lord"], lv_mult)
            elif sk == "lg_war_god":
                st["phys_atk"] += 200.0 * lv_mult
                st["cdr"] += 0.05 * lv_mult
                st["aspd_pct"] += 0.15 * lv_mult
                st["lg_war_god"] = max(st["lg_war_god"], lv_mult)
            elif sk == "lg_thorn_god":
                st["armor_flat"] += 200.0 * lv_mult
                st["max_hp"] += 800.0 * lv_mult
                st["lg_thorn_god"] = max(st["lg_thorn_god"], lv_mult)
            elif sk == "lg_heaven_shield":
                st["phys_atk"] += 120.0 * lv_mult
                st["cdr"] += 0.10 * lv_mult
                st["lg_heaven_shield"] = max(st["lg_heaven_shield"], lv_mult)
            elif sk == "lg_destroyer":
                st["pen_pct"] += 0.10 * lv_mult
                st["armor_shred_pct"] += 0.05 * lv_mult
                st["lg_destroyer"] = max(st["lg_destroyer"], lv_mult)
            elif sk == "lg_time_emperor":
                st["cdr"] += 0.15 * lv_mult
                st["mag_atk"] += 100.0 * lv_mult
                st["max_ep"] += 500.0 * lv_mult
                st["lg_time_emperor"] = max(st["lg_time_emperor"], lv_mult)
            elif sk == "lg_dragon_king":
                st["max_hp"] += 1200.0 * lv_mult
                st["phys_atk"] += 150.0 * lv_mult
                st["lifesteal"] += 0.08 * lv_mult
                st["lg_dragon_king"] = max(st["lg_dragon_king"], lv_mult)
            elif sk == "lg_fortune_goddess":
                st["gold_pct"] += 1.00 * lv_mult
                st["crit_rate"] += 0.15 * lv_mult
                st["crit_dmg"] += 0.40 * lv_mult
                st["lg_fortune_goddess"] = max(st["lg_fortune_goddess"], lv_mult)

        st["cdr"] = min(0.70, st["cdr"])
        return st
# ================= card_system.py (ส่วนที่ 5 / 8) =================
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

    def draw_card_screen(self, surface, mouse_pos, gold, dt=0.016, title_override=None):
        w, h = surface.get_size()
        surface.fill((18, 20, 27))
        btns = []

        pygame.draw.rect(surface, (28, 30, 38), (0, 0, w, 60))
        pygame.draw.line(surface, (60, 70, 90), (0, 60), (w, 60), 2)
        limit = getattr(self, "max_equip", 6)
        hdr_title = title_override or f"คลังการ์ด & กระเป๋าเก็บการ์ดซ้ำ ({len(CARDS_DB)} ใบ | สูงสุด Lv.100)"
        surface.blit(font_lg.render(hdr_title, True, YELLOW), (25, 14))
        g_txt = font_md.render(f"Gold: {gold}  |  สวมใส่: {len(self.equipped)}/{limit} ใบ", True, CYAN)
        surface.blit(g_txt, (w - g_txt.get_width() - 30, 18))
        rarities = ["ALL", "Common", "Uncommon", "Rare", "Epic", "Legendary"]
        fx = 28
        for r_name in rarities:
            fw = 96 if r_name != "ALL" else 68
            f_rect = pygame.Rect(fx, 68, fw, 30)
            is_f = (self.filter_rarity == r_name)
            r_c = YELLOW if r_name == "ALL" else CARD_RARITY_COLS.get(r_name, WHITE)
            pygame.draw.rect(surface, (50, 58, 78) if is_f else (28, 32, 42), f_rect, border_radius=6)
            pygame.draw.rect(surface, r_c if is_f else GRAY, f_rect, 2 if is_f else 1, border_radius=6)
            ft = font_sm.render(r_name, True, r_c if is_f else WHITE)
            surface.blit(ft, (f_rect.centerx - ft.get_width() // 2, f_rect.centery - ft.get_height() // 2))
            btns.append(("FILTER", r_name, f_rect))
            fx += fw + 8

        filtered_ids = [
            cid for cid, info in CARDS_DB.items()
            if self.filter_rarity == "ALL" or info["rarity"] == self.filter_rarity
        ]
        if not filtered_ids:
            filtered_ids = list(CARDS_DB.keys())

        if self.selected_card_id not in filtered_ids:
            self.selected_card_id = filtered_ids[0]

        left_x, left_y = 28, 106
        card_w, card_h, gap = 200, 90, 9
        cols = 3
        total_pages = max(1, (len(filtered_ids) + 14) // 15)
        self.page = max(0, min(total_pages - 1, self.page))

        page_ids = filtered_ids[self.page * 15 : (self.page + 1) * 15]
        for idx, cid in enumerate(page_ids):
            c_i = idx % cols
            r_i = idx // cols
            cx = left_x + c_i * (card_w + gap)
            cy = left_y + r_i * (card_h + gap)
            rect = pygame.Rect(cx, cy, card_w, card_h)

            info = CARDS_DB[cid]
            owned_data = self.owned.get(cid)
            r_col = CARD_RARITY_COLS.get(info["rarity"], WHITE)
            is_sel = (self.selected_card_id == cid)
            is_eq = (cid in self.equipped)

            bg = (46, 54, 72) if is_sel else ((32, 38, 50) if owned_data else (22, 24, 30))
            pygame.draw.rect(surface, bg, rect, border_radius=10)
            pygame.draw.rect(surface, YELLOW if is_sel else (r_col if owned_data else GRAY), rect, 3 if is_sel else 2, border_radius=10)

            surface.blit(font_sm.render(info["name"], True, r_col if owned_data else GRAY), (cx + 10, cy + 8))
            surface.blit(font_sm.render(f"[{info['rarity']}]", True, r_col if owned_data else GRAY), (cx + 10, cy + 28))

            if owned_data:
                surface.blit(font_sm.render(f"Lv.{owned_data['lv']}/100 | ในกระเป๋า: {owned_data['count']}", True, GREEN), (cx + 10, cy + 48))
            else:
                surface.blit(font_sm.render("ยังไม่ได้รับ", True, RED), (cx + 10, cy + 48))

            if is_eq:
                surface.blit(font_sm.render("[สวมใส่อยู่]", True, YELLOW), (cx + 10, cy + 68))

            btns.append(("SELECT", cid, rect))

        nav_y = left_y + 5 * (card_h + gap) + 4
        prev_btn = pygame.Rect(left_x, nav_y, 145, 38)
        next_btn = pygame.Rect(left_x + cols * (card_w + gap) - gap - 145, nav_y, 145, 38)
        pygame.draw.rect(surface, (50, 60, 80) if self.page > 0 else (30, 32, 40), prev_btn, border_radius=8)
        pygame.draw.rect(surface, WHITE if self.page > 0 else GRAY, prev_btn, 1, border_radius=8)
        pt = font_sm.render("< ก่อนหน้า", True, WHITE if self.page > 0 else GRAY)
        surface.blit(pt, (prev_btn.centerx - pt.get_width() // 2, prev_btn.centery - pt.get_height() // 2))
        btns.append(("PREV_PAGE", None, prev_btn))

        pg_lbl = font_md.render(f"หน้า {self.page + 1} / {total_pages}", True, YELLOW)
        surface.blit(pg_lbl, (left_x + (cols * (card_w + gap) - gap) // 2 - pg_lbl.get_width() // 2, nav_y + 6))

        pygame.draw.rect(surface, (50, 60, 80) if self.page < total_pages - 1 else (30, 32, 40), next_btn, border_radius=8)
        pygame.draw.rect(surface, WHITE if self.page < total_pages - 1 else GRAY, next_btn, 1, border_radius=8)
        nt = font_sm.render("ถัดไป >", True, WHITE if self.page < total_pages - 1 else GRAY)
        surface.blit(nt, (next_btn.centerx - nt.get_width() // 2, next_btn.centery - nt.get_height() // 2))
        btns.append(("NEXT_PAGE", None, next_btn))
# ================= card_system.py (ส่วนที่ 6 / 8) =================
        right_x = left_x + cols * (card_w + gap) + 18
        right_w = w - right_x - 28
        panel = pygame.Rect(right_x, left_y, right_w, h - 180)
        pygame.draw.rect(surface, (26, 30, 40), panel, border_radius=14)

        cur_info = CARDS_DB[self.selected_card_id]
        own = self.owned.get(self.selected_card_id)
        r_col = CARD_RARITY_COLS.get(cur_info["rarity"], WHITE)
        pygame.draw.rect(surface, r_col, panel, 2, border_radius=14)

        surface.blit(font_lg.render(cur_info["name"], True, r_col), (right_x + 18, panel.y + 16))
        surface.blit(font_sm.render(f"ระดับ: {cur_info['rarity']}", True, WHITE), (right_x + 18, panel.y + 52))

        desc_lines = self._wrap_text(cur_info["desc"], font_sm, right_w - 36)
        for di, dline in enumerate(desc_lines[:3]):
            surface.blit(font_sm.render(dline, True, GREEN), (right_x + 18, panel.y + 78 + di * 22))

        if own:
            cur_lv = own["lv"]
            eff_pct = 100 + (cur_lv - 1) * 20
            surface.blit(font_md.render(f"เลเวล: Lv.{cur_lv} / {MAX_CARD_LEVEL}  (พลัง {eff_pct}%)", True, YELLOW),
                         (right_x + 18, panel.y + 148))
            surface.blit(font_sm.render(f"การ์ดซ้ำในกระเป๋า Inventory: {own['count']} ใบ", True, CYAN),
                         (right_x + 18, panel.y + 176))

            cur_stat_str = get_card_stat_preview(self.selected_card_id, cur_lv)
            surface.blit(font_sm.render(f"พลังปัจจุบัน (Lv.{cur_lv}): {cur_stat_str}", True, WHITE),
                         (right_x + 18, panel.y + 206))
            if cur_lv < MAX_CARD_LEVEL:
                next_stat_str = get_card_stat_preview(self.selected_card_id, cur_lv + 1)
                surface.blit(font_sm.render(f"เมื่ออัปเป็น Lv.{cur_lv + 1} (+20%): {next_stat_str}", True, YELLOW),
                             (right_x + 18, panel.y + 232))

            limit = getattr(self, "max_equip", 6)
            is_eq = (self.selected_card_id in self.equipped)
            eq_btn = pygame.Rect(right_x + 18, panel.bottom - 128, right_w - 36, 50)
            can_eq = is_eq or len(self.equipped) < limit
            pygame.draw.rect(surface, (200, 70, 70) if is_eq else ((60, 195, 95) if can_eq else GRAY), eq_btn,
                             border_radius=10)
            pygame.draw.rect(surface, WHITE, eq_btn, 2, border_radius=10)
            et = font_md.render("ถอดการ์ดออก" if is_eq else f"สวมใส่การ์ด (สูงสุด {limit} ใบ)", True, WHITE)
            surface.blit(et, (eq_btn.centerx - et.get_width() // 2, eq_btn.centery - et.get_height() // 2))
            btns.append(("UNEQUIP" if is_eq else "EQUIP", self.selected_card_id, eq_btn))

            req_c, req_g = self.get_upgrade_cost(cur_lv)
            up_btn = pygame.Rect(right_x + 18, panel.bottom - 66, right_w - 36, 50)
            can_up = (cur_lv < MAX_CARD_LEVEL and own["count"] >= req_c and gold >= req_g)
            pygame.draw.rect(surface, (65, 135, 235) if can_up else (55, 60, 75), up_btn, border_radius=10)
            pygame.draw.rect(surface, WHITE, up_btn, 1, border_radius=10)
            ut_str = "MAX LEVEL (100)" if cur_lv >= MAX_CARD_LEVEL else f"อัปเกรด Lv.{cur_lv + 1} ({req_c}ใบซ้ำ + {req_g}G)"
            ut = font_sm.render(ut_str, True, WHITE if can_up else GRAY)
            surface.blit(ut, (up_btn.centerx - ut.get_width() // 2, up_btn.centery - ut.get_height() // 2))
            btns.append(("UPGRADE_CARD", self.selected_card_id, up_btn))
        else:
            surface.blit(font_md.render("ยังไม่มีการ์ดใบนี้ในกระเป๋า", True, RED), (right_x + 18, panel.y + 180))
            surface.blit(font_sm.render("สุ่มรับได้จากตู้ GACHA หน้า Lobby", True, GRAY),
                         (right_x + 18, panel.y + 212))

        back_rect = pygame.Rect(w // 2 - 110, h - 58, 220, 44)
        pygame.draw.rect(surface, (80, 85, 100), back_rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, back_rect, 2, border_radius=10)
        bt = font_md.render("กลับหน้าหลัก", True, WHITE)
        surface.blit(bt, (back_rect.centerx - bt.get_width() // 2, back_rect.centery - bt.get_height() // 2))
        btns.append(("BACK", None, back_rect))

        return btns

    def to_dict(self):
        return {"owned": self.owned, "equipped": self.equipped}

    def from_dict(self, d):
        if not d:
            return
        self.owned = d.get("owned", {})
        limit = getattr(self, "max_equip", 6)
        self.equipped = d.get("equipped", [])[:limit]

# ================= card_system.py (ส่วนที่ 7 / 8) =================
def trigger_card_active(player):
    """กดปุ่ม F เพื่อใช้งานสกิลกดใช้ของการ์ด"""
    c_stats = getattr(player, "_card_stats_cache", {})
    used = False

    # Legendary 3: โล่ศักดิ์สิทธิ์แห่งสวรรค์ (ลดดาเมจ 50% 10วิ)
    if c_stats.get("lg_heaven_shield", 0.0) > 0 and getattr(player, "lg3_active_cd", 0.0) <= 0:
        player.lg3_active_timer = 10.0
        player.lg3_active_cd = 90.0
        used = True

    # Legendary 5: จักรพรรดิแห่งกาลเวลา (รีเซ็ตคูลดาวน์สกิลทั้งหมด)
    if c_stats.get("lg_time_emperor", 0.0) > 0 and getattr(player, "lg5_active_cd", 0.0) <= 0:
        for cd_attr in ("s1_cd", "s2_cd", "s3_cd", "s4_cd"):
            if hasattr(player, cd_attr):
                setattr(player, cd_attr, 0.0)
        player.lg5_active_cd = 45.0
        used = True

    # Epic 9: นักบวชแห่งแสง (ฟื้นฟู 25% Max HP & EP ทันที)
    if c_stats.get("ep_light_priest", 0.0) > 0 and getattr(player, "ep9_active_cd", 0.0) <= 0:
        player.hp = min(player.max_hp, player.hp + player.max_hp * 0.25)
        player.ep = min(player.max_ep, player.ep + player.max_ep * 0.25)
        player.ep9_active_cd = 30.0
        used = True

    return used


def apply_cards_to_game(player, enemies, card_stats, dt, damage_texts=None):
    if not card_stats:
        return
    player._card_stats_cache = card_stats

    if not getattr(player, "_card_init_done", False):
        player._card_init_done = True
        player._base_aa_interval_card = getattr(player, "aa_base_interval", 0.45)
        player._base_speed_card = getattr(player, "base_speed", getattr(player, "speed", 220.0))

    # นับถอยหลังคูลดาวน์และบัฟการ์ดทั้งหมด
    for attr in (
        "ep3_cd", "ep3_buff", "ep4_cd", "ep4_buff", "ep6_cd", "ep6_buff",
        "ep7_cd", "ep7_buff", "ep9_active_cd",
        "lg1_cd", "lg1_immortal", "lg3_pass_cd", "lg3_pass_buff",
        "lg3_active_cd", "lg3_active_timer", "lg5_active_cd", "lg6_cd", "lg6_buff"
    ):
        val = getattr(player, attr, 0.0)
        if val > 0:
            setattr(player, attr, max(0.0, val - dt))

    # Epic 5: ฟื้นฟู +1% Max EP ทุกๆ 2 วินาที
    if card_stats.get("ep_mana_spring", 0.0) > 0:
        t2 = getattr(player, "ep5_tick", 0.0) + dt
        if t2 >= 2.0:
            t2 -= 2.0
            player.ep = min(player.max_ep, player.ep + player.max_ep * 0.01)
        player.ep5_tick = t2

    # Epic 4: ฟื้นฟู 40 HP/วิ นาน 3 วิ เมื่อโดนตี
    if getattr(player, "ep4_buff", 0.0) > 0 and player.hp < player.max_hp:
        player.hp = min(player.max_hp, player.hp + 40.0 * dt)

    # Legendary 6: ราชันย์มังกรอมตะ (เลือดต่ำกว่า 30% ฟื้นฟู 8% Max HP/วิ นาน 4วิ)
    if card_stats.get("lg_dragon_king", 0.0) > 0:
        if player.hp < player.max_hp * 0.30 and getattr(player, "lg6_cd", 0.0) <= 0:
            player.lg6_buff = 4.0
            player.lg6_cd = 45.0
        if getattr(player, "lg6_buff", 0.0) > 0 and player.hp < player.max_hp:
            player.hp = min(player.max_hp, player.hp + (player.max_hp * 0.08) * dt)

    # ฟื้นฟูเลือด/EP ปกติ + ลดคูลดาวน์
    if card_stats.get("hp_regen", 0.0) > 0 and player.hp < player.max_hp:
        player.hp = min(player.max_hp, player.hp + card_stats["hp_regen"] * dt)
    if card_stats.get("ep_regen", 0.0) > 0:
        player.ep = min(player.max_ep, player.ep + card_stats["ep_regen"] * dt)
    if card_stats.get("cdr", 0.0) > 0:
        for cd_attr in ("s1_cd", "s2_cd", "s3_cd", "s4_cd"):
            c_val = getattr(player, cd_attr, 0.0)
            if c_val > 0:
                setattr(player, cd_attr, max(0.0, c_val - card_stats["cdr"] * dt))
# ================= card_system.py (ส่วนที่ 8 / 8) =================
    # ตรวจจับจังหวะผู้เล่นโดนโจมตี (เทียบ HP เฟรมก่อน)
    prev_p_hp = getattr(player, "_prev_p_hp_card", player.hp)
    if player.hp < prev_p_hp:
        dmg_taken = prev_p_hp - player.hp

        reduce_pct = card_stats.get("dmg_reduce", 0.0)
        if getattr(player, "lg3_pass_buff", 0.0) > 0:
            reduce_pct += 0.10
        if getattr(player, "lg3_active_timer", 0.0) > 0:
            reduce_pct += 0.50
        reduce_pct = min(0.85, reduce_pct)
        if reduce_pct > 0:
            player.hp += dmg_taken * reduce_pct

        if card_stats.get("ep_life_guardian", 0.0) > 0 and getattr(player, "ep4_cd", 0.0) <= 0:
            player.ep4_buff = 3.0
            player.ep4_cd = 8.0

        if card_stats.get("ep_iron_bastion", 0.0) > 0 and getattr(player, "ep6_cd", 0.0) <= 0:
            player.ep6_buff = 4.0
            player.ep6_cd = 12.0

        if getattr(player, "ep6_buff", 0.0) > 0:
            bonus_arm = 600.0 * card_stats.get("ep_iron_bastion", 1.0)
            shield_mitigate = bonus_arm / (100.0 + bonus_arm)
            player.hp += dmg_taken * (1.0 - reduce_pct) * shield_mitigate

        if card_stats.get("lg_heaven_shield", 0.0) > 0 and getattr(player, "lg3_pass_cd", 0.0) <= 0:
            player.lg3_pass_buff = 2.0
            player.lg3_pass_cd = 5.0

        if card_stats.get("lg_thorn_god", 0.0) > 0 and enemies:
            nearest = min(enemies, key=lambda en: math.hypot(en.x - player.x, en.y - player.y))
            nearest.hp -= dmg_taken * 0.05

        if player.hp <= 0 and card_stats.get("lg_war_god", 0.0) > 0 and getattr(player, "lg1_cd", 0.0) <= 0:
            player.hp = 1.0
            player.lg1_immortal = 1.5
            player.lg1_cd = 60.0

    if getattr(player, "lg1_immortal", 0.0) > 0 and player.hp < 1.0:
        player.hp = 1.0

    # ตรวจจับจังหวะผู้เล่นโจมตีศัตรู
    prev_e_map = getattr(player, "_prev_e_hp_card", {})
    hit_any = False
    lifesteal_total = card_stats.get("lifesteal", 0.0)
    if getattr(player, "ep3_buff", 0.0) > 0:
        lifesteal_total += 0.10
    if getattr(player, "lg1_immortal", 0.0) > 0:
        lifesteal_total += 0.10

    lg4_stacks = getattr(player, "lg4_stacks", 0)
    stack_pen = (lg4_stacks * 0.001) if card_stats.get("lg_destroyer", 0.0) > 0 else 0.0
    dmg_mult_stack = (lg4_stacks * 0.02) if card_stats.get("lg_destroyer", 0.0) > 0 else 0.0
    shred_bonus = card_stats.get("armor_shred_pct", 0.0)

    aura_tick = getattr(player, "_card_aura_tick", 0.0) + dt
    trigger_aura_now = False
    if aura_tick >= 1.0:
        aura_tick -= 1.0
        trigger_aura_now = True
    player._card_aura_tick = aura_tick

    for e in enemies:
        old_ehp = prev_e_map.get(id(e))
        e._card_extra_dmg = 0.0
        if old_ehp is not None and e.hp < old_ehp:
            hit_any = True
            dealt = old_ehp - e.hp
            extra = dealt * (shred_bonus + stack_pen + dmg_mult_stack)
            if extra > 0:
                e.hp -= extra
                e._card_extra_dmg = extra
                dealt += extra
            if lifesteal_total > 0 and player.hp < player.max_hp:
                player.hp = min(player.max_hp, player.hp + dealt * lifesteal_total)

        if math.hypot(e.x - player.x, e.y - player.y) <= 155:
            if trigger_aura_now:
                aura_d = card_stats.get("burn_aura", 0.0) + card_stats.get("shock_aura", 0.0)
                if aura_d > 0:
                    e.hp -= aura_d
                    e._aura_hit_frame = True
                    if isinstance(damage_texts, list):
                        a_col = CYAN if card_stats.get("shock_aura", 0.0) > 0 else ORANGE
                        damage_texts.append(DamageText(e.x, e.y - e.radius, aura_d, color=a_col))
            if card_stats.get("frost_aura", 0.0) > 0 and hasattr(e, "slow_timer"):
                e.slow_timer = max(getattr(e, "slow_timer", 0.0), 0.3)

        if e.hp <= 0 and not getattr(e, "_card_kill_counted", False):
            e._card_kill_counted = True
            if card_stats.get("lg_destroyer", 0.0) > 0:
                player.lg4_stacks = min(100, getattr(player, "lg4_stacks", 0) + 5)
            if card_stats.get("kill_heal", 0.0) > 0:
                player.hp = min(player.max_hp, player.hp + 25.0 * card_stats["kill_heal"])
                player.ep = min(player.max_ep, player.ep + 10.0 * card_stats["kill_heal"])
            if card_stats.get("lg_fortune_goddess", 0.0) > 0 and random.random() < 0.20:
                player._bonus_gold_drop = getattr(player, "_bonus_gold_drop", 0) + 50

    if hit_any:
        player.no_hit_timer = 0.0
        if card_stats.get("ep_wind_warrior", 0.0) > 0:
            player.ep1_stacks = min(4, getattr(player, "ep1_stacks", 0) + 1)
        if card_stats.get("ep_blood_scythe", 0.0) > 0 and getattr(player, "ep3_cd", 0.0) <= 0:
            player.ep3_buff = 3.0
            player.ep3_cd = 8.0
        if card_stats.get("ep_shadow_assassin", 0.0) > 0 and getattr(player, "ep7_cd", 0.0) <= 0:
            player.ep7_buff = 2.0
            player.ep7_cd = 6.0
        if card_stats.get("lg_destroyer", 0.0) > 0:
            player.lg4_stacks = min(100, getattr(player, "lg4_stacks", 0) + 1)
    else:
        if getattr(player, "ep1_stacks", 0) > 0:
            t_no = getattr(player, "no_hit_timer", 0.0) + dt
            if t_no >= 1.0:
                t_no -= 1.0
                player.ep1_stacks = max(0, player.ep1_stacks - 1)
            player.no_hit_timer = t_no

    ep1_st = getattr(player, "ep1_stacks", 0)
    spd_mult = 1.0 + ep1_st * 0.01 + (0.25 if getattr(player, "ep7_buff", 0.0) > 0 else 0.0)
    base_aa = getattr(player, "_base_aa_interval_card", 0.45)

    # เก็บค่าความเร็วตั้งต้นที่แท้จริงของฮีโร่ตัวนั้น (ไม่ใช้ค่าหลอก 220.0)
    if not hasattr(player, "_true_init_speed") and hasattr(player, "speed"):
        player._true_init_speed = player.speed

    if hasattr(player, "_true_init_speed") and hasattr(player, "speed"):
        player.speed = player._true_init_speed * spd_mult

    if hasattr(player, "aa_base_interval"):
        player.aa_base_interval = max(0.08, base_aa / (1.0 + ep1_st * 0.02))

    player._prev_p_hp_card = player.hp
    player._prev_e_hp_card = {id(en): en.hp for en in enemies}


def save_game_data(menu, cards, items=None):
    data = {
        "menu": menu.to_dict(),
        "cards": cards.to_dict(),
        "items": items.to_dict() if items is not None else {},
    }
    try:
        with open("save_data.json", "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def load_game_data(menu, cards, items=None):
    if not os.path.exists("save_data.json"):
        return
    try:
        with open("save_data.json", "r", encoding="utf-8") as f:
            data = json.load(f)
        if "menu" in data:
            menu.from_dict(data["menu"])
        if "cards" in data:
            cards.from_dict(data["cards"])
        if items is not None and "items" in data:
            items.from_dict(data["items"])
    except Exception:
        pass


def reset_game_data(menu, cards, items=None):
    menu.__init__()
    cards.__init__()
    if items is not None:
        items.__init__()
    save_game_data(menu, cards, items)
