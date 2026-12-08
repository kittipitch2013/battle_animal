# ================= sub_skill_system.py (ส่วนที่ 1 / 8) =================
import pygame
import math
import random
from settings import *

SUB_SKILLS_DB = {
    "sub_blink": {
        "id": "sub_blink",
        "name": "1. วาร์ปหลบหลีก",
        "en": "BLINK",
        "cd": 60.0,
        "aim_type": "point",
        "range_tiles": 4.0,
        "color": (55, 230, 250),
        "desc": "เล็งเป้าหมายและวาร์ปเคลื่อนย้ายทันทีในระยะ 4 ช่อง เพื่อเอาตัวรอดจากศัตรู (CD 60 วิ)",
    },
    "sub_fortify": {
        "id": "sub_fortify",
        "name": "2. เกราะลดดาเมจ",
        "en": "FORTIFY",
        "cd": 90.0,
        "aim_type": "instant",
        "range_tiles": 0.0,
        "color": (255, 165, 50),
        "desc": "ลดความเสียหายทั้งหมดที่ได้รับจากศัตรูลง 40% เป็นเวลา 5 วินาที (CD 90 วิ)",
    },
    "sub_heal": {
        "id": "sub_heal",
        "name": "3. ฟื้นฟูฉุกเฉิน",
        "en": "HEAL",
        "cd": 90.0,
        "aim_type": "instant",
        "range_tiles": 0.0,
        "color": (65, 225, 110),
        "desc": "ฟื้นฟูพลังชีวิตให้ตัวเองทันที 15% ของ Max HP (CD 90 วิ)",
    },
    "sub_stealth": {
        "id": "sub_stealth",
        "name": "4. หายตัวพรางกาย",
        "en": "STEALTH",
        "cd": 75.0,
        "aim_type": "instant",
        "range_tiles": 0.0,
        "color": (185, 85, 255),
        "desc": "เข้าสู่สถานะหายตัวเป็นเวลา 5 วินาที ศัตรูมองไม่เห็นและหยุดไล่ตาม (CD 75 วิ)",
    },
    "sub_barrier": {
        "id": "sub_barrier",
        "name": "5. โล่พลังงาน",
        "en": "BARRIER",
        "cd": 90.0,
        "aim_type": "instant",
        "range_tiles": 0.0,
        "color": (80, 175, 255),
        "desc": "ได้รับโล่ป้องกัน 20% ของ Max HP นาน 10 วินาที (ครบ 10 วิโล่จะหายไป) (CD 90 วิ)",
    },
    "sub_scorch": {
        "id": "sub_scorch",
        "name": "6. ออร่าเพลิงเผาผลาญ",
        "en": "SCORCH",
        "cd": 60.0,
        "aim_type": "instant",
        "range_tiles": 4.5,
        "color": (255, 95, 45),
        "desc": "เผาศัตรูรอบตัว 1% ของ HP ศัตรู ทุกๆ 1 วินาที เป็นเวลา 5 วินาที (CD 60 วิ)",
    },
    "sub_berserk": {
        "id": "sub_berserk",
        "name": "7. คลั่งพลังสูงสุด",
        "en": "BERSERK",
        "cd": 90.0,
        "aim_type": "instant",
        "range_tiles": 0.0,
        "color": (245, 65, 75),
        "desc": "บัฟตัวเอง 10 วิ: ตีเร็ว +50%, เดินเร็ว +50%, ดาเมจ +20%, ดูดเลือด +20% (CD 90 วิ)",
    },
    "sub_execute": {
        "id": "sub_execute",
        "name": "8. ประหารรอบทิศ",
        "en": "EXECUTE",
        "cd": 60.0,
        "aim_type": "instant",
        "range_tiles": 5.0,
        "color": (255, 215, 60),
        "desc": "สร้างดาเมจรอบตัวรัศมี 5 ช่อง 15% Max HP ศัตรู | ติดตัว: ฆ่าด้วยสกิลนี้ลด CD 3 วิ/ตัว (CD 60 วิ)",
    },
# ================= sub_skill_system.py (ส่วนที่ 2 / 8) =================
    "sub_timewarp": {
        "id": "sub_timewarp",
        "name": "9. เร่งกระแสเวลา",
        "en": "REFRESH",
        "cd": 75.0,
        "aim_type": "instant",
        "range_tiles": 0.0,
        "color": (120, 240, 255),
        "desc": "ลดคูลดาวน์ที่เหลืออยู่ของทุกสกิลหลักของตัวเองลงครึ่งหนึ่ง (50%) ทันที (CD 75 วิ)",
    },
    "sub_stasis_nova": {
        "id": "sub_stasis_nova",
        "name": "10. คลื่นแช่แข็งหยุดเวลา",
        "en": "FREEZE",
        "cd": 65.0,
        "aim_type": "instant",
        "range_tiles": 5.5,
        "color": (130, 215, 255),
        "desc": "ปล่อยคลื่นเยือกแข็งรอบตัวรัศมี 5.5 ช่อง ทำให้ศัตรูทั้งหมดติด Stun 2.5 วิ และสโลว์ต่ออีก 3 วิ (CD 65 วิ)",
    },
    "sub_thunder_storm": {
        "id": "sub_thunder_storm",
        "name": "11. พายุสายฟ้าฟาด",
        "en": "THUNDER",
        "cd": 60.0,
        "aim_type": "instant",
        "range_tiles": 6.5,
        "color": (255, 235, 90),
        "desc": "เรียกสายฟ้าผ่าใส่ศัตรูในรัศมี 6.5 ช่อง สร้างดาเมจ 250 + 8% Max HP ศัตรู และสตั้น 0.8 วิ (CD 60 วิ)",
    },
    "sub_shockwave": {
        "id": "sub_shockwave",
        "name": "12. ระเบิดคลื่นกระแทก",
        "en": "PUSH",
        "cd": 45.0,
        "aim_type": "instant",
        "range_tiles": 4.5,
        "color": (255, 130, 80),
        "desc": "ระเบิดคลื่นพลังรอบตัวรัศมี 4.5 ช่อง ผลักศัตรูกระเด็นออกไปไกล 5 ช่อง พร้อมฟื้นฟู 40% Max EP (CD 45 วิ)",
    },
    "sub_vamp_field": {
        "id": "sub_vamp_field",
        "name": "13. เขตแดนสูบโลหิต",
        "en": "DRAIN",
        "cd": 75.0,
        "aim_type": "instant",
        "range_tiles": 5.0,
        "color": (215, 45, 95),
        "desc": "ดูดพลังชีวิตศัตรูรอบตัวรัศมี 5 ช่อง ตัวละ 6% Max HP ศัตรู มาฟื้นฟูให้ตัวเองทันที (CD 75 วิ)",
    },
    "sub_thorn_mirror": {
        "id": "sub_thorn_mirror",
        "name": "14. กระจกสะท้อนเทวะ",
        "en": "MIRROR",
        "cd": 80.0,
        "aim_type": "instant",
        "range_tiles": 0.0,
        "color": (240, 180, 255),
        "desc": "กางม่านสะท้อน 6 วิ: ลดดาเมจที่ได้รับ 30% และสะท้อนดาเมจ 100% กลับใส่ศัตรูรอบตัว (CD 80 วิ)",
    },
    "sub_immortal_will": {
        "id": "sub_immortal_will",
        "name": "15. จิตวิญญาณอมตะ",
        "en": "IMMORTAL",
        "cd": 110.0,
        "aim_type": "instant",
        "range_tiles": 0.0,
        "color": (255, 205, 55),
        "desc": "เข้าสู่สภาวะอมตะสมบูรณ์ 3.5 วินาที ไม่รับความเสียหายใดๆ และต้านทานสถานะทั้งหมด (CD 110 วิ)",
    },
}
# ================= sub_skill_system.py (ส่วนที่ 3 / 8) =================
class SubSkillSystem:
    def __init__(self):
        self.equipped = ["sub_blink", "sub_heal"]
        self.selected_id = "sub_blink"

    def toggle_equip(self, sid):
        if sid not in SUB_SKILLS_DB:
            return
        if sid in self.equipped:
            self.equipped.remove(sid)
        elif len(self.equipped) < 2:
            self.equipped.append(sid)

    def to_dict(self):
        return {"equipped": list(self.equipped)}

    def from_dict(self, d):
        if isinstance(d, dict) and "equipped" in d:
            valid = [s for s in d["equipped"] if s in SUB_SKILLS_DB]
            self.equipped = valid[:2]

    def _wrap_text(self, text, font, max_w):
        words = text.split(" ")
        lines, cur = [], ""
        for word in words:
            test = (cur + " " + word).strip()
            if font.size(test)[0] <= max_w:
                cur = test
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def draw_sub_skill_screen(self, surface, mouse_pos):
        w, h = surface.get_size()
        surface.fill((18, 20, 27))
        btns = []

        pygame.draw.rect(surface, (28, 30, 38), (0, 0, w, 60))
        pygame.draw.line(surface, (60, 70, 90), (0, 60), (w, 60), 2)
        surface.blit(font_lg.render(f"เลือกสกิลเสริม ({len(SUB_SKILLS_DB)} สกิล | สวมใส่ได้สูงสุด 2 สกิล)", True, YELLOW), (25, 14))
        eq_cnt = font_md.render(f"สวมใส่อยู่: {len(self.equipped)} / 2 สกิล", True, CYAN)
        surface.blit(eq_cnt, (w - eq_cnt.get_width() - 30, 18))

        # ตารางสกิลเสริม 15 สกิล (3 คอลัมน์ x 5 แถว)
        left_x, left_y = 24, 74
        cols = 3
        gap_x, gap_y = 10, 9
        left_area_w = int(w * 0.62)
        card_w = (left_area_w - gap_x * (cols - 1)) // cols
        card_h = max(86, (h - left_y - 74 - gap_y * 4) // 5)
        all_ids = list(SUB_SKILLS_DB.keys())

        for idx, sid in enumerate(all_ids):
            c_i = idx % cols
            r_i = idx // cols
            cx = left_x + c_i * (card_w + gap_x)
            cy = left_y + r_i * (card_h + gap_y)
            rect = pygame.Rect(cx, cy, card_w, card_h)

            info = SUB_SKILLS_DB[sid]
            s_col = info["color"]
            is_sel = (self.selected_id == sid)
            is_eq = (sid in self.equipped)

            bg = (46, 54, 72) if is_sel else (28, 32, 42)
            pygame.draw.rect(surface, bg, rect, border_radius=10)
            pygame.draw.rect(surface, YELLOW if is_sel else s_col, rect, 3 if is_sel else 2, border_radius=10)

            surface.blit(font_sm.render(info["name"], True, s_col), (cx + 10, cy + 8))
            surface.blit(font_sm.render(f"CD: {int(info['cd'])} วินาที", True, WHITE), (cx + 10, cy + 30))

            if is_eq:
                slot_num = self.equipped.index(sid) + 1
                badge = pygame.Rect(cx + 10, cy + card_h - 32, card_w - 20, 24)
                pygame.draw.rect(surface, (45, 155, 85), badge, border_radius=6)
                key_lbl = "Q" if slot_num == 1 else "E"
                bt = font_sm.render(f"ช่อง {slot_num} (กด {key_lbl})", True, WHITE)
                surface.blit(bt, (badge.centerx - bt.get_width() // 2, badge.centery - bt.get_height() // 2))
            else:
                surface.blit(font_sm.render("คลิกดูรายละเอียด", True, GRAY), (cx + 10, cy + card_h - 28))

            btns.append(("PICK_SUB", sid, rect))
# ================= sub_skill_system.py (ส่วนที่ 4 / 8) =================
        right_x = left_x + left_area_w + 18
        right_w = w - right_x - 24
        panel = pygame.Rect(right_x, left_y, right_w, h - 148)
        pygame.draw.rect(surface, (26, 30, 40), panel, border_radius=14)

        cur_info = SUB_SKILLS_DB[self.selected_id]
        p_col = cur_info["color"]
        pygame.draw.rect(surface, p_col, panel, 2, border_radius=14)

        surface.blit(font_lg.render(cur_info["name"], True, p_col), (right_x + 20, panel.y + 18))
        surface.blit(font_md.render(f"คูลดาวน์: {int(cur_info['cd'])} วินาที", True, YELLOW),
                     (right_x + 20, panel.y + 56))

        from lang_system import translate_text
        import main as _main_ref
        cur_lang = getattr(getattr(_main_ref, "menu", None), "language", "EN")
        desc_tr = translate_text(cur_info["desc"], cur_lang)
        desc_lines = self._wrap_text(desc_tr, font_sm, right_w - 40)
        for li, line in enumerate(desc_lines):
            surface.blit(font_sm.render(line, True, WHITE), (right_x + 20, panel.y + 94 + li * 24))

        surface.blit(font_md.render("ช่องสกิลเสริมในสนามรบ (2 ช่อง):", True, CYAN), (right_x + 20, panel.y + 215))
        for s_idx in range(2):
            box_y = panel.y + 250 + s_idx * 48
            s_box = pygame.Rect(right_x + 20, box_y, right_w - 40, 40)
            pygame.draw.rect(surface, (34, 40, 54), s_box, border_radius=8)
            pygame.draw.rect(surface, (80, 95, 120), s_box, 1, border_radius=8)
            if s_idx < len(self.equipped):
                eq_info = SUB_SKILLS_DB[self.equipped[s_idx]]
                lbl = font_sm.render(f"ช่อง {s_idx + 1}: {eq_info['name']} (CD {int(eq_info['cd'])}s)", True, eq_info["color"])
            else:
                lbl = font_sm.render(f"ช่อง {s_idx + 1}: - ว่าง -", True, GRAY)
            surface.blit(lbl, (s_box.x + 12, s_box.centery - lbl.get_height() // 2))

        is_eq = (self.selected_id in self.equipped)
        can_eq = is_eq or len(self.equipped) < 2
        eq_btn = pygame.Rect(right_x + 20, panel.bottom - 68, right_w - 40, 50)
        pygame.draw.rect(surface, (200, 65, 65) if is_eq else ((55, 190, 95) if can_eq else GRAY), eq_btn, border_radius=10)
        pygame.draw.rect(surface, WHITE, eq_btn, 2, border_radius=10)
        btn_txt = "ถอดสกิลเสริมออก" if is_eq else ("สวมใส่สกิลเสริมนี้" if can_eq else "ช่องสกิลเสริมเต็มแล้ว (2/2)")
        bt_surf = font_md.render(btn_txt, True, WHITE)
        surface.blit(bt_surf, (eq_btn.centerx - bt_surf.get_width() // 2, eq_btn.centery - bt_surf.get_height() // 2))
        btns.append(("TOGGLE_SUB", self.selected_id, eq_btn))

        back_rect = pygame.Rect(w // 2 - 110, h - 60, 220, 44)
        pygame.draw.rect(surface, (80, 85, 100), back_rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, back_rect, 2, border_radius=10)
        bk_t = font_md.render("กลับหน้าหลัก", True, WHITE)
        surface.blit(bk_t, (back_rect.centerx - bk_t.get_width() // 2, back_rect.centery - bk_t.get_height() // 2))
        btns.append(("BACK", None, back_rect))

        return btns
# ================= sub_skill_system.py (ส่วนที่ 5 / 8) =================
def init_player_sub_skills(player, sub_skills_sys):
    player.sub_skills = list(sub_skills_sys.equipped[:2])
    player.sub_cds = [0.0, 0.0]
    player.sub_fortify_timer = 0.0
    player.sub_stealth_timer = 0.0
    player.sub_barrier_hp = 0.0
    player.sub_barrier_max = 0.0
    player.sub_barrier_timer = 0.0
    player.sub_scorch_timer = 0.0
    player.sub_scorch_tick = 0.0
    player.sub_berserk_timer = 0.0
    player.sub_mirror_timer = 0.0
    player.sub_immortal_timer = 0.0
    player._sub_berserk_applied = False
    player._sub_effects = []
    player._sub_particles = []


def _spawn_sub_particles(player, x, y, count=14, col=CYAN, spd_min=50, spd_max=200, float_up=False):
    if not hasattr(player, "_sub_particles"):
        player._sub_particles = []
    for _ in range(count):
        a = random.uniform(-math.pi * 0.85, -math.pi * 0.15) if float_up else random.uniform(0, math.pi * 2)
        spd = random.uniform(spd_min, spd_max)
        player._sub_particles.append({
            "x": x, "y": y,
            "vx": math.cos(a) * spd,
            "vy": math.sin(a) * spd,
            "r": random.randint(2, 5),
            "t": random.uniform(0.28, 0.55),
            "max_t": 0.55,
            "col": col,
        })


def trigger_sub_skill(slot_idx, player, enemies, damage_texts, target_pos=None, screen_size=(1280, 720)):
    sub_list = getattr(player, "sub_skills", [])
    if slot_idx < 0 or slot_idx >= len(sub_list):
        return False
    if player.sub_cds[slot_idx] > 0:
        return False

    sid = sub_list[slot_idx]
    info = SUB_SKILLS_DB.get(sid)
    if not info:
        return False

    w, h = screen_size
    player.sub_cds[slot_idx] = info["cd"]

    # 1. วาร์ปหลบหลีก (ระยะ 4 ช่อง)
    if sid == "sub_blink":
        max_px = 4.0 * SCALE
        old_x, old_y = player.x, player.y
        if target_pos is not None:
            tx, ty = target_pos
            dx, dy = tx - player.x, ty - player.y
            dist = math.hypot(dx, dy)
            if dist > 1.0:
                step = min(dist, max_px)
                player.x += (dx / dist) * step
                player.y += (dy / dist) * step
            else:
                lx, ly = getattr(player, "last_move_dir", (1.0, 0.0))
                player.x += lx * max_px
                player.y += ly * max_px
        else:
            lx, ly = getattr(player, "last_move_dir", (1.0, 0.0))
            player.x += lx * max_px
            player.y += ly * max_px

        r = getattr(player, "radius", 20)
        player.x = max(r, min(w - r, player.x))
        player.y = max(r, min(h - r, player.y))
        player._sub_effects.append({"type": "blink", "x1": old_x, "y1": old_y, "x2": player.x, "y2": player.y, "t": 0.45, "max_t": 0.45})
        _spawn_sub_particles(player, old_x, old_y, 14, CYAN, 60, 180)
        _spawn_sub_particles(player, player.x, player.y, 18, WHITE, 80, 220)

    # 2. เกราะลดดาเมจ 40% นาน 5 วินาที
    elif sid == "sub_fortify":
        player.sub_fortify_timer = 5.0
        player._sub_effects.append({"type": "ring", "x": player.x, "y": player.y, "r": 65, "col": ORANGE, "t": 0.4, "max_t": 0.4})
        _spawn_sub_particles(player, player.x, player.y, 18, ORANGE, 70, 210)

    # 3. ฟื้นฟูฉุกเฉิน 15% Max HP
    elif sid == "sub_heal":
        heal_amt = player.max_hp * 0.15
        player.hp = min(player.max_hp, player.hp + heal_amt)
        if isinstance(damage_texts, list):
            from main import DamageText
            damage_texts.append(DamageText(player.x, player.y - 25, heal_amt, color=GREEN))
        player._sub_effects.append({"type": "heal_beam", "x": player.x, "y": player.y, "r": 65, "t": 0.55, "max_t": 0.55})
        _spawn_sub_particles(player, player.x, player.y, 22, GREEN, 40, 140, float_up=True)

    # 4. หายตัวพรางกาย 5 วินาที
    elif sid == "sub_stealth":
        player.sub_stealth_timer = 5.0
        player.is_invisible = True
        player._sub_effects.append({"type": "ring", "x": player.x, "y": player.y, "r": 60, "col": PURPLE, "t": 0.45, "max_t": 0.45})
        _spawn_sub_particles(player, player.x, player.y, 20, PURPLE, 50, 170)

    # 5. โล่พลังงาน 20% Max HP นาน 10 วินาที
    elif sid == "sub_barrier":
        player.sub_barrier_hp = player.max_hp * 0.20
        player.sub_barrier_max = player.sub_barrier_hp
        player.sub_barrier_timer = 10.0
        player._sub_effects.append({"type": "ring", "x": player.x, "y": player.y, "r": 70, "col": BLUE, "t": 0.45, "max_t": 0.45})
        _spawn_sub_particles(player, player.x, player.y, 20, CYAN, 70, 220)

    # 6. ออร่าเพลิงเผาผลาญ 5 วินาที
    elif sid == "sub_scorch":
        player.sub_scorch_timer = 5.0
        player.sub_scorch_tick = 1.0
        player._sub_effects.append({"type": "ring", "x": player.x, "y": player.y, "r": 4.5 * SCALE, "col": (255, 95, 45), "t": 0.45, "max_t": 0.45})
        _spawn_sub_particles(player, player.x, player.y, 24, ORANGE, 90, 260)

    # 7. คลั่งพลังสูงสุด 10 วินาที
    elif sid == "sub_berserk":
        player.sub_berserk_timer = 10.0
        player._sub_effects.append({"type": "ring", "x": player.x, "y": player.y, "r": 75, "col": RED, "t": 0.45, "max_t": 0.45})
        _spawn_sub_particles(player, player.x, player.y, 26, RED, 90, 280)

    # 8. ประหารรอบทิศ
    elif sid == "sub_execute":
        rad_px = 5.0 * SCALE
        kills = 0
        player._sub_effects.append({"type": "execute_nova", "x": player.x, "y": player.y, "r": rad_px, "t": 0.55, "max_t": 0.55})
        _spawn_sub_particles(player, player.x, player.y, 32, YELLOW, 110, 320)
        for e in enemies:
            if math.hypot(e.x - player.x, e.y - player.y) <= rad_px + getattr(e, "radius", 18):
                dmg_val = e.max_hp * 0.15
                e.hp -= dmg_val
                e._aura_hit_frame = True
                player._sub_effects.append({"type": "exec_mark", "x": e.x, "y": e.y, "r": getattr(e, "radius", 18) + 8, "t": 0.5, "max_t": 0.5})
                _spawn_sub_particles(player, e.x, e.y, 10, RED, 60, 190)
                if isinstance(damage_texts, list):
                    from main import DamageText
                    damage_texts.append(DamageText(e.x, e.y - e.radius, dmg_val, color=YELLOW, is_crit=True))
                if e.hp <= 0:
                    kills += 1
        if kills > 0:
            player.sub_cds[slot_idx] = max(0.0, player.sub_cds[slot_idx] - kills * 3.0)
# ================= sub_skill_system.py (ส่วนที่ 6 / 8) =================
    # 9. เร่งกระแสเวลา ลดคูลดาวน์ทุกสกิลหลักลงครึ่งหนึ่ง (50%)
    elif sid == "sub_timewarp":
        for cd_attr in ("s1_cd", "s2_cd", "s3_cd", "s4_cd"):
            c_val = getattr(player, cd_attr, 0.0)
            if c_val > 0:
                setattr(player, cd_attr, c_val * 0.5)
        player._sub_effects.append({"type": "time_clock", "x": player.x, "y": player.y, "r": 78, "t": 0.65, "max_t": 0.65})
        _spawn_sub_particles(player, player.x, player.y, 24, CYAN, 80, 250)

    # 10. คลื่นแช่แข็งหยุดเวลา (Stun 2.5 วิ + Slow 3 วิ)
    elif sid == "sub_stasis_nova":
        rad_px = 5.5 * SCALE
        player._sub_effects.append({"type": "ring", "x": player.x, "y": player.y, "r": rad_px, "col": (130, 215, 255), "t": 0.55, "max_t": 0.55})
        _spawn_sub_particles(player, player.x, player.y, 28, (130, 215, 255), 90, 280)
        for e in enemies:
            if math.hypot(e.x - player.x, e.y - player.y) <= rad_px + getattr(e, "radius", 18):
                if hasattr(e, "apply_stun"):
                    e.apply_stun(2.5)
                if hasattr(e, "apply_slow"):
                    e.apply_slow(5.5)
                _spawn_sub_particles(player, e.x, e.y, 8, WHITE, 40, 140)

    # 11. พายุสายฟ้าฟาด (250 + 8% Max HP ศัตรู + สตั้น 0.8 วิ)
    elif sid == "sub_thunder_storm":
        rad_px = 6.5 * SCALE
        player._sub_effects.append({"type": "ring", "x": player.x, "y": player.y, "r": rad_px, "col": YELLOW, "t": 0.5, "max_t": 0.5})
        _spawn_sub_particles(player, player.x, player.y, 30, YELLOW, 120, 320)
        for e in enemies:
            if math.hypot(e.x - player.x, e.y - player.y) <= rad_px + getattr(e, "radius", 18):
                dmg_val = 250.0 + e.max_hp * 0.08
                e.hp -= dmg_val
                e._aura_hit_frame = True
                if hasattr(e, "apply_stun"):
                    e.apply_stun(0.8)
                player._sub_effects.append({"type": "lightning_bolt", "x": e.x, "y": e.y, "t": 0.4, "max_t": 0.4})
                if isinstance(damage_texts, list):
                    from main import DamageText
                    damage_texts.append(DamageText(e.x, e.y - e.radius, dmg_val, color=YELLOW, is_crit=True))

    # 12. ระเบิดคลื่นกระแทก (ผลักออก 5 ช่อง + ฟื้นฟู 40% Max EP)
    elif sid == "sub_shockwave":
        rad_px = 4.5 * SCALE
        player.ep = min(player.max_ep, player.ep + player.max_ep * 0.40)
        player._sub_effects.append({"type": "ring", "x": player.x, "y": player.y, "r": rad_px, "col": ORANGE, "t": 0.45, "max_t": 0.45})
        _spawn_sub_particles(player, player.x, player.y, 26, ORANGE, 110, 300)
        for e in enemies:
            if math.hypot(e.x - player.x, e.y - player.y) <= rad_px + getattr(e, "radius", 18):
                if hasattr(e, "apply_knockback"):
                    e.apply_knockback(player.x, player.y, 5.0 * SCALE)
                if hasattr(e, "apply_slow"):
                    e.apply_slow(1.5)

    # 13. เขตแดนสูบโลหิต (ดูดตัวละ 6% Max HP ศัตรู)
    elif sid == "sub_vamp_field":
        rad_px = 5.0 * SCALE
        total_drained = 0.0
        player._sub_effects.append({"type": "ring", "x": player.x, "y": player.y, "r": rad_px, "col": (215, 45, 95), "t": 0.5, "max_t": 0.5})
        _spawn_sub_particles(player, player.x, player.y, 26, (215, 45, 95), 80, 240)
        for e in enemies:
            if math.hypot(e.x - player.x, e.y - player.y) <= rad_px + getattr(e, "radius", 18):
                drain = e.max_hp * 0.06
                e.hp -= drain
                e._aura_hit_frame = True
                total_drained += drain
                if isinstance(damage_texts, list):
                    from main import DamageText
                    damage_texts.append(DamageText(e.x, e.y - e.radius, drain, color=(255, 80, 130)))
        if total_drained > 0:
            heal_cap = min(player.max_hp * 0.50, total_drained)
            player.hp = min(player.max_hp, player.hp + heal_cap)
            if isinstance(damage_texts, list):
                from main import DamageText
                damage_texts.append(DamageText(player.x, player.y - 28, heal_cap, color=GREEN))

    # 14. กระจกสะท้อนเทวะ 6 วินาที
    elif sid == "sub_thorn_mirror":
        player.sub_mirror_timer = 6.0
        player._sub_effects.append({"type": "ring", "x": player.x, "y": player.y, "r": 72, "col": (240, 180, 255), "t": 0.45, "max_t": 0.45})
        _spawn_sub_particles(player, player.x, player.y, 22, (240, 180, 255), 80, 240)

    # 15. จิตวิญญาณอมตะ 3.5 วินาที
    elif sid == "sub_immortal_will":
        player.sub_immortal_timer = 3.5
        player.stun_timer = 0.0
        player.slow_timer = 0.0
        player._sub_effects.append({"type": "heal_beam", "x": player.x, "y": player.y, "r": 75, "t": 0.55, "max_t": 0.55})
        _spawn_sub_particles(player, player.x, player.y, 30, YELLOW, 90, 280)

    return True
# ================= sub_skill_system.py (ส่วนที่ 7 / 8) =================
def update_and_draw_sub_skills(surface, player, enemies, dt, damage_texts=None):
    if not hasattr(player, "sub_cds"):
        return

    now_t = pygame.time.get_ticks() * 0.001

    for i in range(len(player.sub_cds)):
        if player.sub_cds[i] > 0:
            player.sub_cds[i] = max(0.0, player.sub_cds[i] - dt)

    # อมตะสมบูรณ์ (sub_immortal_will)
    if getattr(player, "sub_immortal_timer", 0.0) > 0:
        player.sub_immortal_timer = max(0.0, player.sub_immortal_timer - dt)
        player.stun_timer = 0.0
        player.slow_timer = 0.0

    prev_hp = getattr(player, "_sub_prev_hp", player.hp)
    if player.hp < prev_hp:
        dmg_taken = prev_hp - player.hp

        if getattr(player, "sub_immortal_timer", 0.0) > 0:
            player.hp = prev_hp
            dmg_taken = 0.0

        if dmg_taken > 0 and getattr(player, "sub_fortify_timer", 0.0) > 0:
            saved = dmg_taken * 0.40
            player.hp += saved
            dmg_taken -= saved

        if dmg_taken > 0 and getattr(player, "sub_mirror_timer", 0.0) > 0:
            saved = dmg_taken * 0.30
            player.hp += saved
            if enemies:
                nearest = min(enemies, key=lambda en: math.hypot(en.x - player.x, en.y - player.y))
                nearest.hp -= dmg_taken
                nearest._aura_hit_frame = True
                if isinstance(damage_texts, list):
                    from main import DamageText
                    damage_texts.append(DamageText(nearest.x, nearest.y - nearest.radius, dmg_taken, color=(240, 180, 255)))
            dmg_taken -= saved

        if dmg_taken > 0 and getattr(player, "sub_barrier_hp", 0.0) > 0 and getattr(player, "sub_barrier_timer", 0.0) > 0:
            absorbed = min(player.sub_barrier_hp, dmg_taken)
            player.sub_barrier_hp -= absorbed
            player.hp += absorbed
            _spawn_sub_particles(player, player.x, player.y, 6, CYAN, 50, 140)
            if player.sub_barrier_hp <= 0:
                player.sub_barrier_hp = 0.0
                player.sub_barrier_timer = 0.0

    if getattr(player, "sub_fortify_timer", 0.0) > 0:
        player.sub_fortify_timer = max(0.0, player.sub_fortify_timer - dt)

    if getattr(player, "sub_mirror_timer", 0.0) > 0:
        player.sub_mirror_timer = max(0.0, player.sub_mirror_timer - dt)

    if getattr(player, "sub_barrier_timer", 0.0) > 0:
        player.sub_barrier_timer = max(0.0, player.sub_barrier_timer - dt)
        if player.sub_barrier_timer <= 0:
            player.sub_barrier_hp = 0.0

    if getattr(player, "sub_stealth_timer", 0.0) > 0:
        player.sub_stealth_timer = max(0.0, player.sub_stealth_timer - dt)
        player.is_invisible = True
        if random.random() < 0.35:
            _spawn_sub_particles(player, player.x, player.y, 1, PURPLE, 15, 45)
        if player.sub_stealth_timer <= 0:
            player.is_invisible = False

    if getattr(player, "sub_scorch_timer", 0.0) > 0:
        player.sub_scorch_timer = max(0.0, player.sub_scorch_timer - dt)
        player.sub_scorch_tick += dt
        if random.random() < 0.45:
            ang_f = random.uniform(0, math.pi * 2)
            rad_f = random.uniform(20, 4.5 * SCALE)
            _spawn_sub_particles(player, player.x + math.cos(ang_f) * rad_f, player.y + math.sin(ang_f) * rad_f, 1, ORANGE, 20, 55, float_up=True)
        if player.sub_scorch_tick >= 1.0:
            player.sub_scorch_tick -= 1.0
            rad_px = 4.5 * SCALE
            for e in enemies:
                if math.hypot(e.x - player.x, e.y - player.y) <= rad_px + getattr(e, "radius", 18):
                    burn_d = max(1.0, e.hp * 0.01)
                    e.hp -= burn_d
                    e._aura_hit_frame = True
                    _spawn_sub_particles(player, e.x, e.y, 7, ORANGE, 40, 120, float_up=True)
                    if isinstance(damage_texts, list):
                        from main import DamageText
                        damage_texts.append(DamageText(e.x, e.y - e.radius, burn_d, color=ORANGE))

    if getattr(player, "sub_berserk_timer", 0.0) > 0:
        player.sub_berserk_timer = max(0.0, player.sub_berserk_timer - dt)
        if random.random() < 0.45:
            _spawn_sub_particles(player, player.x + random.uniform(-14, 14), player.y, 1, RED, 30, 80, float_up=True)
        if not getattr(player, "_sub_berserk_applied", False):
            player._sub_berserk_applied = True
            player._pre_berserk_spd = getattr(player, "base_speed", getattr(player, "speed", 220.0))
            player._pre_berserk_aa = getattr(player, "aa_base_interval", 0.45)
            player._pre_berserk_dmg = getattr(player, "tree_dmg_bonus", 0.0)
            player._pre_berserk_ls = getattr(player, "lifesteal", 0.0)

            if hasattr(player, "speed"):
                player.speed = player._pre_berserk_spd * 1.50
            if hasattr(player, "base_speed"):
                player.base_speed = player._pre_berserk_spd * 1.50
            if hasattr(player, "aa_base_interval"):
                player.aa_base_interval = player._pre_berserk_aa / 1.50
            if hasattr(player, "tree_dmg_bonus"):
                player.tree_dmg_bonus = player._pre_berserk_dmg + 0.20
            player.lifesteal = player._pre_berserk_ls + 0.20

        prev_emap = getattr(player, "_sub_prev_emap", {})
        for e in enemies:
            old_eh = prev_emap.get(id(e))
            if old_eh is not None and e.hp < old_eh and player.hp < player.max_hp:
                player.hp = min(player.max_hp, player.hp + (old_eh - e.hp) * 0.20)
    elif getattr(player, "_sub_berserk_applied", False):
        player._sub_berserk_applied = False
        if hasattr(player, "speed"):
            player.speed = getattr(player, "_pre_berserk_spd", 220.0)
        if hasattr(player, "base_speed"):
            player.base_speed = getattr(player, "_pre_berserk_spd", 220.0)
        if hasattr(player, "aa_base_interval"):
            player.aa_base_interval = getattr(player, "_pre_berserk_aa", 0.45)
        if hasattr(player, "tree_dmg_bonus"):
            player.tree_dmg_bonus = getattr(player, "_pre_berserk_dmg", 0.0)
        player.lifesteal = getattr(player, "_pre_berserk_ls", 0.0)

    player._sub_prev_hp = player.hp
    player._sub_prev_emap = {id(en): en.hp for en in enemies}
# ================= sub_skill_system.py (ส่วนที่ 8 / 8) =================
    px, py = int(player.x), int(player.y)
    pr = getattr(player, "radius", 20)

    # เกราะลดดาเมจ 40%
    if getattr(player, "sub_fortify_timer", 0.0) > 0:
        hex_r = pr + 12
        pts = []
        for k in range(6):
            a = now_t * 3.0 + k * (math.pi / 3)
            pts.append((px + math.cos(a) * hex_r, py + math.sin(a) * hex_r))
        pygame.draw.polygon(surface, ORANGE, pts, 3)

    # กระจกสะท้อนเทวะ 6 วิ
    if getattr(player, "sub_mirror_timer", 0.0) > 0:
        oct_r = pr + 15
        pts = []
        for k in range(8):
            a = -now_t * 2.5 + k * (math.pi / 4)
            pts.append((px + math.cos(a) * oct_r, py + math.sin(a) * oct_r))
        pygame.draw.polygon(surface, (240, 180, 255), pts, 2)

    # จิตวิญญาณอมตะ 3.5 วิ
    if getattr(player, "sub_immortal_timer", 0.0) > 0:
        pygame.draw.circle(surface, YELLOW, (px, py), pr + 16, 4)
        pygame.draw.circle(surface, WHITE, (px, py), pr + 11, 2)
        im_t = font_sm.render(f"IMMORTAL {player.sub_immortal_timer:.1f}s", True, YELLOW)
        surface.blit(im_t, (px - im_t.get_width() // 2, py - pr - 52))

    # โล่พลังงาน 20% Max HP
    if getattr(player, "sub_barrier_hp", 0.0) > 0:
        br = pr + 14
        b_surf = pygame.Surface((br * 2 + 4, br * 2 + 4), pygame.SRCALPHA)
        pygame.draw.circle(b_surf, (65, 195, 255, 65), (br + 2, br + 2), br)
        pygame.draw.circle(b_surf, (140, 240, 255, 210), (br + 2, br + 2), br, 3)
        surface.blit(b_surf, (px - br - 2, py - br - 2))
        max_b = max(1.0, getattr(player, "sub_barrier_max", player.max_hp * 0.20))
        sr = max(0.0, min(1.0, player.sub_barrier_hp / max_b))
        pygame.draw.rect(surface, BLACK, (px - 24, py - pr - 16, 48, 5))
        pygame.draw.rect(surface, CYAN, (px - 24, py - pr - 16, int(48 * sr), 5))

    # หายตัวพรางกาย
    if getattr(player, "sub_stealth_timer", 0.0) > 0:
        s_surf = pygame.Surface((pr * 2 + 16, pr * 2 + 16), pygame.SRCALPHA)
        pygame.draw.circle(s_surf, (185, 85, 255, 75), (pr + 8, pr + 8), pr + 5)
        pygame.draw.circle(s_surf, (220, 150, 255, 190), (pr + 8, pr + 8), pr + 5, 2)
        surface.blit(s_surf, (px - pr - 8, py - pr - 8))
        st_t = font_sm.render(f"STEALTH {player.sub_stealth_timer:.1f}s", True, PURPLE)
        surface.blit(st_t, (px - st_t.get_width() // 2, py - pr - 52))

    # ออร่าเพลิงเผาผลาญ
    if getattr(player, "sub_scorch_timer", 0.0) > 0:
        sr_px = int(4.5 * SCALE)
        pygame.draw.circle(surface, (255, 95, 45), (px, py), sr_px, 2)
        for k in range(6):
            fa = now_t * 3.5 + k * (math.pi / 3)
            fx = px + math.cos(fa) * sr_px
            fy = py + math.sin(fa) * sr_px
            pygame.draw.circle(surface, ORANGE, (int(fx), int(fy)), 7)
            pygame.draw.circle(surface, YELLOW, (int(fx), int(fy)), 4)

    # คลั่งพลังสูงสุด
    if getattr(player, "sub_berserk_timer", 0.0) > 0:
        rect = pygame.Rect(px - pr - 10, py - pr - 10, (pr + 10) * 2, (pr + 10) * 2)
        pygame.draw.arc(surface, RED, rect, now_t * 9.0, now_t * 9.0 + 2.3, 4)
        pygame.draw.arc(surface, YELLOW, rect, now_t * 9.0 + math.pi, now_t * 9.0 + math.pi + 2.3, 3)

    # --- วาด Effect จังหวะกดใช้งานสกิลเสริม ---
    for eff in getattr(player, "_sub_effects", [])[:]:
        eff["t"] -= dt
        if eff["t"] <= 0:
            player._sub_effects.remove(eff)
            continue
        ratio = max(0.0, eff["t"] / eff.get("max_t", 0.45))
        et = eff["type"]

        if et == "blink":
            pygame.draw.line(surface, CYAN, (eff["x1"], eff["y1"]), (eff["x2"], eff["y2"]), max(2, int(10 * ratio)))
            pygame.draw.line(surface, WHITE, (eff["x1"], eff["y1"]), (eff["x2"], eff["y2"]), max(1, int(4 * ratio)))
            pygame.draw.circle(surface, CYAN, (int(eff["x1"]), int(eff["y1"])), int(26 * ratio), 2)
            pygame.draw.circle(surface, WHITE, (int(eff["x2"]), int(eff["y2"])), int(38 * (1.2 - 0.5 * ratio)), 3)

        elif et == "ring":
            cur_r = int(eff["r"] * (1.2 - 0.55 * ratio))
            pygame.draw.circle(surface, eff["col"], (px, py), cur_r, max(2, int(8 * ratio)))
            pygame.draw.circle(surface, WHITE, (px, py), int(cur_r * 0.7), max(1, int(4 * ratio)))

        elif et == "heal_beam":
            cur_r = int(eff["r"] * (1.15 - 0.5 * ratio))
            pygame.draw.circle(surface, GREEN, (px, py), cur_r, max(2, int(7 * ratio)))
            bh = int(85 * ratio)
            pygame.draw.line(surface, GREEN, (px - 10, py + 8), (px - 10, py - bh), 3)
            pygame.draw.line(surface, WHITE, (px, py + 12), (px, py - bh - 12), 4)
            pygame.draw.line(surface, GREEN, (px + 10, py + 8), (px + 10, py - bh), 3)

        elif et == "execute_nova":
            cur_r = int(eff["r"] * (1.15 - 0.55 * ratio))
            pygame.draw.circle(surface, YELLOW, (int(eff["x"]), int(eff["y"])), cur_r, max(3, int(12 * ratio)))
            pygame.draw.circle(surface, RED, (int(eff["x"]), int(eff["y"])), int(cur_r * 0.78), max(2, int(7 * ratio)))

        elif et == "exec_mark":
            ex, ey, er = int(eff["x"]), int(eff["y"]), int(eff["r"])
            pygame.draw.line(surface, RED, (ex - er, ey - er), (ex + er, ey + er), max(2, int(5 * ratio)))
            pygame.draw.line(surface, YELLOW, (ex - er, ey + er), (ex + er, ey - er), max(1, int(3 * ratio)))

        elif et == "lightning_bolt":
            lx, ly = int(eff["x"]), int(eff["y"])
            pts = [(lx + 15, ly - 140), (lx - 12, ly - 85), (lx + 10, ly - 45), (lx, ly)]
            pygame.draw.lines(surface, YELLOW, False, pts, max(2, int(6 * ratio)))
            pygame.draw.lines(surface, WHITE, False, pts, max(1, int(2 * ratio)))

        elif et == "time_clock":
            cur_r = int(eff["r"] * (1.15 - 0.45 * ratio))
            pygame.draw.circle(surface, CYAN, (px, py), cur_r, max(2, int(7 * ratio)))
            cd_txt = font_md.render("CD -50%!", True, CYAN)
            surface.blit(cd_txt, (px - cd_txt.get_width() // 2, py - 58 - int((1.0 - ratio) * 18)))

    for p in getattr(player, "_sub_particles", [])[:]:
        p["x"] += p["vx"] * dt
        p["y"] += p["vy"] * dt
        p["t"] -= dt
        if p["t"] <= 0:
            player._sub_particles.remove(p)
            continue
        r_p = max(1, int(p["r"] * (p["t"] / p["max_t"])))
        pygame.draw.circle(surface, p["col"], (int(p["x"]), int(p["y"])), r_p)
