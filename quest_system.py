# ==============================================================================
# ไฟล์: quest_system.py (ฉบับแบ่ง 5 ส่วน)
# ส่วนที่ 1/5: Import, ชื่อรางวัลพิเศษ 4 อย่าง และภารกิจหลัก 30 บท (MAIN_QUESTS_DB)
# ==============================================================================
import pygame
import random
from datetime import datetime
from settings import *

GOLD_BRIGHT = (255, 225, 105)

REWARD_TAG_NAMES = {
    "minion": "สุ่มลูกสมุน x1",
    "orb": "สุ่มลูกแก้ว x1",
    "card": "สุ่มการ์ด x1",
    "item": "สุ่มไอเทม x1",
}

# 1. ภารกิจหลัก (30 ภารกิจตามความก้าวหน้าของไอดี)
MAIN_QUESTS_DB = [
    {"id": "mq_stage1", "title": "บทที่ 1: ก้าวแรกสู่สมรภูมิ", "desc": "ผ่านด่านที่ 1 ให้สำเร็จ",
     "stat": "max_stage_cleared", "target": 1, "gold": 200, "diamond": 20, "bonus": "card"},
    {"id": "mq_kill50", "title": "บทที่ 2: ผู้เริ่มต้นล่า", "desc": "กำจัดศัตรูสะสมครบ 50 ตัว", "stat": "total_kills",
     "target": 50, "gold": 200, "diamond": 15, "bonus": "item"},
    {"id": "mq_up1", "title": "บทที่ 3: เสริมความแข็งแกร่ง", "desc": "อัปเกรดสเตตัส/การ์ด/ไอเทม 1 ครั้ง",
     "stat": "total_upgrades", "target": 1, "gold": 250, "diamond": 20, "bonus": "orb"},
    {"id": "mq_gacha1", "title": "บทที่ 4: เปิดผนึกโชคชะตา", "desc": "สุ่มกาชาสะสมครบ 1 ครั้ง", "stat": "total_gacha",
     "target": 1, "gold": 250, "diamond": 20, "bonus": "minion"},
    {"id": "mq_stage3", "title": "บทที่ 5: ทะลวงป่าหมอกทมิฬ", "desc": "ผ่านด่านที่ 3 ให้สำเร็จ",
     "stat": "max_stage_cleared", "target": 3, "gold": 350, "diamond": 25},
    {"id": "mq_kill200", "title": "บทที่ 6: นักล่าแห่งแนวหน้า", "desc": "กำจัดศัตรูสะสมครบ 200 ตัว",
     "stat": "total_kills", "target": 200, "gold": 400, "diamond": 25, "bonus": "card"},
    {"id": "mq_gacha5", "title": "บทที่ 7: ผู้แสวงหาสมบัติ", "desc": "สุ่มกาชาสะสมครบ 5 ครั้ง", "stat": "total_gacha",
     "target": 5, "gold": 450, "diamond": 30, "bonus": "orb"},
    {"id": "mq_up5", "title": "บทที่ 8: ช่างตีเหล็กฝึกหัด", "desc": "อัปเกรดสะสมครบ 5 ครั้ง", "stat": "total_upgrades",
     "target": 5, "gold": 450, "diamond": 30, "bonus": "item"},
    {"id": "mq_stage6", "title": "บทที่ 9: ผู้พิชิตหุบเขาคลั่ง", "desc": "ผ่านด่านที่ 6 ให้สำเร็จ",
     "stat": "max_stage_cleared", "target": 6, "gold": 550, "diamond": 40, "bonus": "minion"},
    {"id": "mq_kill500", "title": "บทที่ 10: คมดาบไร้ปราณี", "desc": "กำจัดศัตรูสะสมครบ 500 ตัว", "stat": "total_kills",
     "target": 500, "gold": 650, "diamond": 45},
    {"id": "mq_stage10", "title": "บทที่ 11: ฝ่าด่านป้อมปราการเหล็ก", "desc": "ผ่านด่านที่ 10 ให้สำเร็จ",
     "stat": "max_stage_cleared", "target": 10, "gold": 800, "diamond": 55, "bonus": "orb"},
    {"id": "mq_up15", "title": "บทที่ 12: ปรมาจารย์แห่งการพัฒนา", "desc": "อัปเกรดสะสมครบ 15 ครั้ง",
     "stat": "total_upgrades", "target": 15, "gold": 850, "diamond": 60, "bonus": "card"},
    {"id": "mq_stage15", "title": "บทที่ 13: ผู้โค่นล้มจักรกลสังหาร", "desc": "ผ่านด่านที่ 15 ให้สำเร็จ",
     "stat": "max_stage_cleared", "target": 15, "gold": 1000, "diamond": 75, "bonus": "minion"},
    {"id": "mq_gacha15", "title": "บทที่ 14: นักสะสมระดับสูง", "desc": "สุ่มกาชาสะสมครบ 15 ครั้ง",
     "stat": "total_gacha", "target": 15, "gold": 1050, "diamond": 75, "bonus": "item"},
    {"id": "mq_kill1500", "title": "บทที่ 15: จอมสังหารพันศพ", "desc": "กำจัดศัตรูสะสมครบ 1,500 ตัว",
     "stat": "total_kills", "target": 1500, "gold": 1200, "diamond": 85},
    {"id": "mq_stage25", "title": "บทที่ 16: บุกทะลวงดินแดนน้ำแข็ง", "desc": "ผ่านด่านที่ 25 ให้สำเร็จ",
     "stat": "max_stage_cleared", "target": 25, "gold": 1400, "diamond": 95, "bonus": "orb"},
    {"id": "mq_up35", "title": "บทที่ 17: พลังไร้ขีดจำกัด", "desc": "อัปเกรดสะสมครบ 35 ครั้ง", "stat": "total_upgrades",
     "target": 35, "gold": 1500, "diamond": 100, "bonus": "card"},
    {"id": "mq_stage40", "title": "บทที่ 18: พิชิตวิหารเพลิงนรก", "desc": "ผ่านด่านที่ 40 ให้สำเร็จ",
     "stat": "max_stage_cleared", "target": 40, "gold": 1700, "diamond": 115, "bonus": "minion"},
    {"id": "mq_gacha35", "title": "บทที่ 19: มหาเศรษฐีแห่งกาชา", "desc": "สุ่มกาชาสะสมครบ 35 ครั้ง",
     "stat": "total_gacha", "target": 35, "gold": 1800, "diamond": 120, "bonus": "item"},
    {"id": "mq_kill4000", "title": "บทที่ 20: ฝันร้ายของเหล่าปีศาจ", "desc": "กำจัดศัตรูสะสมครบ 4,000 ตัว",
     "stat": "total_kills", "target": 4000, "gold": 2000, "diamond": 135, "bonus": "orb"},
    {"id": "mq_stage60", "title": "บทที่ 21: ผู้ทำลายคฤหาสน์แวมไพร์", "desc": "ผ่านด่านที่ 60 ให้สำเร็จ",
     "stat": "max_stage_cleared", "target": 60, "gold": 2200, "diamond": 150, "bonus": "card"},
    {"id": "mq_up60", "title": "บทที่ 22: จุดสูงสุดของศาสตรา", "desc": "อัปเกรดสะสมครบ 60 ครั้ง",
     "stat": "total_upgrades", "target": 60, "gold": 2400, "diamond": 160, "bonus": "minion"},
    {"id": "mq_stage90", "title": "บทที่ 23: ประตูสู่บัลลังก์มืด", "desc": "ผ่านด่านที่ 90 ให้สำเร็จ",
     "stat": "max_stage_cleared", "target": 90, "gold": 2600, "diamond": 175, "bonus": "orb"},
    {"id": "mq_kill8000", "title": "บทที่ 24: เทพเจ้าแห่งสงคราม", "desc": "กำจัดศัตรูสะสมครบ 8,000 ตัว",
     "stat": "total_kills", "target": 8000, "gold": 2900, "diamond": 190, "bonus": "item"},
    {"id": "mq_stage120", "title": "บทที่ 25: ผู้พิชิตแดนเอเลี่ยน", "desc": "ผ่านด่านที่ 120 ให้สำเร็จ",
     "stat": "max_stage_cleared", "target": 120, "gold": 3200, "diamond": 210, "bonus": "orb"},
    {"id": "mq_gacha70", "title": "บทที่ 26: เจ้าแห่งโชคชะตา", "desc": "สุ่มกาชาสะสมครบ 70 ครั้ง",
     "stat": "total_gacha", "target": 70, "gold": 3500, "diamond": 230, "bonus": "card"},
    {"id": "mq_stage160", "title": "บทที่ 27: ทะลวงมิติจักรกล AI", "desc": "ผ่านด่านที่ 160 ให้สำเร็จ",
     "stat": "max_stage_cleared", "target": 160, "gold": 3800, "diamond": 250, "bonus": "minion"},
    {"id": "mq_up100", "title": "บทที่ 28: ราชันย์แห่งการหลอมรวม", "desc": "อัปเกรดสะสมครบ 100 ครั้ง",
     "stat": "total_upgrades", "target": 100, "gold": 4200, "diamond": 280, "bonus": "orb"},
    {"id": "mq_stage200", "title": "บทที่ 29: จุดเริ่มต้นแห่งตำนาน", "desc": "ผ่านด่านที่ 200 ให้สำเร็จ",
     "stat": "max_stage_cleared", "target": 200, "gold": 4800, "diamond": 320, "bonus": "minion"},
    {"id": "mq_stage250", "title": "บทที่ 30: จอมราชันย์เหนือสรรพสัตว์", "desc": "ผ่านด่านที่ 250 ให้สำเร็จ",
     "stat": "max_stage_cleared", "target": 250, "gold": 6000, "diamond": 400, "bonus": "orb"},
]
# ==============================================================================
# ส่วนที่ 2/5: ฐานข้อมูลภารกิจรายวัน 25 เควส (สุ่ม 8) และรายเดือน 30 เควส (สุ่ม 10)
# ==============================================================================

