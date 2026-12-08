import pygame
import inspect

class _DualList(list):
    def __init__(self, items, idx):
        super().__init__(items)
        self._idx = idx
    def __gt__(self, other): return self[self._idx] > other
    def __lt__(self, other): return self[self._idx] < other
    def __ge__(self, other): return self[self._idx] >= other
    def __le__(self, other): return self[self._idx] <= other
    def __sub__(self, other): return self[self._idx] - other
    def __rsub__(self, other): return other - self[self._idx]
    def __getitem__(self, item):
        if isinstance(item, int):
            return super().__getitem__(item)
        return super().__getitem__(self._idx)

class HeroBridgeMixin:
    def _setup_bridge(self, tree_dmg_bonus=0.0, tree_hp_bonus=0.0, ep_costs=(20, 30, 40, 60)):
        self.lv = 1
        self.level = 1
        self.tree_dmg_bonus = float(tree_dmg_bonus)
        self.max_hp = float(self.max_hp) * (1.0 + float(tree_hp_bonus))
        self.hp = self.max_hp

        self._orig_max_cd = tuple(self.max_cd)
        self._orig_ep_cost = tuple(ep_costs)
        self.s1_ep, self.s2_ep, self.s3_ep, self.s4_ep = self._orig_ep_cost
        self.s1_cd = self.s2_cd = self.s3_cd = self.s4_cd = 0.0

        self.last_move_dir = (1.0, 0.0)
        self.last_mouse_pos = (self.x + 100, self.y)
        self._cached_enemies = list()
        self._cached_minions = list()

        self._orig_update = self.update
        self._orig_draw = self.draw
        self._orig_basic = getattr(self, "basic_attack", None)
        self._orig_s1 = getattr(self, "cast_skill_1", None)
        self._orig_s2 = getattr(self, "cast_skill_2", None)
        self._orig_s3 = getattr(self, "start_skill_3", getattr(self, "cast_skill_3", None))
        self._orig_s4 = getattr(self, "cast_skill_4", None)

        self.update = self._bridge_update
        self.draw = self._bridge_draw
        self.basic_attack = self._bridge_basic
        self.cast_skill_1 = lambda pos, en, dt_list=None: self._bridge_cast(1, pos, en)
        self.cast_skill_2 = lambda pos, en, dt_list=None: self._bridge_cast(2, pos, en)
        self.cast_skill_3 = lambda pos, en, dt_list=None: self._bridge_cast(3, pos, en)
        self.cast_skill_4 = lambda pos, en, dt_list=None: self._bridge_cast(4, pos, en)

    def _call_flex(self, fn, tx, ty, enemies):
        if not callable(fn):
            return
        params = list(inspect.signature(fn).parameters.keys())
        w, h = getattr(self, "_screen_size", (1280, 720))
        minions = getattr(self, "_cached_minions", list())
        args = []
        for p in params:
            if p in ("tx", "target_x"): args.append(tx)
            elif p in ("ty", "target_y"): args.append(ty)
            elif p == "enemies": args.append(enemies)
            elif p == "minions": args.append(minions)
            elif p == "width": args.append(w)
            elif p == "height": args.append(h)
        fn(*args)

    def _bridge_basic(self, target_pos, enemies, damage_texts=None):
        tx, ty = target_pos
        self.level = getattr(self, "lv", 1)
        self._call_flex(self._orig_basic, tx, ty, enemies)

    def _bridge_cast(self, idx, target_pos, enemies):
        tx, ty = target_pos
        self.level = getattr(self, "lv", 1)
        old_cds = [self.s1_cd, self.s2_cd, self.s3_cd, self.s4_cd]

        self.cd = _DualList(old_cds, idx - 1)
        self.max_cd = _DualList(self._orig_max_cd, idx - 1)
        self.ep_cost = _DualList(self._orig_ep_cost, idx - 1)

        fn = (self._orig_s1, self._orig_s2, self._orig_s3, self._orig_s4)[idx - 1]
        self._call_flex(fn, tx, ty, enemies)

        # อัปเดตคูลดาวน์เฉพาะสกิลที่กด (idx - 1) เท่านั้น ไม่กระทบสกิลอื่น
        new_cd_val = self.cd[idx - 1] if isinstance(self.cd, list) else self.cd
        old_cds[idx - 1] = new_cd_val
        self.s1_cd, self.s2_cd, self.s3_cd, self.s4_cd = old_cds
        self.cd = list(old_cds)
        self.max_cd = list(self._orig_max_cd)
        self.ep_cost = list(self._orig_ep_cost)

    def _bridge_update(self, dt, keys, mouse_pos, enemies, damage_texts=None):
        self.level = getattr(self, "lv", 1)
        self.cd = [self.s1_cd, self.s2_cd, self.s3_cd, self.s4_cd]
        w, h = getattr(self, "_screen_size", (1280, 720))
        minions = getattr(self, "_cached_minions", list())

        class _MoveKeys:
            def __getitem__(self, k):
                if k == pygame.K_d: return keys[pygame.K_d] or keys[pygame.K_RIGHT]
                if k == pygame.K_a: return keys[pygame.K_a] or keys[pygame.K_LEFT]
                if k == pygame.K_s: return keys[pygame.K_s] or keys[pygame.K_DOWN]
                if k == pygame.K_w: return keys[pygame.K_w] or keys[pygame.K_UP]
                return keys[k]

        self._orig_update(dt, _MoveKeys(), enemies, minions, w, h)
        if keys[pygame.K_SPACE]:
            self._bridge_basic(mouse_pos, enemies, damage_texts)
        self.s1_cd, self.s2_cd, self.s3_cd, self.s4_cd = self.cd

    def _bridge_draw(self, surface, mouse_pos=None):
        self._orig_draw(surface)
