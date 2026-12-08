# ==============================================================================
# ไฟล์: status_vfx.py (ฉบับครบทุกสถานะผิดปกติ)
# รองรับ: สตั๊น, สโลว์, ใบ้, ลดเกราะ, อ่อนแอ, ตรึงขา, เผาไหม้, พิษ, เลือดไหล, ผลัก, ยกลอย
# ==============================================================================
import pygame
import math


def draw_unit_status_vfx(surface: pygame.Surface, unit, now_sec: float):
    """วาดเอฟเฟกต์ภาพสถานะผิดปกติทั้งหมดบนตัวละคร (ฮีโร่ / ลูกสมุน / ศัตรู)"""
    ux = getattr(unit, "x", None)
    uy = getattr(unit, "y", None)
    if ux is None or uy is None:
        return

    radius = getattr(unit, "radius", 22)

    # 1. สตั๊น (Stun) -> มึนหัว มีดาวหมุนวนเหนือหัว
    if max(getattr(unit, "stun_timer", 0.0), getattr(unit, "stunned_timer", 0.0), getattr(unit, "cc_stun", 0.0)) > 0:
        head_y = uy - radius - 14
        rx, ry = max(14, int(radius * 0.7)), 5
        pygame.draw.ellipse(surface, (255, 235, 120), (int(ux - rx), int(head_y - ry), rx * 2, ry * 2), 1)
        for i in range(3):
            ang = now_sec * 6.5 + (i * (2 * math.pi / 3))
            sx, sy = int(ux + math.cos(ang) * rx), int(head_y + math.sin(ang) * ry)
            pygame.draw.polygon(surface, (255, 230, 50), [
                (sx, sy - 5), (sx + 2, sy - 2), (sx + 5, sy), (sx + 2, sy + 2),
                (sx, sy + 5), (sx - 2, sy + 2), (sx - 5, sy), (sx - 2, sy - 2)
            ])

    # 2. สโลว์ (Slow) -> เกล็ดน้ำแข็งสีฟ้าอ่อนรอบตัว
    if max(getattr(unit, "slow_timer", 0.0), getattr(unit, "slowed_timer", 0.0), getattr(unit, "cc_slow", 0.0)) > 0:
        ice_surf = pygame.Surface((radius * 3, radius * 3), pygame.SRCALPHA)
        ic = int(radius * 1.5)
        pygame.draw.circle(ice_surf, (110, 215, 255, 50), (ic, ic), int(radius * 1.15))
        pygame.draw.circle(ice_surf, (170, 240, 255, 105), (ic, ic), int(radius * 1.15), 1)
        surface.blit(ice_surf, (int(ux - ic), int(uy - ic)))
        for i in range(4):
            ang = now_sec * 1.8 + (i * (math.pi / 2))
            dist = radius + 6 + math.sin(now_sec * 3 + i) * 2
            ix, iy = int(ux + math.cos(ang) * dist), int(uy + math.sin(ang) * (dist * 0.7))
            pygame.draw.polygon(surface, (165, 238, 255), [(ix, iy - 4), (ix + 3, iy), (ix, iy + 4), (ix - 3, iy)])

    # 3. ใบ้ (Silence) -> กล่องคำพูดปิดปากพร้อมเครื่องหมาย X สีม่วงเหนือหัว
    if max(getattr(unit, "silence_timer", 0.0), getattr(unit, "silenced_timer", 0.0)) > 0:
        bx, by = int(ux), int(uy - radius - 22 + math.sin(now_sec * 5) * 2)
        bubble = pygame.Rect(bx - 12, by - 9, 24, 16)
        pygame.draw.rect(surface, (45, 25, 65), bubble, border_radius=4)
        pygame.draw.rect(surface, (215, 110, 255), bubble, 2, border_radius=4)
        pygame.draw.polygon(surface, (215, 110, 255), [(bx - 3, bubble.bottom), (bx + 3, bubble.bottom), (bx, bubble.bottom + 5)])
        pygame.draw.line(surface, (255, 90, 140), (bx - 5, by - 4), (bx + 5, by + 2), 2)
        pygame.draw.line(surface, (255, 90, 140), (bx + 5, by - 4), (bx - 5, by + 2), 2)

    # 4. ลดเกราะ (Armor Break / Def Down) -> โล่แตกร้าวสีส้มแดงข้างตัว
    if max(getattr(unit, "armor_break_timer", 0.0), getattr(unit, "def_down_timer", 0.0), getattr(unit, "shred_timer", 0.0)) > 0:
        sx, sy = int(ux + radius + 10), int(uy - 4 + math.sin(now_sec * 4) * 2)
        shield_pts = [(sx - 7, sy - 8), (sx + 7, sy - 8), (sx + 7, sy + 1), (sx, sy + 9), (sx - 7, sy + 1)]
        pygame.draw.polygon(surface, (235, 95, 45), shield_pts)
        pygame.draw.polygon(surface, (255, 220, 180), shield_pts, 1)
        # รอยร้าวซิกแซกกลางโล่
        pygame.draw.lines(surface, (35, 15, 15), False, [(sx - 1, sy - 6), (sx + 2, sy - 1), (sx - 2, sy + 2), (sx + 1, sy + 7)], 2)

    # 5. อ่อนแอ / ลดดาเมจ (Weaken) -> ออร่าสีม่วงหม่น + ลูกศรชี้ลง
    if max(getattr(unit, "weaken_timer", 0.0), getattr(unit, "weakened_timer", 0.0)) > 0:
        wx, wy = int(ux - radius - 10), int(uy - 4 + math.cos(now_sec * 4) * 2)
        pygame.draw.polygon(surface, (165, 95, 235), [(wx - 5, wy - 3), (wx + 5, wy - 3), (wx, wy + 6)])
        pygame.draw.line(surface, (215, 175, 255), (wx, wy - 8), (wx, wy - 2), 2)

    # 6. ตรึงขา / รากไม้ (Root / Snare) -> เถาวัลย์สีเขียวเข้มพันรอบข้อเท้า
    if max(getattr(unit, "root_timer", 0.0), getattr(unit, "rooted_timer", 0.0), getattr(unit, "snare_timer", 0.0)) > 0:
        fy = int(uy + radius - 3)
        pygame.draw.ellipse(surface, (55, 165, 70), (int(ux - radius * 0.9), fy - 5, int(radius * 1.8), 10), 3)
        pygame.draw.line(surface, (95, 215, 95), (int(ux - radius * 0.6), fy - 6), (int(ux + radius * 0.6), fy + 4), 2)

    # 7. เผาไหม้ (Burn) -> เปลวไฟสีส้มแดงลุกโชนรอบตัว
    if max(getattr(unit, "burn_timer", 0.0), getattr(unit, "burning_timer", 0.0)) > 0:
        for i in range(3):
            fx = int(ux - radius * 0.6 + i * (radius * 0.6))
            flicker = math.sin(now_sec * 14 + i * 2) * 4
            fy = int(uy - radius * 0.3 - flicker)
            pygame.draw.polygon(surface, (255, 110, 30), [(fx, fy - 10), (fx + 5, fy + 2), (fx - 5, fy + 2)])
            pygame.draw.polygon(surface, (255, 225, 70), [(fx, fy - 6), (fx + 3, fy + 1), (fx - 3, fy + 1)])

    # 8. ติดพิษ / เวน่อม (Poison / Venom) -> ฟองพิษสีเขียวอมม่วงลอยขึ้น
    if max(getattr(unit, "poison_timer", 0.0), getattr(unit, "venom_timer", 0.0)) > 0:
        for i in range(3):
            px = int(ux + math.sin(now_sec * 4 + i * 2.1) * (radius * 0.7))
            py = int(uy - ((now_sec * 25 + i * 12) % (radius * 1.6)))
            pygame.draw.circle(surface, (110, 235, 85), (px, py), 4)
            pygame.draw.circle(surface, (185, 90, 235), (px, py), 4, 1)

    # 9. เลือดไหล / แผลฉีกขาด (Bleed) -> หยดเลือดสีแดงเข้มข้างตัว
    if max(getattr(unit, "bleed_timer", 0.0), getattr(unit, "bleeding_timer", 0.0)) > 0:
        for i in range(2):
            bx = int(ux + (-8 if i == 0 else 8))
            by = int(uy + ((now_sec * 30 + i * 14) % (radius * 1.4)))
            pygame.draw.polygon(surface, (215, 25, 45), [(bx, by - 5), (bx + 4, by + 2), (bx, by + 6), (bx - 4, by + 2)])

    # 10. ผลักถอยหลัง (Knockback) -> เส้นลมกระเด็นด้านข้าง
    if max(getattr(unit, "kb_timer", 0.0), getattr(unit, "knockback_timer", 0.0)) > 0:
        for oy in (-8, 0, 8):
            lx = int(ux - radius - 14)
            pygame.draw.line(surface, (220, 240, 255), (lx, int(uy + oy)), (lx + 12, int(uy + oy)), 2)

    # 11. ยกลอย (Knockup / Airborne) -> เงาบนพื้นด้านล่าง + ลมใต้เท้า
    if max(getattr(unit, "knockup_timer", 0.0), getattr(unit, "airborne_timer", 0.0)) > 0:
        shadow_y = uy + radius + 12
        pygame.draw.ellipse(surface, (15, 18, 25), (int(ux - radius * 0.75), int(shadow_y - 4), int(radius * 1.5), 8))
        pygame.draw.arc(surface, (200, 245, 255), (int(ux - radius), int(uy + radius - 4), radius * 2, 12), 0.2, 2.94, 2)


