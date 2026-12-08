# ==============================================================================
# ไฟล์: shop_system.py (ฉบับสมบูรณ์ล่าสุด - แบ่ง 10 ส่วน)
# ส่วนที่ 1/10: Import, คลังแพ็คเติมรายวัน และคลังของขวัญฟรีประจำวัน (สุ่มเปลี่ยนทุกวัน)
# ==============================================================================
import pygame
import random
from datetime import datetime
from settings import *

GOLD_BRIGHT = (255, 225, 105)

DAILY_REAL_PACKS_POOL = [
    {"id": "dp_30_a",  "name": "แพ็คเริ่มต้นนักผจญภัย",   "orig_thb": 40,  "sale_thb": 30,  "gold": 5000,   "diamond": 180,  "chest": "สุ่มลูกแก้ว ORB + สุ่มไอเทม",              "bonus": ["orb", "item"],                     "col": GREEN},
    {"id": "dp_30_b",  "name": "แพ็คฝึกฝนลูกสมุนน้อย",    "orig_thb": 40,  "sale_thb": 30,  "gold": 6000,   "diamond": 160,  "chest": "สุ่มลูกสมุน + สุ่มการ์ดพลัง",             "bonus": ["minion", "card"],                  "col": GREEN},
    {"id": "dp_90_a",  "name": "แพ็คนักล่าสมบัติรายวัน",  "orig_thb": 120, "sale_thb": 90,  "gold": 18000,  "diamond": 600,  "chest": "สุ่มลูกแก้ว + ลูกสมุน + การ์ด",            "bonus": ["orb", "minion", "card"],           "col": CYAN},
    {"id": "dp_90_b",  "name": "แพ็คผู้พิชิตดันเจียน",    "orig_thb": 120, "sale_thb": 90,  "gold": 22000,  "diamond": 550,  "chest": "สุ่มลูกแก้ว x2 + สุ่มไอเทม",               "bonus": ["orb", "orb", "item"],              "col": CYAN},
    {"id": "dp_180_a", "name": "แพ็คขุนพลไร้พ่าย",        "orig_thb": 240, "sale_thb": 180, "gold": 45000,  "diamond": 1350, "chest": "สุ่มครบ 4 อย่าง (ลูกแก้ว/สมุน/การ์ด/ไอเทม)","bonus": ["orb", "minion", "card", "item"],   "col": PURPLE},
    {"id": "dp_180_b", "name": "แพ็คจอมเวทอัญเชิญ",       "orig_thb": 240, "sale_thb": 180, "gold": 50000,  "diamond": 1250, "chest": "สุ่มลูกสมุน x2 + สุ่มลูกแก้ว x2",          "bonus": ["minion", "minion", "orb", "orb"],  "col": PURPLE},
    {"id": "dp_360_a", "name": "แพ็คมหาเทพเจ้าสุริยัน",   "orig_thb": 480, "sale_thb": 360, "gold": 110000, "diamond": 3000, "chest": "สุ่มลูกแก้ว x2 & ลูกสมุน x2",              "bonus": ["orb", "orb", "minion", "minion"],  "col": GOLD_BRIGHT},
    {"id": "dp_360_b", "name": "แพ็คจักรพรรดิเหนือฟ้า",   "orig_thb": 480, "sale_thb": 360, "gold": 130000, "diamond": 2800, "chest": "สุ่มลูกแก้ว x3 + การ์ด + ไอเทม",           "bonus": ["orb", "orb", "orb", "card", "item"],"col": GOLD_BRIGHT},
]

DAILY_FREE_GIFT_POOL = [
    {"id": "dfree_1",  "name": "ของขวัญสายฟรี: กล่องลูกแก้ว ORB",     "gold": 1000, "diamond": 30, "chest": "ฟรี! สุ่มลูกแก้ว ORB x1",          "bonus": ["orb"]},
    {"id": "dfree_2",  "name": "ของขวัญสายฟรี: แคปซูลลูกสมุน",        "gold": 1200, "diamond": 25, "chest": "ฟรี! สุ่มลูกสมุน x1",             "bonus": ["minion"]},
    {"id": "dfree_3",  "name": "ของขวัญสายฟรี: ซองการ์ดพลัง",         "gold": 1000, "diamond": 35, "chest": "ฟรี! สุ่มการ์ดพลัง x1",           "bonus": ["card"]},
    {"id": "dfree_4",  "name": "ของขวัญสายฟรี: หีบชิ้นส่วนไอเทม",     "gold": 1500, "diamond": 25, "chest": "ฟรี! สุ่มชิ้นส่วนไอเทม x1",       "bonus": ["item"]},
    {"id": "dfree_5",  "name": "ของขวัญสายฟรี: คลังทองคำฉุกเฉิน",     "gold": 4500, "diamond": 20, "chest": "ฟรี! ทองก้อนโต + สุ่มไอเทม x1",    "bonus": ["item"]},
    {"id": "dfree_6",  "name": "ของขวัญสายฟรี: ถุงเพชรนำโชค",         "gold": 800,  "diamond": 80, "chest": "ฟรี! เพชรพิเศษ + สุ่มการ์ด x1",    "bonus": ["card"]},
    {"id": "dfree_7",  "name": "ของขวัญสายฟรี: หีบคู่หูออกรบ",        "gold": 1500, "diamond": 30, "chest": "ฟรี! สุ่มลูกแก้ว + สุ่มลูกสมุน",   "bonus": ["orb", "minion"]},
    {"id": "dfree_8",  "name": "ของขวัญสายฟรี: หีบเสริมแกร่งอุปกรณ์", "gold": 1500, "diamond": 30, "chest": "ฟรี! สุ่มการ์ด + สุ่มไอเทม",      "bonus": ["card", "item"]},
    {"id": "dfree_9",  "name": "ของขวัญสายฟรี: กล่องลูกแก้วคู่",      "gold": 1000, "diamond": 20, "chest": "ฟรี! สุ่มลูกแก้ว ORB x2",          "bonus": ["orb", "orb"]},
    {"id": "dfree_10", "name": "ของขวัญสายฟรี: แคปซูลสมุนคู่",       "gold": 1000, "diamond": 20, "chest": "ฟรี! สุ่มลูกสมุน x2",             "bonus": ["minion", "minion"]},
    {"id": "dfree_11", "name": "ของขวัญสายฟรี: มหาสมบัติประจำวัน",    "gold": 3000, "diamond": 50, "chest": "ฟรี! สุ่มลูกแก้ว + การ์ด + ไอเทม", "bonus": ["orb", "card", "item"]},
    {"id": "dfree_12", "name": "ของขวัญสายฟรี: แจ็คพอตสายฟรี!",       "gold": 5000, "diamond": 100,"chest": "ฟรี! สุ่มครบ 4 อย่าง!",            "bonus": ["orb", "minion", "card", "item"]},
]
# ==============================================================================
# ส่วนที่ 2/10: คลังช็อปสายฟรี 16 รายการ, Battle Pass 100 เลเวล, ล็อกอิน 7 วัน และร้านค้า
# ==============================================================================
FREE_SHOP_POOL = [
    {"id": "fs_orb_g",    "name": "กล่องสุ่มลูกแก้ว ORB (จ่ายทอง) [ลด 30%]",      "bonus": ["orb"],                           "currency": "GOLD",    "price": 3500,  "orig_price": 5000,  "col": (0, 235, 220)},
    {"id": "fs_orb_d",    "name": "กล่องสุ่มลูกแก้ว ORB (จ่ายเพชร) [ลด 30%]",     "bonus": ["orb"],                           "currency": "DIAMOND", "price": 105,   "orig_price": 150,   "col": (0, 235, 220)},
    {"id": "fs_orb2",     "name": "แพ็คคู่ลูกแก้ว ORB x2 [ลด 30%]",               "bonus": ["orb", "orb"],                    "currency": "DIAMOND", "price": 210,   "orig_price": 300,   "col": (0, 235, 220)},
    {"id": "fs_min_g",    "name": "แคปซูลสุ่มลูกสมุน (จ่ายทอง) [ลด 30%]",         "bonus": ["minion"],                        "currency": "GOLD",    "price": 4900,  "orig_price": 7000,  "col": (255, 190, 75)},
    {"id": "fs_min_d",    "name": "แคปซูลสุ่มลูกสมุน (จ่ายเพชร) [ลด 30%]",        "bonus": ["minion"],                        "currency": "DIAMOND", "price": 140,   "orig_price": 200,   "col": (255, 190, 75)},
    {"id": "fs_min2",     "name": "แพ็คคู่ลูกสมุนคู่ใจ x2 [ลด 30%]",              "bonus": ["minion", "minion"],              "currency": "DIAMOND", "price": 280,   "orig_price": 400,   "col": (255, 190, 75)},
    {"id": "fs_card_g",   "name": "ซองสุ่มการ์ดพลัง (จ่ายทอง) [ลด 30%]",          "bonus": ["card"],                          "currency": "GOLD",    "price": 5600,  "orig_price": 8000,  "col": (190, 110, 255)},
    {"id": "fs_card_d",   "name": "ซองสุ่มการ์ดพลัง (จ่ายเพชร) [ลด 30%]",         "bonus": ["card"],                          "currency": "DIAMOND", "price": 175,   "orig_price": 250,   "col": (190, 110, 255)},
    {"id": "fs_card2",    "name": "แพ็คคู่การ์ดพลัง x2 [ลด 30%]",                 "bonus": ["card", "card"],                  "currency": "DIAMOND", "price": 350,   "orig_price": 500,   "col": (190, 110, 255)},
    {"id": "fs_item_g",   "name": "กล่องสุ่มชิ้นส่วนไอเทม (จ่ายทอง) [ลด 30%]",     "bonus": ["item"],                          "currency": "GOLD",    "price": 4200,  "orig_price": 6000,  "col": (85, 230, 145)},
    {"id": "fs_item_d",   "name": "กล่องสุ่มชิ้นส่วนไอเทม (จ่ายเพชร) [ลด 30%]",    "bonus": ["item"],                          "currency": "DIAMOND", "price": 105,   "orig_price": 150,   "col": (85, 230, 145)},
    {"id": "fs_item2",    "name": "กล่องสุ่มไอเทม x2 [ลด 30%]",                   "bonus": ["item", "item"],                  "currency": "GOLD",    "price": 8400,  "orig_price": 12000, "col": (85, 230, 145)},
    {"id": "fs_mix_om",   "name": "เซ็ตคู่หู: ลูกแก้ว + ลูกสมุน [ลด 30%]",        "bonus": ["orb", "minion"],                 "currency": "DIAMOND", "price": 245,   "orig_price": 350,   "col": CYAN},
    {"id": "fs_mix_ci",   "name": "เซ็ตเสริมแกร่ง: การ์ด + ไอเทม [ลด 30%]",       "bonus": ["card", "item"],                  "currency": "GOLD",    "price": 9800,  "orig_price": 14000, "col": GREEN},
    {"id": "fs_mix_all_g","name": "หีบสุ่มครบ 4 อย่าง (จ่ายทอง) [ลด 30%]",        "bonus": ["orb", "minion", "card", "item"], "currency": "GOLD",    "price": 18000, "orig_price": 26000, "col": GOLD_BRIGHT},
    {"id": "fs_mix_all_d","name": "หีบสุ่มครบ 4 อย่าง (จ่ายเพชร) [ลด 30%]",       "bonus": ["orb", "minion", "card", "item"], "currency": "DIAMOND", "price": 525,   "orig_price": 750,   "col": GOLD_BRIGHT},
]