# 2. ภารกิจรายวัน (25 เควส สุ่มเลือกมาวันละ 8 เควส)
DAILY_QUESTS_POOL = [
    {"id": "dq_kill25", "title": "กวาดล้างประจำวัน I", "desc": "กำจัดศัตรูครบ 25 ตัว", "stat": "kills", "target": 25,
     "gold": 100, "diamond": 10},
    {"id": "dq_kill60", "title": "กวาดล้างประจำวัน II", "desc": "กำจัดศัตรูครบ 60 ตัว", "stat": "kills", "target": 60,
     "gold": 180, "diamond": 15, "bonus": "item"},
    {"id": "dq_kill120", "title": "พายุสังหารรายวัน I", "desc": "กำจัดศัตรูครบ 120 ตัว", "stat": "kills", "target": 120,
     "gold": 260, "diamond": 20, "bonus": "card"},
    {"id": "dq_kill250", "title": "พายุสังหารรายวัน II", "desc": "กำจัดศัตรูครบ 250 ตัว", "stat": "kills",
     "target": 250, "gold": 380, "diamond": 28, "bonus": "orb"},
    {"id": "dq_wave3", "title": "ต้านทานคลื่นศัตรู I", "desc": "ผ่าน Wave ครบ 3 เวฟ", "stat": "waves", "target": 3,
     "gold": 120, "diamond": 10},
    {"id": "dq_wave8", "title": "ต้านทานคลื่นศัตรู II", "desc": "ผ่าน Wave ครบ 8 เวฟ", "stat": "waves", "target": 8,
     "gold": 220, "diamond": 18, "bonus": "item"},
    {"id": "dq_wave15", "title": "กำแพงเหล็กไร้พ่าย", "desc": "ผ่าน Wave ครบ 15 เวฟ", "stat": "waves", "target": 15,
     "gold": 340, "diamond": 25, "bonus": "minion"},
    {"id": "dq_stage1", "title": "พิชิตด่านประจำวัน I", "desc": "เคลียร์ด่านใดก็ได้ 1 ด่าน", "stat": "stages",
     "target": 1, "gold": 220, "diamond": 18, "bonus": "orb"},
    {"id": "dq_stage2", "title": "พิชิตด่านประจำวัน II", "desc": "เคลียร์ด่านใดก็ได้ 2 ด่าน", "stat": "stages",
     "target": 2, "gold": 350, "diamond": 25, "bonus": "card"},
    {"id": "dq_stage3", "title": "ยอดนักตะลุยดันเจียน", "desc": "เคลียร์ด่านใดก็ได้ 3 ด่าน", "stat": "stages",
     "target": 3, "gold": 480, "diamond": 35, "bonus": "minion"},
    {"id": "dq_gacha1", "title": "เสี่ยงโชคประจำวัน I", "desc": "สุ่มกาชาใดก็ได้ 1 ครั้ง", "stat": "gacha", "target": 1,
     "gold": 150, "diamond": 12},
    {"id": "dq_gacha3", "title": "เสี่ยงโชคประจำวัน II", "desc": "สุ่มกาชาใดก็ได้ 3 ครั้ง", "stat": "gacha",
     "target": 3, "gold": 280, "diamond": 22, "bonus": "orb"},
    {"id": "dq_gacha5", "title": "นักสุ่มตัวยงประจำวัน", "desc": "สุ่มกาชาใดก็ได้ 5 ครั้ง", "stat": "gacha",
     "target": 5, "gold": 420, "diamond": 30, "bonus": "card"},
    {"id": "dq_up1", "title": "พัฒนาตัวเอง I", "desc": "อัปเกรดสเตตัส/การ์ด/ไอเทม/สมุน 1 ครั้ง", "stat": "upgrades",
     "target": 1, "gold": 120, "diamond": 10},
    {"id": "dq_up3", "title": "พัฒนาตัวเอง II", "desc": "อัปเกรดสเตตัส/การ์ด/ไอเทม/สมุน 3 ครั้ง", "stat": "upgrades",
     "target": 3, "gold": 250, "diamond": 20, "bonus": "item"},
    {"id": "dq_up5", "title": "พัฒนาตัวเอง III", "desc": "อัปเกรดสเตตัส/การ์ด/ไอเทม/สมุน 5 ครั้ง", "stat": "upgrades",
     "target": 5, "gold": 380, "diamond": 28, "bonus": "orb"},
    {"id": "dq_boss1", "title": "ล่าค่าหัวบอส I", "desc": "กำจัดบอส 1 ตัว", "stat": "boss_kills", "target": 1,
     "gold": 260, "diamond": 20, "bonus": "item"},
    {"id": "dq_boss2", "title": "ล่าค่าหัวบอส II", "desc": "กำจัดบอส 2 ตัว", "stat": "boss_kills", "target": 2,
     "gold": 400, "diamond": 30, "bonus": "minion"},
    {"id": "dq_boss3", "title": "เพชฌฆาตจอมบอส", "desc": "กำจัดบอส 3 ตัว", "stat": "boss_kills", "target": 3,
     "gold": 550, "diamond": 40, "bonus": "orb"},
    {"id": "dq_play1", "title": "อุ่นเครื่องยามเช้า", "desc": "เข้าเล่นด่านครบ 1 รอบ", "stat": "games_played",
     "target": 1, "gold": 100, "diamond": 10},
    {"id": "dq_play2", "title": "นักรบผู้ขยันหมั่นเพียร", "desc": "เข้าเล่นด่านครบ 2 รอบ", "stat": "games_played",
     "target": 2, "gold": 180, "diamond": 15, "bonus": "item"},
    {"id": "dq_play4", "title": "นักสู้ไม่รู้จักเหน็ดเหนื่อย", "desc": "เข้าเล่นด่านครบ 4 รอบ", "stat": "games_played",
     "target": 4, "gold": 320, "diamond": 25, "bonus": "card"},
    {"id": "dq_kill40", "title": "ฝึกฝนคมดาบ", "desc": "กำจัดศัตรูครบ 40 ตัว", "stat": "kills", "target": 40,
     "gold": 140, "diamond": 12},
    {"id": "dq_wave5", "title": "ผู้พิทักษ์แนวหน้า", "desc": "ผ่าน Wave ครบ 5 เวฟ", "stat": "waves", "target": 5,
     "gold": 170, "diamond": 14, "bonus": "orb"},
    {"id": "dq_up2", "title": "ขัดเกลาอาวุธ", "desc": "อัปเกรด 2 ครั้ง", "stat": "upgrades", "target": 2, "gold": 190,
     "diamond": 16, "bonus": "minion"},
]

