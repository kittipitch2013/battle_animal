# ================= upgrade_tree_system.py (ส่วนที่ 1 / 4) =================
import pygame
from settings import *

SCALE = globals().get("SCALE", 40)
WHITE = globals().get("WHITE", (255, 255, 255))
BLACK = globals().get("BLACK", (0, 0, 0))
GRAY = globals().get("GRAY", (120, 120, 130))
RED = globals().get("RED", (230, 60, 60))
GREEN = globals().get("GREEN", (60, 220, 100))
BLUE = globals().get("BLUE", (60, 130, 245))
YELLOW = globals().get("YELLOW", (250, 215, 60))
GOLD_BRIGHT = globals().get("GOLD_BRIGHT", (255, 225, 105))
CYAN = globals().get("CYAN", (50, 225, 245))
ORANGE = globals().get("ORANGE", (255, 145, 40))
PURPLE = globals().get("PURPLE", (180, 80, 250))

font_sm = globals().get("font_sm", pygame.font.SysFont("tahoma", 15, bold=True))
font_md = globals().get("font_md", pygame.font.SysFont("tahoma", 20, bold=True))
font_lg = globals().get("font_lg", pygame.font.SysFont("tahoma", 30, bold=True))


class UpgradeTreeSystem:
    def __init__(self):
        self.active_tab = "ATK"

        # สายโจมตี (8 โหนด)
        self.dmg_lv = 0
        self.aspd_lv = 0
        self.crit_lv = 0
        self.flat_dmg_lv = 0
        self.crit_dmg_lv = 0
        self.pen_lv = 0
        self.lifesteal_lv = 0
        self.boss_dmg_lv = 0

        # สายป้องกัน (8 โหนด)
        self.hp_lv = 0
        self.flat_hp_lv = 0
        self.ep_reg_lv = 0
        self.hp_reg_lv = 0
        self.phys_def_lv = 0
        self.mag_def_lv = 0
        self.dmg_red_lv = 0
        self.tenacity_lv = 0

        # สายโชคลาภ & พลังพิเศษ (4 โหนด)
        self.luck_lv = 0
        self.cdr_lv = 0
        self.spd_lv = 0
        self.max_ep_lv = 0
# ================= upgrade_tree_system.py (ส่วนที่ 2 / 4) =================
    def get_dmg_bonus(self): return (self.dmg_lv * 0.10) + (self.boss_dmg_lv * 0.08)
    def get_aspd_bonus(self): return self.aspd_lv * 0.10
    def get_crit_bonus(self): return self.crit_lv * 0.05
    def get_flat_dmg_bonus(self): return self.flat_dmg_lv * 2
    def get_crit_dmg_bonus(self): return self.crit_dmg_lv * 0.12
    def get_pen_bonus(self): return self.pen_lv * 0.06
    def get_lifesteal_bonus(self): return self.lifesteal_lv * 0.02

    def get_hp_bonus(self): return self.hp_lv * 0.50
    def get_flat_hp_bonus(self): return self.flat_hp_lv * 25
    def get_ep_regen_bonus(self): return 2.0 + (self.ep_reg_lv * 1.2)
    def get_hp_regen_bonus(self): return self.hp_reg_lv * 1.5
    def get_phys_def_bonus(self): return self.phys_def_lv * 20
    def get_mag_def_bonus(self): return self.mag_def_lv * 20
    def get_dmg_reduce_bonus(self): return self.dmg_red_lv * 0.04
    def get_tenacity_bonus(self): return self.tenacity_lv * 0.08

    def get_luck_bonus(self): return 1.0 + (self.luck_lv * 0.25)
    def get_cdr_bonus(self): return self.cdr_lv * 0.04
    def get_speed_bonus(self): return self.spd_lv * 12
    def get_max_ep_bonus(self): return self.max_ep_lv * 30

    def handle_upgrade_click(self, btn_id, menu):
        if btn_id.startswith("TAB_UP_"):
            self.active_tab = btn_id.replace("TAB_UP_", "")
            return False

        rules = {
            "UP_DMG": ("dmg_lv", 5, 50, True),
            "UP_ASPD": ("aspd_lv", 5, 75, self.dmg_lv >= 2),
            "UP_CRIT": ("crit_lv", 5, 120, self.aspd_lv >= 2),
            "UP_CRIT_DMG": ("crit_dmg_lv", 5, 180, self.crit_lv >= 2),
            "UP_FLAT_DMG": ("flat_dmg_lv", 50, 25, self.dmg_lv >= 1),
            "UP_PEN": ("pen_lv", 5, 150, self.flat_dmg_lv >= 5),
            "UP_LIFESTEAL": ("lifesteal_lv", 5, 220, self.pen_lv >= 2),
            "UP_BOSS_DMG": ("boss_dmg_lv", 5, 300, self.lifesteal_lv >= 2),
            "UP_HP": ("hp_lv", 5, 50, True),
            "UP_FLAT_HP": ("flat_hp_lv", 50, 25, self.hp_lv >= 1),
            "UP_HP_REG": ("hp_reg_lv", 10, 90, self.flat_hp_lv >= 3),
            "UP_DMG_RED": ("dmg_red_lv", 5, 240, self.hp_reg_lv >= 2),
            "UP_PHYS_DEF": ("phys_def_lv", 10, 70, self.hp_lv >= 1),
            "UP_MAG_DEF": ("mag_def_lv", 10, 70, self.phys_def_lv >= 2),
            "UP_TENACITY": ("tenacity_lv", 5, 160, self.mag_def_lv >= 2),
            "UP_EP_REG": ("ep_reg_lv", 5, 100, self.hp_lv >= 2),
            "UP_LUCK": ("luck_lv", 6, 125, True),
            "UP_CDR": ("cdr_lv", 5, 180, True),
            "UP_SPD": ("spd_lv", 6, 110, True),
            "UP_MAX_EP": ("max_ep_lv", 8, 90, True),
        }
        if btn_id in rules:
            attr, max_lv, cost, unlocked = rules[btn_id]
            cur_lv = getattr(self, attr)
            if unlocked and cur_lv < max_lv and menu.gold >= cost:
                menu.gold -= cost
                setattr(self, attr, cur_lv + 1)
                return True
        return False
