# ================= main.py (ส่วนที่ 1 / 25) =================
import pygame
import math
import random
import inspect
import json
import os
from settings import *

SCALE = globals().get("SCALE", 40)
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

from player import Player
from menu import GameMenu
from upgrade_tree_system import UpgradeTreeSystem
from shinobi import Shinobi
from shadow import Shadow
from brawler import Brawler
from hydro import Hydro
from archer import Archer
from sniper import Sniper
from pyro import Pyro
from aqua import Aqua
from wukong import Wukong
from lancer import Lancer
from drake import Drake
from gaja import Gaja
from monk import Monk
from gatling import Gatling
from bomber import Bomber
from titan import Titan
from reaper import Reaper
from viper import Viper
from chain import Chain
from earth_guardian import EarthGuardian
from frost_mage import FrostMage
from boomerang_hunter import BoomerangHunter
from soul_linker import SoulLinker
from assassin import Assassin
from fenrir import Fenrir
from eclipse import Eclipse
from behemoth import Behemoth
from portal import Portal
from raven import Raven
from card_system import CardSystem, apply_cards_to_game, trigger_card_active, save_game_data, load_game_data, reset_game_data
from item_system import ItemSystem
from inventory_system import InventorySystem
from mobile_ui import MobileControls
from sub_skill_system import (
    SubSkillSystem, SUB_SKILLS_DB, init_player_sub_skills,
    trigger_sub_skill, update_and_draw_sub_skills
)
from stage_system import StageSystem, STAGE_CONFIGS
from gacha_roulette import GachaRouletteUI
from enemy_system import Enemy, EnemyBullet, EXTRA_ENEMY_SPECS
from minion_system import MinionSystem
from quest_system import QuestSystem
from treasure_menu_system import TreasureMenuSystem
from shop_system import ShopSystem
from sound_system import SoundSystem
from background_system import StageBackgroundManager
import balance_patch
from orb_system import (
    OrbSystem,
    OrbModalUI,
    apply_unit_orb_attack_effects,
    calculate_unit_orb_damage_reduction,
    draw_hero_orb_button,
)
from status_vfx import draw_unit_status_vfx, apply_knockup_and_knockback_physics
from pvp_network import PvPNetworkManager
# ================= main.py (ส่วนที่ 2 / 25) =================
def apply_window_settings(menu):
    if os.environ.get("ANDROID_ARGUMENT") or os.environ.get("P4A_BOOTSTRAP"):
        return pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    w, h = menu.resolutions[menu.res_index]
    flags = pygame.NOFRAME if menu.borderless else 0
    return pygame.display.set_mode((w, h), flags)


import shutil

def _get_safe_save_path():
    if os.environ.get("ANDROID_PRIVATE"):
        save_dir = os.environ["ANDROID_PRIVATE"]
    else:
        base_dir = os.getenv("APPDATA") or os.path.expanduser("~")
        save_dir = os.path.join(base_dir, "ActionSurvival_Save")
    os.makedirs(save_dir, exist_ok=True)
    safe_file = os.path.join(save_dir, "save_data.json")
    if not os.path.exists(safe_file) and os.path.exists("save_data.json"):
        try:
            shutil.copy2("save_data.json", safe_file)
        except Exception:
            pass
    return safe_file


def save_all_progress(menu, cards, items, sub_skills, stages=None, minions=None, quests=None, treasure_menu=None, shop=None, upgrade_tree=None, orbs=None):
    save_path = _get_safe_save_path()

    if upgrade_tree is not None:
        for k, v in upgrade_tree.to_dict().items():
            if hasattr(menu, k):
                setattr(menu, k, v)

    data = {
        "menu": menu.to_dict(),
        "cards": cards.to_dict() if hasattr(cards, "to_dict") else {"owned": getattr(cards, "owned", {}), "equipped": getattr(cards, "equipped", [])},
        "items": items.to_dict() if hasattr(items, "to_dict") else {
            "item_fragments": getattr(items, "item_fragments", {}),
            "item_levels": getattr(items, "item_levels", {}),
            "equipped": getattr(items, "equipped", {})
        },
                        "difficulty": balance_patch.CURRENT_DIFFICULTY,
        "tutorial_step": getattr(menu, "tutorial_step", 22),
    }

    # แยก try-except ทีละระบบ เพื่อไม่ให้ระบบหนึ่งพังแล้วระบบอื่นหายตาม
    systems = [
        ("sub_skills", sub_skills),
        ("stages", stages),
        ("minions", minions),
        ("quests", quests),
        ("treasure_menu", treasure_menu),
        ("shop", shop),
        ("upgrade_tree", upgrade_tree),
        ("orbs", orbs),
    ]
    for key_name, sys_obj in systems:
        if sys_obj is not None and hasattr(sys_obj, "to_dict"):
            try:
                data[key_name] = sys_obj.to_dict()
            except Exception as e:
                print(f"[SAVE ERROR] {key_name}.to_dict():", e)

    for path in (save_path, "save_data.json"):
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"[FILE WRITE ERROR] {path}:", e)


def load_all_progress(menu, cards, items, sub_skills, stages=None, minions=None, quests=None, treasure_menu=None, shop=None, upgrade_tree=None, orbs=None):
    save_path = _get_safe_save_path()
    target_file = None

    if os.path.exists(save_path) and os.path.exists("save_data.json"):
        target_file = save_path if os.path.getmtime(save_path) >= os.path.getmtime("save_data.json") else "save_data.json"
    elif os.path.exists(save_path):
        target_file = save_path
    elif os.path.exists("save_data.json"):
        target_file = "save_data.json"

    if not target_file or not os.path.exists(target_file):
        return

    try:
        with open(target_file, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        print("[FILE READ ERROR]:", e)
        return

    # โหลดข้อมูลพื้นฐาน (ไม่ต้องเรียก load_game_data ซ้ำ เพื่อกันไฟล์โดนเขียนทับ)
    if "menu" in data:
        menu.from_dict(data["menu"])
    if "cards" in data:
        if hasattr(cards, "from_dict"):
            cards.from_dict(data["cards"])
        else:
            cards.owned = data["cards"].get("owned", {})
            cards.equipped = data["cards"].get("equipped", [])
    if "items" in data:
        if hasattr(items, "from_dict"):
            items.from_dict(data["items"])
        else:
            items.item_fragments = data["items"].get("item_fragments", {})
            items.item_levels = data["items"].get("item_levels", {})
            items.equipped = data["items"].get("equipped", {})

    # แยกโหลดทีละระบบ
    if shop is not None and "shop" in data:
        try:
            shop.from_dict(data["shop"])
            cards.max_equip = 6 + shop.get_extra_card_slots()
            cards.equipped = list(cards.equipped)[:cards.max_equip]
        except Exception as e:
            print("[LOAD ERROR] shop:", e)

    if minions is not None and "minions" in data:
        try:
            if shop is not None:
                minions.max_equip = 10 + shop.get_extra_minion_slots()
            minions.from_dict(data["minions"])
        except Exception as e:
            print("[LOAD ERROR] minions:", e)

    if orbs is not None and "orbs" in data:
        try:
            orbs.from_dict(data["orbs"])
        except Exception as e:
            print("[LOAD ERROR] orbs:", e)

    if upgrade_tree is not None:
        try:
            if "upgrade_tree" in data and data["upgrade_tree"]:
                upgrade_tree.from_dict(data["upgrade_tree"])
            else:
                upgrade_tree.from_dict(menu.to_dict())
        except Exception as e:
            print("[LOAD ERROR] upgrade_tree:", e)

    for key_name, sys_obj in [("sub_skills", sub_skills), ("stages", stages), ("quests", quests), ("treasure_menu", treasure_menu)]:
        if sys_obj is not None and key_name in data:
            try:
                sys_obj.from_dict(data[key_name])
            except Exception as e:
                print(f"[LOAD ERROR] {key_name}:", e)

    if "difficulty" in data:
        balance_patch.set_difficulty_level(data["difficulty"])
    raw_tut = data.get("tutorial_step", 1)
    menu.tutorial_step = int(raw_tut) if isinstance(raw_tut, (int, float)) and 1 <= int(raw_tut) <= 22 else 1

menu = GameMenu()
upgrade_tree = UpgradeTreeSystem()
menu.get_dmg_bonus = upgrade_tree.get_dmg_bonus
menu.get_aspd_bonus = upgrade_tree.get_aspd_bonus
menu.get_crit_bonus = upgrade_tree.get_crit_bonus
menu.get_flat_dmg_bonus = upgrade_tree.get_flat_dmg_bonus
menu.get_tree_crit_dmg_bonus = upgrade_tree.get_crit_dmg_bonus
menu.get_tree_pen_bonus = upgrade_tree.get_pen_bonus
menu.get_tree_lifesteal_bonus = upgrade_tree.get_lifesteal_bonus
menu.get_hp_bonus = upgrade_tree.get_hp_bonus
menu.get_flat_hp_bonus = upgrade_tree.get_flat_hp_bonus
menu.get_ep_regen_bonus = upgrade_tree.get_ep_regen_bonus
menu.get_hp_regen_bonus = upgrade_tree.get_hp_regen_bonus
menu.get_tree_phys_def_bonus = upgrade_tree.get_phys_def_bonus
menu.get_tree_mag_def_bonus = upgrade_tree.get_mag_def_bonus
menu.get_tree_dmg_reduce_bonus = upgrade_tree.get_dmg_reduce_bonus
menu.get_tree_tenacity_bonus = upgrade_tree.get_tenacity_bonus
menu.get_luck_bonus = upgrade_tree.get_luck_bonus
menu.get_tree_cdr_bonus = upgrade_tree.get_cdr_bonus
menu.get_tree_speed_bonus = upgrade_tree.get_speed_bonus
menu.get_tree_max_ep_bonus = upgrade_tree.get_max_ep_bonus

cards = CardSystem()
items = ItemSystem()
inventory = InventorySystem()
sub_skills = SubSkillSystem()
stages = StageSystem()
minions = MinionSystem()
quests = QuestSystem()
treasure_menu = TreasureMenuSystem()
mobile_ui = MobileControls()
gacha_roulette = GachaRouletteUI()
shop = ShopSystem()
stage_bg = StageBackgroundManager()
orbs = OrbSystem()
orb_ui = OrbModalUI(orbs)
load_all_progress(menu, cards, items, sub_skills, stages, minions, quests, treasure_menu, shop, upgrade_tree, orbs)
shop.on_save_callback = lambda: save_all_progress(menu, cards, items, sub_skills, stages, minions, quests, treasure_menu, shop, upgrade_tree, orbs)

from menu import translate_ui_text
import settings as _settings_mod
import menu as _menu_mod
class _AutoLangFont:
    def __init__(self, base_font):
        self._base = base_font

    def _fit_width(self, orig_text, tr_w):
        if not isinstance(orig_text, str) or not orig_text.strip():
            return tr_w
        orig_w = self._base.size(orig_text)[0]
        # ล็อกไม่ให้คำแปลภาษาอังกฤษกว้างเกินข้อความไทยต้นฉบับ (ป้องกันล้นกรอบปุ่มและบล็อกทุกหน้า!)
        max_allow_w = max(orig_w, 42)
        if orig_w > 10 and tr_w > max_allow_w:
            return max_allow_w
        return tr_w

    def render(self, text, antialias, color, background=None):
        lang = getattr(menu, "language", "TH")
        tr_txt = translate_ui_text(text, lang)
        surf = self._base.render(tr_txt, antialias, color, background) if background is not None else self._base.render(tr_txt, antialias, color)
        if lang != "TH" and isinstance(text, str):
            target_w = self._fit_width(text, surf.get_width())
            if target_w < surf.get_width():
                surf = pygame.transform.smoothscale(surf, (target_w, surf.get_height()))
        return surf

    def size(self, text):
        lang = getattr(menu, "language", "TH")
        tr_txt = translate_ui_text(text, lang)
        tr_w, tr_h = self._base.size(tr_txt)
        if lang != "TH" and isinstance(text, str):
            tr_w = self._fit_width(text, tr_w)
        return (tr_w, tr_h)

    def __getattr__(self, name):
        return getattr(self._base, name)

font_lg = _AutoLangFont(font_lg)
font_md = _AutoLangFont(font_md)
font_sm = _AutoLangFont(font_sm)
import sys as _sys
for _mod in list(_sys.modules.values()):
    if _mod is not None:
        for _attr_k, _attr_v in list(vars(_mod).items()):
            if isinstance(_attr_v, pygame.font.Font) and not isinstance(_attr_v, _AutoLangFont):
                setattr(_mod, _attr_k, _AutoLangFont(_attr_v))


screen = apply_window_settings(menu)
pygame.display.set_caption("Action Survival")
clock = pygame.time.Clock()
sound_sys = SoundSystem()

# ================= main.py (ส่วนที่ 3 / 25) =================
HERO_ORB_INDEX_MAP = {
    "KAELEN": 0, "SHINOBI": 1, "SHADOW": 2, "BRAWLER": 3, "HYDRO": 4,
    "ARCHER": 5, "SNIPER": 6, "PYRO": 7, "AQUA": 8, "WUKONG": 9,
    "LANCER": 10, "DRAKE": 11, "GAJA": 12, "MONK": 13, "GATLING": 14,
    "BOMBER": 15, "TITAN": 16, "REAPER": 17, "VIPER": 18, "CHAIN": 19,
    "EARTH": 20, "FROST": 21, "BOOMERANG": 22, "LINKER": 23, "ASSASSIN": 24,
    "FENRIR": 25, "ECLIPSE": 26, "BEHEMOTH": 27, "PORTAL": 28, "RAVEN": 29,
}


def _apply_all_bonuses_to_hero(hero, menu, ist, cst, rel):

    hero_idx = HERO_ORB_INDEX_MAP.get(getattr(menu, "selected_hero", "PLAYER"), 0)
    equipped_orbs = orbs.get_equipped_orbs_for_hero(hero_idx)
    orbs.apply_orbs_to_unit_stats(hero, equipped_orbs)

    total_dmg_pct = (
        menu.get_dmg_bonus()
        + ist.get("dmg_pct", 0.0) + ist.get("phys_pct", 0.0) + ist.get("mag_pct", 0.0)
        + cst.get("dmg_pct", 0.0) + cst.get("mag_pct", 0.0)
        + rel.get("dmg_pct", 0.0)
    )
    total_aspd_pct = menu.get_aspd_bonus() + ist.get("aspd_pct", 0.0) + cst.get("aspd_pct", 0.0) + rel.get("aspd_pct", 0.0)
    flat_hp = menu.get_flat_hp_bonus() + ist.get("max_hp", 0.0) + cst.get("max_hp", 0.0)

    base_hp = getattr(hero, "max_hp", 1000.0) * 5
    hero.max_hp = (base_hp + flat_hp * 5) * (1.0 + ist.get("hp_pct", 0.0) + rel.get("hp_pct", 0.0))
    orbs.apply_orbs_to_unit_stats(hero, equipped_orbs)
    hero.hp = hero.max_hp
    aspd_div = max(0.2, 1.0 + total_aspd_pct)
    for attr in ("aa_base_interval", "aa_interval", "attack_interval", "fire_rate", "shoot_interval", "base_aa_cd"):
        if hasattr(hero, attr) and isinstance(getattr(hero, attr), (int, float)):
            setattr(hero, attr, getattr(hero, attr) / aspd_div)
    hero._base_aa_interval_card = getattr(hero, "aa_base_interval", 0.45)

    for dmg_attr in ("tree_dmg_bonus", "dmg_bonus", "damage_bonus", "bonus_dmg_pct"):
        if hasattr(hero, dmg_attr) and isinstance(getattr(hero, dmg_attr), (int, float)):
            setattr(hero, dmg_attr, total_dmg_pct)

    flat_atk = (
        menu.get_flat_dmg_bonus()
        + ist.get("phys_atk", 0.0) + ist.get("mag_atk", 0.0)
        + cst.get("phys_atk", 0.0) + cst.get("mag_atk", 0.0)
    )
    for atk_attr in ("base_dmg", "aa_dmg", "attack_damage", "phys_atk", "mag_atk", "bonus_atk"):
        if hasattr(hero, atk_attr) and isinstance(getattr(hero, atk_attr), (int, float)):
            setattr(hero, atk_attr, getattr(hero, atk_attr) + flat_atk)
# ================= main.py (ส่วนที่ 4 / 25) =================
def create_hero(menu, x, y):
    hero_classes = {
        "SHINOBI": Shinobi, "SHADOW": Shadow, "BRAWLER": Brawler, "HYDRO": Hydro,
        "ARCHER": Archer, "SNIPER": Sniper, "PYRO": Pyro, "AQUA": Aqua,
        "WUKONG": Wukong, "LANCER": Lancer, "DRAKE": Drake, "GAJA": Gaja,
        "MONK": Monk, "GATLING": Gatling,
        "BOMBER": Bomber, "TITAN": Titan, "REAPER": Reaper, "VIPER": Viper, "CHAIN": Chain,
        "EARTH": EarthGuardian, "FROST": FrostMage, "BOOMERANG": BoomerangHunter,
        "LINKER": SoulLinker, "ASSASSIN": Assassin,
        "FENRIR": Fenrir, "ECLIPSE": Eclipse, "BEHEMOTH": Behemoth,
        "PORTAL": Portal, "RAVEN": Raven
    }
    cls = hero_classes.get(menu.selected_hero, Player)
    ist = items.get_total_stats()
    cst = cards.get_equipped_stats()
    rel = treasure_menu.get_relic_bonuses()

    total_dmg_bonus = (
        menu.get_dmg_bonus()
        + ist.get("dmg_pct", 0.0) + ist.get("phys_pct", 0.0) + ist.get("mag_pct", 0.0)
        + cst.get("dmg_pct", 0.0) + cst.get("mag_pct", 0.0)
        + rel.get("dmg_pct", 0.0)
    )
    hero = cls(x, y, total_dmg_bonus, menu.get_hp_bonus())

    hero.max_ep += ist.get("max_ep", 0.0) + cst.get("max_ep", 0.0) + getattr(menu, "get_tree_max_ep_bonus", lambda: 0.0)()
    hero.ep = hero.max_ep
    flat_spd = ist.get("move_speed", 0.0) + cst.get("move_speed", 0.0) + getattr(menu, "get_tree_speed_bonus",
                                                                                 lambda: 0.0)() + rel.get("move_speed",
                                                                                                          0.0)
    pct_spd = 1.0 + ist.get("move_speed_pct", 0.0)
    if hasattr(hero, "speed"):
        is_tile_unit = (hero.speed < 60)
        spd_add = (flat_spd / SCALE) if is_tile_unit else flat_spd
        new_spd = (hero.speed + spd_add) * pct_spd
        hero.speed = min(13.5, new_spd) if is_tile_unit else min(540.0, new_spd)
        hero._true_init_speed = hero.speed

    flat_atk_all = (
        menu.get_flat_dmg_bonus()
        + ist.get("phys_atk", 0.0) + ist.get("mag_atk", 0.0)
        + cst.get("phys_atk", 0.0) + cst.get("mag_atk", 0.0)
    )
    hero.total_flat_atk = flat_atk_all
    hero.phys_atk_bonus = getattr(hero, "phys_atk_bonus", 0.0) + ist.get("phys_atk", 0.0) + cst.get("phys_atk", 0.0)
    hero.mag_atk_bonus = getattr(hero, "mag_atk_bonus", 0.0) + ist.get("mag_atk", 0.0) + cst.get("mag_atk", 0.0)

    tree_pdef = getattr(menu, "get_tree_phys_def_bonus", lambda: 0.0)()
    tree_mdef = getattr(menu, "get_tree_mag_def_bonus", lambda: 0.0)()
    rel_arm = rel.get("armor_flat", 0.0)
    hero.phys_def = getattr(hero, "phys_def", 0.0) + (ist.get("phys_def", 0.0) + cst.get("armor_flat", 0.0) + tree_pdef + rel_arm) * (1.0 + ist.get("armor_pct", 0.0))
    hero.mag_def = getattr(hero, "mag_def", 0.0) + (ist.get("mag_def", 0.0) + cst.get("armor_flat", 0.0) + tree_mdef + rel_arm) * (1.0 + ist.get("armor_pct", 0.0))

    hero.crit_rate = getattr(hero, "crit_rate", 0.0) + menu.get_crit_bonus() + ist.get("crit_rate", 0.0) + cst.get("crit_rate", 0.0) + rel.get("crit_rate", 0.0)
    hero.crit_dmg = getattr(hero, "crit_dmg", 2.0) + ist.get("crit_dmg", 0.0) + cst.get("crit_dmg", 0.0) + getattr(menu, "get_tree_crit_dmg_bonus", lambda: 0.0)() + rel.get("crit_dmg", 0.0)
    hero.lifesteal = getattr(hero, "lifesteal", 0.0) + ist.get("lifesteal", 0.0) + cst.get("lifesteal", 0.0) + getattr(menu, "get_tree_lifesteal_bonus", lambda: 0.0)() + rel.get("lifesteal", 0.0)
    hero.item_stats = ist
    hero.active_aim_key = None

    _apply_all_bonuses_to_hero(hero, menu, ist, cst, rel)
    init_player_sub_skills(hero, sub_skills)
    return hero
# ================= main.py (ส่วนที่ 5 / 25) =================
def get_skill_aim_spec(player, key_str):
    h_name = menu.selected_hero
    if h_name == "BOMBER":
        return {"Z": ("circle", 6.0, 1.15, YELLOW), "X": ("circle", 8.5, 2.8, CYAN), "C": ("self", 2.2, 0, ORANGE), "V": ("circle", 9.0, 3.4, RED)}.get(key_str, ("circle", 6.0, 2.0, WHITE))
    elif h_name == "TITAN":
        return {"Z": ("self", 3.6, 0, GOLD_BRIGHT), "X": ("circle", 4.5, 2.8, ORANGE), "C": ("self", 3.0, 0, PURPLE),
                "V": ("self", 4.0, 0, RED)}.get(key_str, ("self", 3.6, 0, WHITE))
    elif h_name == "REAPER":
        return {"Z": ("self", 2.4, 0, RED), "X": ("line", 5.0, 0, PURPLE), "C": ("cone", 4.5, 45, CYAN), "V": ("circle", 8.5, 3.0, PURPLE)}.get(key_str, ("line", 5.0, 0, WHITE))
    elif h_name == "VIPER":
        return {"Z": ("circle", 5.0, 2.1, GREEN), "X": ("line", 3.0, 0, CYAN), "C": ("line", 8.0, 0, YELLOW), "V": ("self", 4.5, 0, GOLD_BRIGHT)}.get(key_str, ("line", 5.0, 0, WHITE))
    elif h_name == "CHAIN":
        return {"Z": ("line", 6.5, 0, GOLD_BRIGHT), "X": ("self", 5.0, 0, CYAN), "C": ("self", 4.0, 0, YELLOW), "V": ("self", 4.0, 0, ORANGE)}.get(key_str, ("line", 6.5, 0, WHITE))
    elif h_name == "WUKONG":
        st = getattr(player, "s1_stacks", 0)
        x_tiles = 5.0 + min(5, st) * 1.0
        return {"Z": ("line", 4.5, 0, RED), "X": ("line", x_tiles, 0, YELLOW), "C": ("circle", 4.5, 2.2, PURPLE), "V": ("line", 24.0, 0, ORANGE)}.get(key_str, ("line", 5.0, 0, WHITE))
    elif h_name == "LANCER":
        return {"Z": ("self", 2.2, 0, YELLOW), "X": ("line", 8.0, 0, CYAN), "C": ("cone", 4.2, 45, ORANGE), "V": ("circle", 8.5, 2.6, RED)}.get(key_str, ("line", 5.0, 0, WHITE))
    elif h_name == "DRAKE":
        c_tiles = 4.0 + getattr(player, "ice_wall_stacks", 0) * 0.2
        return {"Z": ("self", 3.5, 0, ORANGE), "X": ("circle", 4.5, 2.0, CYAN), "C": ("line", c_tiles, 0, CYAN), "V": ("self", 4.2, 0, YELLOW)}.get(key_str, ("self", 3.5, 0, WHITE))
    elif h_name == "GAJA":
        is_mounted = getattr(player, "elephant_form", getattr(player, "mounted", False))
        if is_mounted:
            return {"Z": ("line", 15.5, 0, YELLOW), "X": ("self", 3.2, 0, ORANGE), "C": ("cone", 4.5, 65, PURPLE), "V": ("circle", 9.0, 3.0, CYAN)}.get(key_str, ("line", 6.0, 0, WHITE))
        return {"Z": ("self", 2.6, 0, YELLOW), "X": ("line", 6.5, 0, ORANGE), "C": ("line", 7.5, 0, PURPLE), "V": ("self", 3.0, 0, CYAN)}.get(key_str, ("line", 5.0, 0, WHITE))
    elif h_name == "MONK":
        return {"Z": ("circle", 10.0, 2.2, ORANGE), "X": ("line", 8.5, 0, CYAN), "C": ("self", 5.0, 0, YELLOW), "V": ("cone", 6.0, 75, PURPLE)}.get(key_str, ("line", 5.0, 0, WHITE))
    elif h_name == "GATLING":
        return {"Z": ("self", 2.2, 0, CYAN), "X": ("self", 2.2, 0, RED), "C": ("cone", 8.0, 70, ORANGE), "V": ("self", 2.5, 0, YELLOW)}.get(key_str, ("line", 5.0, 0, WHITE))
    elif h_name == "SHINOBI":
        return {"Z": ("line", 7.0, 0, CYAN), "X": ("line", 7.0, 0, ORANGE), "C": ("line", 7.0, 0, PURPLE), "V": ("circle", 7.0, 2.5, YELLOW)}.get(key_str, ("line", 7.0, 0, WHITE))
    elif h_name == "SHADOW":
        return {"Z": ("line", 6.0, 0, CYAN), "X": ("line", 5.0, 0, ORANGE), "C": ("cone", 5.5, 60, PURPLE), "V": ("circle", 8.0, 2.8, YELLOW)}.get(key_str, ("line", 6.0, 0, WHITE))
    elif h_name == "BRAWLER":
        return {"Z": ("cone", 3.0, 75, PURPLE), "X": ("line", 8.0, 0, CYAN), "C": ("circle", 5.0, 2.0, BLUE), "V": ("line", 8.0, 0, YELLOW)}.get(key_str, ("line", 5.0, 0, WHITE))
    elif h_name == "HYDRO":
        return {"Z": ("self", 4.0, 0, CYAN), "X": ("self", 2.2, 0, BLUE), "C": ("self", 4.0, 0, GREEN), "V": ("self", 2.5, 0, YELLOW)}.get(key_str, ("self", 3.5, 0, WHITE))
    elif h_name == "ARCHER":
        st = getattr(player, "stacks", 0)
        z_rad = 6.0 if st <= 74 else (7.0 if st <= 150 else (8.0 if st <= 350 else (10.0 if st <= 500 else (12.0 if st <= 750 else 15.0))))
        c_rad = 2.0 if st <= 80 else (2.5 if st <= 150 else (3.0 if st <= 280 else (3.5 if st <= 400 else (4.0 if st <= 650 else 5.0))))
        return {"Z": ("self", z_rad, 0, ORANGE), "X": ("line", 15.0, 0, CYAN), "C": ("circle", 6.0, c_rad, BLUE), "V": ("self", 9.0, 0, YELLOW)}.get(key_str, ("line", 8.0, 0, WHITE))
    elif h_name == "SNIPER":
        s2_tiles = getattr(player, "s2_current_range", 5.0) if getattr(player, "s2_charging", False) else 5.0
        return {"Z": ("self", 1.8, 0, RED), "X": ("line", s2_tiles, 0, WHITE), "C": ("line", 4.0, 0, GREEN), "V": ("circle", 10.0, 2.6, ORANGE)}.get(key_str, ("line", 10.0, 0, WHITE))
    elif h_name == "PYRO":
        return {"Z": ("self", 3.0, 0, ORANGE), "X": ("cone", 5.0, 50, RED), "C": ("circle", 6.0, 2.4, PURPLE), "V": ("circle", 8.0, 3.0, YELLOW)}.get(key_str, ("circle", 6.0, 2.4, WHITE))
    elif h_name == "AQUA":
        return {"Z": ("line", 20.0, 0, CYAN), "X": ("line", 3.0, 0, GREEN), "C": ("line", 10.0, 0, BLUE), "V": ("self", 2.5, 0, YELLOW)}.get(key_str, ("line", 6.0, 0, WHITE))
    elif h_name == "EARTH":
        return {"Z": ("cone", 3.0, 45, ORANGE), "X": ("cone", 4.0, 180, ORANGE), "C": ("line", 10.0, 2.0, YELLOW), "V": ("circle", 8.0, 3.5, ORANGE)}.get(key_str, ("cone", 3.0, 45, WHITE))
    elif h_name == "FROST":
        return {"Z": ("circle", 8.0, 2.5, CYAN), "X": ("self", 3.5, 0, CYAN), "C": ("circle", 8.0, 5.5, BLUE), "V": ("self", 15.0, 0, CYAN)}.get(key_str, ("circle", 8.0, 2.5, WHITE))
    elif h_name == "BOOMERANG":
        return {"Z": ("self", 2.0, 0, YELLOW), "X": ("self", 7.0, 0, ORANGE), "C": ("line", 4.0, 0, CYAN), "V": ("line", 20.0, 1.5, RED)}.get(key_str, ("line", 7.0, 0, WHITE))
    elif h_name == "LINKER":
        return {"Z": ("circle", 8.0, 1.5, PURPLE), "X": ("circle", 8.0, 1.5, GREEN), "C": ("circle", 8.0, 1.5, YELLOW), "V": ("self", 8.0, 0, RED)}.get(key_str, ("circle", 8.0, 1.5, WHITE))
    elif h_name == "ASSASSIN":
        return {"Z": ("self", 2.0, 0, PURPLE), "X": ("line", 4.0, 0, CYAN), "C": ("self", 2.0, 0, GREEN), "V": ("line", 8.0, 2.0, RED)}.get(key_str, ("line", 4.0, 0, WHITE))
    elif h_name == "FENRIR":
        return {"Z": ("line", 6.0, 0, CYAN), "X": ("line", 6.5, 0, YELLOW), "C": ("line", 3.5, 0, ORANGE), "V": ("self", 6.0, 0, GOLD_BRIGHT)}.get(key_str, ("line", 6.0, 0, WHITE))
    elif h_name == "ECLIPSE":
        is_sun = (getattr(player, "mode", "SUN") == "SUN")
        return {
            "Z": ("self", 2.5, 0, GOLD_BRIGHT),
            "X": ("line", 4.5 if is_sun else 7.0, 0, ORANGE if is_sun else CYAN),
            "C": ("self", 3.5, 0, ORANGE) if is_sun else ("line", 8.5, 0, PURPLE),
            "V": ("circle", 8.0, 4.5, GOLD_BRIGHT)
        }.get(key_str, ("line", 5.0, 0, WHITE))
    elif h_name == "BEHEMOTH":
        return {"Z": ("line", 7.5, 0, GOLD_BRIGHT), "X": ("line", 4.5, 0, ORANGE), "C": ("cone", 3.5, 45, GREEN), "V": ("line", 5.0, 0, RED)}.get(key_str, ("line", 5.0, 0, WHITE))
    elif h_name == "PORTAL":
        return {"Z": ("circle", 8.5, 1.5, CYAN), "X": ("line", 9.5, 0, ORANGE), "C": ("self", 8.5, 0, PURPLE), "V": ("line", 10.0, 0, GOLD_BRIGHT)}.get(key_str, ("circle", 8.5, 1.5, WHITE))
    elif h_name == "RAVEN":
        return {"Z": ("line", 4.5, 0, PURPLE), "X": ("self", 7.5, 0, PURPLE), "C": ("self", 8.0, 0, GOLD_BRIGHT), "V": ("self", 6.0, 0, GOLD_BRIGHT)}.get(key_str, ("line", 5.0, 0, WHITE))
    return {"Z": ("self", 3.0, 0, GREEN), "X": ("cone", 4.0, 180, ORANGE), "C": ("line", 5.0, 0, PURPLE),"V": ("circle", 12.0, 3.0, YELLOW)}.get(key_str, ("line", 5.0, 0, WHITE))

def get_smart_aim_pos(player, enemies, raw_pos, key_str):
    mode, rng_tiles, _, _ = get_skill_aim_spec(player, key_str)
    max_px = rng_tiles * SCALE

    rx, ry = raw_pos
    if math.hypot(rx - player.x, ry - player.y) > 45:
        dx, dy = rx - player.x, ry - player.y
        d = math.hypot(dx, dy)
        if d > max_px and max_px > 0:
            return (player.x + (dx / d) * max_px, player.y + (dy / d) * max_px)
        return raw_pos

    nearest = None
    best_dist = max(max_px * 1.25, 450.0)
    for e in enemies:
        d = math.hypot(e.x - player.x, e.y - player.y)
        if d <= best_dist:
            best_dist = d
            nearest = e
    if nearest:
        return (nearest.x, nearest.y)
    lx, ly = getattr(player, "last_move_dir", (1.0, 0.0))
    if lx == 0 and ly == 0:
        lx = 1.0
    return (player.x + lx * max(120.0, max_px * 0.7), player.y + ly * max(120.0, max_px * 0.7))
# ================= main.py (ส่วนที่ 6 / 25) =================
def draw_universal_aim_guide(surface, player, key_str, target_pos, enemies):
    mode, rng_tiles, param, col = get_skill_aim_spec(player, key_str)
    px, py = int(player.x), int(player.y)
    max_r = max(30, int(rng_tiles * SCALE))

    tx, ty = target_pos
    dx, dy = tx - player.x, ty - player.y
    dist = math.hypot(dx, dy)
    if dist < 1:
        lx, ly = getattr(player, "last_move_dir", (1.0, 0.0))
        if lx == 0 and ly == 0:
            lx = 1.0
        dx, dy, dist = lx * 100.0, ly * 100.0, 100.0
    ang = math.atan2(dy, dx)
    ux, uy = math.cos(ang), math.sin(ang)

    guide_surf = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
    r_c, g_c, b_c = col[:3]
    fill_col = (r_c, g_c, b_c, 42)
    inner_fill = (r_c, g_c, b_c, 78)
    line_col = (r_c, g_c, b_c, 220)
    white_glow = (255, 255, 255, 210)

    if mode == "self":
        pygame.draw.circle(guide_surf, fill_col, (px, py), max_r)
        pygame.draw.circle(guide_surf, line_col, (px, py), max_r, 3)
        pygame.draw.circle(guide_surf, white_glow, (px, py), max(12, max_r - 6), 1)

    elif mode == "line":
        end_x = px + ux * max_r
        end_y = py + uy * max_r
        cls_p = type(player).__name__
        if cls_p == "Viper" and key_str == "C":
            half_w = 1.5 * SCALE
        elif cls_p == "Aqua" and key_str == "Z":
            half_w = 2.5 * SCALE
        else:
            half_w = 22.0
        perp_x, perp_y = -uy * half_w, ux * half_w

        poly = [
            (px + perp_x, py + perp_y),
            (end_x + perp_x, end_y + perp_y),
            (end_x - perp_x, end_y - perp_y),
            (px - perp_x, py - perp_y),
        ]
        pygame.draw.polygon(guide_surf, fill_col, poly)
        pygame.draw.polygon(guide_surf, line_col, poly, 3)
        pygame.draw.line(guide_surf, white_glow, (px, py), (int(end_x), int(end_y)), 2)

        tip = (end_x + ux * 10.0, end_y + uy * 10.0)
        left_wing = (end_x - ux * 8.0 + perp_x * 1.15, end_y - uy * 8.0 + perp_y * 1.15)
        right_wing = (end_x - ux * 8.0 - perp_x * 1.15, end_y - uy * 8.0 - perp_y * 1.15)
        pygame.draw.polygon(guide_surf, line_col, [tip, left_wing, right_wing])
        pygame.draw.polygon(guide_surf, white_glow, [tip, left_wing, right_wing], 2)

    elif mode == "cone":
        half_rad = math.radians(param / 2.0)
        pts = [(px, py)]
        steps = 24
        for i in range(steps + 1):
            a = ang - half_rad + (2 * half_rad * i / steps)
            pts.append((int(px + math.cos(a) * max_r), int(py + math.sin(a) * max_r)))
        pygame.draw.polygon(guide_surf, fill_col, pts)
        pygame.draw.polygon(guide_surf, line_col, pts, 3)
        pygame.draw.line(guide_surf, white_glow, (px, py), (int(px + ux * max_r), int(py + uy * max_r)), 2)

    elif mode == "circle":
        pygame.draw.circle(guide_surf, (r_c, g_c, b_c, 18), (px, py), max_r)
        pygame.draw.circle(guide_surf, (r_c, g_c, b_c, 135), (px, py), max_r, 2)

        clamped_d = min(dist, float(max_r))
        cx = int(px + ux * clamped_d)
        cy = int(py + uy * clamped_d)
        aoe_r = max(24, int(param * SCALE))

        pygame.draw.line(guide_surf, (255, 255, 255, 110), (px, py), (cx, cy), 2)
        pygame.draw.circle(guide_surf, inner_fill, (cx, cy), aoe_r)
        pygame.draw.circle(guide_surf, line_col, (cx, cy), aoe_r, 3)
        pygame.draw.circle(guide_surf, white_glow, (cx, cy), max(8, aoe_r - 5), 1)
        pygame.draw.line(guide_surf, white_glow, (cx - 10, cy), (cx + 10, cy), 2)
        pygame.draw.line(guide_surf, white_glow, (cx, cy - 10), (cx, cy + 10), 2)

    surface.blit(guide_surf, (0, 0))


def _emit_missing_aa_texts(enemies, before_hp, damage_texts, dt_len_before):
    if not menu.show_damage_text or len(damage_texts) > dt_len_before:
        return
    for e in enemies:
        dealt = before_hp.get(id(e), e.hp) - e.hp
        if dealt > 0.5:
            damage_texts.append(DamageText(e.x, e.y - e.radius - 10, dealt, color=WHITE))


def force_basic_attack(player, enemies, damage_texts, target_pos):
    if getattr(player, "freeze_timer", 0) > 0:
        return
    sound_sys.play_sfx("AA")
    player.last_mouse_pos = target_pos
    player._mobile_aa_timer = 0.65
    player._is_basic_attack = True
    player._cached_damage_texts = damage_texts
    if hasattr(player, "auto_attack"):
        player.auto_attack = True

    before_hp = {id(e): e.hp for e in enemies}
    dt_len_before = len(damage_texts)

    for m_name in ("try_basic_attack", "basic_attack", "normal_attack", "attack"):
        fn = getattr(player, m_name, None)
        if not callable(fn):
            continue
        params = list(inspect.signature(fn).parameters.keys())
        try:
            if len(params) >= 3:
                fn(target_pos, enemies, damage_texts)
            elif len(params) == 2:
                if params == ["enemies", "damage_texts"]:
                    fn(enemies, damage_texts)
                elif params == ["damage_texts", "enemies"]:
                    fn(damage_texts, enemies)
                else:
                    fn(target_pos, enemies)
            elif len(params) == 1:
                if params == ["damage_texts"]:
                    fn(damage_texts)
                elif params == ["enemies"]:
                    fn(enemies)
                else:
                    fn(target_pos)
            else:
                fn()
            _emit_missing_aa_texts(enemies, before_hp, damage_texts, dt_len_before)
            return
        except Exception:
            for args in (
                (target_pos, enemies, damage_texts),
                (enemies, damage_texts),
                (damage_texts, enemies),
                (damage_texts,),
                (target_pos,),
            ):
                try:
                    fn(*args)
                    _emit_missing_aa_texts(enemies, before_hp, damage_texts, dt_len_before)
                    return
                except Exception:
                    continue
# ================= main.py (ส่วนที่ 7 / 25) =================
def _invoke_skill_fn(fn, target_pos, enemies, damage_texts):
    if not callable(fn):
        return
    sig = inspect.signature(fn)
    params = list(sig.parameters.keys())
    has_var_kw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in sig.parameters.values())

    if has_var_kw or len(params) >= 3:
        fn(target_pos, enemies, damage_texts)
    elif len(params) == 0:
        fn()
    elif params == ["enemies"]:
        fn(enemies)
    elif params in (["target_pos"], ["mouse_pos"]):
        fn(target_pos)
    elif len(params) == 2:
        if "target_pos" in params or "mouse_pos" in params:
            fn(target_pos, enemies)
        else:
            fn(enemies, damage_texts)
    else:
        fn(target_pos)