# 3. ภารกิจรายเดือน (30 เควส สุ่มเลือกมาเดือนละ 10 เควส)
MONTHLY_QUESTS_POOL = [
    {"id": "mq_m_k300", "title": "ศึกใหญ่ประจำเดือน I", "desc": "กำจัดศัตรูสะสมในเดือนนี้ 300 ตัว", "stat": "kills",
     "target": 300, "gold": 600, "diamond": 50, "bonus": "item"},
    {"id": "mq_m_k800", "title": "ศึกใหญ่ประจำเดือน II", "desc": "กำจัดศัตรูสะสมในเดือนนี้ 800 ตัว", "stat": "kills",
     "target": 800, "gold": 1100, "diamond": 80, "bonus": "card"},
    {"id": "mq_m_k1500", "title": "ศึกใหญ่ประจำเดือน III", "desc": "กำจัดศัตรูสะสมในเดือนนี้ 1,500 ตัว",
     "stat": "kills", "target": 1500, "gold": 1800, "diamond": 120, "bonus": "orb"},
    {"id": "mq_m_k3000", "title": "จอมทำลายล้างประจำเดือน I", "desc": "กำจัดศัตรูสะสมในเดือนนี้ 3,000 ตัว",
     "stat": "kills", "target": 3000, "gold": 2800, "diamond": 170, "bonus": "minion"},
    {"id": "mq_m_k5000", "title": "จอมทำลายล้างประจำเดือน II", "desc": "กำจัดศัตรูสะสมในเดือนนี้ 5,000 ตัว",
     "stat": "kills", "target": 5000, "gold": 4000, "diamond": 240, "bonus": "orb"},
    {"id": "mq_m_w20", "title": "ผู้พิทักษ์แนวหน้า I", "desc": "ผ่าน Wave สะสมในเดือนนี้ 20 เวฟ", "stat": "waves",
     "target": 20, "gold": 700, "diamond": 55},
    {"id": "mq_m_w50", "title": "ผู้พิทักษ์แนวหน้า II", "desc": "ผ่าน Wave สะสมในเดือนนี้ 50 เวฟ", "stat": "waves",
     "target": 50, "gold": 1300, "diamond": 95, "bonus": "item"},
    {"id": "mq_m_w100", "title": "ผู้พิทักษ์แนวหน้า III", "desc": "ผ่าน Wave สะสมในเดือนนี้ 100 เวฟ", "stat": "waves",
     "target": 100, "gold": 2100, "diamond": 145, "bonus": "card"},
    {"id": "mq_m_w180", "title": "ปราการเหล็กแห่งเดือน", "desc": "ผ่าน Wave สะสมในเดือนนี้ 180 เวฟ", "stat": "waves",
     "target": 180, "gold": 3200, "diamond": 200, "bonus": "minion"},
    {"id": "mq_m_st3", "title": "ผู้พิชิตสมรภูมิ I", "desc": "เคลียร์ด่านสำเร็จ 3 ครั้งในเดือนนี้", "stat": "stages",
     "target": 3, "gold": 750, "diamond": 60, "bonus": "item"},
    {"id": "mq_m_st8", "title": "ผู้พิชิตสมรภูมิ II", "desc": "เคลียร์ด่านสำเร็จ 8 ครั้งในเดือนนี้", "stat": "stages",
     "target": 8, "gold": 1400, "diamond": 100, "bonus": "orb"},
    {"id": "mq_m_st15", "title": "ผู้พิชิตสมรภูมิ III", "desc": "เคลียร์ด่านสำเร็จ 15 ครั้งในเดือนนี้",
     "stat": "stages", "target": 15, "gold": 2300, "diamond": 155, "bonus": "card"},
    {"id": "mq_m_st25", "title": "ราชันย์แห่งการพิชิต I", "desc": "เคลียร์ด่านสำเร็จ 25 ครั้งในเดือนนี้",
     "stat": "stages", "target": 25, "gold": 3400, "diamond": 210, "bonus": "minion"},
    {"id": "mq_m_st40", "title": "ราชันย์แห่งการพิชิต II", "desc": "เคลียร์ด่านสำเร็จ 40 ครั้งในเดือนนี้",
     "stat": "stages", "target": 40, "gold": 4800, "diamond": 280, "bonus": "orb"},
    {"id": "mq_m_ga5", "title": "นักเสี่ยงโชคประจำเดือน I", "desc": "สุ่มกาชาครบ 5 ครั้งในเดือนนี้", "stat": "gacha",
     "target": 5, "gold": 700, "diamond": 55},
    {"id": "mq_m_ga12", "title": "นักเสี่ยงโชคประจำเดือน II", "desc": "สุ่มกาชาครบ 12 ครั้งในเดือนนี้", "stat": "gacha",
     "target": 12, "gold": 1300, "diamond": 95, "bonus": "orb"},
    {"id": "mq_m_ga25", "title": "นักเสี่ยงโชคประจำเดือน III", "desc": "สุ่มกาชาครบ 25 ครั้งในเดือนนี้",
     "stat": "gacha", "target": 25, "gold": 2200, "diamond": 150, "bonus": "minion"},
    {"id": "mq_m_ga45", "title": "มหาเศรษฐีกาชาประจำเดือน", "desc": "สุ่มกาชาครบ 45 ครั้งในเดือนนี้", "stat": "gacha",
     "target": 45, "gold": 3500, "diamond": 220, "bonus": "card"},
    {"id": "mq_m_up5", "title": "ช่างตีเหล็กประจำเดือน I", "desc": "อัปเกรดครบ 5 ครั้งในเดือนนี้", "stat": "upgrades",
     "target": 5, "gold": 650, "diamond": 50},
    {"id": "mq_m_up12", "title": "ช่างตีเหล็กประจำเดือน II", "desc": "อัปเกรดครบ 12 ครั้งในเดือนนี้",
     "stat": "upgrades", "target": 12, "gold": 1200, "diamond": 90, "bonus": "item"},
    {"id": "mq_m_up25", "title": "ช่างตีเหล็กประจำเดือน III", "desc": "อัปเกรดครบ 25 ครั้งในเดือนนี้",
     "stat": "upgrades", "target": 25, "gold": 2000, "diamond": 140, "bonus": "orb"},
    {"id": "mq_m_up45", "title": "ปรมาจารย์หลอมรวมแห่งเดือน", "desc": "อัปเกรดครบ 45 ครั้งในเดือนนี้",
     "stat": "upgrades", "target": 45, "gold": 3200, "diamond": 200, "bonus": "minion"},
    {"id": "mq_m_boss3", "title": "นักล่าจอมบอส I", "desc": "กำจัดบอสครบ 3 ตัวในเดือนนี้", "stat": "boss_kills",
     "target": 3, "gold": 900, "diamond": 70, "bonus": "card"},
    {"id": "mq_m_boss8", "title": "นักล่าจอมบอส II", "desc": "กำจัดบอสครบ 8 ตัวในเดือนนี้", "stat": "boss_kills",
     "target": 8, "gold": 1700, "diamond": 120, "bonus": "orb"},
    {"id": "mq_m_boss15", "title": "นักล่าจอมบอส III", "desc": "กำจัดบอสครบ 15 ตัวในเดือนนี้", "stat": "boss_kills",
     "target": 15, "gold": 2800, "diamond": 185, "bonus": "minion"},
    {"id": "mq_m_boss25", "title": "ผู้พิชิตอสูรกายแห่งเดือน", "desc": "กำจัดบอสครบ 25 ตัวในเดือนนี้",
     "stat": "boss_kills", "target": 25, "gold": 4200, "diamond": 260, "bonus": "orb"},
    {"id": "mq_m_play5", "title": "ผู้กล้าประจำเดือน I", "desc": "เข้าเล่นด่านครบ 5 รอบในเดือนนี้",
     "stat": "games_played", "target": 5, "gold": 650, "diamond": 50},
    {"id": "mq_m_play12", "title": "ผู้กล้าประจำเดือน II", "desc": "เข้าเล่นด่านครบ 12 รอบในเดือนนี้",
     "stat": "games_played", "target": 12, "gold": 1250, "diamond": 90, "bonus": "item"},
    {"id": "mq_m_play22", "title": "ผู้กล้าประจำเดือน III", "desc": "เข้าเล่นด่านครบ 22 รอบในเดือนนี้",
     "stat": "games_played", "target": 22, "gold": 2100, "diamond": 145, "bonus": "card"},
    {"id": "mq_m_play35", "title": "ตำนานนักสู้แห่งเดือน", "desc": "เข้าเล่นด่านครบ 35 รอบในเดือนนี้",
     "stat": "games_played", "target": 35, "gold": 3300, "diamond": 210, "bonus": "minion"},
]
# ส่วนที่ 3/5: คลาส QuestSystem (การสุ่มรีเซ็ตรายวัน 8/25, รายเดือน 10/30 และ record_event)
# ==============================================================================

