# ================= item_system.py (ส่วนที่ 1 / 6) =================
import pygame
import random
from settings import *
from mobile_ui import GOLD_BRIGHT

RARITY_ORDER = ["COMMON", "RARE", "EPIC", "LEGENDARY"]
RARITY_COLORS = {
    "COMMON": (180, 185, 195),
    "RARE": (65, 165, 255),
    "EPIC": (185, 85, 255),
    "LEGENDARY": (255, 195, 50),
}

ITEM_SLOTS = ["WEAPON", "ARMOR", "HELMET", "BOOTS", "RING", "AMULET"]
SLOT_NAMES_TH = {
    "WEAPON": "อาวุธ",
    "ARMOR": "ชุดเกราะ",
    "HELMET": "หมวก",
    "BOOTS": "รองเท้า",
    "RING": "แหวน",
    "AMULET": "เครื่องราง"
}
SLOT_NAMES = SLOT_NAMES_TH

STAT_LABELS_TH = {
    "phys_atk": "พลังโจมตีกายภาพ",
    "mag_atk": "พลังโจมตีเวท",
    "phys_def": "เกราะกายภาพ",
    "mag_def": "ต้านทานเวท",
    "max_hp": "HP สูงสุด",
    "max_ep": "EP สูงสุด",
    "hp_regen": "ฟื้นฟู HP/วิ",
    "ep_regen": "ฟื้นฟู EP/วิ",
    "move_speed": "ความเร็วเคลื่อนที่",
    "move_speed_pct": "ความเร็วเคลื่อนที่ %",
    "aspd_pct": "ความเร็วโจมตี %",
    "crit_rate": "อัตราคริติคอล %",
    "crit_dmg": "ความแรงคริติคอล %",
    "lifesteal": "ดูดเลือด %",
    "armor_pen_flat": "เจาะเกราะ (หน่วย)",
    "armor_pen_pct": "เจาะเกราะ %",
    "mag_pen_pct": "เจาะเวท %",
    "cdr": "ลดคูลดาวน์ %",
    "status_inflict_pct": "เพิ่มเวลาดีบัฟศัตรู %",
    "status_resist_pct": "ต้านทานสถานะ %",
    "dmg_pct": "ความเสียหายรวม %",
    "phys_pct": "ความเสียหายกายภาพ %",
    "mag_pct": "ความเสียหายเวท %",
    "hp_pct": "HP สูงสุด %",
    "armor_pct": "พลังป้องกันรวม %"
}

def format_item_stats(stats_dict, lv=1):
    mult = 1.0 + max(0, int(lv) - 1) * 0.20
    lines = []
    for sk, sv in stats_dict.items():
        val = sv * mult
        label = STAT_LABELS_TH.get(sk, sk)
        if sk.endswith("_pct") or sk in ("crit_rate", "crit_dmg", "lifesteal", "cdr"):
            val_str = f"+{val * 100:.1f}%"
        else:
            val_str = f"+{val:.1f}"
        lines.append(f"{label}: {val_str}")
    return lines