BP_REWARDS_TABLE = []
for lv in range(1, 101):
    _bp_cycle = ["orb", "minion", "card", "item"]
    _b_type = _bp_cycle[(lv - 1) % 4]
    _b_th = {"orb": "สุ่มลูกแก้ว", "minion": "สุ่มลูกสมุน", "card": "สุ่มการ์ด", "item": "สุ่มไอเทม"}[_b_type]
    BP_REWARDS_TABLE.append({
        "lv": lv,
        "free_gold": 600 + lv * 40,
        "free_dia": 15 if lv % 2 == 1 else 0,
        "free_bonus": [_b_type] if lv % 2 == 0 else [],
        "pro_gold": 2500 + lv * 120,
        "pro_dia": 45,
        "pro_bonus": [_b_type],
        "prem_gold": 6000 + lv * 250,
        "prem_dia": 100,
        "prem_bonus": ["orb", "minion"] if lv % 5 == 0 else [_b_type],
                "prem_item": f"+ {_b_th} ORB/สมุน" if lv % 5 == 0 else f"+ {_b_th}",
    })

BP_QUESTS_DAILY = [
    {"id": "bpd_1", "title": "กำจัดศัตรูรายวัน 50 ตัว",     "stat": "kills",       "target": 50,   "exp": 120},
    {"id": "bpd_2", "title": "ผ่าน Wave รายวัน 5 เวฟ",      "stat": "waves",       "target": 5,    "exp": 150},
    {"id": "bpd_3", "title": "เคลียร์ด่านรายวัน 1 ด่าน",    "stat": "stage_clear", "target": 1,    "exp": 200},
    {"id": "bpd_4", "title": "สุ่มกาชารายวัน 1 ครั้ง",      "stat": "gacha",       "target": 1,    "exp": 120},
    {"id": "bpd_5", "title": "อัปเกรดรายวัน 2 ครั้ง",       "stat": "upgrade",     "target": 2,    "exp": 150},
]

BP_QUESTS_WEEKLY = [
    {"id": "bpw_1", "title": "กำจัดศัตรูรายสัปดาห์ 400 ตัว", "stat": "kills",       "target": 400,  "exp": 500},
    {"id": "bpw_2", "title": "ผ่าน Wave รายสัปดาห์ 30 เวฟ",  "stat": "waves",       "target": 30,   "exp": 600},
    {"id": "bpw_3", "title": "เคลียร์ด่านรายสัปดาห์ 8 ด่าน", "stat": "stage_clear", "target": 8,    "exp": 800},
    {"id": "bpw_4", "title": "สุ่มกาชารายสัปดาห์ 10 ครั้ง", "stat": "gacha",       "target": 10,   "exp": 600},
    {"id": "bpw_5", "title": "อัปเกรดรายสัปดาห์ 15 ครั้ง",  "stat": "upgrade",     "target": 15,   "exp": 700},
]

BP_QUESTS_MONTHLY = [
    {"id": "bpm_1", "title": "กำจัดศัตรูประจำเดือน 1,500 ตัว", "stat": "kills",       "target": 1500, "exp": 1500},
    {"id": "bpm_2", "title": "ผ่าน Wave ประจำเดือน 100 เวฟ",   "stat": "waves",       "target": 100,  "exp": 1800},
    {"id": "bpm_3", "title": "เคลียร์ด่านประจำเดือน 25 ด่าน",  "stat": "stage_clear", "target": 25,   "exp": 2200},
    {"id": "bpm_4", "title": "สุ่มกาชาประจำเดือน 30 ครั้ง",   "stat": "gacha",       "target": 30,   "exp": 1800},
    {"id": "bpm_5", "title": "อัปเกรดประจำเดือน 40 ครั้ง",    "stat": "upgrade",     "target": 40,   "exp": 2000},
    {"id": "bpm_6", "title": "ล่าบอสประจำเดือน 10 ตัว",        "stat": "boss_kills",  "target": 10,   "exp": 1600},
]

LOGIN_7_REWARDS = [

    {"day": 1, "free": "1,500 Gold + 30 เพชร + สุ่มไอเทม",      "vip": "+3,000 Gold + 80 เพชร + สุ่มลูกแก้ว",          "fg": 1500,  "fd": 30,  "f_bonus": ["item"],           "vg": 3000,  "vd": 80,  "v_bonus": ["orb"]},
    {"day": 2, "free": "2,500 Gold + 40 เพชร + สุ่มการ์ด",       "vip": "+5,000 Gold + 120 เพชร + สุ่มลูกสมุน",        "fg": 2500,  "fd": 40,  "f_bonus": ["card"],           "vg": 5000,  "vd": 120, "v_bonus": ["minion"]},
    {"day": 3, "free": "3,500 Gold + 50 เพชร + สุ่มลูกแก้ว",     "vip": "+8,000 Gold + 160 เพชร + สุ่มการ์ด/ไอเทม",    "fg": 3500,  "fd": 50,  "f_bonus": ["orb"],            "vg": 8000,  "vd": 160, "v_bonus": ["card", "item"]},
    {"day": 4, "free": "5,000 Gold + 60 เพชร + สุ่มลูกสมุน",     "vip": "+12,000 Gold + 200 เพชร + สุ่มลูกแก้ว",       "fg": 5000,  "fd": 60,  "f_bonus": ["minion"],         "vg": 12000, "vd": 200, "v_bonus": ["orb"]},
    {"day": 5, "free": "7,500 Gold + 80 เพชร + สุ่มไอเทม",      "vip": "+18,000 Gold + 280 เพชร + สุ่มลูกสมุน",       "fg": 7500,  "fd": 80,  "f_bonus": ["item"],           "vg": 18000, "vd": 280, "v_bonus": ["minion"]},
    {"day": 6, "free": "10,000 Gold + 100 เพชร + สุ่มลูกแก้ว",   "vip": "+25,000 Gold + 400 เพชร + สุ่มลูกแก้ว/การ์ด", "fg": 10000, "fd": 100, "f_bonus": ["orb"],            "vg": 25000, "vd": 400, "v_bonus": ["orb", "card"]},
    {"day": 7, "free": "20,000 Gold + 250 เพชร + สุ่มสมุน/แก้ว", "vip": "+50,000 Gold + 800 เพชร + สุ่มครบ 4 อย่าง!",    "fg": 20000, "fd": 250, "f_bonus": ["minion", "orb"],  "vg": 50000, "vd": 800, "v_bonus": ["orb", "minion", "card", "item"]},
]

GOLD_SHOP_PACKS = [
    {"id": "gp_1", "name": "ถุงทองขนาดเล็ก",     "gold": 5000,   "dia_cost": 50},
    {"id": "gp_2", "name": "หีบทองคำนักรบ",     "gold": 18000,  "dia_cost": 150},
    {"id": "gp_3", "name": "คลังสมบัติขุนพล",    "gold": 45000,  "dia_cost": 350},
    {"id": "gp_4", "name": "ภูเขาทองคำจักรพรรดิ", "gold": 120000, "dia_cost": 800},
]

DIAMOND_SHOP_PACKS = [
    {"id": "dm_1", "name": "กำมือเพชรแท้",       "dia": 100,  "thb": 29},
    {"id": "dm_2", "name": "ถุงเพชรประกายแสง",   "dia": 350,  "thb": 89},
    {"id": "dm_3", "name": "หีบเพชรมหาเวท",      "dia": 900,  "thb": 199},
    {"id": "dm_4", "name": "มงกุฎเพชรราชันย์",   "dia": 2500, "thb": 499},
]

REDEEM_CODES_DB = {
    "WELCOME2026": {"gold": 5000,  "diamond": 200, "bonus": ["orb", "minion"], "desc": "โค้ดต้อนรับผู้เล่นใหม่"},
    "ORBPOWER":    {"gold": 3000,  "diamond": 150, "bonus": ["orb", "orb"],    "desc": "โค้ดปลุกพลังลูกแก้ว"},
    "VIPFREE":     {"gold": 10000, "diamond": 300, "bonus": ["card", "item"],  "desc": "โค้ดของขวัญพิเศษ"},
}
# ==============================================================================
# ส่วนที่ 3/10: คลาส ShopSystem (__init__, แจกของสุ่ม 4 อย่าง และสุ่มรีเซ็ตทุกวัน)
# ==============================================================================

