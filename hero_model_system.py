# ================= hero_model_system.py (ส่วนที่ 1 / 5) =================
import pygame
import math

# ฐานข้อมูลสกินเริ่มต้น (DEFAULT) ของฮีโร่ชุดที่ 1 (ตัวละครที่ 1 - 15)
HERO_SKINS_DB = {
    "KAELEN": {
        "DEFAULT": {
            "name": "นักดาบวายุทมิฬ",
            "skin": (255, 224, 195), "hair": (35, 50, 95), "hair_type": "spiky",
            "eye": (60, 225, 255), "body": (45, 95, 185), "trim": (250, 205, 65),
            "cape": (25, 35, 70), "weapon": "sword", "w_col": (195, 230, 255)
        }
    },
    "SHINOBI": {
        "DEFAULT": {
            "name": "นินจาดาวกระจาย",
            "skin": (248, 214, 182), "hair": (35, 30, 50), "hair_type": "hood",
            "eye": (255, 215, 60), "body": (65, 45, 105), "trim": (50, 225, 245),
            "cape": (225, 45, 60), "weapon": "shuriken", "w_col": (50, 225, 245)
        }
    },
    "SHADOW": {
        "DEFAULT": {
            "name": "มัจจุราชไร้เงา",
            "skin": (225, 220, 235), "hair": (235, 242, 255), "hair_type": "emo",
            "eye": (0, 245, 210), "body": (30, 36, 48), "trim": (40, 200, 180),
            "cape": (18, 24, 36), "weapon": "twin_dagger", "w_col": (0, 245, 210)
        }
    },
    "BRAWLER": {
        "DEFAULT": {
            "name": "ราชันย์หมัดเหล็ก",
            "skin": (235, 185, 145), "hair": (185, 55, 45), "hair_type": "spiky",
            "eye": (255, 195, 50), "body": (145, 50, 45), "trim": (255, 155, 50),
            "cape": None, "weapon": "gauntlet", "w_col": (255, 145, 45)
        }
    },
    "HYDRO": {
        "DEFAULT": {
            "name": "จอมเวทย์วารี",
            "skin": (255, 232, 212), "hair": (70, 175, 255), "hair_type": "long",
            "eye": (50, 230, 255), "body": (45, 120, 215), "trim": (160, 240, 255),
            "cape": (35, 95, 185), "weapon": "staff", "w_col": (60, 220, 255)
        }
    },
    "ARCHER": {
        "DEFAULT": {
            "name": "พลธนูวายุสังหาร",
            "skin": (255, 226, 198), "hair": (70, 185, 95), "hair_type": "ponytail",
            "eye": (120, 255, 140), "body": (50, 135, 75), "trim": (245, 210, 75),
            "cape": (35, 95, 50), "weapon": "bow", "w_col": (210, 150, 70)
        }
    },
    "SNIPER": {
        "DEFAULT": {
            "name": "พลซุ่มยิงกระสุนเวทย์",
            "skin": (250, 220, 195), "hair": (220, 225, 235), "hair_type": "visor",
            "eye": (245, 70, 70), "body": (55, 60, 75), "trim": (235, 75, 75),
            "cape": (140, 35, 40), "weapon": "rifle", "w_col": (200, 210, 225)
        }
    },
    "PYRO": {
        "DEFAULT": {
            "name": "จอมเวทย์เพลิงนรก",
            "skin": (255, 218, 190), "hair": (255, 110, 40), "hair_type": "flame",
            "eye": (255, 220, 60), "body": (165, 45, 35), "trim": (255, 165, 45),
            "cape": (110, 25, 20), "weapon": "staff", "w_col": (255, 110, 40)
        }
    },
    "AQUA": {
        "DEFAULT": {
            "name": "เทพธิดาแห่งสายน้ำ",
            "skin": (255, 236, 220), "hair": (90, 215, 255), "hair_type": "twintails",
            "eye": (60, 160, 255), "body": (65, 185, 245), "trim": (255, 235, 130),
            "cape": (110, 220, 255), "weapon": "staff", "w_col": (120, 235, 255)
        }
    },
    "WUKONG": {
        "DEFAULT": {
            "name": "ราชาวานรหงอคง",
            "skin": (242, 198, 158), "hair": (180, 95, 40), "hair_type": "crown",
            "eye": (255, 215, 50), "body": (210, 60, 45), "trim": (255, 215, 65),
            "cape": (235, 175, 45), "weapon": "pole", "w_col": (235, 65, 50)
        }
    },
    "LANCER": {
        "DEFAULT": {
            "name": "อัศวินทวนมังกร",
            "skin": (255, 225, 198), "hair": (65, 185, 235), "hair_type": "spiky",
            "eye": (80, 235, 255), "body": (45, 145, 195), "trim": (245, 245, 255),
            "cape": (30, 105, 150), "weapon": "spear", "w_col": (110, 235, 255)
        }
    },
    "DRAKE": {
        "DEFAULT": {
            "name": "นักรบสายเลือดมังกร",
            "skin": (238, 190, 155), "hair": (195, 55, 40), "hair_type": "horns",
            "eye": (255, 165, 40), "body": (135, 45, 40), "trim": (255, 190, 75),
            "cape": (90, 25, 25), "weapon": "claw", "w_col": (255, 130, 40)
        }
    },
    "GAJA": {
        "DEFAULT": {
            "name": "ขุนศึกคชสาร",
            "skin": (222, 175, 135), "hair": (50, 40, 35), "hair_type": "helmet",
            "eye": (255, 215, 70), "body": (165, 120, 50), "trim": (255, 220, 95),
            "cape": (135, 40, 40), "weapon": "spear", "w_col": (245, 200, 85)
        }
    },
    "MONK": {
        "DEFAULT": {
            "name": "นักบวชหมัดวชิระ",
            "skin": (245, 205, 170), "hair": (235, 185, 95), "hair_type": "bald_mark",
            "eye": (255, 210, 75), "body": (225, 145, 45), "trim": (255, 235, 130),
            "cape": None, "weapon": "gauntlet", "w_col": (255, 215, 80)
        }
    },
    "GATLING": {
        "DEFAULT": {
            "name": "มือปืนกลหนัก",
            "skin": (245, 208, 178), "hair": (110, 85, 65), "hair_type": "visor",
            "eye": (255, 160, 50), "body": (75, 85, 70), "trim": (235, 150, 50),
            "cape": None, "weapon": "minigun", "w_col": (165, 175, 190)
        }
    },
}
# ================= hero_model_system.py (ส่วนที่ 2 / 5) =================
# ฐานข้อมูลสกินเริ่มต้น (DEFAULT) ของฮีโร่ชุดที่ 2 (ตัวละครที่ 16 - 30)
HERO_SKINS_DB.update({
    "BOMBER": {
        "DEFAULT": {
            "name": "จอมวางระเบิดคลั่ง",
            "skin": (255, 222, 195), "hair": (255, 185, 55), "hair_type": "spiky",
            "eye": (255, 120, 40), "body": (65, 65, 80), "trim": (255, 160, 40),
            "cape": None, "weapon": "bomb", "w_col": (255, 150, 40)
        }
    },
    "TITAN": {
        "DEFAULT": {
            "name": "ยักษ์ศิลาไททัน",
            "skin": (165, 175, 190), "hair": (110, 120, 135), "hair_type": "horns",
            "eye": (255, 215, 80), "body": (115, 125, 145), "trim": (255, 215, 95),
            "cape": None, "weapon": "hammer", "w_col": (195, 205, 220)
        }
    },
    "REAPER": {
        "DEFAULT": {
            "name": "ยมทูตเคียววิญญาณ",
            "skin": (225, 218, 235), "hair": (175, 85, 225), "hair_type": "hood",
            "eye": (235, 65, 95), "body": (42, 30, 58), "trim": (190, 60, 220),
            "cape": (28, 18, 42), "weapon": "scythe", "w_col": (205, 90, 245)
        }
    },
    "VIPER": {
        "DEFAULT": {
            "name": "นักฆ่าเคียวอสรพิษ",
            "skin": (238, 225, 205), "hair": (65, 195, 95), "hair_type": "ponytail",
            "eye": (110, 255, 120), "body": (38, 85, 55), "trim": (90, 240, 125),
            "cape": (25, 55, 35), "weapon": "twin_dagger", "w_col": (80, 235, 115)
        }
    },
    "CHAIN": {
        "DEFAULT": {
            "name": "ผู้คุมโซ่ตรวนนรก",
            "skin": (235, 195, 165), "hair": (245, 200, 75), "hair_type": "spiky",
            "eye": (255, 165, 45), "body": (75, 55, 45), "trim": (255, 200, 70),
            "cape": (120, 45, 30), "weapon": "chain", "w_col": (255, 205, 75)
        }
    },
    "EARTH": {
        "DEFAULT": {
            "name": "ผู้พิทักษ์ปฐพี",
            "skin": (225, 185, 145), "hair": (140, 95, 55), "hair_type": "helmet",
            "eye": (255, 195, 65), "body": (135, 95, 55), "trim": (235, 175, 75),
            "cape": (95, 65, 35), "weapon": "hammer", "w_col": (195, 145, 85)
        }
    },
    "FROST": {
        "DEFAULT": {
            "name": "จอมเวทย์เหมันต์",
            "skin": (245, 245, 255), "hair": (155, 225, 255), "hair_type": "long",
            "eye": (80, 210, 255), "body": (75, 155, 235), "trim": (220, 245, 255),
            "cape": (110, 195, 255), "weapon": "staff", "w_col": (140, 235, 255)
        }
    },
    "BOOMERANG": {
        "DEFAULT": {
            "name": "นักล่าบูมเมอแรง",
            "skin": (248, 212, 178), "hair": (235, 155, 50), "hair_type": "ponytail",
            "eye": (90, 220, 120), "body": (165, 105, 45), "trim": (250, 215, 65),
            "cape": (125, 70, 30), "weapon": "boomerang", "w_col": (250, 205, 65)
        }
    },
    "LINKER": {
        "DEFAULT": {
            "name": "ผู้เชื่อมพันธะวิญญาณ",
            "skin": (252, 230, 215), "hair": (195, 135, 255), "hair_type": "twintails",
            "eye": (235, 110, 255), "body": (115, 65, 185), "trim": (255, 215, 110),
            "cape": (85, 45, 145), "weapon": "staff", "w_col": (205, 125, 255)
        }
    },
    "ASSASSIN": {
        "DEFAULT": {
            "name": "นักฆ่าเงามรณะ",
            "skin": (235, 225, 240), "hair": (75, 45, 115), "hair_type": "hood",
            "eye": (225, 60, 110), "body": (48, 32, 72), "trim": (165, 85, 235),
            "cape": (32, 20, 50), "weapon": "sword", "w_col": (185, 95, 255)
        }
    },
    "FENRIR": {
        "DEFAULT": {
            "name": "นายพรานหมาป่าคู่ใจ",
            "skin": (250, 222, 195), "hair": (210, 225, 240), "hair_type": "wolf_ears",
            "eye": (70, 225, 255), "body": (45, 95, 135), "trim": (110, 235, 255),
            "cape": (65, 80, 100), "weapon": "bow", "w_col": (95, 225, 255)
        }
    },
    "ECLIPSE": {
        "DEFAULT": {
            "name": "สุริยันจันทรา",
            "skin": (255, 228, 202), "hair": (255, 195, 75), "hair_type": "crown",
            "eye": (255, 145, 45), "body": (185, 105, 45), "trim": (165, 95, 245),
            "cape": (95, 50, 145), "weapon": "chakram", "w_col": (255, 185, 65)
        }
    },
    "BEHEMOTH": {
        "DEFAULT": {
            "name": "อสูรยักษ์นักเขมือบ",
            "skin": (215, 135, 125), "hair": (95, 35, 35), "hair_type": "horns",
            "eye": (255, 225, 85), "body": (145, 55, 50), "trim": (255, 205, 80),
            "cape": None, "weapon": "anchor", "w_col": (195, 205, 220)
        }
    },
    "PORTAL": {
        "DEFAULT": {
            "name": "จอมเวทประตูมิติ",
            "skin": (252, 232, 215), "hair": (135, 115, 255), "hair_type": "hat",
            "eye": (55, 230, 250), "body": (65, 55, 145), "trim": (255, 165, 55),
            "cape": (45, 38, 110), "weapon": "staff", "w_col": (85, 230, 255)
        }
    },
    "RAVEN": {
        "DEFAULT": {
            "name": "นักฆ่าขนอีกาทมิฬ",
            "skin": (242, 232, 245), "hair": (45, 32, 65), "hair_type": "feathers",
            "eye": (255, 215, 85), "body": (42, 28, 62), "trim": (185, 105, 245),
            "cape": (28, 18, 42), "weapon": "umbrella", "w_col": (185, 105, 245)
        }
    },
})


