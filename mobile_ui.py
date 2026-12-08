# ================= mobile_ui.py (ส่วนที่ 1 / 20) =================
import pygame
import math
from settings import *

SCALE = globals().get("SCALE", 40)
WHITE = globals().get("WHITE", (255, 255, 255))
BLACK = globals().get("BLACK", (0, 0, 0))
GRAY = globals().get("GRAY", (130, 135, 145))
RED = globals().get("RED", (240, 65, 65))
GREEN = globals().get("GREEN", (65, 225, 110))
BLUE = globals().get("BLUE", (65, 140, 250))
YELLOW = globals().get("YELLOW", (255, 215, 60))
CYAN = globals().get("CYAN", (55, 230, 250))
ORANGE = globals().get("ORANGE", (255, 145, 45))
PURPLE = globals().get("PURPLE", (185, 85, 255))
GOLD_BRIGHT = (255, 225, 105)
# ================= mobile_ui.py (ส่วนที่ 2 / 20) =================
HERO_SKILL_THEMES = {
    "KAELEN": {"AA": ORANGE, "Z": GREEN, "X": ORANGE, "C": PURPLE, "V": YELLOW},
    "SHINOBI": {"AA": CYAN, "Z": CYAN, "X": ORANGE, "C": PURPLE, "V": YELLOW},
    "SHADOW": {"AA": PURPLE, "Z": CYAN, "X": ORANGE, "C": RED, "V": YELLOW},
    "BRAWLER": {"AA": ORANGE, "Z": PURPLE, "X": CYAN, "C": BLUE, "V": YELLOW},
    "HYDRO": {"AA": BLUE, "Z": CYAN, "X": BLUE, "C": GREEN, "V": YELLOW},
    "ARCHER": {"AA": GREEN, "Z": ORANGE, "X": CYAN, "C": BLUE, "V": YELLOW},
    "SNIPER": {"AA": RED, "Z": RED, "X": WHITE, "C": GREEN, "V": ORANGE},
    "PYRO": {"AA": ORANGE, "Z": ORANGE, "X": RED, "C": PURPLE, "V": YELLOW},
    "AQUA": {"AA": CYAN, "Z": CYAN, "X": BLUE, "C": GREEN, "V": YELLOW},
    "WUKONG": {"AA": YELLOW, "Z": RED, "X": YELLOW, "C": PURPLE, "V": ORANGE},
    "LANCER": {"AA": CYAN, "Z": YELLOW, "X": CYAN, "C": ORANGE, "V": RED},
    "DRAKE": {"AA": ORANGE, "Z": ORANGE, "X": PURPLE, "C": CYAN, "V": YELLOW},
    "GAJA": {"AA": YELLOW, "Z": YELLOW, "X": ORANGE, "C": PURPLE, "V": CYAN},
    "MONK": {"AA": YELLOW, "Z": ORANGE, "X": CYAN, "C": YELLOW, "V": PURPLE},
    "GATLING": {"AA": RED, "Z": CYAN, "X": RED, "C": ORANGE, "V": YELLOW},
    "BOMBER": {"AA": ORANGE, "Z": YELLOW, "X": CYAN, "C": ORANGE, "V": RED},
    "TITAN": {"AA": GOLD_BRIGHT, "Z": YELLOW, "X": ORANGE, "C": PURPLE, "V": RED},
    "REAPER": {"AA": PURPLE, "Z": RED, "X": PURPLE, "C": CYAN, "V": YELLOW},
    "VIPER": {"AA": GREEN, "Z": GREEN, "X": CYAN, "C": YELLOW, "V": GOLD_BRIGHT},
    "CHAIN": {"AA": GOLD_BRIGHT, "Z": YELLOW, "X": CYAN, "C": ORANGE, "V": RED},
    "EARTH": {"AA": ORANGE, "Z": ORANGE, "X": ORANGE, "C": YELLOW, "V": RED},
    "FROST": {"AA": CYAN, "Z": CYAN, "X": CYAN, "C": BLUE, "V": GOLD_BRIGHT},
    "BOOMERANG": {"AA": GOLD_BRIGHT, "Z": YELLOW, "X": ORANGE, "C": CYAN, "V": RED},
    "LINKER": {"AA": PURPLE, "Z": PURPLE, "X": GREEN, "C": YELLOW, "V": RED},
    "ASSASSIN": {"AA": PURPLE, "Z": PURPLE, "X": CYAN, "C": GREEN, "V": RED},
    "FENRIR": {"AA": CYAN, "Z": CYAN, "X": GOLD_BRIGHT, "C": YELLOW, "V": GOLD_BRIGHT},
    "ECLIPSE": {"AA": ORANGE, "Z": GOLD_BRIGHT, "X": ORANGE, "C": PURPLE, "V": GOLD_BRIGHT},
    "BEHEMOTH": {"AA": GOLD_BRIGHT, "Z": GOLD_BRIGHT, "X": ORANGE, "C": GREEN, "V": RED},
    "PORTAL": {"AA": CYAN, "Z": CYAN, "X": ORANGE, "C": PURPLE, "V": GOLD_BRIGHT},
    "RAVEN": {"AA": PURPLE, "Z": PURPLE, "X": PURPLE, "C": GOLD_BRIGHT, "V": GOLD_BRIGHT},
}


