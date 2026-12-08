# ================= stage_system.py (ส่วนที่ 1 / 5) =================
import pygame
import random
from settings import *

GOLD_BRIGHT = (255, 225, 105)
MAX_STAGE_NUM = 250

WORLD_META = [
    {"id": 1, "label": "WORLD 1", "sub": "4 เผ่าหลัก (ขาว/แดง/ดำ/ทอง)", "range": (1, 50), "color": (70, 220, 140),
     "locked_future": False},
    {"id": 2, "label": "WORLD 2", "sub": "เอเลี่ยน/สายฟ้า/โลหะ/เทพ", "range": (51, 100), "color": (245, 185, 65),
     "locked_future": False},
    {"id": 3, "label": "WORLD 3", "sub": "กระดูก/ปีศาจ/ดาว/AI/น้ำ", "range": (101, 150), "color": (65, 205, 255),
     "locked_future": False},
    {"id": 4, "label": "WORLD 4", "sub": "ซอมบี้/น้ำแข็ง/Venom", "range": (151, 200), "color": (245, 85, 75),
     "locked_future": False},
    {"id": 5, "label": "WORLD 5", "sub": "ซากวัตถุ/คิง/อากุ", "range": (201, 250), "color": (255, 215, 75),
     "locked_future": False},
    {"id": 6, "label": "WORLD VIP", "sub": "ดันเจี้ยนมหาสมบัติ", "range": (251, 260), "color": (215, 120, 255),
     "locked_future": False},
    {"id": 7, "label": "WORLD EVENT", "sub": "เร็วๆ นี้", "range": (0, 0), "color": (255, 140, 185),
     "locked_future": True},
]

STAGE_CONFIGS = {}


def _build_all_250_stages():
    from stage_waves_data import generate_stage_10_waves
    for w_num in range(1, 6):
        start_st = (w_num - 1) * 50 + 1
        for local_i in range(1, 51):
            st_num = start_st + local_i - 1
            is_b = (local_i % 5 == 0)
            waves, tribe_lbl, mode_lbl = generate_stage_10_waves(w_num, local_i, is_b)
            st_name = f"ด่าน {st_num}: {tribe_lbl} ({mode_lbl})" + (" [BOSS]" if is_b else "")
            base_rew = 150 if st_num == 1 else (4500 * (w_num - 1) + local_i * 240)
            STAGE_CONFIGS[st_num] = {
                "name": st_name,
                "reward": base_rew,
                "waves": waves,
            }

    vip_world_map = {
        1: (1, 18), 2: (1, 45),
        3: (2, 15), 4: (2, 32), 5: (2, 50),
        6: (3, 22), 7: (3, 48),
        8: (4, 24), 9: (4, 50),
        10: (5, 50),
    }
    for idx_v in range(1, 11):
        st_num = 250 + idx_v
        ref_world, ref_local = vip_world_map[idx_v]
        is_b = (idx_v in (2, 5, 7, 9, 10))
        waves, tribe_lbl, _ = generate_stage_10_waves(ref_world, ref_local, is_b)
        STAGE_CONFIGS[st_num] = {
            "name": f"VIP {idx_v}: มหาสมบัติโลก {ref_world} ({tribe_lbl})" + (" [BOSS]" if is_b else ""),
            "reward": 20000 + idx_v * 8000,
            "vip_diamonds": 300,
            "waves": waves,
        }