# ================= upgrade_tree_system.py (ส่วนที่ 3 / 4) =================
    def draw_screen(self, surface, mouse_pos, menu):
        w, h = surface.get_size()
        surface.fill((20, 22, 28))
        menu._draw_top_bar(surface)
        btns = []

        tabs = [
            ("ATK", "1. สายโจมตี (8 โหนด)", RED),
            ("DEF", "2. สายป้องกัน (8 โหนด)", GREEN),
            ("UTIL", "3. สายโชคลาภ & พลังพิเศษ (4 โหนด)", PURPLE),
        ]
        tab_w = (w - 120) // 3
        for idx, (t_id, t_lbl, t_col) in enumerate(tabs):
            tx = 50 + idx * (tab_w + 10)
            t_rect = pygame.Rect(tx, 70, tab_w, 38)
            is_act = (self.active_tab == t_id)
            pygame.draw.rect(surface, (48, 56, 78) if is_act else (28, 32, 42), t_rect, border_radius=8)
            pygame.draw.rect(surface, t_col if is_act else GRAY, t_rect, 2 if is_act else 1, border_radius=8)
            ts = font_md.render(t_lbl, True, t_col if is_act else WHITE)
            surface.blit(ts, (t_rect.centerx - ts.get_width() // 2, t_rect.centery - ts.get_height() // 2))
            btns.append((f"TAB_UP_{t_id}", t_rect))

        def draw_node(id_str, title, desc, stat_prog, lv, max_lv, cost, x, y, unlocked, col):
            rect = pygame.Rect(int(x), int(y), 265, 92)
            hover = rect.collidepoint(mouse_pos)
            bg = (45, 50, 65) if unlocked else (25, 25, 30)
            if hover and unlocked and lv < max_lv and menu.gold >= cost:
                bg = (65, 75, 95)
            pygame.draw.rect(surface, bg, rect, border_radius=8)
            border_c = YELLOW if lv >= max_lv else (col if unlocked else GRAY)
            pygame.draw.rect(surface, border_c, rect, 2, border_radius=8)

            surface.blit(font_sm.render(f"{title} ({lv}/{max_lv})", True, WHITE if unlocked else GRAY), (int(x) + 10, int(y) + 6))
            surface.blit(font_sm.render(desc, True, CYAN if unlocked else GRAY), (int(x) + 10, int(y) + 25))
            surface.blit(font_sm.render(stat_prog, True, GOLD_BRIGHT if unlocked else GRAY), (int(x) + 10, int(y) + 44))

            cost_str = "MAX" if lv >= max_lv else (f"ราคา: {cost} G" if unlocked else "ล็อกอยู่ (อัปขั้นก่อนหน้า)")
            surface.blit(font_sm.render(cost_str, True,
                                        YELLOW if lv >= max_lv else (GREEN if menu.gold >= cost and unlocked else RED)),
                         (int(x) + 10, int(y) + 66))
            btns.append((id_str, rect))
            return rect

        def fmt_prog(cur_v, next_v, is_pct=False, is_mult=False):
            if is_mult:
                return f"รวม: x{cur_v:.2f} -> x{next_v:.2f}" if next_v is not None else f"รวม: x{cur_v:.2f} (MAX)"
            if is_pct:
                c_s = f"+{int(round(cur_v * 100))}%"
                n_s = f"+{int(round(next_v * 100))}%" if next_v is not None else None
            else:
                c_s = f"+{cur_v:g}"
                n_s = f"+{next_v:g}" if next_v is not None else None
            return f"รวม: {c_s} -> {n_s}" if n_s else f"รวม: {c_s} (MAX)"

        c0, c1, c2, c3 = [55 + i * ((w - 110 - 265) // 3) for i in range(4)]
        row1_y, row2_y = 132, 275

        if self.active_tab == "ATK":
            n1 = draw_node("UP_DMG", "1. พลังโจมตีรวม", "+10% ดาเมจทั้งหมด",
                           fmt_prog(self.dmg_lv * 0.10, (self.dmg_lv + 1) * 0.10 if self.dmg_lv < 5 else None, True),
                           self.dmg_lv, 5, 50, c0, row1_y, True, RED)
            n2 = draw_node("UP_ASPD", "2. ความเร็วโจมตี", "+10% ความเร็วโจมตี",
                           fmt_prog(self.get_aspd_bonus(), (self.aspd_lv + 1) * 0.10 if self.aspd_lv < 5 else None, True),
                           self.aspd_lv, 5, 75, c1, row1_y, self.dmg_lv >= 2, ORANGE)
            n3 = draw_node("UP_CRIT", "3. อัตราคริติคอล", "+5% โอกาสคริติคอล",
                           fmt_prog(self.get_crit_bonus(), (self.crit_lv + 1) * 0.05 if self.crit_lv < 5 else None, True),
                           self.crit_lv, 5, 120, c2, row1_y, self.aspd_lv >= 2, YELLOW)
            n4 = draw_node("UP_CRIT_DMG", "4. ความแรงคริติคอล", "+12% ดาเมจคริติคอล",
                           fmt_prog(self.get_crit_dmg_bonus(), (self.crit_dmg_lv + 1) * 0.12 if self.crit_dmg_lv < 5 else None, True),
                           self.crit_dmg_lv, 5, 180, c3, row1_y, self.crit_lv >= 2, GOLD_BRIGHT)

            n5 = draw_node("UP_FLAT_DMG", "5. ดาเมจพื้นฐาน", "+2 ดาเมจพื้นฐานทุกการโจมตี",
                           fmt_prog(self.get_flat_dmg_bonus(), (self.flat_dmg_lv + 1) * 2 if self.flat_dmg_lv < 50 else None),
                           self.flat_dmg_lv, 50, 25, c0, row2_y, self.dmg_lv >= 1, RED)
            n6 = draw_node("UP_PEN", "6. เจาะเกราะศัตรู", "+6% เจาะเกราะกาย/เวทย์",
                           fmt_prog(self.get_pen_bonus(), (self.pen_lv + 1) * 0.06 if self.pen_lv < 5 else None, True),
                           self.pen_lv, 5, 150, c1, row2_y, self.flat_dmg_lv >= 5, CYAN)
            n7 = draw_node("UP_LIFESTEAL", "7. ดูดเลือดสังหาร", "+2% ดูดเลือดจากดาเมจ",
                           fmt_prog(self.get_lifesteal_bonus(), (self.lifesteal_lv + 1) * 0.02 if self.lifesteal_lv < 5 else None, True),
                           self.lifesteal_lv, 5, 220, c2, row2_y, self.pen_lv >= 2, (235, 70, 120))
            n8 = draw_node("UP_BOSS_DMG", "8. จิตสังหารราชันย์", "+8% ดาเมจทั้งหมดเพิ่มเติม",
                           fmt_prog(self.boss_dmg_lv * 0.08, (self.boss_dmg_lv + 1) * 0.08 if self.boss_dmg_lv < 5 else None, True),
                           self.boss_dmg_lv, 5, 300, c3, row2_y, self.lifesteal_lv >= 2, PURPLE)

            for a, b, cond in [(n1, n2, self.dmg_lv >= 2), (n2, n3, self.aspd_lv >= 2), (n3, n4, self.crit_lv >= 2),
                               (n5, n6, self.flat_dmg_lv >= 5), (n6, n7, self.pen_lv >= 2), (n7, n8, self.lifesteal_lv >= 2)]:
                pygame.draw.line(surface, WHITE if cond else GRAY, a.midright, b.midleft, 3)
            pygame.draw.line(surface, WHITE if self.dmg_lv >= 1 else GRAY, n1.midbottom, n5.midtop, 3)
# ================= upgrade_tree_system.py (ส่วนที่ 4 / 4) =================
        elif self.active_tab == "DEF":
            d1 = draw_node("UP_HP", "9. พลังชีวิตสูงสุด", "+50% Max HP",
                           fmt_prog(self.get_hp_bonus(), (self.hp_lv + 1) * 0.50 if self.hp_lv < 5 else None, True),
                           self.hp_lv, 5, 50, c0, row1_y, True, GREEN)
            d2 = draw_node("UP_FLAT_HP", "10. เลือดเสริมแกร่ง", "+25 Max HP",
                           fmt_prog(self.get_flat_hp_bonus(), (self.flat_hp_lv + 1) * 25 if self.flat_hp_lv < 50 else None),
                           self.flat_hp_lv, 50, 25, c1, row1_y, self.hp_lv >= 1, GREEN)
            d3 = draw_node("UP_HP_REG", "11. ฟื้นฟูเลือด", "+1.5 HP / วินาที",
                           fmt_prog(self.get_hp_regen_bonus(), (self.hp_reg_lv + 1) * 1.5 if self.hp_reg_lv < 10 else None),
                           self.hp_reg_lv, 10, 90, c2, row1_y, self.flat_hp_lv >= 3, CYAN)
            d4 = draw_node("UP_DMG_RED", "12. กายาเหล็กไหล", "+4% ลดความเสียหายที่ได้รับ",
                           fmt_prog(self.get_dmg_reduce_bonus(), (self.dmg_red_lv + 1) * 0.04 if self.dmg_red_lv < 5 else None, True),
                           self.dmg_red_lv, 5, 240, c3, row1_y, self.hp_reg_lv >= 2, GOLD_BRIGHT)

            d5 = draw_node("UP_PHYS_DEF", "13. เกราะกายภาพ", "+20 เกราะกายภาพ",
                           fmt_prog(self.get_phys_def_bonus(), (self.phys_def_lv + 1) * 20 if self.phys_def_lv < 10 else None),
                           self.phys_def_lv, 10, 70, c0, row2_y, self.hp_lv >= 1, ORANGE)
            d6 = draw_node("UP_MAG_DEF", "14. ต้านทานเวทย์", "+20 ต้านทานเวทย์",
                           fmt_prog(self.get_mag_def_bonus(), (self.mag_def_lv + 1) * 20 if self.mag_def_lv < 10 else None),
                           self.mag_def_lv, 10, 70, c1, row2_y, self.phys_def_lv >= 2, BLUE)
            d7 = draw_node("UP_TENACITY", "15. จิตใจมั่นคง", "+8% ต้านทานสถานะ Stun/Slow",
                           fmt_prog(self.get_tenacity_bonus(), (self.tenacity_lv + 1) * 0.08 if self.tenacity_lv < 5 else None, True),
                           self.tenacity_lv, 5, 160, c2, row2_y, self.mag_def_lv >= 2, PURPLE)
            d8 = draw_node("UP_EP_REG", "16. ฟื้นฟูพลังงาน", "+1.2 EP / วินาที",
                           fmt_prog(self.get_ep_regen_bonus(), 2.0 + (self.ep_reg_lv + 1) * 1.2 if self.ep_reg_lv < 5 else None),
                           self.ep_reg_lv, 5, 100, c3, row2_y, self.hp_lv >= 2, CYAN)

            for a, b, cond in [(d1, d2, self.hp_lv >= 1), (d2, d3, self.flat_hp_lv >= 3), (d3, d4, self.hp_reg_lv >= 2),
                               (d5, d6, self.phys_def_lv >= 2), (d6, d7, self.mag_def_lv >= 2), (d7, d8, self.tenacity_lv >= 1)]:
                pygame.draw.line(surface, WHITE if cond else GRAY, a.midright, b.midleft, 3)
            pygame.draw.line(surface, WHITE if self.hp_lv >= 1 else GRAY, d1.midbottom, d5.midtop, 3)

        else:
            u1 = draw_node("UP_LUCK", "17. โชคลาภมหาศาล", "+0.25x อัตราดรอปทอง",
                           fmt_prog(self.get_luck_bonus(), 1.0 + (self.luck_lv + 1) * 0.25 if self.luck_lv < 6 else None, is_mult=True),
                           self.luck_lv, 6, 125, c0, 195, True, PURPLE)
            u2 = draw_node("UP_CDR", "18. เร่งกระแสเวลา", "+4% ลดคูลดาวน์สกิลทั้งหมด",
                           fmt_prog(self.get_cdr_bonus(), (self.cdr_lv + 1) * 0.04 if self.cdr_lv < 5 else None, True),
                           self.cdr_lv, 5, 180, c1, 195, True, CYAN)
            u3 = draw_node("UP_SPD", "19. ย่างก้าวสายลม", "+12 ความเร็วเคลื่อนที่",
                           fmt_prog(self.get_speed_bonus(), (self.spd_lv + 1) * 12 if self.spd_lv < 6 else None),
                           self.spd_lv, 6, 110, c2, 195, True, GREEN)
            u4 = draw_node("UP_MAX_EP", "20. บ่อน้ำจิตวิญญาณ", "+30 Max EP สูงสุด",
                           fmt_prog(self.get_max_ep_bonus(), (self.max_ep_lv + 1) * 30 if self.max_ep_lv < 8 else None),
                           self.max_ep_lv, 8, 90, c3, 195, True, BLUE)

            pygame.draw.line(surface, CYAN, u1.midright, u2.midleft, 2)
            pygame.draw.line(surface, CYAN, u2.midright, u3.midleft, 2)
            pygame.draw.line(surface, CYAN, u3.midright, u4.midleft, 2)

        summary_rect = pygame.Rect(40, h - 132, w - 80, 42)
        pygame.draw.rect(surface, (30, 36, 48), summary_rect, border_radius=8)
        pygame.draw.rect(surface, CYAN, summary_rect, 1, border_radius=8)
        sum_str = (
            f"พลังรวม (20 โหนด):  ดาเมจ +{int(self.get_dmg_bonus()*100)}% (+{self.get_flat_dmg_bonus()})  |  "
            f"ตีเร็ว +{int(self.get_aspd_bonus()*100)}%  |  คริ {int(self.get_crit_bonus()*100)}%  |  "
            f"HP +{int(self.get_hp_bonus()*100)}% (+{self.get_flat_hp_bonus()})  |  CDR +{int(self.get_cdr_bonus()*100)}%"
        )
        sum_surf = font_sm.render(sum_str, True, YELLOW)
        surface.blit(sum_surf, (summary_rect.centerx - sum_surf.get_width() // 2, summary_rect.centery - sum_surf.get_height() // 2))

        back_rect = pygame.Rect(w // 2 - 100, h - 75, 200, 50)
        pygame.draw.rect(surface, (80, 80, 95), back_rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, back_rect, 2, border_radius=10)
        b_txt = font_md.render("กลับหน้าหลัก", True, WHITE)
        surface.blit(b_txt, (back_rect.centerx - b_txt.get_width() // 2, back_rect.centery - b_txt.get_height() // 2))
        btns.append(("BACK", back_rect))
        return btns

    def to_dict(self):
        return {
            k: getattr(self, k) for k in (
                "dmg_lv", "aspd_lv", "crit_lv", "flat_dmg_lv", "crit_dmg_lv",
                "pen_lv", "lifesteal_lv", "boss_dmg_lv", "hp_lv", "flat_hp_lv",
                "ep_reg_lv", "hp_reg_lv", "phys_def_lv", "mag_def_lv",
                "dmg_red_lv", "tenacity_lv", "luck_lv", "cdr_lv", "spd_lv", "max_ep_lv"
            )
        }

    def from_dict(self, d):
        for k, v in d.items():
            if hasattr(self, k):
                setattr(self, k, v)
