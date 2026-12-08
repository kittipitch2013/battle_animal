import json
import os

import pygame
import math
import random

pygame.init()

WIDTH, HEIGHT = 1200, 800
SCALE = 35

WHITE = (255, 255, 255)
BLACK = (20, 20, 25)
GRAY = (100, 100, 110)
RED = (220, 50, 50)
DARK_ORANGE = (180, 75, 20)
FAST_YELLOW = (240, 200, 40)
GREEN = (50, 200, 80)
BLUE = (50, 150, 255)
YELLOW = (255, 215, 0)
ORANGE = (255, 140, 0)
CYAN = (0, 255, 255)
PURPLE = (180, 80, 255)

_font_path = "tahoma.ttf" if os.path.exists("tahoma.ttf") else None
font_sm = pygame.font.Font(_font_path, 15) if _font_path else pygame.font.SysFont("tahoma", 15, bold=True)
font_md = pygame.font.Font(_font_path, 20) if _font_path else pygame.font.SysFont("tahoma", 20, bold=True)
font_lg = pygame.font.Font(_font_path, 30) if _font_path else pygame.font.SysFont("tahoma", 30, bold=True)


class DamageText:
    def __init__(self, x, y, amount, color=WHITE, is_crit=False):
        self.x = x + random.randint(-15, 15)
        self.y = y - 20
        self.amount = int(amount) if isinstance(amount, (int, float)) else str(amount)
        self.color = color
        self.timer = 0.8
        self.font = font_lg if is_crit else font_md

    def update(self, dt):
        self.y -= 40 * dt
        self.timer -= dt

    def draw(self, surface):
        alpha = max(0, min(255, int((self.timer / 0.8) * 255)))
        txt = self.font.render(str(self.amount), True, self.color)
        txt.set_alpha(alpha)
        surface.blit(txt, (self.x - txt.get_width() // 2, self.y))


class EnemyBullet:
    def __init__(self, x, y, angle, damage, speed=450, max_range=5.5, color=YELLOW,
                 slow_dur=0.0, radius=6, aoe_radius=0.0):
        self.x = x
        self.y = y
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.damage = damage
        self.radius = radius
        self.aoe_radius = aoe_radius
        self.color = color
        self.slow_dur = slow_dur
        self.life = (max_range * SCALE) / speed

    def update(self, dt, player):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt

        hit_dist = max(self.radius, self.aoe_radius) + player.radius
        if math.hypot(player.x - self.x, player.y - self.y) <= self.radius + player.radius:
            player.take_damage(self.damage)
            if self.slow_dur > 0:
                if hasattr(player, "apply_slow"):
                    player.apply_slow(self.slow_dur)
                else:
                    player.slow_timer = max(getattr(player, "slow_timer", 0.0), self.slow_dur)
            self.life = 0
        elif self.life <= 0 and self.aoe_radius > 0:
            if math.hypot(player.x - self.x, player.y - self.y) <= hit_dist:
                player.take_damage(self.damage)

    def draw(self, surface):
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y)), self.radius, 2)
        if self.aoe_radius > 0:
            pygame.draw.circle(surface, RED, (int(self.x), int(self.y)), int(self.aoe_radius), 1)
