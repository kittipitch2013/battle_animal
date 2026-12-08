# ================= background_system.py (ส่วนที่ 1 / 2) =================
import pygame
import math
import random

STAGE_BACKGROUNDS = [
    {"id": 1,  "name": "ทุ่งหญ้าเขียวขจี",      "bg": (34, 68, 38),   "tile": (42, 82, 46),   "accent": (75, 145, 70),  "detail": "grass",   "weather": "pollen"},
    {"id": 2,  "name": "ป่าทึบโบราณ",         "bg": (22, 46, 30),   "tile": (28, 58, 38),   "accent": (45, 95, 55),   "detail": "forest",  "weather": "leaves"},
    {"id": 3,  "name": "ทุ่งหญ้าสะวันนา",       "bg": (92, 74, 36),   "tile": (108, 88, 42),  "accent": (165, 135, 60), "detail": "savanna", "weather": "dust"},
    {"id": 4,  "name": "ทะเลทรายซาฮารา",      "bg": (145, 108, 54), "tile": (162, 122, 62), "accent": (210, 165, 88), "detail": "desert",  "weather": "sand"},
    {"id": 5,  "name": "ชายหาดทรายทอง",       "bg": (138, 122, 74), "tile": (40, 105, 145), "accent": (85, 185, 220), "detail": "beach",   "weather": "bubbles"},
    {"id": 6,  "name": "ภูเขาไฟลาวาเดือด",     "bg": (44, 20, 18),   "tile": (62, 26, 22),   "accent": (235, 85, 30),  "detail": "volcano", "weather": "embers"},
    {"id": 7,  "name": "ทุ่งหิมะเยือกแข็ง",     "bg": (130, 155, 175),"tile": (150, 178, 200),"accent": (225, 242, 255),"detail": "snow",    "weather": "snow"},
    {"id": 8,  "name": "ธารน้ำแข็งขั้วโลก",     "bg": (45, 95, 125),  "tile": (62, 125, 160), "accent": (150, 225, 255),"detail": "glacier", "weather": "snow"},
    {"id": 9,  "name": "ป่าซากุระร่วงโรย",     "bg": (68, 42, 58),   "tile": (84, 52, 72),   "accent": (245, 155, 195),"detail": "sakura",  "weather": "petals"},
    {"id": 10, "name": "ป่าใบไม้เปลี่ยนสี",     "bg": (86, 46, 26),   "tile": (105, 58, 32),  "accent": (225, 115, 45), "detail": "autumn",  "weather": "autumn"},
    {"id": 11, "name": "บึงพิษมรกต",          "bg": (28, 52, 36),   "tile": (36, 68, 45),   "accent": (95, 215, 105), "detail": "swamp",   "weather": "spores"},
    {"id": 12, "name": "ถ้ำผลึกคริสตัล",       "bg": (32, 26, 56),   "tile": (44, 36, 76),   "accent": (165, 95, 250), "detail": "crystal", "weather": "sparkles"},
    {"id": 13, "name": "ซากปรักหักพังโบราณ",   "bg": (58, 60, 56),   "tile": (72, 75, 70),   "accent": (115, 130, 110),"detail": "ruins",   "weather": "dust"},
    {"id": 14, "name": "ป้อมปราการศิลา",       "bg": (46, 50, 58),   "tile": (58, 64, 74),   "accent": (110, 120, 135),"detail": "fortress","weather": "embers"},
    {"id": 15, "name": "สุสานต้องสาป",         "bg": (26, 30, 38),   "tile": (34, 40, 50),   "accent": (85, 165, 155), "detail": "grave",   "weather": "spirits"},
    {"id": 16, "name": "มหาสมุทรใต้บาดาล",     "bg": (18, 48, 76),   "tile": (24, 64, 98),   "accent": (55, 165, 215), "detail": "ocean",   "weather": "bubbles"},
    {"id": 17, "name": "หุบเขาแกรนด์แคนยอน",   "bg": (112, 54, 36),  "tile": (134, 66, 44),  "accent": (195, 105, 65), "detail": "canyon",  "weather": "sand"},
    {"id": 18, "name": "ป่าไผ่สายหมอก",        "bg": (36, 62, 46),   "tile": (46, 78, 58),   "accent": (105, 175, 110),"detail": "bamboo",  "weather": "leaves"},
    {"id": 19, "name": "ทุ่งดอกลาเวนเดอร์",    "bg": (58, 42, 82),   "tile": (72, 52, 102),  "accent": (165, 120, 230),"detail": "lavender","weather": "petals"},
    {"id": 20, "name": "วิหารลอยฟ้าสวรรค์",     "bg": (78, 96, 128),  "tile": (98, 118, 155), "accent": (245, 220, 130),"detail": "sky",     "weather": "sparkles"},
    {"id": 21, "name": "มหานครไซเบอร์พังก์",    "bg": (18, 22, 36),   "tile": (26, 32, 52),   "accent": (45, 220, 245), "detail": "cyber",   "weather": "rain"},
    {"id": 22, "name": "เหมืองแร่ทองคำ",       "bg": (54, 44, 34),   "tile": (68, 56, 42),   "accent": (245, 195, 65), "detail": "mine",    "weather": "sparkles"},
    {"id": 23, "name": "ทุ่งเห็ดเรืองแสง",     "bg": (24, 34, 52),   "tile": (32, 46, 70),   "accent": (65, 235, 195), "detail": "mushroom","weather": "spores"},
    {"id": 24, "name": "ดินแดนรกร้างนิวเคลียร์", "bg": (56, 58, 42),   "tile": (70, 72, 52),   "accent": (175, 205, 65), "detail": "waste",   "weather": "embers"},
    {"id": 25, "name": "หุบเขาแสงออโรร่า",     "bg": (22, 42, 54),   "tile": (30, 56, 72),   "accent": (75, 240, 165), "detail": "aurora",  "weather": "snow"},
    {"id": 26, "name": "ลานประลองโคลอสเซียม",  "bg": (108, 86, 58),  "tile": (126, 102, 70), "accent": (185, 150, 95), "detail": "arena",   "weather": "dust"},
    {"id": 27, "name": "ป่าเลือดจันทรา",       "bg": (48, 18, 28),   "tile": (64, 24, 38),   "accent": (210, 55, 85),  "detail": "crimson", "weather": "petals"},
    {"id": 28, "name": "ห้วงอวกาศเนบิวลา",     "bg": (14, 14, 26),   "tile": (22, 22, 40),   "accent": (140, 110, 245),"detail": "space",   "weather": "stars"},
]
# ================= background_system.py (ส่วนที่ 2 / 2) =================
class StageBackgroundManager:
    def __init__(self):
        self.current_stage = -1
        self.current_size = (0, 0)
        self.cached_surface = None
        self.particles = []
        self.anim_time = 0.0
        self.theme = STAGE_BACKGROUNDS[0]

    def _get_theme_for_stage(self, stage_num):
        idx = (max(1, int(stage_num)) - 1) % len(STAGE_BACKGROUNDS)
        return STAGE_BACKGROUNDS[idx]

    def _build_static_surface(self, w, h, theme):
        surf = pygame.Surface((w, h))
        surf.fill(theme["bg"])
        rng = random.Random(theme["id"] * 9973)

        tile_col = theme["tile"]
        acc_col = theme["accent"]
        detail = theme["detail"]

        step = 64
        for gx in range(0, w + step, step):
            for gy in range(0, h + step, step):
                if ((gx // step) + (gy // step)) % 2 == 0:
                    pygame.draw.rect(surf, tile_col, (gx, gy, step, step))

        if detail in ("grass", "savanna", "lavender", "sakura", "autumn", "crimson"):
            for _ in range(180):
                px, py = rng.randint(10, w - 10), rng.randint(10, h - 10)
                if detail in ("sakura", "lavender", "crimson"):
                    pygame.draw.circle(surf, acc_col, (px, py), rng.randint(2, 4))
                else:
                    pygame.draw.line(surf, acc_col, (px, py), (px - 3, py - 8), 2)
                    pygame.draw.line(surf, acc_col, (px, py), (px + 4, py - 7), 2)

        elif detail in ("forest", "bamboo", "swamp", "mushroom"):
            for _ in range(55):
                px, py = rng.randint(20, w - 20), rng.randint(20, h - 20)
                r = rng.randint(14, 28)
                pygame.draw.circle(surf, tile_col, (px, py), r)
                pygame.draw.circle(surf, acc_col, (px, py), r, 2)
                if detail == "mushroom":
                    pygame.draw.circle(surf, (255, 255, 255), (px - 5, py - 4), 2)

        elif detail in ("desert", "canyon", "arena", "waste"):
            for y in range(40, h, 85):
                pts = [(x, y + int(math.sin(x * 0.015 + y) * 14)) for x in range(0, w + 40, 40)]
                if len(pts) > 1:
                    pygame.draw.lines(surf, acc_col, False, pts, 3)

        elif detail in ("beach", "ocean"):
            if detail == "beach":
                sea_x = int(w * 0.62)
                pygame.draw.rect(surf, tile_col, (sea_x, 0, w - sea_x, h))
                pygame.draw.line(surf, acc_col, (sea_x, 0), (sea_x, h), 8)
                pygame.draw.line(surf, (230, 248, 255), (sea_x - 4, 0), (sea_x - 4, h), 3)
            for _ in range(45):
                px, py = rng.randint(20, w - 20), rng.randint(20, h - 20)
                pygame.draw.arc(surf, acc_col, (px, py, 36, 14), 0.2, 2.9, 2)

        elif detail == "volcano":
            for _ in range(18):
                sx, sy = rng.randint(40, w - 40), rng.randint(40, h - 40)
                pts = [(sx, sy)]
                for _ in range(5):
                    sx += rng.randint(-55, 55)
                    sy += rng.randint(-45, 45)
                    pts.append((sx, sy))
                pygame.draw.lines(surf, acc_col, False, pts, 4)
                pygame.draw.lines(surf, (255, 210, 90), False, pts, 1)

        elif detail in ("snow", "glacier", "aurora"):
            for _ in range(50):
                px, py = rng.randint(20, w - 20), rng.randint(20, h - 20)
                r = rng.randint(16, 36)
                pygame.draw.polygon(surf, acc_col, [(px, py - r), (px + r, py), (px, py + r), (px - r, py)], 2)

        elif detail in ("crystal", "mine", "sky"):
            for _ in range(42):
                px, py = rng.randint(20, w - 20), rng.randint(20, h - 20)
                pts = [(px, py - 14), (px + 9, py), (px, py + 14), (px - 9, py)]
                pygame.draw.polygon(surf, acc_col, pts, 2)

        elif detail in ("ruins", "fortress", "grave", "cyber"):
            for gx in range(0, w, 96):
                pygame.draw.line(surf, acc_col, (gx, 0), (gx, h), 1)
            for gy in range(0, h, 96):
                pygame.draw.line(surf, acc_col, (0, gy), (w, gy), 1)
            for _ in range(28):
                px, py = rng.randint(30, w - 30), rng.randint(30, h - 30)
                pygame.draw.rect(surf, acc_col, (px - 14, py - 10, 28, 20), 2)

        elif detail == "space":
            for _ in range(160):
                px, py = rng.randint(5, w - 5), rng.randint(5, h - 5)
                col = acc_col if rng.random() < 0.35 else (235, 240, 255)
                pygame.draw.circle(surf, col, (px, py), rng.randint(1, 3))

        return surf

    def _init_particles(self, w, h, weather):
        self.particles.clear()
        for _ in range(45):
            self.particles.append({
                "x": random.uniform(0, w),
                "y": random.uniform(0, h),
                "spd": random.uniform(25, 85),
                "size": random.randint(2, 4),
                "phase": random.uniform(0, math.pi * 2),
                "type": weather
            })

    def update_and_draw(self, surface, stage_num, dt):
        w, h = surface.get_size()
        self.anim_time += dt

        if stage_num != self.current_stage or (w, h) != self.current_size or self.cached_surface is None:
            self.current_stage = stage_num
            self.current_size = (w, h)
            self.theme = self._get_theme_for_stage(stage_num)
            self.cached_surface = self._build_static_surface(w, h, self.theme)
            self._init_particles(w, h, self.theme["weather"])

        surface.blit(self.cached_surface, (0, 0))

        w_type = self.theme["weather"]
        acc = self.theme["accent"]
        for p in self.particles:
            if w_type in ("snow", "leaves", "petals", "autumn", "rain"):
                p["y"] += p["spd"] * (2.6 if w_type == "rain" else 0.75) * dt
                p["x"] += math.sin(self.anim_time * 2.0 + p["phase"]) * (18.0 if w_type != "rain" else 4.0) * dt
            elif w_type in ("embers", "bubbles", "spores", "spirits"):
                p["y"] -= p["spd"] * 0.65 * dt
                p["x"] += math.cos(self.anim_time * 1.8 + p["phase"]) * 15.0 * dt
            elif w_type in ("sand", "dust"):
                p["x"] += p["spd"] * 1.5 * dt
                p["y"] += math.sin(self.anim_time + p["phase"]) * 10.0 * dt
            else:
                p["x"] += math.cos(self.anim_time + p["phase"]) * 8.0 * dt
                p["y"] += math.sin(self.anim_time + p["phase"]) * 8.0 * dt

            if p["y"] > h + 10: p["y"] = -10
            if p["y"] < -10: p["y"] = h + 10
            if p["x"] > w + 10: p["x"] = -10
            if p["x"] < -10: p["x"] = w + 10

            ix, iy = int(p["x"]), int(p["y"])
            if w_type == "rain":
                pygame.draw.line(surface, acc, (ix, iy), (ix - 2, iy + 10), 1)
            elif w_type == "snow":
                pygame.draw.circle(surface, (245, 250, 255), (ix, iy), p["size"])
            elif w_type == "bubbles":
                pygame.draw.circle(surface, acc, (ix, iy), p["size"] + 1, 1)
            else:
                pygame.draw.circle(surface, acc, (ix, iy), p["size"])

    def get_current_bg_name(self):
        return self.theme["name"]