_build_all_250_stages()
# ================= stage_system.py (ส่วนที่ 2 / 5) =================
class StageSystem:
    def __init__(self):
        self.unlocked_stage = 1
        self.vip_unlocked_stage = 251
        self.has_vip_pass = False
        self.selected_stage = 1
        self.selected_world = 1
        self.map_page = 0
        self.show_stage_enemies_popup = False

    def get_world_of_stage(self, stage_num):
        if 251 <= stage_num <= 260:
            return 6
        return max(1, min(5, (max(1, stage_num) - 1) // 50 + 1))

    def on_stage_cleared(self, stage_num):
        if 251 <= stage_num <= 260:
            if stage_num >= self.vip_unlocked_stage and self.vip_unlocked_stage < 260:
                self.vip_unlocked_stage = stage_num + 1
            return
        if stage_num >= self.unlocked_stage and self.unlocked_stage < MAX_STAGE_NUM:
            self.unlocked_stage = stage_num + 1

    def to_dict(self):
        return {
            "unlocked_stage": self.unlocked_stage,
            "vip_unlocked_stage": self.vip_unlocked_stage,
            "selected_stage": self.selected_stage,
        }

    def from_dict(self, data):
        if isinstance(data, dict):
            self.unlocked_stage = max(1, min(MAX_STAGE_NUM, int(data.get("unlocked_stage", 1))))
            self.vip_unlocked_stage = max(251, min(260, int(data.get("vip_unlocked_stage", 251))))
            raw_sel = int(data.get("selected_stage", 1))
            if 251 <= raw_sel <= 260:
                self.selected_stage = min(self.vip_unlocked_stage, raw_sel)
                self.selected_world = 6
                self.map_page = 0
            else:
                self.selected_stage = max(1, min(self.unlocked_stage, raw_sel))
                self.selected_world = self.get_world_of_stage(self.selected_stage)
                self.map_page = ((self.selected_stage - 1) % 50) // 10

    def _draw_world_sidebar(self, surface, mouse_pos, h):
        side_w = 185
        pygame.draw.rect(surface, (20, 24, 34), (0, 60, side_w, h - 60))
        pygame.draw.line(surface, (65, 78, 105), (side_w, 60), (side_w, h), 2)

        btns = []
        btn_h = max(62, (h - 90) // len(WORLD_META) - 8)
        for idx, wm in enumerate(WORLD_META):
            wid = wm["id"]
            wy = 72 + idx * (btn_h + 8)
            rect = pygame.Rect(10, wy, side_w - 20, btn_h)
            is_cur = (self.selected_world == wid)
            col = wm["color"]

            if wid == 6:
                unlocked_w = bool(self.has_vip_pass)
            elif wm["locked_future"]:
                unlocked_w = True
            else:
                w_start = wm["range"][0]
                unlocked_w = (self.unlocked_stage >= w_start)

            bg = (46, 56, 82) if is_cur else ((28, 34, 48) if unlocked_w else (20, 22, 28))
            bd = GOLD_BRIGHT if is_cur else (col if unlocked_w else (60, 65, 75))
            pygame.draw.rect(surface, bg, rect, border_radius=10)
            pygame.draw.rect(surface, bd, rect, 3 if is_cur else 1, border_radius=10)

            pygame.draw.rect(surface, col if unlocked_w else GRAY, (rect.x + 4, rect.y + 8, 5, btn_h - 16),
                             border_radius=3)

            lbl_s = font_md.render(wm["label"], True, GOLD_BRIGHT if is_cur else (col if unlocked_w else GRAY))
            surface.blit(lbl_s, (rect.x + 16, rect.y + 8))

            if wid == 6:
                sub_str = "ด่าน 251-260" if unlocked_w else "ต้องมี VIP 199บ."
            elif wm["locked_future"]:
                sub_str = "เร็วๆ นี้ (Soon)"
            elif unlocked_w:
                s_min, s_max = wm["range"]
                sub_str = f"ด่าน {s_min}-{s_max}"
            else:
                sub_str = f"ผ่านด่าน {wm['range'][0] - 1}"

            sub_s = font_sm.render(sub_str, True, WHITE if unlocked_w else GRAY)
            surface.blit(sub_s, (rect.x + 16, rect.y + 34))

            btns.append(("SELECT_WORLD", wid, rect))
        return side_w, btns
# ================= stage_system.py (ส่วนที่ 3 / 5) =================
    def draw_map_screen(self, surface, mouse_pos, menu):
        w, h = surface.get_size()
        surface.fill((16, 20, 28))
        btns = []

        pygame.draw.rect(surface, (26, 30, 42), (0, 0, w, 60))
        pygame.draw.line(surface, (70, 85, 110), (0, 60), (w, 60), 2)
        title = font_lg.render(f"แผนที่เลือกโลก & ด่าน (5 โลก / {MAX_STAGE_NUM} ด่าน + VIP)", True, GOLD_BRIGHT)
        surface.blit(title, (24, 13))
        prog_txt = font_md.render(f"ปลดล็อก: {self.unlocked_stage}/{MAX_STAGE_NUM} ด่าน   |   Gold: {menu.gold:,}",
                                  True, CYAN)
        surface.blit(prog_txt, (w - prog_txt.get_width() - 28, 17))

        side_w, world_btns = self._draw_world_sidebar(surface, mouse_pos, h)
        btns.extend(world_btns)

        content_x = side_w + 18
        content_w = w - content_x - 20

        if self.selected_world == 7 or (self.selected_world == 6 and not self.has_vip_pass):
            w_meta = WORLD_META[self.selected_world - 1]
            box = pygame.Rect(content_x + 40, h // 2 - 140, content_w - 80, 260)
            pygame.draw.rect(surface, (28, 32, 46), box, border_radius=16)
            pygame.draw.rect(surface, w_meta["color"], box, 3, border_radius=16)

            if self.selected_world == 6:
                t1 = font_lg.render("WORLD VIP — ดันเจี้ยนมหาสมบัติ (10 ด่านพิเศษ)", True, w_meta["color"])
                t2 = font_md.render("ปลดล็อกทันทีเมื่อซื้อ Game Pass VIP (199 บาท) ในร้านค้า SHOP!", True, WHITE)
                t3 = font_sm.render("(ไม่ต้องรอผ่านด่าน 200 — ซื้อ VIP แล้วเข้าลุยด่าน 251-260 ได้เลย!)", True,
                                    GOLD_BRIGHT)
                surface.blit(t3, (box.centerx - t3.get_width() // 2, box.y + 168))
            else:
                t1 = font_lg.render(f"{w_meta['label']} — เปิดให้บริการเร็วๆ นี้!", True, w_meta["color"])
                t2 = font_md.render("พื้นที่นี้เตรียมไว้สำหรับดันเจี้ยนพิเศษและกิจกรรมในอัปเดตถัดไป", True, WHITE)

            surface.blit(t1, (box.centerx - t1.get_width() // 2, box.y + 60))
            surface.blit(t2, (box.centerx - t2.get_width() // 2, box.y + 120))

            back_rect = pygame.Rect(content_x + content_w // 2 - 115, h - 78, 230, 52)
            pygame.draw.rect(surface, (85, 90, 105), back_rect, border_radius=12)
            pygame.draw.rect(surface, WHITE, back_rect, 2, border_radius=12)
            bt = font_md.render("กลับหน้าหลัก", True, WHITE)
            surface.blit(bt, (back_rect.centerx - bt.get_width() // 2, back_rect.centery - bt.get_height() // 2))
            btns.append(("BACK", None, back_rect))
            return btns

        is_vip_world = (self.selected_world == 6)
        w_meta = WORLD_META[self.selected_world - 1]
        cur_z_col = w_meta["color"]

        if is_vip_world:
            if not (251 <= self.selected_stage <= 260):
                self.selected_stage = 251
            self.map_page = 0
            world_start_stage = 251
            z_surf = font_md.render(
                "WORLD VIP : ดันเจี้ยนมหาสมบัติ (VIP 1-2 โลก1 | 3-5 โลก2 | 6-7 โลก3 | 8-9 โลก4 | 10 โลก5)", True,
                cur_z_col)
            surface.blit(z_surf, (content_x + content_w // 2 - z_surf.get_width() // 2, 82))
        else:
            if not (1 <= self.selected_stage <= MAX_STAGE_NUM):
                self.selected_stage = min(self.unlocked_stage, (self.selected_world - 1) * 50 + 1)
            world_start_stage = (self.selected_world - 1) * 50 + 1
            self.map_page = max(0, min(4, self.map_page))

            tab_y = 68
            tab_gap = 8
            tab_w = (content_w - tab_gap * 4) // 5
            for p_idx in range(5):
                tx = content_x + p_idx * (tab_w + tab_gap)
                t_rect = pygame.Rect(tx, tab_y, tab_w, 36)
                is_cur_p = (self.map_page == p_idx)
                s_start = world_start_stage + p_idx * 10
                s_end = s_start + 9
                has_unlock = (self.unlocked_stage >= s_start)

                bg_t = (48, 60, 86) if is_cur_p else ((28, 34, 46) if has_unlock else (20, 22, 28))
                bd_t = GOLD_BRIGHT if is_cur_p else (cur_z_col if has_unlock else (60, 65, 75))
                pygame.draw.rect(surface, bg_t, t_rect, border_radius=8)
                pygame.draw.rect(surface, bd_t, t_rect, 2 if is_cur_p else 1, border_radius=8)

                lbl_t = font_sm.render(f"ด่าน {s_start} - {s_end}", True,
                                       GOLD_BRIGHT if is_cur_p else (WHITE if has_unlock else GRAY))
                surface.blit(lbl_t,
                             (t_rect.centerx - lbl_t.get_width() // 2, t_rect.centery - lbl_t.get_height() // 2))
                btns.append(("MAP_PAGE", p_idx, t_rect))

            z_surf = font_md.render(f"{w_meta['label']} : {w_meta['sub']}  (โซนที่ {self.map_page + 1}/5)", True,
                                    cur_z_col)
            surface.blit(z_surf, (content_x + content_w // 2 - z_surf.get_width() // 2, 110))
# ================= stage_system.py (ส่วนที่ 4 / 5) =================
        cols = 5
        node_w = min(195, (content_w - 40) // cols)
        node_h = 138
        gap_x = (content_w - cols * node_w) // max(1, cols - 1)
        row_ys = [148, 315]
        page_offset = world_start_stage - 1 + self.map_page * 10
        cur_unlocked_limit = self.vip_unlocked_stage if is_vip_world else self.unlocked_stage

        centers = {}
        for local_i in range(1, 11):
            st_num = page_offset + local_i
            r_idx = (local_i - 1) // cols
            c_idx = (local_i - 1) % cols
            if r_idx == 1:
                c_idx = (cols - 1) - c_idx
            nx = content_x + c_idx * (node_w + gap_x)
            ny = row_ys[r_idx]
            centers[st_num] = (nx + node_w // 2, ny + node_h // 2)

        for local_i in range(1, 10):
            st_num = page_offset + local_i
            p1 = centers[st_num]
            p2 = centers[st_num + 1]
            line_col = GREEN if st_num < cur_unlocked_limit else (65, 70, 85)
            pygame.draw.line(surface, line_col, p1, p2, 5)

        for local_i in range(1, 11):
            st_num = page_offset + local_i
            r_idx = (local_i - 1) // cols
            c_idx = (local_i - 1) % cols
            if r_idx == 1:
                c_idx = (cols - 1) - c_idx
            nx = content_x + c_idx * (node_w + gap_x)
            ny = row_ys[r_idx]
            rect = pygame.Rect(nx, ny, node_w, node_h)

            is_unlocked = (st_num <= cur_unlocked_limit)
            is_cleared = (st_num < cur_unlocked_limit)
            is_sel = (st_num == self.selected_stage)
            is_boss_st = (st_num % 5 == 0) if not is_vip_world else ((st_num - 250) in (2, 5, 7, 9, 10))
            hover = rect.collidepoint(mouse_pos) and is_unlocked

            if not is_unlocked:
                bg, bd = (22, 24, 30), (60, 65, 78)
            elif is_sel:
                bg, bd = (46, 62, 90), GOLD_BRIGHT
            elif is_cleared:
                bg, bd = (28, 52, 46), GREEN
            else:
                bg = (40, 48, 68) if hover else (30, 35, 48)
                bd = RED if is_boss_st else cur_z_col

            pygame.draw.rect(surface, bg, rect, border_radius=14)
            pygame.draw.rect(surface, bd, rect, 3 if is_sel else 2, border_radius=14)

            if is_boss_st:
                b_badge = pygame.Rect(rect.right - 48, ny + 8, 42, 20)
                pygame.draw.rect(surface, (180, 40, 40) if is_unlocked else (60, 35, 35), b_badge, border_radius=5)
                bs = font_sm.render("BOSS", True, YELLOW if is_unlocked else GRAY)
                surface.blit(bs, (b_badge.centerx - bs.get_width() // 2, b_badge.centery - bs.get_height() // 2))

            disp_lbl = f"VIP {st_num - 250}" if is_vip_world else f"ด่าน {st_num}"
            st_lbl = font_lg.render(disp_lbl, True, GOLD_BRIGHT if is_unlocked else GRAY)
            surface.blit(st_lbl, (rect.centerx - st_lbl.get_width() // 2, ny + 10))

            if is_unlocked:
                st_info = STAGE_CONFIGS[st_num]
                short_nm = st_info["name"].split(": ")[-1].replace(" [BOSS]", "")
                nm_s = font_sm.render(short_nm[:16], True, WHITE)
                surface.blit(nm_s, (rect.centerx - nm_s.get_width() // 2, ny + 48))

                rw_txt = f"+{st_info['reward']//1000}k G +300💎" if is_vip_world else f"+{st_info['reward']:,} G"
                rw_s = font_sm.render(rw_txt, True, YELLOW)
                surface.blit(rw_s, (rect.centerx - rw_s.get_width() // 2, ny + 74))

                status_str = "ผ่านแล้ว ✓" if is_cleared else ("กดซ้ำดูเวฟ" if is_sel else "พร้อมลุย!")
                status_col = GREEN if is_cleared else (GOLD_BRIGHT if is_sel else CYAN)
                st_s = font_sm.render(status_str, True, status_col)
                surface.blit(st_s, (rect.centerx - st_s.get_width() // 2, ny + 102))
                btns.append(("SELECT_STAGE", st_num, rect))
            else:
                lock_s = font_md.render("ล็อกอยู่", True, RED)
                req_lbl = f"ผ่าน VIP {st_num - 251}" if is_vip_world else f"ผ่านด่าน {st_num - 1}"
                req_s = font_sm.render(req_lbl, True, GRAY)
                surface.blit(lock_s, (rect.centerx - lock_s.get_width() // 2, ny + 54))
                surface.blit(req_s, (rect.centerx - req_s.get_width() // 2, ny + 88))
# ================= stage_system.py (ส่วนที่ 5 / 5) =================
        try:
            import balance_patch as _bp
            d_info = _bp.get_difficulty_info()
            d_lbl = f"{d_info['short']} (HP {int(d_info['hp_mult']*100)}%)"
            d_bonus_txt = f"  |  โบนัสความยาก: ทอง x{d_info['gold_mult']:.2f} / เพชร +{int((d_info['diamond_mult']-1)*100)}%"
            d_col = d_info["color"]
        except Exception:
            d_lbl = "★ (HP 25%)"
            d_bonus_txt = "  |  โบนัสความยาก: ทอง x1.00 / เพชร +0%"
            d_col = (110, 235, 140)

        cur_cfg = STAGE_CONFIGS[self.selected_stage]
        info_bar = pygame.Rect(content_x, h - 146, content_w, 50)
        pygame.draw.rect(surface, (26, 32, 44), info_bar, border_radius=12)
        pygame.draw.rect(surface, cur_z_col, info_bar, 2, border_radius=12)
        extra_gem_txt = f" + {cur_cfg['vip_diamonds']} เพชร" if cur_cfg.get("vip_diamonds", 0) > 0 else ""
        ib_txt = font_sm.render(
            f"{cur_cfg['name']}  |  รางวัล: +{cur_cfg['reward']:,} G{extra_gem_txt}{d_bonus_txt}",
            True, WHITE
        )
        surface.blit(ib_txt, (info_bar.centerx - ib_txt.get_width() // 2, info_bar.centery - ib_txt.get_height() // 2))

        back_rect = pygame.Rect(content_x + 20, h - 78, 180, 52)
        pygame.draw.rect(surface, (85, 90, 105), back_rect, border_radius=12)
        pygame.draw.rect(surface, WHITE, back_rect, 2, border_radius=12)
        bt = font_md.render("กลับหน้าหลัก", True, WHITE)
        surface.blit(bt, (back_rect.centerx - bt.get_width() // 2, back_rect.centery - bt.get_height() // 2))
        btns.append(("BACK", None, back_rect))

        diff_rect = pygame.Rect(content_x + content_w // 2 - 145, h - 78, 290, 52)
        pygame.draw.rect(surface, (36, 42, 58), diff_rect, border_radius=12)
        pygame.draw.rect(surface, d_col, diff_rect, 3, border_radius=12)
        dt_s = font_md.render(f"ความยาก: {d_lbl}", True, d_col)
        surface.blit(dt_s, (diff_rect.centerx - dt_s.get_width() // 2, diff_rect.centery - dt_s.get_height() // 2))
        btns.append(("CYCLE_DIFFICULTY", None, diff_rect))

        btn_start_lbl = f"เข้าสู่ VIP {self.selected_stage - 250} ▶" if is_vip_world else f"เข้าสู่ด่าน {self.selected_stage} ▶"
        play_rect = pygame.Rect(content_x + content_w - 240, h - 78, 220, 52)
        pygame.draw.rect(surface, (55, 200, 95), play_rect, border_radius=12)
        pygame.draw.rect(surface, GOLD_BRIGHT, play_rect, 2, border_radius=12)
        pt = font_md.render(btn_start_lbl, True, WHITE)
        surface.blit(pt, (play_rect.centerx - pt.get_width() // 2, play_rect.centery - pt.get_height() // 2))
        btns.append(("START_STAGE", self.selected_stage, play_rect))

        # หน้าต่าง Pop-up เล็กๆ แสดงศัตรูแยกทีละเวฟ (W1 - W10) ของด่านที่คลิกซ้ำ
        if getattr(self, "show_stage_enemies_popup", False):
            ov = pygame.Surface((w, h), pygame.SRCALPHA)
            ov.fill((0, 0, 0, 165))
            surface.blit(ov, (0, 0))

            pw, ph = 580, 440
            px, py = w // 2 - pw // 2, h // 2 - ph // 2
            p_box = pygame.Rect(px, py, pw, ph)
            pygame.draw.rect(surface, (24, 28, 38), p_box, border_radius=14)
            pygame.draw.rect(surface, GOLD_BRIGHT, p_box, 3, border_radius=14)

            st_lbl_pop = f"VIP {self.selected_stage - 250}" if is_vip_world else f"ด่าน {self.selected_stage}"
            t_pop = font_md.render(f"ตารางศัตรูรายเวฟของ {st_lbl_pop} (เวฟ 1 - 10)", True, GOLD_BRIGHT)
            surface.blit(t_pop, (p_box.centerx - t_pop.get_width() // 2, py + 12))

            try:
                from enemy_system import EXTRA_ENEMY_SPECS
            except Exception:
                EXTRA_ENEMY_SPECS = {}

            for wv_num in range(1, 11):
                wy = py + 46 + (wv_num - 1) * 33
                w_units = cur_cfg["waves"].get(wv_num, {}).get("types", [])
                unique_names = []
                row_col = WHITE
                for idx_u, eid in enumerate(w_units):
                    sp = EXTRA_ENEMY_SPECS.get(eid)
                    nm = sp["name"] if sp else eid
                    if idx_u == 0 and sp:
                        row_col = GOLD_BRIGHT if sp.get("is_boss") else sp["color"]
                    if nm not in unique_names:
                        unique_names.append(nm)

                w_tag = font_sm.render(f"W{wv_num:02d}:", True, YELLOW if wv_num in (5, 9, 10) else CYAN)
                surface.blit(w_tag, (px + 18, wy))
                u_str = ", ".join(unique_names)
                if len(u_str) > 48:
                    u_str = u_str[:46] + "..."
                u_surf = font_sm.render(u_str, True, row_col)
                surface.blit(u_surf, (px + 68, wy))

            close_p = pygame.Rect(p_box.centerx - 85, py + ph - 50, 170, 36)
            pygame.draw.rect(surface, (175, 55, 55), close_p, border_radius=10)
            pygame.draw.rect(surface, WHITE, close_p, 2, border_radius=10)
            ct = font_sm.render("ปิดหน้าต่าง [X]", True, WHITE)
            surface.blit(ct, (close_p.centerx - ct.get_width() // 2, close_p.centery - ct.get_height() // 2))
            return [("CLOSE_STAGE_POPUP", None, close_p)]

        return btns