class QuestSystem:
    def __init__(self):
        self.active_tab = "MAIN"  # MAIN, DAILY, MONTHLY

        self.scroll_y = 0.0
        self.max_scroll = 0.0
        self.is_dragging = False
        self.drag_start_y = 0
        self.drag_moved = False

        # ข้อความแจ้งเตือนรางวัลพิเศษที่ได้รับล่าสุด (ลูกสมุน / ลูกแก้ว / การ์ด / ไอเทม)
        self.last_bonus_msg = ""
        self.last_bonus_timer = 0.0

        # ความก้าวหน้าสะสมถาวร (Main Quest 30 บท)
        self.main_stats = {
            "max_stage_cleared": 0,
            "total_kills": 0,
            "total_gacha": 0,
            "total_upgrades": 0,
        }
        self.main_claimed = []

        # ความก้าวหน้ารายวัน (สุ่ม 8 จาก 25 เควส)
        self.daily_date = ""
        self.daily_ids = []
        self.daily_stats = {}
        self.daily_claimed = []

        # ความก้าวหน้ารายเดือน (สุ่ม 10 จาก 30 เควส)
        self.monthly_date = ""
        self.monthly_ids = []
        self.monthly_stats = {}
        self.monthly_claimed = []

        self.check_resets()

    def _today_str(self):
        return datetime.now().strftime("%Y-%m-%d")

    def _month_str(self):
        return datetime.now().strftime("%Y-%m")

    def check_resets(self):
        today = self._today_str()
        if self.daily_date != today or len(self.daily_ids) != 8:
            self.daily_date = today
            picked = random.sample(DAILY_QUESTS_POOL, 8)
            self.daily_ids = [q["id"] for q in picked]
            self.daily_stats = {"kills": 0, "waves": 0, "stages": 0, "gacha": 0, "upgrades": 0, "boss_kills": 0, "games_played": 0}
            self.daily_claimed = []

        cur_month = self._month_str()
        if self.monthly_date != cur_month or len(self.monthly_ids) != 10:
            self.monthly_date = cur_month
            picked = random.sample(MONTHLY_QUESTS_POOL, 10)
            self.monthly_ids = [q["id"] for q in picked]
            self.monthly_stats = {"kills": 0, "waves": 0, "stages": 0, "gacha": 0, "upgrades": 0, "boss_kills": 0, "games_played": 0}
            self.monthly_claimed = []

    def handle_scroll_event(self, event):
        if event.type == pygame.MOUSEWHEEL:
            self.scroll_y = max(0.0, min(self.max_scroll, self.scroll_y - event.y * 42))
            return True
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.is_dragging = True
            self.drag_start_y = event.pos[1]
            self.drag_moved = False
        elif event.type == pygame.MOUSEMOTION and self.is_dragging:
            dy = event.pos[1] - self.drag_start_y
            if abs(dy) > 6:
                self.drag_moved = True
                self.scroll_y = max(0.0, min(self.max_scroll, self.scroll_y - dy))
                self.drag_start_y = event.pos[1]
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.is_dragging = False
        return False

    def record_event(self, event_type, amount=1):
        self.check_resets()
        amt = int(amount)

        if event_type == "kill":
            self.main_stats["total_kills"] += amt
            self.daily_stats["kills"] = self.daily_stats.get("kills", 0) + amt
            self.monthly_stats["kills"] = self.monthly_stats.get("kills", 0) + amt
        elif event_type == "boss_kill":
            self.daily_stats["boss_kills"] = self.daily_stats.get("boss_kills", 0) + amt
            self.monthly_stats["boss_kills"] = self.monthly_stats.get("boss_kills", 0) + amt
        elif event_type == "wave_clear":
            self.daily_stats["waves"] = self.daily_stats.get("waves", 0) + amt
            self.monthly_stats["waves"] = self.monthly_stats.get("waves", 0) + amt
        elif event_type == "stage_clear":
            self.main_stats["max_stage_cleared"] = max(self.main_stats.get("max_stage_cleared", 0), amt)
            self.daily_stats["stages"] = self.daily_stats.get("stages", 0) + 1
            self.monthly_stats["stages"] = self.monthly_stats.get("stages", 0) + 1
        elif event_type == "gacha":
            self.main_stats["total_gacha"] += amt
            self.daily_stats["gacha"] = self.daily_stats.get("gacha", 0) + amt
            self.monthly_stats["gacha"] = self.monthly_stats.get("gacha", 0) + amt
        elif event_type == "upgrade":
            self.main_stats["total_upgrades"] += amt
            self.daily_stats["upgrades"] = self.daily_stats.get("upgrades", 0) + amt
            self.monthly_stats["upgrades"] = self.monthly_stats.get("upgrades", 0) + amt
        elif event_type == "game_start":
            self.daily_stats["games_played"] = self.daily_stats.get("games_played", 0) + amt
            self.monthly_stats["games_played"] = self.monthly_stats.get("games_played", 0) + amt

    def get_current_quests(self):
        self.check_resets()
        if self.active_tab == "MAIN":
            return MAIN_QUESTS_DB, self.main_stats, self.main_claimed
        elif self.active_tab == "DAILY":
            pool_map = {q["id"]: q for q in DAILY_QUESTS_POOL}
            q_list = [pool_map[qid] for qid in self.daily_ids if qid in pool_map]
            return q_list, self.daily_stats, self.daily_claimed
        else:
            pool_map = {q["id"]: q for q in MONTHLY_QUESTS_POOL}
            q_list = [pool_map[qid] for qid in self.monthly_ids if qid in pool_map]
            return q_list, self.monthly_stats, self.monthly_claimed