ITEMS_DB = {
    # --- WEAPON (8 ชิ้น) ---
    "wp_iron_blade": {"name": "ดาบเหล็กกล้า", "slot": "WEAPON", "rarity": "COMMON", "stats": {"phys_atk": 25, "aspd_pct": 0.08}},
    "wp_oak_wand": {"name": "คทาไม้โอ๊ค", "slot": "WEAPON", "rarity": "COMMON", "stats": {"mag_atk": 28, "ep_regen": 2.0}},
    "wp_hunter_bow": {"name": "ธนูนักล่า", "slot": "WEAPON", "rarity": "COMMON", "stats": {"phys_atk": 20, "crit_rate": 0.07, "aspd_pct": 0.06}},
    "wp_arcane_staff": {"name": "คทาเวทมนตร์", "slot": "WEAPON", "rarity": "RARE", "stats": {"mag_atk": 45, "mag_pen_pct": 0.12, "max_ep": 30}},
    "wp_crimson_katana": {"name": "ดาบคาตานะโลหิต", "slot": "WEAPON", "rarity": "RARE", "stats": {"phys_atk": 42, "lifesteal": 0.06, "aspd_pct": 0.12}},
    "wp_thunder_spear": {"name": "หอกอัสนีบาต", "slot": "WEAPON", "rarity": "EPIC", "stats": {"phys_atk": 62, "armor_pen_flat": 25, "aspd_pct": 0.16}},
    "wp_void_grimoire": {"name": "คัมภีร์มิติมืด", "slot": "WEAPON", "rarity": "EPIC", "stats": {"mag_atk": 70, "mag_pct": 0.14, "cdr": 0.10}},
    "wp_dragon_slayer": {"name": "ดาบสังหารมังกร", "slot": "WEAPON", "rarity": "LEGENDARY", "stats": {"phys_atk": 85, "crit_rate": 0.15, "crit_dmg": 0.35, "armor_pen_pct": 0.20}},

    # --- ARMOR (8 ชิ้น) ---
    "ar_leather_vest": {"name": "เกราะหนังเบา", "slot": "ARMOR", "rarity": "COMMON", "stats": {"phys_def": 18, "max_hp": 120}},
    "ar_linen_tunic": {"name": "เสื้อคลุมผ้าลินิน", "slot": "ARMOR", "rarity": "COMMON", "stats": {"mag_def": 20, "max_ep": 25, "hp_regen": 2.0}},
    "ar_chainmail": {"name": "เกราะโซ่ถัก", "slot": "ARMOR", "rarity": "COMMON", "stats": {"phys_def": 24, "mag_def": 12, "max_hp": 90}},
    "ar_mage_robe": {"name": "เสื้อคลุมจอมเวท", "slot": "ARMOR", "rarity": "RARE", "stats": {"mag_def": 35, "phys_def": 20, "ep_regen": 4.0}},
    "ar_knight_plate": {"name": "เกราะอัศวินเหล็ก", "slot": "ARMOR", "rarity": "RARE", "stats": {"phys_def": 42, "max_hp": 260, "status_resist_pct": 0.10}},
    "ar_titan_plate": {"name": "เกราะไททัน", "slot": "ARMOR", "rarity": "EPIC", "stats": {"phys_def": 65, "mag_def": 45, "max_hp": 450, "hp_regen": 6.0}},
    "ar_shadow_cloak": {"name": "ผ้าคลุมเงารัตติกาล", "slot": "ARMOR", "rarity": "EPIC", "stats": {"phys_def": 38, "mag_def": 38, "move_speed_pct": 0.12, "crit_dmg": 0.20}},
    "ar_aegis_god": {"name": "เกราะเทวะผู้พิทักษ์", "slot": "ARMOR", "rarity": "LEGENDARY", "stats": {"phys_def": 90, "mag_def": 90, "hp_pct": 0.20, "armor_pct": 0.18}},
# ================= item_system.py (ส่วนที่ 2 / 6) =================
    # --- HELMET (8 ชิ้น) ---
    "hm_scout_hood": {"name": "ฮู้ดนักลาดตระเวน", "slot": "HELMET", "rarity": "COMMON", "stats": {"crit_rate": 0.06, "max_hp": 80}},
    "hm_iron_cap": {"name": "หมวกเหล็กทหาร", "slot": "HELMET", "rarity": "COMMON", "stats": {"phys_def": 16, "max_hp": 110}},
    "hm_apprentice_hat": {"name": "หมวกจอมเวทฝึกหัด", "slot": "HELMET", "rarity": "COMMON", "stats": {"mag_atk": 18, "max_ep": 20}},
    "hm_warlord_helm": {"name": "หมวกขุนศึก", "slot": "HELMET", "rarity": "RARE", "stats": {"phys_def": 28, "status_resist_pct": 0.20, "max_hp": 200}},
    "hm_assassin_mask": {"name": "หน้ากากนักฆ่า", "slot": "HELMET", "rarity": "RARE", "stats": {"crit_rate": 0.09, "crit_dmg": 0.18, "armor_pen_flat": 15}},
    "hm_sage_crown": {"name": "มงกุฎปราชญ์", "slot": "HELMET", "rarity": "EPIC", "stats": {"mag_atk": 40, "cdr": 0.15, "max_ep": 50}},
    "hm_berserk_helm": {"name": "หมวกเขาปีศาจคลั่ง", "slot": "HELMET", "rarity": "EPIC", "stats": {"phys_atk": 45, "phys_pct": 0.12, "lifesteal": 0.05}},
    "hm_crown_eternity": {"name": "มงกุฎจักรพรรดินิรันดร์", "slot": "HELMET", "rarity": "LEGENDARY", "stats": {"dmg_pct": 0.16, "cdr": 0.16, "status_resist_pct": 0.25, "max_hp": 350}},

    # --- BOOTS (8 ชิ้น) ---
    "bt_swift_boots": {"name": "รองเท้าความเร็ว", "slot": "BOOTS", "rarity": "COMMON", "stats": {"move_speed": 35, "aspd_pct": 0.06}},
    "bt_leather_shoes": {"name": "รองเท้าหนังเดินทาง", "slot": "BOOTS", "rarity": "COMMON", "stats": {"move_speed": 30, "max_hp": 90}},
    "bt_mana_sandals": {"name": "รองเท้าแตะเวทมนตร์", "slot": "BOOTS", "rarity": "COMMON", "stats": {"move_speed": 28, "ep_regen": 2.5}},
    "bt_wind_walker": {"name": "รองเท้าเหยียบวายุ", "slot": "BOOTS", "rarity": "RARE", "stats": {"move_speed_pct": 0.18, "cdr": 0.10}},
    "bt_iron_greaves": {"name": "รองเท้าเกราะหนัก", "slot": "BOOTS", "rarity": "RARE", "stats": {"move_speed": 32, "phys_def": 25, "mag_def": 20}},
    "bt_shadow_step": {"name": "รองเท้าย่างก้าวเงา", "slot": "BOOTS", "rarity": "EPIC", "stats": {"move_speed_pct": 0.22, "crit_rate": 0.08, "aspd_pct": 0.14}},
    "bt_arcane_treads": {"name": "รองเท้าจอมขมังเวท", "slot": "BOOTS", "rarity": "EPIC", "stats": {"move_speed": 42, "mag_pen_pct": 0.15, "cdr": 0.12}},
    "bt_hermes_greaves": {"name": "รองเท้าเทพเฮอร์มีส", "slot": "BOOTS", "rarity": "LEGENDARY", "stats": {"move_speed_pct": 0.28, "aspd_pct": 0.22, "status_resist_pct": 0.25}},

    # --- RING (8 ชิ้น) ---
    "rg_copper_band": {"name": "แหวนทองแดง", "slot": "RING", "rarity": "COMMON", "stats": {"phys_atk": 14, "max_hp": 70}},
    "rg_sapphire_ring": {"name": "แหวนไพลิน", "slot": "RING", "rarity": "COMMON", "stats": {"mag_atk": 16, "max_ep": 20}},
    "rg_ruby_ring": {"name": "แหวนทับทิม", "slot": "RING", "rarity": "COMMON", "stats": {"crit_dmg": 0.12, "hp_regen": 1.8}},
    "rg_vampire_ring": {"name": "แหวนดูดโลหิต", "slot": "RING", "rarity": "RARE", "stats": {"lifesteal": 0.08, "phys_atk": 20}},
    "rg_chrono_ring": {"name": "แหวนเร่งเวลา", "slot": "RING", "rarity": "RARE", "stats": {"cdr": 0.12, "ep_regen": 3.0}},
    "rg_hex_band": {"name": "แหวนคำสาป", "slot": "RING", "rarity": "EPIC", "stats": {"status_inflict_pct": 0.30, "mag_atk": 35, "mag_pen_pct": 0.15}},
    "rg_execution_ring": {"name": "แหวนเพชฌฆาต", "slot": "RING", "rarity": "EPIC", "stats": {"crit_rate": 0.10, "crit_dmg": 0.28, "armor_pen_pct": 0.12}},
    "rg_infinity_loop": {"name": "แหวนอนันตกาล", "slot": "RING", "rarity": "LEGENDARY", "stats": {"dmg_pct": 0.18, "crit_rate": 0.12, "cdr": 0.15, "lifesteal": 0.06}},

    # --- AMULET (8 ชิ้น) ---
    "am_life_charm": {"name": "เครื่องรางแห่งชีวิต", "slot": "AMULET", "rarity": "COMMON", "stats": {"max_hp": 180, "hp_regen": 3.5}},
    "am_mana_pendant": {"name": "จี้หยกจิตวิญญาณ", "slot": "AMULET", "rarity": "COMMON", "stats": {"max_ep": 40, "ep_regen": 3.0}},
    "am_ward_talisman": {"name": "ยันต์คุ้มกันภัย", "slot": "AMULET", "rarity": "COMMON", "stats": {"phys_def": 15, "mag_def": 15, "status_resist_pct": 0.08}},
    "am_fury_totem": {"name": "โทเทมโทสะ", "slot": "AMULET", "rarity": "RARE", "stats": {"phys_pct": 0.10, "aspd_pct": 0.10, "phys_atk": 22}},
    "am_astral_orb": {"name": "ลูกแก้วดารา", "slot": "AMULET", "rarity": "RARE", "stats": {"mag_pct": 0.10, "cdr": 0.08, "mag_atk": 26}},
    "am_piercer_idol": {"name": "รูปเคารพทะลวงเกราะ", "slot": "AMULET", "rarity": "EPIC", "stats": {"armor_pen_flat": 30, "armor_pen_pct": 0.15, "phys_atk": 30}},
    "am_phoenix_feather": {"name": "ขนนกฟีนิกซ์", "slot": "AMULET", "rarity": "EPIC", "stats": {"hp_pct": 0.15, "hp_regen": 8.0, "status_inflict_pct": 0.22}},
    "am_celestial_heart": {"name": "หัวใจแห่งสวรรค์", "slot": "AMULET", "rarity": "LEGENDARY", "stats": {"hp_pct": 0.22, "armor_pct": 0.20, "hp_regen": 10.0, "ep_regen": 6.0}},
}
# ================= item_system.py (ส่วนที่ 3 / 6) =================
class ItemSystem:
    def __init__(self):
        self.item_fragments = {iid: 0 for iid in ITEMS_DB}
        self.item_levels = {iid: 0 for iid in ITEMS_DB}
        self.owned = {iid: {"fragments": 0, "level": 0} for iid in ITEMS_DB}
        self.equipped = {slot: None for slot in ITEM_SLOTS}
        self.selected_slot = "WEAPON"
        self.selected_item_id = "wp_iron_blade"
        self.max_level = 10
        self.gacha_cost = 10
        self.message = ""
        self.msg_timer = 0.0
        self.last_roll_result = None
        self.last_gacha_result = None

    def _sync_owned(self):
        for iid in ITEMS_DB:
            lv = self.item_levels.get(iid, 0)
            self.owned[iid] = {
                "fragments": self.item_fragments.get(iid, 0),
                "level": lv,
                "lv": lv,
            }

    def to_dict(self):
        return {
            "item_fragments": dict(self.item_fragments),
            "item_levels": dict(self.item_levels),
            "equipped": dict(self.equipped),
        }

    def from_dict(self, data):
        if not isinstance(data, dict):
            return
        if "owned" in data and isinstance(data["owned"], dict):
            for k, info in data["owned"].items():
                if k in ITEMS_DB and isinstance(info, dict):
                    self.item_fragments[k] = int(info.get("fragments", 0))
                    self.item_levels[k] = int(info.get("level", 0))
        for k, v in data.get("item_fragments", {}).items():
            if k in self.item_fragments:
                self.item_fragments[k] = int(v)
        for k, v in data.get("item_levels", {}).items():
            if k in self.item_levels:
                self.item_levels[k] = int(v)
        for slot, iid in data.get("equipped", {}).items():
            if slot in self.equipped:
                self.equipped[slot] = iid if iid in ITEMS_DB else None
        self._sync_owned()

    def get_upgrade_cost(self, item_id):
        lv = self.item_levels.get(item_id, 0)
        rarity = ITEMS_DB[item_id]["rarity"]
        base_gold = {"COMMON": 600, "RARE": 900, "EPIC": 1600, "LEGENDARY": 2500}.get(rarity, 400)
        if lv <= 0:
            return 5, base_gold
        return 5, int(base_gold * (1.0 + lv * 0.8))

    def get_item_effective_stats(self, item_id):
        lv = self.item_levels.get(item_id, 0)
        if lv <= 0:
            return {}
        mult = 1.0 + (lv - 1) * 0.20
        return {k: v * mult for k, v in ITEMS_DB[item_id]["stats"].items()}

    def get_total_stats(self):
        totals = {}
        for slot, iid in self.equipped.items():
            if iid and self.item_levels.get(iid, 0) > 0:
                for k, v in self.get_item_effective_stats(iid).items():
                    totals[k] = totals.get(k, 0.0) + v
        return totals
