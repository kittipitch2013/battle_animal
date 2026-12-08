# ================= inventory_system.py (ส่วนที่ 1 / 3) =================
import pygame
from settings import *
from card_system import CARDS_DB, CARD_RARITY_COLS, MAX_CARD_LEVEL
from item_system import ITEMS_DB, RARITY_COLORS, SLOT_NAMES, format_item_stats


class InventorySystem:
    def __init__(self):
        self.active_tab = "CARDS"  # CARDS, FRAGMENTS, ITEMS, OTHERS
        self.selected_key = None
        self.page = 0
        # พื้นที่เก็บไอเทมทั่วไปและหมวดอื่นๆ สำหรับเพิ่มไอเทมใหม่ในอนาคต
        # รูปแบบ: item_id -> {"name": str, "rarity": str, "count": int, "desc": str, "category": "ITEMS"|"OTHERS"}
        self.misc_items = {}

    def add_misc_item(self, item_id, name, rarity="Common", count=1, desc="", category="ITEMS"):
        if item_id not in self.misc_items:
            self.misc_items[item_id] = {
                "id": item_id, "name": name, "rarity": rarity,
                "count": 0, "desc": desc, "category": category
            }
        self.misc_items[item_id]["count"] += count

    def to_dict(self):
        return {"misc_items": self.misc_items}

    def from_dict(self, d):
        if d:
            self.misc_items = d.get("misc_items", {})