def apply_knockup_and_knockback_physics(unit, dt: float):
    """อัปเดตการเคลื่อนที่เมื่อตัวละครโดน 'ยกลอย' หรือ 'ผลักถอยหลัง'"""
    air_t = getattr(unit, "knockup_timer", 0.0)
    if air_t > 0:
        if not hasattr(unit, "_air_base_y"):
            unit._air_base_y = unit.y
            unit._air_total_dur = max(0.1, air_t)
        progress = 1.0 - (air_t / unit._air_total_dur)
        lift = math.sin(max(0.0, min(1.0, progress)) * math.pi) * 26.0
        unit.y = unit._air_base_y - lift
        unit.knockup_timer = max(0.0, air_t - dt)
        if unit.knockup_timer <= 0:
            unit.y = unit._air_base_y
            delattr(unit, "_air_base_y")
            delattr(unit, "_air_total_dur")

    kb_vx = getattr(unit, "_kb_vx", 0.0)
    kb_vy = getattr(unit, "_kb_vy", 0.0)
    if abs(kb_vx) > 1.0 or abs(kb_vy) > 1.0:
        unit.x += kb_vx * dt
        unit.y += kb_vy * dt
        unit._kb_vx = kb_vx * max(0.0, 1.0 - 10.0 * dt)
        unit._kb_vy = kb_vy * max(0.0, 1.0 - 10.0 * dt)