# ================= item_system.py (ส่วนที่ 4 / 6) =================
    def toggle_equip(self, item_id):
        if self.item_levels.get(item_id, 0) <= 0:
            return False
        slot = ITEMS_DB[item_id]["slot"]
        if self.equipped.get(slot) == item_id:
            self.equipped[slot] = None
        else:
            self.equipped[slot] = item_id
        return True

    def craft_or_upgrade(self, item_id, menu):
        lv = self.item_levels.get(item_id, 0)
        if lv >= self.max_level:
            self.message = "ไอเทมเลเวลสูงสุดแล้ว!"
            self.msg_timer = 1.6
            return False
        req_frag, req_gold = self.get_upgrade_cost(item_id)
        cur_frag = self.item_fragments.get(item_id, 0)
        if cur_frag < req_frag:
            self.message = f"ชิ้นส่วนไม่พอ! (ต้องการ {req_frag} ชิ้น)"
            self.msg_timer = 1.6
            return False
        if menu.gold < req_gold:
            self.message = f"เงินไม่พอ! (ต้องการ {req_gold} Gold)"
            self.msg_timer = 1.6
            return False
        self.item_fragments[item_id] = cur_frag - req_frag
        menu.gold -= req_gold
        self.item_levels[item_id] = lv + 1
        self._sync_owned()
        if lv == 0:
            self.message = f"สร้าง {ITEMS_DB[item_id]['name']} สำเร็จ!"
        else:
            bonus_pct = (self.item_levels[item_id] - 1) * 20
            self.message = f"อัปเกรดเป็น Lv.{self.item_levels[item_id]} (+{bonus_pct}% พลังไอเทม)!"
        self.msg_timer = 1.8
        return True

    def roll_item_gacha(self, menu):
        if getattr(menu, "diamonds", 0) < self.gacha_cost:
            self.message = "เพชรไม่พอสุ่มชิ้นส่วนไอเทม!"
            self.msg_timer = 1.8
            return None
        menu.diamonds -= self.gacha_cost

        luck = menu.get_luck_bonus() - 1.0
        w_com = max(25.0, 58.0 - luck * 45.0)
        w_rar = 28.0 + luck * 18.0
        w_epc = 11.0 + luck * 18.0
        w_leg = 3.0 + luck * 9.0

        chosen_rar = next(iter(random.choices(["COMMON", "RARE", "EPIC", "LEGENDARY"], weights=[w_com, w_rar, w_epc, w_leg])))
        pool = [iid for iid, data in ITEMS_DB.items() if data["rarity"] == chosen_rar]
        if not pool:
            pool = list(ITEMS_DB.keys())
        picked_id = random.choice(pool)
        gain_frag = random.randint(2, 5)
        self.item_fragments[picked_id] = self.item_fragments.get(picked_id, 0) + gain_frag
        self._sync_owned()

        info = ITEMS_DB[picked_id]
        res = (info, gain_frag)
        self.last_roll_result = res
        self.last_gacha_result = res
        self.message = f"ได้รับชิ้นส่วน {info['name']} +{gain_frag} ชิ้น!"
        self.msg_timer = 2.2
        return res