# ================= inventory_system.py (ส่วนที่ 2 / 3) =================
    def draw_inventory_screen(self, surface, mouse_pos, menu, cards, items_sys, minions=None):
        w, h = surface.get_size()
        surface.fill((18, 20, 27))
        btns = []

        # แถบด้านบน
        pygame.draw.rect(surface, (28, 30, 38), (0, 0, w, 60))
        pygame.draw.line(surface, (60, 70, 90), (0, 60), (w, 60), 2)
        surface.blit(font_lg.render("กระเป๋าสัมภาระ (INVENTORY)", True, YELLOW), (25, 14))
        g_txt = font_md.render(f"Gold: {menu.gold}", True, YELLOW)
        surface.blit(g_txt, (w - g_txt.get_width() - 30, 18))

        # แท็บหมวดหมู่ 6 กลุ่ม (เพิ่ม ลูกสมุน และ สกิน ต่อจาก ไอเทม & อุปกรณ์)
        tabs = [
            ("CARDS", "การ์ดพลัง", BLUE),
            ("FRAGMENTS", "ชิ้นส่วนอุปกรณ์", GREEN),
            ("ITEMS", "ไอเทม & อุปกรณ์", ORANGE),
            ("MINIONS", "ลูกสมุน", CYAN),
            ("SKINS", "สกิน", (255, 105, 180)),
            ("OTHERS", "อื่นๆ", PURPLE),
        ]
        tx = 25
        for tab_id, tab_label, tab_col in tabs:
            tw = 152
            t_rect = pygame.Rect(tx, 68, tw, 36)
            is_act = (self.active_tab == tab_id)
            pygame.draw.rect(surface, (46, 54, 74) if is_act else (28, 32, 42), t_rect, border_radius=8)
            pygame.draw.rect(surface, YELLOW if is_act else tab_col, t_rect, 2 if is_act else 1, border_radius=8)
            tl = font_sm.render(tab_label, True, YELLOW if is_act else WHITE)
            surface.blit(tl, (t_rect.centerx - tl.get_width() // 2, t_rect.centery - tl.get_height() // 2))
            btns.append(("TAB", tab_id, t_rect))
            tx += tw + 8

        # ---------------- กรณีเลือกแท็บ "สกิน" (SKINS -> Coming Soon) ----------------
        if self.active_tab == "SKINS":
            cs_box = pygame.Rect(25, 114, w - 50, h - 185)
            pygame.draw.rect(surface, (25, 29, 38), cs_box, border_radius=14)
            pygame.draw.rect(surface, (255, 105, 180), cs_box, 2, border_radius=14)

            t1 = font_lg.render("COMING SOON", True, YELLOW)
            t2 = font_md.render("ระบบสกินตัวละครและลูกสมุน ยังไม่เปิดใช้งานในเวอร์ชันนี้", True, WHITE)
            t3 = font_sm.render("เตรียมพบกับชุดแฟชั่นและเอฟเฟกต์สกิลสุดพิเศษได้ในการอัปเดตถัดไป!", True, GRAY)

            surface.blit(t1, (cs_box.centerx - t1.get_width() // 2, cs_box.centery - 55))
            surface.blit(t2, (cs_box.centerx - t2.get_width() // 2, cs_box.centery - 5))
            surface.blit(t3, (cs_box.centerx - t3.get_width() // 2, cs_box.centery + 32))

            back_rect = pygame.Rect(w // 2 - 110, h - 58, 220, 44)
            pygame.draw.rect(surface, (80, 85, 100), back_rect, border_radius=10)
            pygame.draw.rect(surface, WHITE, back_rect, 2, border_radius=10)
            bt = font_md.render("กลับหน้าหลัก", True, WHITE)
            surface.blit(bt, (back_rect.centerx - bt.get_width() // 2, back_rect.centery - bt.get_height() // 2))
            btns.append(("BACK", None, back_rect))
            return btns

        # รวบรวมรายการสิ่งของที่มีในกระเป๋าตามแท็บที่เลือก
        entries = []
        if self.active_tab == "CARDS":
            for cid, data in cards.owned.items():
                if cid in CARDS_DB and data.get("count", 0) > 0:
                    cinfo = CARDS_DB[cid]
                    entries.append({
                        "key": cid, "name": cinfo["name"], "rarity": cinfo["rarity"],
                        "sub": f"Lv.{data['lv']}/100  |  มี {data['count']} ใบ",
                        "equipped": (cid in cards.equipped), "raw": data
                    })
        elif self.active_tab == "FRAGMENTS":
            for iid, data in items_sys.owned.items():
                if iid in ITEMS_DB and data.get("fragments", 0) > 0:
                    iinfo = ITEMS_DB[iid]
                    entries.append({
                        "key": iid, "name": f"ชิ้นส่วน{iinfo['name']}", "rarity": iinfo["rarity"],
                        "sub": f"มี {data['fragments']} ชิ้น" + (" (สร้างแล้ว)" if data.get("crafted") else " (5 ชิ้นหลอมได้)"),
                        "equipped": False, "raw": data
                    })
        elif self.active_tab == "ITEMS":
            for iid, data in items_sys.owned.items():
                if iid in ITEMS_DB and data.get("crafted", False):
                    iinfo = ITEMS_DB[iid]
                    is_eq = (items_sys.equipped.get(iinfo["slot"]) == iid)
                    entries.append({
                        "key": iid, "name": f"{iinfo['name']} +{data.get('lv', 1)}", "rarity": iinfo["rarity"],
                        "sub": f"หมวด: {dict(SLOT_NAMES).get(iinfo['slot'], '')}",
                        "equipped": is_eq, "raw": data
                    })
            for mid, mdata in self.misc_items.items():
                if mdata.get("category") == "ITEMS" and mdata.get("count", 0) > 0:
                    entries.append({
                        "key": mid, "name": mdata["name"], "rarity": mdata.get("rarity", "Common"),
                        "sub": f"จำนวน: {mdata['count']} ชิ้น", "equipped": False, "raw": mdata
                    })
        elif self.active_tab == "MINIONS" and minions is not None:
            from minion_system import MINIONS_DB
            for mid, data in minions.owned.items():
                if mid in MINIONS_DB and data.get("count", 0) > 0:
                    minfo = MINIONS_DB[mid]
                    entries.append({
                        "key": mid, "name": minfo["name"], "rarity": minfo["rarity"],
                        "sub": f"Lv.{data['lv']}/100  |  มี {data['count']} ตัว",
                        "equipped": (mid in minions.equipped), "raw": data
                    })
        else:  # OTHERS
            for mid, mdata in self.misc_items.items():
                if mdata.get("category") == "OTHERS" and mdata.get("count", 0) > 0:
                    entries.append({
                        "key": mid, "name": mdata["name"], "rarity": mdata.get("rarity", "Common"),
                        "sub": f"จำนวน: {mdata['count']} ชิ้น", "equipped": False, "raw": mdata
                    })

        # ตารางสิ่งของฝั่งซ้าย (3 คอลัมน์ x 5 แถว = 15 ช่องต่อหน้า)
        left_x, left_y = 25, 114
        box_w, box_h, gap = 210, 88, 10
        cols = 3
        total_pages = max(1, (len(entries) + 14) // 15)
        self.page = max(0, min(total_pages - 1, self.page))

        valid_keys = [e["key"] for e in entries]
        if self.selected_key is None and valid_keys:
            self.selected_key = next(iter(valid_keys))

        if not entries:
            empty_box = pygame.Rect(left_x, left_y, cols * (box_w + gap) - gap, 220)
            pygame.draw.rect(surface, (25, 29, 38), empty_box, border_radius=12)
            pygame.draw.rect(surface, (60, 70, 90), empty_box, 1, border_radius=12)
            et = font_md.render("ยังไม่มีสิ่งของในหมวดหมู่นี้", True, GRAY)
            surface.blit(et, (empty_box.centerx - et.get_width() // 2, empty_box.centery - et.get_height() // 2))
        else:
            from minion_system import MINION_RARITY_COLS
            page_list = entries[self.page * 15 : (self.page + 1) * 15]
            for idx, ent in enumerate(page_list):
                c_i = idx % cols
                r_i = idx // cols
                bx = left_x + c_i * (box_w + gap)
                by = left_y + r_i * (box_h + gap)
                rect = pygame.Rect(bx, by, box_w, box_h)

                is_sel = (self.selected_key == ent["key"])
                r_col = CARD_RARITY_COLS.get(ent["rarity"], RARITY_COLORS.get(ent["rarity"], MINION_RARITY_COLS.get(ent["rarity"], WHITE)))
                pygame.draw.rect(surface, (46, 54, 72) if is_sel else (28, 32, 42), rect, border_radius=10)
                pygame.draw.rect(surface, YELLOW if is_sel else r_col, rect, 3 if is_sel else 2, border_radius=10)

                max_in_w = box_w - 20
                nm_surf = font_sm.render(ent["name"], True, r_col)
                if nm_surf.get_width() > max_in_w:
                    nm_surf = pygame.transform.smoothscale(nm_surf, (max_in_w, nm_surf.get_height()))
                surface.blit(nm_surf, (bx + 10, by + 10))

                sub_surf = font_sm.render(ent["sub"], True, WHITE)
                if sub_surf.get_width() > max_in_w:
                    sub_surf = pygame.transform.smoothscale(sub_surf, (max_in_w, sub_surf.get_height()))
                surface.blit(sub_surf, (bx + 10, by + 34))

                tag_txt = ("[ร่วมรบอยู่]" if self.active_tab == "MINIONS" else "[สวมใส่อยู่]") if ent["equipped"] else ent["rarity"]
                tag_surf = font_sm.render(tag_txt, True, YELLOW if ent["equipped"] else GRAY)
                if tag_surf.get_width() > max_in_w:
                    tag_surf = pygame.transform.smoothscale(tag_surf, (max_in_w, tag_surf.get_height()))
                surface.blit(tag_surf, (bx + 10, by + 58))

                btns.append(("PICK", ent["key"], rect))
# ================= inventory_system.py (ส่วนที่ 3 / 3) =================
        # ปุ่มเปลี่ยนหน้าใต้ตาราง
        nav_y = left_y + 5 * (box_h + gap) + 4
        prev_btn = pygame.Rect(left_x, nav_y, 140, 36)
        next_btn = pygame.Rect(left_x + cols * (box_w + gap) - gap - 140, nav_y, 140, 36)
        pygame.draw.rect(surface, (50, 60, 80) if self.page > 0 else (30, 32, 40), prev_btn, border_radius=8)
        pygame.draw.rect(surface, WHITE if self.page > 0 else GRAY, prev_btn, 1, border_radius=8)
        pt = font_sm.render("< ก่อนหน้า", True, WHITE if self.page > 0 else GRAY)
        surface.blit(pt, (prev_btn.centerx - pt.get_width() // 2, prev_btn.centery - pt.get_height() // 2))
        btns.append(("PREV", None, prev_btn))

        pg_t = font_sm.render(f"หน้า {self.page + 1} / {total_pages}", True, YELLOW)
        surface.blit(pg_t, (left_x + (cols * (box_w + gap) - gap) // 2 - pg_t.get_width() // 2, nav_y + 8))

        pygame.draw.rect(surface, (50, 60, 80) if self.page < total_pages - 1 else (30, 32, 40), next_btn, border_radius=8)
        pygame.draw.rect(surface, WHITE if self.page < total_pages - 1 else GRAY, next_btn, 1, border_radius=8)
        nt = font_sm.render("ถัดไป >", True, WHITE if self.page < total_pages - 1 else GRAY)
        surface.blit(nt, (next_btn.centerx - nt.get_width() // 2, next_btn.centery - nt.get_height() // 2))
        btns.append(("NEXT", None, next_btn))

        # แผงรายละเอียดสิ่งของที่เลือกฝั่งขวา
        right_x = left_x + cols * (box_w + gap) + 18
        right_w = w - right_x - 25
        panel = pygame.Rect(right_x, left_y, right_w, h - 180)
        pygame.draw.rect(surface, (26, 30, 40), panel, border_radius=14)
        pygame.draw.rect(surface, (75, 85, 105), panel, 2, border_radius=14)

        if self.selected_key:
            if self.active_tab == "CARDS" and self.selected_key in CARDS_DB:
                cinfo = CARDS_DB[self.selected_key]
                own = cards.owned.get(self.selected_key, {"count": 0, "lv": 1})
                r_col = CARD_RARITY_COLS.get(cinfo["rarity"], WHITE)
                pygame.draw.rect(surface, r_col, panel, 2, border_radius=14)

                surface.blit(font_lg.render(cinfo["name"], True, r_col), (right_x + 18, panel.y + 16))
                surface.blit(font_sm.render(f"ระดับ: {cinfo['rarity']}  |  Lv.{own['lv']}/{MAX_CARD_LEVEL}", True, YELLOW), (right_x + 18, panel.y + 52))
                surface.blit(font_sm.render(f"จำนวนในกระเป๋า: {own['count']} ใบ", True, CYAN), (right_x + 18, panel.y + 78))
                surface.blit(font_sm.render(cinfo["desc"], True, GREEN), (right_x + 18, panel.y + 110))

                req_c, req_g = cards.get_upgrade_cost(own["lv"])
                up_btn = pygame.Rect(right_x + 18, panel.bottom - 66, right_w - 36, 50)
                can_up = (own["lv"] < MAX_CARD_LEVEL and own["count"] >= req_c and menu.gold >= req_g)
                pygame.draw.rect(surface, (65, 135, 235) if can_up else (55, 60, 75), up_btn, border_radius=10)
                pygame.draw.rect(surface, WHITE, up_btn, 1, border_radius=10)
                ut_str = "MAX LEVEL (100)" if own["lv"] >= MAX_CARD_LEVEL else f"อัปเกรด Lv.{own['lv']+1} ({req_c}ใบ + {req_g}G)"
                ut = font_sm.render(ut_str, True, WHITE if can_up else GRAY)
                surface.blit(ut, (up_btn.centerx - ut.get_width() // 2, up_btn.centery - ut.get_height() // 2))
                btns.append(("UP_CARD", self.selected_key, up_btn))

            elif self.active_tab in ("FRAGMENTS", "ITEMS") and self.selected_key in ITEMS_DB:
                iinfo = ITEMS_DB[self.selected_key]
                own = items_sys.owned.get(self.selected_key, {"fragments": 0, "crafted": False, "lv": 1})
                r_col = RARITY_COLORS.get(iinfo["rarity"], WHITE)
                pygame.draw.rect(surface, r_col, panel, 2, border_radius=14)

                surface.blit(font_lg.render(iinfo["name"], True, r_col), (right_x + 18, panel.y + 16))
                surface.blit(font_sm.render(f"ระดับ: {iinfo['rarity']}  |  ชิ้นส่วนที่มี: {own['fragments']} ชิ้น", True, CYAN), (right_x + 18, panel.y + 52))

                for li, st_line in enumerate(format_item_stats(iinfo["stats"], own.get("lv", 1))):
                    surface.blit(font_sm.render(f"• {st_line}", True, GREEN), (right_x + 20, panel.y + 88 + li * 24))

                if not own.get("crafted", False):
                    cr_btn = pygame.Rect(right_x + 18, panel.bottom - 66, right_w - 36, 50)
                    can_cr = (own["fragments"] >= 5)
                    pygame.draw.rect(surface, (230, 150, 40) if can_cr else (55, 60, 75), cr_btn, border_radius=10)
                    pygame.draw.rect(surface, WHITE, cr_btn, 1, border_radius=10)
                    ct = font_sm.render(f"หลอมสร้างไอเทม ({own['fragments']}/5 ชิ้นส่วน)", True, WHITE if can_cr else GRAY)
                    surface.blit(ct, (cr_btn.centerx - ct.get_width() // 2, cr_btn.centery - ct.get_height() // 2))
                    btns.append(("CRAFT_ITEM", self.selected_key, cr_btn))
                else:
                    is_eq = (items_sys.equipped.get(iinfo["slot"]) == self.selected_key)
                    eq_btn = pygame.Rect(right_x + 18, panel.bottom - 66, right_w - 36, 50)
                    pygame.draw.rect(surface, (200, 70, 70) if is_eq else (60, 190, 95), eq_btn, border_radius=10)
                    pygame.draw.rect(surface, WHITE, eq_btn, 1, border_radius=10)
                    et = font_md.render("ถอดอุปกรณ์" if is_eq else "สวมใส่อุปกรณ์", True, WHITE)
                    surface.blit(et, (eq_btn.centerx - et.get_width() // 2, eq_btn.centery - et.get_height() // 2))
                    btns.append(("EQUIP_ITEM", self.selected_key, eq_btn))

            elif self.active_tab == "MINIONS" and minions is not None:
                from minion_system import MINIONS_DB, MINION_RARITY_COLS, MAX_MINION_LEVEL
                if self.selected_key in MINIONS_DB:
                    minfo = MINIONS_DB[self.selected_key]
                    own = minions.owned.get(self.selected_key, {"count": 0, "lv": 1})
                    r_col = MINION_RARITY_COLS.get(minfo["rarity"], WHITE)
                    pygame.draw.rect(surface, r_col, panel, 2, border_radius=14)

                    surface.blit(font_lg.render(minfo["name"], True, r_col), (right_x + 18, panel.y + 16))
                    surface.blit(font_sm.render(f"ระดับ: {minfo['rarity']}  |  Lv.{own['lv']}/{MAX_MINION_LEVEL}", True, YELLOW), (right_x + 18, panel.y + 52))
                    surface.blit(font_sm.render(f"จำนวนในกระเป๋า: {own['count']} ตัว", True, CYAN), (right_x + 18, panel.y + 78))

                    mult = 1.0 + (own["lv"] - 1) * 0.20
                    surface.blit(font_sm.render(f"HP: {minfo['hp']*mult:.0f}  |  ATK: {minfo['dmg']*mult:.0f}  |  เกิดใหม่: {int(minfo['respawn'])} วิ", True, GREEN), (right_x + 18, panel.y + 108))

                    is_eq = (self.selected_key in minions.equipped)
                    eq_btn = pygame.Rect(right_x + 18, panel.bottom - 124, right_w - 36, 46)
                    pygame.draw.rect(surface, (200, 70, 70) if is_eq else (60, 190, 95), eq_btn, border_radius=10)
                    pygame.draw.rect(surface, WHITE, eq_btn, 1, border_radius=10)
                    et = font_md.render("ถอดออกจากทีม" if is_eq else "ส่งลงสนามรบ", True, WHITE)
                    surface.blit(et, (eq_btn.centerx - et.get_width() // 2, eq_btn.centery - et.get_height() // 2))
                    btns.append(("EQUIP_MINION", self.selected_key, eq_btn))

                    req_d, req_g = minions.get_upgrade_cost(own["lv"])
                    up_btn = pygame.Rect(right_x + 18, panel.bottom - 66, right_w - 36, 46)
                    can_up = (own["lv"] < MAX_MINION_LEVEL and own["count"] >= req_d and menu.gold >= req_g)
                    pygame.draw.rect(surface, (65, 135, 235) if can_up else (55, 60, 75), up_btn, border_radius=10)
                    pygame.draw.rect(surface, WHITE, up_btn, 1, border_radius=10)
                    ut_str = "MAX LEVEL (100)" if own["lv"] >= MAX_MINION_LEVEL else f"อัปเกรด Lv.{own['lv']+1} ({req_d}ตัวซ้ำ + {req_g}G)"
                    ut = font_sm.render(ut_str, True, WHITE if can_up else GRAY)
                    surface.blit(ut, (up_btn.centerx - ut.get_width() // 2, up_btn.centery - ut.get_height() // 2))
                    btns.append(("UP_MINION", self.selected_key, up_btn))

            elif self.selected_key in self.misc_items:
                mdata = self.misc_items[self.selected_key]
                r_col = RARITY_COLORS.get(mdata.get("rarity", "Common"), WHITE)
                pygame.draw.rect(surface, r_col, panel, 2, border_radius=14)
                surface.blit(font_lg.render(mdata["name"], True, r_col), (right_x + 18, panel.y + 16))
                surface.blit(font_sm.render(f"จำนวนที่มี: {mdata['count']} ชิ้น", True, CYAN), (right_x + 18, panel.y + 54))
                surface.blit(font_sm.render(mdata.get("desc", ""), True, WHITE), (right_x + 18, panel.y + 88))

        back_rect = pygame.Rect(w // 2 - 110, h - 58, 220, 44)
        pygame.draw.rect(surface, (80, 85, 100), back_rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, back_rect, 2, border_radius=10)
        bt = font_md.render("กลับหน้าหลัก", True, WHITE)
        surface.blit(bt, (back_rect.centerx - bt.get_width() // 2, back_rect.centery - bt.get_height() // 2))
        btns.append(("BACK", None, back_rect))

        return btns
