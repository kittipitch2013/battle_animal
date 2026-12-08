# ================= model_enemy_system.py (ส่วนที่ 1 / 12) =================
# ระบบวาดโมเดลรูปทรงสัตว์ 32 ชนิด + สัญลักษณ์ประจำ 19 เผ่า
import pygame
import math
from settings import *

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


def _shade_color(col, factor):
    r = max(0, min(255, int(col[0] * factor)))
    g = max(0, min(255, int(col[1] * factor)))
    b = max(0, min(255, int(col[2] * factor)))
    return (r, g, b)


def _draw_base_body(surface, ix, iy, r, col, tribe, is_boss, armor_buff):
    bd_col = GOLD_BRIGHT if armor_buff else WHITE
    if tribe == "metal":
        pts = [(ix + math.cos(k * math.pi / 3) * (r + 2), iy + math.sin(k * math.pi / 3) * (r + 2)) for k in range(6)]
        pygame.draw.polygon(surface, col, pts)
        pygame.draw.polygon(surface, WHITE, pts, 2)
    elif is_boss:
        pygame.draw.circle(surface, col, (ix, iy), r)
        pygame.draw.circle(surface, GOLD_BRIGHT, (ix, iy), r + 4, 3)
    else:
        pygame.draw.circle(surface, col, (ix, iy), r)
        pygame.draw.circle(surface, bd_col, (ix, iy), r, 2)
# ================= model_enemy_system.py (ส่วนที่ 2 / 12) =================
# สัตว์ปีกและแมลง: ไก่ (chicken), ผีเสื้อ (butterfly), นก (bird)
def _draw_avian(surface, ix, iy, r, col, dark, light, animal):
    t_now = pygame.time.get_ticks() * 0.012
    flap = math.sin(t_now) * (r * 0.35)

    if animal == "chicken":
        # หงอนไก่สีแดงด้านบน + จะงอยปากสีส้ม + ปีกเล็กข้างลำตัว
        comb = [(ix - 5, iy - r + 2), (ix - 3, iy - r - 7), (ix, iy - r - 3), (ix + 3, iy - r - 7), (ix + 5, iy - r + 2)]
        pygame.draw.polygon(surface, RED, comb)
        beak = [(ix - 4, iy + 2), (ix + 4, iy + 2), (ix, iy + 9)]
        pygame.draw.polygon(surface, ORANGE, beak)
        pygame.draw.ellipse(surface, dark, (ix - r - 4, iy - 4 + int(flap * 0.3), 7, 11))
        pygame.draw.ellipse(surface, dark, (ix + r - 3, iy - 4 + int(flap * 0.3), 7, 11))

    elif animal == "butterfly":
        # ปีกผีเสื้อ 4 แฉกกระพือ + หนวดคู่
        w_span = int(r * 1.35 - abs(flap) * 0.4)
        pygame.draw.ellipse(surface, light, (ix - w_span - 4, iy - r, w_span, r + 2))
        pygame.draw.ellipse(surface, light, (ix + 4, iy - r, w_span, r + 2))
        pygame.draw.ellipse(surface, dark, (ix - w_span, iy + 1, int(w_span * 0.8), int(r * 0.8)))
        pygame.draw.ellipse(surface, dark, (ix + 4, iy + 1, int(w_span * 0.8), int(r * 0.8)))
        pygame.draw.line(surface, WHITE, (ix - 3, iy - r), (ix - 7, iy - r - 8), 2)
        pygame.draw.line(surface, WHITE, (ix + 3, iy - r), (ix + 7, iy - r - 8), 2)

    elif animal == "bird":
        # ปีกนกโฉบกว้าง + จะงอยปากแหลม + ขนหาง
        wing_y = int(flap * 0.6)
        l_wing = [(ix - r + 2, iy), (ix - r - 12, iy - 6 + wing_y), (ix - r - 4, iy + 7)]
        r_wing = [(ix + r - 2, iy), (ix + r + 12, iy - 6 + wing_y), (ix + r + 4, iy + 7)]
        pygame.draw.polygon(surface, light, l_wing)
        pygame.draw.polygon(surface, light, r_wing)
        beak = [(ix - 4, iy + 1), (ix + 4, iy + 1), (ix, iy + 8)]
        pygame.draw.polygon(surface, YELLOW, beak)