# ==============================================================================
# ส่วนที่ 4/5: การแจกรางวัลพิเศษ 4 อย่าง (ลูกสมุน / ลูกแก้ว / การ์ด / ไอเทม) และ Save/Load
# ==============================================================================

    def _grant_bonus_reward(self, bonus_type, menu, minions=None, orbs=None, cards=None, items=None):
        """แจกรางวัลพิเศษ 4 อย่าง (ลูกสมุน / ลูกแก้ว / การ์ด / ไอเทม) แบบฟรีไม่หักเพชรผู้เล่น"""
        if not bonus_type:
            return ""

        class _FreeRollProxy:
            def __init__(self, real_menu):
                self.diamonds = 999999
                self.gold = getattr(real_menu, "gold", 0)
                self._real = real_menu

            def __getattr__(self, name):
                return getattr(self._real, name)

        free_proxy = _FreeRollProxy(menu)

        if bonus_type == "minion" and minions is not None:
            if hasattr(minions, "roll_gacha"):
                m_res = minions.roll_gacha(free_proxy)
                menu.gold = free_proxy.gold
                last_m = getattr(minions, "last_roll_minion", None) or {}
                m_name = m_res["name"] if isinstance(m_res, dict) else last_m.get("name", "ลูกสมุน")
                return f"ได้รับลูกสมุน: {m_name}!"
        elif bonus_type == "orb" and orbs is not None:
            rank = 3 if self.active_tab == "MONTHLY" else 2
            orb_obj, ref_gold = orbs.grant_quest_reward(rank=rank)
            if ref_gold > 0:
                menu.gold += ref_gold
                return f"ได้ลูกแก้วซ้ำ! รับชดเชย +{ref_gold} Gold"
            return f"ได้รับลูกแก้ว: {orb_obj.get_display_name()}!"
        elif bonus_type == "card" and cards is not None:
            if hasattr(cards, "roll_gacha"):
                c_res = cards.roll_gacha(free_proxy)
                menu.gold = free_proxy.gold
                last_c = getattr(cards, "last_roll_card", None) or {}
                c_name = c_res["name"] if isinstance(c_res, dict) else last_c.get("name", "การ์ดพลัง")
                return f"ได้รับกร์าด: {c_name}!"
        elif bonus_type == "item" and items is not None:
            if hasattr(items, "roll_gacha"):
                i_res = items.roll_gacha(free_proxy)
                menu.gold = free_proxy.gold
                last_i = getattr(items, "last_roll_result", None)
                i_name = i_res[0]["name"] if isinstance(i_res, tuple) else (last_i[0]["name"] if last_i else "ไอเทม")
                return f"ได้รับไอเทม: {i_name}!"
        return f"รับรางวัลพิเศษ ({REWARD_TAG_NAMES.get(bonus_type, bonus_type)}) สำเร็จ!"

    def claim_reward(self, qid, menu, minions=None, orbs=None, cards=None, items=None):
        q_list, stats_dict, claimed_list = self.get_current_quests()
        if qid in claimed_list:
            return False
        for q in q_list:
            if q["id"] == qid:
                cur_val = stats_dict.get(q["stat"], 0)
                if cur_val >= q["target"]:
                    claimed_list.append(qid)
                    menu.gold += q["gold"]
                    menu.diamonds = getattr(menu, "diamonds", 0) + q["diamond"]
                    bonus_msg = self._grant_bonus_reward(q.get("bonus"), menu, minions, orbs, cards, items)
                    if bonus_msg:
                        self.last_bonus_msg = bonus_msg
                        self.last_bonus_timer = 3.5
                    return True
        return False

    def has_claimable(self):
        self.check_resets()
        for q in MAIN_QUESTS_DB:
            if q["id"] not in self.main_claimed and self.main_stats.get(q["stat"], 0) >= q["target"]:
                return True
        d_map = {q["id"]: q for q in DAILY_QUESTS_POOL}
        for qid in self.daily_ids:
            q = d_map.get(qid)
            if q and qid not in self.daily_claimed and self.daily_stats.get(q["stat"], 0) >= q["target"]:
                return True
        m_map = {q["id"]: q for q in MONTHLY_QUESTS_POOL}
        for qid in self.monthly_ids:
            q = m_map.get(qid)
            if q and qid not in self.monthly_claimed and self.monthly_stats.get(q["stat"], 0) >= q["target"]:
                return True
        return False

    def to_dict(self):
        return {
            "main_stats": self.main_stats,
            "main_claimed": self.main_claimed,
            "daily_date": self.daily_date,
            "daily_ids": self.daily_ids,
            "daily_stats": self.daily_stats,
            "daily_claimed": self.daily_claimed,
            "monthly_date": self.monthly_date,
            "monthly_ids": self.monthly_ids,
            "monthly_stats": self.monthly_stats,
            "monthly_claimed": self.monthly_claimed,
        }

    def from_dict(self, d):
        if isinstance(d, dict):
            self.main_stats.update(d.get("main_stats", {}))
            self.main_claimed = list(d.get("main_claimed", []))
            self.daily_date = d.get("daily_date", "")
            self.daily_ids = list(d.get("daily_ids", []))
            self.daily_stats.update(d.get("daily_stats", {}))
            self.daily_claimed = list(d.get("daily_claimed", []))
            self.monthly_date = d.get("monthly_date", "")
            self.monthly_ids = list(d.get("monthly_ids", []))
            self.monthly_stats.update(d.get("monthly_stats", {}))
            self.monthly_claimed = list(d.get("monthly_claimed", []))
        self.check_resets()
