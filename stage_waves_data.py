# ================= stage_waves_data.py =================
# ตารางกำหนดศัตรูรายเวฟ (Wave 1 - 10) สำหรับทั้ง 250 ด่าน + World VIP 1-10
import random

WORLD_TRIBE_POOLS = {
    1: [("เผ่าสีขาว", "w1_white", 20), ("เผ่าสีแดง", "w1_red", 17), ("เผ่าสีดำ", "w1_black", 16), ("เผ่าสีทอง", "w1_gold", 13)],
    2: [("เผ่าเอเลี่ยน", "w2_alien", 19), ("เผ่าสายฟ้า", "w2_thunder", 14), ("เผ่าโลหะ", "w2_metal", 12), ("เผ่าเทพ", "w2_god", 14)],
    3: [("เผ่ากระดูก", "w3_bone", 13), ("เผ่าปีศาจ", "w3_demon", 14), ("เผ่าดาว", "w3_star", 13), ("เผ่า AI", "w3_ai", 13), ("เผ่าน้ำ", "w3_water", 13)],
    4: [("เผ่าซอมบี้", "w4_zombie", 14), ("เผ่าน้ำแข็ง", "w4_ice", 13), ("เผ่า Venom", "w4_venom", 12)],
    5: [("เผ่าซากวัตถุ", "w5_relic", 13), ("เผ่าคิง", "w5_king", 12), ("เผ่าอากุ", "w5_aku", 13)],
}

# ฐานข้อมูลด่านที่กำหนดเวฟแบบเจาะจงรายตัว (สามารถเพิ่มด่านอื่นต่อในนี้ได้ทันที)
CUSTOM_STAGE_TIMELINES = {
    # W1 S1: w1-2 หมาขาว | w3-5 แมวขาว | w6-8 ไก่ขาว (ฝูงไว) | w9 ฮิปโปขาว | w10 ทัพผสม
    1: {
        "label": "หมาขาว/แมวขาว/ไก่/ฮิปโป",
        "mode": "ด่านเริ่มต้น 10 เวฟ",
        "reward": 150,
        "wave_units": {
            1: (["w1_white_6"], 8, 5, 1.30),
            2: (["w1_white_6"], 10, 6, 1.20),
            3: (["w1_white_5"], 11, 7, 1.15),
            4: (["w1_white_5", "w1_white_6"], 13, 8, 1.05),
            5: (["w1_white_5", "w1_white_6"], 15, 9, 0.95),
            6: (["w1_white_1"], 18, 11, 0.70),
            7: (["w1_white_1", "w1_white_5"], 20, 12, 0.70),
            8: (["w1_white_1", "w1_white_6"], 22, 13, 0.65),
            9: (["w1_white_14", "w1_white_6"], 10, 6, 1.10),
            10: (["w1_white_14", "w1_white_1", "w1_white_5", "w1_white_6"], 24, 14, 0.65),
        },
    },
    # W1 S2: เริ่มผสมเผ่าสีแดงเข้ามา (ไก่แดง, หมาแดง, แมวแดง, แกะขาว)
    2: {
        "label": "ขาว + แดง (เริ่มผสมสี)",
        "mode": "แนวหน้าผสมสี",
        "reward": 350,
        "wave_units": {
            1: (["w1_white_6", "w1_red_1"], 12, 7, 1.15),
            2: (["w1_red_1", "w1_white_5"], 14, 8, 1.10),
            3: (["w1_red_5", "w1_white_6"], 15, 9, 1.00),
            4: (["w1_red_4", "w1_red_5"], 16, 10, 0.95),
            5: (["w1_red_5", "w1_white_6"], 20, 12, 0.80),
            6: (["w1_white_8", "w1_red_4"], 18, 11, 0.90),
            7: (["w1_red_1", "w1_red_5"], 22, 13, 0.70),
            8: (["w1_white_8", "w1_red_5"], 22, 13, 0.80),
            9: (["w1_red_6", "w1_white_14"], 12, 7, 1.05),
            10: (["w1_red_6", "w1_red_5", "w1_white_8", "w1_red_1"], 26, 15, 0.65),
        },
    },
    # W1 S3: เริ่มมีเผ่าสีดำความเร็วสูง (ไก่ดำ, แมวดำ, หมาดำ) ผสมขาวและแดง
    3: {
        "label": "ขาว + แดง + ดำ",
        "mode": "ฝูงจู่โจมความเร็วสูง",
        "reward": 550,
        "wave_units": {
            1: (["w1_white_6", "w1_black_1"], 14, 8, 1.05),
            2: (["w1_black_1", "w1_red_4"], 16, 9, 0.95),
            3: (["w1_black_4", "w1_white_5"], 18, 10, 0.90),
            4: (["w1_black_4", "w1_red_5"], 18, 11, 0.85),
            5: (["w1_black_5", "w1_red_5"], 24, 14, 0.70),
            6: (["w1_black_1", "w1_black_4"], 24, 14, 0.65),
            7: (["w1_red_6", "w1_black_5"], 20, 12, 0.80),
            8: (["w1_black_4", "w1_black_5"], 25, 15, 0.65),
            9: (["w1_black_1", "w1_white_1"], 30, 18, 0.50),
            10: (["w1_red_6", "w1_black_5", "w1_black_4", "w1_black_1"], 28, 16, 0.60),
        },
    },
}