# ================= mobile_ui.py (ส่วนที่ 3 / 20) =================
def _draw_glow_line(surface, col, p1, p2, w=3):
    pygame.draw.line(surface, tuple(max(30, c // 2) for c in col[:3]), p1, p2, w + 3)
    pygame.draw.line(surface, col, p1, p2, w)
    pygame.draw.line(surface, WHITE, p1, p2, max(1, w - 2))


def _draw_sword_icon(surface, cx, cy, col, angle=-0.75, scale=1.0):
    ca, sa = math.cos(angle), math.sin(angle)
    pa, psa = math.cos(angle + 1.57), math.sin(angle + 1.57)
    hx, hy = cx - ca * 7 * scale, cy - sa * 7 * scale
    tip = (cx + ca * 15 * scale, cy + sa * 15 * scale)
    hilt = (hx, hy)
    pommel = (cx - ca * 13 * scale, cy - sa * 13 * scale)
    g1 = (hx + pa * 6 * scale, hy + psa * 6 * scale)
    g2 = (hx - pa * 6 * scale, hy - psa * 6 * scale)
    _draw_glow_line(surface, col, hilt, tip, 4)
    pygame.draw.line(surface, GOLD_BRIGHT, g1, g2, 3)
    pygame.draw.line(surface, (180, 130, 70), pommel, hilt, 3)


def _draw_bow_icon(surface, cx, cy, col, scale=1.0):
    r = int(13 * scale)
    rect = pygame.Rect(cx - r, cy - r, r * 2, r * 2)
    pygame.draw.arc(surface, col, rect, -1.1, 1.1, 3)
    pygame.draw.line(surface, WHITE, (cx + int(r * 0.45), cy - int(r * 0.88)), (cx + int(r * 0.45), cy + int(r * 0.88)),
                     1)
    _draw_glow_line(surface, col, (cx - 12, cy), (cx + 14, cy), 2)
    pygame.draw.polygon(surface, WHITE, [(cx + 16, cy), (cx + 10, cy - 4), (cx + 10, cy + 4)])


def _draw_gun_icon(surface, cx, cy, col, is_sniper=False):
    w = 24 if is_sniper else 20
    pygame.draw.rect(surface, col, (cx - w // 2, cy - 4, w, 6), border_radius=2)
    pygame.draw.rect(surface, WHITE, (cx - w // 2, cy - 4, w, 6), 1, border_radius=2)
    pygame.draw.polygon(surface, (150, 155, 165),
                        [(cx - w // 2 + 2, cy + 2), (cx - w // 2 + 7, cy + 2), (cx - w // 2 + 4, cy + 10),
                         (cx - w // 2 - 1, cy + 10)])
    if is_sniper:
        pygame.draw.rect(surface, CYAN, (cx - 5, cy - 9, 10, 4), border_radius=1)


def _draw_shuriken_icon(surface, cx, cy, col, r=13):
    pts = []
    for i in range(8):
        ang = i * (math.pi / 4.0)
        rad = r if i % 2 == 0 else r * 0.36
        pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
    pygame.draw.polygon(surface, col, pts)
    pygame.draw.polygon(surface, WHITE, pts, 1)
    pygame.draw.circle(surface, BLACK, (cx, cy), 3)


def _draw_flame_icon(surface, cx, cy, col):
    outer = [(cx, cy - 15), (cx + 11, cy - 2), (cx + 8, cy + 11), (cx, cy + 14), (cx - 8, cy + 11), (cx - 11, cy - 2)]
    inner = [(cx, cy - 7), (cx + 5, cy + 2), (cx, cy + 10), (cx - 5, cy + 2)]
    pygame.draw.polygon(surface, col, outer)
    pygame.draw.polygon(surface, WHITE, outer, 1)
    pygame.draw.polygon(surface, YELLOW, inner)


def _draw_water_icon(surface, cx, cy, col):
    drop = [(cx, cy - 14), (cx + 10, cy + 2), (cx + 7, cy + 11), (cx, cy + 14), (cx - 7, cy + 11), (cx - 10, cy + 2)]
    pygame.draw.polygon(surface, col, drop)
    pygame.draw.polygon(surface, WHITE, drop, 1)
    pygame.draw.arc(surface, WHITE, (cx - 5, cy, 8, 8), 2.5, 4.5, 2)


def _draw_shield_icon(surface, cx, cy, col):
    pts = [(cx - 11, cy - 11), (cx + 11, cy - 11), (cx + 11, cy + 2), (cx, cy + 14), (cx - 11, cy + 2)]
    pygame.draw.polygon(surface, col, pts)
    pygame.draw.polygon(surface, WHITE, pts, 2)
    pygame.draw.line(surface, WHITE, (cx, cy - 7), (cx, cy + 9), 2)
    pygame.draw.line(surface, WHITE, (cx - 6, cy - 1), (cx + 6, cy - 1), 2)


def _draw_fist_icon(surface, cx, cy, col):
    pygame.draw.rect(surface, col, (cx - 10, cy - 8, 20, 16), border_radius=5)
    pygame.draw.rect(surface, WHITE, (cx - 10, cy - 8, 20, 16), 2, border_radius=5)
    for ox in (-5, 0, 5):
        pygame.draw.line(surface, BLACK, (cx + ox, cy - 8), (cx + ox, cy - 1), 2)


# ================= mobile_ui.py (ส่วนที่ 4 / 20) =================
def _draw_bomb_icon(surface, cx, cy, col, is_mine=False):
    if is_mine:
        pygame.draw.ellipse(surface, (55, 60, 72), (cx - 13, cy - 4, 26, 14))
        pygame.draw.ellipse(surface, col, (cx - 13, cy - 4, 26, 14), 2)
        pygame.draw.circle(surface, RED, (cx, cy + 2), 4)
        pygame.draw.circle(surface, YELLOW, (cx, cy + 2), 2)
    else:
        pygame.draw.circle(surface, (40, 44, 54), (cx - 1, cy + 3), 10)
        pygame.draw.circle(surface, col, (cx - 1, cy + 3), 10, 2)
        pygame.draw.line(surface, GOLD_BRIGHT, (cx + 5, cy - 5), (cx + 11, cy - 11), 2)
        pygame.draw.circle(surface, YELLOW, (cx + 12, cy - 12), 4)
        pygame.draw.circle(surface, WHITE, (cx + 12, cy - 12), 2)


def _draw_hammer_icon(surface, cx, cy, col):
    pygame.draw.line(surface, (180, 130, 75), (cx - 9, cy + 12), (cx + 7, cy - 6), 4)
    head_pts = [(cx - 3, cy - 13), (cx + 13, cy + 1), (cx + 7, cy + 7), (cx - 9, cy - 7)]
    pygame.draw.polygon(surface, col, head_pts)
    pygame.draw.polygon(surface, WHITE, head_pts, 2)


def _draw_scythe_icon(surface, cx, cy, col, twin=False):
    if twin:
        for s in (-1, 1):
            bx = cx + s * 6
            pygame.draw.line(surface, (160, 170, 185), (bx - s * 4, cy + 12), (bx + s * 2, cy - 6), 3)
            arc_r = pygame.Rect(bx - 10, cy - 14, 20, 16)
            pygame.draw.arc(surface, col, arc_r, 0.2 if s == 1 else 1.4, 2.8 if s == 1 else 4.2, 3)
    else:
        pygame.draw.line(surface, (150, 140, 170), (cx - 10, cy + 13), (cx + 8, cy - 9), 3)
        blade = [(cx + 8, cy - 9), (cx - 2, cy - 15), (cx - 13, cy - 7), (cx - 3, cy - 10)]
        pygame.draw.polygon(surface, col, blade)
        pygame.draw.lines(surface, WHITE, False, [(cx - 13, cy - 7), (cx - 2, cy - 15), (cx + 8, cy - 9)], 2)


def _draw_chain_icon(surface, cx, cy, col):
    for off_x, off_y, ang in [(-6, 5, -0.7), (0, 0, -0.7), (6, -5, -0.7)]:
        rx, ry = cx + off_x, cy + off_y
        pygame.draw.circle(surface, col, (rx, ry), 6, 2)
        pygame.draw.circle(surface, WHITE, (rx, ry), 3, 1)


# ================= mobile_ui.py (ส่วนที่ 5 / 20) =================
def _draw_hero_1_to_9_icon(surface, hero_name, key_str, cx, cy, col):
    if hero_name == "KAELEN":
        if key_str == "AA":
            _draw_sword_icon(surface, cx, cy, col)
        elif key_str == "Z":
            pygame.draw.circle(surface, col, (cx, cy), 12, 3)
            _draw_sword_icon(surface, cx, cy, WHITE, -0.4, 0.8)
        elif key_str == "X":
            pygame.draw.arc(surface, col, (cx - 14, cy - 14, 28, 28), -1.2, 1.2, 5)
            pygame.draw.arc(surface, WHITE, (cx - 14, cy - 14, 28, 28), -1.0, 1.0, 2)
        elif key_str == "C":
            _draw_glow_line(surface, col, (cx - 12, cy + 6), (cx + 12, cy - 6), 4)
            pygame.draw.polygon(surface, WHITE, [(cx + 15, cy - 8), (cx + 5, cy - 9), (cx + 10, cy)])
        elif key_str == "V":
            _draw_sword_icon(surface, cx, cy - 2, col, 1.57, 1.05)
            pygame.draw.ellipse(surface, col, (cx - 14, cy + 6, 28, 8), 2)
        return True

    if hero_name == "SHINOBI":
        if key_str == "AA":
            _draw_shuriken_icon(surface, cx, cy, col, 12)
        elif key_str == "Z":
            for dy in (-7, 0, 7):
                _draw_glow_line(surface, col, (cx - 12, cy + dy), (cx + 12, cy + dy), 2)
        elif key_str == "X":
            _draw_sword_icon(surface, cx, cy, col, -0.75, 0.9)
            pygame.draw.circle(surface, YELLOW, (cx + 9, cy - 9), 4)
        elif key_str == "C":
            pygame.draw.circle(surface, GRAY, (cx - 3, cy + 2), 9)
            pygame.draw.circle(surface, col, (cx + 5, cy - 3), 8, 2)
        elif key_str == "V":
            _draw_shuriken_icon(surface, cx, cy, col, 15)
            pygame.draw.circle(surface, WHITE, (cx, cy), 16, 1)
        return True

    if hero_name == "SHADOW":
        if key_str == "AA":
            _draw_sword_icon(surface, cx, cy, col, -0.6, 0.95)
        elif key_str == "Z":
            pygame.draw.circle(surface, GRAY, (cx - 7, cy), 7, 2)
            _draw_glow_line(surface, col, (cx - 2, cy), (cx + 12, cy), 3)
            pygame.draw.circle(surface, col, (cx + 9, cy), 6)
        elif key_str == "X":
            _draw_glow_line(surface, col, (cx - 12, cy + 10), (cx + 12, cy - 10), 4)
        elif key_str == "C":
            for a in (-0.5, 0.0, 0.5):
                _draw_glow_line(surface, col, (cx - 10, cy), (cx + math.cos(a) * 14, cy + math.sin(a) * 14), 3)
        elif key_str == "V":
            pts = []
            for i in range(5):
                a = -1.57 + i * (4 * math.pi / 5)
                pts.append((cx + math.cos(a) * 14, cy + math.sin(a) * 14))
            pygame.draw.lines(surface, col, True, pts, 2)
            pygame.draw.circle(surface, WHITE, (cx, cy), 15, 1)
        return True

    if hero_name == "BRAWLER":
        if key_str == "AA":
            _draw_fist_icon(surface, cx, cy, col)
        elif key_str == "Z":
            _draw_fist_icon(surface, cx - 4, cy + 2, col)
            _draw_fist_icon(surface, cx + 5, cy - 3, YELLOW)
        elif key_str == "X":
            pygame.draw.arc(surface, col, (cx - 10, cy - 12, 22, 24), -1.2, 1.2, 4)
            _draw_glow_line(surface, WHITE, (cx - 10, cy), (cx + 8, cy), 3)
        elif key_str == "C":
            _draw_fist_icon(surface, cx, cy + 2, col)
            pygame.draw.polygon(surface, WHITE, [(cx, cy - 15), (cx - 6, cy - 8), (cx + 6, cy - 8)])
        elif key_str == "V":
            _draw_fist_icon(surface, cx - 2, cy, col)
            pygame.draw.circle(surface, WHITE, (cx, cy), 15, 2)
        return True

    if hero_name in ("HYDRO", "AQUA"):
        if key_str == "AA":
            _draw_water_icon(surface, cx, cy, col)
        elif key_str == "Z":
            pygame.draw.arc(surface, col, (cx - 14, cy - 8, 28, 16), 0, 3.14, 3)
            pygame.draw.arc(surface, WHITE, (cx - 14, cy, 28, 16), 3.14, 6.28, 3)
        elif key_str == "X":
            pygame.draw.circle(surface, col, (cx, cy), 12, 2)
            pygame.draw.circle(surface, WHITE, (cx, cy), 6, 2)
        elif key_str == "C":
            if hero_name == "HYDRO":
                _draw_shield_icon(surface, cx, cy, col)
            else:
                pygame.draw.arc(surface, col, (cx - 15, cy - 13, 30, 26), 0.2, 2.9, 5)
        elif key_str == "V":
            _draw_water_icon(surface, cx, cy, col)
            pygame.draw.circle(surface, YELLOW, (cx, cy), 15, 2)
        return True

    if hero_name == "ARCHER":
        if key_str == "AA":
            _draw_bow_icon(surface, cx, cy, col)
        elif key_str == "Z":
            # ยิงธนูกระจายรอบทิศทาง 5 แฉกเรืองแสง
            pygame.draw.circle(surface, col, (cx, cy), 4)
            for i in range(5):
                a = -1.57 + i * (2 * math.pi / 5)
                tx, ty = cx + math.cos(a) * 14, cy + math.sin(a) * 14
                _draw_glow_line(surface, col, (cx, cy), (tx, ty), 2)
                pygame.draw.circle(surface, WHITE, (int(tx), int(ty)), 2)
        elif key_str == "X":
            # ศรทะลวงเวหา + แตกออกทำมุม 90 องศา
            _draw_glow_line(surface, col, (cx - 14, cy), (cx + 4, cy), 4)
            _draw_glow_line(surface, WHITE, (cx + 2, cy), (cx + 13, cy - 11), 3)
            _draw_glow_line(surface, WHITE, (cx + 2, cy), (cx + 13, cy + 11), 3)
        elif key_str == "C":
            # ฝนธนูถล่มฟ้าลงในวงเป้าหมาย
            pygame.draw.ellipse(surface, col, (cx - 13, cy + 5, 26, 8), 2)
            for ox, oy in [(-6, -12), (0, -15), (6, -11)]:
                _draw_glow_line(surface, col, (cx + ox, cy + oy), (cx + ox, cy + oy + 14), 2)
                pygame.draw.polygon(surface, WHITE, [(cx + ox, cy + oy + 17), (cx + ox - 3, cy + oy + 12), (cx + ox + 3, cy + oy + 12)])
        elif key_str == "V":
            # ฝนศรพิพากษา: ลูกศรทอง 3 ดอกพุ่งหล่นลงมาจากฟ้าพร้อมวงระเบิด
            pygame.draw.arc(surface, GOLD_BRIGHT, (cx - 14, cy - 15, 28, 12), 0.2, 2.94, 2)
            for ox, top_y, bot_y in [(-8, -9, 8), (0, -13, 12), (8, -8, 9)]:
                _draw_glow_line(surface, col, (cx + ox, cy + top_y), (cx + ox, cy + bot_y), 3)
                pygame.draw.polygon(surface, WHITE, [
                    (cx + ox, cy + bot_y + 5),
                    (cx + ox - 4, cy + bot_y - 1),
                    (cx + ox + 4, cy + bot_y - 1)
                ])
            pygame.draw.ellipse(surface, CYAN, (cx - 13, cy + 8, 26, 7), 2)
        return True

    if hero_name == "SNIPER":
        if key_str == "AA":
            _draw_gun_icon(surface, cx, cy, col, True)
        elif key_str == "Z":
            pygame.draw.circle(surface, col, (cx, cy), 11, 2)
            pygame.draw.circle(surface, YELLOW, (cx, cy), 4)
        elif key_str == "X":
            pygame.draw.circle(surface, col, (cx, cy), 13, 2)
            pygame.draw.line(surface, RED, (cx - 16, cy), (cx + 16, cy), 2)
            pygame.draw.line(surface, RED, (cx, cy - 16), (cx, cy + 16), 2)
        elif key_str == "C":
            _draw_glow_line(surface, col, (cx - 12, cy + 6), (cx + 12, cy - 6), 3)
        elif key_str == "V":
            _draw_flame_icon(surface, cx, cy, col)
        return True

    if hero_name == "PYRO":
        if key_str == "AA":
            _draw_flame_icon(surface, cx, cy, col)
        elif key_str == "Z":
            pygame.draw.circle(surface, col, (cx, cy), 13, 3)
            _draw_flame_icon(surface, cx, cy, YELLOW)
        elif key_str == "X":
            for dy in (-7, 0, 7):
                pygame.draw.circle(surface, col, (cx + 6, cy + dy), 4)
                pygame.draw.line(surface, YELLOW, (cx - 10, cy), (cx + 4, cy + dy), 2)
        elif key_str == "C":
            pygame.draw.ellipse(surface, col, (cx - 14, cy - 7, 28, 16))
            pygame.draw.ellipse(surface, YELLOW, (cx - 9, cy - 4, 18, 10), 2)
        elif key_str == "V":
            pygame.draw.circle(surface, col, (cx + 3, cy + 3), 10)
            _draw_glow_line(surface, YELLOW, (cx - 13, cy - 13), (cx + 1, cy + 1), 4)
        return True

    return False


# ================= mobile_ui.py (ส่วนที่ 6 / 20) =================
def _draw_skill_custom_icon(surface, hero_name, key_str, cx, cy, col):
    if _draw_hero_1_to_9_icon(surface, hero_name, key_str, cx, cy, col):
        return

    if hero_name == "WUKONG":
        if key_str in ("AA", "Z"):
            _draw_glow_line(surface, col, (cx - 13, cy + 11), (cx + 13, cy - 11), 4)
        elif key_str == "X":
            _draw_glow_line(surface, col, (cx, cy - 14), (cx, cy + 12), 6)
            pygame.draw.ellipse(surface, WHITE, (cx - 13, cy + 7, 26, 8), 2)
        elif key_str == "C":
            pygame.draw.circle(surface, col, (cx, cy), 13, 3)
            pygame.draw.circle(surface, WHITE, (cx, cy), 5)
        elif key_str == "V":
            pygame.draw.circle(surface, col, (cx, cy), 14, 3)
            _draw_glow_line(surface, WHITE, (cx - 14, cy), (cx + 14, cy), 3)

    elif hero_name == "LANCER":
        if key_str in ("AA", "X"):
            _draw_glow_line(surface, col, (cx - 13, cy + 11), (cx + 11, cy - 11), 3)
            pygame.draw.polygon(surface, WHITE, [(cx + 15, cy - 15), (cx + 7, cy - 12), (cx + 12, cy - 7)])
        elif key_str == "Z":
            pygame.draw.circle(surface, col, (cx, cy), 13, 3)
        elif key_str == "C":
            for dy in (-6, 0, 6):
                _draw_glow_line(surface, col, (cx - 11, cy + dy), (cx + 13, cy + dy), 2)
        elif key_str == "V":
            _draw_glow_line(surface, col, (cx, cy - 14), (cx, cy + 12), 3)
            pygame.draw.ellipse(surface, WHITE, (cx - 14, cy + 6, 28, 8), 2)

    elif hero_name == "DRAKE":
        if key_str == "AA":
            _draw_sword_icon(surface, cx, cy, col)
        elif key_str in ("Z", "C", "V"):
            _draw_shield_icon(surface, cx, cy, col)
            if key_str == "V":
                pygame.draw.circle(surface, GOLD_BRIGHT, (cx, cy), 16, 2)
        elif key_str == "X":
            pygame.draw.rect(surface, col, (cx - 13, cy - 8, 26, 16), border_radius=4)
            pygame.draw.rect(surface, WHITE, (cx - 13, cy - 8, 26, 16), 2, border_radius=4)

    elif hero_name == "GAJA":
        if key_str == "AA":
            _draw_hammer_icon(surface, cx, cy, col)
        elif key_str == "Z":
            _draw_glow_line(surface, col, (cx - 13, cy), (cx + 13, cy), 4)
        elif key_str == "X":
            pygame.draw.arc(surface, WHITE, (cx - 13, cy - 10, 14, 20), 1.5, 4.7, 3)
            pygame.draw.arc(surface, WHITE, (cx - 1, cy - 10, 14, 20), -1.6, 1.6, 3)
        elif key_str == "C":
            _draw_chain_icon(surface, cx, cy, col)
        elif key_str == "V":
            pygame.draw.circle(surface, col, (cx, cy + 2), 11)
            pygame.draw.circle(surface, WHITE, (cx, cy + 2), 11, 2)

    elif hero_name == "MONK":
        if key_str in ("AA", "Z"):
            for i in range(8):
                a = i * (math.pi / 4.0)
                pygame.draw.circle(surface, col, (int(cx + math.cos(a) * 10), int(cy + math.sin(a) * 10)), 3)
        elif key_str == "X":
            _draw_chain_icon(surface, cx, cy, col)
        elif key_str == "C":
            pygame.draw.circle(surface, col, (cx, cy), 14, 2)
            pygame.draw.circle(surface, WHITE, (cx, cy), 8, 2)
        elif key_str == "V":
            pygame.draw.polygon(surface, col, [(cx - 12, cy), (cx + 12, cy - 12), (cx + 12, cy + 12)], 2)

    elif hero_name == "GATLING":
        if key_str in ("AA", "Z", "V"):
            _draw_gun_icon(surface, cx, cy, col, False)
            if key_str == "V":
                _draw_flame_icon(surface, cx + 6, cy - 4, YELLOW)
        elif key_str == "X":
            _draw_glow_line(surface, RED, (cx - 14, cy), (cx + 14, cy), 5)
        elif key_str == "C":
            for a in (-0.4, -0.2, 0.0, 0.2, 0.4):
                _draw_glow_line(surface, col, (cx - 10, cy), (cx + math.cos(a) * 14, cy + math.sin(a) * 14), 2)

    elif hero_name == "BOMBER":
        if key_str in ("AA", "X"):
            _draw_bomb_icon(surface, cx, cy, col, is_mine=False)
        elif key_str == "Z":
            _draw_bomb_icon(surface, cx, cy, col, is_mine=True)
        elif key_str == "C":
            _draw_shield_icon(surface, cx, cy, col)
        elif key_str == "V":
            for ox, oy in [(-6, -4), (6, -2), (0, 6)]:
                pygame.draw.circle(surface, col, (cx + ox, cy + oy), 5)
                pygame.draw.circle(surface, YELLOW, (cx + ox, cy + oy), 2)

    elif hero_name == "TITAN":
        if key_str in ("AA", "X", "C"):
            _draw_hammer_icon(surface, cx, cy, col)
            if key_str == "X":
                pygame.draw.ellipse(surface, WHITE, (cx - 14, cy + 6, 28, 8), 2)
        elif key_str in ("Z", "V"):
            pygame.draw.circle(surface, col, (cx, cy), 14, 3)
            _draw_hammer_icon(surface, cx, cy, WHITE)

    elif hero_name == "REAPER":
        if key_str in ("AA", "Z"):
            _draw_scythe_icon(surface, cx, cy, col, twin=False)
        elif key_str == "X":
            _draw_glow_line(surface, col, (cx - 12, cy + 8), (cx + 12, cy - 8), 4)
        elif key_str == "C":
            pygame.draw.polygon(surface, col, [(cx - 12, cy), (cx + 12, cy - 11), (cx + 12, cy + 11)], 2)
        elif key_str == "V":
            pygame.draw.circle(surface, col, (cx, cy), 14, 2)
            for k in range(6):
                a = k * (math.pi / 3.0)
                pygame.draw.circle(surface, WHITE, (int(cx + math.cos(a) * 14), int(cy + math.sin(a) * 14)), 2)

    elif hero_name == "VIPER":
        if key_str in ("AA", "Z"):
            _draw_scythe_icon(surface, cx, cy, col, twin=True)
            if key_str == "Z":
                pygame.draw.circle(surface, WHITE, (cx, cy), 15, 1)
        elif key_str == "X":
            _draw_glow_line(surface, col, (cx - 12, cy + 6), (cx + 12, cy - 6), 3)
        elif key_str == "C":
            pygame.draw.rect(surface, col, (cx - 14, cy - 6, 28, 12), 2)
            _draw_glow_line(surface, WHITE, (cx - 12, cy), (cx + 12, cy), 3)
        elif key_str == "V":
            _draw_glow_line(surface, col, (cx - 11, cy - 11), (cx + 11, cy + 11), 3)
            _draw_glow_line(surface, col, (cx - 11, cy + 11), (cx + 11, cy - 11), 3)

    elif hero_name == "CHAIN":
        if key_str in ("AA", "Z"):
            _draw_chain_icon(surface, cx, cy, col)
        elif key_str == "X":
            pygame.draw.circle(surface, col, (cx, cy), 13, 2)
            pygame.draw.circle(surface, WHITE, (cx, cy), 7, 2)
        elif key_str == "C":
            _draw_glow_line(surface, col, (cx - 12, cy), (cx + 12, cy), 4)
            pygame.draw.polygon(surface, WHITE, [(cx + 15, cy), (cx + 8, cy - 5), (cx + 8, cy + 5)])
        elif key_str == "V":
            _draw_glow_line(surface, col, (cx - 13, cy), (cx + 13, cy), 3)
            _draw_glow_line(surface, col, (cx, cy - 13), (cx, cy + 13), 3)

    elif hero_name == "EARTH":
        if key_str in ("AA", "Z", "C"):
            _draw_hammer_icon(surface, cx, cy, col)
        elif key_str == "X":
            pygame.draw.arc(surface, col, (cx - 14, cy - 14, 28, 28), 0, 3.14, 4)
        elif key_str == "V":
            pygame.draw.circle(surface, col, (cx, cy), 14, 2)
            for ox, oy in [(-5, -4), (5, -2), (0, 5)]:
                pygame.draw.circle(surface, YELLOW, (cx + ox, cy + oy), 3)

    elif hero_name == "FROST":
        if key_str == "AA":
            _draw_water_icon(surface, cx, cy, col)
        elif key_str in ("Z", "C"):
            pygame.draw.circle(surface, col, (cx, cy), 13, 2)
            pygame.draw.circle(surface, WHITE, (cx, cy), 6, 2)
        elif key_str == "X":
            for i in range(4):
                a = i * (math.pi / 2.0)
                pygame.draw.circle(surface, col, (int(cx + math.cos(a) * 11), int(cy + math.sin(a) * 11)), 4)
        elif key_str == "V":
            _draw_shuriken_icon(surface, cx, cy, col, 14)

    elif hero_name == "BOOMERANG":
        if key_str in ("AA", "V"):
            pygame.draw.lines(surface, col, False, [(cx - 11, cy + 8), (cx + 10, cy - 10), (cx + 8, cy + 11)], 4)
        elif key_str == "Z":
            _draw_glow_line(surface, col, (cx - 10, cy + 6), (cx + 10, cy - 6), 4)
        elif key_str == "X":
            for dy in (-6, 0, 6):
                pygame.draw.circle(surface, col, (cx + 6, cy + dy), 3)
                pygame.draw.line(surface, WHITE, (cx - 10, cy), (cx + 4, cy + dy), 2)
        elif key_str == "C":
            _draw_glow_line(surface, col, (cx - 12, cy + 6), (cx + 12, cy - 6), 3)

    elif hero_name == "LINKER":
        if key_str == "AA":
            _draw_chain_icon(surface, cx, cy, col)
        elif key_str in ("Z", "X", "C"):
            pygame.draw.circle(surface, col, (cx - 8, cy + 5), 5)
            pygame.draw.circle(surface, col, (cx + 8, cy - 5), 5)
            _draw_glow_line(surface, WHITE, (cx - 8, cy + 5), (cx + 8, cy - 5), 2)
        elif key_str == "V":
            pygame.draw.circle(surface, col, (cx, cy), 14, 3)
            pygame.draw.line(surface, WHITE, (cx - 8, cy - 8), (cx + 8, cy + 8), 2)
            pygame.draw.line(surface, WHITE, (cx - 8, cy + 8), (cx + 8, cy - 8), 2)

    elif hero_name == "ASSASSIN":
        if key_str in ("AA", "V"):
            _draw_sword_icon(surface, cx, cy, col, -0.75, 1.25 if key_str == "V" else 0.95)
        elif key_str in ("Z", "C"):
            pygame.draw.circle(surface, col, (cx, cy), 12, 2)
            pygame.draw.circle(surface, WHITE, (cx, cy), 5)
        elif key_str == "X":
            _draw_glow_line(surface, col, (cx - 12, cy + 8), (cx + 12, cy - 8), 4)
    elif hero_name == "FENRIR":
        if key_str == "AA":
            # หน้าไม้กลคู่ (Twin Crossbows)
            _draw_bow_icon(surface, cx - 3, cy + 2, col, 0.85)
            _draw_bow_icon(surface, cx + 4, cy - 3, WHITE, 0.85)
        elif key_str == "Z":
            # รอยกรงเล็บหมาป่ากระโจนขย้ำ (3 รอยข่วนเรืองแสง)
            for off in (-7, 0, 7):
                _draw_glow_line(surface, col, (cx - 10 + off // 2, cy + 10 - off // 2),
                                (cx + 10 + off // 2, cy - 10 - off // 2), 3)
        elif key_str == "X":
            # ตาข่ายเหล็กดักจับ (Net Trap)
            pygame.draw.circle(surface, col, (cx, cy), 13, 2)
            for a in (0, math.pi / 3, 2 * math.pi / 3):
                pygame.draw.line(surface, WHITE, (cx - math.cos(a) * 12, cy - math.sin(a) * 12),
                                 (cx + math.cos(a) * 12, cy + math.sin(a) * 12), 1)
        elif key_str == "C":
            # กลิ้งยิงลูกดอก 3 ทิศทาง
            for a in (-0.38, 0.0, 0.38):
                _draw_glow_line(surface, col, (cx - 9, cy), (cx + math.cos(a) * 14, cy + math.sin(a) * 14), 2)
        elif key_str == "V":
            # เขาสัตว์เรียกฝูงหมาป่าจ่าฝูง + มงกุฎแสง
            pts = [(cx - 12, cy + 10), (cx - 4, cy - 4), (cx + 12, cy - 12), (cx + 6, cy + 4)]
            pygame.draw.polygon(surface, col, pts)
            pygame.draw.polygon(surface, WHITE, pts, 2)
            pygame.draw.circle(surface, CYAN, (cx + 12, cy - 12), 4)

    elif hero_name == "ECLIPSE":
        if key_str in ("AA", "Z"):
            # กงจักรคู่สุริยัน (ส้มทอง) & จันทรา (ม่วงฟ้า)
            pygame.draw.circle(surface, ORANGE, (cx - 5, cy), 9, 3)
            pygame.draw.circle(surface, PURPLE, (cx + 5, cy), 9, 3)
            pygame.draw.circle(surface, WHITE, (cx, cy), 4)
        elif key_str == "X":
            # กงจักรเพลิง / วงเดือนพันธนาการ
            pygame.draw.arc(surface, ORANGE, (cx - 14, cy - 14, 28, 28), -1.2, 1.3, 4)
            pygame.draw.arc(surface, CYAN, (cx - 11, cy - 11, 22, 22), 1.8, 4.4, 3)
        elif key_str == "C":
            # ระเบิดสุริยะ & ลำแสงจันทรา
            _draw_flame_icon(surface, cx, cy, ORANGE)
            pygame.draw.circle(surface, PURPLE, (cx, cy), 14, 2)
        elif key_str == "V":
            # สุริยคราสเต็มดวง (วงแหวนทองซ้อนจันทราทมิฬ)
            pygame.draw.circle(surface, GOLD_BRIGHT, (cx, cy), 14, 3)
            pygame.draw.circle(surface, (35, 20, 65), (cx, cy), 10)
            pygame.draw.circle(surface, WHITE, (cx, cy), 11, 1)

    elif hero_name == "BEHEMOTH":
        if key_str == "AA":
            # สมอเรือยักษ์ฟาดพื้น (Giant Anchor)
            pygame.draw.line(surface, WHITE, (cx, cy - 12), (cx, cy + 11), 3)
            pygame.draw.line(surface, col, (cx - 8, cy - 7), (cx + 8, cy - 7), 3)
            pygame.draw.arc(surface, col, (cx - 12, cy - 2, 24, 15), 3.14, 6.28, 3)
        elif key_str == "Z":
            # โซ่สมอเรือกระชาก
            _draw_chain_icon(surface, cx - 4, cy + 4, col)
            pygame.draw.circle(surface, WHITE, (cx + 7, cy - 7), 5, 2)
        elif key_str == "X":
            # กระโดดพุงกระแทกพื้น (คลื่นแผ่นดินไหว)
            pygame.draw.ellipse(surface, col, (cx - 14, cy + 2, 28, 10), 3)
            pygame.draw.polygon(surface, WHITE, [(cx, cy - 14), (cx - 6, cy - 5), (cx + 6, cy - 5)])
        elif key_str == "C":
            # ปากอสูรเขมือบทั้งเป็น (เขี้ยวบน-ล่าง)
            pygame.draw.circle(surface, (50, 15, 25), (cx, cy), 13)
            pygame.draw.circle(surface, col, (cx, cy), 13, 2)
            for ox in (-6, 0, 6):
                pygame.draw.polygon(surface, WHITE, [(cx + ox - 3, cy - 10), (cx + ox + 3, cy - 10), (cx + ox, cy - 3)])
                pygame.draw.polygon(surface, WHITE, [(cx + ox - 3, cy + 10), (cx + ox + 3, cy + 10), (cx + ox, cy + 3)])
        elif key_str == "V":
            # แผ่นดินไหวเขมือบโลก (คลื่นกระแทกซ้อน 2 ชั้น)
            pygame.draw.circle(surface, col, (cx, cy), 15, 3)
            pygame.draw.circle(surface, GOLD_BRIGHT, (cx, cy), 9, 2)

    elif hero_name == "PORTAL":
        if key_str == "AA":
            # คทากุญแจอวกาศ + ลูกแก้วมิติ
            _draw_glow_line(surface, GOLD_BRIGHT, (cx - 11, cy + 11), (cx + 7, cy - 7), 3)
            pygame.draw.circle(surface, CYAN, (cx + 9, cy - 9), 6)
            pygame.draw.circle(surface, WHITE, (cx + 9, cy - 9), 3)
        elif key_str == "Z":
            # ประตูมิติฝั่งเข้า (วงรีสีฟ้าไซแอนเรืองแสง)
            pygame.draw.ellipse(surface, CYAN, (cx - 9, cy - 14, 18, 28), 3)
            pygame.draw.ellipse(surface, WHITE, (cx - 5, cy - 9, 10, 18), 1)
        elif key_str == "X":
            # ประตูมิติฝั่งออก (วงรีสีส้มทองเรืองแสง)
            pygame.draw.ellipse(surface, ORANGE, (cx - 9, cy - 14, 18, 28), 3)
            pygame.draw.ellipse(surface, WHITE, (cx - 5, cy - 9, 10, 18), 1)
        elif key_str == "C":
            # บีบอัดประตูมิติ (ลูกศรดูดเข้าศูนย์กลาง)
            pygame.draw.circle(surface, PURPLE, (cx, cy), 12, 3)
            pygame.draw.circle(surface, WHITE, (cx, cy), 4)
            for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2):
                pygame.draw.line(surface, CYAN, (cx + math.cos(a) * 15, cy + math.sin(a) * 15),
                                 (cx + math.cos(a) * 7, cy + math.sin(a) * 7), 2)
        elif key_str == "V":
            # ปืนใหญ่ข้ามมิติ (มหาลำแสงทะลุวงแหวน)
            pygame.draw.ellipse(surface, CYAN, (cx - 12, cy - 11, 10, 22), 2)
            _draw_glow_line(surface, GOLD_BRIGHT, (cx - 7, cy), (cx + 15, cy), 5)

    elif hero_name == "RAVEN":
        if key_str == "AA":
            # ยิงขนนกเหล็ก 3 ดอกรูปพัด
            for a in (-0.4, 0.0, 0.4):
                _draw_glow_line(surface, col, (cx - 9, cy + 4), (cx + math.cos(a - 0.3) * 14, cy + math.sin(a - 0.3) * 14), 2)
        elif key_str == "Z":
            # ร่มหมุนพายุขนนก
            pygame.draw.circle(surface, col, (cx, cy), 13, 3)
            pygame.draw.arc(surface, WHITE, (cx - 9, cy - 9, 18, 18), 0.3, 2.8, 2)
            pygame.draw.arc(surface, WHITE, (cx - 9, cy - 9, 18, 18), 3.4, 5.9, 2)
        elif key_str == "X":
            # [โฉมใหม่] นกอีกาทมิฬสยายปีกโฉบจิก
            wing_pts = [
                (cx, cy - 7),
                (cx + 15, cy - 11), (cx + 10, cy - 1), (cx + 13, cy + 3),
                (cx + 4, cy + 2), (cx, cy + 10), (cx - 4, cy + 2),
                (cx - 13, cy + 3), (cx - 10, cy - 1), (cx - 15, cy - 11)
            ]
            pygame.draw.polygon(surface, (28, 15, 45), wing_pts)
            pygame.draw.polygon(surface, col, wing_pts, 2)
            pygame.draw.polygon(surface, GOLD_BRIGHT, [(cx - 2, cy - 7), (cx + 2, cy - 7), (cx, cy - 13)])
            pygame.draw.circle(surface, WHITE, (cx, cy - 4), 2)
        elif key_str == "C":
            # เรียกขนนกคืนรัง (ขนนกพุ่งรวมเข้าจุดกลาง)
            for a in (0.4, 1.6, 2.7, 3.9, 5.1):
                pygame.draw.line(surface, col, (cx + math.cos(a) * 15, cy + math.sin(a) * 15),
                                 (cx + math.cos(a) * 5, cy + math.sin(a) * 5), 3)
            pygame.draw.circle(surface, WHITE, (cx, cy), 4)
        elif key_str == "V":
            # [โฉมใหม่] ฝูงอีกาทมิฬพิพากษา (วงแหวนเวท + นกอีกาคู่สยายปีก)
            pygame.draw.circle(surface, col, (cx, cy), 14, 2)
            for ox, oy, sc in [(-5, -3, 0.85), (5, 4, 0.75)]:
                bx, by = cx + ox, cy + oy
                bird = [
                    (bx, by - int(5 * sc)),
                    (bx + int(11 * sc), by - int(8 * sc)),
                    (bx + int(5 * sc), by + int(2 * sc)),
                    (bx, by + int(6 * sc)),
                    (bx - int(5 * sc), by + int(2 * sc)),
                    (bx - int(11 * sc), by - int(8 * sc))
                ]
                pygame.draw.polygon(surface, (30, 16, 48), bird)
                pygame.draw.polygon(surface, GOLD_BRIGHT, bird, 2)
                pygame.draw.circle(surface, WHITE, (bx, by - 2), 1)

    else:
        _draw_sword_icon(surface, cx, cy, col)


# ================= mobile_ui.py (ส่วนที่ 7 / 20 - แก้ไขสมบูรณ์) =================
def _draw_glossy_orb(surface, cx, cy, r, base_col, active=False, disabled=False):
    ix, iy, ir = int(cx), int(cy), int(r)
    orb = pygame.Surface((ir * 2 + 16, ir * 2 + 16), pygame.SRCALPHA)
    oc = ir + 8

    # เงาตกกระทบด้านล่างปุ่ม
    pygame.draw.circle(orb, (0, 0, 0, 125), (oc, oc + 4), ir + 2)

    if disabled:
        main_c = (48, 52, 62)
        rim_c = (85, 90, 102)
    else:
        main_c = base_col
        rim_c = WHITE if active else tuple(min(255, c + 45) for c in base_col[:3])

    # วงแสงออร่าเมื่อกดหรือลากเล็งสกิล
    if active and not disabled:
        pygame.draw.circle(orb, (*base_col[:3], 95), (oc, oc), ir + 6)

    # พื้นหลังปุ่มทึบแสงระดับแก้ว
    cr, cg, cb = main_c[:3]
    dark_bg = (max(18, cr // 4), max(20, cg // 4), max(26, cb // 4), 225)
    pygame.draw.circle(orb, dark_bg, (oc, oc), ir)

    # วงแสงเรืองด้านใน
    inner_glow = (cr, cg, cb, 68 if not disabled else 25)
    pygame.draw.circle(orb, inner_glow, (oc, oc), ir - 3)

    # เงาสะท้อนแสงกระจกโค้งครึ่งบน
    shine_rect = pygame.Rect(oc - int(ir * 0.72), oc - int(ir * 0.82), int(ir * 1.44), int(ir * 0.85))
    pygame.draw.ellipse(orb, (255, 255, 255, 42 if not disabled else 14), shine_rect)

    # ขอบวงแหวนนอกและวงแหวนใน
    pygame.draw.circle(orb, rim_c, (oc, oc), ir, 3 if active else 2)
    pygame.draw.circle(orb, (*rim_c[:3], 120), (oc, oc), ir - 4, 1)

    surface.blit(orb, (ix - oc, iy - oc))


def _draw_cd_overlay(surface, cx, cy, r, cd_val, max_cd=8.0):
    if cd_val <= 0:
        return
    ix, iy, ir = int(cx), int(cy), int(r)
    cd_surf = pygame.Surface((ir * 2 + 6, ir * 2 + 6), pygame.SRCALPHA)
    oc = ir + 3
    pygame.draw.circle(cd_surf, (8, 10, 16, 185), (oc, oc), ir - 1)

    ratio = max(0.0, min(1.0, cd_val / max(0.5, float(max_cd))))
    start_a = math.pi / 2.0
    end_a = start_a + (2.0 * math.pi * ratio)
    rect = pygame.Rect(oc - ir + 2, oc - ir + 2, (ir - 2) * 2, (ir - 2) * 2)
    pygame.draw.arc(cd_surf, YELLOW, rect, start_a, end_a, 4)
    surface.blit(cd_surf, (ix - oc, iy - oc))

    num_str = f"{cd_val:.1f}" if cd_val < 5.0 else f"{int(math.ceil(cd_val))}"
    shadow_t = font_md.render(num_str, True, BLACK)
    cd_txt = font_md.render(num_str, True, WHITE)
    tx = ix - cd_txt.get_width() // 2
    ty = iy - cd_txt.get_height() // 2
    surface.blit(shadow_t, (tx + 1, ty + 1))
    surface.blit(cd_txt, (tx, ty))

# ================= mobile_ui.py (ส่วนที่ 8 / 20) =================
class MobileControls:
    def __init__(self):
        self.enabled = True
        self.joy_touch_id = None
        self.joy_origin = None
        self.joy_knob = None
        self.joy_vec = (0.0, 0.0)
        self.joy_max_r = 58.0

        self.aim_touch_id = None
        self.aim_key = None
        self.aim_center = (0, 0)
        self.aim_drag_vec = (0.0, 0.0)
        self.aim_active = False
        self.aim_max_r = 68.0

        self.aa_pressed = False
        self.btn_rects = {}

        # ================= mobile_ui.py (ส่วนที่ 9 / 20 - แก้ไข) =================

    def _get_layout(self, w, h):
        # 1. จอยสติ๊กซ้ายล่าง
        joy_base = (118, h - 118)
        joy_r = 56

        # 2. ปุ่มโจมตีปกติ (AA) ขวาล่างใหญ่สุด
        aa_pos = (w - 86, h - 86)
        aa_x, aa_y = aa_pos
        aa_r = 46

        # 3. ปุ่มสกิลหลัก Z, X, C, V โค้งล้อมรอบปุ่ม AA
        arc_r = 128
        s1_pos = (int(aa_x - arc_r * 0.96), int(aa_y - arc_r * 0.14))  # Z
        s2_pos = (int(aa_x - arc_r * 0.78), int(aa_y - arc_r * 0.68))  # X
        s3_pos = (int(aa_x - arc_r * 0.34), int(aa_y - arc_r * 0.96))  # C
        s4_pos = (int(aa_x + arc_r * 0.16), int(aa_y - arc_r * 1.04))  # V
        sk_r = 32

        # 4. ปุ่มสกิลเสริม Q (SUB1) และ E (SUB2) แยกห่างกันชัดเจน ไม่ทับปุ่ม Z
        sub1_pos = (w - 288, h - 56)  # Q (ล่าง)
        sub2_pos = (w - 288, h - 138)  # E (บน ห่างจาก Q 82px และห่างจาก Z 79px)
        sub_r = 28

        return {
            "JOY": (joy_base, joy_r),
            "AA": (aa_pos, aa_r),
            "Z": (s1_pos, sk_r),
            "X": (s2_pos, sk_r),
            "C": (s3_pos, sk_r),
            "V": (s4_pos, sk_r),
            "SUB1": (sub1_pos, sub_r),
            "SUB2": (sub2_pos, sub_r),
        }

    # ================= mobile_ui.py (ส่วนที่ 10 / 20) =================
    def _compute_world_target(self, player, hero_name, key_str, drag_vec):
        dx, dy = drag_vec
        mag = math.hypot(dx, dy)
        if mag < 0.08:
            lx, ly = getattr(player, "last_move_dir", (1.0, 0.0))
            if lx == 0 and ly == 0:
                lx = 1.0
            ang = math.atan2(ly, lx)
            ratio = 0.65
        else:
            ang = math.atan2(dy, dx)
            ratio = min(1.0, mag)

        # ระยะสูงสุดของแต่ละสกิล (หน่วยช่อง)
        range_map = {
            "BOMBER": {"Z": 6.0, "X": 8.5, "C": 2.2, "V": 9.0},
            "TITAN": {"Z": 3.6, "X": 4.5, "C": 3.0, "V": 4.0},
            "REAPER": {"Z": 2.4, "X": 5.0, "C": 4.5, "V": 8.5},
            "VIPER": {"Z": 5.0, "X": 3.0, "C": 8.0, "V": 4.5},
            "CHAIN": {"Z": 6.5, "X": 5.0, "C": 4.0, "V": 4.0},
            "WUKONG": {"Z": 4.5, "X": 7.5, "C": 4.5, "V": 12.0},
            "LANCER": {"Z": 2.2, "X": 8.0, "C": 4.2, "V": 8.5},
            "DRAKE": {"Z": 2.0, "X": 5.0, "C": 2.2, "V": 2.5},
            "GAJA": {"Z": 6.5, "X": 6.5, "C": 7.5, "V": 8.0},
            "MONK": {"Z": 10.0, "X": 8.5, "C": 5.0, "V": 6.0},
            "GATLING": {"Z": 2.2, "X": 8.0, "C": 8.0, "V": 2.5},
            "SHINOBI": {"Z": 10.0, "X": 10.0, "C": 10.0, "V": 9.0},
            "SHADOW": {"Z": 6.0, "X": 5.0, "C": 5.5, "V": 8.0},
            "BRAWLER": {"Z": 3.0, "X": 8.0, "C": 5.0, "V": 8.0},
            "HYDRO": {"Z": 4.0, "X": 2.2, "C": 4.0, "V": 2.5},
            "ARCHER": {"Z": 15.0, "X": 15.0, "C": 6.0, "V": 9.0},
            "SNIPER": {"Z": 2.0, "X": 18.0, "C": 4.0, "V": 10.0},
            "PYRO": {"Z": 3.0, "X": 5.0, "C": 6.0, "V": 8.0},
            "AQUA": {"Z": 10.0, "X": 5.0, "C": 10.0, "V": 3.0},
            "KAELEN": {"Z": 3.0, "X": 4.0, "C": 5.0, "V": 10.0},
            "EARTH": {"Z": 3.0, "X": 4.0, "C": 10.0, "V": 8.0},
            "FROST": {"Z": 8.0, "X": 3.5, "C": 8.0, "V": 15.0},
            "BOOMERANG": {"Z": 2.0, "X": 7.0, "C": 4.0, "V": 20.0},
            "LINKER": {"Z": 8.0, "X": 8.0, "C": 8.0, "V": 8.0},
            "ASSASSIN": {"Z": 2.0, "X": 4.0, "C": 2.0, "V": 8.0},
            "FENRIR": {"Z": 6.0, "X": 6.5, "C": 3.5, "V": 6.0},
            "ECLIPSE": {"Z": 2.5, "X": 6.0, "C": 7.0, "V": 8.0},
            "BEHEMOTH": {"Z": 7.5, "X": 4.5, "C": 3.5, "V": 5.0},
            "PORTAL": {"Z": 8.5, "X": 9.5, "C": 8.5, "V": 10.0},
            "RAVEN": {"Z": 4.5, "X": 7.5, "C": 8.0, "V": 6.0},
        }
        max_tiles = 6.5 if key_str in ("SUB1", "SUB2") else range_map.get(hero_name, {}).get(key_str, 6.0)
        max_px = max_tiles * SCALE
        dist_px = max_px * (0.55 if mag < 0.08 else ratio)
        return (player.x + math.cos(ang) * dist_px, player.y + math.sin(ang) * dist_px)

    # ================= mobile_ui.py (ส่วนที่ 11 / 20) =================
    def _is_instant_skill(self, player, hero_name, key_str):
        if key_str == "Z":
            if getattr(player, "s1_step", 0) == 3:
                return True
            if hero_name != "SHADOW" and (
                    getattr(player, "clone_pos", None) is not None or getattr(player, "s1_clone_pos", None) is not None
            ):
                return True
            if hero_name in ("SNIPER", "BOOMERANG", "ASSASSIN", "ECLIPSE"):
                return True
            if hero_name == "VIPER" and getattr(player, "sickles_out", False):
                return True
            if hero_name == "CHAIN" and getattr(player, "hooked_enemy", None) is not None:
                return True
        if key_str == "X" and hero_name in ("CHAIN", "FROST", "BOOMERANG", "RAVEN"):
            return True
        if key_str == "C":
            if hero_name in ("CHAIN", "ASSASSIN", "PORTAL", "RAVEN"):
                return True
            if hero_name == "ECLIPSE" and getattr(player, "mode", "SUN") == "SUN":
                return True
            if hero_name == "BEHEMOTH" and getattr(player, "swallowed_enemy", None) is not None:
                return True
        if key_str == "V" and hero_name in ("ARCHER", "VIPER", "CHAIN", "FROST", "LINKER", "FENRIR", "RAVEN"):
            return True
        return False

    # ================= mobile_ui.py (ส่วนที่ 12 / 20) =================
    def handle_event(self, event, w, h, player, hero_name):
        if not self.enabled:
            return None, None

        layout = self._get_layout(w, h)

        # รองรับทั้งนิ้วสัมผัส (FINGERDOWN) และเมาส์คลิกซ้าย (MOUSEBUTTONDOWN)
        if event.type in (pygame.FINGERDOWN, pygame.MOUSEBUTTONDOWN):
            if event.type == pygame.FINGERDOWN:
                tid = event.finger_id
                px, py = event.x * w, event.y * h
            else:
                if event.button != 1:
                    return None, None
                tid = "MOUSE"
                px, py = event.pos

            # 1. ตรวจสอบการกดปุ่มโจมตีปกติ (AA)
            (aa_x, aa_y), aa_r = layout["AA"]
            if math.hypot(px - aa_x, py - aa_y) <= aa_r + 12:
                self.aa_pressed = True
                return "AA", (px, py)

            # 2. ตรวจสอบการกดปุ่มสกิลหลัก (Z, X, C, V) และสกิลเสริม (SUB1, SUB2)
            for k in ("Z", "X", "C", "V", "SUB1", "SUB2"):
                (bx, by), br = layout[k]
                if math.hypot(px - bx, py - by) <= br + 10:
                    # เช็กว่าสกิลนี้กดใช้ทันทีได้หรือไม่
                    if k in ("Z", "X", "C", "V") and self._is_instant_skill(player, hero_name, k):
                        return k, (player.x, player.y)

                    self.aim_touch_id = tid
                    self.aim_key = k
                    self.aim_center = (bx, by)
                    self.aim_drag_vec = (0.0, 0.0)
                    self.aim_active = True
                    return "AIM_START", k

            # 3. ตรวจสอบจอยสติ๊กเดินฝั่งซ้ายของหน้าจอ
            (jx, jy), jr = layout["JOY"]
            if px < w * 0.42 and py > h * 0.35 and self.joy_touch_id is None:
                self.joy_touch_id = tid
                # หากแตะใกล้ฐานจอยเดิมให้ล็อกฐานเดิม ถ้าแตะที่อื่นฝั่งซ้ายให้ย้ายฐานตามนิ้ว
                if math.hypot(px - jx, py - jy) <= jr + 30:
                    self.joy_origin = (jx, jy)
                else:
                    self.joy_origin = (px, py)
                self.joy_knob = (px, py)
                self._update_joy_vec(px, py)
                return "JOY_START", self.joy_vec
        # ================= mobile_ui.py (ส่วนที่ 13 / 20) =================
        elif event.type in (pygame.FINGERMOTION, pygame.MOUSEMOTION):
            if event.type == pygame.FINGERMOTION:
                tid = event.finger_id
                px, py = event.x * w, event.y * h
            else:
                tid = "MOUSE"
                px, py = event.pos

            # อัปเดตจอยสติ๊กเดิน
            if self.joy_touch_id == tid and self.joy_origin is not None:
                self._update_joy_vec(px, py)
                return "JOY_MOVE", self.joy_vec

            # อัปเดตวงล้อลากเล็งทิศทางสกิล
            if self.aim_touch_id == tid and self.aim_active:
                cx, cy = self.aim_center
                dx, dy = px - cx, py - cy
                dist = math.hypot(dx, dy)
                if dist > self.aim_max_r and dist > 0.001:
                    nx, ny = dx / dist, dy / dist
                    self.aim_drag_vec = (nx, ny)
                elif dist > 4.0:
                    self.aim_drag_vec = (dx / self.aim_max_r, dy / self.aim_max_r)
                else:
                    self.aim_drag_vec = (0.0, 0.0)
                return "AIM_MOVE", self.aim_drag_vec
        # ================= mobile_ui.py (ส่วนที่ 14 / 20) =================
        elif event.type in (pygame.FINGERUP, pygame.MOUSEBUTTONUP):
            if event.type == pygame.FINGERUP:
                tid = event.finger_id
                px, py = event.x * w, event.y * h
            else:
                if event.button != 1:
                    return None, None
                tid = "MOUSE"
                px, py = event.pos

            self.aa_pressed = False

            # ปล่อยจอยสติ๊กเดิน
            if self.joy_touch_id == tid:
                self.joy_touch_id = None
                self.joy_origin = None
                self.joy_knob = None
                self.joy_vec = (0.0, 0.0)
                return "JOY_END", (0.0, 0.0)

            # ปล่อยวงล้อเล็งสกิล -> ยิงสกิลไปยังตำแหน่งที่เล็งไว้ทันที
            if self.aim_touch_id == tid and self.aim_active:
                rel_key = self.aim_key
                target_pt = self._compute_world_target(player, hero_name, rel_key, self.aim_drag_vec)
                self.aim_touch_id = None
                self.aim_key = None
                self.aim_active = False
                self.aim_drag_vec = (0.0, 0.0)
                return "AIM_RELEASE", (rel_key, target_pt)

        return None, None

    def _update_joy_vec(self, px, py):
        ox, oy = self.joy_origin
        dx, dy = px - ox, py - oy
        dist = math.hypot(dx, dy)
        if dist <= 4.0:
            self.joy_knob = (ox, oy)
            self.joy_vec = (0.0, 0.0)
        elif dist > self.joy_max_r:
            nx, ny = dx / dist, dy / dist
            self.joy_knob = (ox + nx * self.joy_max_r, oy + ny * self.joy_max_r)
            self.joy_vec = (nx, ny)
        else:
            self.joy_knob = (px, py)
            self.joy_vec = (dx / self.joy_max_r, dy / self.joy_max_r)

    # ================= mobile_ui.py (ส่วนที่ 15 / 20) =================
    def _draw_joystick(self, surface, default_center, base_r):
        cx, cy = self.joy_origin if self.joy_origin is not None else default_center
        kx, ky = self.joy_knob if self.joy_knob is not None else (cx, cy)
        ix, iy, ir = int(cx), int(cy), int(base_r)

        joy_surf = pygame.Surface((ir * 2 + 24, ir * 2 + 24), pygame.SRCALPHA)
        oc = ir + 12

        # ฐานวงแหวนนอกเรืองแสงสีฟ้าไซแอน
        pygame.draw.circle(joy_surf, (15, 20, 30, 145), (oc, oc), ir)
        pygame.draw.circle(joy_surf, (*CYAN, 175), (oc, oc), ir, 2)
        pygame.draw.circle(joy_surf, (*CYAN, 65), (oc, oc), ir - 10, 1)

        # ลูกศรทิศทาง 4 ทิศบนฐานจอย
        for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2):
            ax = oc + int(math.cos(a) * (ir - 6))
            ay = oc + int(math.sin(a) * (ir - 6))
            pygame.draw.circle(joy_surf, (*WHITE, 140), (ax, ay), 2)

        surface.blit(joy_surf, (ix - oc, iy - oc))

        # แกนเชื่อมและหัวจอยสติ๊กเรืองแสง
        if math.hypot(kx - cx, ky - cy) > 4:
            pygame.draw.line(surface, CYAN, (ix, iy), (int(kx), int(ky)), 4)

        _draw_glossy_orb(surface, kx, ky, 24, CYAN, active=(self.joy_touch_id is not None))

    # ================= mobile_ui.py (ส่วนที่ 16 / 20) =================
    def _draw_aa_button(self, surface, pos, radius, hero_name, theme):
        ax, ay = pos
        aa_col = theme.get("AA", ORANGE)
        _draw_glossy_orb(surface, ax, ay, radius, aa_col, active=self.aa_pressed)
        _draw_skill_custom_icon(surface, hero_name, "AA", ax, ay - 3, aa_col)

        lbl = font_sm.render("ATK", True, WHITE)
        surface.blit(lbl, (ax - lbl.get_width() // 2, ay + radius - 18))

    # ================= mobile_ui.py (ส่วนที่ 17 / 20) =================
    def _draw_main_skills(self, surface, layout, player, skills_list, hero_name, theme):
        for key_str, short_lbl, cd_val, ep_cost, fallback_col in skills_list:
            (bx, by), br = layout[key_str]
            col = theme.get(key_str, fallback_col)
            is_aiming = (self.aim_active and self.aim_key == key_str)

            # ตรวจสอบเงื่อนไขพิเศษของตัวละครใหม่ (เช่น CHAIN S3/V ปลดล็อกเมื่อจับโซ่, VIPER S2 ใช้ 2 Stack)
            is_locked = False
            if hero_name == "CHAIN" and key_str in ("C", "V"):
                if getattr(player, "hooked_enemy", None) is None:
                    is_locked = True
            elif hero_name == "VIPER" and key_str == "X":
                if getattr(player, "s1_stacks", 0) < 2:
                    is_locked = True
            elif hero_name == "REAPER" and key_str == "X":
                if getattr(player, "s2_stacks", 0) <= 0:
                    is_locked = True
            elif hero_name == "LINKER" and key_str == "V":
                if not getattr(player, "can_cast_ult", lambda: False)():
                    is_locked = True
            # >>> วางเพิ่มตรงนี้ (ต่อจาก LINKER และก่อน not_enough_ep) <<<
            elif hero_name == "PORTAL" and key_str == "C":
                if len(getattr(player, "portals", [])) == 0:
                    is_locked = True
            elif hero_name == "RAVEN":
                if key_str == "C" and len(getattr(player, "planted_feathers", [])) == 0:
                    is_locked = True
                elif key_str == "V" and getattr(player, "feather_stacks", 0) <= 0:
                    is_locked = True
            elif hero_name == "TITAN" and key_str == "X":
                if getattr(player, "s2_charges", 0) <= 0:
                    is_locked = True
            elif hero_name == "SNIPER" and key_str == "X":
                if getattr(player, "s2_stacks", 0) <= 0 and not getattr(player, "s2_charging", False):
                    is_locked = True
            elif hero_name == "AQUA" and key_str == "V":
                if getattr(player, "s4_stacks", 0) <= 0:
                    is_locked = True

            not_enough_ep = (getattr(player, "ep", 0) < ep_cost)
            # ยกเว้นตอนกดซ้ำดึงเคียว VIPER หรือเหวี่ยงโซ่ CHAIN ไม่เสีย EP ซ้ำ
            if hero_name == "VIPER" and key_str == "Z" and getattr(player, "sickles_out", False):
                not_enough_ep = False
            elif hero_name == "CHAIN" and key_str == "Z" and getattr(player, "hooked_enemy", None) is not None:
                not_enough_ep = False
            elif hero_name == "SHADOW" and key_str == "Z" and getattr(player, "s1_step", 0) > 0:
                not_enough_ep = False
            disabled = (cd_val > 0 or not_enough_ep or is_locked)
            _draw_glossy_orb(surface, bx, by, br, col, active=is_aiming, disabled=disabled)
            _draw_skill_custom_icon(surface, hero_name, key_str, bx, by - 2, GRAY if disabled else col)

            # วาดตัวเลขคูลดาวน์ทับบนปุ่มหากติดคูลดาวน์
            if cd_val > 0:
                _draw_cd_overlay(surface, bx, by, br, cd_val, max_cd=12.0 if key_str != "V" else 25.0)
            elif is_locked:
                rech_left = 0.0
                if hero_name == "TITAN" and key_str == "X":
                    rech_left = max(0.0, getattr(player, "s2_recharge_max", 15.0) - getattr(player, "s2_recharge_timer",
                                                                                            0.0))
                elif hero_name == "SNIPER" and key_str == "X":
                    rech_left = max(0.0, 8.0 - getattr(player, "s2_recharge_timer", 0.0))
                elif hero_name == "AQUA" and key_str == "V":
                    rech_left = max(0.0, 20.0 - getattr(player, "s4_recharge_timer", 0.0))

                lbl_lock = f"{int(math.ceil(rech_left))}s" if rech_left > 0 else "LOCK"
                lk_s = font_sm.render(lbl_lock, True, YELLOW if rech_left > 0 else RED)
                surface.blit(lk_s, (bx - lk_s.get_width() // 2, by - 7))

            # ป้ายชื่อปุ่มมุมบนซ้ายของปุ่ม (Z / X / C / V)
            badge_r = pygame.Rect(bx - br - 2, by - br - 2, 20, 18)
            pygame.draw.rect(surface, (20, 24, 34), badge_r, border_radius=5)
            pygame.draw.rect(surface, col if not disabled else GRAY, badge_r, 1, border_radius=5)
            ks = font_sm.render(key_str, True, WHITE)
            surface.blit(ks, (badge_r.centerx - ks.get_width() // 2, badge_r.centery - ks.get_height() // 2))

            # แสดงจำนวน Stack พิเศษบนปุ่ม (เช่น Reaper S2, Chain S3, Viper S2)
            stack_txt = None
            if hero_name == "REAPER" and key_str == "X":
                stack_txt = f"x{getattr(player, 's2_stacks', 0)}"
            elif hero_name == "CHAIN" and key_str == "C":
                stack_txt = f"x{getattr(player, 's3_stacks', 0)}"
            elif hero_name == "VIPER" and key_str == "X":
                stack_txt = f"{getattr(player, 's1_stacks', 0) // 2}"
            elif hero_name == "FROST" and key_str == "X":
                stack_txt = f"{len(getattr(player, 'orbit_orbs', []))}/10"
            elif hero_name == "LINKER" and key_str == "C":
                stack_txt = f"{len(getattr(player, 's3_links', []))}/2"
            # >>> วางเพิ่มตรงนี้ (ต่อจาก LINKER และก่อน if stack_txt is not None:) <<<
            elif hero_name == "ECLIPSE" and key_str == "Z":
                stack_txt = "SUN" if getattr(player, "mode", "SUN") == "SUN" else "MOON"
            elif hero_name == "BEHEMOTH" and key_str == "C":
                stack_txt = f"{getattr(player, 'devour_stacks', 0)}"
            elif hero_name == "SNIPER" and key_str == "X":
                s2_st = getattr(player, "s2_stacks", 0)
                s2_max = getattr(player, "s2_max_stacks", 3)
                stack_txt = f"{s2_st}/{s2_max}"
                if s2_st <= 0 and not getattr(player, "s2_charging", False):
                    is_locked = True
            elif hero_name == "TITAN" and key_str == "X":
                t_st = getattr(player, "s2_charges", 0)
                t_max = getattr(player, "s2_max_charges", 2)
                stack_txt = f"{t_st}/{t_max}"
                if t_st <= 0:
                    is_locked = True
            elif hero_name == "AQUA" and key_str == "V":
                a_st = getattr(player, "s4_stacks", 0)
                a_max = getattr(player, "s4_max_stacks", 3)
                stack_txt = f"{a_st}/{a_max}"
                if a_st <= 0:
                    is_locked = True
            elif hero_name == "RAVEN":
                if key_str == "C":
                    stack_txt = f"{len(getattr(player, 'planted_feathers', []))}/12"
                elif key_str == "V":
                    stack_txt = f"{getattr(player, 'feather_stacks', 0)}/12"
            elif hero_name == "ARCHER" and key_str == "V":
                stack_txt = f"{getattr(player, 'stacks', 0)}"
            elif hero_name == "PORTAL":
                if key_str == "Z":
                    stack_txt = f"{len(getattr(player, 'portals', []))}/2"
                elif key_str == "C":
                    stack_txt = f"{getattr(player, 'portal_stacks', 0)}"
            if stack_txt is not None:
                st_b = pygame.Rect(bx + br - 18, by - br - 2, 22, 18)
                pygame.draw.rect(surface, (25, 30, 42), st_b, border_radius=5)
                pygame.draw.rect(surface, GOLD_BRIGHT, st_b, 1, border_radius=5)
                ss = font_sm.render(stack_txt, True, GOLD_BRIGHT)
                surface.blit(ss, (st_b.centerx - ss.get_width() // 2, st_b.centery - ss.get_height() // 2))

            # ค่า EP ด้านล่างปุ่ม
            ep_s = font_sm.render(f"{ep_cost}", True, CYAN if not not_enough_ep else RED)
            surface.blit(ep_s, (bx - ep_s.get_width() // 2, by + br - 14))

    # ================= mobile_ui.py (ส่วนที่ 18 / 20) =================
    def _resolve_player_sub_skills(self, player):
        # ดึงรายการสกิลเสริม 2 ช่องจาก player ไม่ว่า sub_skill_system จะตั้งชื่อตัวแปรว่าอะไร
        for attr in ("equipped_sub_skills", "sub_skills", "sub_slots", "sub_skill_slots", "active_sub_skills", "sub_skill_ids"):
            val = getattr(player, attr, None)
            if isinstance(val, (list, tuple)) and len(val) > 0:
                return list(val)
        return [None, None]

    def _resolve_player_sub_cds(self, player):
        for attr in ("sub_skill_cds", "sub_cds", "sub_skill_cd", "sub_timers"):
            val = getattr(player, attr, None)
            if isinstance(val, (list, tuple)) and len(val) > 0:
                return list(val)
        return [
            float(getattr(player, "sub1_cd", getattr(player, "q_cd", 0.0))),
            float(getattr(player, "sub2_cd", getattr(player, "e_cd", 0.0))),
        ]

    def _get_sub_skill_meta(self, sub_entry):
        if not sub_entry:
            return 0, "", GRAY, 60.0
        try:
            from sub_skill_system import SUB_SKILLS_DB
        except Exception:
            SUB_SKILLS_DB = {}

        info = {}
        sid_raw = sub_entry
        if isinstance(sub_entry, dict):
            info = sub_entry
            sid_raw = sub_entry.get("id", sub_entry.get("key", sub_entry.get("num", "")))
        elif not isinstance(sub_entry, (str, int)):
            sid_raw = getattr(sub_entry, "id", getattr(sub_entry, "num", ""))

        # ค้นหาข้อมูลจาก SUB_SKILLS_DB ทั้งแบบ key ตรงๆ หรือเลขข้อ 1-15
        if sid_raw in SUB_SKILLS_DB:
            info = {**SUB_SKILLS_DB[sid_raw], **info}
        elif isinstance(SUB_SKILLS_DB, dict):
            for k, v in SUB_SKILLS_DB.items():
                if str(k) == str(sid_raw) or (isinstance(v, dict) and str(v.get("num", "")) == str(sid_raw)):
                    info = {**v, **info}
                    break

        # แปลงเป็นหมายเลขสกิล 1 - 15
        skill_num = 0
        for candidate in (info.get("num"), sid_raw, info.get("name")):
            digits = "".join(ch for ch in str(candidate) if ch.isdigit())
            if digits:
                skill_num = int(digits[:2])
                break

        name_str = str(info.get("name", sid_raw))
        col = info.get("color", (255, 190, 65))
        max_cd = float(info.get("cd", info.get("cooldown", 60.0)))
        return skill_num, f"{sid_raw} {name_str}", col, max_cd

    def _draw_sub_skill_icon_15(self, surface, cx, cy, skill_num, tag_str, col):
        # วาดไอคอนเฉพาะตัวครบทั้ง 15 สกิลเสริมตามหน้าเลือกสกิล
        if skill_num == 1 or "วาร์ป" in tag_str or "BLINK" in tag_str:
            # 1. วาร์ปหลบหลีก (ลูกศรพุ่งวาร์ปสีฟ้า)
            _draw_glow_line(surface, CYAN, (cx - 11, cy + 7), (cx + 10, cy - 6), 3)
            pygame.draw.polygon(surface, WHITE, [(cx + 13, cy - 8), (cx + 3, cy - 8), (cx + 8, cy)])
        elif skill_num == 2 or "เกราะลด" in tag_str:
            # 2. เกราะลดดาเมจ (โล่สีส้มทอง)
            _draw_shield_icon(surface, cx, cy, ORANGE)
        elif skill_num == 3 or "ฟื้นฟู" in tag_str or "HEAL" in tag_str:
            # 3. ฟื้นฟูฉุกเฉิน (เครื่องหมายบวกสีเขียวมรกต)
            pygame.draw.rect(surface, GREEN, (cx - 3, cy - 10, 6, 20), border_radius=2)
            pygame.draw.rect(surface, GREEN, (cx - 10, cy - 3, 20, 6), border_radius=2)
        elif skill_num == 4 or "หายตัว" in tag_str or "STEALTH" in tag_str:
            # 4. หายตัวพรางกาย (ดวงตา/เงาโปร่งแสงสีม่วง)
            pygame.draw.ellipse(surface, PURPLE, (cx - 12, cy - 7, 24, 14), 2)
            pygame.draw.circle(surface, WHITE, (cx, cy), 4)
        elif skill_num == 5 or "โล่พลังงาน" in tag_str:
            # 5. โล่พลังงาน (บาเรียวงกลมสีฟ้าคราม)
            pygame.draw.circle(surface, BLUE, (cx, cy), 12, 3)
            pygame.draw.circle(surface, CYAN, (cx, cy), 7, 2)
        elif skill_num == 6 or "ออร่าเพลิง" in tag_str:
            # 6. ออร่าเพลิงเผาผลาญ (เปลวไฟสีส้มแดง)
            _draw_flame_icon(surface, cx, cy, RED)
        elif skill_num == 7 or "คลั่งพลัง" in tag_str or "BERSERK" in tag_str:
            # 7. คลั่งพลังสูงสุด (ดาบไขว้เปลวพลังสีแดงทอง)
            _draw_sword_icon(surface, cx, cy, RED, -0.75, 0.95)
            _draw_sword_icon(surface, cx, cy, GOLD_BRIGHT, -2.35, 0.95)
        elif skill_num == 8 or "ประหาร" in tag_str:
            # 8. ประหารรอบทิศ (กงจักรใบมีดสีเหลืองทอง)
            _draw_shuriken_icon(surface, cx, cy, YELLOW, 13)
        elif skill_num == 9 or "เร่งกระแสเวลา" in tag_str or "CDR" in tag_str:
            # 9. เร่งกระแสเวลา (นาฬิกาเข็มเร่งเวลาสีฟ้าไซแอน)
            pygame.draw.circle(surface, CYAN, (cx, cy), 12, 2)
            pygame.draw.line(surface, WHITE, (cx, cy), (cx, cy - 8), 2)
            pygame.draw.line(surface, GOLD_BRIGHT, (cx, cy), (cx + 7, cy + 2), 2)
        elif skill_num == 10 or "แช่แข็ง" in tag_str or "FREEZE" in tag_str:
            # 10. คลื่นแช่แข็งหยุดเวลา (เกล็ดหิมะ 6 แฉก)
            for a in (0, math.pi / 3, 2 * math.pi / 3):
                pygame.draw.line(surface, CYAN, (cx - math.cos(a) * 11, cy - math.sin(a) * 11),
                                 (cx + math.cos(a) * 11, cy + math.sin(a) * 11), 3)
            pygame.draw.circle(surface, WHITE, (cx, cy), 4)
        elif skill_num == 11 or "สายฟ้า" in tag_str:
            # 11. พายุสายฟ้าฟาด (สายฟ้าสีเหลืองทอง)
            bolt = [(cx + 3, cy - 12), (cx - 5, cy), (cx + 1, cy), (cx - 4, cy + 12), (cx + 6, cy - 1), (cx, cy - 1)]
            pygame.draw.polygon(surface, YELLOW, bolt)
            pygame.draw.polygon(surface, WHITE, bolt, 1)
        elif skill_num == 12 or "คลื่นกระแทก" in tag_str:
            # 12. ระเบิดคลื่นกระแทก (วงคลื่นซ้อนสีส้มแดง)
            pygame.draw.circle(surface, ORANGE, (cx, cy), 12, 3)
            pygame.draw.circle(surface, YELLOW, (cx, cy), 6, 2)
        elif skill_num == 13 or "สูบโลหิต" in tag_str:
            # 13. เขตแดนสูบโลหิต (เคียวดูดเลือดสีแดงเข้ม)
            _draw_scythe_icon(surface, cx, cy, RED, twin=False)
        elif skill_num == 14 or "กระจกสะท้อน" in tag_str:
            # 14. กระจกสะท้อนเทวะ (ผลึกหกเหลี่ยมสีฟ้าม่วง)
            pts = [(cx + math.cos(k * math.pi / 3) * 11, cy + math.sin(k * math.pi / 3) * 11) for k in range(6)]
            pygame.draw.polygon(surface, PURPLE, pts, 3)
            pygame.draw.line(surface, WHITE, (cx - 5, cy - 5), (cx + 5, cy + 5), 2)
        elif skill_num == 15 or "อมตะ" in tag_str:
            # 15. จิตวิญญาณอมตะ (ปีก/มงกุฎทองอมตะ)
            _draw_shield_icon(surface, cx, cy, GOLD_BRIGHT)
            pygame.draw.circle(surface, WHITE, (cx, cy - 2), 4)
        else:
            pygame.draw.circle(surface, col, (cx, cy), 10, 2)
            pygame.draw.circle(surface, WHITE, (cx, cy), 4)

    def _draw_sub_skills(self, surface, layout, player):
        equipped = self._resolve_player_sub_skills(player)
        cds = self._resolve_player_sub_cds(player)

        for idx, k_name in enumerate(("SUB1", "SUB2")):
            (bx, by), br = layout[k_name]
            sub_entry = equipped[idx] if idx < len(equipped) else None
            cd_val = cds[idx] if idx < len(cds) else 0.0
            is_aiming = (self.aim_active and self.aim_key == k_name)
            key_str = "Q" if idx == 0 else "E"

            if not sub_entry:
                _draw_glossy_orb(surface, bx, by, br, GRAY, disabled=True)
                pygame.draw.line(surface, (165, 170, 185), (bx - 7, by), (bx + 7, by), 2)
                pygame.draw.line(surface, (165, 170, 185), (bx, by - 7), (bx, by + 7), 2)
                badge_r = pygame.Rect(bx - br - 2, by - br - 2, 18, 16)
                pygame.draw.rect(surface, (20, 24, 34), badge_r, border_radius=5)
                pygame.draw.rect(surface, GRAY, badge_r, 1, border_radius=5)
                lbl = font_sm.render(key_str, True, GRAY)
                surface.blit(lbl, (badge_r.centerx - lbl.get_width() // 2, badge_r.centery - lbl.get_height() // 2))
                continue

            skill_num, tag_str, col, max_cd = self._get_sub_skill_meta(sub_entry)
            _draw_glossy_orb(surface, bx, by, br, col, active=is_aiming, disabled=(cd_val > 0))
            self._draw_sub_skill_icon_15(surface, bx, by, skill_num, tag_str, GRAY if cd_val > 0 else col)

            # วาดตัวเลขนับถอยหลังคูลดาวน์ (60, 59, ..., 5, 4, 3, 2, 1) ทับบนปุ่มเมื่อกดใช้แล้ว
            if cd_val > 0:
                _draw_cd_overlay(surface, bx, by, br, cd_val, max_cd=max_cd)

            # ป้ายคีย์ลัด Q / E มุมบนซ้าย
            badge_r = pygame.Rect(bx - br - 2, by - br - 2, 18, 16)
            pygame.draw.rect(surface, (20, 24, 34), badge_r, border_radius=5)
            pygame.draw.rect(surface, col if cd_val <= 0 else GRAY, badge_r, 1, border_radius=5)
            key_tag = font_sm.render(key_str, True, GOLD_BRIGHT if cd_val <= 0 else GRAY)
            surface.blit(key_tag, (badge_r.centerx - key_tag.get_width() // 2, badge_r.centery - key_tag.get_height() // 2))
    def _draw_aim_wheel(self, surface, theme):
        if not self.aim_active or self.aim_key is None:
            return
        cx, cy = int(self.aim_center[0]), int(self.aim_center[1])
        max_r = int(self.aim_max_r)
        col = theme.get(self.aim_key, GOLD_BRIGHT)

        wheel = pygame.Surface((max_r * 2 + 24, max_r * 2 + 24), pygame.SRCALPHA)
        oc = max_r + 12
        pygame.draw.circle(wheel, (15, 18, 26, 150), (oc, oc), max_r)
        pygame.draw.circle(wheel, (*col[:3], 210), (oc, oc), max_r, 3)
        pygame.draw.line(wheel, (*WHITE, 90), (oc - max_r, oc), (oc + max_r, oc), 1)
        pygame.draw.line(wheel, (*WHITE, 90), (oc, oc - max_r), (oc, oc + max_r), 1)
        surface.blit(wheel, (cx - oc, cy - oc))

        dx, dy = self.aim_drag_vec
        kx = cx + int(dx * max_r)
        ky = cy + int(dy * max_r)
        pygame.draw.line(surface, col, (cx, cy), (kx, ky), 4)
        _draw_glossy_orb(surface, kx, ky, 16, col, active=True)


    # ================= mobile_ui.py (ส่วนที่ 20 / 20) =================
    def draw(self, surface, player, skills_list, hero_name="KAELEN"):
        if not self.enabled:
            return
        w, h = surface.get_size()
        layout = self._get_layout(w, h)
        theme = HERO_SKILL_THEMES.get(hero_name, HERO_SKILL_THEMES["KAELEN"])

        (joy_pos, joy_r) = layout["JOY"]
        self._draw_joystick(surface, joy_pos, joy_r)

        (aa_pos, aa_r) = layout["AA"]
        self._draw_aa_button(surface, aa_pos, aa_r, hero_name, theme)

        self._draw_main_skills(surface, layout, player, skills_list, hero_name, theme)
        self._draw_sub_skills(surface, layout, player)
        self._draw_aim_wheel(surface, theme)
