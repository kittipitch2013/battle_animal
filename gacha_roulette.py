# ================= gacha_roulette.py =================
import pygame
import random
import math
from settings import *

GOLD_BRIGHT = globals().get("GOLD_BRIGHT", (255, 225, 105))


class GachaRouletteUI:
    def __init__(self):
        self.active = False
        self.title = ""
        self.strip = []          # รายการกล่องสี่เหลี่ยมบนสายพาน [{"name": ..., "rarity": ..., "color": ...}]
        self.win_index = 28      # ตำแหน่งช่องที่ถูกรางวัลจริง
        self.won_items = []      # รายการของที่ได้ทั้งหมด (1 ชิ้น หรือ 10 ชิ้น)
        self.scroll_x = 0.0
        self.target_x = 0.0
        self.vel_x = 0.0
        self.finished = False
        self.card_w = 155
        self.card_h = 165
        self.gap = 12
        self.last_tick_idx = -1

    def start_spin(self, title, pool_items, won_items):
        """
        pool_items: list of dict {"name": str, "rarity": str, "color": tuple} สำหรับสุ่มใส่สายพานหลอกตา
        won_items: list of dict {"name": str, "rarity": str, "color": tuple} ของรางวัลที่ได้จริง (1 หรือ 10 ชิ้น)
        """
        if not won_items:
            return
        self.active = True
        self.title = title
        self.won_items = list(won_items)
        self.finished = False

        # เลือกชิ้นที่หายากที่สุดในรอบนั้นมาโชว์ตรงจุดหยุดของสายพาน
        rarity_rank = {"Mythic": 5, "Legendary": 4, "Epic": 3, "Rare": 2, "Common": 1}
        best_won = max(won_items, key=lambda x: rarity_rank.get(x.get("rarity", "Common"), 0))

        total_slots = 38
        self.win_index = 30
        self.strip = []
        fallback_pool = pool_items if pool_items else won_items

        for i in range(total_slots):
            if i == self.win_index:
                self.strip.append(best_won)
            else:
                self.strip.append(random.choice(fallback_pool))

        step = self.card_w + self.gap
        # สุ่มจุดตกให้อยู่ภายในกรอบของช่องที่ win_index (ไม่ตกขอบ)
        jitter = random.uniform(-self.card_w * 0.28, self.card_w * 0.28)
        self.target_x = self.win_index * step + jitter
        self.scroll_x = 0.0
        self.vel_x = 2400.0
        self.last_tick_idx = -1

    def skip_or_close(self):
        if not self.finished:
            self.scroll_x = self.target_x
            self.finished = True
        else:
            self.active = False

    def update(self, dt):
        if not self.active or self.finished:
            return
        rem = self.target_x - self.scroll_x
        if rem <= 1.5:
            self.scroll_x = self.target_x
            self.finished = True
            return

        # ความเร็ววิ่งจากเร็วจัดแล้วค่อยๆ ชะลอลงเรื่อยๆ จนหยุดสนิท
        speed = max(55.0, rem * 2.65)
        self.scroll_x = min(self.target_x, self.scroll_x + speed * dt)

    def draw(self, surface, mouse_pos):
        if not self.active:
            return []
        w, h = surface.get_size()

        overlay = pygame.Surface((w, h), pygame.SRCALPHA)
        overlay.fill((8, 10, 16, 225))
        surface.blit(overlay, (0, 0))

        box_w = min(1060, w - 60)
        box_h = 520 if len(self.won_items) > 1 else 410
        box = pygame.Rect(w // 2 - box_w // 2, h // 2 - box_h // 2, box_w, box_h)

        pygame.draw.rect(surface, (24, 28, 40), box, border_radius=18)
        pygame.draw.rect(surface, GOLD_BRIGHT, box, 3, border_radius=18)

        hdr = font_lg.render(self.title, True, GOLD_BRIGHT)
        surface.blit(hdr, (box.centerx - hdr.get_width() // 2, box.y + 18))

        # --- กรอบสายพานกล่องสี่เหลี่ยมวิ่งเลื่อน ---
        track_rect = pygame.Rect(box.x + 24, box.y + 66, box_w - 48, self.card_h + 26)
        pygame.draw.rect(surface, (14, 17, 24), track_rect, border_radius=12)
        pygame.draw.rect(surface, (75, 90, 120), track_rect, 2, border_radius=12)

        old_clip = surface.get_clip()
        surface.set_clip(track_rect.inflate(-6, -6))

        step = self.card_w + self.gap
        center_screen_x = track_rect.centerx
        cy = track_rect.y + 13

        for idx, item in enumerate(self.strip):
            cx = center_screen_x - (self.card_w // 2) + (idx * step) - self.scroll_x
            if cx + self.card_w < track_rect.left - 20 or cx > track_rect.right + 20:
                continue

            col = item.get("color", CYAN)
            c_rect = pygame.Rect(int(cx), int(cy), self.card_w, self.card_h)
            is_winner_card = (self.finished and idx == self.win_index)

            bg_c = (45, 52, 74) if is_winner_card else (28, 33, 46)
            pygame.draw.rect(surface, bg_c, c_rect, border_radius=10)
            pygame.draw.rect(surface, GOLD_BRIGHT if is_winner_card else col, c_rect, 4 if is_winner_card else 2, border_radius=10)

            # แถบสีระดับความหายากด้านบนกล่อง
            pygame.draw.rect(surface, col, (c_rect.x + 8, c_rect.y + 8, self.card_w - 16, 8), border_radius=4)

            # ไอคอนเพชร/กล่องตรงกลางการ์ด
            ic_x, ic_y = c_rect.centerx, c_rect.y + 62
            pygame.draw.polygon(surface, col, [(ic_x, ic_y - 20), (ic_x + 18, ic_y), (ic_x, ic_y + 20), (ic_x - 18, ic_y)])
            pygame.draw.polygon(surface, WHITE, [(ic_x, ic_y - 20), (ic_x + 18, ic_y), (ic_x, ic_y + 20), (ic_x - 18, ic_y)], 2)

            # ชื่อไอเทม & ระดับ (แปลภาษาก่อน แล้วค่อยปรับขนาดไม่ให้ล้นกล่อง)
            nm = str(item.get("name", ""))
            nm_s = font_sm.render(nm, True, WHITE)
            if nm_s.get_width() > self.card_w - 14:
                nm_s = pygame.transform.smoothscale(nm_s, (self.card_w - 14, nm_s.get_height()))
            rk_s = font_sm.render(str(item.get("rarity", "")), True, col)
            surface.blit(nm_s, (c_rect.centerx - nm_s.get_width() // 2, c_rect.y + 102))
            surface.blit(rk_s, (c_rect.centerx - rk_s.get_width() // 2, c_rect.y + 128))

        surface.set_clip(old_clip)

        # --- เข็มชี้สีทองตรงกลางสายพาน ---
        mx = track_rect.centerx
        pygame.draw.line(surface, GOLD_BRIGHT, (mx, track_rect.top - 4), (mx, track_rect.bottom + 4), 4)
        pygame.draw.polygon(surface, GOLD_BRIGHT, [(mx - 12, track_rect.top - 6), (mx + 12, track_rect.top - 6), (mx, track_rect.top + 8)])
        pygame.draw.polygon(surface, GOLD_BRIGHT, [(mx - 12, track_rect.bottom + 6), (mx + 12, track_rect.bottom + 6), (mx, track_rect.bottom - 8)])

        # --- ส่วนแสดงผลรางวัลเมื่อหยุดหมุน ---
        res_y = track_rect.bottom + 14
        if not self.finished:
            wait_s = font_md.render("กำลังสุ่มรางวัล... กดปุ่มด้านล่างเพื่อข้ามอนิเมชัน", True, CYAN)
            surface.blit(wait_s, (box.centerx - wait_s.get_width() // 2, res_y + 16))
        else:
            if len(self.won_items) == 1:
                w_item = self.won_items[0]
                w_col = w_item.get("color", GOLD_BRIGHT)
                win_s = font_lg.render(f"ยินดีด้วย! ได้รับ: {w_item['name']}  [{w_item['rarity']}]", True, w_col)
                surface.blit(win_s, (box.centerx - win_s.get_width() // 2, res_y + 14))
            else:
                # แสดงตาราง 10 ชิ้น (2 แถว x 5 ช่อง)
                hdr_10 = font_md.render("สรุปรางวัลทั้งหมด 10 ครั้ง:", True, GOLD_BRIGHT)
                surface.blit(hdr_10, (box.x + 28, res_y))
                cols = 5
                gw = (box_w - 56 - (cols - 1) * 8) // cols
                gh = 64
                for idx, it in enumerate(self.won_items[:10]):
                    r_i, c_i = idx // cols, idx % cols
                    gx = box.x + 28 + c_i * (gw + 8)
                    gy = res_y + 30 + r_i * (gh + 8)
                    gr = pygame.Rect(gx, gy, gw, gh)
                    ic = it.get("color", CYAN)
                    pygame.draw.rect(surface, (30, 36, 52), gr, border_radius=8)
                    pygame.draw.rect(surface, ic, gr, 2, border_radius=8)
                    t_nm = str(it.get("name", ""))
                    s1 = font_sm.render(t_nm, True, WHITE)
                    if s1.get_width() > gw - 10:
                        s1 = pygame.transform.smoothscale(s1, (gw - 10, s1.get_height()))
                    s2 = font_sm.render(str(it.get("rarity", "")), True, ic)
                    surface.blit(s1, (gr.centerx - s1.get_width() // 2, gr.y + 10))
                    surface.blit(s2, (gr.centerx - s2.get_width() // 2, gr.y + 34))

        # --- ปุ่มกด ข้าม / ตกลงรับรางวัล ---
        btn_rect = pygame.Rect(box.centerx - 130, box.bottom - 62, 260, 46)
        btn_col = (55, 195, 95) if self.finished else (225, 145, 45)
        btn_lbl = "ตกลง / รับรางวัล" if self.finished else "ข้ามอนิเมชัน >>"
        pygame.draw.rect(surface, btn_col, btn_rect, border_radius=12)
        pygame.draw.rect(surface, WHITE, btn_rect, 2, border_radius=12)
        bt = font_md.render(btn_lbl, True, WHITE)
        surface.blit(bt, (btn_rect.centerx - bt.get_width() // 2, btn_rect.centery - bt.get_height() // 2))

        return [("ROULETTE_BTN", btn_rect)]