def get_hero_skin_spec(hero_id, skin_id="DEFAULT"):
    h_dict = HERO_SKINS_DB.get(hero_id, HERO_SKINS_DB["KAELEN"])
    return h_dict.get(skin_id, h_dict["DEFAULT"])
# ================= hero_model_system.py (ส่วนที่ 3 / 5) =================
def _draw_chibi_weapon(surface, hx, hy, angle, w_type, w_col, glow=False, scale=1.0):
    ca, sa = math.cos(angle), math.sin(angle)
    pa, psa = math.cos(angle + math.pi / 2), math.sin(angle + math.pi / 2)

    if w_type == "sword":
        b_len = 36 * scale
        tip = (hx + ca * b_len, hy + sa * b_len)
        if glow:
            pygame.draw.line(surface, w_col, (hx, hy), tip, 9)
        p1 = (hx + ca * 4 + pa * 4, hy + sa * 4 + psa * 4)
        p2 = (hx + ca * 4 - pa * 4, hy + sa * 4 - psa * 4)
        pygame.draw.polygon(surface, w_col, [p1, tip, p2])
        pygame.draw.line(surface, (255, 255, 255), (hx + ca * 4, hy + sa * 4), tip, 2)
        pygame.draw.line(surface, (250, 210, 70), (hx + pa * 8, hy + psa * 8), (hx - pa * 8, hy - psa * 8), 4)

    elif w_type == "twin_dagger":
        b_len = 24 * scale
        tip = (hx + ca * b_len, hy + sa * b_len)
        if glow:
            pygame.draw.line(surface, w_col, (hx, hy), tip, 7)
        p1 = (hx + pa * 3, hy + psa * 3)
        p2 = (hx - pa * 3, hy - psa * 3)
        pygame.draw.polygon(surface, (255, 255, 255), [p1, tip, p2])
        pygame.draw.polygon(surface, w_col, [p1, tip, p2], 1)

    elif w_type == "shuriken":
        pts = []
        for i in range(8):
            a = angle + i * (math.pi / 4)
            r = (11 if i % 2 == 0 else 4) * scale
            pts.append((hx + math.cos(a) * r, hy + math.sin(a) * r))
        pygame.draw.polygon(surface, (255, 255, 255), pts)
        pygame.draw.polygon(surface, w_col, pts, 2)

    elif w_type in ("spear", "pole"):
        tail = (hx - ca * 14 * scale, hy - sa * 14 * scale)
        tip = (hx + ca * 42 * scale, hy + sa * 42 * scale)
        pygame.draw.line(surface, (165, 115, 60) if w_type == "spear" else w_col, tail, tip, 4)
        if w_type == "spear":
            p1 = (tip[0] - ca * 10 + pa * 4, tip[1] - sa * 10 + psa * 4)
            p2 = (tip[0] - ca * 10 - pa * 4, tip[1] - sa * 10 - psa * 4)
            pygame.draw.polygon(surface, w_col, [p1, tip, p2])
        else:
            pygame.draw.circle(surface, (255, 215, 65), (int(tip[0]), int(tip[1])), 4)
            pygame.draw.circle(surface, (255, 215, 65), (int(tail[0]), int(tail[1])), 4)

    elif w_type == "bow":
        r = int(16 * scale)
        rect = pygame.Rect(int(hx - r), int(hy - r), r * 2, r * 2)
        pygame.draw.arc(surface, w_col, rect, -angle - 1.1, -angle + 1.1, 3)
        t1 = (hx + math.cos(angle - 1.1) * r, hy + math.sin(angle - 1.1) * r)
        t2 = (hx + math.cos(angle + 1.1) * r, hy + math.sin(angle + 1.1) * r)
        pygame.draw.line(surface, (255, 255, 255), t1, t2, 1)

    elif w_type == "staff":
        tail = (hx - ca * 10 * scale, hy - sa * 10 * scale)
        tip = (hx + ca * 30 * scale, hy + sa * 30 * scale)
        pygame.draw.line(surface, (145, 95, 50), tail, tip, 4)
        pygame.draw.circle(surface, w_col, (int(tip[0]), int(tip[1])), 6)
        pygame.draw.circle(surface, (255, 255, 255), (int(tip[0]), int(tip[1])), 3)

    elif w_type in ("rifle", "minigun"):
        b_len = 30 * scale
        tip = (hx + ca * b_len, hy + sa * b_len)
        pygame.draw.line(surface, w_col, (hx - ca * 6, hy - sa * 6), tip, 6 if w_type == "minigun" else 4)
        pygame.draw.line(surface, (255, 255, 255), (hx, hy), tip, 1)

    elif w_type == "scythe":
        tip = (hx + ca * 34 * scale, hy + sa * 34 * scale)
        pygame.draw.line(surface, (130, 110, 150), (hx - ca * 10, hy - sa * 10), tip, 3)
        blade_tip = (tip[0] + pa * 18 * scale, tip[1] + psa * 18 * scale)
        pygame.draw.line(surface, w_col, tip, blade_tip, 4)

    elif w_type in ("hammer", "anchor"):
        tip = (hx + ca * 28 * scale, hy + sa * 28 * scale)
        pygame.draw.line(surface, (150, 105, 60), (hx - ca * 8, hy - sa * 8), tip, 4)
        h1 = (tip[0] + pa * 10 * scale, tip[1] + psa * 10 * scale)
        h2 = (tip[0] - pa * 10 * scale, tip[1] - psa * 10 * scale)
        pygame.draw.line(surface, w_col, h1, h2, 8)

    else:
        pygame.draw.circle(surface, w_col, (int(hx + ca * 6), int(hy + sa * 6)), int(7 * scale))
        pygame.draw.circle(surface, (255, 255, 255), (int(hx + ca * 6), int(hy + sa * 6)), int(7 * scale), 1)