def trigger_hero_skill(key_str, player, enemies, damage_texts, target_pos):
    if getattr(player, "freeze_timer", 0) > 0:
        return

    if key_str == "AA":
        force_basic_attack(player, enemies, damage_texts, target_pos)
        return

    if getattr(player, "silence_timer", 0) > 0:
        return

    sound_sys.play_sfx(f"SKILL_{key_str}")
    player._is_basic_attack = False
    player.last_mouse_pos = target_pos
    player._cached_enemies = enemies
    cls_name = type(player).__name__

    if cls_name in ("Bomber", "Titan", "Reaper", "Viper", "Chain",
                    "EarthGuardian", "FrostMage", "BoomerangHunter", "SoulLinker", "Assassin",
                    "Fenrir", "Eclipse", "Behemoth", "Portal", "Raven"):
        method_map = {
            "Z": "cast_skill_1",
            "X": "cast_skill_2",
            "C": "cast_skill_3",
            "V": "cast_skill_4",
        }
        fn = getattr(player, method_map.get(key_str, ""), None)
        _invoke_skill_fn(fn, target_pos, enemies, damage_texts)
        return

    if key_str == "Z":
        if cls_name == "Wukong":
            player.aiming_skill = "S1"
            player.execute_aimed_skill(target_pos, enemies, damage_texts)
            return
        if cls_name == "Shinobi":
            player.s1_aiming = True
            player.release_skill_1(target_pos)
            return
        if cls_name == "Shadow":
            player.s1_aiming = True
            player.release_skill_1(target_pos, enemies, damage_texts)
            return
        if cls_name == "Aqua":
            player.aiming_skill = "S1"
            player.execute_aimed_skill(target_pos)
            return
        if cls_name == "Monk" or (cls_name == "Gaja" and getattr(player, "elephant_form", False)):
            player.aiming_skill = "S1"
            player.execute_aimed_skill(target_pos)
            return

        fn = getattr(player, "cast_skill_1", None)
        if callable(fn):
            params = list(inspect.signature(fn).parameters.keys())
            if len(params) == 0:
                fn()
                if getattr(player, "s1_charging", False):
                    player.s1_charge_time = max(getattr(player, "s1_charge_time", 0.0), 0.55)
                    fn()
            else:
                _invoke_skill_fn(fn, target_pos, enemies, damage_texts)
        return

    if key_str == "X":
        if cls_name == "Wukong":
            player.aiming_skill = "S2"
            player.execute_aimed_skill(target_pos, enemies, damage_texts)
            return
        if cls_name == "Shadow":
            player.s2_aiming = True
            player.release_skill_2(target_pos, enemies, damage_texts)
            return
        if cls_name == "Sniper":
            if not getattr(player, "s2_charging", False):
                player.start_aim_skill_2()
            player.release_skill_2(target_pos)
            return
        if cls_name == "Pyro":
            player.aiming_skill = "S2"
            player.execute_aimed_skill(target_pos)
            return
        if hasattr(player, "start_aim_skill_2") and hasattr(player, "release_skill_2"):
            player.start_aim_skill_2()
            player.release_skill_2(target_pos)
            return
        if hasattr(player, "execute_aimed_skill") and (
            cls_name in ("Lancer", "Aqua", "Monk")
            or (cls_name == "Gaja" and not getattr(player, "elephant_form", False))
        ):
            player.aiming_skill = "S2"
            player.execute_aimed_skill(target_pos)
            return

        _invoke_skill_fn(getattr(player, "cast_skill_2", None), target_pos, enemies, damage_texts)
        return

    if key_str == "C":
        if cls_name == "Wukong":
            player.aiming_skill = "S3"
            player.execute_aimed_skill(target_pos, enemies, damage_texts)
            return
        if cls_name == "Sniper":
            player.s3_aiming = True
            player.release_skill_3(target_pos, enemies)
            return
        if cls_name == "Pyro":
            player.aiming_skill = "S3"
            player.execute_aimed_skill(target_pos)
            return
        if hasattr(player, "start_aim_skill_3") and hasattr(player, "release_skill_3"):
            player.start_aim_skill_3()
            player.release_skill_3(target_pos)
            return
        if hasattr(player, "execute_aimed_skill") and cls_name in ("Lancer", "Aqua", "Gaja", "Gatling"):
            player.aiming_skill = "S3"
            player.execute_aimed_skill(target_pos)
            return

        _invoke_skill_fn(getattr(player, "cast_skill_3", None), target_pos, enemies, damage_texts)
        return

    if key_str == "V":
        if cls_name == "Pyro":
            player.aiming_skill = "S4"
            player.execute_aimed_skill(target_pos)
            return
        if cls_name in ("Player", "Wukong", "Shinobi", "Shadow", "Sniper", "Monk") and hasattr(player, "execute_skill_4"):
            player.s4_aiming = True
            player.execute_skill_4(target_pos, enemies, damage_texts)
            return
        if cls_name == "Gaja" and getattr(player, "elephant_form", False) and hasattr(player, "execute_skill_4"):
            player.s4_aiming = True
            player.execute_skill_4(target_pos, enemies, damage_texts)
            return

        _invoke_skill_fn(getattr(player, "cast_skill_4", None), target_pos, enemies, damage_texts)
        return