# ==============================================================================
# ส่วนที่ 5/5: การวาดหน้าต่าง UI ศูนย์ภารกิจ (draw_quest_screen)
# ==============================================================================

    def draw_quest_screen(self, surface, mouse_pos, menu):
        w, h = surface.get_size()
        surface.fill((18, 20, 27))
        btns = []

        pygame.draw.rect(surface, (28, 30, 38), (0, 0, w, 60))
        pygame.draw.line(surface, (60, 70, 90), (0, 60), (w, 60), 2)
        surface.blit(font_lg.render("ศูนย์ภารกิจ (QUEST)", True, YELLOW), (28, 14))
        res_txt = font_md.render(f"Gold: {menu.gold}   |   เพชร: {getattr(menu, 'diamonds', 0)}", True, CYAN)
        surface.blit(res_txt, (w - res_txt.get_width() - 30, 18))

        tabs = [
            ("MAIN", f"1. ภารกิจหลัก ({len(self.main_claimed)}/{len(MAIN_QUESTS_DB)})", ORANGE),
            ("DAILY", "2. ภารกิจรายวัน (สุ่ม 8/25)", GREEN),
            ("MONTHLY", "3. ภารกิจรายเดือน (สุ่ม 10/30)", PURPLE),
        ]
        tab_w, tab_h, tab_gap = 300, 46, 16
        start_tx = w // 2 - (tab_w * len(tabs) + tab_gap * (len(tabs) - 1)) // 2
        for idx, (tid, tlabel, tcol) in enumerate(tabs):
            trect = pygame.Rect(start_tx + idx * (tab_w + tab_gap), 74, tab_w, tab_h)
            is_act = (self.active_tab == tid)
            pygame.draw.rect(surface, (46, 54, 74) if is_act else (28, 32, 42), trect, border_radius=10)
            pygame.draw.rect(surface, tcol if is_act else GRAY, trect, 3 if is_act else 1, border_radius=10)
            ts = font_md.render(tlabel, True, WHITE if is_act else GRAY)
            surface.blit(ts, (trect.centerx - ts.get_width() // 2, trect.centery - ts.get_height() // 2))
            btns.append(("TAB_QUEST", tid, trect))

        if self.active_tab == "DAILY":
            info_s = font_sm.render(f"รอบวันที่: {self.daily_date} (สุ่ม 8 จาก 25 เควส รีเซ็ตใหม่เมื่อขึ้นวันใหม่)", True, GREEN)
        elif self.active_tab == "MONTHLY":
            info_s = font_sm.render(f"รอบเดือน: {self.monthly_date} (สุ่ม 10 จาก 30 เควส รีเซ็ตใหม่เมื่อขึ้นเดือนใหม่)", True, PURPLE)
        else:
            info_s = font_sm.render("ใช้ลูกกลิ้งเมาส์ หรือ ลากขึ้น-ลง เพื่อเลื่อนดูภารกิจหลักทั้งหมด 30 บท", True, ORANGE)
        surface.blit(info_s, (w // 2 - info_s.get_width() // 2, 128))

        q_list, stats_dict, claimed_list = self.get_current_quests()
        if self.active_tab == "MAIN":
            ready = [q for q in q_list if q["id"] not in claimed_list and stats_dict.get(q["stat"], 0) >= q["target"]]
            in_prog = [q for q in q_list if q["id"] not in claimed_list and stats_dict.get(q["stat"], 0) < q["target"]]
            claimed = [q for q in q_list if q["id"] in claimed_list]
            display_list = ready + in_prog + claimed
        else:
            display_list = q_list

        view_top, view_bottom = 154, h - 78
        view_h = view_bottom - view_top
        list_x, list_w = 60, w - 135
        row_h, row_gap = 84, 10

        total_content_h = len(display_list) * (row_h + row_gap) - row_gap
        self.max_scroll = max(0.0, float(total_content_h - view_h))
        self.scroll_y = max(0.0, min(self.max_scroll, self.scroll_y))

        clip_rect = pygame.Rect(list_x - 5, view_top, list_w + 10, view_h)
        old_clip = surface.get_clip()
        surface.set_clip(clip_rect)

        bonus_cols = {
            "minion": (255, 190, 75),
            "orb":    (0, 235, 220),
            "card":   (190, 110, 255),
            "item":   (85, 230, 145),
        }

        for idx, q in enumerate(display_list):
            ry = int(view_top + idx * (row_h + row_gap) - self.scroll_y)
            if ry + row_h < view_top or ry > view_bottom:
                continue

            rect = pygame.Rect(list_x, ry, list_w, row_h)
            is_claimed = (q["id"] in claimed_list)
            cur_v = min(q["target"], stats_dict.get(q["stat"], 0))
            is_done = (cur_v >= q["target"])

            bg = (24, 34, 30) if is_claimed else ((36, 48, 44) if is_done else (28, 32, 42))
            bd = GRAY if is_claimed else (GREEN if is_done else (70, 80, 100))
            pygame.draw.rect(surface, bg, rect, border_radius=12)
            pygame.draw.rect(surface, bd, rect, 2, border_radius=12)

            surface.blit(font_md.render(q["title"], True, GRAY if is_claimed else GOLD_BRIGHT), (rect.x + 20, ry + 10))
            surface.blit(font_sm.render(q["desc"], True, GRAY if is_claimed else WHITE), (rect.x + 20, ry + 38))

            bar_x, bar_y, bar_w, bar_h = rect.x + 20, ry + 62, 280, 12
            pygame.draw.rect(surface, (20, 22, 28), (bar_x, bar_y, bar_w, bar_h), border_radius=6)
            ratio = max(0.0, min(1.0, cur_v / max(1, q["target"])))
            pygame.draw.rect(surface, GREEN if is_done else CYAN, (bar_x, bar_y, int(bar_w * ratio), bar_h), border_radius=6)
            surface.blit(font_sm.render(f"{cur_v} / {q['target']}", True, WHITE), (bar_x + bar_w + 12, bar_y - 3))

            bonus_type = q.get("bonus")
            rw_y = ry + 16 if bonus_type else ry + 28
            rw_txt = font_md.render(f"รางวัล: +{q['gold']} G  |  +{q['diamond']} เพชร", True, YELLOW if not is_claimed else GRAY)
            surface.blit(rw_txt, (rect.right - 455, rw_y))

            if bonus_type:
                b_col = GRAY if is_claimed else bonus_cols.get(bonus_type, CYAN)
                b_lbl = f"+ โบนัส: {REWARD_TAG_NAMES.get(bonus_type, bonus_type)}"
                surface.blit(font_sm.render(b_lbl, True, b_col), (rect.right - 455, ry + 46))

            btn_r = pygame.Rect(rect.right - 165, ry + 18, 145, 48)
            if is_claimed:
                pygame.draw.rect(surface, (45, 50, 58), btn_r, border_radius=10)
                bt = font_sm.render("รับรางวัลแล้ว ✓", True, GRAY)
            elif is_done:
                pygame.draw.rect(surface, (55, 205, 95), btn_r, border_radius=10)
                pygame.draw.rect(surface, WHITE, btn_r, 2, border_radius=10)
                bt = font_md.render("รับรางวัล!", True, WHITE)
                btns.append(("CLAIM_QUEST", q["id"], btn_r))
            else:
                pygame.draw.rect(surface, (40, 44, 56), btn_r, border_radius=10)
                pygame.draw.rect(surface, GRAY, btn_r, 1, border_radius=10)
                bt = font_sm.render("กำลังทำภารกิจ", True, GRAY)
            surface.blit(bt, (btn_r.centerx - bt.get_width() // 2, btn_r.centery - bt.get_height() // 2))

        surface.set_clip(old_clip)

        if self.max_scroll > 0:
            sb_x = list_x + list_w + 12
            pygame.draw.rect(surface, (30, 34, 44), (sb_x, view_top, 10, view_h), border_radius=5)
            thumb_h = max(36, int(view_h * (view_h / max(1, total_content_h))))
            thumb_y = view_top + int((view_h - thumb_h) * (self.scroll_y / self.max_scroll))
            pygame.draw.rect(surface, ORANGE, (sb_x, thumb_y, 10, thumb_h), border_radius=5)

        if self.last_bonus_msg:
            msg_surf = font_md.render(self.last_bonus_msg, True, (0, 245, 220))
            surface.blit(msg_surf, (40, h - 52))

        back_rect = pygame.Rect(w // 2 - 110, h - 64, 220, 48)
        pygame.draw.rect(surface, (80, 85, 100), back_rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, back_rect, 2, border_radius=10)
        bt_back = font_md.render("กลับหน้าหลัก", True, WHITE)
        surface.blit(bt_back, (back_rect.centerx - bt_back.get_width() // 2, back_rect.centery - bt_back.get_height() // 2))
        btns.append(("BACK", None, back_rect))

        return btns