# ================= hero_model_system.py (ส่วนที่ 4 / 5) =================
def _draw_chibi_hair(surface, hx, hy, head_r, face_dir, spec):
    h_col = spec["hair"]
    h_type = spec["hair_type"]
    trim = spec["trim"]

    if h_type == "hood":
        pygame.draw.circle(surface, h_col, (hx, hy - 1), head_r + 2)
        pygame.draw.arc(surface, trim, (hx - head_r - 2, hy - head_r - 3, (head_r + 2) * 2, (head_r + 2) * 2), 0.3, 2.84, 2)
    elif h_type == "spiky":
        for ox, oy, tx, ty in [(-10, -8, -14, -19), (-3, -11, -3, -23), (5, -10, 8, -21), (11, -6, 15, -15)]:
            pygame.draw.polygon(surface, h_col, [(hx + ox - 4, hy + oy), (hx + tx, hy + ty), (hx + ox + 4, hy + oy)])
    elif h_type == "emo":
        pygame.draw.arc(surface, h_col, (hx - head_r - 2, hy - head_r - 3, (head_r + 2) * 2, (head_r + 2) * 2), 0.1, 3.04, 7)
        bang_x = hx + face_dir * 4
        pygame.draw.polygon(surface, h_col, [(bang_x - 8, hy - 12), (bang_x + face_dir * 6, hy + 3), (bang_x + 5, hy - 10)])
    elif h_type in ("ponytail", "twintails"):
        pygame.draw.arc(surface, h_col, (hx - head_r - 1, hy - head_r - 2, (head_r + 1) * 2, (head_r + 1) * 2), 0.1, 3.04, 6)
        tail_x = hx - face_dir * (head_r + 3)
        pygame.draw.ellipse(surface, h_col, (tail_x - 5, hy - 6, 10, 16))
        if h_type == "twintails":
            pygame.draw.ellipse(surface, h_col, (hx + face_dir * (head_r - 2), hy - 4, 8, 14))
    elif h_type == "long":
        pygame.draw.rect(surface, h_col, (hx - head_r - 2, hy - 4, (head_r + 2) * 2, 18), border_radius=6)
        pygame.draw.arc(surface, h_col, (hx - head_r - 1, hy - head_r - 2, (head_r + 1) * 2, (head_r + 1) * 2), 0.1, 3.04, 6)
    elif h_type == "horns":
        for s in (-1, 1):
            pygame.draw.polygon(surface, trim, [(hx + s * 7, hy - 10), (hx + s * 14, hy - 21), (hx + s * 12, hy - 7)])
    elif h_type == "wolf_ears":
        for s in (-1, 1):
            pygame.draw.polygon(surface, h_col, [(hx + s * 5, hy - 10), (hx + s * 11, hy - 22), (hx + s * 13, hy - 8)])
    elif h_type == "crown":
        pygame.draw.arc(surface, h_col, (hx - head_r - 1, hy - head_r - 2, (head_r + 1) * 2, (head_r + 1) * 2), 0.1, 3.04, 6)
        pygame.draw.rect(surface, trim, (hx - 11, hy - 11, 22, 4), border_radius=2)
    elif h_type == "hat":
        pygame.draw.ellipse(surface, h_col, (hx - 18, hy - 12, 36, 8))
        pygame.draw.polygon(surface, h_col, [(hx - 11, hy - 10), (hx, hy - 26), (hx + 11, hy - 10)])
    else:
        pygame.draw.arc(surface, h_col, (hx - head_r - 1, hy - head_r - 2, (head_r + 1) * 2, (head_r + 1) * 2), 0.1, 3.04, 5)