# ================= main.py (ส่วนที่ 8 / 25) =================
class DamageText:
    def __init__(self, x, y, amount, color=WHITE, is_crit=False):
        self.x = float(x) + random.uniform(-12, 12)
        self.y = float(y) - 10
        self.amount = amount
        self.color = YELLOW if is_crit else color
        self.is_crit = is_crit
        self.timer = 0.75
        self.vy = -55.0 if is_crit else -40.0

    def update(self, dt):
        self.y += self.vy * dt
        self.vy *= 0.94
        self.timer -= dt

    def draw(self, surface):
        if self.timer <= 0:
            return
        txt_str = f"{int(max(1, round(self.amount)))}!" if self.is_crit else f"{int(max(1, round(self.amount)))}"
        font_use = font_md if self.is_crit else font_sm
        surf = font_use.render(txt_str, True, self.color)
        surface.blit(surf, (int(self.x - surf.get_width() // 2), int(self.y)))


def _build_mobile_skills(player):
    is_archer = (type(player).__name__ == "Archer")
    is_portal = (type(player).__name__ == "Portal")
    return [
        ("Z", "S1", getattr(player, "s1_cd", 0.0), 25 if is_archer else getattr(player, "s1_ep", 20), CYAN),
        ("X", "S2", getattr(player, "s2_cd", 0.0), 5 if is_archer else (25 if is_portal else getattr(player, "s2_ep", 30)), ORANGE),
        ("C", "S3", getattr(player, "s3_cd", 0.0), 35 if is_archer else getattr(player, "s3_ep", 40), PURPLE),
        ("V", "ULT", getattr(player, "s4_cd", 0.0), 50 if is_archer else getattr(player, "s4_ep", 60), YELLOW),
    ]
# ================= main.py (ส่วนที่ 9 / 25) =================
def draw_campaign_tutorial_hud(surface, step, walk_d, atk_h, s1_ok, s2_ok, s3_ok):
    w, h = surface.get_size()
    if step == 2:
        title_str, desc_str, col = "ขั้นที่ 2/21 : ทดลองเดิน (Walk)", "ลากจอยสติ๊กซ้ายล่าง หรือกด W A S D เพื่อเคลื่อนที่", CYAN
        prog_str = f"{int(min(120, walk_d))} / 120"
    elif step == 3:
        title_str, desc_str, col = "ขั้นที่ 3/21 : โจมตีปกติ (Basic ATK)", "กดปุ่ม ATK (ขวาล่าง) หรือกด Spacebar ตีหุ่นซ้อม", GREEN
        prog_str = f"{min(2, atk_h)} / 2"
    elif step == 4:
        title_str, desc_str, col = "ขั้นที่ 4/21 : ใช้สกิล 1 / 2 / 3", f"กดสกิลให้ครบ: [Z: {'✓' if s1_ok else '✗'}]  [X: {'✓' if s2_ok else '✗'}]  [C: {'✓' if s3_ok else '✗'}]", ORANGE
        prog_str = f"{int(s1_ok) + int(s2_ok) + int(s3_ok)} / 3"
    else:
        st_num = {5: 1, 9: 2, 13: 3, 17: 4, 21: 5}.get(step, 1)
        title_str = f"ขั้นที่ {step}/21 : พิชิตด่านที่ {st_num}"
        desc_str = "กำจัดศัตรูให้ครบ 10 Wave เพื่อปลดล็อกระบบถัดไป!"
        col = GOLD_BRIGHT
        prog_str = f"Stage {st_num}"

    box_w, box_h = min(560, w - 340), 76
    bx, by = w // 2 - box_w // 2, 82
    box = pygame.Rect(bx, by, box_w, box_h)
    panel = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
    panel.fill((18, 22, 32, 225))
    surface.blit(panel, (bx, by))
    pygame.draw.rect(surface, col, box, 2, border_radius=10)

    surface.blit(font_md.render(title_str, True, col), (bx + 16, by + 10))
    surface.blit(font_sm.render(desc_str, True, WHITE), (bx + 16, by + 42))
    p_surf = font_md.render(prog_str, True, GOLD_BRIGHT)
    surface.blit(p_surf, (box.right - p_surf.get_width() - 16, by + 10))

    skip_btn = pygame.Rect(box.right - 98, by + 40, 84, 26)
    pygame.draw.rect(surface, (145, 50, 50), skip_btn, border_radius=6)
    pygame.draw.rect(surface, WHITE, skip_btn, 1, border_radius=6)
    sk_t = font_sm.render("ข้ามทั้งหมด", True, WHITE)
    surface.blit(sk_t, (skip_btn.centerx - sk_t.get_width() // 2, skip_btn.centery - sk_t.get_height() // 2))
    return skip_btn

def _get_card_f_button_info(player, w, h):
    """คืนค่า (rect, label, cd_rem, act_rem, color) หากสวมใส่การ์ดที่มีสกิลกดใช้ [F]"""
    c_cache = getattr(player, "_card_stats_cache", {})
    if c_cache.get("lg_heaven_shield", 0.0) > 0:
        label, cd, act, col = "SHIELD", getattr(player, "lg3_active_cd", 0.0), getattr(player, "lg3_active_timer", 0.0), YELLOW
    elif c_cache.get("lg_time_emperor", 0.0) > 0:
        label, cd, act, col = "RESET", getattr(player, "lg5_active_cd", 0.0), 0.0, CYAN
    elif c_cache.get("ep_light_priest", 0.0) > 0:
        label, cd, act, col = "HEAL", getattr(player, "ep9_active_cd", 0.0), 0.0, GREEN
    else:
        return None

    # ตำแหน่งเหนือปุ่มสกิล 4 (V) มุมขวาล่าง (เว้นระยะไม่ให้ซ้อนทับ)
    btn_r = 25
    cx = w - 48
    cy = h - 310
    rect = pygame.Rect(cx - btn_r, cy - btn_r, btn_r * 2, btn_r * 2)
    return rect, label, cd, act, col


def draw_game_ui(surface, player, wave, gold, stage_num=1):
    w, h = surface.get_size()
    pygame.draw.rect(surface, (25, 28, 36), (15, 15, 260, 72), border_radius=10)
    pygame.draw.rect(surface, (70, 80, 100), (15, 15, 260, 72), 2, border_radius=10)

    cur_sh = max(0.0, getattr(player, "shield", 0.0))
    total_bar_max = max(1.0, player.max_hp + cur_sh)
    hp_w = int(240 * (player.hp / total_bar_max))
    sh_w = int(240 * (cur_sh / total_bar_max))

    pygame.draw.rect(surface, (60, 25, 25), (25, 26, 240, 18), border_radius=4)
    if hp_w > 0:
        pygame.draw.rect(surface, GREEN, (25, 26, hp_w, 18), border_radius=4)
    if sh_w > 0:
        pygame.draw.rect(surface, WHITE, (25 + hp_w, 26, sh_w, 18), border_radius=4)

    hp_str = f"HP: {int(player.hp)}/{int(player.max_hp)}" + (f" (+{int(cur_sh)})" if cur_sh > 0 else "")
    surface.blit(font_sm.render(hp_str, True, BLACK if sh_w > 110 else WHITE), (32, 26))
    ep_r = max(0.0, min(1.0, player.ep / max(1.0, player.max_ep)))
    pygame.draw.rect(surface, (25, 35, 65), (25, 52, 240, 16), border_radius=4)
    pygame.draw.rect(surface, CYAN, (25, 52, int(240 * ep_r), 16), border_radius=4)
    surface.blit(font_sm.render(f"EP: {int(player.ep)}/{int(player.max_ep)}", True, WHITE), (32, 51))

    d_short = balance_patch.get_difficulty_info()["short"]
    hdr_surf = font_md.render(f"STAGE {stage_num} ({d_short})  |  WAVE {wave} / 10  |  Gold: {gold}", True, YELLOW)
    surface.blit(hdr_surf, (w // 2 - hdr_surf.get_width() // 2, 48))

    spd_val = getattr(shop, "game_speed", 1)
    spd_btn = pygame.Rect(w - 280, 15, 75, 36)
    pygame.draw.rect(surface, (195, 135, 35) if spd_val > 1 else (45, 55, 75), spd_btn, border_radius=8)
    pygame.draw.rect(surface, GOLD_BRIGHT if spd_val == 3 else WHITE, spd_btn, 1, border_radius=8)
    surface.blit(font_sm.render(f"x{spd_val} >>", True, WHITE), (spd_btn.centerx - 22, spd_btn.centery - 8))

    set_btn = pygame.Rect(w - 195, 15, 85, 36)
    sur_btn = pygame.Rect(w - 100, 15, 85, 36)
    pygame.draw.rect(surface, (50, 60, 80), set_btn, border_radius=8)
    pygame.draw.rect(surface, WHITE, set_btn, 1, border_radius=8)
    surface.blit(font_sm.render("ตั้งค่า", True, WHITE), (set_btn.centerx - 18, set_btn.centery - 8))

    pygame.draw.rect(surface, (160, 45, 45), sur_btn, border_radius=8)
    pygame.draw.rect(surface, WHITE, sur_btn, 1, border_radius=8)
    surface.blit(font_sm.render("ยอมแพ้", True, WHITE), (sur_btn.centerx - 22, sur_btn.centery - 8))

    skills_list = _build_mobile_skills(player)
    mobile_ui.draw(surface, player, skills_list, menu.selected_hero)

    # --- วาดปุ่มกดใช้สกิลการ์ด [F] เหนือปุ่มสกิล 4 (V) ---
    f_info = _get_card_f_button_info(player, w, h)
    if f_info:
        f_rect, f_lbl, f_cd, f_act, f_col = f_info
        cx, cy = f_rect.center
        rad = f_rect.width // 2
        is_ready = (f_cd <= 0 and f_act <= 0)

        bg_col = (65, 55, 25) if f_act > 0 else ((35, 48, 62) if is_ready else (25, 28, 35))
        bd_col = GOLD_BRIGHT if f_act > 0 else (f_col if is_ready else GRAY)

        pygame.draw.circle(surface, bg_col, (cx, cy), rad)
        pygame.draw.circle(surface, bd_col, (cx, cy), rad, 3 if is_ready or f_act > 0 else 2)

        badge = pygame.Rect(f_rect.left - 2, f_rect.top - 2, 18, 18)
        pygame.draw.rect(surface, (20, 24, 32), badge, border_radius=4)
        pygame.draw.rect(surface, bd_col, badge, 1, border_radius=4)
        f_k = font_sm.render("F", True, WHITE)
        surface.blit(f_k, (badge.centerx - f_k.get_width() // 2, badge.centery - f_k.get_height() // 2))

        if f_act > 0:
            mid_txt = font_sm.render(f"{f_act:.1f}s", True, GOLD_BRIGHT)
        elif f_cd > 0:
            mid_txt = font_sm.render(f"{int(math.ceil(f_cd))}s", True, RED)
        else:
            mid_txt = font_sm.render(f_lbl, True, f_col)
        surface.blit(mid_txt, (cx - mid_txt.get_width() // 2, cy - mid_txt.get_height() // 2))

    return set_btn, sur_btn, spd_btn
# ================= main.py (ส่วนที่ 10 / 25) =================
def _trigger_roulette_gacha(menu, target_sys, kind, count, cost, use_gold, quests, roulette_ui):
    if use_gold:
        if menu.gold < cost:
            return False
        menu.gold -= cost
    else:
        if menu.diamonds < cost:
            return False
        menu.diamonds -= cost

    won_list = []
    pool_list = []

    if kind == "CARD":
        import card_system as _cs
        c_db = getattr(_cs, "CARDS_DB", getattr(_cs, "CARD_DB", {}))
        c_cols = getattr(_cs, "CARD_RARITY_COLS", getattr(_cs, "RARITY_COLORS", {}))
        pool_list = [{"name": v["name"], "rarity": v["rarity"], "color": c_cols.get(v["rarity"], CYAN)} for v in
                     c_db.values()]
        for _ in range(count):
            sv = menu.diamonds
            menu.diamonds = 999999
            ok = target_sys.roll_gacha(menu)
            menu.diamonds = sv
            if ok and getattr(target_sys, "last_roll_card", None):
                c = target_sys.last_roll_card
                won_list.append({"name": c["name"], "rarity": c["rarity"], "color": c_cols.get(c["rarity"], CYAN)})
                quests.record_event("gacha", 1)
                shop.record_pass_event("gacha", 1)
        title = f"สุ่มการ์ดพลัง x{count}"

    elif kind == "ITEM":
        import item_system as _is
        i_db = getattr(_is, "ITEMS_DB", getattr(_is, "ITEM_DB", {}))
        i_cols = getattr(_is, "RARITY_COLORS", {})
        pool_list = [{"name": v["name"], "rarity": v["rarity"], "color": i_cols.get(v["rarity"], GREEN)} for v in i_db.values()]
        for _ in range(count):
            sv = menu.diamonds
            menu.diamonds = 999999
            ok = target_sys.roll_item_gacha(menu)
            menu.diamonds = sv
            if ok and getattr(target_sys, "last_roll_result", None):
                it, fg = target_sys.last_roll_result
                won_list.append({"name": f"{it['name']} x{fg}", "rarity": it["rarity"], "color": i_cols.get(it["rarity"], GREEN)})
                quests.record_event("gacha", 1)
                shop.record_pass_event("gacha", 1)
        title = f"สุ่มชิ้นส่วนไอเทม x{count}"

    else:
        import minion_system as _ms
        m_db = getattr(_ms, "MINIONS_DB", getattr(_ms, "MINION_DB", {}))
        m_cols = getattr(_ms, "MINION_RARITY_COLS", getattr(_ms, "RARITY_COLORS", {}))
        pool_list = [{"name": v["name"], "rarity": v["rarity"], "color": m_cols.get(v["rarity"], ORANGE)} for v in m_db.values()]
        for _ in range(count):
            sv = menu.diamonds
            menu.diamonds = 999999
            ok = target_sys.roll_gacha(menu)
            menu.diamonds = sv
            if ok and getattr(target_sys, "last_roll_minion", None):
                m = target_sys.last_roll_minion
                won_list.append({"name": m["name"], "rarity": m["rarity"], "color": m_cols.get(m["rarity"], ORANGE)})
                quests.record_event("gacha", 1)
                shop.record_pass_event("gacha", 1)
        title = f"สุ่มลูกสมุนคู่ใจ x{count}"

    if won_list:
        sound_sys.play_sfx("GACHA_WIN")
        roulette_ui.start_spin(title, pool_list, won_list)
        return True
    if use_gold:
        menu.gold += cost
    else:
        menu.diamonds += cost
    return False
# ================= main.py (ส่วนที่ 11 / 25) =================
def _roll_vip_stage_reward(cards, items, minions):
    """สุ่มรางวัลพิเศษเมื่อชนะด่าน World VIP: การ์ด 15% | ลูกสมุน 15% | ชิ้นส่วน 1 ชิ้น 50%"""
    r = random.random()
    if r < 0.15:
        from card_system import CARDS_DB
        if CARDS_DB:
            cid = random.choice(list(CARDS_DB.keys()))
            if cid not in cards.owned:
                cards.owned[cid] = {"count": 1, "lv": 1}
            else:
                cards.owned[cid]["count"] += 1
            return f"การ์ดพลัง: {CARDS_DB[cid]['name']} x1!"
    elif r < 0.30:
        from minion_system import MINIONS_DB
        if MINIONS_DB:
            mid = random.choice(list(MINIONS_DB.keys()))
            if mid not in minions.owned:
                minions.owned[mid] = {"count": 1, "lv": 1}
            else:
                minions.owned[mid]["count"] += 1
            return f"ลูกสมุน: {MINIONS_DB[mid]['name']} x1!"
    elif r < 0.80:
        from item_system import ITEMS_DB
        if ITEMS_DB:
            iid = random.choice(list(ITEMS_DB.keys()))
            if iid not in items.owned:
                items.owned[iid] = {"fragments": 1, "crafted": False, "lv": 1}
            else:
                items.owned[iid]["fragments"] = items.owned[iid].get("fragments", 0) + 1
            return f"ชิ้นส่วนไอเทม: {ITEMS_DB[iid]['name']} (1 ชิ้น)!"
    return None

def _spawn_training_dummy(w, h, enemies):
    dummy = Enemy(w * 0.68, h * 0.5, "boss", 1, stage_num=1, menu_ref=menu)
    dummy.name = "TRAINING BOSS"
    dummy.is_boss = True
    dummy.is_training_dummy = True
    dummy.max_hp = 20000.0
    dummy.hp = 20000.0
    dummy._prev_train_hp = 20000.0
    dummy.damage = 0.0
    dummy.speed = 0.0
    dummy.phys_def = 0.0
    dummy.magic_def = 0.0
    dummy.gold_reward = 0
    dummy.radius = 38
    dummy.color = (255, 195, 65)
    enemies.append(dummy)
    return dummy
pvp_net = PvPNetworkManager(port=5555)


def _create_pvp_hero(hero_key, x, y):
    old_sel = menu.selected_hero
    menu.selected_hero = hero_key
    h_obj = create_hero(menu, x, y)
    menu.selected_hero = old_sel
    # คูณ HP 4 เท่าเพื่อความสมดุลในการดวล 1v1 และเปิด traits ครบ 19 เผ่าให้ลูกแก้ว (Orb) ทำงานได้ใน PvP
    h_obj.max_hp *= 4.0
    h_obj.hp = h_obj.max_hp
    h_obj.is_pvp_player = True
    from orb_system import ALL_19_TRAITS
    h_obj.traits = {t_key: True for t_key, _, _ in ALL_19_TRAITS}
    # สร้างตัวรับดาเมจสากล (รองรับทั้งแบบมอนสเตอร์ 6 พารามิเตอร์ และแบบฮีโร่ 2 พารามิเตอร์)
    orig_take_dmg = getattr(h_obj, "take_damage", None)
    def _pvp_take_damage(amount, *args, **kwargs):
        before = h_obj.hp
        if callable(orig_take_dmg):
            try:
                orig_take_dmg(amount)
            except Exception:
                h_obj.hp = max(0.0, h_obj.hp - float(amount))
        else:
            h_obj.hp = max(0.0, h_obj.hp - float(amount))
        dealt = max(0.0, before - h_obj.hp)
        if dealt > 0 and args and isinstance(args[0], list):
            col = args[1] if len(args) > 1 else YELLOW
            is_c = bool(args[2]) if len(args) > 2 else False
            args[0].append(DamageText(h_obj.x, h_obj.y - 28, dealt * 0.30, color=col, is_crit=is_c))
        return dealt

    h_obj.take_damage = _pvp_take_damage

    # เพิ่มเมธอดสถานะ CC ให้ฮีโร่รองรับสกิลควบคุมจากคู่ต่อสู้ครบทั้ง 30 ตัว
    if not hasattr(h_obj, "apply_stun"):
        h_obj.apply_stun = lambda dur, *a, **kw: setattr(h_obj, "stun_timer",
                                                         max(getattr(h_obj, "stun_timer", 0.0), float(dur)))
    if not hasattr(h_obj, "apply_slow"):
        h_obj.apply_slow = lambda dur, *a, **kw: setattr(h_obj, "slow_timer",
                                                         max(getattr(h_obj, "slow_timer", 0.0), float(dur)))
    if not hasattr(h_obj, "apply_freeze"):
        h_obj.apply_freeze = lambda dur, *a, **kw: setattr(h_obj, "freeze_timer",
                                                           max(getattr(h_obj, "freeze_timer", 0.0), float(dur)))
    if not hasattr(h_obj, "apply_silence"):
        h_obj.apply_silence = lambda dur, *a, **kw: setattr(h_obj, "silence_timer",
                                                            max(getattr(h_obj, "silence_timer", 0.0), float(dur)))
    if not hasattr(h_obj, "apply_knockup"):
        h_obj.apply_knockup = lambda dur, *a, **kw: setattr(h_obj, "knockup_timer",
                                                            max(getattr(h_obj, "knockup_timer", 0.0), float(dur)))
    if not hasattr(h_obj, "apply_burn"):
        h_obj.apply_burn = lambda dur, *a, **kw: setattr(h_obj, "burn_timer",
                                                         max(getattr(h_obj, "burn_timer", 0.0), float(dur)))
    if not hasattr(h_obj, "apply_root"):
        h_obj.apply_root = lambda dur, *a, **kw: setattr(h_obj, "stun_timer",
                                                         max(getattr(h_obj, "stun_timer", 0.0), float(dur)))
    if not hasattr(h_obj, "apply_knockback"):
        def _pvp_kb(src_x, src_y, force=120.0, *a, **kw):
            dx, dy = h_obj.x - src_x, h_obj.y - src_y
            d = max(1.0, math.hypot(dx, dy))
            h_obj.x = max(25, min(1255, h_obj.x + (dx / d) * min(180.0, float(force))))
            h_obj.y = max(25, min(695, h_obj.y + (dy / d) * min(180.0, float(force))))

        h_obj.apply_knockback = _pvp_kb

    return h_obj


def _draw_pvp_lobby_ui(surface, mouse_pos, ip_text, ip_active, my_ready):
    w, h = surface.get_size()
    btns = []
    title = font_lg.render("1V1 PVP DUEL ARENA", True, GOLD_BRIGHT)
    surface.blit(title, (w // 2 - title.get_width() // 2, 40))

    st_surf = font_md.render(f"สถานะ: {pvp_net.status_msg}", True, CYAN if pvp_net.connected else YELLOW)
    surface.blit(st_surf, (w // 2 - st_surf.get_width() // 2, 95))

    # ปุ่มสร้างห้อง (Host) และช่องพิมพ์ IP เข้าร่วมห้อง (Client)
    host_btn = pygame.Rect(w // 2 - 260, 145, 220, 45)
    pygame.draw.rect(surface, (45, 120, 75), host_btn, border_radius=8)
    pygame.draw.rect(surface, WHITE, host_btn, 2, border_radius=8)
    surface.blit(font_md.render("สร้างห้อง (HOST)", True, WHITE), (host_btn.x + 28, host_btn.y + 10))
    btns.append(("PVP_HOST", host_btn))

    ip_box = pygame.Rect(w // 2 - 10, 145, 200, 45)
    pygame.draw.rect(surface, (30, 35, 48), ip_box, border_radius=8)
    pygame.draw.rect(surface, CYAN if ip_active else GRAY, ip_box, 2, border_radius=8)
    disp_ip = ip_text if ip_text else "พิมพ์ IP เพื่อน..."
    surface.blit(font_sm.render(disp_ip, True, WHITE if ip_text else GRAY), (ip_box.x + 12, ip_box.y + 14))
    btns.append(("PVP_IP_BOX", ip_box))

    join_btn = pygame.Rect(w // 2 + 200, 145, 130, 45)
    pygame.draw.rect(surface, (45, 95, 165), join_btn, border_radius=8)
    pygame.draw.rect(surface, WHITE, join_btn, 2, border_radius=8)
    surface.blit(font_md.render("เข้าร่วม", True, WHITE), (join_btn.x + 30, join_btn.y + 10))
    btns.append(("PVP_JOIN", join_btn))

    # แสดงตัวละครฝั่งเรา และ ฝั่งเพื่อน
    p1_card = pygame.Rect(w // 2 - 280, 225, 250, 200)
    p2_card = pygame.Rect(w // 2 + 30, 225, 250, 200)
    pygame.draw.rect(surface, (28, 32, 42), p1_card, border_radius=12)
    pygame.draw.rect(surface, GREEN if my_ready else CYAN, p1_card, 2, border_radius=12)
    pygame.draw.rect(surface, (28, 32, 42), p2_card, border_radius=12)
    pygame.draw.rect(surface, GREEN if pvp_net.remote_ready else RED, p2_card, 2, border_radius=12)

    surface.blit(font_md.render("ฝั่งเรา (YOU)", True, CYAN), (p1_card.x + 20, p1_card.y + 18))
    surface.blit(font_lg.render(menu.selected_hero, True, GOLD_BRIGHT), (p1_card.x + 20, p1_card.y + 65))
    surface.blit(font_md.render("พร้อมสู้!" if my_ready else "ยังไม่พร้อม", True, GREEN if my_ready else GRAY), (p1_card.x + 20, p1_card.y + 130))

    surface.blit(font_md.render("คู่ต่อสู้ (ENEMY)", True, ORANGE), (p2_card.x + 20, p2_card.y + 18))
    enemy_h = pvp_net.remote_hero if pvp_net.connected else "---"
    surface.blit(font_lg.render(enemy_h, True, WHITE), (p2_card.x + 20, p2_card.y + 65))
    r_txt = ("พร้อมสู้!" if pvp_net.remote_ready else "กำลังเลือกตัว...") if pvp_net.connected else "รอการเชื่อมต่อ"
    surface.blit(font_md.render(r_txt, True, GREEN if pvp_net.remote_ready else GRAY), (p2_card.x + 20, p2_card.y + 130))

    # ปุ่มเลือกฮีโร่ / ปุ่มพร้อม / ปุ่มเริ่มดวล (เฉพาะ Host)
    hero_btn = pygame.Rect(w // 2 - 260, 455, 160, 48)
    pygame.draw.rect(surface, (60, 65, 85), hero_btn, border_radius=8)
    surface.blit(font_md.render("เปลี่ยนตัวละคร", True, WHITE), (hero_btn.x + 16, hero_btn.y + 12))
    btns.append(("PVP_PICK_HERO", hero_btn))

    ready_btn = pygame.Rect(w // 2 - 80, 455, 160, 48)
    pygame.draw.rect(surface, (35, 145, 70) if not my_ready else (165, 110, 35), ready_btn, border_radius=8)
    surface.blit(font_md.render("กดพร้อม (READY)" if not my_ready else "ยกเลิกพร้อม", True, WHITE), (ready_btn.x + 12, ready_btn.y + 12))
    btns.append(("PVP_READY", ready_btn))

    if pvp_net.is_host and pvp_net.connected and my_ready and pvp_net.remote_ready:
        start_btn = pygame.Rect(w // 2 + 100, 455, 180, 48)
        pygame.draw.rect(surface, (200, 55, 55), start_btn, border_radius=8)
        pygame.draw.rect(surface, GOLD_BRIGHT, start_btn, 2, border_radius=8)
        surface.blit(font_md.render("เริ่มดวล 1v1!", True, WHITE), (start_btn.x + 32, start_btn.y + 12))
        btns.append(("PVP_START", start_btn))

    back_btn = pygame.Rect(30, h - 70, 130, 44)
    pygame.draw.rect(surface, (80, 45, 45), back_btn, border_radius=8)
    surface.blit(font_md.render("กลับหน้าหลัก", True, WHITE), (back_btn.x + 16, back_btn.y + 10))
    btns.append(("PVP_BACK", back_btn))
    return btns

def main():
    global screen
    w, h = screen.get_size()
    player = create_hero(menu, w // 2, h // 2)
    enemies, damage_texts = [], []
    active_minions, minion_bullets = [], []

    wave, max_waves = 1, 10
    wave_configs = STAGE_CONFIGS[stages.selected_stage]["waves"]
    wave_spawned, wave_banner_timer, spawn_timer, running = 0, 2.0, 0.0, True
    train_total_dmg = 0.0
    train_reset_timer = 0.0
    train_combat_time = 0.0

    pvp_btns = []
    pvp_ip_input = ""
    pvp_ip_focused = False
    pvp_my_ready = False
    pvp_p1 = None
    pvp_p2 = None
    pvp_client_actions = []
    pvp_host_visual_acts = []
    pvp_winner_text = ""
    tut_walk_dist = 0.0
    tut_atk_hits = 0
    tut_s1_used = False
    tut_s2_used = False
    tut_s3_used = False
    tut_skip_btn = None
    while running:
        raw_dt = clock.tick(60) / 1000.0
        cur_spd = min(shop.get_max_game_speed(), getattr(shop, "game_speed", 1))
        dt = raw_dt * cur_spd
        treasure_menu.update_playtime(raw_dt)
        cards.max_equip = 6 + shop.get_extra_card_slots()
        minions.max_equip = 10 + shop.get_extra_minion_slots()
        mouse_pos = pygame.mouse.get_pos()
        w, h = screen.get_size()

        lobby_btns, upgrade_btns, hero_btns, gacha_btns = [], [], [], []
        item_btns, inv_btns, card_btns, sub_btns = [], [], [], []
        map_btns, minion_btns, quest_btns, shop_btns = [], [], [], []
        menu_hub_btns, tr_sub_btns, setting_opts, gameover_btns, pvp_btns = [], [], [], [], []
        ingame_set_btn, ingame_sur_btn, ingame_spd_btn = None, None, None
        # ================= main.py (ส่วนที่ 12 / 25) =================
        pygame.event.pump()
        screen.fill((22, 24, 30))
        sound_sys.update_bgm(menu.state, stages.selected_stage)
        if menu.state == "LOBBY":
            lobby_btns = menu.draw_lobby(screen, mouse_pos)
            for act_id, r_btn, _ in lobby_btns:
                if act_id == "QUEST_MENU" and quests.has_claimable():
                    pygame.draw.circle(screen, RED, (r_btn.right - 10, r_btn.top + 10), 7)
                    pygame.draw.circle(screen, WHITE, (r_btn.right - 10, r_btn.top + 10), 7, 1)
                elif act_id == "MENU_HUB" and treasure_menu.total_treasure_count() > 0:
                    pygame.draw.circle(screen, RED, (r_btn.right - 10, r_btn.top + 10), 7)
                    pygame.draw.circle(screen, WHITE, (r_btn.right - 10, r_btn.top + 10), 7, 1)
        elif menu.state == "TREASURE_MENU":
            if treasure_menu.sub_page == "TREASURE":
                tr_sub_btns = treasure_menu.draw_treasure_screen(screen, mouse_pos, menu)
            elif treasure_menu.sub_page == "INDEX":
                tr_sub_btns = treasure_menu.draw_enemy_index_screen(screen, mouse_pos)
            elif treasure_menu.sub_page == "ACHIEVEMENT":
                tr_sub_btns = treasure_menu.draw_achievement_screen(screen, mouse_pos, stages)
            elif treasure_menu.sub_page == "NEWS":
                tr_sub_btns = treasure_menu.draw_news_screen(screen, mouse_pos)
        elif menu.state == "MAP":
            stages.has_vip_pass = shop.is_vip()
            map_btns = stages.draw_map_screen(screen, mouse_pos, menu)
        elif menu.state == "MINION":
            minion_btns = minions.draw_minion_screen(screen, mouse_pos, menu)
        elif menu.state == "QUEST":
            quest_btns = quests.draw_quest_screen(screen, mouse_pos, menu)
        elif menu.state == "GACHA":
            gacha_btns = menu.draw_gacha_hub(screen, mouse_pos, cards, items, minions)
        elif menu.state == "ITEM":
            item_btns = items.draw_item_screen(screen, mouse_pos, menu.gold)
        elif menu.state == "INVENTORY":
            if isinstance(getattr(inventory, "selected_key", None), (list, tuple)):
                inventory.selected_key = next(iter(inventory.selected_key), None)
            inv_btns = inventory.draw_inventory_screen(screen, mouse_pos, menu, cards, items, minions)
        elif menu.state == "HERO_SELECT":
            hero_btns = menu.draw_hero_select(screen, mouse_pos)
        elif menu.state == "UPGRADE":
            upgrade_btns = upgrade_tree.draw_screen(screen, mouse_pos, menu)
        elif menu.state == "CARD":
            if isinstance(getattr(cards, "selected_card_id", None), (list, tuple)):
                cards.selected_card_id = next(iter(cards.selected_card_id), None)
            card_btns = cards.draw_card_screen(screen, mouse_pos, menu.gold, dt)
        elif menu.state == "SUB_SKILL":
            sub_btns = sub_skills.draw_sub_skill_screen(screen, mouse_pos)
        elif menu.state == "SHOP":
            shop_btns = shop.draw_shop_screen(screen, mouse_pos, menu)
        elif menu.state == "PVP_LOBBY":
            pvp_btns = _draw_pvp_lobby_ui(screen, mouse_pos, pvp_ip_input, pvp_ip_focused, pvp_my_ready)
            if pvp_net.connected:
                pvp_net.send_lobby_info(menu.selected_hero, pvp_my_ready, False)
            if not pvp_net.is_host and pvp_net.match_start_signal:
                pvp_net.match_start_signal = False
                pvp_p1 = _create_pvp_hero(pvp_net.remote_hero, w * 0.2, h * 0.5)
                pvp_p2 = _create_pvp_hero(menu.selected_hero, w * 0.8, h * 0.5)
                damage_texts.clear()
                pvp_winner_text = ""
                menu.state = "PVP_PLAYING"
        elif menu.state == "PVP_PLAYING":
            stage_bg.update_and_draw(screen, 1, dt)
            if pvp_p1 and pvp_p2:
                pvp_p1.draw(screen, mouse_pos if pvp_net.is_host else (pvp_p1.x, pvp_p1.y))
                pvp_p2.draw(screen, mouse_pos if not pvp_net.is_host else (pvp_p2.x, pvp_p2.y))

                # วาดแอนิเมชันเอฟเฟกต์ CC บนตัวละคร (ดาวหมุนสตั๊น, น้ำแข็ง, วงใบ้, ยกลอย, ไฟเผา)
                now_pvp_sec = pygame.time.get_ticks() / 1000.0
                draw_unit_status_vfx(screen, pvp_p1, now_pvp_sec)
                draw_unit_status_vfx(screen, pvp_p2, now_pvp_sec)

                # --- แถบ HP + EP + สถานะ CC ของ P1 (ซ้ายบน) ---
                pygame.draw.rect(screen, (60, 20, 20), (30, 20, 300, 22), border_radius=6)
                pygame.draw.rect(screen, GREEN, (30, 20, int(300 * max(0.0, pvp_p1.hp / max(1.0, pvp_p1.max_hp))), 22), border_radius=6)
                screen.blit(font_sm.render(f"P1 ({pvp_p1.__class__.__name__}): {int(pvp_p1.hp)}", True, WHITE), (38, 22))

                pygame.draw.rect(screen, (20, 30, 55), (30, 46, 300, 14), border_radius=5)
                pygame.draw.rect(screen, CYAN, (30, 46, int(300 * max(0.0, pvp_p1.ep / max(1.0, pvp_p1.max_ep))), 14), border_radius=5)
                screen.blit(font_sm.render(f"EP: {int(pvp_p1.ep)}/{int(pvp_p1.max_ep)}", True, WHITE), (38, 44))

                cc_x1 = 30
                for attr_cc, label_cc, col_cc in [
                    ("knockup_timer", "KNOCKUP", ORANGE),
                    ("stun_timer", "STUN", YELLOW),
                    ("freeze_timer", "FREEZE", CYAN),
                    ("silence_timer", "SILENCE", PURPLE),
                    ("slow_timer", "SLOW", BLUE),
                    ("burn_timer", "BURN", RED),
                ]:
                    t_val = getattr(pvp_p1, attr_cc, 0.0)
                    if t_val > 0:
                        tag_s = font_sm.render(f"{label_cc} {t_val:.1f}s", True, WHITE if col_cc in (PURPLE, BLUE, RED) else BLACK)
                        tag_r = pygame.Rect(cc_x1, 66, tag_s.get_width() + 12, 20)
                        pygame.draw.rect(screen, col_cc, tag_r, border_radius=5)
                        screen.blit(tag_s, (tag_r.x + 6, tag_r.y + 1))
                        cc_x1 += tag_r.width + 6

                # --- แถบ HP + EP + สถานะ CC ของ P2 (ขวาบน) ---
                pygame.draw.rect(screen, (60, 20, 20), (w - 330, 20, 300, 22), border_radius=6)
                pygame.draw.rect(screen, RED, (w - 330, 20, int(300 * max(0.0, pvp_p2.hp / max(1.0, pvp_p2.max_hp))), 22), border_radius=6)
                screen.blit(font_sm.render(f"P2 ({pvp_p2.__class__.__name__}): {int(pvp_p2.hp)}", True, WHITE), (w - 322, 22))

                pygame.draw.rect(screen, (20, 30, 55), (w - 330, 46, 300, 14), border_radius=5)
                pygame.draw.rect(screen, CYAN, (w - 330, 46, int(300 * max(0.0, pvp_p2.ep / max(1.0, pvp_p2.max_ep))), 14), border_radius=5)
                screen.blit(font_sm.render(f"EP: {int(pvp_p2.ep)}/{int(pvp_p2.max_ep)}", True, WHITE), (w - 322, 44))

                cc_x2 = w - 330
                for attr_cc, label_cc, col_cc in [
                    ("knockup_timer", "KNOCKUP", ORANGE),
                    ("stun_timer", "STUN", YELLOW),
                    ("freeze_timer", "FREEZE", CYAN),
                    ("silence_timer", "SILENCE", PURPLE),
                    ("slow_timer", "SLOW", BLUE),
                    ("burn_timer", "BURN", RED),
                ]:
                    t_val = getattr(pvp_p2, attr_cc, 0.0)
                    if t_val > 0:
                        tag_s = font_sm.render(f"{label_cc} {t_val:.1f}s", True, WHITE if col_cc in (PURPLE, BLUE, RED) else BLACK)
                        tag_r = pygame.Rect(cc_x2, 66, tag_s.get_width() + 12, 20)
                        pygame.draw.rect(screen, col_cc, tag_r, border_radius=5)
                        screen.blit(tag_s, (tag_r.x + 6, tag_r.y + 1))
                        cc_x2 += tag_r.width + 6


                my_pvp_hero = pvp_p1 if pvp_net.is_host else pvp_p2
                opp_pvp_hero = pvp_p2 if pvp_net.is_host else pvp_p1
                my_pvp_hname = my_pvp_hero.__class__.__name__.upper()

                # สลับ selected_hero ชั่วคราวเพื่อให้สีและรูปร่างเส้นเล็งตรงกับฮีโร่ฝั่งเรา
                _sv_h = menu.selected_hero
                menu.selected_hero = my_pvp_hname
                cur_pvp_aim = getattr(my_pvp_hero, "active_aim_key", None)
                if getattr(mobile_ui, "aim_active", False) and getattr(mobile_ui, "aim_key", None) in ("Z", "X", "C",
                                                                                                       "V"):
                    mob_k = mobile_ui.aim_key
                    mob_pt = mobile_ui._compute_world_target(my_pvp_hero, my_pvp_hname, mob_k, mobile_ui.aim_drag_vec)
                    draw_universal_aim_guide(screen, my_pvp_hero, mob_k, mob_pt, [opp_pvp_hero])
                elif cur_pvp_aim:
                    aim_pt = get_smart_aim_pos(my_pvp_hero, [opp_pvp_hero], mouse_pos, cur_pvp_aim)
                    draw_universal_aim_guide(screen, my_pvp_hero, cur_pvp_aim, aim_pt, [opp_pvp_hero])
                menu.selected_hero = _sv_h

                my_pvp_skills = _build_mobile_skills(my_pvp_hero)
                mobile_ui.draw(screen, my_pvp_hero, my_pvp_skills, my_pvp_hname)

            for d_txt in damage_texts:
                d_txt.draw(screen)

            if pvp_winner_text:
                win_s = font_lg.render(pvp_winner_text, True, GOLD_BRIGHT)
                sub_s = font_md.render("กด ESC เพื่อกลับหน้าห้องรอ", True, WHITE)
                screen.blit(win_s, (w // 2 - win_s.get_width() // 2, h // 2 - 40))
                screen.blit(sub_s, (w // 2 - sub_s.get_width() // 2, h // 2 + 15))


        # ================= main.py (ส่วนที่ 13 / 25) =================
        elif menu.state in ("PLAYING", "GAMEOVER", "VICTORY"):
            stage_bg.update_and_draw(screen, stages.selected_stage,
                                     dt if (menu.state == "PLAYING" and not menu.show_settings) else 0.0)
            if menu.borderless:
                pygame.draw.rect(screen, CYAN, (0, 0, w, h), 2)

            draw_aim_pos = mouse_pos
            if getattr(mobile_ui, "aim_active", False) and getattr(mobile_ui, "aim_key", None):
                draw_aim_pos = mobile_ui._compute_world_target(
                    player, menu.selected_hero, mobile_ui.aim_key, mobile_ui.aim_drag_vec
                )
            player.draw(screen, draw_aim_pos)

            for mb in minion_bullets:
                mb.draw(screen)
            for am in active_minions:
                am.draw(screen)
                m_sh = max(0.0, getattr(am, "shield", 0.0))
                if m_sh > 0 and getattr(am, "hp", 0) > 0:
                    bar_w = 36
                    bx, by = int(am.x - bar_w // 2), int(am.y - getattr(am, "radius", 16) - 14)
                    sh_fill = int(bar_w * min(1.0, m_sh / max(1.0, getattr(am, "max_hp", 100.0) * 0.5)))
                    pygame.draw.rect(screen, (40, 45, 55), (bx, by, bar_w, 4))
                    pygame.draw.rect(screen, WHITE, (bx, by, sh_fill, 4))

            if menu.state == "PLAYING":
                update_and_draw_sub_skills(screen, player, enemies, dt if not menu.show_settings else 0.0, damage_texts)

            cur_aim = getattr(player, "active_aim_key", None)
            if getattr(mobile_ui, "aim_active", False) and getattr(mobile_ui, "aim_key", None) in ("Z", "X", "C", "V"):
                mob_k = mobile_ui.aim_key
                mob_pt = mobile_ui._compute_world_target(
                    player, menu.selected_hero, mob_k, mobile_ui.aim_drag_vec
                )
                draw_universal_aim_guide(screen, player, mob_k, mob_pt, enemies)
            elif cur_aim:
                aim_pt = get_smart_aim_pos(player, enemies, mouse_pos, cur_aim)
                draw_universal_aim_guide(screen, player, cur_aim, aim_pt, enemies)

            if getattr(player, "freeze_timer", 0) > 0:
                frz_txt = font_sm.render("FREEZE!", True, CYAN)
                screen.blit(frz_txt, (player.x - frz_txt.get_width() // 2, player.y - player.radius - 35))
            elif getattr(player, "stun_timer", 0) > 0:
                stun_txt = font_sm.render("STUN!", True, YELLOW)
                screen.blit(stun_txt, (player.x - stun_txt.get_width() // 2, player.y - player.radius - 35))
            elif getattr(player, "silence_timer", 0) > 0:
                sil_txt = font_sm.render("SILENCE!", True, PURPLE)
                screen.blit(sil_txt, (player.x - sil_txt.get_width() // 2, player.y - player.radius - 35))
            elif getattr(player, "slow_timer", 0) > 0 or getattr(player, "sluggish_timer", 0) > 0:
                slow_txt = font_sm.render("SLOW", True, CYAN)
                screen.blit(slow_txt, (player.x - slow_txt.get_width() // 2, player.y - player.radius - 35))

            for e in enemies:
                e.draw(screen)
            if menu.show_damage_text:
                for d_txt in damage_texts:
                    d_txt.draw(screen)
            ingame_set_btn, ingame_sur_btn, ingame_spd_btn = draw_game_ui(screen, player, wave, menu.gold, stages.selected_stage)

            c_cache = getattr(player, "_card_stats_cache", {})
            hud_y = 100
            if c_cache.get("lg_heaven_shield", 0.0) > 0:
                cd_f = getattr(player, "lg3_active_cd", 0.0)
                act_f = getattr(player, "lg3_active_timer", 0.0)
                f_str = f"[F] โล่สวรรค์ทำงาน ({act_f:.1f}s)" if act_f > 0 else (f"[F] โล่สวรรค์ CD: {cd_f:.1f}s" if cd_f > 0 else "[F] โล่สวรรค์: พร้อมใช้!")
                screen.blit(font_sm.render(f_str, True, YELLOW if act_f > 0 or cd_f <= 0 else GRAY), (20, hud_y))
                hud_y += 22
            if c_cache.get("lg_time_emperor", 0.0) > 0:
                cd_t = getattr(player, "lg5_active_cd", 0.0)
                t_str = f"[F] รีเซ็ตคูลดาวน์ CD: {cd_t:.1f}s" if cd_t > 0 else "[F] รีเซ็ตคูลดาวน์: พร้อมใช้!"
                screen.blit(font_sm.render(t_str, True, CYAN if cd_t <= 0 else GRAY), (20, hud_y))
                hud_y += 22
            if c_cache.get("ep_light_priest", 0.0) > 0:
                cd_p = getattr(player, "ep9_active_cd", 0.0)
                p_str = f"[F] ฟื้นฟูแห่งแสง CD: {cd_p:.1f}s" if cd_p > 0 else "[F] ฟื้นฟูแห่งแสง: พร้อมใช้!"
                screen.blit(font_sm.render(p_str, True, GREEN if cd_p <= 0 else GRAY), (20, hud_y))
                hud_y += 22
            if c_cache.get("lg_destroyer", 0.0) > 0:
                screen.blit(font_sm.render(f"Stack ทำลายล้าง: {getattr(player, 'lg4_stacks', 0)}/100", True, ORANGE), (20, hud_y))
                hud_y += 22
            if type(player).__name__ == "Archer":
                cdr_s = player.get_cdr_seconds()
                screen.blit(font_sm.render(f"Stack วายุสังหาร: {player.stacks}/1000 (-CD {cdr_s:.2f}s)", True, CYAN), (20, hud_y))
                hud_y += 22

            if menu.state == "PLAYING":
                tut_skip_btn = None
                t_st = getattr(menu, "tutorial_step", 22)
                if t_st < 22 and not getattr(menu, "training_mode", False):
                    tut_skip_btn = draw_campaign_tutorial_hud(
                        screen, t_st, tut_walk_dist, tut_atk_hits, tut_s1_used, tut_s2_used, tut_s3_used
                    )
                    if t_st == 2 and tut_walk_dist >= 120:
                        menu.tutorial_step = 3
                        sound_sys.play_sfx("QUEST")
                    elif t_st == 3 and tut_atk_hits >= 2:
                        menu.tutorial_step = 4
                        sound_sys.play_sfx("QUEST")
                    elif t_st == 4 and tut_s1_used and tut_s2_used and tut_s3_used:
                        menu.tutorial_step = 5
                        sound_sys.play_sfx("QUEST")
                        enemies[:] = [e for e in enemies if not getattr(e, "is_training_dummy", False)]
                        wave = 1
                        wave_spawned = 0
                        wave_banner_timer = 2.0
                        save_all_progress(menu, cards, items, sub_skills, stages, minions, quests, treasure_menu, shop,
                                          upgrade_tree, orbs)

                if getattr(menu, "training_mode", False):
                    rem_txt = font_sm.render("TRAINING MODE — หุ่นซ้อมบอส 20,000 HP (กด +/- ปรับเลเวล)", True,
                                             GOLD_BRIGHT)
                    box_w, box_h = 310, 96
                    box_x, box_y = w // 2 - box_w // 2, 82
                    pygame.draw.rect(screen, (20, 24, 34), (box_x, box_y, box_w, box_h), border_radius=10)
                    pygame.draw.rect(screen, GOLD_BRIGHT, (box_x, box_y, box_w, box_h), 2, border_radius=10)

                    dps_val = train_total_dmg / max(0.1, train_combat_time) if train_total_dmg > 0 else 0.0
                    t_dmg_surf = font_md.render(f"ดาเมจรวม: {int(round(train_total_dmg)):,}", True, YELLOW)
                    t_dps_surf = font_sm.render(f"DPS เฉลี่ย: {int(round(dps_val)):,} / วินาที", True, CYAN)

                    if train_reset_timer > 0:
                        t_cd_surf = font_sm.render(f"รีเซ็ตดาเมจใน: {train_reset_timer:.1f} วิ", True, ORANGE)
                    else:
                        t_cd_surf = font_sm.render("สถานะ: พร้อมทดสอบดาเมจ", True, GREEN)

                    screen.blit(t_dmg_surf, (box_x + 16, box_y + 10))
                    screen.blit(t_dps_surf, (box_x + 16, box_y + 42))
                    screen.blit(t_cd_surf, (box_x + 16, box_y + 66))
                else:
                    rem = (wave_configs[wave]["total"] - wave_spawned) + len(enemies)
                    rem_txt = font_sm.render(f"ศัตรูที่เหลือ: {rem} ตัว", True, CYAN)
                screen.blit(rem_txt, (w // 2 - rem_txt.get_width() // 2, 25))
                if wave_banner_timer > 0 and not getattr(menu, "training_mode", False):
                    wave_banner_timer -= dt
                    b_txt = font_lg.render(f"--- STAGE {stages.selected_stage} : WAVE {wave} / {max_waves} ---", True, YELLOW)
                    screen.blit(b_txt, (w // 2 - b_txt.get_width() // 2, h // 2 - 120))

            if menu.state == "GAMEOVER":
                gameover_btns = menu.draw_gameover_popup(screen, mouse_pos, wave)
            elif menu.state == "VICTORY":
                gameover_btns = menu.draw_victory_popup(screen, mouse_pos)
                drop_msg = f"ได้รับสมบัติ: {treasure_menu.last_stage_drop} (เปิดดูได้ที่ปุ่ม MENU)" if treasure_menu.last_stage_drop else "รอบนี้ไม่พบหีบสมบัติ (โอกาส 50%)"
                drop_s = font_md.render(drop_msg, True, GOLD_BRIGHT if treasure_menu.last_stage_drop else GRAY)
                screen.blit(drop_s, (w // 2 - drop_s.get_width() // 2, h // 2 + 165))
        event_close_btn = None
        if getattr(menu, "show_event_popup", False):
            event_close_btn = menu.draw_event_coming_soon_popup(screen, mouse_pos)

        mail_close_btn = None
        if getattr(menu, "show_mail_popup", False):
            mail_close_btn = menu.draw_mailbox_popup(screen, mouse_pos)

        if treasure_menu.show_hub:
            menu_hub_btns = treasure_menu.draw_menu_hub_popup(screen, mouse_pos)

        if menu.show_settings:
            setting_opts = menu.draw_settings_popup(screen, mouse_pos)

        roulette_btns = []
        if gacha_roulette.active:
            if getattr(gacha_roulette, "spinning", False) and random.random() < 0.28:
                sound_sys.play_sfx("GACHA_TICK")
            gacha_roulette.update(dt)
            roulette_btns = gacha_roulette.draw(screen, mouse_pos)
# ================= main.py (ส่วนที่ 14 / 25) =================
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                save_all_progress(menu, cards, items, sub_skills, stages, minions, quests, treasure_menu, shop,
                                  upgrade_tree, orbs)
                running = False

            if orb_ui.visible:
                consumed, menu.gold = orb_ui.handle_event(event, w, h, menu.gold)
                if consumed:
                    if getattr(menu, "tutorial_step", 22) == 12:
                        menu.tutorial_step = 13
                    save_all_progress(menu, cards, items, sub_skills, stages, minions, quests, treasure_menu, shop,
                                      upgrade_tree, orbs)
                    continue
            if menu.state == "SHOP" and shop.handle_text_event(event):
                continue

            if menu.state == "PVP_PLAYING" and pvp_p1 and pvp_p2 and not pvp_winner_text:
                my_pvp_hero = pvp_p1 if pvp_net.is_host else pvp_p2
                opp_pvp_hero = pvp_p2 if pvp_net.is_host else pvp_p1
                my_h_name = pvp_net.remote_hero if not pvp_net.is_host else menu.selected_hero
                mob_act, mob_pos = mobile_ui.handle_event(event, w, h, my_pvp_hero, my_h_name)

                # เช็กสถานะ CC: ถ้าติด STUN / FREEZE / KNOCKUP ห้ามกดโจมตีและสกิลทั้งหมด (SILENCE ห้ามกดสกิล Z/X/C/V)
                is_hard_cc = any(
                    getattr(my_pvp_hero, t, 0.0) > 0 for t in ("stun_timer", "freeze_timer", "knockup_timer"))
                is_sil_cc = getattr(my_pvp_hero, "silence_timer", 0.0) > 0
                if is_hard_cc and mob_act in ("AA", "Z", "X", "C", "V", "AIM_START", "AIM_RELEASE"):
                    mobile_ui.aim_active = False
                    mobile_ui.aim_key = None
                    continue
                if is_sil_cc and (mob_act in ("Z", "X", "C", "V") or (
                        mob_act in ("AIM_START", "AIM_RELEASE") and getattr(mobile_ui, "aim_key", None) in ("Z", "X",
                                                                                                            "C", "V"))):
                    mobile_ui.aim_active = False
                    mobile_ui.aim_key = None
                    continue

                if mob_act in ("AA", "Z", "X", "C", "V"):
                    my_pvp_hero.active_aim_key = None
                    smart_pt = (opp_pvp_hero.x, opp_pvp_hero.y)
                    if pvp_net.is_host:
                        trigger_hero_skill(mob_act, pvp_p1, [pvp_p2], damage_texts, smart_pt)
                        pvp_host_visual_acts.append([mob_act, int(smart_pt[0]), int(smart_pt[1])])
                    else:
                        pvp_client_actions.append(f"AUTO_{mob_act}")
                    continue
                elif mob_act == "AIM_START":
                    my_pvp_hero.active_aim_key = None
                    if my_h_name == "SNIPER" and getattr(mobile_ui, "aim_key", None) == "X":
                        if hasattr(my_pvp_hero, "start_aim_skill_2"):
                            my_pvp_hero.start_aim_skill_2()
                    continue
                elif mob_act == "AIM_RELEASE":
                    rel_key, target_pt = mob_pos
                    if rel_key in ("AA", "Z", "X", "C", "V"):
                        if pvp_net.is_host:
                            trigger_hero_skill(rel_key, pvp_p1, [pvp_p2], damage_texts, target_pt)
                            pvp_host_visual_acts.append([rel_key, int(target_pt[0]), int(target_pt[1])])
                        else:
                            pvp_client_actions.append(f"POS_{rel_key}_{int(target_pt[0])}_{int(target_pt[1])}")
                    continue
                elif mob_act == "JOY_START":
                    continue

            if menu.state == "PLAYING" and not menu.show_settings:
                # ตรวจจับการกดปุ่มสกิลการ์ด [F] บนหน้าจอสัมผัส / เมาส์
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    f_info = _get_card_f_button_info(player, w, h)
                    if f_info and math.hypot(event.pos[0] - f_info[0].centerx, event.pos[1] - f_info[0].centery) <= (
                            f_info[0].width // 2 + 6):
                        if getattr(player, "freeze_timer", 0) <= 0 and getattr(player, "silence_timer", 0) <= 0:
                            trigger_card_active(player)
                        continue

                mob_act, mob_pos = mobile_ui.handle_event(event, w, h, player, menu.selected_hero)

                if mob_act == "AA":
                    if getattr(menu, "tutorial_step", 22) == 3:
                        tut_atk_hits += 1
                    player.active_aim_key = None
                    smart_pt = get_smart_aim_pos(player, enemies, (player.x, player.y), "Z")
                    force_basic_attack(player, enemies, damage_texts, smart_pt)
                    continue
                elif mob_act in ("Z", "X", "C", "V"):
                    if getattr(menu, "tutorial_step", 22) == 4:
                        if mob_act == "Z":
                            tut_s1_used = True
                        elif mob_act == "X":
                            tut_s2_used = True
                        elif mob_act == "C":
                            tut_s3_used = True
                    player.active_aim_key = None
                    smart_pt = get_smart_aim_pos(player, enemies, (player.x, player.y), mob_act)
                    trigger_hero_skill(mob_act, player, enemies, damage_texts, smart_pt)
                    continue
                elif mob_act in ("SUB1", "SUB2"):
                    if getattr(player, "freeze_timer", 0) <= 0 and getattr(player, "silence_timer", 0) <= 0:
                        s_idx = 0 if mob_act == "SUB1" else 1
                        smart_pt = get_smart_aim_pos(player, enemies, (player.x, player.y), "Z")
                        trigger_sub_skill(s_idx, player, enemies, damage_texts, smart_pt, (w, h))
                    continue
                elif mob_act == "AIM_START":
                    player.active_aim_key = None
                    if menu.selected_hero == "SNIPER" and getattr(mobile_ui, "aim_key", None) == "X":
                        if hasattr(player, "start_aim_skill_2"):
                            player.start_aim_skill_2()
                    continue
                elif mob_act == "AIM_RELEASE":
                    rel_key, target_pt = mob_pos
                    if rel_key in ("SUB1", "SUB2"):
                        if getattr(player, "freeze_timer", 0) <= 0 and getattr(player, "silence_timer", 0) <= 0:
                            s_idx = 0 if rel_key == "SUB1" else 1
                            trigger_sub_skill(s_idx, player, enemies, damage_texts, target_pt, (w, h))
                    else:
                        if getattr(menu, "tutorial_step", 22) == 4:
                            if rel_key == "Z":
                                tut_s1_used = True
                            elif rel_key == "X":
                                tut_s2_used = True
                            elif rel_key == "C":
                                tut_s3_used = True
                        trigger_hero_skill(rel_key, player, enemies, damage_texts, target_pt)
                    continue
                elif mob_act == "JOY_START":
                    continue

            if menu.state == "QUEST" and not menu.show_settings:
                quests.handle_scroll_event(event)
# ================= main.py (ส่วนที่ 15 / 25) =================
            if event.type == pygame.KEYDOWN:
                if menu.state == "PVP_LOBBY" and pvp_ip_focused and event.key != pygame.K_ESCAPE:
                    if event.key == pygame.K_BACKSPACE:
                        pvp_ip_input = pvp_ip_input[:-1]
                    elif event.unicode in "0123456789.":
                        pvp_ip_input += event.unicode
                    continue
                if menu.state == "PVP_PLAYING":
                    if event.key == pygame.K_ESCAPE:
                        pvp_my_ready = False
                        menu.state = "PVP_LOBBY"
                        continue
                    k_map = {pygame.K_z: "Z", pygame.K_x: "X", pygame.K_c: "C", pygame.K_v: "V"}
                    if pvp_p1 and pvp_p2 and not pvp_winner_text:
                        my_h = pvp_p1 if pvp_net.is_host else pvp_p2
                        if any(getattr(my_h, t, 0.0) > 0 for t in ("stun_timer", "freeze_timer", "knockup_timer")):
                            my_h.active_aim_key = None
                            continue
                        if event.key == pygame.K_SPACE:
                            my_h.active_aim_key = None
                            if pvp_net.is_host:
                                force_basic_attack(pvp_p1, [pvp_p2], damage_texts, mouse_pos)
                                pvp_host_visual_acts.append(["AA", int(mouse_pos[0]), int(mouse_pos[1])])
                            else:
                                pvp_client_actions.append("AA")
                        elif event.key in k_map:
                            k_str = k_map[event.key]
                            # กดครั้งแรกเปิดเส้นเล็ง / กดซ้ำหรือคลิกซ้ายเพื่อยิงทันที
                            if getattr(my_h, "active_aim_key", None) == k_str:
                                my_h.active_aim_key = None
                                if pvp_net.is_host:
                                    trigger_hero_skill(k_str, pvp_p1, [pvp_p2], damage_texts, mouse_pos)
                                    pvp_host_visual_acts.append([k_str, int(mouse_pos[0]), int(mouse_pos[1])])
                                else:
                                    pvp_client_actions.append(k_str)
                            else:
                                my_h.active_aim_key = k_str
                    continue

                if menu.state == "SHOP" and shop.active_tab == "CODE" and event.key != pygame.K_ESCAPE:
                    shop.handle_text_event(event)
                    continue

                if event.key == pygame.K_m:
                    sound_sys.toggle()
                elif event.key == pygame.K_TAB and menu.state == "PLAYING":
                    menu.show_settings = not menu.show_settings
                elif event.key == pygame.K_ESCAPE:
                    if getattr(treasure_menu, "selected_enemy_detail", None) is not None:
                        treasure_menu.selected_enemy_detail = None
                    elif getattr(stages, "show_stage_enemies_popup", False):
                        stages.show_stage_enemies_popup = False
                    elif gacha_roulette.active:
                        gacha_roulette.skip_or_close()
                    elif getattr(menu, "show_event_popup", False):
                        menu.show_event_popup = False
                    elif getattr(menu, "show_mail_popup", False):
                        menu.show_mail_popup = False
                    elif menu.show_settings:
                        menu.show_settings = False
                    elif treasure_menu.show_hub:
                        treasure_menu.show_hub = False
                    elif getattr(player, "active_aim_key", None) is not None:
                        player.active_aim_key = None
                    elif menu.state in ("PLAYING", "GAMEOVER", "VICTORY", "UPGRADE", "HERO_SELECT", "CARD", "INVENTORY", "GACHA", "ITEM", "SUB_SKILL", "MAP", "MINION", "QUEST", "TREASURE_MENU", "SHOP"):
                        save_all_progress(menu, cards, items, sub_skills, stages, minions, quests, treasure_menu, shop, upgrade_tree, orbs)
                        menu.state = "LOBBY"
                    else:
                        save_all_progress(menu, cards, items, sub_skills, stages, minions, quests, treasure_menu, shop, upgrade_tree, orbs)
                        running = False
                elif menu.state == "PLAYING" and not menu.show_settings and getattr(player, "freeze_timer", 0) <= 0:
                    key_map = {pygame.K_z: "Z", pygame.K_x: "X", pygame.K_c: "C", pygame.K_v: "V"}
                    is_silenced = getattr(player, "silence_timer", 0) > 0
                    if event.key == pygame.K_SPACE:
                        if getattr(menu, "tutorial_step", 22) == 3:
                            tut_atk_hits += 1
                        force_basic_attack(player, enemies, damage_texts, mouse_pos)
                    elif event.key in key_map and not is_silenced:
                        k_str = key_map[event.key]
                        if getattr(menu, "tutorial_step", 22) == 4:
                            if k_str == "Z":
                                tut_s1_used = True
                            elif k_str == "X":
                                tut_s2_used = True
                            elif k_str == "C":
                                tut_s3_used = True
                        h_sel = menu.selected_hero
                        is_instant = (
                                (k_str == "Z" and (
                                        getattr(player, "s1_step", 0) == 3
                                        or (h_sel != "SHADOW" and (
                                        getattr(player, "clone_pos", None) is not None
                                        or getattr(player, "s1_clone_pos", None) is not None
                                ))
                                        or h_sel in ("SNIPER", "BOOMERANG", "ASSASSIN", "ECLIPSE")
                                        or (h_sel == "VIPER" and getattr(player, "sickles_out", False))
                                        or (h_sel == "CHAIN" and getattr(player, "hooked_enemy", None) is not None)
                                ))
                                or (k_str == "X" and h_sel in ("CHAIN", "FROST", "BOOMERANG", "RAVEN", "SHINOBI"))
                                or (k_str == "C" and (
                                h_sel in ("CHAIN", "ASSASSIN", "PORTAL", "RAVEN", "SHINOBI")
                                or (h_sel == "ECLIPSE" and getattr(player, "mode", "SUN") == "SUN")
                                or (h_sel == "BEHEMOTH" and getattr(player, "swallowed_enemy", None) is not None)
                        ))
                                or (k_str == "V" and h_sel in ("VIPER", "CHAIN", "FROST", "LINKER", "FENRIR", "RAVEN"))
                        )

                        if is_instant:
                            player.active_aim_key = None
                            trigger_hero_skill(k_str, player, enemies, damage_texts, mouse_pos)
                        elif getattr(player, "active_aim_key", None) == k_str:
                            player.active_aim_key = None
                            if k_str == "X" and h_sel == "SNIPER":
                                player.s2_charging = False
                        else:
                            player.active_aim_key = k_str
                            if k_str == "X" and h_sel == "SNIPER" and hasattr(player, "start_aim_skill_2"):
                                player.start_aim_skill_2()
                    elif event.key == pygame.K_q and not is_silenced:
                        trigger_sub_skill(0, player, enemies, damage_texts, mouse_pos, (w, h))
                    elif event.key == pygame.K_e and not is_silenced:
                        trigger_sub_skill(1, player, enemies, damage_texts, mouse_pos, (w, h))
                    elif event.key == pygame.K_f and not is_silenced:
                        trigger_card_active(player)
                    elif event.key in (pygame.K_EQUALS, pygame.K_KP_PLUS):
                        player.lv = min(10, player.lv + 1)
                    elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                        player.lv = max(1, player.lv - 1)

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 3 and menu.state == "PLAYING":
                player.active_aim_key = None
                player.aiming_skill = None
                player.s3_aiming = False
                player.s4_aiming = False
                if hasattr(player, "s2_charging"):
                    player.s2_charging = False
# ================= main.py (ส่วนที่ 16 / 25) =================
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if menu.state != "PLAYING" or menu.show_settings:
                    sound_sys.play_sfx("MENU")
                if gacha_roulette.active:
                    for _, r_btn in roulette_btns:
                        if r_btn.collidepoint(mouse_pos):
                            gacha_roulette.skip_or_close()
                elif getattr(menu, "show_event_popup", False):
                    if event_close_btn and event_close_btn.collidepoint(mouse_pos):
                        menu.show_event_popup = False
                elif getattr(menu, "show_mail_popup", False):
                    if mail_close_btn and mail_close_btn.collidepoint(mouse_pos):
                        menu.show_mail_popup = False
                elif menu.show_settings:
                    for opt_id, _, rect in setting_opts:
                        if rect.collidepoint(mouse_pos):
                            if opt_id == "res":
                                menu.res_index = (menu.res_index + 1) % len(menu.resolutions)
                                screen = apply_window_settings(menu)
                            elif opt_id == "lang":
                                langs = ["TH", "EN"]
                                cur_l = getattr(menu, "language", "TH")
                                menu.language = langs[(langs.index(cur_l) + 1) % len(langs)] if cur_l in langs else "TH"
                                save_all_progress(menu, cards, items, sub_skills, stages, minions, quests, treasure_menu, shop, upgrade_tree, orbs)
                            elif opt_id == "top":
                                menu.always_on_top = not menu.always_on_top
                                screen = apply_window_settings(menu)
                            elif opt_id == "border":
                                menu.borderless = not menu.borderless
                                screen = apply_window_settings(menu)
                            elif opt_id == "dmg":
                                menu.show_damage_text = not menu.show_damage_text
                            elif opt_id == "reset_data":
                                reset_game_data(menu, cards, items)
                                upgrade_tree.__init__()
                                sub_skills.__init__()
                                stages.__init__()
                                minions.__init__()
                                quests.__init__()
                                treasure_menu.__init__()
                                shop.__init__()
                                orbs.__init__()
                                balance_patch.set_difficulty_level(1)
                                menu.show_settings = False
                                save_all_progress(menu, cards, items, sub_skills, stages, minions, quests, treasure_menu, shop, upgrade_tree, orbs)
                            elif opt_id == "surrender":
                                menu.show_settings = False
                                save_all_progress(menu, cards, items, sub_skills, stages, minions, quests, treasure_menu, shop, upgrade_tree, orbs)
                                menu.state = "LOBBY"
                            elif opt_id == "close":
                                menu.show_settings = False
                elif treasure_menu.show_hub:
                    for act_id, rect in menu_hub_btns:
                        if rect.collidepoint(mouse_pos):
                            if act_id == "OPEN_TREASURE":
                                treasure_menu.show_hub = False
                                treasure_menu.sub_page = "TREASURE"
                                menu.state = "TREASURE_MENU"
                            elif act_id == "OPEN_INDEX":
                                treasure_menu.show_hub = False
                                treasure_menu.selected_enemy_detail = None
                                treasure_menu.sub_page = "INDEX"
                                menu.state = "TREASURE_MENU"
                            elif act_id == "OPEN_ACHIEVEMENT":
                                treasure_menu.show_hub = False
                                treasure_menu.sub_page = "ACHIEVEMENT"
                                menu.state = "TREASURE_MENU"
                            elif act_id == "OPEN_NEWS":
                                treasure_menu.show_hub = False
                                treasure_menu.sub_page = "NEWS"
                                menu.state = "TREASURE_MENU"
                            elif act_id == "OPEN_SETTINGS":
                                treasure_menu.show_hub = False
                                menu.show_settings = True
                            elif act_id == "CLOSE_MENU":
                                treasure_menu.show_hub = False
                elif menu.state == "TREASURE_MENU":
                    if getattr(treasure_menu, "selected_enemy_detail", None) is not None:
                        treasure_menu.selected_enemy_detail = None
                        continue
                    for act, val, rect in tr_sub_btns:
                        if rect.collidepoint(mouse_pos):
                            if act == "IDX_OPEN_DETAIL":
                                treasure_menu.selected_enemy_detail = val
                            elif act == "IDX_CLOSE_DETAIL":
                                treasure_menu.selected_enemy_detail = None
                            elif act == "TR_TAB":
                                treasure_menu.treasure_tab = val
                            elif act == "REL_WORLD":
                                treasure_menu.relic_world_tab = val
                            elif act == "OPEN_ONE_TR":
                                treasure_menu.open_treasure(val, menu)
                                sound_sys.play_sfx("HONOR")
                            elif act == "OPEN_ALL_TR":
                                treasure_menu.open_all_treasures(menu)
                                sound_sys.play_sfx("HONOR")
                            elif act == "IDX_PREV":
                                treasure_menu.selected_enemy_detail = None
                                treasure_menu.index_page = max(0, treasure_menu.index_page - 1)
                            elif act == "IDX_NEXT":
                                treasure_menu.selected_enemy_detail = None
                                treasure_menu.index_page += 1
                            elif act == "BACK_LOBBY":
                                treasure_menu.selected_enemy_detail = None
                                treasure_menu.sub_page = None
                                menu.state = "LOBBY"
                            save_all_progress(menu, cards, items, sub_skills, stages, minions, quests, treasure_menu, shop, upgrade_tree, orbs)
                elif menu.state == "SHOP":
                    for act, val, rect in shop_btns:
                        if rect.collidepoint(mouse_pos):
                            if act in ("BACK_LOBBY", "BACK"):
                                shop.redeem_focused = False
                                menu.state = "LOBBY"
                            else:
                                shop.handle_action(act, val, menu, cards, items, minions, treasure_menu, orbs)
                            save_all_progress(menu, cards, items, sub_skills, stages, minions, quests, treasure_menu, shop, upgrade_tree, orbs)
# ================= main.py (ส่วนที่ 17 / 25) =================
                elif menu.state == "MAP":
                    if getattr(stages, "show_stage_enemies_popup", False):
                        stages.show_stage_enemies_popup = False
                        continue
                    for act, val, rect in map_btns:
                        if rect.collidepoint(mouse_pos):
                            if act == "CLOSE_STAGE_POPUP":
                                stages.show_stage_enemies_popup = False
                            elif act == "CYCLE_DIFFICULTY":
                                next_d = (balance_patch.CURRENT_DIFFICULTY % 6) + 1
                                balance_patch.set_difficulty_level(next_d)
                            elif act == "MAP_PAGE":
                                stages.map_page = val
                                stages.show_stage_enemies_popup = False
                            elif act == "SELECT_WORLD":
                                stages.selected_world = val
                                stages.map_page = 0
                                stages.show_stage_enemies_popup = False
                            elif act == "SELECT_STAGE":
                                if stages.selected_stage == val:
                                    stages.show_stage_enemies_popup = True
                                else:
                                    stages.selected_stage = val
                                    stages.show_stage_enemies_popup = False
                            elif act == "START_STAGE":
                                menu.training_mode = False
                                stages.show_stage_enemies_popup = False
                                stages.selected_stage = val
                                wave_configs = STAGE_CONFIGS[stages.selected_stage]["waves"]
                                player = create_hero(menu, w // 2, h // 2)
                                enemies.clear()
                                damage_texts.clear()
                                active_minions = minions.spawn_active_minions(w // 2, h // 2, orbs)
                                minion_bullets.clear()
                                wave = 1
                                wave_spawned = 0
                                wave_banner_timer = 2.0
                                quests.record_event("game_start", 1)
                                shop.record_pass_event("game_start", 1)
                                menu.state = "PLAYING"
                            elif act == "BACK":
                                stages.show_stage_enemies_popup = False
                                menu.state = "LOBBY"
                            save_all_progress(menu, cards, items, sub_skills, stages, minions, quests, treasure_menu, shop, upgrade_tree, orbs)
                elif menu.state == "MINION":
                    for act, val, rect in minion_btns:
                        if rect.collidepoint(mouse_pos):
                            if act == "OPEN_MINION_ORB":
                                m_id, m_lv = val
                                orb_ui.open_for_minion(m_id, m_lv)
                                break
                            elif act == "UPGRADE_MINION":
                                old_lv = minions.owned.get(val, {}).get("lv", 0)
                                minions.upgrade_minion(val, menu)
                                if minions.owned.get(val, {}).get("lv", 0) > old_lv:
                                    quests.record_event("upgrade", 1)
                                    shop.record_pass_event("upgrade", 1)
                            elif act == "BACK":
                                menu.state = "LOBBY"
                            else:
                                minions.handle_ui_action(act, val)
                                if getattr(menu, "tutorial_step", 22) == 12 and len(minions.equipped) > 0:
                                    menu.tutorial_step = 13
                            save_all_progress(menu, cards, items, sub_skills, stages, minions, quests, treasure_menu, shop, upgrade_tree, orbs)
                elif menu.state == "QUEST":
                    if not getattr(quests, "drag_moved", False):
                        for act, val, rect in quest_btns:
                            if rect.collidepoint(mouse_pos):
                                if act == "TAB_QUEST":
                                    quests.active_tab = val
                                    quests.scroll_y = 0.0
                                elif act == "CLAIM_QUEST":
                                    quests.claim_reward(val, menu, minions, orbs, cards, items)
                                    sound_sys.play_sfx("QUEST")
                                elif act == "BACK":
                                    menu.state = "LOBBY"
                                save_all_progress(menu, cards, items, sub_skills, stages, minions, quests, treasure_menu, shop, upgrade_tree, orbs)
                elif menu.state == "GACHA":
                    for act, rect in gacha_btns:
                        if rect.collidepoint(mouse_pos):
                            if act == "ROLL_CARD_1":
                                _trigger_roulette_gacha(menu, cards, "CARD", 1, 250, False, quests, gacha_roulette)
                            elif act == "ROLL_CARD_10":
                                _trigger_roulette_gacha(menu, cards, "CARD", 10, 2250, False, quests, gacha_roulette)
                            elif act == "ROLL_ITEM_1":
                                _trigger_roulette_gacha(menu, items, "ITEM", 1, 150, False, quests, gacha_roulette)
                            elif act == "ROLL_ITEM_10":
                                _trigger_roulette_gacha(menu, items, "ITEM", 10, 1350, False, quests, gacha_roulette)
                            elif act == "ROLL_MINION_1":
                                _trigger_roulette_gacha(menu, minions, "MINION", 1, 200, False, quests, gacha_roulette)
                            elif act == "ROLL_MINION_10":
                                _trigger_roulette_gacha(menu, minions, "MINION", 10, 1800, False, quests, gacha_roulette)
                            elif act == "ROLL_GOLD_10":
                                _trigger_roulette_gacha(menu, items, "ITEM", 10, 90000, True, quests, gacha_roulette)
                            elif act in ("ROLL_ORB_1", "ROLL_ORB_10"):
                                count = 1 if act == "ROLL_ORB_1" else 10
                                cost = 150 if count == 1 else 1350
                                if menu.diamonds >= cost:
                                    menu.diamonds -= cost
                                    won_items = []
                                    rank_to_rarity = {1: "Common", 2: "Rare", 3: "Epic", 4: "Legendary", 5: "Mythic"}
                                    for _ in range(count):
                                        orb_obj, ref_gold = orbs.roll_gacha_orb()
                                        if ref_gold > 0:
                                            menu.gold += ref_gold
                                            won_items.append({"name": f"ลูกแก้วซ้ำ +{ref_gold}G", "rarity": "Rare",
                                                              "color": (255, 215, 70)})
                                        else:
                                            rar = "Epic" if orb_obj.orb_type in ("stun", "slow", "weaken",
                                                                                 "knockback") else rank_to_rarity.get(
                                                orb_obj.rank, "Common")
                                            won_items.append({"name": orb_obj.get_display_name(), "rarity": rar,
                                                              "color": (0, 235, 220)})
                                    pool_items = list(won_items) + [
                                        {"name": "ลูกแก้วโจมตีเผ่า", "rarity": "Common", "color": (235, 75, 75)},
                                        {"name": "ลูกแก้วพลังชีวิตถาวร", "rarity": "Rare", "color": (75, 225, 150)},
                                        {"name": "ลูกแก้วลดดาเมจเผ่า", "rarity": "Epic", "color": (80, 170, 255)},
                                        {"name": "ลูกแก้วสตั๊นเผ่า", "rarity": "Legendary", "color": (255, 225, 100)},
                                        {"name": "ลูกแก้วสโลว์เผ่า", "rarity": "Mythic", "color": (160, 235, 255)},
                                    ]
                                    gacha_roulette.start_spin("สุ่มลูกแก้วพลัง (ORB)", pool_items, won_items)
                                    quests.record_event("gacha", count)
                                    shop.record_pass_event("gacha", count)
                            elif act == "BACK":
                                menu.state = "LOBBY"

                            t_st = getattr(menu, "tutorial_step", 22)
                            if t_st == 7 and act in ("ROLL_CARD_1", "ROLL_CARD_10"):
                                menu.tutorial_step = 8
                            elif t_st == 11 and act in ("ROLL_MINION_1", "ROLL_MINION_10", "ROLL_ORB_1", "ROLL_ORB_10"):
                                menu.tutorial_step = 12
                            elif t_st == 15 and act in ("ROLL_ITEM_1", "ROLL_ITEM_10", "ROLL_GOLD_10"):
                                menu.tutorial_step = 16

                        save_all_progress(menu, cards, items, sub_skills, stages, minions, quests, treasure_menu, shop, upgrade_tree, orbs)
# ================= main.py (ส่วนที่ 18 / 25) =================
                elif menu.state == "ITEM":
                    for act, val, rect in item_btns:
                        if rect.collidepoint(mouse_pos):
                            if act == "SLOT":
                                items.selected_slot = val
                            elif act == "PICK_ITEM":
                                items.selected_item_id = val
                            elif act == "EQUIP_ITEM":
                                items.toggle_equip(val)
                                if getattr(menu, "tutorial_step", 22) == 16 and any(items.equipped.values()):
                                    menu.tutorial_step = 17
                            elif act in ("CRAFT_ITEM", "UPGRADE_ITEM"):
                                items.craft_or_upgrade(val, menu)
                                if getattr(menu, "tutorial_step", 22) == 16:
                                    menu.tutorial_step = 17
                                quests.record_event("upgrade", 1)
                                shop.record_pass_event("upgrade", 1)
                            elif act == "BACK":
                                menu.state = "LOBBY"
                            save_all_progress(menu, cards, items, sub_skills, stages, minions, quests, treasure_menu, shop, upgrade_tree, orbs)
                elif menu.state == "INVENTORY":
                    for act, val, rect in inv_btns:
                        if rect.collidepoint(mouse_pos):
                            clean_val = next(iter(val)) if isinstance(val, (list, tuple)) and len(val) > 0 else val
                            if act == "TAB":
                                inventory.active_tab = clean_val
                                inventory.page = 0
                                inventory.selected_key = None
                            elif act == "PICK":
                                inventory.selected_key = clean_val
                            elif act == "PREV":
                                inventory.page = max(0, inventory.page - 1)
                            elif act == "NEXT":
                                inventory.page += 1
                            elif act == "UP_CARD":
                                if cards.upgrade_card(clean_val, menu):
                                    quests.record_event("upgrade", 1)
                                    shop.record_pass_event("upgrade", 1)
                            elif act == "CRAFT_ITEM":
                                items.craft_or_upgrade(clean_val, menu)
                                quests.record_event("upgrade", 1)
                                shop.record_pass_event("upgrade", 1)
                            elif act == "EQUIP_ITEM":
                                items.toggle_equip(clean_val)
                            elif act == "BACK":
                                menu.state = "LOBBY"
                            save_all_progress(menu, cards, items, sub_skills, stages, minions, quests, treasure_menu, shop, upgrade_tree, orbs)
                elif menu.state == "HERO_SELECT":
                    for btn_id, rect in hero_btns:
                        if rect.collidepoint(mouse_pos):
                            if btn_id == "ORB_MENU":
                                h_idx = HERO_ORB_INDEX_MAP.get(menu.selected_hero, 0)
                                orb_ui.open_for_hero(h_idx)
                                break
                            elif btn_id.startswith("PICK_"):
                                menu.selected_hero = btn_id.replace("PICK_", "")
                                save_all_progress(menu, cards, items, sub_skills, stages, minions, quests, treasure_menu, shop, upgrade_tree, orbs)
                            elif btn_id == "BACK":
                                save_all_progress(menu, cards, items, sub_skills, stages, minions, quests, treasure_menu, shop, upgrade_tree, orbs)
                                if getattr(menu, "from_pvp", False):
                                    menu.from_pvp = False
                                    menu.state = "PVP_LOBBY"
                                else:
                                    menu.state = "LOBBY"
                elif menu.state == "CARD":
                    for action, cid, rect in card_btns:
                        if rect.collidepoint(mouse_pos):
                            clean_cid = next(iter(cid)) if isinstance(cid, (list, tuple)) and len(cid) > 0 else cid
                            if action == "FILTER":
                                cards.filter_rarity = clean_cid
                                cards.page = 0
                            elif action == "SELECT":
                                cards.selected_card_id = clean_cid
                            elif action in ("EQUIP", "UNEQUIP"):
                                cards.toggle_equip(clean_cid)
                                if getattr(menu, "tutorial_step", 22) == 8 and len(cards.equipped) > 0:
                                    menu.tutorial_step = 9
                            elif action == "UPGRADE_CARD":
                                if cards.upgrade_card(clean_cid, menu):
                                    quests.record_event("upgrade", 1)
                                    shop.record_pass_event("upgrade", 1)
                            elif action == "PREV_PAGE":
                                cards.page = max(0, cards.page - 1)
                            elif action == "NEXT_PAGE":
                                cards.page += 1
                            elif action == "BACK":
                                menu.state = "LOBBY"
                            save_all_progress(menu, cards, items, sub_skills, stages, minions, quests, treasure_menu, shop, upgrade_tree, orbs)
                elif menu.state == "SUB_SKILL":
                    for act, val, rect in sub_btns:
                        if rect.collidepoint(mouse_pos):
                            if act == "PICK_SUB":
                                sub_skills.selected_id = val
                            elif act == "TOGGLE_SUB":
                                sub_skills.toggle_equip(val)
                                if getattr(menu, "tutorial_step", 22) == 19 and len(sub_skills.equipped) > 0:
                                    menu.tutorial_step = 20
                            elif act == "BACK":
                                menu.state = "LOBBY"
                            save_all_progress(menu, cards, items, sub_skills, stages, minions, quests, treasure_menu, shop, upgrade_tree, orbs)
# ================= main.py (ส่วนที่ 19 / 25) =================
                elif menu.state == "UPGRADE":
                    for btn_id, rect in upgrade_btns:
                        if rect.collidepoint(mouse_pos):
                            if btn_id == "BACK":
                                menu.state = "LOBBY"
                            elif upgrade_tree.handle_upgrade_click(btn_id, menu):
                                if getattr(menu, "tutorial_step", 22) == 18:
                                    menu.tutorial_step = 19
                                sound_sys.play_sfx("UPGRADE")
                                quests.record_event("upgrade", 1)
                                shop.record_pass_event("upgrade", 1)
                                save_all_progress(menu, cards, items, sub_skills, stages, minions, quests,
                                                  treasure_menu, shop, upgrade_tree, orbs)
                # ================= main.py (ส่วนที่ 20 / 25) =================
                elif menu.state in ("GAMEOVER", "VICTORY"):
                    for btn_id, _, rect, _ in gameover_btns:
                        if rect.collidepoint(mouse_pos):
                            save_all_progress(menu, cards, items, sub_skills, stages, minions, quests,
                                              treasure_menu, shop, upgrade_tree, orbs)
                            if btn_id == "RETRY":
                                menu.training_mode = False
                                wave_configs = STAGE_CONFIGS[stages.selected_stage]["waves"]
                                player = create_hero(menu, w // 2, h // 2)
                                enemies.clear()
                                damage_texts.clear()
                                active_minions = minions.spawn_active_minions(w // 2, h // 2, orbs)
                                minion_bullets.clear()
                                wave = 1
                                wave_spawned = 0
                                wave_banner_timer = 2.0
                                quests.record_event("game_start", 1)
                                shop.record_pass_event("game_start", 1)
                                if getattr(menu, "tutorial_step", 22) in (2, 3, 4):
                                    _spawn_training_dummy(w, h, enemies)
                                menu.state = "PLAYING"
                            elif btn_id == "LOBBY":
                                menu.state = "LOBBY"
                elif menu.state == "LOBBY":
                    for label, rect, _ in lobby_btns:
                        if rect.collidepoint(mouse_pos):
                            if not menu.is_lobby_action_unlocked(label):
                                continue
                            if label == "PLAY":
                                st_map = {1: 1, 5: 1, 9: 2, 13: 3, 17: 4, 20: 5, 21: 5}
                                t_st = getattr(menu, "tutorial_step", 22)
                                if t_st in st_map:
                                    stages.selected_stage = st_map[t_st]
                                    if t_st == 1:
                                        menu.tutorial_step = 2
                                        tut_walk_dist, tut_atk_hits = 0.0, 0
                                        tut_s1_used = tut_s2_used = tut_s3_used = False
                                    elif t_st in (9, 13, 17, 20):
                                        menu.tutorial_step = t_st + 1
                                menu.training_mode = False
                                wave_configs = STAGE_CONFIGS[stages.selected_stage]["waves"]
                                player = create_hero(menu, w // 2, h // 2)
                                enemies.clear()
                                damage_texts.clear()
                                active_minions = minions.spawn_active_minions(w // 2, h // 2, orbs)
                                minion_bullets.clear()
                                wave = 1
                                wave_spawned = 0
                                wave_banner_timer = 2.0
                                quests.record_event("game_start", 1)
                                shop.record_pass_event("game_start", 1)
                                if getattr(menu, "tutorial_step", 22) in (2, 3, 4):
                                    _spawn_training_dummy(w, h, enemies)
                                menu.state = "PLAYING"
                            elif label == "TRAINING":
                                menu.training_mode = True
                                train_total_dmg = 0.0
                                train_reset_timer = 0.0
                                train_combat_time = 0.0
                                player = create_hero(menu, w * 0.35, h * 0.5)
                                enemies.clear()
                                damage_texts.clear()
                                active_minions = minions.spawn_active_minions(w * 0.35, h * 0.5, orbs)
                                minion_bullets.clear()
                                _spawn_training_dummy(w, h, enemies)
                                wave = 1
                                wave_spawned = 999
                                wave_banner_timer = 0.0
                                menu.state = "PLAYING"
                            elif label == "MENU_HUB":
                                treasure_menu.show_hub = True
                            elif label == "LOBBY_EVENT":
                                menu.show_event_popup = True
                            elif label == "LOBBY_MAIL":
                                menu.show_mail_popup = True
                            elif label == "SHOP_MENU":
                                shop.check_daily_resets()
                                menu.state = "SHOP"
                            elif label == "MAP_MENU":
                                stages.selected_world = stages.get_world_of_stage(stages.selected_stage)
                                stages.map_page = ((stages.selected_stage - 1) % 50) // 10
                                stages.show_stage_enemies_popup = False
                                menu.state = "MAP"
                            elif label == "ORB_MENU":
                                h_idx = HERO_ORB_INDEX_MAP.get(menu.selected_hero, 0)
                                orb_ui.open_for_hero(h_idx)
                            elif label == "MINION_MENU":
                                menu.state = "MINION"
                            elif label == "QUEST_MENU":
                                quests.check_resets()
                                menu.state = "QUEST"
                            elif label == "GACHA_MENU":
                                if getattr(menu, "tutorial_step", 22) in (6, 10, 14):
                                    menu.tutorial_step += 1
                                menu.state = "GACHA"
                            elif label == "CARD_MENU":
                                menu.state = "CARD"
                            elif label == "INVENTORY_MENU":
                                menu.state = "INVENTORY"
                            elif label == "ITEM_MENU":
                                menu.state = "ITEM"
                            elif label == "HERO":
                                menu.state = "HERO_SELECT"
                            elif label == "UPGRADE":
                                menu.state = "UPGRADE"
                            elif label == "SUB_SKILL_MENU":
                                menu.state = "SUB_SKILL"
                            elif label == "PVP_MENU":
                                menu.show_event_popup = True
                            elif label == "EXIT":
                                save_all_progress(menu, cards, items, sub_skills, stages, minions, quests,
                                                  treasure_menu, shop, upgrade_tree, orbs)
                                running = False
                elif menu.state == "PVP_LOBBY":
                    pvp_ip_focused = False
                    for act, rect in pvp_btns:
                        if rect.collidepoint(mouse_pos):
                            if act == "PVP_HOST":
                                pvp_net.start_host()
                            elif act == "PVP_IP_BOX":
                                pvp_ip_focused = True
                            elif act == "PVP_JOIN":
                                pvp_net.join_host(pvp_ip_input)
                            elif act == "PVP_PICK_HERO":
                                menu.state = "HERO_SELECT"
                            elif act == "PVP_READY":
                                pvp_my_ready = not pvp_my_ready
                            elif act == "PVP_START" and pvp_net.is_host:
                                pvp_net.send_lobby_info(menu.selected_hero, True, True)
                                pvp_p1 = _create_pvp_hero(menu.selected_hero, w * 0.2, h * 0.5)
                                pvp_p2 = _create_pvp_hero(pvp_net.remote_hero, w * 0.8, h * 0.5)
                                damage_texts.clear()
                                pvp_winner_text = ""
                                menu.state = "PVP_PLAYING"
                            elif act == "PVP_BACK":
                                pvp_net.close()
                                menu.from_pvp = False
                                menu.state = "LOBBY"
                elif menu.state == "PVP_PLAYING":
                    if getattr(mobile_ui, "aim_active", False) or mobile_ui.joy_touch_id is not None or mobile_ui.aa_pressed:
                        pass
                    elif pvp_p1 and pvp_p2 and not pvp_winner_text:
                        my_h = pvp_p1 if pvp_net.is_host else pvp_p2
                        if any(getattr(my_h, t, 0.0) > 0 for t in ("stun_timer", "freeze_timer", "knockup_timer")):
                            my_h.active_aim_key = None
                            continue
                        opp_h = pvp_p2 if pvp_net.is_host else pvp_p1

                        if getattr(my_h, "active_aim_key", None) is not None:
                            cast_k = my_h.active_aim_key
                            my_h.active_aim_key = None
                            _sv = menu.selected_hero
                            menu.selected_hero = my_h.__class__.__name__.upper()
                            t_pt = get_smart_aim_pos(my_h, [opp_h], mouse_pos, cast_k)
                            menu.selected_hero = _sv
                            if pvp_net.is_host:
                                trigger_hero_skill(cast_k, pvp_p1, [pvp_p2], damage_texts, t_pt)
                                pvp_host_visual_acts.append([cast_k, int(t_pt[0]), int(t_pt[1])])
                            else:
                                pvp_client_actions.append(f"POS_{cast_k}_{int(t_pt[0])}_{int(t_pt[1])}")
                        else:
                            if pvp_net.is_host:
                                force_basic_attack(pvp_p1, [pvp_p2], damage_texts, mouse_pos)
                                pvp_host_visual_acts.append(["AA", int(mouse_pos[0]), int(mouse_pos[1])])
                            else:
                                pvp_client_actions.append("AA")

                elif menu.state == "PLAYING":
                    if getattr(menu, "tutorial_step", 22) < 22 and tut_skip_btn and tut_skip_btn.collidepoint(mouse_pos):
                        sound_sys.play_sfx("MENU")
                        menu.tutorial_step = 22
                        enemies[:] = [e for e in enemies if not getattr(e, "is_training_dummy", False)]
                        wave = 1
                        wave_spawned = 0
                        wave_banner_timer = 2.0
                        save_all_progress(menu, cards, items, sub_skills, stages, minions, quests, treasure_menu, shop, upgrade_tree, orbs)
                    elif getattr(mobile_ui, "aim_active", False) or mobile_ui.joy_touch_id is not None or mobile_ui.aa_pressed:
                        pass
                    elif ingame_spd_btn and ingame_spd_btn.collidepoint(mouse_pos):
                        max_s = shop.get_max_game_speed()
                        cur_s = getattr(shop, "game_speed", 1)
                        shop.game_speed = 1 if cur_s >= max_s else (cur_s + 1)
                    elif ingame_set_btn and ingame_set_btn.collidepoint(mouse_pos):
                        menu.show_settings = True
                    elif ingame_sur_btn and ingame_sur_btn.collidepoint(mouse_pos):
                        save_all_progress(menu, cards, items, sub_skills, stages, minions, quests, treasure_menu, shop, upgrade_tree, orbs)
                        menu.state = "LOBBY"
                    elif getattr(player, "active_aim_key", None) is not None:
                        cast_k = player.active_aim_key
                        if getattr(menu, "tutorial_step", 22) == 4:
                            if cast_k == "Z":
                                tut_s1_used = True
                            elif cast_k == "X":
                                tut_s2_used = True
                            elif cast_k == "C":
                                tut_s3_used = True
                        target_pt = get_smart_aim_pos(player, enemies, mouse_pos, cast_k)
                        player.active_aim_key = None
                        trigger_hero_skill(cast_k, player, enemies, damage_texts, target_pt)
                    else:
                        if getattr(menu, "tutorial_step", 22) == 3:
                            tut_atk_hits += 1
                        force_basic_attack(player, enemies, damage_texts, mouse_pos)
        # ================= main.py (ส่วนที่ 21 / 25) =================
        if menu.state == "PLAYING" and not menu.show_settings:
            keys = pygame.key.get_pressed()
            ist = getattr(player, "item_stats", items.get_total_stats())
            c_stats = cards.get_equipped_stats()
            rel = treasure_menu.get_relic_bonuses()

            player.ep = min(player.max_ep, player.ep + (menu.get_ep_regen_bonus() + ist.get("ep_regen", 0.0)) * dt)
            total_hp_reg = menu.get_hp_regen_bonus() + ist.get("hp_regen", 0.0) + rel.get("hp_regen", 0.0)
            if total_hp_reg > 0 and player.hp < player.max_hp:
                player.hp = min(player.max_hp, player.hp + total_hp_reg * dt)

            total_cdr = min(0.70, ist.get("cdr", 0.0) + c_stats.get("cdr", 0.0) + getattr(menu, "get_tree_cdr_bonus", lambda: 0.0)() + rel.get("cdr", 0.0))
            if total_cdr > 0:
                for cd_attr in ("s1_cd", "s2_cd", "s3_cd", "s4_cd"):
                    c_val = getattr(player, cd_attr, 0.0)
                    if c_val > 0:
                        setattr(player, cd_attr, max(0.0, c_val - total_cdr * dt))

            total_tenacity = ist.get("status_resist_pct", 0.0) + getattr(menu, "get_tree_tenacity_bonus", lambda: 0.0)()
            if total_tenacity > 0:
                for st_attr in ("stun_timer", "slow_timer", "freeze_timer", "silence_timer", "sluggish_timer"):
                    st_val = getattr(player, st_attr, 0.0)
                    if st_val > 0:
                        setattr(player, st_attr, max(0.0, st_val - total_tenacity * dt))

            if getattr(player, "stun_immune_timer", 0.0) > 0:
                player.stun_immune_timer = max(0.0, player.stun_immune_timer - dt)
            if getattr(player, "slow_immune_timer", 0.0) > 0:
                player.slow_immune_timer = max(0.0, player.slow_immune_timer - dt)

            for t_attr in ("freeze_timer", "freeze_immune_timer", "knockup_timer", "knockup_immune_timer",
                           "silence_timer", "silence_immune_timer", "armor_shred_timer", "weaken_timer",
                           "sluggish_timer", "warp_immune_timer", "aku_beam_immune_timer"):
                if getattr(player, t_attr, 0.0) > 0:
                    setattr(player, t_attr, max(0.0, getattr(player, t_attr) - dt))

            if getattr(player, "poison_timer", 0.0) > 0:
                player.poison_timer = max(0.0, player.poison_timer - dt)
                p_dps = getattr(player, "poison_dps", 0.0)
                if p_dps > 0:
                    player.hp = max(1.0, player.hp - p_dps * dt)

            if getattr(player, "stun_timer", 0.0) > 0:
                player.stun_timer = max(0.0, player.stun_timer - dt)
            if getattr(player, "slow_timer", 0.0) > 0:
                player.slow_timer = max(0.0, player.slow_timer - dt)

            is_frozen = getattr(player, "freeze_timer", 0.0) > 0
            is_stunned = getattr(player, "stun_timer", 0.0) > 0

            jx, jy = mobile_ui.joy_vec
            if not is_frozen and (jx != 0.0 or jy != 0.0):
                player.last_move_dir = (jx, jy)
                raw_spd = getattr(player, "speed", 220.0)
                spd_px = (raw_spd * SCALE) if raw_spd < 60 else raw_spd
                spd_px = min(540.0, spd_px)
                if is_stunned:
                    spd_px *= 0.04
                elif getattr(player, "slow_timer", 0) > 0:
                    spd_px *= 0.50
                if getattr(player, "sluggish_timer", 0) > 0:
                    spd_px *= (1.0 - getattr(player, "sluggish_pct", 0.25))
                player.x = max(player.radius, min(w - player.radius, player.x + jx * spd_px * dt))
                player.y = max(player.radius, min(h - player.radius, player.y + jy * spd_px * dt))
# ================= main.py (ส่วนที่ 22 / 25) =================
            prev_enemy_state = {
                id(e): (
                    e.hp,
                    getattr(e, "stun_timer", 0.0),
                    getattr(e, "slow_timer", 0.0),
                    getattr(e, "burn_timer", 0.0),
                )
                for e in enemies
            }

            aa_trig_timer = getattr(player, "_mobile_aa_timer", 0.0)
            if aa_trig_timer > 0:
                player._mobile_aa_timer = max(0.0, aa_trig_timer - dt)

            eff_mouse_pos = mouse_pos
            if getattr(mobile_ui, "aim_active", False) and getattr(mobile_ui, "aim_key", None):
                eff_mouse_pos = mobile_ui._compute_world_target(
                    player, menu.selected_hero, mobile_ui.aim_key, mobile_ui.aim_drag_vec
                )
                player.last_mouse_pos = eff_mouse_pos
            elif aa_trig_timer > 0:
                eff_mouse_pos = get_smart_aim_pos(player, enemies, (player.x, player.y), "Z")
                player.last_mouse_pos = eff_mouse_pos

            class _KeyProxy:
                def __init__(self, base_keys, force_space, lock_move):
                    self._base = base_keys
                    self._force_space = force_space
                    self._lock_move = lock_move
                def __getitem__(self, k):
                    if self._lock_move and k in (
                        pygame.K_w, pygame.K_a, pygame.K_s, pygame.K_d,
                        pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT
                    ):
                        return False
                    if self._force_space and k == pygame.K_SPACE:
                        return True
                    return self._base[k]

            eff_keys = _KeyProxy(keys, aa_trig_timer > 0 and not is_frozen, is_frozen)

            orig_get_pressed = pygame.mouse.get_pressed
            if aa_trig_timer > 0 and not is_frozen:
                pygame.mouse.get_pressed = lambda num_buttons=3: (True, False, False) if num_buttons == 3 else (True, False, False, False, False)

            import enemy_system as _es
            _es.ACTIVE_DAMAGE_TEXTS = damage_texts
            # เช็กว่ามีการกดใช้สกิลในเฟรมนี้หรือไม่ (ถ้าไม่มี ให้ลูกธนู/กระสุนธรรมดานับเป็น Basic Attack)
            if not getattr(player, "_skill_cast_this_frame", False):
                player._is_basic_attack = True
            player._skill_cast_this_frame = False

            prev_px, prev_py = player.x, player.y
            dt_len_before_update = len(damage_texts)
            try:
                player._cached_enemies = enemies
                player._cached_minions = active_minions
                player._cached_damage_texts = damage_texts
                player._screen_size = (w, h)
                player.update(dt, eff_keys, eff_mouse_pos, enemies, damage_texts)

            finally:
                pygame.mouse.get_pressed = orig_get_pressed

            is_dashing = any(getattr(player, f, False) for f in
                             ("is_dashing", "dashing", "s1_dashing", "s2_dashing", "s3_dashing", "s4_dashing",
                              "is_leaping"))
            if not is_dashing and dt > 0:
                move_dist = math.hypot(player.x - prev_px, player.y - prev_py)
                max_walk_spd = 360.0
                max_step = max_walk_spd * dt
                if move_dist > max_step and move_dist < 160.0:
                    ratio = max_step / move_dist
                    player.x = prev_px + (player.x - prev_px) * ratio
                    player.y = prev_py + (player.y - prev_py) * ratio

            if getattr(menu, "tutorial_step", 22) == 2:
                tut_walk_dist += math.hypot(player.x - prev_px, player.y - prev_py)
            apply_cards_to_game(player, enemies, c_stats, dt, damage_texts)
            if getattr(player, "_bonus_gold_drop", 0) > 0:
                menu.gold += int(player._bonus_gold_drop * shop.get_gold_mult() * balance_patch.get_diff_gold_mult())
                player._bonus_gold_drop = 0
# ================= main.py (ส่วนที่ 23 / 25) =================
            lifesteal_pct = ist.get("lifesteal", 0.0) + getattr(menu, "get_tree_lifesteal_bonus", lambda: 0.0)() + rel.get("lifesteal", 0.0)
            inflict_mult = 1.0 + ist.get("status_inflict_pct", 0.0)

            flat_atk_bonus = (
                menu.get_flat_dmg_bonus()
                + ist.get("phys_atk", 0.0) + ist.get("mag_atk", 0.0) + ist.get("armor_pen_flat", 0.0)
                + c_stats.get("phys_atk", 0.0) + c_stats.get("mag_atk", 0.0)
            )
            pct_bonus = (
                ist.get("dmg_pct", 0.0) + ist.get("phys_pct", 0.0) + ist.get("mag_pct", 0.0)
                + ist.get("armor_pen_pct", 0.0) + ist.get("mag_pen_pct", 0.0)
                + c_stats.get("dmg_pct", 0.0) + c_stats.get("mag_pct", 0.0) + c_stats.get("pen_pct", 0.0)
                + getattr(menu, "get_tree_pen_bonus", lambda: 0.0)()
                + rel.get("dmg_pct", 0.0) + rel.get("pen_pct", 0.0)
            )
            crit_chance = menu.get_crit_bonus() + ist.get("crit_rate", 0.0) + c_stats.get("crit_rate", 0.0) + rel.get("crit_rate", 0.0)
            crit_mult = 1.0 + ist.get("crit_dmg", 0.0) + c_stats.get("crit_dmg", 0.0) + getattr(menu, "get_tree_crit_dmg_bonus", lambda: 0.0)() + rel.get("crit_dmg", 0.0)

            for e in enemies:
                old_data = prev_enemy_state.get(id(e))
                is_aura_dmg = getattr(e, "_aura_hit_frame", False)
                card_extra = getattr(e, "_card_extra_dmg", 0.0)
                e._aura_hit_frame = False
                e._card_extra_dmg = 0.0

                if old_data is not None:
                    old_hp, old_stun, old_slow, old_burn = old_data
                    raw_hit_dmg = (old_hp - e.hp) - card_extra
                    if raw_hit_dmg > 0.5 and not is_aura_dmg:
                        sound_sys.play_sfx("HIT")
                        is_aa_now = getattr(player, "_is_basic_attack", False) or (
                                getattr(player, "_mobile_aa_timer", 0.0) > 0)
                        if menu.show_damage_text and len(damage_texts) == dt_len_before_update:
                            if is_aa_now:
                                damage_texts.append(
                                    DamageText(e.x, e.y - e.radius - 10, raw_hit_dmg, color=WHITE)
                                )
                            elif type(player).__name__ == "SoulLinker":
                                damage_texts.append(
                                    DamageText(e.x, e.y - e.radius - 14, raw_hit_dmg, color=PURPLE)
                                )
                        prev_orb_stun = getattr(e, "stun_timer", 0.0)
                        prev_orb_slow = getattr(e, "slow_timer", 0.0)
                        prev_orb_kb = getattr(e, "kb_timer", 0.0)
                        orb_adjusted_dmg = apply_unit_orb_attack_effects(player, e, raw_hit_dmg, is_aa_now)
                        orb_bonus_dmg = max(0.0, orb_adjusted_dmg - raw_hit_dmg)
                        if orb_bonus_dmg > 0:
                            e.hp -= orb_bonus_dmg
                        # กระตุ้นแอนิเมชัน ล็อกการเดินศัตรู และเด้งป้ายแจ้งเตือนทันทีเมื่อลูกแก้วทำงาน
                        if getattr(e, "stun_timer", 0.0) > prev_orb_stun:
                            e.stun_immune_timer = 0.0
                            if hasattr(e, "apply_stun"):
                                e.apply_stun(e.stun_timer)
                            if menu.show_damage_text:
                                damage_texts.append(DamageText(e.x, e.y - e.radius - 32, 0, color=YELLOW))
                                damage_texts[-1].draw = lambda surf, tx=e.x, ty=e.y - e.radius - 34: surf.blit(font_sm.render("ORB STUN!", True, YELLOW), (int(tx - 35), int(ty)))
                        if getattr(e, "slow_timer", 0.0) > prev_orb_slow:
                            e.slow_immune_timer = 0.0
                            if hasattr(e, "apply_slow"):
                                e.apply_slow(e.slow_timer)
                            if menu.show_damage_text:
                                damage_texts.append(DamageText(e.x, e.y - e.radius - 32, 0, color=CYAN))
                                damage_texts[-1].draw = lambda surf, tx=e.x - 35, ty=e.y - e.radius - 34: surf.blit(font_sm.render("ORB SLOW!", True, CYAN), (int(tx), int(ty)))
                        if getattr(e, "kb_timer", 0.0) > prev_orb_kb:
                            e.knockback_timer = max(getattr(e, "knockback_timer", 0.0), 0.35)
                            if menu.show_damage_text:
                                damage_texts.append(DamageText(e.x, e.y - e.radius - 32, 0, color=ORANGE))
                                damage_texts[-1].draw = lambda surf, tx=e.x - 42, ty=e.y - e.radius - 34: surf.blit(font_sm.render("KNOCKBACK!", True, ORANGE), (int(tx), int(ty)))

                        extra_dmg = (raw_hit_dmg * pct_bonus) + flat_atk_bonus
                        is_bonus_crit = False
                        if crit_chance > 0 and random.random() < min(1.0, crit_chance):
                            is_bonus_crit = True
                            extra_dmg = (raw_hit_dmg + extra_dmg) * crit_mult - raw_hit_dmg

                        if getattr(e, "traits", {}).get("metal", False) and not is_bonus_crit:
                            extra_dmg = 0.0
                            total_bonus_show = 0.0
                        else:
                            total_bonus_show = max(0.0, extra_dmg) + card_extra
                            if extra_dmg > 0:
                                e.hp -= extra_dmg

                        if total_bonus_show > 0 and menu.show_damage_text:
                            damage_texts.append(
                                DamageText(e.x, e.y - e.radius - 18, total_bonus_show,
                                           color=GOLD_BRIGHT if is_bonus_crit else CYAN, is_crit=is_bonus_crit)
                            )

                        total_dealt = raw_hit_dmg + total_bonus_show
                        if lifesteal_pct > 0 and player.hp < player.max_hp:
                            player.hp = min(player.max_hp, player.hp + total_dealt * lifesteal_pct)

                        thorn_pct = getattr(e, "thorn_pct", 0.0)
                        thorn_val = getattr(e, "thorn_dmg", 0.0) + (total_dealt * thorn_pct)
                        if thorn_val > 0 and not getattr(player, "is_invisible", False) and getattr(player, "sub_immortal_timer", 0.0) <= 0:
                            if hasattr(player, "take_damage"):
                                player.take_damage(thorn_val)
                            else:
                                player.hp -= thorn_val
                            if menu.show_damage_text:
                                damage_texts.append(DamageText(player.x, player.y - player.radius - 10, thorn_val, color=RED))

                    if inflict_mult > 1.0:
                        if getattr(e, "stun_timer", 0.0) > old_stun:
                            e.stun_timer = old_stun + (e.stun_timer - old_stun) * inflict_mult
                        if getattr(e, "slow_timer", 0.0) > old_slow:
                            e.slow_timer = old_slow + (e.slow_timer - old_slow) * inflict_mult
                        if getattr(e, "burn_timer", 0.0) > old_burn:
                            e.burn_timer = old_burn + (e.burn_timer - old_burn) * inflict_mult
# ================= main.py (ส่วนที่ 24 / 25) =================
            cfg = wave_configs[wave]
            if getattr(menu, "tutorial_step", 22) in (2, 3, 4):
                player.ep = player.max_ep
                if not any(getattr(e, "is_training_dummy", False) for e in enemies):
                    _spawn_training_dummy(w, h, enemies)
            elif getattr(menu, "training_mode", False):
                player.ep = player.max_ep
                if not any(getattr(e, "is_training_dummy", False) for e in enemies):
                    _spawn_training_dummy(w, h, enemies)
            elif wave_spawned < cfg["total"] and len(enemies) < cfg["max_alive"]:
                spawn_timer -= dt
                if spawn_timer <= 0:
                    spawn_timer = cfg["interval"]
                    etype = random.choice(cfg["types"])
                    side = random.choice(["top", "bottom", "left", "right"])
                    if side == "top":
                        sx, sy = random.randint(40, w - 40), -30
                    elif side == "bottom":
                        sx, sy = random.randint(40, w - 40), h + 30
                    elif side == "left":
                        sx, sy = -30, random.randint(40, h - 40)
                    else:
                        sx, sy = w + 30, random.randint(40, h - 40)
                    new_e = Enemy(sx, sy, etype, wave, stage_num=stages.selected_stage, menu_ref=menu)
                    balance_patch.apply_stage_scaling_to_enemy(new_e, stages.selected_stage)
                    new_e.gold_reward = max(1, int(new_e.gold_reward * 0.30))
                    enemies.append(new_e)
                    wave_spawned += 1
            raw_gold_mult = (menu.get_luck_bonus() + c_stats.get("gold_pct", 0.0) + rel.get("gold_pct", 0.0)) * shop.get_gold_mult()
            gold_mult = min(3.5, raw_gold_mult) * balance_patch.get_diff_gold_mult()
            boss_types = ("boss", "bomb_boss", "adv_8", "adv_9", "adv_10")
            apply_knockup_and_knockback_physics(player, dt)
            for m in active_minions:
                apply_knockup_and_knockback_physics(m, dt)

            # [ระบบโล่สีขาวรวมศูนย์] เชื่อมค่าโล่ทุกชนิดเข้าด้วยกัน และบันทึก HP ก่อนโดนตี
            if not hasattr(player, "shield"):
                player.shield = 0.0
            _p_hp_start_frame = player.hp
            _m_hp_start_frame = {id(m): m.hp for m in active_minions}

            for e in enemies[:]:
                if getattr(e, "is_training_dummy", False):
                    e.damage = 0.0
                    e.speed = 0.0
                    e.attack_cd = 99.0
                    e.shoot_cd = 99.0
                    e.skill_cd = 99.0

                    prev_hp = getattr(e, "_prev_train_hp", e.max_hp)
                    dealt_this_frame = max(0.0, prev_hp - e.hp)
                    if dealt_this_frame > 0:
                        train_total_dmg += dealt_this_frame
                        train_reset_timer = 5.0

                    if train_reset_timer > 0:
                        train_combat_time += dt
                        train_reset_timer -= dt
                        if train_reset_timer <= 0:
                            train_total_dmg = 0.0
                            train_combat_time = 0.0
                            e.hp = e.max_hp

                    e._prev_train_hp = e.hp
                apply_knockup_and_knockback_physics(e, dt)
                hp_before_enemy = player.hp
                m_hp_before = {id(m): m.hp for m in active_minions}
                e.update(dt, player, active_minions)
                for m in active_minions:
                    if getattr(m, "shield", 0.0) > 0 and m.hp < m_hp_before.get(id(m), m.hp):
                        m_lost = m_hp_before[id(m)] - m.hp
                        absorbed = min(m.shield, m_lost)
                        m.shield -= absorbed
                        m.hp = min(getattr(m, "max_hp", m.hp), m.hp + absorbed)
                dmg_taken = hp_before_enemy - player.hp
                if dmg_taken > 0:
                    reduced_dmg = calculate_unit_orb_damage_reduction(player, e, dmg_taken)
                    saved_hp = dmg_taken - reduced_dmg
                    if saved_hp > 0:
                        player.hp = min(player.max_hp, player.hp + saved_hp)

                if getattr(e, "silence_timer", 0.0) > 0:
                    for cd_attr in ("aa_cd", "attack_cd", "shoot_cd", "skill_cd", "s1_cd", "s2_cd", "s3_cd", "s4_cd", "summon_cd"):
                        if hasattr(e, cd_attr):
                            setattr(e, cd_attr, max(getattr(e, cd_attr), 0.25))
                    if hasattr(e, "bullets"):
                        e.bullets.clear()

                if e.etype in ("adv_8", "adv_10") and len(enemies) < 28:
                    e.summon_cd = getattr(e, "summon_cd", 8.0) - dt
                    if e.summon_cd <= 0:
                        e.summon_cd = 8.5 if e.etype == "adv_8" else 9.5
                        sub_pool = ["adv_1", "adv_4"] if e.etype == "adv_8" else ["adv_5", "adv_7"]
                        for _ in range(2):
                            sub_t = random.choice(sub_pool)
                            sub_e = Enemy(e.x + random.uniform(-60, 60), e.y + random.uniform(-60, 60),
                                          sub_t, wave, stage_num=stages.selected_stage, menu_ref=menu)
                            sub_e.gold_reward = max(1, int(sub_e.gold_reward * 0.30))
                            enemies.append(sub_e)

                if e.hp <= 0:
                    if getattr(e, "is_training_dummy", False):
                        if getattr(menu, "tutorial_step", 22) not in (2, 3, 4) and not getattr(menu, "training_mode",
                                                                                               False):
                            enemies.remove(e)
                            continue
                        e.hp = e.max_hp
                        e._prev_train_hp = e.max_hp
                        damage_texts.append(DamageText(e.x, e.y - e.radius - 28, 20000, color=CYAN, is_crit=True))
                        continue
                    sound_sys.play_sfx("KILL")
                    menu.gold += max(1, int(e.gold_reward * gold_mult))
                    quests.record_event("kill", 1)
                    shop.record_pass_event("kill", 1)
                    treasure_menu.total_kills += 1
                    if e.etype in boss_types or getattr(e, "is_boss", False):
                        quests.record_event("boss_kill", 1)
                        shop.record_pass_event("boss_kill", 1)
                        treasure_menu.total_boss_kills += 1
                    enemies.remove(e)
# ================= main.py (ส่วนที่ 25 / 25) =================
            # [ระบบโล่สีขาวรวมศูนย์] หักดาเมจออกจากโล่สีขาวถาวรก่อนหัก HP จริง (ยกเว้น True Damage)
            if getattr(player, "_last_dmg_is_true", False):
                player._last_dmg_is_true = False  # รีเซ็ตสถานะเมื่อโดน True Damage ทะลุโล่ไปแล้ว
            elif getattr(player, "shield", 0.0) > 0 and player.hp < _p_hp_start_frame:
                p_lost = _p_hp_start_frame - player.hp
                p_abs = min(player.shield, p_lost)
                player.shield -= p_abs
                player.hp = min(player.max_hp, player.hp + p_abs)
            for m in active_minions:
                if getattr(m, "shield", 0.0) > 0 and m.hp < _m_hp_start_frame.get(id(m), m.hp):
                    m_lost = _m_hp_start_frame[id(m)] - m.hp
                    m_abs = min(m.shield, m_lost)
                    m.shield -= m_abs
                    m.hp = min(getattr(m, "max_hp", m.hp), m.hp + m_abs)

            for am in active_minions:
                am.update(dt, player, enemies, damage_texts, minion_bullets)
            for mb in minion_bullets[:]:
                mb.update(dt, enemies, damage_texts)
                if mb.life <= 0:
                    minion_bullets.remove(mb)

            for d_txt in damage_texts[:]:
                d_txt.update(dt)
                if d_txt.timer <= 0:
                    damage_texts.remove(d_txt)

            if not getattr(menu, "training_mode", False) and wave_spawned >= cfg["total"] and len(enemies) == 0:
                menu.diamonds += int(5 * shop.get_diamond_mult() * balance_patch.get_diff_diamond_mult())
                quests.record_event("wave_clear", 1)
                shop.record_pass_event("wave_clear", 1)
                if wave < max_waves:
                    wave += 1
                    wave_spawned = 0
                    wave_banner_timer = 2.0
                    save_all_progress(menu, cards, items, sub_skills, stages, minions, quests, treasure_menu, shop, upgrade_tree, orbs)
                else:
                    st_cfg = STAGE_CONFIGS[stages.selected_stage]
                    extra_vip_gem = st_cfg.get("vip_diamonds", 0)
                    menu.diamonds += int((100 + extra_vip_gem) * shop.get_diamond_mult() * balance_patch.get_diff_diamond_mult())
                    menu.gold += max(10, int(st_cfg["reward"] * 0.35 * shop.get_gold_mult() * balance_patch.get_diff_gold_mult()))
                    stages.on_stage_cleared(stages.selected_stage)

                    if 251 <= stages.selected_stage <= 260:
                        vip_drop = _roll_vip_stage_reward(cards, items, minions)
                        treasure_menu.last_stage_drop = vip_drop if vip_drop else "รางวัลโบนัส VIP (ทอง & เพชรมหาศาล)"
                    else:
                        treasure_menu.highest_stage = max(treasure_menu.highest_stage, stages.selected_stage)
                        treasure_menu.roll_stage_treasure(stages.selected_stage)

                    dropped_orb, refund_gold = orbs.roll_stage_drop()
                    if dropped_orb:
                        if refund_gold > 0:
                            menu.gold += refund_gold
                            treasure_menu.last_stage_drop = f"ลูกแก้วซ้ำ! +{refund_gold} ทอง"
                        else:
                            treasure_menu.last_stage_drop = f"ดรอป! {dropped_orb.get_display_name()}"

                    t_st = getattr(menu, "tutorial_step", 22)
                    if t_st == 5 and stages.selected_stage == 1:
                        menu.tutorial_step = 6
                        menu.diamonds += 250
                    elif t_st == 9 and stages.selected_stage == 2:
                        menu.tutorial_step = 10
                        menu.diamonds += 350
                    elif t_st == 13 and stages.selected_stage == 3:
                        menu.tutorial_step = 14
                        menu.diamonds += 150
                    elif t_st == 17 and stages.selected_stage == 4:
                        menu.tutorial_step = 18
                        menu.gold += 500
                    elif t_st in (20, 21) and stages.selected_stage == 5:
                        menu.tutorial_step = 22

                    quests.record_event("stage_clear", stages.selected_stage)
                    shop.record_pass_event("stage_clear", 1)
                    save_all_progress(menu, cards, items, sub_skills, stages, minions, quests, treasure_menu, shop,
                                      upgrade_tree, orbs)
                    sound_sys.play_sfx("VICTORY")
                    menu.state = "VICTORY"
            if player.hp <= 0:
                sound_sys.play_sfx("GAMEOVER")
                save_all_progress(menu, cards, items, sub_skills, stages, minions, quests, treasure_menu, shop, upgrade_tree, orbs)
                menu.state = "GAMEOVER"

        if menu.state == "PLAYING":
            now_sec = pygame.time.get_ticks() / 1000.0
            draw_unit_status_vfx(screen, player, now_sec)
            # วาดฟองโล่สีขาวครอบตัวผู้เล่นอัตโนมัติ (ใช้ได้กับทุกตัวละครในเกม)
            if getattr(player, "shield", 0.0) > 0:
                sh_r = int(getattr(player, "radius", 20) + 14 + math.sin(now_sec * 6.0) * 1.5)
                sh_surf = pygame.Surface((sh_r * 2 + 4, sh_r * 2 + 4), pygame.SRCALPHA)
                pygame.draw.circle(sh_surf, (230, 245, 255, 55), (sh_r + 2, sh_r + 2), sh_r)
                pygame.draw.circle(sh_surf, (255, 255, 255, 210), (sh_r + 2, sh_r + 2), sh_r, 3)
                screen.blit(sh_surf, (int(player.x) - sh_r - 2, int(player.y) - sh_r - 2))

            for m in active_minions:
                draw_unit_status_vfx(screen, m, now_sec)
                # วาดหลอดโล่สีขาวและวงโล่บนมินเนียนอัตโนมัติ
                m_sh = max(0.0, getattr(m, "shield", 0.0))
                if m_sh > 0 and getattr(m, "hp", 0) > 0:
                    m_rad = int(getattr(m, "radius", 16))
                    pygame.draw.circle(screen, (230, 245, 255), (int(m.x), int(m.y)), m_rad + 6, 2)
                    bw = 36
                    bx, by = int(m.x - bw // 2), int(m.y - m_rad - 14)
                    sh_fill = int(bw * min(1.0, m_sh / max(1.0, getattr(m, "max_hp", 100.0) * 0.5)))
                    pygame.draw.rect(screen, (40, 45, 55), (bx, by, bw, 4))
                    pygame.draw.rect(screen, WHITE, (bx, by, sh_fill, 4))

            for e in enemies:
                draw_unit_status_vfx(screen, e, now_sec)
        if menu.state == "PVP_PLAYING" and pvp_p1 and pvp_p2:
            import enemy_system as _es
            _es.ACTIVE_DAMAGE_TEXTS = damage_texts
            keys = pygame.key.get_pressed()

            apply_knockup_and_knockback_physics(pvp_p1, dt)
            apply_knockup_and_knockback_physics(pvp_p2, dt)

            if pvp_net.is_host:
                pvp_p1._cached_enemies = [pvp_p2]
                pvp_p1._cached_minions = []
                pvp_p1._cached_damage_texts = damage_texts
                pvp_p1._screen_size = (w, h)
                pvp_p2.radius = getattr(pvp_p2, "radius", 22)
                # บังคับเดิน P1 (Host) ทั้งจอยสติ๊กและคีย์บอร์ด WASD/ลูกศร
                jx, jy = mobile_ui.joy_vec
                kx1 = (1.0 if (keys[pygame.K_d] or keys[pygame.K_RIGHT]) else 0.0) - (1.0 if (keys[pygame.K_a] or keys[pygame.K_LEFT]) else 0.0)
                ky1 = (1.0 if (keys[pygame.K_s] or keys[pygame.K_DOWN]) else 0.0) - (1.0 if (keys[pygame.K_w] or keys[pygame.K_UP]) else 0.0)
                mx1 = jx if jx != 0.0 else kx1
                my1 = jy if jy != 0.0 else ky1
                p1_hard_cc = any(getattr(pvp_p1, t, 0.0) > 0 for t in ("stun_timer", "freeze_timer", "knockup_timer"))
                if not p1_hard_cc and (mx1 != 0.0 or my1 != 0.0):
                    d1 = math.hypot(mx1, my1)
                    mx1, my1 = mx1 / max(1.0, d1), my1 / max(1.0, d1)
                    pvp_p1.last_move_dir = (mx1, my1)
                    raw_s1 = getattr(pvp_p1, "speed", getattr(pvp_p1, "move_speed", 220.0))
                    spd_p1 = min(420.0, (raw_s1 * SCALE) if raw_s1 < 60 else raw_s1)
                    if getattr(pvp_p1, "slow_timer", 0.0) > 0:
                        spd_p1 *= 0.5
                    pvp_p1.x = max(25, min(w - 25, pvp_p1.x + mx1 * spd_p1 * dt))
                    pvp_p1.y = max(25, min(h - 25, pvp_p1.y + my1 * spd_p1 * dt))

                p1_prev_hp = pvp_p1.hp
                p2_prev_hp = pvp_p2.hp
                dt_before_pvp = len(damage_texts)

                aa1_t = getattr(pvp_p1, "_mobile_aa_timer", 0.0)
                if aa1_t > 0:
                    pvp_p1._mobile_aa_timer = max(0.0, aa1_t - dt)

                class _PvPHostKeys:
                    def __getitem__(self, k):
                        if aa1_t > 0 and k == pygame.K_SPACE:
                            return True
                        return False

                orig_mp = pygame.mouse.get_pressed
                if aa1_t > 0:
                    pygame.mouse.get_pressed = lambda num_buttons=3: (True, False, False) if num_buttons == 3 else (True, False, False, False, False)
                try:
                    pvp_p1.update(dt, _PvPHostKeys(), mouse_pos, [pvp_p2], damage_texts)
                finally:
                    pygame.mouse.get_pressed = orig_mp

                rem_acts, rem_move, rem_mouse = pvp_net.pop_remote_actions()
                pvp_p2._cached_enemies = [pvp_p1]
                pvp_p2._cached_minions = []
                pvp_p2._cached_damage_texts = damage_texts
                pvp_p2._screen_size = (w, h)

                p2_hard_cc = any(getattr(pvp_p2, t, 0.0) > 0 for t in ("stun_timer", "freeze_timer", "knockup_timer"))
                if not p2_hard_cc and (rem_move[0] != 0.0 or rem_move[1] != 0.0):
                    d2 = math.hypot(rem_move[0], rem_move[1])
                    mx2, my2 = rem_move[0] / max(1.0, d2), rem_move[1] / max(1.0, d2)
                    pvp_p2.last_move_dir = (mx2, my2)
                    raw_s2 = getattr(pvp_p2, "speed", getattr(pvp_p2, "move_speed", 220.0))
                    spd_p2 = min(420.0, (raw_s2 * SCALE) if raw_s2 < 60 else raw_s2)
                    if getattr(pvp_p2, "slow_timer", 0.0) > 0:
                        spd_p2 *= 0.5
                    pvp_p2.x = max(25, min(w - 25, pvp_p2.x + mx2 * spd_p2 * dt))
                    pvp_p2.y = max(25, min(h - 25, pvp_p2.y + my2 * spd_p2 * dt))

                p1_visual_acts = list(pvp_host_visual_acts)
                pvp_host_visual_acts.clear()
                p2_visual_acts = []
                _orig_sel_hero = menu.selected_hero
                menu.selected_hero = pvp_p2.__class__.__name__.upper()
                try:
                    for act in rem_acts:
                        if p2_hard_cc:
                            continue
                        try:
                            if act in ("AA", "AUTO_AA"):
                                rem_mouse = (pvp_p1.x, pvp_p1.y)
                                pvp_p2.last_mouse_pos = rem_mouse
                                force_basic_attack(pvp_p2, [pvp_p1], damage_texts, rem_mouse)
                                p2_visual_acts.append(["AA", int(pvp_p1.x), int(pvp_p1.y)])
                            elif act.startswith("AUTO_"):
                                real_act = act.replace("AUTO_", "")
                                trigger_hero_skill(real_act, pvp_p2, [pvp_p1], damage_texts, (pvp_p1.x, pvp_p1.y))
                                p2_visual_acts.append([real_act, int(pvp_p1.x), int(pvp_p1.y)])
                            elif act.startswith("POS_"):
                                parts = act.split("_")
                                tx, ty = float(parts[2]), float(parts[3])
                                trigger_hero_skill(parts[1], pvp_p2, [pvp_p1], damage_texts, (tx, ty))
                                p2_visual_acts.append([parts[1], int(tx), int(ty)])
                            else:
                                if act == "AA":
                                    force_basic_attack(pvp_p2, [pvp_p1], damage_texts, rem_mouse)
                                else:
                                    trigger_hero_skill(act, pvp_p2, [pvp_p1], damage_texts, rem_mouse)
                                p2_visual_acts.append([act, int(rem_mouse[0]), int(rem_mouse[1])])
                        except Exception as _p2_err:
                            print("[PVP P2 SKILL ERR]:", _p2_err)
                finally:
                    menu.selected_hero = _orig_sel_hero
                aa2_t = getattr(pvp_p2, "_mobile_aa_timer", 0.0)
                if aa2_t > 0:
                    pvp_p2._mobile_aa_timer = max(0.0, aa2_t - dt)

                class _RemoteKeys:
                    def __getitem__(self, k):
                        if k == pygame.K_SPACE: return aa2_t > 0
                        return False

                orig_mp2 = pygame.mouse.get_pressed
                if aa2_t > 0:
                    pygame.mouse.get_pressed = lambda num_buttons=3: (True, False, False) if num_buttons == 3 else (True, False, False, False, False)
                try:
                    pvp_p2.update(dt, _RemoteKeys(), rem_mouse, [pvp_p1], damage_texts)
                finally:
                    pygame.mouse.get_pressed = orig_mp2

                pvp_mult = 0.30
                if pvp_p1.hp < p1_prev_hp:
                    raw_d1 = p1_prev_hp - pvp_p1.hp
                    is_aa_p2 = getattr(pvp_p2, "_is_basic_attack", False) or (
                                getattr(pvp_p2, "_mobile_aa_timer", 0.0) > 0)
                    orb_d1 = apply_unit_orb_attack_effects(pvp_p2, pvp_p1, raw_d1, is_aa_p2)
                    real_d1 = max(raw_d1, orb_d1) * pvp_mult
                    pvp_p1.hp = max(0.0, p1_prev_hp - real_d1)
                    if len(damage_texts) == dt_before_pvp:
                        damage_texts.append(DamageText(pvp_p1.x, pvp_p1.y - 30, real_d1, color=RED))
                if pvp_p2.hp < p2_prev_hp:
                    raw_d2 = p2_prev_hp - pvp_p2.hp
                    is_aa_p1 = getattr(pvp_p1, "_is_basic_attack", False) or (
                                getattr(pvp_p1, "_mobile_aa_timer", 0.0) > 0)
                    orb_d2 = apply_unit_orb_attack_effects(pvp_p1, pvp_p2, raw_d2, is_aa_p1)
                    real_d2 = max(raw_d2, orb_d2) * pvp_mult
                    pvp_p2.hp = max(0.0, p2_prev_hp - real_d2)
                    if len(damage_texts) == dt_before_pvp:
                        damage_texts.append(DamageText(pvp_p2.x, pvp_p2.y - 30, real_d2, color=YELLOW))
                pvp_p1.ep = min(pvp_p1.max_ep, pvp_p1.ep + 8.0 * dt)
                pvp_p2.ep = min(pvp_p2.max_ep, pvp_p2.ep + 8.0 * dt)

                for u_pvp in (pvp_p1, pvp_p2):
                    for cc_k in ("stun_timer", "slow_timer", "freeze_timer", "silence_timer", "knockup_timer", "burn_timer"):
                        if getattr(u_pvp, cc_k, 0.0) > 0:
                            setattr(u_pvp, cc_k, max(0.0, getattr(u_pvp, cc_k, 0.0) - dt))

                if not pvp_winner_text:
                    if pvp_p1.hp <= 0:
                        pvp_winner_text = "PLAYER 2 ชนะการดวล!"
                    elif pvp_p2.hp <= 0:
                        pvp_winner_text = "PLAYER 1 ชนะการดวล!"

                if aa1_t > 0.20:
                    p1_visual_acts.append(["AA", int(mouse_pos[0]), int(mouse_pos[1])])

                dmg_list = [[int(d.x), int(d.y), int(getattr(d, "amount", 0)), getattr(d, "is_crit", False)] for d in
                            damage_texts if getattr(d, "timer", 0) > 0.72]
                pvp_net.send_world_state({
                    "started": True,
                    "p1": [pvp_p1.x, pvp_p1.y, pvp_p1.hp, pvp_p1.max_hp, pvp_p1.ep, pvp_p1.max_ep],
                    "p2": [pvp_p2.x, pvp_p2.y, pvp_p2.hp, pvp_p2.max_hp, pvp_p2.ep, pvp_p2.max_ep],
                    "cc1": [getattr(pvp_p1, "stun_timer", 0.0), getattr(pvp_p1, "slow_timer", 0.0),
                            getattr(pvp_p1, "silence_timer", 0.0), getattr(pvp_p1, "freeze_timer", 0.0),
                            getattr(pvp_p1, "knockup_timer", 0.0), getattr(pvp_p1, "burn_timer", 0.0)],
                    "cc2": [getattr(pvp_p2, "stun_timer", 0.0), getattr(pvp_p2, "slow_timer", 0.0),
                            getattr(pvp_p2, "silence_timer", 0.0), getattr(pvp_p2, "freeze_timer", 0.0),
                            getattr(pvp_p2, "knockup_timer", 0.0), getattr(pvp_p2, "burn_timer", 0.0)],
                    "p2_cd": [
                        getattr(pvp_p2, "s1_cd", 0.0), getattr(pvp_p2, "s2_cd", 0.0),
                        getattr(pvp_p2, "s3_cd", 0.0), getattr(pvp_p2, "s4_cd", 0.0)
                    ],
                    "v_p1": p1_visual_acts,
                    "v_p2": p2_visual_acts,
                    "dmgs": dmg_list,
                    "win": pvp_winner_text,
                })
            else:
                jx, jy = mobile_ui.joy_vec
                mv_x = jx if jx != 0.0 else ((1.0 if (keys[pygame.K_d] or keys[pygame.K_RIGHT]) else 0.0) - (
                    1.0 if (keys[pygame.K_a] or keys[pygame.K_LEFT]) else 0.0))
                mv_y = jy if jy != 0.0 else ((1.0 if (keys[pygame.K_s] or keys[pygame.K_DOWN]) else 0.0) - (
                    1.0 if (keys[pygame.K_w] or keys[pygame.K_UP]) else 0.0))
                pvp_net.send_client_input((mv_x, mv_y), mouse_pos, pvp_client_actions)
                pvp_client_actions.clear()

                st = pvp_net.get_world_state()
                if st:
                    pvp_p1.x, pvp_p1.y, pvp_p1.hp, pvp_p1.max_hp, pvp_p1.ep, pvp_p1.max_ep = st["p1"]
                    pvp_p2.x, pvp_p2.y, pvp_p2.hp, pvp_p2.max_hp, pvp_p2.ep, pvp_p2.max_ep = st["p2"]
                    if "cc1" in st:
                        pvp_p1.stun_timer, pvp_p1.slow_timer, pvp_p1.silence_timer, pvp_p1.freeze_timer, pvp_p1.knockup_timer, pvp_p1.burn_timer = \
                        st["cc1"]
                    if "cc2" in st:
                        pvp_p2.stun_timer, pvp_p2.slow_timer, pvp_p2.silence_timer, pvp_p2.freeze_timer, pvp_p2.knockup_timer, pvp_p2.burn_timer = \
                        st["cc2"]
                    if "p2_cd" in st:
                        pvp_p2.s1_cd, pvp_p2.s2_cd, pvp_p2.s3_cd, pvp_p2.s4_cd = st["p2_cd"]
                    pvp_p1._cached_damage_texts = []
                    pvp_p2._cached_damage_texts = []
                    pvp_p1._screen_size = (w, h)
                    pvp_p2._screen_size = (w, h)
                    _sv_cli = menu.selected_hero
                    try:
                        menu.selected_hero = pvp_p1.__class__.__name__.upper()
                        for va, vx, vy in st.get("v_p1", []):
                            try:
                                for _cd_n in ("s1_cd", "s2_cd", "s3_cd", "s4_cd", "aa_cd"):
                                    if hasattr(pvp_p1, _cd_n):
                                        setattr(pvp_p1, _cd_n, 0.0)
                                pvp_p1.ep = pvp_p1.max_ep
                                trigger_hero_skill(va, pvp_p1, [pvp_p2], [], (vx, vy))
                            except Exception:
                                pass
                        menu.selected_hero = pvp_p2.__class__.__name__.upper()
                        for va, vx, vy in st.get("v_p2", []):
                            try:
                                for _cd_n in ("s1_cd", "s2_cd", "s3_cd", "s4_cd", "aa_cd"):
                                    if hasattr(pvp_p2, _cd_n):
                                        setattr(pvp_p2, _cd_n, 0.0)
                                pvp_p2.ep = pvp_p2.max_ep
                                trigger_hero_skill(va, pvp_p2, [pvp_p1], [], (vx, vy))
                            except Exception:
                                pass
                    finally:
                        menu.selected_hero = _sv_cli

                    if st.get("dmgs"):
                        for dx, dy, damt, dcrit in st["dmgs"]:
                            damage_texts.append(
                                DamageText(dx, dy, damt, color=YELLOW if dcrit else WHITE, is_crit=dcrit))
                    pvp_winner_text = st.get("win", "")

                # อัปเดตแอนิเมชันลูกกระสุน/เอฟเฟกต์ของทั้ง 2 ฝั่งบนหน้าจอ Client (ล็อกเลือดไว้ตาม Host)
                class _IdleKeys:
                    def __getitem__(self, k): return False

                pvp_p1._cached_enemies = [pvp_p2]
                pvp_p2._cached_enemies = [pvp_p1]
                pvp_p1.update(dt, _IdleKeys(), (pvp_p2.x, pvp_p2.y), [pvp_p2], [])
                pvp_p2.update(dt, _IdleKeys(), (pvp_p1.x, pvp_p1.y), [pvp_p1], [])
                if st:
                    pvp_p1.hp, pvp_p1.max_hp = st["p1"][2], st["p1"][3]
                    pvp_p2.hp, pvp_p2.max_hp = st["p2"][2], st["p2"][3]

            for d_txt in damage_texts[:]:
                d_txt.update(dt)
                if d_txt.timer <= 0:
                    damage_texts.remove(d_txt)

        orb_ui.update(raw_dt)
        orb_ui.draw(screen, font_md, font_sm, menu.gold)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