class ShopSystem:
    def __init__(self):
        self.active_tab = "DAILY_PACK"
        self.status_msg = ""
        self.status_timer = 0.0
        self.on_save_callback = None


        # Battle Pass (รีเซ็ตซีซันใหม่ทุกๆ 1 เดือน)
        self.bp_season_month = ""
        self.bp_sub_view = "REWARDS"  # "REWARDS" (รางวัล 1-100) หรือ "QUESTS" (ภารกิจเก็บ EXP)
        self.bp_quest_tab = "DAILY"  # "DAILY", "WEEKLY", "MONTHLY"
        self.bp_tier = "FREE"
        self.bp_exp = 0
        self.bp_page = 0
        self.bp_claimed_free = []
        self.bp_claimed_pro = []
        self.bp_claimed_prem = []
        self.bp_daily_date = ""
        self.bp_weekly_key = ""
        self.bp_daily_stats = {"kills": 0, "waves": 0, "stage_clear": 0, "gacha": 0, "upgrade": 0, "boss_kills": 0}
        self.bp_weekly_stats = {"kills": 0, "waves": 0, "stage_clear": 0, "gacha": 0, "upgrade": 0, "boss_kills": 0}
        self.bp_monthly_stats = {"kills": 0, "waves": 0, "stage_clear": 0, "gacha": 0, "upgrade": 0, "boss_kills": 0}
        self.bp_quest_claimed = []

        # Game Pass ทั้ง 7 รายการ & ความเร็วเกม
        self.game_pass_active = False
        self.pass_x2_gold = False
        self.pass_x2_diamond = False
        self.pass_x2_luck = False
        self.pass_x3_luck = False
        self.extra_card_passes = 0     # สูงสุด 2 (+1 ช่องการ์ดต่อครั้ง)
        self.extra_minion_passes = 0   # สูงสุด 2 (+1 ช่องลูกสมุนต่อครั้ง)
        self.game_speed = 1
        self.redeem_focused = False

        # แพ็คเติมรายวัน & แพ็คฟรีรายวัน (สุ่มใหม่ทุกวัน ซื้อ/รับได้ 1 ครั้งต่อวัน)
        self.daily_pack_date = ""
        self.daily_active_packs = []
        self.daily_packs_bought = []
        self.daily_free_gift = None
        self.daily_free_claimed = False

        # ช็อปสายฟรี (สุ่ม 4 จาก 16 รายการใหม่ทุกวัน)
        self.free_shop_date = ""
        self.free_shop_items = []
        self.free_shop_bought = []

        # ล็อกอิน 7 วัน
        self.login_day = 1
        self.last_login_date = ""
        self.login_claimed_days = []

        # โค้ดรางวัล & Event
        self.code_input = ""
        self.redeemed_codes = []
        self.event_claimed = False

        self.check_resets()

    def _grant_shop_bonus_items(self, bonus_list, menu, minions=None, orbs=None, cards=None, items=None):
        """แจกรางวัลสุ่ม 4 อย่าง (ลูกแก้ว ORB / ลูกสมุน / การ์ด / ไอเทม) โดยไม่หักเพชรเพิ่ม"""
        if not bonus_list:
            return []

        class _FreeShopProxy:
            def __init__(self, real_menu):
                self.diamonds = 999999
                self.gold = getattr(real_menu, "gold", 0)
                self._real = real_menu
            def __getattr__(self, name):
                return getattr(self._real, name)

        proxy = _FreeShopProxy(menu)
        got_names = []
        for b_type in bonus_list:
            if b_type == "orb" and orbs is not None:
                orb_obj, ref_g = orbs.roll_gacha_orb()
                if ref_g > 0:
                    menu.gold += ref_g
                    got_names.append(f"ลูกแก้วซ้ำ+{ref_g}G")
                else:
                    got_names.append(orb_obj.get_display_name())
            elif b_type == "minion" and minions is not None and hasattr(minions, "roll_gacha"):
                m_res = minions.roll_gacha(proxy)
                menu.gold = proxy.gold
                last_m = getattr(minions, "last_roll_minion", None) or {}
                m_name = m_res["name"] if isinstance(m_res, dict) else last_m.get("name", "ลูกสมุน")
                got_names.append(f"ลูกสมุน:{m_name}")
            elif b_type == "card" and cards is not None and hasattr(cards, "roll_gacha"):
                c_res = cards.roll_gacha(proxy)
                menu.gold = proxy.gold
                last_c = getattr(cards, "last_roll_card", None) or {}
                c_name = c_res["name"] if isinstance(c_res, dict) else last_c.get("name", "การ์ด")
                got_names.append(f"การ์ด:{c_name}")
            elif b_type == "item" and items is not None and hasattr(items, "roll_gacha"):
                i_res = items.roll_gacha(proxy)
                menu.gold = proxy.gold
                last_i = getattr(items, "last_roll_result", None)
                i_name = i_res[0]["name"] if isinstance(i_res, tuple) else (last_i[0]["name"] if last_i else "ไอเทม")
                got_names.append(f"ไอเทม:{i_name}")
        return got_names

    def _today_str(self):
        return datetime.now().strftime("%Y-%m-%d")

    def _month_str(self):
        return datetime.now().strftime("%Y-%m")

    def _week_str(self):
        y, w_num, _ = datetime.now().isocalendar()
        return f"{y}-W{w_num}"

    def check_resets(self):
        today = self._today_str()
        cur_month = self._month_str()
        cur_week = self._week_str()

        # รีเซ็ตซีซัน Battle Pass ใหม่ทุกๆ 1 เดือน
        if self.bp_season_month != cur_month:
            self.bp_season_month = cur_month
            self.bp_tier = "FREE"
            self.bp_exp = 0
            self.bp_page = 0
            self.bp_claimed_free = []
            self.bp_claimed_pro = []
            self.bp_claimed_prem = []
            self.bp_monthly_stats = {"kills": 0, "waves": 0, "stage_clear": 0, "gacha": 0, "upgrade": 0,
                                     "boss_kills": 0}
            self.bp_quest_claimed = [q for q in self.bp_quest_claimed if not q.startswith("bpm_")]

        # รีเซ็ตภารกิจ BP รายวัน
        if self.bp_daily_date != today:
            self.bp_daily_date = today
            self.bp_daily_stats = {"kills": 0, "waves": 0, "stage_clear": 0, "gacha": 0, "upgrade": 0, "boss_kills": 0}
            self.bp_quest_claimed = [q for q in self.bp_quest_claimed if not q.startswith("bpd_")]

        # รีเซ็ตภารกิจ BP รายสัปดาห์
        if self.bp_weekly_key != cur_week:
            self.bp_weekly_key = cur_week
            self.bp_weekly_stats = {"kills": 0, "waves": 0, "stage_clear": 0, "gacha": 0, "upgrade": 0, "boss_kills": 0}
            self.bp_quest_claimed = [q for q in self.bp_quest_claimed if not q.startswith("bpw_")]

        if self.daily_pack_date != today or not self.daily_active_packs or not self.daily_free_gift:
            self.daily_pack_date = today
            self.daily_packs_bought = []
            self.daily_free_claimed = False
            self.daily_active_packs = [
                random.choice(DAILY_REAL_PACKS_POOL[0:2]),
                random.choice(DAILY_REAL_PACKS_POOL[2:4]),
                random.choice(DAILY_REAL_PACKS_POOL[4:6]),
                random.choice(DAILY_REAL_PACKS_POOL[6:8]),
            ]
            self.daily_free_gift = random.choice(DAILY_FREE_GIFT_POOL)

        if self.free_shop_date != today or not self.free_shop_items:
            self.free_shop_date = today
            self.free_shop_bought = []
            self.free_shop_items = random.sample(FREE_SHOP_POOL, 4)

        if self.last_login_date != today:
            if self.last_login_date != "":
                self.login_day += 1
                if self.login_day > 7:
                    self.login_day = 1
                    self.login_claimed_days = []
            self.last_login_date = today

    def check_daily_resets(self):
        self.check_resets()

    def get_bp_level(self):
        return min(100, 1 + (self.bp_exp // 200))

    def record_pass_event(self, ev_type, amount=1):
        self.check_resets()
        amt = int(amount)
        for st_dict in (self.bp_daily_stats, self.bp_weekly_stats, self.bp_monthly_stats):
            if ev_type in st_dict:
                st_dict[ev_type] += amt

    def claim_bp_quest_exp(self, qid):
        """กดรับ EXP จากภารกิจ BP (รายวัน / รายสัปดาห์ / รายเดือน) เพื่ออัปเลเวล Pass"""
        self.check_resets()
        if qid in self.bp_quest_claimed:
            return False
        all_q = [
            (BP_QUESTS_DAILY, self.bp_daily_stats),
            (BP_QUESTS_WEEKLY, self.bp_weekly_stats),
            (BP_QUESTS_MONTHLY, self.bp_monthly_stats),
        ]
        for q_list, st_dict in all_q:
            for q in q_list:
                if q["id"] == qid and st_dict.get(q["stat"], 0) >= q["target"]:
                    old_lv = self.get_bp_level()
                    self.bp_quest_claimed.append(qid)
                    self.bp_exp += q["exp"]
                    new_lv = self.get_bp_level()
                    if new_lv > old_lv:
                        self._set_msg(f"รับ +{q['exp']} EXP! เลเวล Battle Pass อัปเป็น Lv.{new_lv}!")
                    else:
                        self._set_msg(f"รับ +{q['exp']} Battle Pass EXP สำเร็จ!")
                    return True
        return False

    # ==============================================================================
# ส่วนที่ 4/10: เมธอดรับรางวัล/ซื้อสินค้า (ซื้อ/รับได้ 1 ครั้ง/วัน และแจกของสุ่ม)
# ==============================================================================

    def _set_msg(self, msg):
        self.status_msg = msg
        self.status_timer = 4.0

    def buy_daily_real_pack(self, pack_id, menu, minions=None, orbs=None, cards=None, items=None):
        self.check_resets()
        if pack_id in self.daily_packs_bought:
            self._set_msg("ซื้อแพ็คนี้ครบโควตาวันนี้แล้ว (สุ่มใหม่วันพรุ่งนี้)!")
            return False
        for p in self.daily_active_packs:
            if p["id"] == pack_id:
                self.daily_packs_bought.append(pack_id)
                menu.gold += p["gold"]
                menu.diamonds = getattr(menu, "diamonds", 0) + p["diamond"]
                got = self._grant_shop_bonus_items(p.get("bonus"), menu, minions, orbs, cards, items)
                extra = f" | ได้รับ: {', '.join(got)}" if got else ""
                self._set_msg(f"ซื้อ {p['name']} สำเร็จ! +{p['gold']:,}G, +{p['diamond']} เพชร{extra}")
                return True
        return False

    def claim_daily_free_gift(self, menu, minions=None, orbs=None, cards=None, items=None):
        self.check_resets()
        if self.daily_free_claimed or not self.daily_free_gift:
            self._set_msg("รับของขวัญฟรีประจำวันนี้ไปแล้ว!")
            return False
        fg = self.daily_free_gift
        self.daily_free_claimed = True
        menu.gold += fg["gold"]
        menu.diamonds = getattr(menu, "diamonds", 0) + fg["diamond"]
        got = self._grant_shop_bonus_items(fg.get("bonus"), menu, minions, orbs, cards, items)
        extra = f" | ได้รับ: {', '.join(got)}" if got else ""
        self._set_msg(f"รับแพ็คฟรีสำเร็จ! +{fg['gold']:,}G, +{fg['diamond']} เพชร{extra}")
        return True

    def claim_bp_reward(self, lv, tier, menu, minions=None, orbs=None, cards=None, items=None):
        if lv > self.get_bp_level():
            self._set_msg("เลเวล Battle Pass ยังไม่ถึง!")
            return False
        if tier == "PRO" and self.bp_tier not in ("PRO", "PREM"):
            self._set_msg("ต้องปลดล็อก PRO Pass ก่อน!")
            return False
        if tier == "PREM" and self.bp_tier != "PREM":
            self._set_msg("ต้องปลดล็อก PREMIUM Pass ก่อน!")
            return False

        claimed_map = {"FREE": self.bp_claimed_free, "PRO": self.bp_claimed_pro, "PREM": self.bp_claimed_prem}
        c_list = claimed_map.get(tier)
        if c_list is None or lv in c_list:
            return False

        row = BP_REWARDS_TABLE[lv - 1]
        c_list.append(lv)
        g = row.get(f"{tier.lower()}_gold", 0)
        d = row.get(f"{tier.lower()}_dia", 0)
        menu.gold += g
        menu.diamonds = getattr(menu, "diamonds", 0) + d
        got = self._grant_shop_bonus_items(row.get(f"{tier.lower()}_bonus"), menu, minions, orbs, cards, items)
        extra = f" | {', '.join(got)}" if got else ""
        self._set_msg(f"รับรางวัล BP Lv.{lv} ({tier}): +{g:,}G, +{d} เพชร{extra}")
        return True

    def buy_free_shop_item(self, item_id, menu, minions=None, orbs=None, cards=None, items=None):
        self.check_resets()
        if item_id in self.free_shop_bought:
            self._set_msg("ซื้อสินค้านี้ครบโควตาวันนี้แล้ว!")
            return False
        for it in self.free_shop_items:
            if it["id"] == item_id:
                if it["currency"] == "GOLD":
                    if menu.gold < it["price"]:
                        self._set_msg("ทองไม่เพียงพอ!")
                        return False
                    menu.gold -= it["price"]
                else:
                    if getattr(menu, "diamonds", 0) < it["price"]:
                        self._set_msg("เพชรไม่เพียงพอ!")
                        return False
                    menu.diamonds -= it["price"]

                self.free_shop_bought.append(item_id)
                got = self._grant_shop_bonus_items(it.get("bonus"), menu, minions, orbs, cards, items)
                res_str = ", ".join(got) if got else it["name"]
                self._set_msg(f"เปิดกล่องสำเร็จ! ได้รับ: {res_str}")
                return True
        return False

    def claim_login_7(self, day_num, menu, minions=None, orbs=None, cards=None, items=None):
        self.check_resets()
        if day_num > self.login_day or day_num in self.login_claimed_days:
            return False
        row = LOGIN_7_REWARDS[day_num - 1]
        self.login_claimed_days.append(day_num)
        tot_g = row["fg"] + (row["vg"] if self.game_pass_active else 0)
        tot_d = row["fd"] + (row["vd"] if self.game_pass_active else 0)
        menu.gold += tot_g
        menu.diamonds = getattr(menu, "diamonds", 0) + tot_d

        bonus_list = list(row.get("f_bonus", []))
        if self.game_pass_active:
            bonus_list.extend(row.get("v_bonus", []))
        got = self._grant_shop_bonus_items(bonus_list, menu, minions, orbs, cards, items)
        extra = f" | ได้รับ: {', '.join(got)}" if got else ""
        self._set_msg(f"รับรางวัลล็อกอินวันที่ {day_num}: +{tot_g:,} Gold, +{tot_d} เพชร{extra}")
        return True
# ==============================================================================
# ส่วนที่ 5/10: ร้านค้าทอง/เพชร, โค้ดรางวัล และระบบ Save/Load (to_dict / from_dict)
# ==============================================================================

    def buy_gold_pack(self, pack_id, menu):
        for p in GOLD_SHOP_PACKS:
            if p["id"] == pack_id:
                if getattr(menu, "diamonds", 0) < p["dia_cost"]:
                    self._set_msg("เพชรไม่เพียงพอ!")
                    return False
                menu.diamonds -= p["dia_cost"]
                menu.gold += p["gold"]
                self._set_msg(f"แลก {p['name']} สำเร็จ! +{p['gold']:,} Gold")
                return True
        return False

    def buy_diamond_pack(self, pack_id, menu):
        for p in DIAMOND_SHOP_PACKS:
            if p["id"] == pack_id:
                menu.diamonds = getattr(menu, "diamonds", 0) + p["dia"]
                self._set_msg(f"เติม {p['name']} สำเร็จ! +{p['dia']:,} เพชร")
                return True
        return False

    def redeem_code(self, code_str, menu, minions=None, orbs=None, cards=None, items=None):
        c = code_str.strip().upper()
        if c in self.redeemed_codes:
            self._set_msg("โค้ดนี้ถูกใช้งานไปแล้ว!")
            return False
        if c in REDEEM_CODES_DB:
            info = REDEEM_CODES_DB[c]
            self.redeemed_codes.append(c)
            menu.gold += info["gold"]
            menu.diamonds = getattr(menu, "diamonds", 0) + info["diamond"]
            got = self._grant_shop_bonus_items(info.get("bonus"), menu, minions, orbs, cards, items)
            extra = f" | {', '.join(got)}" if got else ""
            self._set_msg(f"ใช้โค้ด {c} สำเร็จ! +{info['gold']:,}G, +{info['diamond']} เพชร{extra}")
            return True
        self._set_msg("ไม่พบรหัสโค้ดนี้!")
        return False

    def to_dict(self):
        return {
            "bp_season_month": self.bp_season_month,
            "bp_tier": self.bp_tier,
            "bp_exp": self.bp_exp,
            "bp_claimed_free": self.bp_claimed_free,
            "bp_claimed_pro": self.bp_claimed_pro,
            "bp_claimed_prem": self.bp_claimed_prem,
            "bp_daily_date": self.bp_daily_date,
            "bp_weekly_key": self.bp_weekly_key,
            "bp_daily_stats": self.bp_daily_stats,
            "bp_weekly_stats": self.bp_weekly_stats,
            "bp_monthly_stats": self.bp_monthly_stats,
            "bp_quest_claimed": self.bp_quest_claimed,
            "game_pass_active": self.game_pass_active,
            "pass_x2_gold": self.pass_x2_gold,
            "pass_x2_diamond": self.pass_x2_diamond,
            "pass_x2_luck": self.pass_x2_luck,
            "pass_x3_luck": self.pass_x3_luck,
            "extra_card_passes": self.extra_card_passes,
            "extra_minion_passes": self.extra_minion_passes,
            "game_speed": getattr(self, "game_speed", 1),
            "daily_pack_date": self.daily_pack_date,
            "daily_active_pack_ids": [p["id"] for p in self.daily_active_packs],
            "daily_packs_bought": self.daily_packs_bought,
            "daily_free_gift_id": self.daily_free_gift["id"] if self.daily_free_gift else "",
            "daily_free_claimed": self.daily_free_claimed,
            "free_shop_date": self.free_shop_date,
            "free_shop_item_ids": [it["id"] for it in self.free_shop_items],
            "free_shop_bought": self.free_shop_bought,
            "login_day": self.login_day,
            "last_login_date": self.last_login_date,
            "login_claimed_days": self.login_claimed_days,
            "redeemed_codes": self.redeemed_codes,
            "event_claimed": self.event_claimed,
        }

    def from_dict(self, d):
        if isinstance(d, dict):
            self.bp_season_month = d.get("bp_season_month", self._month_str())
            self.bp_tier = d.get("bp_tier", "FREE")
            self.bp_exp = int(d.get("bp_exp", 0))
            self.bp_claimed_free = list(d.get("bp_claimed_free", []))
            self.bp_claimed_pro = list(d.get("bp_claimed_pro", []))
            self.bp_claimed_prem = list(d.get("bp_claimed_prem", []))
            self.bp_daily_date = d.get("bp_daily_date", "")
            self.bp_weekly_key = d.get("bp_weekly_key", "")
            self.bp_daily_stats.update(d.get("bp_daily_stats", {}))
            self.bp_weekly_stats.update(d.get("bp_weekly_stats", {}))
            self.bp_monthly_stats.update(d.get("bp_monthly_stats", {}))
            self.bp_quest_claimed = list(d.get("bp_quest_claimed", []))

            self.game_pass_active = bool(d.get("game_pass_active", False))
            self.pass_x2_gold = bool(d.get("pass_x2_gold", False))
            self.pass_x2_diamond = bool(d.get("pass_x2_diamond", False))
            self.pass_x2_luck = bool(d.get("pass_x2_luck", False))
            self.pass_x3_luck = bool(d.get("pass_x3_luck", False))
            self.extra_card_passes = min(2, int(d.get("extra_card_passes", 0)))
            self.extra_minion_passes = min(2, int(d.get("extra_minion_passes", 0)))
            self.game_speed = int(d.get("game_speed", 1))

            self.daily_pack_date = d.get("daily_pack_date", "")
            self.daily_packs_bought = list(d.get("daily_packs_bought", []))
            self.daily_free_claimed = bool(d.get("daily_free_claimed", False))
            p_map = {p["id"]: p for p in DAILY_REAL_PACKS_POOL}
            self.daily_active_packs = [p_map[pid] for pid in d.get("daily_active_pack_ids", []) if pid in p_map]
            f_map = {f["id"]: f for f in DAILY_FREE_GIFT_POOL}
            self.daily_free_gift = f_map.get(d.get("daily_free_gift_id", ""))

            self.free_shop_date = d.get("free_shop_date", "")
            self.free_shop_bought = list(d.get("free_shop_bought", []))
            fs_map = {it["id"]: it for it in FREE_SHOP_POOL}
            self.free_shop_items = [fs_map[fid] for fid in d.get("free_shop_item_ids", []) if fid in fs_map]

            self.login_day = d.get("login_day", 1)
            self.last_login_date = d.get("last_login_date", "")
            self.login_claimed_days = list(d.get("login_claimed_days", []))
            self.redeemed_codes = list(d.get("redeemed_codes", []))
            self.event_claimed = bool(d.get("event_claimed", False))
        self.check_resets()
    # ==============================================================================
# ส่วนที่ 6/10: วาดหน้าต่าง UI ร้านค้า (แถบ 9 หมวด, Event และ แพ็คประจำวัน + ของฟรี)
# ==============================================================================

    def draw_shop_screen(self, surface, mouse_pos, menu):
        self.check_resets()
        w, h = surface.get_size()
        surface.fill((18, 20, 27))
        btns = []

        pygame.draw.rect(surface, (28, 30, 38), (0, 0, w, 60))
        pygame.draw.line(surface, (60, 70, 90), (0, 60), (w, 60), 2)
        vip_tag = " [VIP ACTIVE]" if self.game_pass_active else ""
        surface.blit(font_lg.render(f"ร้านค้า (SHOP){vip_tag}", True, YELLOW), (24, 14))
        res_txt = font_md.render(f"Gold: {menu.gold:,}  |  เพชร: {getattr(menu, 'diamonds', 0):,}", True, CYAN)
        surface.blit(res_txt, (w - res_txt.get_width() - 28, 18))

        tabs = [
            ("EVENT",      "1. Event",          (255, 110, 180)),
            ("DAILY_PACK", "2. แพ็คเติมรายวัน",  ORANGE),
            ("BP",         "3. Battle Pass",    PURPLE),
            ("VIP",        "4. Game Pass VIP",  GOLD_BRIGHT),
            ("FREE_SHOP",  "5. ช็อปสายฟรี",      GREEN),
            ("LOGIN_7",    "6. ล็อกอิน 7 วัน",    CYAN),
            ("GOLD_SHOP",  "7. ร้านค้าทอง",      YELLOW),
            ("DIA_SHOP",   "8. ร้านค้าเพชร",     (80, 190, 255)),
            ("CODE",       "9. กรอกโค้ดรางวัล",  (180, 140, 255)),
        ]
        nav_x, nav_w = 16, 185
        for idx, (tid, tlabel, tcol) in enumerate(tabs):
            trect = pygame.Rect(nav_x, 74 + idx * 54, nav_w, 46)
            is_act = (self.active_tab == tid)
            pygame.draw.rect(surface, (45, 52, 72) if is_act else (26, 30, 40), trect, border_radius=8)
            pygame.draw.rect(surface, tcol if is_act else (70, 80, 100), trect, 2 if is_act else 1, border_radius=8)
            surface.blit(font_sm.render(tlabel, True, WHITE if is_act else (180, 190, 210)), (trect.x + 12, trect.y + 14))
            btns.append(("SHOP_TAB", tid, trect))

        back_rect = pygame.Rect(nav_x, h - 62, nav_w, 46)
        pygame.draw.rect(surface, (150, 45, 45), back_rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, back_rect, 2, border_radius=10)
        bt = font_md.render("กลับหน้าหลัก", True, WHITE)
        surface.blit(bt, (back_rect.centerx - bt.get_width() // 2, back_rect.centery - bt.get_height() // 2))
        btns.append(("BACK_LOBBY", None, back_rect))

        cx, cy = nav_x + nav_w + 22, 74
        cw, ch = w - cx - 24, h - cy - 52

        if self.active_tab == "EVENT":
            surface.blit(font_lg.render("1. กิจกรรมพิเศษฉลองเปิดเซิร์ฟเวอร์", True, (255, 110, 180)), (cx, cy))
            ev_box = pygame.Rect(cx, cy + 50, cw, 220)
            pygame.draw.rect(surface, (30, 34, 48), ev_box, border_radius=14)
            pygame.draw.rect(surface, (255, 110, 180), ev_box, 2, border_radius=14)
            surface.blit(font_md.render("ของขวัญต้อนรับนักผจญภัย: รับฟรี 10,000 Gold + 500 เพชร!", True, GOLD_BRIGHT), (ev_box.x + 24, ev_box.y + 30))
            ev_btn = pygame.Rect(ev_box.x + 24, ev_box.y + 120, 260, 52)
            if not self.event_claimed:
                pygame.draw.rect(surface, (55, 195, 95), ev_btn, border_radius=10)
                surface.blit(font_md.render("กดรับของขวัญฟรี!", True, WHITE), (ev_btn.x + 55, ev_btn.y + 14))
                btns.append(("CLAIM_EVENT", None, ev_btn))
            else:
                pygame.draw.rect(surface, (55, 60, 72), ev_btn, border_radius=10)
                surface.blit(font_md.render("รับสิทธิ์เรียบร้อยแล้ว ✓", True, GRAY), (ev_btn.x + 45, ev_btn.y + 14))

        elif self.active_tab == "DAILY_PACK":
            surface.blit(font_lg.render("2. แพ็คประจำวัน (ซื้อ/รับได้ 1 ครั้ง/วัน — สุ่มเปลี่ยนใหม่ทุกวัน!)", True, ORANGE), (cx, cy))

            # แถบแพ็คฟรีประจำวันสำหรับสายฟรี (สุ่ม 1 จาก 12 แบบ รับแล้วหายไป รีเซ็ตพรุ่งนี้)
            free_bar = pygame.Rect(cx, cy + 40, cw, 62)
            if not self.daily_free_claimed and self.daily_free_gift:
                fg = self.daily_free_gift
                pygame.draw.rect(surface, (28, 46, 38), free_bar, border_radius=10)
                pygame.draw.rect(surface, (0, 235, 220), free_bar, 2, border_radius=10)
                surface.blit(font_md.render(fg["name"], True, (0, 245, 220)), (free_bar.x + 16, free_bar.y + 8))
                surface.blit(font_sm.render(f"รับฟรี: +{fg['gold']:,} Gold  |  +{fg['diamond']} เพชร  |  {fg['chest']}", True, WHITE), (free_bar.x + 16, free_bar.y + 36))
                f_btn = pygame.Rect(free_bar.right - 165, free_bar.y + 11, 150, 40)
                pygame.draw.rect(surface, (50, 195, 95), f_btn, border_radius=8)
                ft = font_md.render("รับฟรีวันนี้!", True, WHITE)
                surface.blit(ft, (f_btn.centerx - ft.get_width() // 2, f_btn.centery - ft.get_height() // 2))
                btns.append(("CLAIM_DAILY_FREE", None, f_btn))
            else:
                pygame.draw.rect(surface, (24, 28, 36), free_bar, border_radius=10)
                pygame.draw.rect(surface, (60, 68, 82), free_bar, 1, border_radius=10)
                done_t = font_sm.render("รับของขวัญฟรีประจำวันนี้เรียบร้อยแล้ว ✓ (พรุ่งนี้จะสุ่มกล่องฟรีชิ้นใหม่ให้!)", True, GRAY)
                surface.blit(done_t, (free_bar.centerx - done_t.get_width() // 2, free_bar.centery - done_t.get_height() // 2))

            pw = (cw - 24) // 2
            ph = (ch - 125) // 2
            for idx, p in enumerate(self.daily_active_packs):
                px = cx + (idx % 2) * (pw + 24)
                py = cy + 114 + (idx // 2) * (ph + 14)
                card_r = pygame.Rect(px, py, pw, ph)

                if p["id"] in self.daily_packs_bought:
                    pygame.draw.rect(surface, (22, 26, 34), card_r, border_radius=12)
                    pygame.draw.rect(surface, (55, 62, 76), card_r, 1, border_radius=12)
                    sold_t = font_md.render("ซื้อแพ็คนี้แล้ว ✓ (สุ่มแพ็คใหม่วันพรุ่งนี้)", True, GRAY)
                    surface.blit(sold_t, (card_r.centerx - sold_t.get_width() // 2, card_r.centery - sold_t.get_height() // 2))
                    continue

                pygame.draw.rect(surface, (26, 30, 42), card_r, border_radius=12)
                pygame.draw.rect(surface, p["col"], card_r, 2, border_radius=12)
                surface.blit(font_md.render(p["name"], True, p["col"]), (px + 18, py + 12))
                badge = pygame.Rect(card_r.right - 84, py + 10, 70, 24)
                pygame.draw.rect(surface, (220, 60, 70), badge, border_radius=6)
                surface.blit(font_sm.render("ลด 25%", True, WHITE), (badge.x + 12, badge.y + 3))

                surface.blit(font_sm.render(f"• รับทอง: +{p['gold']:,} Gold", True, YELLOW), (px + 20, py + 44))
                surface.blit(font_sm.render(f"• รับเพชร: +{p['diamond']:,} เพชร", True, CYAN), (px + 20, py + 68))
                surface.blit(font_sm.render(f"• แถมฟรี: {p['chest']}", True, (140, 255, 220)), (px + 20, py + 92))

                buy_r = pygame.Rect(px + 20, card_r.bottom - 48, pw - 40, 38)
                pygame.draw.rect(surface, (45, 175, 90), buy_r, border_radius=8)
                b_lbl = font_md.render(f"ซื้อเลย {p['sale_thb']} บาท (ปกติ {p['orig_thb']} บ.)", True, WHITE)
                surface.blit(b_lbl, (buy_r.centerx - b_lbl.get_width() // 2, buy_r.centery - b_lbl.get_height() // 2))
                btns.append(("BUY_DAILY_PACK", p["id"], buy_r))
# ==============================================================================
# ส่วนที่ 7/10: วาดแท็บ 3. Battle Pass และ 4. Game Pass VIP (7 แพ็กเกจ)
# ==============================================================================

        elif self.active_tab == "BP":

            cur_lv = self.get_bp_level()

            surface.blit(font_lg.render(f"3. Battle Pass ({self.bp_season_month})  |  Lv.{cur_lv} / 100", True, PURPLE),
                         (cx, cy))

            surface.blit(font_sm.render(
                f"EXP: {self.bp_exp % 200}/200 (รีเซ็ตซีซันใหม่ทุกวันที่ 1 ของเดือน | ทำภารกิจรับ EXP เพื่ออัปเลเวล!)",
                True, WHITE), (cx, cy + 34))

            # ปุ่มสลับหน้า: รางวัล Pass vs ภารกิจเก็บ EXP

            btn_rew_view = pygame.Rect(cx, cy + 58, 190, 36)

            btn_qst_view = pygame.Rect(cx + 200, cy + 58, 210, 36)

            pygame.draw.rect(surface, (110, 60, 175) if self.bp_sub_view == "REWARDS" else (38, 42, 56), btn_rew_view,
                             border_radius=8)

            pygame.draw.rect(surface, (50, 155, 95) if self.bp_sub_view == "QUESTS" else (38, 42, 56), btn_qst_view,
                             border_radius=8)

            surface.blit(font_sm.render("ตารางรางวัล Lv.1-100", True, WHITE), (btn_rew_view.x + 28, btn_rew_view.y + 9))

            surface.blit(font_sm.render("ภารกิจรับ EXP (รายวัน/สัปดาห์/เดือน)", True, WHITE),
                         (btn_qst_view.x + 12, btn_qst_view.y + 9))

            btns.append(("BP_VIEW", "REWARDS", btn_rew_view))

            btns.append(("BP_VIEW", "QUESTS", btn_qst_view))

            pro_btn = pygame.Rect(w - 390, cy + 4, 170, 42)

            pygame.draw.rect(surface, (55, 140, 225), pro_btn, border_radius=8)

            surface.blit(font_sm.render("PRO: 149 บาท" if self.bp_tier == "FREE" else "PRO ACTIVE (OK)", True, WHITE),
                         (pro_btn.x + 22, pro_btn.y + 12))

            if self.bp_tier == "FREE":
                btns.append(("BUY_BP_PRO", None, pro_btn))

            prem_btn = pygame.Rect(w - 205, cy + 4, 180, 42)

            pygame.draw.rect(surface, (220, 155, 35), prem_btn, border_radius=8)

            surface.blit(
                font_sm.render("PREMIUM: 299 บาท" if self.bp_tier != "PREM" else "PREM ACTIVE (OK)", True, BLACK),
                (prem_btn.x + 18, prem_btn.y + 12))

            if self.bp_tier != "PREM":
                btns.append(("BUY_BP_PREM", None, prem_btn))

            if self.bp_sub_view == "REWARDS":

                start_lv = self.bp_page * 5 + 1

                col_w = (cw - 106) // 3

                for i in range(5):

                    lv = start_lv + i

                    if lv > 100:
                        break

                    row = BP_REWARDS_TABLE[lv - 1]

                    ry = cy + 104 + i * 68

                    lv_box = pygame.Rect(cx, ry, 76, 60)

                    pygame.draw.rect(surface, (240, 195, 50) if lv <= cur_lv else (45, 50, 64), lv_box, border_radius=8)

                    surface.blit(font_md.render(f"Lv.{lv}", True, BLACK if lv <= cur_lv else WHITE),
                                 (lv_box.x + 16, lv_box.y + 18))

                    f_b = f"+{row['free_bonus'][0].upper()}" if row["free_bonus"] else ""

                    p_b = f"+{row['pro_bonus'][0].upper()}"

                    m_b = "+ORB/สมุน" if lv % 5 == 0 else p_b

                    tiers_info = [

                        ("FREE", f"FREE: {row['free_gold']}G+{row['free_dia']}เพชร {f_b}", self.bp_claimed_free, GREEN),

                        ("PRO", f"PRO: {row['pro_gold']}G+{row['pro_dia']}เพชร {p_b}", self.bp_claimed_pro, CYAN),

                        ("PREM", f"PREM: {row['prem_gold']}G+{row['prem_dia']}เพชร {m_b}", self.bp_claimed_prem,
                         GOLD_BRIGHT),

                    ]

                    for t_idx, (t_code, t_txt, c_list, t_col) in enumerate(tiers_info):

                        bx = cx + 86 + t_idx * (col_w + 10)

                        b_rect = pygame.Rect(bx, ry, col_w, 60)

                        is_cl = (lv in c_list)

                        pygame.draw.rect(surface, (24, 34, 30) if is_cl else (32, 36, 48), b_rect, border_radius=8)

                        pygame.draw.rect(surface, GRAY if is_cl else t_col, b_rect, 1, border_radius=8)

                        st_tag = " (รับแล้ว)" if is_cl else (" [กดรับ]" if lv <= cur_lv else "")

                        surface.blit(font_sm.render(t_txt + st_tag, True, GRAY if is_cl else t_col), (bx + 10, ry + 20))

                        if not is_cl and lv <= cur_lv:
                            btns.append(("CLAIM_BP", (lv, t_code), b_rect))

                prev_bp = pygame.Rect(cx, h - 102, 150, 36)

                next_bp = pygame.Rect(cx + 165, h - 102, 150, 36)

                pygame.draw.rect(surface, (55, 62, 78), prev_bp, border_radius=8)

                pygame.draw.rect(surface, (55, 62, 78), next_bp, border_radius=8)

                surface.blit(font_sm.render("< เลเวลก่อนหน้า", True, WHITE), (prev_bp.x + 22, prev_bp.y + 9))

                surface.blit(font_sm.render("เลเวลถัดไป >", True, WHITE), (next_bp.x + 30, next_bp.y + 9))

                btns.append(("BP_PREV", None, prev_bp))

                btns.append(("BP_NEXT", None, next_bp))

            else:

                # หน้าจอภารกิจเก็บ EXP (รายวัน / รายสัปดาห์ / รายเดือน)

                q_tabs = [("DAILY", "ภารกิจรายวัน", GREEN), ("WEEKLY", "ภารกิจรายสัปดาห์", CYAN),
                          ("MONTHLY", "ภารกิจรายเดือน", ORANGE)]

                for qt_i, (qt_id, qt_lbl, qt_col) in enumerate(q_tabs):
                    qtr = pygame.Rect(cx + qt_i * 190, cy + 104, 180, 34)

                    is_qact = (self.bp_quest_tab == qt_id)

                    pygame.draw.rect(surface, (48, 56, 76) if is_qact else (28, 32, 42), qtr, border_radius=8)

                    pygame.draw.rect(surface, qt_col if is_qact else GRAY, qtr, 2 if is_qact else 1, border_radius=8)

                    surface.blit(font_sm.render(qt_lbl, True, WHITE if is_qact else GRAY), (qtr.x + 34, qtr.y + 8))

                    btns.append(("BP_QTAB", qt_id, qtr))

                q_pool, q_stats = (

                    (BP_QUESTS_DAILY, self.bp_daily_stats) if self.bp_quest_tab == "DAILY"

                    else ((BP_QUESTS_WEEKLY, self.bp_weekly_stats) if self.bp_quest_tab == "WEEKLY" else (
                        BP_QUESTS_MONTHLY, self.bp_monthly_stats))

                )

                for qi, q in enumerate(q_pool):

                    qy = cy + 148 + qi * 56

                    qr = pygame.Rect(cx, qy, cw, 48)

                    is_qcl = (q["id"] in self.bp_quest_claimed)

                    cur_v = min(q["target"], q_stats.get(q["stat"], 0))

                    is_qdone = (cur_v >= q["target"])

                    pygame.draw.rect(surface, (24, 34, 30) if is_qcl else (30, 34, 46), qr, border_radius=8)

                    pygame.draw.rect(surface, GRAY if is_qcl else (GREEN if is_qdone else (70, 80, 100)), qr, 1,
                                     border_radius=8)

                    surface.blit(
                        font_md.render(f"{q['title']}  ({cur_v}/{q['target']})", True, GRAY if is_qcl else WHITE),
                        (qr.x + 16, qy + 13))

                    surface.blit(font_md.render(f"+{q['exp']} EXP", True, GOLD_BRIGHT if not is_qcl else GRAY),
                                 (qr.right - 260, qy + 13))

                    qb = pygame.Rect(qr.right - 135, qy + 7, 122, 34)

                    if is_qcl:

                        pygame.draw.rect(surface, (50, 55, 68), qb, border_radius=6)

                        surface.blit(font_sm.render("รับ EXP แล้ว", True, GRAY), (qb.x + 26, qb.y + 8))

                    elif is_qdone:

                        pygame.draw.rect(surface, (55, 195, 95), qb, border_radius=6)

                        surface.blit(font_sm.render("รับ EXP!", True, WHITE), (qb.x + 34, qb.y + 8))

                        btns.append(("CLAIM_BP_EXP", q["id"], qb))

                    else:

                        pygame.draw.rect(surface, (42, 46, 58), qb, border_radius=6)

                        surface.blit(font_sm.render("กำลังทำ", True, GRAY), (qb.x + 36, qb.y + 8))


        elif self.active_tab == "VIP":
            surface.blit(font_lg.render("4. Game Pass & สิทธิพิเศษถาวร (7 แพ็กเกจ)", True, GOLD_BRIGHT), (cx, cy))
            gp_items = [
                ("BUY_VIP",         "VIP Pass ถาวร",              "ปลดล็อกโบนัส VIP ล็อกอิน 7 วัน + ความเร็วเกม x3",       "199 บาท", self.game_pass_active,        GOLD_BRIGHT),
                ("BUY_X2_GOLD",     "คูณ 2 Gold (2x Gold)",       "รับทอง (Gold) จากทุกช่องทางเพิ่มขึ้น 2 เท่าถาวร",       "99 บาท",  self.pass_x2_gold,           YELLOW),
                ("BUY_X2_DIAMOND",  "คูณ 2 เพชร (2x Diamonds)",   "รับเพชร (Diamonds) จากทุกช่องทางเพิ่มขึ้น 2 เท่า",     "149 บาท", self.pass_x2_diamond,        CYAN),
                ("BUY_X2_LUCK",     "คูณ 2 โชค (2x Luck)",        "เพิ่มค่าโชคและอัตราดรอปของหายาก x2 ถาวร",             "129 บาท", self.pass_x2_luck,           GREEN),
                ("BUY_X3_LUCK",     "คูณ 3 โชค (3x Luck)",        "เพิ่มค่าโชคและอัตราดรอปของหายาก x3 (ซ้อนกับ x2 ได้)",   "249 บาท", self.pass_x3_luck,           PURPLE),
                ("BUY_CARD_SLOT",   f"+1 ช่องใส่การ์ด ({self.extra_card_passes}/2)",   "เพิ่มช่องสวมใส่การ์ดพลัง +1 ช่อง (ซื้อได้สูงสุด 2 ครั้ง)",   "149 บาท", self.extra_card_passes >= 2,   (110, 185, 255)),
                ("BUY_MINION_SLOT", f"+1 ช่องลูกสมุน ({self.extra_minion_passes}/2)", "เพิ่มช่องพาลูกสมุนลงสนาม +1 ช่อง (ซื้อได้สูงสุด 2 ครั้ง)", "149 บาท", self.extra_minion_passes >= 2, ORANGE),
            ]
            pw = (cw - 18) // 2
            ph = 96
            for idx, (act_id, title, desc, price_txt, is_maxed, col) in enumerate(gp_items):
                px = cx + (idx % 2) * (pw + 18)
                py = cy + 44 + (idx // 2) * (ph + 10)
                box = pygame.Rect(px, py, pw, ph)
                pygame.draw.rect(surface, (26, 32, 42) if is_maxed else (30, 34, 48), box, border_radius=10)
                pygame.draw.rect(surface, GRAY if is_maxed else col, box, 2, border_radius=10)

                surface.blit(font_md.render(title, True, GRAY if is_maxed else col), (px + 14, py + 12))
                surface.blit(font_sm.render(desc, True, (185, 195, 215)), (px + 14, py + 44))

                b_btn = pygame.Rect(box.right - 135, py + 24, 122, 46)
                if is_maxed:
                    pygame.draw.rect(surface, (55, 62, 75), b_btn, border_radius=8)
                    bt = font_sm.render("เปิดใช้งานแล้ว ✓", True, GRAY)
                else:
                    pygame.draw.rect(surface, (50, 175, 95), b_btn, border_radius=8)
                    bt = font_md.render(price_txt, True, WHITE)
                    btns.append((act_id, None, b_btn))
                surface.blit(bt, (b_btn.centerx - bt.get_width() // 2, b_btn.centery - bt.get_height() // 2))
# ==============================================================================
# ส่วนที่ 8/10: วาดแท็บ 5. ช็อปสายฟรี (สุ่ม 4/16), 6. ล็อกอิน 7 วัน, 7-9 ร้านค้า & โค้ด
# ==============================================================================

        elif self.active_tab == "FREE_SHOP":
            surface.blit(font_lg.render("5. ช็อปสายฟรี (สุ่ม 4 จาก 16 รายการ ลด 30% ด้วย Gold / เพชร)", True, GREEN), (cx, cy))
            pw = (cw - 24) // 2
            ph = (ch - 65) // 2
            for idx, it in enumerate(self.free_shop_items):
                px = cx + (idx % 2) * (pw + 24)
                py = cy + 48 + (idx // 2) * (ph + 18)
                card_r = pygame.Rect(px, py, pw, ph)
                is_bought = (it["id"] in self.free_shop_bought)
                pygame.draw.rect(surface, (24, 30, 38) if is_bought else (28, 34, 48), card_r, border_radius=12)
                pygame.draw.rect(surface, GRAY if is_bought else it["col"], card_r, 2, border_radius=12)

                surface.blit(font_md.render(it["name"], True, GRAY if is_bought else it["col"]), (px + 18, py + 16))
                cur_th = "Gold" if it["currency"] == "GOLD" else "เพชร"
                surface.blit(font_sm.render(f"ราคาปกติ: {it['orig_price']:,} {cur_th}  ->  ลดเหลือ {it['price']:,} {cur_th}", True, WHITE if not is_bought else GRAY), (px + 18, py + 54))
                surface.blit(font_sm.render("โควตา: ซื้อได้ 1 ครั้งต่อวัน (สุ่มเปลี่ยนรายการใหม่พรุ่งนี้)", True, (170, 185, 210)), (px + 18, py + 82))

                buy_r = pygame.Rect(px + 18, card_r.bottom - 54, pw - 36, 40)
                if is_bought:
                    pygame.draw.rect(surface, (55, 60, 72), buy_r, border_radius=8)
                    b_lbl = font_md.render("ซื้อครบโควตาวันนี้แล้ว ✓", True, GRAY)
                else:
                    pygame.draw.rect(surface, (50, 180, 95) if it["currency"] == "GOLD" else (55, 135, 220), buy_r, border_radius=8)
                    b_lbl = font_md.render(f"ซื้อเลย ({it['price']:,} {cur_th})", True, WHITE)
                    btns.append(("BUY_FREE_SHOP", it["id"], buy_r))
                surface.blit(b_lbl, (buy_r.centerx - b_lbl.get_width() // 2, buy_r.centery - b_lbl.get_height() // 2))

        elif self.active_tab == "LOGIN_7":
            surface.blit(font_lg.render(f"6. ล็อกอินรายวัน 7 วัน (วันที่ {self.login_day}/7 — วันที่ 8 รีเซ็ตใหม่)", True, CYAN), (cx, cy))
            for idx, row in enumerate(LOGIN_7_REWARDS):
                d_num = row["day"]
                ry = cy + 44 + idx * 62
                r_box = pygame.Rect(cx, ry, cw, 54)
                is_cl = (d_num in self.login_claimed_days)
                can_cl = (d_num <= self.login_day and not is_cl)
                pygame.draw.rect(surface, (34, 48, 42) if can_cl else (26, 30, 40), r_box, border_radius=10)
                pygame.draw.rect(surface, YELLOW if can_cl else (65, 75, 95), r_box, 2 if can_cl else 1, border_radius=10)

                surface.blit(font_md.render(f"วันที่ {d_num}", True, GOLD_BRIGHT), (cx + 16, ry + 15))
                surface.blit(font_sm.render(f"ปกติ: {row['free']}", True, WHITE), (cx + 105, ry + 7))
                vip_st = "(ปลดล็อกแล้ว!)" if self.game_pass_active else "(ต้องมี VIP)"
                surface.blit(font_sm.render(f"โบนัส VIP: {row['vip']} {vip_st}", True, GOLD_BRIGHT if self.game_pass_active else GRAY), (cx + 105, ry + 30))

                c_btn = pygame.Rect(r_box.right - 145, ry + 9, 130, 36)
                if is_cl:
                    pygame.draw.rect(surface, (50, 55, 68), c_btn, border_radius=8)
                    cl_t = font_sm.render("รับแล้ว ✓", True, GRAY)
                elif can_cl:
                    pygame.draw.rect(surface, (55, 195, 95), c_btn, border_radius=8)
                    cl_t = font_sm.render("กดรับรางวัล!", True, WHITE)
                    btns.append(("CLAIM_LOGIN_7", d_num, c_btn))
                else:
                    pygame.draw.rect(surface, (42, 46, 58), c_btn, border_radius=8)
                    cl_t = font_sm.render(f"รอวันที่ {d_num}", True, GRAY)
                surface.blit(cl_t, (c_btn.centerx - cl_t.get_width() // 2, c_btn.centery - cl_t.get_height() // 2))

        elif self.active_tab == "GOLD_SHOP":
            surface.blit(font_lg.render("7. ร้านค้าแลกเปลี่ยนทองคำ (ใช้เพชรแลก Gold)", True, YELLOW), (cx, cy))
            for idx, p in enumerate(GOLD_SHOP_PACKS):
                ry = cy + 54 + idx * 86
                g_box = pygame.Rect(cx, ry, cw, 74)
                pygame.draw.rect(surface, (28, 32, 44), g_box, border_radius=10)
                pygame.draw.rect(surface, YELLOW, g_box, 1, border_radius=10)
                surface.blit(font_md.render(f"{p['name']}  (+{p['gold']:,} Gold)", True, GOLD_BRIGHT), (cx + 20, ry + 24))
                b_r = pygame.Rect(g_box.right - 180, ry + 16, 160, 42)
                pygame.draw.rect(surface, (55, 145, 225), b_r, border_radius=8)
                surface.blit(font_md.render(f"{p['dia_cost']} เพชร", True, WHITE), (b_r.x + 42, b_r.y + 10))
                btns.append(("BUY_GOLD", p["id"], b_r))

        elif self.active_tab == "DIA_SHOP":
            surface.blit(font_lg.render("8. ร้านค้าเติมเพชร (Diamonds Shop)", True, (80, 190, 255)), (cx, cy))
            for idx, p in enumerate(DIAMOND_SHOP_PACKS):
                ry = cy + 54 + idx * 86
                d_box = pygame.Rect(cx, ry, cw, 74)
                pygame.draw.rect(surface, (28, 34, 48), d_box, border_radius=10)
                pygame.draw.rect(surface, CYAN, d_box, 1, border_radius=10)
                surface.blit(font_md.render(f"{p['name']}  (+{p['dia']:,} เพชร)", True, CYAN), (cx + 20, ry + 24))
                b_r = pygame.Rect(d_box.right - 180, ry + 16, 160, 42)
                pygame.draw.rect(surface, (50, 185, 95), b_r, border_radius=8)
                surface.blit(font_md.render(f"{p['thb']} บาท", True, WHITE), (b_r.x + 48, b_r.y + 10))
                btns.append(("BUY_DIA", p["id"], b_r))

        elif self.active_tab == "CODE":
            surface.blit(font_lg.render("9. กรอกโค้ดรับของรางวัลพิเศษ (Redeem Code)", True, (180, 140, 255)), (cx, cy))
            in_box = pygame.Rect(cx, cy + 60, 420, 50)
            pygame.draw.rect(surface, (30, 34, 46), in_box, border_radius=8)
            pygame.draw.rect(surface, CYAN, in_box, 2, border_radius=8)
            # แก้บรรทัดด้านล่างนี้จาก font_md เป็น font_sm ครับ
            surface.blit(font_sm.render(self.code_input or "พิมพ์โค้ดที่นี่ (เช่น WELCOME2026, ORBPOWER)", True,
                                        WHITE if self.code_input else GRAY), (in_box.x + 14, in_box.y + 16))
            sub_r = pygame.Rect(in_box.right + 16, cy + 60, 160, 50)
            pygame.draw.rect(surface, (55, 185, 95), sub_r, border_radius=8)
            surface.blit(font_md.render("ยืนยันโค้ด", True, WHITE), (sub_r.x + 38, sub_r.y + 13))
            btns.append(("REDEEM_CODE", None, sub_r))

        if self.status_msg:
            surface.blit(font_md.render(self.status_msg, True, GOLD_BRIGHT), (cx, h - 38))

        return btns
# ==============================================================================
# ส่วนที่ 9/10: ตัวจัดการปุ่มกด (handle_action) และการพิมพ์โค้ด (handle_text_event)
# ==============================================================================

    def handle_text_event(self, event):
        if self.active_tab != "CODE" or event.type != pygame.KEYDOWN:
            return False
        if event.key == pygame.K_ESCAPE:
            return False
        if event.key == pygame.K_BACKSPACE:
            self.code_input = self.code_input[:-1]
            return True
        elif len(self.code_input) < 20 and event.unicode.isalnum():
            self.code_input += event.unicode.upper()
            return True
        return False

    def handle_action(self, act, val, menu, cards=None, items=None, minions=None, treasure_menu=None, orbs=None):
        # แยกรายการที่ต้องจ่ายเงินจริง ส่งไปที่ Google Play Billing
        real_money_map = {
            "BUY_DAILY_PACK": val,
            "BUY_BP_PRO": "bp_pro_149",
            "BUY_BP_PREM": "bp_prem_299",
            "BUY_VIP": "vip_pass_199",
            "BUY_X2_GOLD": "pass_x2_gold_99",
            "BUY_X2_DIAMOND": "pass_x2_dia_149",
            "BUY_X2_LUCK": "pass_x2_luck_129",
            "BUY_X3_LUCK": "pass_x3_luck_249",
            "BUY_CARD_SLOT": "slot_card_149",
            "BUY_MINION_SLOT": "slot_minion_149",
            "BUY_DIA": val,
        }
        if act in real_money_map:
            product_id = real_money_map[act]
            self.start_google_play_purchase(product_id, menu, cards, items, minions, orbs)
            return

        if act == "SHOP_TAB":
            self.active_tab = val
        elif act == "CLAIM_EVENT":
            if not self.event_claimed:
                self.event_claimed = True
                menu.gold += 10000
                menu.diamonds = getattr(menu, "diamonds", 0) + 500
                self._set_msg("รับของขวัญ Event สำเร็จ! +10,000 Gold, +500 เพชร")
        elif act == "CLAIM_DAILY_FREE":
            self.claim_daily_free_gift(menu, minions, orbs, cards, items)
        elif act == "CLAIM_BP":
            self.claim_bp_reward(val[0], val[1], menu, minions, orbs, cards, items)
        elif act == "BP_PREV":
            self.bp_page = max(0, self.bp_page - 1)
        elif act == "BP_NEXT":
            self.bp_page = min(19, self.bp_page + 1)
        elif act == "BUY_FREE_SHOP":
            self.buy_free_shop_item(val, menu, minions, orbs, cards, items)
        elif act == "CLAIM_LOGIN_7":
            self.claim_login_7(val, menu, minions, orbs, cards, items)
        elif act == "BUY_GOLD":
            self.buy_gold_pack(val, menu)
        elif act == "REDEEM_CODE":
            self.redeem_code(self.code_input, menu, minions, orbs, cards, items)
        elif act == "BP_VIEW":
            self.bp_sub_view = val
        elif act == "BP_QTAB":
            self.bp_quest_tab = val
        elif act == "CLAIM_BP_EXP":
            self.claim_bp_quest_exp(val)

    def start_google_play_purchase(self, product_id, menu, cards, items, minions, orbs):
        """เชื่อมต่อตัวกลาง Google Play Billing (ถ้าเทสบน PC จะจำลองการซื้อให้ทันที)"""
        import os
        if not (os.environ.get("ANDROID_ARGUMENT") or os.environ.get("P4A_BOOTSTRAP")):
            self._set_msg(f"[PC Test] จำลองซื้อสำเร็จ: {product_id}")
            self.on_google_play_purchase_success(product_id, menu, cards, items, minions, orbs)
            return

        try:
            from billing_bridge import launch_billing_flow
            self._set_msg("กำลังเปิดหน้าต่างชำระเงิน Google Play...")
            launch_billing_flow(product_id, lambda pid: self.on_google_play_purchase_success(pid, menu, cards, items, minions, orbs))
        except Exception as e:
            self._set_msg(f"เชื่อมต่อ Google Play ไม่สำเร็จ: {e}")

    def on_google_play_purchase_success(self, product_id, menu, cards, items, minions, orbs):
        """แจกไอเทมเมื่อ Google Play ยืนยันการจ่ายเงินสำเร็จแล้วเท่านั้น"""
        if product_id.startswith("dp_"):
            self.buy_daily_real_pack(product_id, menu, minions, orbs, cards, items)
        elif product_id.startswith("dm_"):
            self.buy_diamond_pack(product_id, menu)
        elif product_id == "bp_pro_149":
            self.bp_tier = "PRO"
            self._set_msg("ปลดล็อก Battle Pass PRO สำเร็จ!")
        elif product_id == "bp_prem_299":
            self.bp_tier = "PREM"
            self._set_msg("ปลดล็อก Battle Pass PREMIUM สำเร็จ!")
        elif product_id == "vip_pass_199":
            self.game_pass_active = True
            self._set_msg("เปิดใช้งาน Game Pass VIP ถาวรแล้ว!")
        elif product_id == "pass_x2_gold_99":
            self.pass_x2_gold = True
            self._set_msg("เปิดใช้งาน คูณ 2 Gold ถาวรแล้ว!")
        elif product_id == "pass_x2_dia_149":
            self.pass_x2_diamond = True
            self._set_msg("เปิดใช้งาน คูณ 2 เพชร ถาวรแล้ว!")
        elif product_id == "pass_x2_luck_129":
            self.pass_x2_luck = True
            self._set_msg("เปิดใช้งาน คูณ 2 โชค ถาวรแล้ว!")
        elif product_id == "pass_x3_luck_249":
            self.pass_x3_luck = True
            self._set_msg("เปิดใช้งาน คูณ 3 โชค ถาวรแล้ว!")
        elif product_id == "slot_card_149" and self.extra_card_passes < 2:
            self.extra_card_passes += 1
            self._set_msg(f"ปลดล็อก +1 ช่องใส่การ์ดสำเร็จ! ({self.extra_card_passes}/2)")
        elif product_id == "slot_minion_149" and self.extra_minion_passes < 2:
            self.extra_minion_passes += 1
            self._set_msg(f"ปลดล็อก +1 ช่องใส่ลูกสมุนสำเร็จ! ({self.extra_minion_passes}/2)")

        if callable(self.on_save_callback):
            self.on_save_callback()
# ==============================================================================
# ส่วนที่ 10/10: เมธอดโบนัสและตัวคูณทั้งหมดของ Game Pass (รองรับ main.py ครบทุกจุด)
# ==============================================================================

    def is_vip(self):
        return bool(self.game_pass_active)

    def get_max_game_speed(self):
        return 3 if self.game_pass_active else 2

    def cycle_game_speed(self):
        max_spd = self.get_max_game_speed()
        cur = getattr(self, "game_speed", 1)
        self.game_speed = 1 if cur >= max_spd else cur + 1
        return self.game_speed

    def get_extra_card_slots(self):
        return min(2, self.extra_card_passes)

    def get_extra_minion_slots(self):
        return min(2, self.extra_minion_passes)

    def get_extra_item_slots(self):
        return 1 if self.game_pass_active else 0

    def get_gold_multiplier(self):
        mult = 2.0 if self.pass_x2_gold else 1.0
        if self.game_pass_active:
            mult *= 1.5
        return mult

    def get_diamond_multiplier(self):
        return 2.0 if self.pass_x2_diamond else 1.0

    def get_luck_multiplier(self):
        mult = 1.0
        if self.pass_x2_luck:
            mult *= 2.0
        if self.pass_x3_luck:
            mult *= 3.0
        return mult

    def get_exp_multiplier(self):
        return 1.5 if self.game_pass_active else 1.0

    def get_drop_rate_multiplier(self):
        mult = self.get_luck_multiplier()
        if self.game_pass_active:
            mult *= 1.25
        return mult

    def get_vip_atk_bonus(self):
        return 0.15 if self.game_pass_active else 0.0

    def get_vip_hp_bonus(self):
        return 0.15 if self.game_pass_active else 0.0

    def get_gold_mult(self):
        return self.get_gold_multiplier()

    def get_diamond_mult(self):
        return self.get_diamond_multiplier()

    def get_luck_mult(self):
        return self.get_luck_multiplier()

    def get_exp_mult(self):
        return self.get_exp_multiplier()

    def get_drop_mult(self):
        return self.get_drop_rate_multiplier()