class Enemy:
    def __init__(self, x, y, enemy_type="normal", wave=1):
        self.x = x
        self.y = y
        self.enemy_type = enemy_type
        self.hit_flash = 0
        self.stun_timer = 0.0
        self.slow_timer = 0.0
        self.kb_timer = 0.0
        self.kb_vx = 0.0
        self.kb_vy = 0.0
        self.knockup_timer = 0.0
        self.attack_range = 0.0
        self.attack_cd = 0.0
        self.bullets = []
        self.phys_def = 0.0
        self.mag_def = 0.0
        self.explosions = []

        if enemy_type == "tank":
            self.max_hp = 7500 + (wave - 1) * 150
            self.speed = 55
            self.damage = 80
            self.radius = 26
            self.base_color = DARK_ORANGE
            self.gold_reward = 25
        elif enemy_type == "fast":
            self.max_hp = 1500 + (wave - 1) * 40
            self.speed = 215
            self.damage = 150
            self.radius = 14
            self.base_color = FAST_YELLOW
            self.gold_reward = 15
        elif enemy_type == "frost":
            self.max_hp = 2500 + (wave - 1) * 80
            self.speed = 110
            self.damage = 45
            self.radius = 18
            self.base_color = (70, 180, 255)
            self.gold_reward = 15
            self.attack_range = 1.5 * SCALE
        elif enemy_type == "gunner":
            self.max_hp = 4000 + (wave - 1) * 35
            self.speed = 125
            self.damage = 22
            self.radius = 16
            self.base_color = (50, 220, 170)
            self.gold_reward = 15
            self.attack_range = 4.0 * SCALE
        elif enemy_type == "stunner":
            self.max_hp = 6000 + (wave - 1) * 120
            self.speed = 100
            self.damage = 25
            self.radius = 23
            self.base_color = (140, 60, 210)
            self.gold_reward = 20
        elif enemy_type == "boss":
            self.max_hp = 100000
            self.speed = 45
            self.damage = 400
            self.radius = 44
            self.base_color = (180, 20, 40)
            self.gold_reward = 300
            self.attack_range = 7.5 * SCALE
            self.phys_def = 1000.0
            self.mag_def = 1000.0
        else:
            self.max_hp = 1000 + (wave - 1) * 80
            self.speed = 110
            self.damage = 50
            self.radius = 18
            self.base_color = RED
            self.gold_reward = 10

        self.hp = self.max_hp

    def apply_stun(self, duration):
        self.stun_timer = max(self.stun_timer, duration)

    def apply_slow(self, duration):
        self.slow_timer = max(self.slow_timer, duration)

    def apply_knockback(self, angle, distance, duration=1.0):
        self.kb_timer = duration
        speed = distance / duration
        self.kb_vx = math.cos(angle) * speed
        self.kb_vy = math.sin(angle) * speed

    def apply_knockup(self, duration=0.5):
        self.knockup_timer = max(self.knockup_timer, duration)
    def update(self, dt, player):
        if self.hit_flash > 0:
            self.hit_flash -= dt
        if self.attack_cd > 0:
            self.attack_cd -= dt

        for b in self.bullets[:]:
            b.update(dt, player)
            if b.life <= 0:
                if getattr(b, "aoe_radius", 0) > 0:
                    self.explosions.append({"x": b.x, "y": b.y, "r": b.aoe_radius, "timer": 0.35})
                self.bullets.remove(b)

        for exp in self.explosions[:]:
            exp["timer"] -= dt
            if exp["timer"] <= 0:
                self.explosions.remove(exp)

        if self.kb_timer > 0:
            self.kb_timer -= dt
            self.x = max(self.radius, min(WIDTH - self.radius, self.x + self.kb_vx * dt))
            self.y = max(self.radius, min(HEIGHT - self.radius, self.y + self.kb_vy * dt))
            return

        if self.knockup_timer > 0:
            self.knockup_timer -= dt
            return

        if self.stun_timer > 0:
            self.stun_timer -= dt
            return

        if getattr(player, "is_invisible", False):
            return

        current_speed = self.speed
        if self.slow_timer > 0:
            self.slow_timer -= dt
            current_speed *= 0.5

        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.hypot(dx, dy)
        reach = self.radius + player.radius + self.attack_range

        if dist > reach and dist > 0:
            self.x += (dx / dist) * current_speed * dt
            self.y += (dy / dist) * current_speed * dt

        if dist <= reach:
            ang = math.atan2(dy, dx)
            if self.enemy_type == "frost":
                if self.attack_cd <= 0:
                    self.attack_cd = 1.2
                    self.bullets.append(EnemyBullet(self.x, self.y, ang, self.damage, speed=380, max_range=2.5, color=CYAN, slow_dur=1.5))
            elif self.enemy_type == "gunner":
                if self.attack_cd <= 0:
                    self.attack_cd = 0.35
                    self.bullets.append(EnemyBullet(self.x, self.y, ang, self.damage, speed=520, max_range=5.0, color=YELLOW))
            elif self.enemy_type == "stunner":
                if self.attack_cd <= 0:
                    self.attack_cd = 1.8
                    player.take_damage(self.damage)
                    if hasattr(player, "apply_stun"):
                        player.apply_stun(0.25)
                    else:
                        player.stun_timer = max(getattr(player, "stun_timer", 0.0), 1.0)
            elif self.enemy_type == "boss":
                if self.attack_cd <= 0:
                    self.attack_cd = 3.0
                    self.bullets.append(
                        EnemyBullet(self.x, self.y, ang, self.damage, speed=260,
                                    max_range=8.5, color=ORANGE, radius=18, aoe_radius=2.5 * SCALE)
                    )
            else:
                player.take_damage(self.damage)

    def take_damage(self, amount, damage_texts, color=WHITE, is_crit=False, dmg_type="physical"):
        self.hp -= amount
        self.hit_flash = 0.1
        damage_texts.append(DamageText(self.x, self.y, amount, color, is_crit))
        return amount

    def draw(self, surface):
        for exp in self.explosions:
            pygame.draw.circle(surface, ORANGE, (int(exp["x"]), int(exp["y"])), int(exp["r"]), 4)

        for b in self.bullets:
            b.draw(surface)

        y_offset = -12 if self.knockup_timer > 0 else 0
        color = WHITE if self.hit_flash > 0 else (PURPLE if self.slow_timer > 0 else self.base_color)
        pygame.draw.circle(surface, color, (int(self.x), int(self.y + y_offset)), self.radius)
        pygame.draw.circle(surface, BLACK, (int(self.x), int(self.y + y_offset)), self.radius, 2)

        if self.knockup_timer > 0:
            air_txt = font_sm.render("AIR!", True, CYAN)
            surface.blit(air_txt, (self.x - air_txt.get_width() // 2, self.y - self.radius - 38))
        elif self.stun_timer > 0:
            pygame.draw.ellipse(surface, YELLOW, (self.x - 16, self.y - self.radius - 24, 32, 10), 2)
            stun_txt = font_sm.render("STUN", True, YELLOW)
            surface.blit(stun_txt, (self.x - stun_txt.get_width() // 2, self.y - self.radius - 40))
        elif self.slow_timer > 0:
            slow_txt = font_sm.render("SLOW", True, CYAN)
            surface.blit(slow_txt, (self.x - slow_txt.get_width() // 2, self.y - self.radius - 26))

        if self.enemy_type == "boss":
            boss_txt = font_md.render("BOSS (DEF 1000)", True, RED)
            surface.blit(boss_txt, (self.x - boss_txt.get_width() // 2, self.y - self.radius - 34))

        bar_w = max(32, self.radius * 2)
        hp_ratio = max(0, self.hp / self.max_hp)
        pygame.draw.rect(surface, BLACK, (self.x - bar_w // 2, self.y - self.radius - 10, bar_w, 6))
        pygame.draw.rect(surface, GREEN if self.enemy_type in ("tank", "stunner") else RED,
                         (self.x - bar_w // 2, self.y - self.radius - 10, bar_w * hp_ratio, 6))

        # ================= card_system.py (ส่วนที่ 3 / 3) =================
        def apply_cards_to_game(player, enemies, card_stats, dt, damage_texts):
            if not getattr(player, "_card_initialized", False):
                player._card_initialized = True
                player._orig_take_damage = player.take_damage

                # เพิ่ม Max HP และ Max EP
                player.max_hp += card_stats["max_hp"]
                player.hp = player.max_hp
                player.max_ep += card_stats["max_ep"]
                player.ep = player.max_ep

                # เพิ่มความเร็วเคลื่อนที่ (รองรับทั้ง base_speed และ speed ทุกตัวละคร)
                if card_stats["move_spd"] > 0:
                    for spd_attr in ("base_speed", "speed", "move_speed"):
                        if hasattr(player, spd_attr):
                            setattr(player, spd_attr, getattr(player, spd_attr) + card_stats["move_spd"])

                # เพิ่มความเร็วโจมตี
                if card_stats["aspd"] > 0:
                    for aspd_attr in ("aa_base_interval", "aa_interval", "attack_interval"):
                        if hasattr(player, aspd_attr):
                            setattr(player, aspd_attr, getattr(player, aspd_attr) / (1.0 + card_stats["aspd"]))

                player.phys_def = card_stats["phys_def"]
                player.mag_def = card_stats["mag_def"]
                player._c_hp_regen_t = 2.0
                player._c41_heal_t = 0.0
                player._c41_cd = 0.0
                player._c42_shield = 0.0
                player._c42_cd = 0.0
                player._c43_stacks = 0
                player._c44_t = 10.0
                player._c46_cd = 0.0
                player._c47_buff_t = 0.0
                player._c47_cd = 0.0

                def hooked_take_damage(amount, dmg_type="physical"):
                    if dmg_type == "magic" and player._c42_shield > 0:
                        absorbed = min(player._c42_shield, amount)
                        player._c42_shield -= absorbed
                        amount -= absorbed
                        if amount <= 0:
                            return

                    armor = player.mag_def if dmg_type == "magic" else player.phys_def
                    red_pct = min(0.60, max(0.0, armor * 0.0001))
                    final_amt = amount * (1.0 - red_pct)

                    old_hp = player.hp
                    player._orig_take_damage(final_amt)
                    if player.hp < old_hp:
                        passives = card_stats["passives"]
                        if "4.1" in passives and player._c41_cd <= 0:
                            player._c41_cd = 5.0
                            player._c41_heal_t = 3.0
                            player._c41_val = 40.0 * passives["4.1"]
                        if "4.2" in passives and player._c42_cd <= 0:
                            player._c42_cd = 20.0
                            player._c42_shield = 200.0 * passives["4.2"]
                        if "4.7" in passives and player._c47_cd <= 0:
                            player._c47_cd = 8.0
                            player._c47_buff_t = 3.0

                player.take_damage = hooked_take_damage

            # นับถอยหลังคูลดาวน์เอฟเฟกต์การ์ด
            for attr in ("_c41_heal_t", "_c41_cd", "_c42_cd", "_c46_cd", "_c47_buff_t", "_c47_cd"):
                v = getattr(player, attr, 0.0)
                if v > 0:
                    setattr(player, attr, max(0.0, v - dt))

            # ฟื้นฟู EP ต่อวินาที
            if card_stats["ep_regen"] > 0:
                player.ep = min(player.max_ep, player.ep + card_stats["ep_regen"] * dt)

            if "4.4" in card_stats["passives"]:
                player._c44_t -= dt
                if player._c44_t <= 0:
                    player._c44_t += 10.0
                    player.ep = min(player.max_ep, player.ep + player.max_ep * 0.01 * card_stats["passives"]["4.4"])

            # ฟื้นฟูเลือดต่อเนื่องและเด้งตัวเลขสีเขียวทุก 2 วินาที
            if card_stats["hp_regen_5s"] > 0:
                hp_per_sec = card_stats["hp_regen_5s"] / 5.0
                if player.hp < player.max_hp:
                    player.hp = min(player.max_hp, player.hp + hp_per_sec * dt)
                    player._c_hp_regen_t -= dt
                    if player._c_hp_regen_t <= 0:
                        player._c_hp_regen_t = 2.0
                        damage_texts.append(DamageText(player.x, player.y - 25, f"+{int(hp_per_sec * 2)}", GREEN))

            if player._c41_heal_t > 0:
                player.hp = min(player.max_hp, player.hp + getattr(player, "_c41_val", 40.0) * dt)

            # ลดคูลดาวน์สกิล
            if card_stats["cdr"] > 0:
                extra_dt = dt * min(0.60, card_stats["cdr"])
                for cd_attr in ("s1_cd", "s2_cd", "s3_cd", "s4_cd"):
                    if getattr(player, cd_attr, 0.0) > 0:
                        setattr(player, cd_attr, max(0.0, getattr(player, cd_attr) - extra_dt))

            # เชื่อมระบบคำนวณดาเมจ คริติคอล และดูดเลือดเข้ากับศัตรูทุกตัว
            for e in enemies:
                if getattr(e, "_card_hooked", False):
                    continue
                e._card_hooked = True
                e._orig_take_damage = e.take_damage
                e._orig_apply_stun = e.apply_stun
                e._orig_apply_slow = e.apply_slow

                def make_enemy_hooks(enemy):
                    def hooked_enemy_dmg(amount, dmg_texts, color=WHITE, is_crit=False, dmg_type="physical"):
                        passives = card_stats["passives"]

                        # บวกโบนัสพลังโจมตีจากทั้งการ์ดกายภาพและเวทย์ให้เห็นผลชัดเจนทุกตัวละคร
                        bonus_atk = card_stats["phys_atk"] + card_stats["mag_atk"]
                        if "4.5" in passives:
                            bonus_atk += (amount + bonus_atk) * (0.10 * passives["4.5"])
                        amount += bonus_atk

                        # คำนวณโอกาสคริติคอลและความแรงคริ
                        if card_stats["crit_rate"] > 0 and random.random() < min(1.0, card_stats["crit_rate"]):
                            is_crit = True
                            amount *= (1.5 + card_stats["crit_dmg"])
                        elif is_crit and card_stats["crit_dmg"] > 0:
                            amount *= (1.0 + card_stats["crit_dmg"])

                        # คำนวณเกราะและการเจาะเกราะ
                        e_armor = getattr(enemy, "mag_def" if dmg_type == "magic" else "phys_def", 0.0)
                        pen = card_stats["armor_pen"]
                        if "4.3" in passives and player._c43_stacks > 0:
                            e_armor *= max(0.0, 1.0 - (0.05 * player._c43_stacks * passives["4.3"]))
                        rem_armor = max(0.0, e_armor - pen)
                        red_pct = min(0.60, rem_armor * 0.0001)
                        final_dmg = amount * (1.0 - red_pct)

                        res = enemy._orig_take_damage(final_dmg, dmg_texts, color, is_crit, dmg_type)

                        # คำนวณดูดเลือด
                        ls = card_stats["lifesteal"]
                        if player._c47_buff_t > 0 and "4.7" in passives:
                            ls += 0.08 * passives["4.7"]
                        if ls > 0 and final_dmg > 0:
                            heal = final_dmg * ls
                            player.hp = min(player.max_hp, player.hp + heal)

                        if "4.3" in passives:
                            player._c43_stacks = min(4, player._c43_stacks + 1)

                        if "4.6" in passives and player._c46_cd <= 0:
                            player._c46_cd = 3.0
                            bonus_m = 80.0 * passives["4.6"]
                            enemy._orig_take_damage(bonus_m, dmg_texts, PURPLE, False, "magic")

                        return res

                    def hooked_stun(dur):
                        enemy._orig_apply_stun(dur * (1.0 + card_stats["cc_dur"]))

                    def hooked_slow(dur):
                        enemy._orig_apply_slow(dur * (1.0 + card_stats["cc_dur"]))

                    enemy.take_damage = hooked_enemy_dmg
                    enemy.apply_stun = hooked_stun
                    enemy.apply_slow = hooked_slow

                make_enemy_hooks(e)

        SAVE_FILE = "save_data.json"

        def save_game_data(menu, cards):
            data = {
                "gold": menu.gold,
                "dmg_lv": menu.dmg_lv,
                "hp_lv": menu.hp_lv,
                "aspd_lv": menu.aspd_lv,
                "ep_reg_lv": menu.ep_reg_lv,
                "luck_lv": getattr(menu, "luck_lv", 0),
                "crit_lv": getattr(menu, "crit_lv", 0),
                "flat_dmg_lv": getattr(menu, "flat_dmg_lv", 0),
                "flat_hp_lv": getattr(menu, "flat_hp_lv", 0),
                "hp_reg_lv": getattr(menu, "hp_reg_lv", 0),
                "selected_hero": menu.selected_hero,
                "inventory": cards.inventory,
                "equipped": cards.equipped,
            }
            try:
                with open(SAVE_FILE, "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
            except Exception:
                pass

        def load_game_data(menu, cards):
            if not os.path.exists(SAVE_FILE):
                return
            try:
                with open(SAVE_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                menu.gold = data.get("gold", 200)
                menu.dmg_lv = data.get("dmg_lv", 0)
                menu.hp_lv = data.get("hp_lv", 0)
                menu.aspd_lv = data.get("aspd_lv", 0)
                menu.ep_reg_lv = data.get("ep_reg_lv", 0)
                menu.luck_lv = data.get("luck_lv", 0)
                menu.crit_lv = data.get("crit_lv", 0)
                menu.flat_dmg_lv = data.get("flat_dmg_lv", 0)
                menu.flat_hp_lv = data.get("flat_hp_lv", 0)
                menu.hp_reg_lv = data.get("hp_reg_lv", 0)
                menu.selected_hero = data.get("selected_hero", "KAELEN")
                cards.inventory = data.get("inventory", {})
                cards.equipped = data.get("equipped", [])
            except Exception:
                pass

        def reset_game_data(menu, cards):
            menu.gold = 200
            menu.dmg_lv = 0
            menu.hp_lv = 0
            menu.aspd_lv = 0
            menu.ep_reg_lv = 0
            menu.luck_lv = 0
            menu.crit_lv = 0
            menu.flat_dmg_lv = 0
            menu.flat_hp_lv = 0
            menu.hp_reg_lv = 0
            cards.inventory.clear()
            cards.equipped.clear()
            cards.selected_card_id = None
            cards.last_pulled_id = None
            save_game_data(menu, cards)