# ================= model_enemy_system.py (ส่วนที่ 3 / 12) =================
# สัตว์เลื้อยคลานและสัตว์น้ำ: กบ (frog), งู (snake), ปลาหมึก (squid), แมวน้ำ (seal), ปู (crab), เต่า (turtle)
def _draw_aquatic_reptile(surface, ix, iy, r, col, dark, light, animal):
    if animal == "frog":
        # ตาโปน 2 ข้างบนหัว + ปากกว้าง
        pygame.draw.circle(surface, light, (ix - int(r * 0.55), iy - r + 2), 6)
        pygame.draw.circle(surface, light, (ix + int(r * 0.55), iy - r + 2), 6)
        pygame.draw.arc(surface, dark, (ix - r // 2, iy, r, r // 2), 3.14, 6.28, 2)

    elif animal == "snake":
        # หางขดด้านข้าง + ลิ้นสองแฉกสีแดง
        pygame.draw.arc(surface, dark, (ix - r - 6, iy - 4, 14, 18), 1.5, 4.7, 4)
        pygame.draw.line(surface, RED, (ix, iy + r - 2), (ix, iy + r + 6), 2)
        pygame.draw.line(surface, RED, (ix, iy + r + 6), (ix - 3, iy + r + 9), 1)
        pygame.draw.line(surface, RED, (ix, iy + r + 6), (ix + 3, iy + r + 9), 1)

    elif animal == "squid":
        # หัวแหลมด้านบน + หนวดปลาหมึก 4 เส้นด้านล่าง
        hood = [(ix - r, iy - 2), (ix, iy - r - 9), (ix + r, iy - 2)]
        pygame.draw.polygon(surface, light, hood)
        for off in (-9, -3, 3, 9):
            pygame.draw.line(surface, dark, (ix + off, iy + r - 3), (ix + off + (off // 3), iy + r + 8), 3)

    elif animal == "seal":
        # ครีบข้างลำตัว + หนวดแมวน้ำ
        pygame.draw.ellipse(surface, dark, (ix - r - 7, iy + 2, 10, 6))
        pygame.draw.ellipse(surface, dark, (ix + r - 3, iy + 2, 10, 6))
        pygame.draw.circle(surface, light, (ix, iy + 4), 5)

    elif animal == "crab":
        # ก้ามปูใหญ่ 2 ข้าง + ขาเดิน
        pygame.draw.circle(surface, light, (ix - r - 6, iy - 6), 7)
        pygame.draw.circle(surface, light, (ix + r + 6, iy - 6), 7)
        pygame.draw.line(surface, BLACK, (ix - r - 6, iy - 6), (ix - r - 6, iy - 12), 2)
        pygame.draw.line(surface, BLACK, (ix + r + 6, iy - 6), (ix + r + 6, iy - 12), 2)

    elif animal == "turtle":
        # ลายกระดองหกเหลี่ยม + หัวโผล่ด้านหน้า
        pygame.draw.circle(surface, light, (ix, iy + r + 2), 6)
        pygame.draw.circle(surface, dark, (ix, iy), int(r * 0.72), 2)
        pygame.draw.line(surface, dark, (ix - int(r * 0.7), iy), (ix + int(r * 0.7), iy), 2)
        pygame.draw.line(surface, dark, (ix, iy - int(r * 0.7)), (ix, iy + int(r * 0.7)), 2)
# ================= model_enemy_system.py (ส่วนที่ 4 / 12) =================
# สัตว์เลี้ยงลูกด้วยนมขนาดเล็ก-กลาง: แมว (cat), หมา (dog), กระต่าย (rabbit), ลิง (monkey), โคอาล่า (koala)
def _draw_small_mammal(surface, ix, iy, r, col, dark, light, animal):
    if animal == "cat":
        # หูแมวสามเหลี่ยมแหลม + หนวด 2 ข้าง
        l_ear = [(ix - r + 2, iy - 4), (ix - r + 2, iy - r - 8), (ix - 3, iy - r + 2)]
        r_ear = [(ix + r - 2, iy - 4), (ix + r - 2, iy - r - 8), (ix + 3, iy - r + 2)]
        pygame.draw.polygon(surface, light, l_ear)
        pygame.draw.polygon(surface, light, r_ear)
        pygame.draw.line(surface, WHITE, (ix - r - 4, iy + 2), (ix - 6, iy + 2), 1)
        pygame.draw.line(surface, WHITE, (ix + 6, iy + 2), (ix + r + 4, iy + 2), 1)

    elif animal == "dog":
        # หูหมาตกข้างแก้ม + จมูกดำ
        pygame.draw.ellipse(surface, dark, (ix - r - 4, iy - 6, 8, 15))
        pygame.draw.ellipse(surface, dark, (ix + r - 4, iy - 6, 8, 15))
        pygame.draw.circle(surface, BLACK, (ix, iy + 4), 4)

    elif animal == "rabbit":
        # หูกระต่ายยาวตั้งตรง 2 ข้าง
        pygame.draw.ellipse(surface, light, (ix - 9, iy - r - 14, 6, 16))
        pygame.draw.ellipse(surface, light, (ix + 3, iy - r - 14, 6, 16))
        pygame.draw.circle(surface, (255, 160, 180), (ix, iy + 3), 3)

    elif animal == "monkey":
        # หูกางกลม 2 ข้าง + หางม้วน
        pygame.draw.circle(surface, light, (ix - r - 2, iy - 2), 6)
        pygame.draw.circle(surface, light, (ix + r + 2, iy - 2), 6)
        pygame.draw.arc(surface, dark, (ix + r - 4, iy - 12, 14, 18), -1.5, 2.0, 3)

    elif animal == "koala":
        # หูกลมใหญ่มีขนฟู + จมูกโตสีดำ
        pygame.draw.circle(surface, light, (ix - r + 1, iy - r + 4), 8)
        pygame.draw.circle(surface, light, (ix + r - 1, iy - r + 4), 8)
        pygame.draw.ellipse(surface, BLACK, (ix - 4, iy + 1, 8, 6))
# ================= model_enemy_system.py (ส่วนที่ 5 / 12) =================
# สัตว์มีเขาและสัตว์กีบ: แกะ (sheep), แพะ (goat), กวาง (deer), วัว (cow), ควาย (buffalo), กระทิง (bull), หมู (pig), ยีราฟ (giraffe)
def _draw_hoofed_animal(surface, ix, iy, r, col, dark, light, animal):
    if animal == "sheep":
        # ปุยขนรอบตัวเป็นคลื่น
        for k in range(8):
            ang = k * (math.pi / 4)
            pygame.draw.circle(surface, light, (int(ix + math.cos(ang) * (r - 2)), int(iy + math.sin(ang) * (r - 2))), 6)

    elif animal == "goat":
        # เขาแพะชี้เฉียงขึ้น + เคราแพะด้านล่าง
        pygame.draw.line(surface, light, (ix - 6, iy - r + 2), (ix - 11, iy - r - 10), 3)
        pygame.draw.line(surface, light, (ix + 6, iy - r + 2), (ix + 11, iy - r - 10), 3)
        pygame.draw.polygon(surface, light, [(ix - 3, iy + r - 1), (ix + 3, iy + r - 1), (ix, iy + r + 7)])

    elif animal == "deer":
        # เขากวางแตกกิ่ง 2 ข้าง
        pygame.draw.line(surface, (210, 170, 110), (ix - 6, iy - r + 2), (ix - 12, iy - r - 12), 3)
        pygame.draw.line(surface, (210, 170, 110), (ix - 9, iy - r - 5), (ix - 4, iy - r - 10), 2)
        pygame.draw.line(surface, (210, 170, 110), (ix + 6, iy - r + 2), (ix + 12, iy - r - 12), 3)
        pygame.draw.line(surface, (210, 170, 110), (ix + 9, iy - r - 5), (ix + 4, iy - r - 10), 2)

    elif animal in ("cow", "bull", "buffalo"):
        # เขาโค้งเข้าหากัน + จมูกกว้าง
        span = 14 if animal == "buffalo" else 10
        pygame.draw.arc(surface, WHITE, (ix - r - 4, iy - r - 10, span, 14), 0.2, 2.8, 3)
        pygame.draw.arc(surface, WHITE, (ix + r - span + 4, iy - r - 10, span, 14), 0.3, 2.9, 3)
        pygame.draw.ellipse(surface, light, (ix - 7, iy + 3, 14, 8))

    elif animal == "pig":
        # จมูกหมูกลมมีรูจมูก + หูพับ
        pygame.draw.ellipse(surface, (255, 175, 190), (ix - 6, iy + 2, 12, 8))
        pygame.draw.circle(surface, BLACK, (ix - 2, iy + 6), 1)
        pygame.draw.circle(surface, BLACK, (ix + 2, iy + 6), 1)

    elif animal == "giraffe":
        # คอยาวด้านบน + เขาคู่เล็ก (Ossicones) + ลายจุด
        pygame.draw.rect(surface, col, (ix - 6, iy - r - 14, 12, 16), border_radius=4)
        pygame.draw.line(surface, dark, (ix - 4, iy - r - 14), (ix - 5, iy - r - 20), 2)
        pygame.draw.line(surface, dark, (ix + 4, iy - r - 14), (ix + 5, iy - r - 20), 2)
        pygame.draw.circle(surface, dark, (ix - 6, iy + 2), 4)
        pygame.draw.circle(surface, dark, (ix + 7, iy - 2), 4)
# ================= model_enemy_system.py (ส่วนที่ 6 / 12) =================
# สัตว์นักล่าและสัตว์ใหญ่: จิงโจ้ (kangaroo), ฮิปโป (hippo), กอริลล่า (gorilla), แพนด้า (panda), หมี (bear), แรด (rhino), เสือ (tiger), สิงโต (lion), ช้าง (elephant)
def _draw_large_beast(surface, ix, iy, r, col, dark, light, animal):
    if animal == "kangaroo":
        # หูยาว + หางใหญ่ทรงตัวด้านข้าง
        pygame.draw.ellipse(surface, light, (ix - 8, iy - r - 11, 5, 13))
        pygame.draw.ellipse(surface, light, (ix + 3, iy - r - 11, 5, 13))
        pygame.draw.line(surface, dark, (ix + r - 3, iy + 6), (ix + r + 12, iy + 14), 5)

    elif animal == "hippo":
        # ปากอ้ากว้าง + เขี้ยวล่าง 2 ซี่
        pygame.draw.ellipse(surface, light, (ix - int(r * 0.7), iy + 1, int(r * 1.4), int(r * 0.65)))
        pygame.draw.rect(surface, WHITE, (ix - 8, iy + 2, 3, 5))
        pygame.draw.rect(surface, WHITE, (ix + 5, iy + 2, 3, 5))

    elif animal == "gorilla":
        # ไหล่กำยำกว้าง 2 ข้าง
        pygame.draw.circle(surface, dark, (ix - r + 2, iy + 2), 10)
        pygame.draw.circle(surface, dark, (ix + r - 2, iy + 2), 10)

    elif animal == "panda":
        # หูกลมสีดำ + ขอบตาดำ
        pygame.draw.circle(surface, BLACK, (ix - r + 3, iy - r + 3), 7)
        pygame.draw.circle(surface, BLACK, (ix + r - 3, iy - r + 3), 7)
        pygame.draw.circle(surface, BLACK, (ix - int(r * 0.32), iy - 3), 5)
        pygame.draw.circle(surface, BLACK, (ix + int(r * 0.32), iy - 3), 5)

    elif animal == "bear":
        # หูกลม 2 ข้าง + จมูกยื่น
        pygame.draw.circle(surface, dark, (ix - r + 3, iy - r + 3), 7)
        pygame.draw.circle(surface, dark, (ix + r - 3, iy - r + 3), 7)
        pygame.draw.circle(surface, light, (ix, iy + 4), 6)

    elif animal == "rhino":
        # นอแรดแหลมใหญ่กลางหน้า
        horn = [(ix - 6, iy + 2), (ix + 6, iy + 2), (ix, iy - r - 10)]
        pygame.draw.polygon(surface, WHITE, horn)

    elif animal == "tiger":
        # ลายพาดกลอนสีเข้มบนหน้า + หูเสือ
        pygame.draw.circle(surface, dark, (ix - r + 3, iy - r + 4), 6)
        pygame.draw.circle(surface, dark, (ix + r - 3, iy - r + 4), 6)
        pygame.draw.line(surface, BLACK, (ix - r + 2, iy - 4), (ix - 6, iy - 4), 2)
        pygame.draw.line(surface, BLACK, (ix + 6, iy - 4), (ix + r - 2, iy - 4), 2)
        pygame.draw.line(surface, BLACK, (ix, iy - r + 2), (ix, iy - r + 9), 2)

    elif animal == "lion":
        # แผงคอสิงโตฟูรอบหัว
        for k in range(12):
            ang = k * (math.pi / 6)
            pygame.draw.circle(surface, dark, (int(ix + math.cos(ang) * (r + 1)), int(iy + math.sin(ang) * (r + 1))), 7)

    elif animal == "elephant":
        # หูกางใหญ่ 2 ข้าง + งวงช้างโค้ง + งาขาว 2 ข้าง
        pygame.draw.ellipse(surface, dark, (ix - r - 10, iy - 12, 14, 24))
        pygame.draw.ellipse(surface, dark, (ix + r - 4, iy - 12, 14, 24))
        pygame.draw.line(surface, light, (ix, iy + 4), (ix + 5, iy + r + 14), 7)
        pygame.draw.line(surface, WHITE, (ix - 9, iy + 6), (ix - 13, iy + r + 4), 3)
        pygame.draw.line(surface, WHITE, (ix + 9, iy + 6), (ix + 13, iy + r + 4), 3)
# ================= model_enemy_system.py (ส่วนที่ 7 / 12) =================
# โมเดลบอส: พญานาค (Naga), มังกร (Dragon), UFO, ช้างโลหะ
def _draw_boss_model(surface, ix, iy, r, col, dark, light, etype, tribe):
    t_now = pygame.time.get_ticks() * 0.008
    if "ufo" in etype or "alien" in etype:
        # จานบิน UFO: โดมแก้วไซเบอร์ + จานบินหมุนมีไฟกะพริบ
        pygame.draw.ellipse(surface, CYAN, (ix - r // 2, iy - r - 6, r, r // 2 + 8))
        pygame.draw.ellipse(surface, light, (ix - r - 14, iy - 12, (r + 14) * 2, 26))
        pygame.draw.ellipse(surface, WHITE, (ix - r - 14, iy - 12, (r + 14) * 2, 26), 2)
        for k in range(-2, 3):
            lx = ix + k * (r // 2)
            l_col = YELLOW if int(t_now + k) % 2 == 0 else CYAN
            pygame.draw.circle(surface, l_col, (lx, iy + 2), 4)
    elif "metal" in etype:
        # บอสช้างโลหะยักษ์: เกราะเหล็กเสริมงาเหล็กกล้า
        pygame.draw.ellipse(surface, dark, (ix - r - 14, iy - 16, 18, 32))
        pygame.draw.ellipse(surface, dark, (ix + r - 4, iy - 16, 18, 32))
        pygame.draw.line(surface, light, (ix, iy + 6), (ix + 8, iy + r + 18), 10)
        pygame.draw.line(surface, CYAN, (ix - 14, iy + 8), (ix - 20, iy + r + 8), 5)
        pygame.draw.line(surface, CYAN, (ix + 14, iy + 8), (ix + 20, iy + r + 8), 5)
    elif any(k in etype for k in ("white_20", "god_14", "star_13", "water_13", "venom_12", "aku_13")):
        # บอสพญานาค: หงอนพญานาค 5 แฉกแผ่พังพานด้านหลัง
        hood_pts = [
            (ix - r - 12, iy + 8), (ix - r - 16, iy - 14), (ix - 18, iy - r - 14),
            (ix, iy - r - 24), (ix + 18, iy - r - 14), (ix + r + 16, iy - 14), (ix + r + 12, iy + 8)
        ]
        pygame.draw.polygon(surface, dark, hood_pts)
        pygame.draw.polygon(surface, GOLD_BRIGHT, hood_pts, 2)
    else:
        # บอสมังกร: ปีกมังกรขนาดใหญ่กาง 2 ข้าง + เขาคู่
        wing_flap = int(math.sin(t_now) * 8)
        l_wing = [(ix - r + 4, iy), (ix - r - 28, iy - 22 + wing_flap), (ix - r - 18, iy + 14)]
        r_wing = [(ix + r - 4, iy), (ix + r + 28, iy - 22 + wing_flap), (ix + r + 18, iy + 14)]
        pygame.draw.polygon(surface, dark, l_wing)
        pygame.draw.polygon(surface, light, l_wing, 2)
        pygame.draw.polygon(surface, dark, r_wing)
        pygame.draw.polygon(surface, light, r_wing, 2)
        pygame.draw.line(surface, GOLD_BRIGHT, (ix - 12, iy - r + 4), (ix - 22, iy - r - 16), 4)
        pygame.draw.line(surface, GOLD_BRIGHT, (ix + 12, iy - r + 4), (ix + 22, iy - r - 16), 4)
# ================= model_enemy_system.py (ส่วนที่ 8 / 12) =================
# สัญลักษณ์พิเศษประจำ 19 เผ่า (วงแหวน, ดาว, เขา, ประกายสายฟ้า, โล่เอเลี่ยน)
def _draw_tribe_overlays(surface, ix, iy, r, tribe, is_boss):
    t_now = pygame.time.get_ticks() * 0.01

    if is_boss:
        crown = [(ix - 16, iy - r - 6), (ix - 10, iy - r - 18), (ix, iy - r - 10), (ix + 10, iy - r - 18), (ix + 16, iy - r - 6)]
        pygame.draw.polygon(surface, GOLD_BRIGHT, crown)

    if tribe == "god":
        pygame.draw.ellipse(surface, GOLD_BRIGHT, (ix - r // 2, iy - r - 10, r, 6), 2)
    elif tribe == "star":
        pygame.draw.circle(surface, YELLOW, (ix, iy - r - 8), 5)
        pygame.draw.circle(surface, WHITE, (ix, iy - r - 8), 2)
    elif tribe == "demon":
        pygame.draw.line(surface, RED, (ix - r // 2, iy - r + 2), (ix - r // 2 - 6, iy - r - 10), 3)
        pygame.draw.line(surface, RED, (ix + r // 2, iy - r + 2), (ix + r // 2 + 6, iy - r - 10), 3)
    elif tribe == "thunder":
        # ประกายสายฟ้ารอบตัว
        for k in range(3):
            a = t_now + k * (2 * math.pi / 3)
            sx = int(ix + math.cos(a) * (r + 5))
            sy = int(iy + math.sin(a) * (r + 5))
            pygame.draw.circle(surface, (160, 185, 255), (sx, sy), 3)
    elif tribe == "zombie":
        # รอยเย็บ/รอยกัดบนตัว
        pygame.draw.line(surface, (90, 220, 110), (ix - 6, iy - 6), (ix + 6, iy + 6), 2)
        pygame.draw.line(surface, (90, 220, 110), (ix + 6, iy - 6), (ix - 6, iy + 6), 2)
    elif tribe == "ice":
        # เกล็ดน้ำแข็งด้านบน
        pygame.draw.polygon(surface, WHITE, [(ix - 4, iy - r), (ix, iy - r - 8), (ix + 4, iy - r)])
    elif tribe == "king":
        # มงกุฎเล็กสำหรับเผ่าคิงทุกตัว
        if not is_boss:
            k_crown = [(ix - 9, iy - r - 2), (ix - 5, iy - r - 9), (ix, iy - r - 4), (ix + 5, iy - r - 9), (ix + 9, iy - r - 2)]
            pygame.draw.polygon(surface, GOLD_BRIGHT, k_crown)
    elif tribe == "aku":
        # ออร่ามืดสีม่วงแดงรอบตัว
        pygame.draw.circle(surface, (180, 50, 220), (ix, iy), r + 3, 1)
# ================= model_enemy_system.py (ส่วนที่ 9 / 12) =================
# การวาดดวงตาและสีหน้าตามเผ่าและชนิดสัตว์
def _draw_animal_eyes(surface, ix, iy, r, tribe, animal):
    if animal == "ufo":
        return
    eye_col = CYAN if tribe == "ai" else (RED if tribe in ("demon", "aku", "zombie") else YELLOW)
    if tribe in ("white", "water", "ice"):
        eye_col = (40, 50, 70) if tribe == "white" else CYAN

    ex_off = int(r * 0.32)
    ey_off = iy - 3
    eye_r = max(2, r // 7)

    if animal == "frog":
        # ตากบอยู่ด้านบนหัว
        pygame.draw.circle(surface, WHITE, (ix - int(r * 0.55), iy - r + 2), 4)
        pygame.draw.circle(surface, WHITE, (ix + int(r * 0.55), iy - r + 2), 4)
        pygame.draw.circle(surface, BLACK, (ix - int(r * 0.55), iy - r + 2), 2)
        pygame.draw.circle(surface, BLACK, (ix + int(r * 0.55), iy - r + 2), 2)
    else:
        pygame.draw.circle(surface, eye_col, (ix - ex_off, ey_off), eye_r)
        pygame.draw.circle(surface, eye_col, (ix + ex_off, ey_off), eye_r)
        pygame.draw.circle(surface, BLACK, (ix - ex_off, ey_off), max(1, eye_r // 2))
        pygame.draw.circle(surface, BLACK, (ix + ex_off, ey_off), max(1, eye_r // 2))
# ================= model_enemy_system.py (ส่วนที่ 10 / 12) =================
# หลอดเลือด (HP Bar), หลอดบาเรีย (Shield Bar) และป้ายสถานะบนหัวศัตรู
def _draw_enemy_bars(surface, ix, iy, r, enemy):
    bw = max(32, r * 2)
    bx, by = ix - bw // 2, iy - r - 15
    pygame.draw.rect(surface, (35, 35, 40), (bx, by, bw, 5))

    is_boss = getattr(enemy, "is_boss", False)
    ratio = max(0.0, min(1.0, enemy.hp / max(1.0, enemy.max_hp)))
    pygame.draw.rect(surface, RED if is_boss else GREEN, (bx, by, int(bw * ratio), 5))

    shield_hp = getattr(enemy, "shield_hp", 0.0)
    if shield_hp > 0:
        max_sh = max(1.0, getattr(enemy, "max_shield_hp", shield_hp))
        s_ratio = max(0.0, min(1.0, shield_hp / max_sh))
        pygame.draw.rect(surface, CYAN, (bx, by - 5, int(bw * s_ratio), 4))
# ================= model_enemy_system.py (ส่วนที่ 11 / 12) =================
# ตัวเลือกโมเดลตามหมวดสัตว์ทั้ง 32 ชนิด
_AVIAN_SET = {"chicken", "butterfly", "bird"}
_AQUATIC_SET = {"frog", "snake", "squid", "seal", "crab", "turtle"}
_SMALL_SET = {"cat", "dog", "rabbit", "monkey", "koala"}
_HOOFED_SET = {"sheep", "goat", "deer", "cow", "buffalo", "bull", "pig", "giraffe"}
_LARGE_SET = {"kangaroo", "hippo", "gorilla", "panda", "bear", "rhino", "tiger", "lion", "elephant"}


def _dispatch_animal_shape(surface, ix, iy, r, col, dark, light, animal, etype, tribe, is_boss):
    if is_boss or animal == "boss":
        _draw_boss_model(surface, ix, iy, r, col, dark, light, etype, tribe)
    elif animal in _AVIAN_SET:
        _draw_avian(surface, ix, iy, r, col, dark, light, animal)
    elif animal in _AQUATIC_SET:
        _draw_aquatic_reptile(surface, ix, iy, r, col, dark, light, animal)
    elif animal in _SMALL_SET:
        _draw_small_mammal(surface, ix, iy, r, col, dark, light, animal)
    elif animal in _HOOFED_SET:
        _draw_hoofed_animal(surface, ix, iy, r, col, dark, light, animal)
    elif animal in _LARGE_SET:
        _draw_large_beast(surface, ix, iy, r, col, dark, light, animal)
# ================= model_enemy_system.py (ส่วนที่ 12.1 / 12) =================
def _draw_chibi_2d_animal_body(surface, ix, iy, r, col, dark, light, animal, etype, tribe, is_boss, armor_buff, facing_dir=1, atk_prog=0.0):
    t_sec = pygame.time.get_ticks() / 1000.0
    bob = math.sin(t_sec * 8.5 + ix * 0.05) * 2.5
    x, y = ix, int(iy + bob)
    s = max(0.65, r / 20.0)
    d = 1 if facing_dir >= 0 else -1
    outline = GOLD_BRIGHT if armor_buff else (25, 28, 36)
    wag = math.sin(t_sec * 10.0 + ix) * 4.5 * s
    step = math.sin(t_sec * 11.0 + ix * 0.1) * 3.5 * s

    # คำนวณจังหวะอ้าปาก (0.0 -> 0.5 อ้าปากกว้าง, 0.5 -> 1.0 งับปิด)
    jaw_open = 0.0
    if atk_prog > 0.0:
        jaw_open = (atk_prog / 0.5) if atk_prog < 0.5 else max(0.0, (1.0 - atk_prog) / 0.5)

    # 1. เงาใต้ตัวสัตว์บนพื้น
    pygame.draw.ellipse(surface, (18, 22, 28), (int(ix - 19 * s), int(iy + 11 * s), int(38 * s), int(9 * s)))

    if "ufo" in etype or animal == "ufo":
        pygame.draw.ellipse(surface, CYAN, (ix - r // 2, y - r - 4, r, r // 2 + 8))
        pygame.draw.ellipse(surface, light, (ix - r - 12, y - 8, (r + 12) * 2, 20))
        pygame.draw.ellipse(surface, WHITE, (ix - r - 12, y - 8, (r + 12) * 2, 20), 2)
        return

    # 2. หางสัตว์ด้านหลัง
    if animal in ("rabbit", "sheep", "bear", "koala", "panda"):
        pygame.draw.circle(surface, WHITE if animal in ("rabbit", "sheep") else dark, (int(x - 16 * s * d), int(y + 4 * s)), int(5 * s))
    elif animal in ("dog", "wolf", "cat", "tiger", "lion", "kangaroo", "horse", "cow", "buffalo", "bull"):
        t_end = (int(x - 24 * s * d), int(y - 3 * s + wag)) if animal != "kangaroo" else (int(x - 26 * s * d), int(y + 10 * s))
        pygame.draw.line(surface, dark, (int(x - 13 * s * d), int(y + 4 * s)), t_end, max(2, int(3.5 * s)))
        if animal == "lion":
            pygame.draw.circle(surface, (195, 110, 35), t_end, int(4.5 * s))
    elif is_boss or animal == "boss":
        pygame.draw.polygon(surface, dark, [(int(x - 13 * s * d), int(y + 2 * s)), (int(x - 32 * s * d), int(y + 8 * s + wag)), (int(x - 14 * s * d), int(y + 11 * s))])

    # 3. ขาเตี้ยๆ ป้อมๆ
    if animal == "crab":
        for side in (-1, 1):
            for lx in (-10, -2, 6):
                pygame.draw.line(surface, dark, (int(x + lx * s), int(y + 4 * s)), (int(x + (lx + side * 6) * s), int(y + 13 * s)), max(2, int(2.5 * s)))
        pygame.draw.circle(surface, light, (int(x + 16 * s), int(y - 3 * s)), int(6 * s))
        pygame.draw.circle(surface, light, (int(x - 16 * s), int(y - 3 * s)), int(6 * s))
    elif animal == "squid":
        for tx in (-9, -3, 3, 9):
            pygame.draw.ellipse(surface, dark, (int(x + tx * s - 2 * s), int(y + 6 * s + (step if tx > 0 else -step)), int(5 * s), int(10 * s)))
    elif animal not in ("snake", "boss") and not is_boss:
        for lx, ly_off in [(-11, step), (-4, -step), (5, step), (11, -step)]:
            pygame.draw.rect(surface, dark, (int(x + lx * s - 2.5 * s), int(y + 5 * s + ly_off), int(5.5 * s), int(9 * s)), border_radius=2)

    # 4. ลำตัวทรงเตี้ยป้อม
    body_w = int(34 * s) if animal not in ("giraffe", "gorilla", "kangaroo") else int(28 * s)
    body_h = int(18 * s) if animal not in ("hippo", "elephant", "rhino", "gorilla") else int(22 * s)

    if animal == "turtle":
        pygame.draw.ellipse(surface, (65, 145, 75), (int(x - 17 * s), int(y - 11 * s), int(34 * s), int(21 * s)))
        pygame.draw.ellipse(surface, (215, 195, 120), (int(x - 18 * s), int(y + 3 * s), int(36 * s), int(6 * s)))
        pygame.draw.ellipse(surface, outline, (int(x - 17 * s), int(y - 11 * s), int(34 * s), int(21 * s)), 2)
    elif animal in ("snake", "boss") or is_boss:
        pygame.draw.ellipse(surface, col, (int(x - 19 * s), int(y - 3 * s), int(38 * s), int(14 * s)))
        pygame.draw.ellipse(surface, light, (int(x - 14 * s), int(y - 7 * s), int(26 * s), int(11 * s)))
        pygame.draw.ellipse(surface, outline, (int(x - 19 * s), int(y - 3 * s), int(38 * s), int(14 * s)), 2)
    else:
        pygame.draw.ellipse(surface, col, (int(x - body_w // 2), int(y - body_h // 2 + 2 * s), body_w, body_h))
        pygame.draw.ellipse(surface, outline, (int(x - body_w // 2), int(y - body_h // 2 + 2 * s), body_w, body_h), 2)
        if animal == "panda":
            pygame.draw.ellipse(surface, (35, 38, 45), (int(x - 6 * s), int(y - 5 * s), int(12 * s), int(15 * s)))
        elif animal == "sheep":
            for wx in (-10, -3, 4, 10):
                pygame.draw.circle(surface, light, (int(x + wx * s), int(y - 4 * s)), int(6 * s))

    # 5. ส่วนหัวและอวัยวะเด่น (ยกหัวขึ้นเล็กน้อยเวลาอ้าปาก)
    hx = int(x + 11 * s * d) if animal not in ("gorilla", "frog") else int(x + 5 * s * d)
    hy = int(y - 7 * s - jaw_open * 3.5 * s) if animal != "giraffe" else int(y - 18 * s)
    head_r = int(9.5 * s)

    if animal == "giraffe":
        pygame.draw.rect(surface, col, (int(x + 6 * s * d - 4 * s), int(y - 16 * s), int(8 * s), int(16 * s)), border_radius=3)
    elif animal == "lion":
        pygame.draw.circle(surface, (205, 115, 35), (hx, hy), int(13 * s))

    if animal == "rabbit":
        pygame.draw.ellipse(surface, col, (hx - int(6 * s), hy - int(22 * s), int(5 * s), int(15 * s)))
        pygame.draw.ellipse(surface, col, (hx + int(1 * s), hy - int(22 * s), int(5 * s), int(15 * s)))
    elif animal in ("cat", "tiger", "kangaroo", "horse"):
        pygame.draw.polygon(surface, col, [(hx - int(8 * s), hy - int(5 * s)), (hx - int(5 * s), hy - int(15 * s)), (hx - int(1 * s), hy - int(7 * s))])
        pygame.draw.polygon(surface, col, [(hx + int(8 * s), hy - int(5 * s)), (hx + int(5 * s), hy - int(15 * s)), (hx + int(1 * s), hy - int(7 * s))])
    elif animal in ("dog", "wolf", "goat", "sheep", "elephant", "koala"):
        ear_w = int(8 * s) if animal in ("elephant", "koala") else int(5 * s)
        ear_h = int(13 * s) if animal == "elephant" else int(10 * s)
        pygame.draw.ellipse(surface, dark, (hx - int(11 * s), hy - int(4 * s), ear_w, ear_h))
        pygame.draw.ellipse(surface, dark, (hx + int(5 * s), hy - int(4 * s), ear_w, ear_h))
    elif animal in ("cow", "buffalo", "bull", "deer") or tribe == "demon":
        horn_c = RED if tribe == "demon" else ((160, 110, 60) if animal == "deer" else (240, 235, 210))
        pygame.draw.arc(surface, horn_c, (hx - int(11 * s), hy - int(16 * s), int(22 * s), int(14 * s)), 3.14, 6.28, max(2, int(3 * s)))
    elif animal in ("butterfly", "bird"):
        flap = math.sin(t_sec * (28.0 if atk_prog > 0 else 16.0)) * (7 if atk_prog > 0 else 4) * s
        pygame.draw.ellipse(surface, light, (int(x - 14 * s), int(y - 14 * s + flap), int(16 * s), int(11 * s)))
        pygame.draw.ellipse(surface, light, (int(x - 4 * s), int(y - 16 * s - flap), int(16 * s), int(11 * s)))

    pygame.draw.circle(surface, col, (hx, hy), head_r)
    pygame.draw.circle(surface, outline, (hx, hy), head_r, 2)

    # วาดปากอ้ากว้าง + เขี้ยวขาวบน-ล่าง บนหน้าสัตว์เวลาโจมตี (หมา, แมวน้ำ, เสือ, สิงโต, หมี, งู, แมว)
    if jaw_open > 0.08 and animal in ("dog", "wolf", "seal", "tiger", "lion", "bear", "snake", "cat", "frog", "hippo"):
        m_w = int(11 * s * jaw_open)
        m_h = int(9 * s * jaw_open)
        mx = hx + int(5 * s * d) - (m_w if d < 0 else 0)
        my = hy + int(1 * s)
        pygame.draw.ellipse(surface, (140, 20, 35), (mx, my, max(4, m_w), max(4, m_h)))
        pygame.draw.ellipse(surface, outline, (mx, my, max(4, m_w), max(4, m_h)), 1)
        # เขี้ยวบน-ล่างในปาก
        fang_x = hx + int(8 * s * d)
        pygame.draw.polygon(surface, WHITE, [(fang_x - 2 * d, my + 1), (fang_x + 2 * d, my + 1), (fang_x, my + max(3, m_h // 2))])
        pygame.draw.polygon(surface, WHITE, [(fang_x - 2 * d, my + m_h - 1), (fang_x + 2 * d, my + m_h - 1), (fang_x, my + max(2, m_h // 2))])

    # แขน/มือยกขึ้นง้างตบสำหรับ หมี / กอริลล่า / จิงโจ้
    if atk_prog > 0.0 and animal in ("bear", "gorilla", "kangaroo", "monkey"):
        arm_lift = math.sin(atk_prog * math.pi) * 12 * s
        paw_x = int(x + (12 + atk_prog * 8) * s * d)
        paw_y = int(y - 4 * s - arm_lift)
        pygame.draw.circle(surface, dark, (paw_x, paw_y), int(6.5 * s))
        pygame.draw.circle(surface, WHITE, (paw_x, paw_y), int(6.5 * s), 2)

    if animal in ("chicken", "bird"):
        pygame.draw.polygon(surface, YELLOW, [(hx + int(8 * s * d), hy - int(2 * s)), (hx + int(15 * s * d), hy + int(1 * s)), (hx + int(8 * s * d), hy + int(4 * s))])
        if animal == "chicken":
            pygame.draw.circle(surface, RED, (hx, hy - int(10 * s)), int(3.5 * s))

    # 6. ดวงตา
    eye_col = CYAN if tribe == "ai" else (RED if tribe in ("demon", "aku", "zombie") or is_boss else WHITE)
    pygame.draw.circle(surface, eye_col, (hx + int(2 * s * d), hy - int(2 * s)), max(2, int(2.6 * s)))
    pygame.draw.circle(surface, BLACK, (hx + int(3 * s * d), hy - int(2 * s)), max(1, int(1.4 * s)))

# ================= model_enemy_system.py (ส่วนที่ 12.2 / 12) =================
def _draw_animal_attack_vfx(surface, ix, iy, r, animal, ang, prog, col, light, is_boss):
    if prog <= 0.0:
        return
    ux, uy = math.cos(ang), math.sin(ang)
    px, py = -uy, ux
    hit_dist = r + 14 + math.sin(prog * math.pi) * 14
    hx = ix + ux * hit_dist
    hy = iy + uy * hit_dist
    alpha_fade = 1.0 - prog

    # 1. หมี: ใช้มือตบ -> รอยกรงเล็บ 3 เส้น
    if animal == "bear":
        swipe_prog = min(1.0, prog * 1.4)
        for claw_i in (-1, 0, 1):
            offset_p = claw_i * 12.0
            sx = hx - px * 20.0 + px * offset_p - ux * 8.0
            sy = hy - py * 20.0 + py * offset_p - uy * 8.0
            ex = sx + (px * 40.0 + ux * 18.0) * swipe_prog
            ey = sy + (py * 40.0 + uy * 18.0) * swipe_prog
            w_line = max(2, int((6 if claw_i == 0 else 4) * alpha_fade))
            pygame.draw.line(surface, WHITE, (int(sx), int(sy)), (int(ex), int(ey)), w_line)
            pygame.draw.line(surface, YELLOW, (int(sx), int(sy)), (int(ex), int(ey)), max(1, w_line - 2))

    # 2. สายกัด / ขย้ำ (หมา, แมวน้ำ, งู, กบ, เสือ, แมว) -> อ้าปากกว้างช่วงแรก แล้วงับเขี้ยวเข้าหากัน
    elif animal in ("dog", "seal", "snake", "frog", "tiger", "cat"):
        jaw_gap = max(2.0, (1.0 - prog) * 24.0)
        for sign in (-1, 1):
            jx = hx + px * (jaw_gap * sign)
            jy = hy + py * (jaw_gap * sign)
            for f_off in (-11, 0, 11):
                bx = jx + px * f_off - ux * 8 * sign
                by = jy + py * f_off - uy * 8 * sign
                tip_x = hx + px * f_off + ux * 5
                tip_y = hy + py * f_off + uy * 5
                pygame.draw.polygon(surface, WHITE, [(bx - px * 4, by - py * 4), (bx + px * 4, by + py * 4), (tip_x, tip_y)])

    # 3. สายทุบพื้น / ต่อยหมัด (กอริลล่า, จิงโจ้, ลิง)
    elif animal in ("gorilla", "kangaroo", "monkey"):
        if animal == "gorilla":
            slam_r = int(18 + prog * 42)
            pygame.draw.circle(surface, ORANGE, (int(hx), int(hy)), slam_r, max(2, int(6 * alpha_fade)))
            pygame.draw.circle(surface, YELLOW, (int(hx), int(hy)), int(slam_r * 0.65), max(1, int(4 * alpha_fade)))
        else:
            punch_off = math.sin(prog * math.pi * 2) * 9
            fx, fy = int(hx + px * punch_off), int(hy + py * punch_off)
            pygame.draw.circle(surface, light, (fx, fy), 12)
            pygame.draw.circle(surface, WHITE, (fx, fy), 12, 2)
            pygame.draw.arc(surface, YELLOW, (fx - 18, fy - 18, 36, 36), -ang - 0.9, -ang + 0.9, 4)

    # 4. สายหัวขวิด / พุ่งชน (สิงโต, หมาป่า, กระต่าย, แรด, กระทิง, วัว, ควาย, ช้าง, กวาง, แพะ, หมู, แกะ)
    elif animal in ("lion", "wolf", "rabbit", "rhino", "bull", "cow", "buffalo", "elephant", "deer", "goat", "pig", "sheep"):
        arc_r = int(r + 18 + prog * 18)
        rect = pygame.Rect(int(ix - arc_r), int(iy - arc_r), arc_r * 2, arc_r * 2)
        head_col = GOLD_BRIGHT if animal == "lion" else (CYAN if animal == "wolf" else YELLOW)
        pygame.draw.arc(surface, WHITE, rect, -ang - 0.75, -ang + 0.75, max(2, int(7 * alpha_fade)))
        pygame.draw.arc(surface, head_col, rect, -ang - 0.55, -ang + 0.55, max(1, int(5 * alpha_fade)))

    # 5. สายปีกพัดลม / พ่นคลื่น (ผีเสื้อ, นก, ไก่, บอส)
    else:
        for w_i in range(2):
            wave_d = r + 14 + (prog * 32) + (w_i * 14)
            wx, wy = int(ix + ux * wave_d), int(iy + uy * wave_d)
            w_r = 22 + w_i * 7
            rect = pygame.Rect(wx - w_r, wy - w_r, w_r * 2, w_r * 2)
            w_col = CYAN if animal == "butterfly" else (ORANGE if is_boss else WHITE)
            pygame.draw.arc(surface, w_col, rect, -ang - 0.85, -ang + 0.85, max(2, int(5 * alpha_fade)))


def draw_enemy_model(surface, enemy):
    for exp in getattr(enemy, "explosions", []):
        c_exp = exp.get("col", ORANGE)
        pygame.draw.circle(surface, c_exp, (int(exp["x"]), int(exp["y"])), int(exp["r"]), 4)
        pygame.draw.circle(surface, WHITE, (int(exp["x"]), int(exp["y"])), int(exp["r"] * 0.65), 2)

    for b in getattr(enemy, "bullets", []):
        b.draw(surface)

    if getattr(enemy, "is_stealthed", False):
        return

    ix, iy = int(enemy.x), int(enemy.y)
    r = enemy.radius

    if getattr(enemy, "is_burrowing", False):
        pygame.draw.ellipse(surface, (55, 35, 70), (ix - r, iy + r // 2, r * 2, r // 2))
        return

    if getattr(enemy, "immortal_timer", 0.0) > 0:
        pygame.draw.circle(surface, CYAN, (ix, iy), r + 6, 3)

    col = enemy.color
    dark = _shade_color(col, 0.68)
    light = _shade_color(col, 1.25)
    tribe = getattr(enemy, "tribe", "white")
    animal = getattr(enemy, "animal", "chicken")
    etype = getattr(enemy, "etype", "")
    is_boss = getattr(enemy, "is_boss", False)
    armor_buff = getattr(enemy, "armor_buff_timer", 0.0) > 0

    atk_t = getattr(enemy, "atk_anim_timer", 0.0)
    atk_max = max(0.01, getattr(enemy, "atk_anim_max", 0.55))
    atk_ang = getattr(enemy, "atk_angle", 0.0)
    facing_dir = 1 if math.cos(atk_ang) >= 0 else -1
    draw_x, draw_y = ix, iy
    atk_prog = 0.0

    if atk_t > 0:
        atk_prog = 1.0 - (atk_t / atk_max)
        # จังหวะ 0.0-0.35 ถอยหลังง้างท่า -> จังหวะ 0.35-1.0 พุ่งไปข้างหน้า
        if atk_prog < 0.35:
            pull_back = -math.sin((atk_prog / 0.35) * math.pi) * 8.0
            draw_x = int(ix + math.cos(atk_ang) * pull_back)
            draw_y = int(iy + math.sin(atk_ang) * pull_back)
        else:
            rush = math.sin(((atk_prog - 0.35) / 0.65) * math.pi)
            lunge = rush * (24.0 if animal in ("lion", "dog", "wolf", "rhino", "bull") else 16.0)
            draw_x = int(ix + math.cos(atk_ang) * lunge)
            draw_y = int(iy + math.sin(atk_ang) * lunge)
            if animal in ("rabbit", "kangaroo", "frog", "gorilla"):
                draw_y -= int(rush * 18.0)

    _draw_chibi_2d_animal_body(surface, draw_x, draw_y, r, col, dark, light, animal, etype, tribe, is_boss, armor_buff, facing_dir, atk_prog)

    if atk_prog > 0.25:
        _draw_animal_attack_vfx(surface, draw_x, draw_y, r, animal, atk_ang, (atk_prog - 0.25) / 0.75, col, light, is_boss)

    _draw_enemy_bars(surface, ix, iy, r, enemy)