# ================= item_system.py (ส่วนที่ 5 / 6) =================
    def draw_item_screen(self, surface, mouse_pos, gold):
        w, h = surface.get_size()
        surface.fill((20, 23, 30))
        btns = []

        if self.msg_timer > 0:
            self.msg_timer -= 1 / 60.0

        title = font_lg.render(f"โรงหลอม & สวมใส่อุปกรณ์ ({len(ITEMS_DB)} ชิ้น | ช่องละ 8 ชิ้น)", True, GOLD_BRIGHT)
        surface.blit(title, (35, 22))
        surface.blit(font_md.render(f"Gold: {gold}", True, YELLOW), (w - 310, 28))

        back_btn = pygame.Rect(w - 140, 22, 110, 38)
        pygame.draw.rect(surface, (155, 50, 50), back_btn, border_radius=8)
        pygame.draw.rect(surface, WHITE, back_btn, 1, border_radius=8)
        surface.blit(font_sm.render("กลับล็อบบี้", True, WHITE), (back_btn.centerx - 30, back_btn.centery - 9))
        btns.append(("BACK", None, back_btn))

        slot_x, slot_y = 35, 76
        slot_w = max(125, (w - 460 - 50) // 6)
        for idx, slot_key in enumerate(ITEM_SLOTS):
            sx = slot_x + idx * (slot_w + 10)
            rect = pygame.Rect(sx, slot_y, slot_w, 54)
            is_sel = (self.selected_slot == slot_key)
            eq_id = self.equipped.get(slot_key)
            bg = (45, 55, 78) if is_sel else (28, 32, 42)
            bd = GOLD_BRIGHT if is_sel else (90, 100, 120)
            pygame.draw.rect(surface, bg, rect, border_radius=8)
            pygame.draw.rect(surface, bd, rect, 2, border_radius=8)
            surface.blit(font_sm.render(SLOT_NAMES_TH[slot_key], True, CYAN if is_sel else WHITE), (sx + 10, slot_y + 6))
            eq_txt = ITEMS_DB[eq_id]["name"][:12] if eq_id else "- ว่าง -"
            eq_col = RARITY_COLORS[ITEMS_DB[eq_id]["rarity"]] if eq_id else GRAY
            surface.blit(font_sm.render(eq_txt, True, eq_col), (sx + 10, slot_y + 28))
            btns.append(("SLOT", slot_key, rect))

        slot_items = [iid for iid, data in ITEMS_DB.items() if data["slot"] == self.selected_slot]
        if self.selected_item_id not in slot_items and slot_items:
            self.selected_item_id = slot_items[0]

        # แสดงไอเทมทั้ง 8 ชิ้นเป็น 2 คอลัมน์ x 4 แถว พอดีหน้าจอ
        list_x, list_y = 35, 146
        cols = 2
        gap_x, gap_y = 14, 12
        area_w = w - 460
        card_w = (area_w - gap_x) // cols
        card_h = max(92, (h - list_y - 58 - gap_y * 3) // 4)

        for idx, iid in enumerate(slot_items):
            data = ITEMS_DB[iid]
            c_i = idx % cols
            r_i = idx // cols
            ix = list_x + c_i * (card_w + gap_x)
            iy = list_y + r_i * (card_h + gap_y)
            rect = pygame.Rect(ix, iy, card_w, card_h)

            is_sel = (self.selected_item_id == iid)
            r_col = RARITY_COLORS[data["rarity"]]
            lv = self.item_levels.get(iid, 0)
            frags = self.item_fragments.get(iid, 0)
            req_frag, _ = self.get_upgrade_cost(iid)
            is_eq = (self.equipped.get(self.selected_slot) == iid)

            pygame.draw.rect(surface, (36, 42, 56) if is_sel else (26, 29, 38), rect, border_radius=10)
            pygame.draw.rect(surface, YELLOW if is_sel else r_col, rect, 3 if is_sel else 1, border_radius=10)

            box_s = min(56, card_h - 24)
            pygame.draw.rect(surface, r_col, (ix + 10, iy + (card_h - box_s) // 2, box_s, box_s), border_radius=8)
            pygame.draw.rect(surface, WHITE, (ix + 10, iy + (card_h - box_s) // 2, box_s, box_s), 1, border_radius=8)
            lv_str = f"Lv.{lv}" if lv > 0 else "Lv.0"
            lv_surf = font_sm.render(lv_str, True, BLACK if lv > 0 else WHITE)
            surface.blit(lv_surf, (ix + 10 + (box_s - lv_surf.get_width()) // 2, iy + (card_h - lv_surf.get_height()) // 2))

            tx = ix + 18 + box_s
            bonus_tag = f" (+{(lv - 1) * 20}%)" if lv > 1 else ""
            surface.blit(font_sm.render(f"{data['name']}{bonus_tag}", True, r_col), (tx, iy + 10))
            frag_col = GREEN if frags >= req_frag else ORANGE
            frag_info = f"[{data['rarity']}] ชิ้นส่วน: {frags}/{req_frag}" if lv < self.max_level else f"[{data['rarity']}] MAX"
            surface.blit(font_sm.render(frag_info, True, frag_col if lv < self.max_level else YELLOW), (tx, iy + 36))

            if is_eq:
                surface.blit(font_sm.render("[สวมใส่อยู่]", True, GREEN), (tx, iy + 60))

            btns.append(("PICK_ITEM", iid, rect))
# ================= item_system.py (ส่วนที่ 6 / 6) =================
        px = w - 405
        panel = pygame.Rect(px, 146, 370, h - 180)
        pygame.draw.rect(surface, (28, 32, 42), panel, border_radius=12)
        pygame.draw.rect(surface, (85, 95, 115), panel, 2, border_radius=12)

        if self.selected_item_id:
            iid = self.selected_item_id
            data = ITEMS_DB[iid]
            r_col = RARITY_COLORS[data["rarity"]]
            lv = self.item_levels.get(iid, 0)
            frags = self.item_fragments.get(iid, 0)
            is_eq = (self.equipped.get(data["slot"]) == iid)

            surface.blit(font_md.render(data["name"], True, r_col), (px + 18, panel.y + 16))
            eff_pct = 100 + max(0, lv - 1) * 20
            lv_line = f"ระดับ: Lv.{lv} / {self.max_level}  (พลัง {eff_pct}%)" if lv > 0 else f"ระดับ: Lv.0 / {self.max_level}"
            surface.blit(font_sm.render(lv_line, True, YELLOW if lv > 1 else WHITE), (px + 18, panel.y + 48))

            eff_stats = self.get_item_effective_stats(iid) if lv > 0 else data["stats"]
            sy = panel.y + 84
            surface.blit(font_sm.render("ค่าสถานะไอเทม (+20% ต่อขั้น):", True, CYAN), (px + 18, sy))
            sy += 26
            for sk, sv in eff_stats.items():
                label = STAT_LABELS_TH.get(sk, sk)
                val_str = f"+{sv * 100:.1f}%" if sk.endswith("_pct") or sk in ("crit_rate", "crit_dmg", "lifesteal", "cdr") else f"+{sv:.1f}"
                surface.blit(font_sm.render(f"• {label}: {val_str}", True, GREEN), (px + 24, sy))
                sy += 24

            if 0 < lv < self.max_level:
                next_pct = 100 + lv * 20
                surface.blit(font_sm.render(f"ขั้นถัดไป Lv.{lv + 1}: พลังรวม {next_pct}% (+20%)", True, GOLD_BRIGHT), (px + 18, sy + 6))

            if lv > 0:
                eq_btn = pygame.Rect(px + 20, panel.bottom - 115, 330, 42)
                pygame.draw.rect(surface, (165, 95, 35) if is_eq else (45, 145, 85), eq_btn, border_radius=8)
                pygame.draw.rect(surface, WHITE, eq_btn, 1, border_radius=8)
                eq_lbl = "ถอดอุปกรณ์" if is_eq else "สวมใส่อุปกรณ์"
                eq_surf = font_md.render(eq_lbl, True, WHITE)
                surface.blit(eq_surf, (eq_btn.centerx - eq_surf.get_width() // 2, eq_btn.centery - eq_surf.get_height() // 2))
                btns.append(("EQUIP_ITEM", iid, eq_btn))

            if lv < self.max_level:
                req_frag, req_gold = self.get_upgrade_cost(iid)
                can_do = (frags >= req_frag and gold >= req_gold)
                up_btn = pygame.Rect(px + 20, panel.bottom - 62, 330, 44)
                pygame.draw.rect(surface, (55, 115, 200) if can_do else (65, 70, 80), up_btn, border_radius=8)
                pygame.draw.rect(surface, WHITE, up_btn, 1, border_radius=8)
                if lv == 0:
                    lbl = f"สร้าง ({frags}/{req_frag} ชิ้น + {req_gold}G)"
                else:
                    lbl = f"อัปเกรด ({frags}/{req_frag} ชิ้น + {req_gold}G)"
                up_surf = font_sm.render(lbl, True, WHITE if can_do else GRAY)
                surface.blit(up_surf, (up_btn.centerx - up_surf.get_width() // 2, up_btn.centery - up_surf.get_height() // 2))
                btns.append(("CRAFT_ITEM" if lv == 0 else "UPGRADE_ITEM", iid, up_btn))

        if self.msg_timer > 0 and self.message:
            msg_surf = font_md.render(self.message, True, GOLD_BRIGHT)
            surface.blit(msg_surf, (w // 2 - msg_surf.get_width() // 2, h - 38))

        return btns
