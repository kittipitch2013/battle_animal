# ================= balance_patch.py =================
# ระบบปรับระดับความยาก 6 ระดับ (★ ถึง 👑) พร้อมตัวคูณโบนัสทองและเพชร
from enemy_system import EXTRA_ENEMY_SPECS

DIFFICULTY_LEVELS = [
    {"id": 1, "label": "★ (1 ดาว)",      "short": "★",        "hp_mult": 0.25, "metal_mult": 0.50, "gold_mult": 1.00, "diamond_mult": 1.00, "color": (110, 235, 140)},
    {"id": 2, "label": "★★ (2 ดาว)",     "short": "★★",       "hp_mult": 0.40, "metal_mult": 0.65, "gold_mult": 1.25, "diamond_mult": 1.15, "color": (85, 215, 255)},
    {"id": 3, "label": "★★★ (3 ดาว)",    "short": "★★★",      "hp_mult": 0.65, "metal_mult": 0.80, "gold_mult": 1.50, "diamond_mult": 1.30, "color": (255, 225, 90)},
    {"id": 4, "label": "★★★★ (4 ดาว)",   "short": "★★★★",     "hp_mult": 1.00, "metal_mult": 1.00, "gold_mult": 2.00, "diamond_mult": 1.50, "color": (255, 155, 55)},
    {"id": 5, "label": "★★★★★ (5 ดาว)",  "short": "★★★★★",    "hp_mult": 1.55, "metal_mult": 1.25, "gold_mult": 2.75, "diamond_mult": 1.80, "color": (245, 75, 75)},
    {"id": 6, "label": "👑 (1 มงกุฎ)",    "short": "👑 1 มงกุฎ", "hp_mult": 2.00, "metal_mult": 1.50, "gold_mult": 3.50, "diamond_mult": 2.20, "color": (215, 95, 255)},
]

_BASE_STATS_BACKUP = {}
for _eid, _sp in EXTRA_ENEMY_SPECS.items():
    _BASE_STATS_BACKUP[_eid] = {
        "max_hp": float(_sp["max_hp"]),
        "barrier": float(_sp.get("barrier", 0.0)),
    }

CURRENT_DIFFICULTY = 1


def get_difficulty_info(diff_id=None):
    target_id = CURRENT_DIFFICULTY if diff_id is None else int(diff_id)
    for d in DIFFICULTY_LEVELS:
        if d["id"] == target_id:
            return d
    return DIFFICULTY_LEVELS[0]


def get_diff_gold_mult():
    return get_difficulty_info()["gold_mult"]


def get_diff_diamond_mult():
    return get_difficulty_info()["diamond_mult"]


def set_difficulty_level(diff_id):
    global CURRENT_DIFFICULTY
    info = get_difficulty_info(diff_id)
    CURRENT_DIFFICULTY = info["id"]
    hp_m = info["hp_mult"]
    met_m = info["metal_mult"]

    for eid, sp in EXTRA_ENEMY_SPECS.items():
        base = _BASE_STATS_BACKUP.get(eid)
        if not base:
            continue
        if sp.get("traits", {}).get("metal", False):
            sp["max_hp"] = max(4.0, round(base["max_hp"] * met_m))
        else:
            sp["max_hp"] = max(200.0, round(base["max_hp"] * hp_m))

        if base["barrier"] > 0:
            sp["barrier"] = max(100.0, round(base["barrier"] * hp_m))

    try:
        import treasure_menu_system as tms
        if hasattr(tms, "ENEMY_INDEX_DB"):
            tms.ENEMY_INDEX_DB.clear()
            if hasattr(tms, "_build_full_262_index"):
                tms._build_full_262_index()
    except Exception:
        pass

    return info


set_difficulty_level(CURRENT_DIFFICULTY)

def apply_stage_scaling_to_enemy(enemy, stage_num):
    """ปรับความโหดศัตรูขึ้น +10% ต่อด่าน (รีเซ็ตทุกโลก 50 ด่าน เช่น ด่าน 1 = x1.0, ด่าน 2 = x1.10, ด่าน 10 = x1.90)"""
    if 251 <= stage_num <= 260:
        local_idx = (stage_num - 251) * 5  # World VIP 1-10 ไต่ระดับทีละ +50%
    else:
        local_idx = (max(1, int(stage_num)) - 1) % 50

    if local_idx <= 0:
        return

    stage_mult = 1.0 + (0.025 * local_idx)       # +1% ต่อด่าน (HP, บาเรีย, ดาเมจ, เกราะ)
    metal_mult = 1.0 + (0.025 * local_idx)       # เผ่าโลหะเพิ่มจำนวนฮิต +1% ต่อด่าน

    if getattr(enemy, "traits", {}).get("metal", False):
        enemy.max_hp = max(1.0, round(enemy.max_hp * metal_mult))
        enemy.hp = enemy.max_hp
    else:
        enemy.max_hp = round(enemy.max_hp * stage_mult)
        enemy.hp = enemy.max_hp

    if getattr(enemy, "shield_hp", 0.0) > 0:
        enemy.shield_hp = round(enemy.shield_hp * stage_mult)
        enemy.max_shield_hp = enemy.shield_hp

    enemy.dmg = round(enemy.dmg * stage_mult)
    enemy.phys_def = round(getattr(enemy, "phys_def", 0.0) * stage_mult)
    enemy.mag_def = round(getattr(enemy, "mag_def", 0.0) * stage_mult)