# ================= hero_model_system.py (ส่วนที่ 5 / 5) =================
def draw_chibi_hero_model(surface, hero, hero_id, facing_angle, is_moving=False,
                          attack_prog=0.0, skill_pose=None, scale=1.0):
    """
    วาดโมเดลตุ๊กตา Chibi 2D ตัวเตี้ยๆ น่ารักๆ เต็มตัว (มีหัว ผม หน้าตา แขน ขา และอาวุธขยับตามท่าทาง)
    - attack_prog: ค่า 0.0 -> 1.0 สำหรับแอนิเมชันฟัน/โจมตี
    - skill_pose: None | 'spin' | 'charge' | 'dash' | 'ult'
    """
    skin_id = getattr(hero, "equipped_skin", "DEFAULT")
    spec = get_hero_skin_spec(hero_id, skin_id)
    anim_t = getattr(hero, "anim_time", pygame.time.get_ticks() * 0.001)
    is_hurt = (getattr(hero, "invuln_timer", 0.0) > 0)

    cx = int(hero.x)
    cy = int(hero.y)
    face_dir = 1 if math.cos(facing_angle) >= 0 else -1

    walk_phase = anim_t * 14.0 if is_moving else anim_t * 4.0
    bob_y = abs(math.sin(walk_phase)) * (4.0 if is_moving else 1.5) * scale
    if skill_pose == "ult":
        bob_y += 10.0 * scale

    # 1. เงาใต้เท้าบนพื้น
    pygame.draw.ellipse(surface, (15, 18, 24), (cx - int(15 * scale), cy + int(13 * scale), int(30 * scale), int(9 * scale)))

    # 2. ผ้าคลุมด้านหลัง (Cape / Scarf)
    if spec.get("cape") is not None:
        cape_wave = math.sin(anim_t * 10.0) * 4 * scale
        cape_pts = [
            (cx - face_dir * int(4 * scale), cy - int(2 * scale) - bob_y),
            (cx - face_dir * int(18 * scale), cy + int(12 * scale) - bob_y + cape_wave),
            (cx + face_dir * int(4 * scale), cy + int(13 * scale) - bob_y - cape_wave),
        ]
        pygame.draw.polygon(surface, spec["cape"], cape_pts)

    # 3. ขา 2 ข้าง (ตุ๊กตาขาสั้นป้อม ก้าวสลับซ้าย-ขวา)
    leg_swing = math.sin(walk_phase) * (6.0 if is_moving else 0.0) * scale
    foot_col = (40, 42, 52) if not is_hurt else (200, 200, 200)
    for idx, side in enumerate((-1, 1)):
        lx = cx + side * int(5 * scale) + (leg_swing if idx == 0 else -leg_swing)
        ly = cy + int(12 * scale) - (max(0, math.sin(walk_phase + idx * math.pi)) * 3 * scale if is_moving else 0)
        pygame.draw.ellipse(surface, foot_col, (int(lx - 4.5 * scale), int(ly - 3 * scale), int(9 * scale), int(7 * scale)))

    # 4. ลำตัวเตี้ยป้อมน่ารัก (Chibi Torso)
    body_y = cy + int(3 * scale) - bob_y
    body_col = (210, 210, 210) if is_hurt else spec["body"]
    body_rect = pygame.Rect(int(cx - 10 * scale), int(body_y - 8 * scale), int(20 * scale), int(16 * scale))
    pygame.draw.rect(surface, body_col, body_rect, border_radius=int(6 * scale))
    pygame.draw.rect(surface, spec["trim"], body_rect, 2, border_radius=int(6 * scale))
    pygame.draw.line(surface, spec["trim"], (body_rect.left + 2, int(body_y + 3 * scale)),
                     (body_rect.right - 2, int(body_y + 3 * scale)), 2)

    # 5. แขนซ้าย (มือเปล่าแกว่งตามจังหวะ)
    off_arm_swing = -leg_swing * 0.8
    if skill_pose in ("spin", "ult"):
        off_hx = cx - face_dir * int(14 * scale)
        off_hy = body_y - int(8 * scale)
    else:
        off_hx = cx - face_dir * int(11 * scale) + off_arm_swing
        off_hy = body_y + int(2 * scale)
    pygame.draw.circle(surface, spec["skin"], (int(off_hx), int(off_hy)), int(4 * scale))

    # 6. ศีรษะกลมโต (Chibi Big Head) + ใบหน้า + ดวงตา + ทรงผม
    head_r = int(13 * scale)
    head_x = cx + (face_dir * int(3 * scale) if skill_pose == "dash" else 0)
    head_y = int(body_y - 14 * scale)
    skin_col = (230, 230, 230) if is_hurt else spec["skin"]
    pygame.draw.circle(surface, skin_col, (head_x, head_y), head_r)
    pygame.draw.circle(surface, (55, 45, 45), (head_x, head_y), head_r, 1)

    # แก้มแดงระเรื่อเพิ่มความน่ารัก
    cheek_x = head_x + face_dir * int(6 * scale)
    pygame.draw.circle(surface, (255, 145, 155), (cheek_x, head_y + int(3 * scale)), int(2.5 * scale))

    # ดวงตากลมโตเรืองแสงมองตามทิศทาง
    eye_x = head_x + face_dir * int(5 * scale)
    eye_y = head_y - int(1 * scale)
    pygame.draw.ellipse(surface, (25, 25, 35), (eye_x - int(2 * scale), eye_y - int(3 * scale), int(4.5 * scale), int(6.5 * scale)))
    pygame.draw.circle(surface, spec["eye"], (eye_x, eye_y), int(2 * scale))
    pygame.draw.circle(surface, (255, 255, 255), (eye_x + face_dir, eye_y - 1), 1)

    # ทรงผมเอกลักษณ์ของแต่ละตัวละคร
    _draw_chibi_hair(surface, head_x, head_y, head_r, face_dir, spec)

    # 7. แขนขวา + อาวุธ (คำนวณมุมฟันดาบ / แทง / ปล่อยสกิล)
    w_angle = facing_angle
    is_glow = False
    if skill_pose == "spin":
        w_angle = anim_t * 24.0
        is_glow = True
    elif skill_pose == "charge":
        w_angle = -math.pi / 2 - face_dir * 0.4
        is_glow = True
    elif skill_pose == "ult":
        w_angle = -math.pi / 2
        is_glow = True
    elif attack_prog > 0.0:
        swing_offset = math.sin(attack_prog * math.pi) * 1.4
        w_angle = facing_angle - face_dir * (0.9 - swing_offset * 1.3)
        is_glow = True

    main_hx = cx + math.cos(w_angle) * int(11 * scale)
    main_hy = body_y + math.sin(w_angle) * int(9 * scale)
    _draw_chibi_weapon(surface, main_hx, main_hy, w_angle, spec["weapon"], spec["w_col"], glow=is_glow, scale=scale)
    pygame.draw.circle(surface, spec["skin"], (int(main_hx), int(main_hy)), int(4.2 * scale))