def _get_sorted_units(pref, total_cnt):
    non_boss_max = max(2, total_cnt - 1)
    uids = [f"{pref}_{k}" for k in range(1, non_boss_max + 1)]
    try:
        from enemy_system import EXTRA_ENEMY_SPECS
        uids.sort(key=lambda u: EXTRA_ENEMY_SPECS.get(u, {}).get("max_hp", 0))
    except Exception:
        pass
    return uids


def generate_stage_10_waves(w_num, local_i, is_boss):
    """สร้างตาราง 10 เวฟที่แตกต่างกันในแต่ละเวฟ (เวฟ 1->3->6->9->10 ไต่ระดับชัดเจน)"""
    st_num = (w_num - 1) * 50 + local_i
    if st_num in CUSTOM_STAGE_TIMELINES:
        c = CUSTOM_STAGE_TIMELINES[st_num]
        waves = {}
        for wv, (u_list, tot, alive, iv) in c["wave_units"].items():
            waves[wv] = {"total": tot, "max_alive": alive, "interval": iv, "types": list(u_list)}
        return waves, c["label"], c["mode"]

    rng = random.Random(20000 + st_num * 113)
    tribes = list(WORLD_TRIBE_POOLS[w_num])
    n_tribes = len(tribes)
    progress = (local_i - 1) / 49.0

    # คัดเลือกสีประจำด่านตามลำดับ ขาว -> แดง -> ดำ -> ทอง
    if w_num == 1:
        if local_i <= 10:
            chosen = [tribes[0], tribes[1]] if local_i % 2 == 0 else [tribes[0]]
        elif local_i <= 22:
            chosen = [tribes[1], tribes[2]] if local_i % 2 == 0 else [tribes[0], tribes[1], tribes[2]]
        elif local_i <= 36:
            chosen = [tribes[2], tribes[3]] if local_i % 2 == 1 else [tribes[1], tribes[2], tribes[3]]
        else:
            chosen = [tribes[3], tribes[2], tribes[1], tribes[0]] if local_i % 3 != 1 else [tribes[3], tribes[2]]
    else:
        u_cnt = min(n_tribes, 1 + (local_i - 1) // 8)
        avail = tribes[:u_cnt]
        chosen = [avail[0]] if u_cnt == 1 else ([avail[-1], avail[-2]] if local_i % 3 != 0 else list(reversed(avail)))

    # คัดตัวละคร 4 ระดับสำหรับเวฟต่างๆ ของด่านนี้
    tier_a, tier_b, tier_c, tier_tank = [], [], [], []
    for (_, pref, cnt) in chosen:
        s_units = _get_sorted_units(pref, cnt)
        nu = len(s_units)
        c_idx = int(progress * (nu - 1))
        tier_a.append(s_units[max(0, c_idx - 2)])
        tier_b.append(s_units[max(0, c_idx - 1)])
        tier_c.append(s_units[c_idx])
        tier_tank.append(s_units[min(nu - 1, c_idx + 2)])

    # บอสเวฟ 10 (ถ้าเป็นด่านบอส)
    if w_num == 1:
        b_idx = min(3, (local_i - 1) // 12)
        boss_list = [f"{tribes[b_idx][1]}_{tribes[b_idx][2]}"]
        if local_i == 50:
            boss_list = [f"{tribes[2][1]}_{tribes[2][2]}", f"{tribes[3][1]}_{tribes[3][2]}"]
    else:
        boss_list = [f"{chosen[0][1]}_{chosen[0][2]}"]
        if local_i >= 40 and len(chosen) >= 2:
            boss_list.append(f"{chosen[1][1]}_{chosen[1][2]}")

    # จัดรูปแบบ 10 เวฟให้มีจังหวะเปลี่ยนชนิดศัตรูคล้าย W1 S1 (w1-2 -> w3-5 -> w6-8 -> w9 แทงค์/ฝูง -> w10 บอส/รวมพล)
    waves = {}
    for wv in range(1, 11):
        base_tot = 14 + int(progress * 24) + wv * 2
        base_alive = min(30, 8 + int(progress * 14) + (wv // 2))
        base_iv = round(max(0.32, 1.10 - progress * 0.42 - wv * 0.025), 2)

        if wv == 10 and is_boss:
            waves[wv] = {"total": len(boss_list), "max_alive": len(boss_list), "interval": 1.2, "types": boss_list}
        elif wv in (1, 2):
            waves[wv] = {"total": base_tot, "max_alive": base_alive, "interval": base_iv, "types": list(tier_a)}
        elif wv in (3, 4, 5):
            waves[wv] = {"total": base_tot + 2, "max_alive": base_alive + 1, "interval": round(max(0.28, base_iv * 0.90), 2), "types": list(tier_b)}
        elif wv in (6, 7, 8):
            waves[wv] = {"total": base_tot + 5, "max_alive": min(32, base_alive + 3), "interval": round(max(0.25, base_iv * 0.80), 2), "types": list(tier_c) + tier_a[:1]}
        elif wv == 9:
            # เวฟ 9: ปล่อยตัวใหญ่/แทงค์ประจำด่านออกมาท้าทายก่อนเวฟสุดท้าย
            waves[wv] = {"total": max(8, base_tot // 2), "max_alive": max(6, base_alive // 2), "interval": round(base_iv * 1.15, 2), "types": list(tier_tank)}
        else:
            # เวฟ 10 (ด่านปกติ): รวมพลทุกชุดของด่านนี้
            waves[wv] = {"total": base_tot + 8, "max_alive": min(34, base_alive + 4), "interval": round(max(0.25, base_iv * 0.78), 2), "types": list(tier_tank) + list(tier_c) + list(tier_b)}

    if len(chosen) == 1:
        tribe_lbl = chosen[0][0]
    elif len(chosen) == n_tribes:
        tribe_lbl = "ขาว+แดง+ดำ+ทอง" if w_num == 1 else f"รวมมิตร {n_tribes} เผ่า"
    else:
        short_names = [t[0].replace("เผ่าสี", "").replace("เผ่า", "") for t in chosen]
        tribe_lbl = "+".join(short_names)

    mode_lbl = rng.choice(["ยุทธวิธี 10 เวฟ", "ฝูงจู่โจมผสม", "ปราการหลายชั้น", "ทัพผสมไต่ระดับ"])
    return waves, tribe_lbl, mode_lbl
