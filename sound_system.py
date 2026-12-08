# ================= sound_system.py (ส่วนที่ 1 / 3) =================
import pygame
import math
import array
import random
import threading

MUSIC_SCALES = [
    [261.63, 293.66, 329.63, 392.00, 440.00, 523.25, 587.33, 659.25],  # 0: ผจญภัยสดใส
    [220.00, 246.94, 261.63, 293.66, 329.63, 349.23, 392.00, 440.00],  # 1: ต่อสู้ดุดัน
    [196.00, 220.00, 233.08, 261.63, 293.66, 311.13, 349.23, 392.00],  # 2: ลึกลับน่าเกรงขาม
    [164.81, 174.61, 207.65, 220.00, 246.94, 261.63, 311.13, 329.63],  # 3: ทะเลทราย
    [146.83, 164.81, 174.61, 196.00, 220.00, 246.94, 261.63, 293.66],  # 4: นักรบโบราณ
    [293.66, 329.63, 369.99, 440.00, 493.88, 587.33, 659.25, 739.99],  # 5: วีรบุรุษสวรรค์
    [246.94, 277.18, 293.66, 329.63, 369.99, 392.00, 440.00, 493.88],  # 6: ปราสาทมืด
    [329.63, 349.23, 415.30, 440.00, 493.88, 523.25, 622.25, 659.25],  # 7: ภูเขาไฟลาวา
    [261.63, 293.66, 311.13, 392.00, 415.30, 523.25, 587.33, 622.25],  # 8: ป่าไผ่/ซากุระ
    [174.61, 196.00, 207.65, 233.08, 261.63, 277.18, 311.13, 349.23],  # 9: อวกาศ/ไซเบอร์

]
# ลดความถี่โน้ตลง 1 อ็อกเทฟ (x0.5) เพื่อให้เสียงดนตรีทุ้มนุ่ม ไม่แหลมบาดหู
MUSIC_SCALES = [[f * 0.5 for f in sc] for sc in MUSIC_SCALES]

class SoundSystem:
    def __init__(self):
        self.enabled = True
        self.bgm_volume = 0.24
        self.sfx_volume = 0.36
        self.current_track_key = None
        self.playing_track_key = None
        self.bgm_cache = {}
        self.building_tracks = set()
        self.sfx_sounds = {}
        self.bgm_channel = None
        self.ready = False

        self.stage_track_map = self._build_stage_track_map()

        try:
            if pygame.mixer.get_init():
                pygame.mixer.quit()
            pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=1024)
            pygame.mixer.set_num_channels(24)
            pygame.mixer.set_reserved(1)  # ล็อก Channel 0 ไว้ให้เพลง BGM โดยเฉพาะ ห้ามเอฟเฟกต์มาแย่ง!
            self.bgm_channel = pygame.mixer.Channel(0)
            self._build_all_sfx()
            self.ready = True
        except Exception as e:
            print("Sound Init Error:", e)
            self.ready = False
    def _build_stage_track_map(self):
        rng = random.Random(20261130)
        tracks = list(range(1, 31))
        rng.shuffle(tracks)
        mapping = {}
        for st in range(1, 301):
            if st <= 30:
                if st in (7, 14, 21, 28):
                    mapping[st] = tracks[(st - 3) % 30]
                else:
                    mapping[st] = tracks[st - 1]
            else:
                mapping[st] = rng.randint(1, 30)
        return mapping
# ================= sound_system.py (ส่วนที่ 2 / 3) =================
    def _oscillator(self, wave_type, phase):
        ang = 2.0 * math.pi * (phase % 1.0)
        base_sine = math.sin(ang)
        if wave_type == "square":
            # ซอฟต์สแควร์: ทุ้มนุ่ม ไม่แหลมบาดหู
            return base_sine * 0.75 + math.sin(ang * 2.0) * 0.15
        elif wave_type == "saw":
            # ซอฟต์ซอว์: อุ่นและมีมิติ
            return base_sine * 0.70 + math.sin(ang * 2.0) * 0.22 + math.sin(ang * 3.0) * 0.08
        elif wave_type == "pulse":
            return base_sine * 0.80 + math.cos(ang * 2.0) * 0.15
        else:
            # เพียวไซน์นุ่มนวล (เหมือนเสียงเปียโนไฟฟ้า/ฮาร์ป)
            return base_sine * 0.90 + math.sin(ang * 2.0) * 0.10
    def _generate_60sec_bgm(self, track_id):
        sr = 22050
        target_samples = sr * 12
        buf = array.array("h")
        vol = self.bgm_volume

        if track_id == 0:
            # ================= เพลงหน้า LOBBY: แนวผ่อนคลาย สบายๆ (Relaxing Meadow) =================
            rng = random.Random(7777)
            scale = MUSIC_SCALES[0]
            bpm = 76
            beat_dur = 60.0 / bpm
            phrases = []
            chord_roots = [0, 3, 4, 2]
            for p_idx in range(4):
                phrase = []
                root_idx = chord_roots[p_idx % len(chord_roots)]
                bass_f = scale[root_idx] * 0.5
                arp_notes = [scale[root_idx], scale[(root_idx + 2) % len(scale)], scale[(root_idx + 4) % len(scale)], scale[(root_idx + 2) % len(scale)]]
                for step_i in range(8):
                    lead_f = arp_notes[step_i % 4] * (2.0 if step_i in (2, 6) and rng.random() < 0.45 else 1.0)
                    phrase.append((lead_f, bass_f, 1.0))
                phrases.append(phrase)

            phrase_order = [0, 1, 2, 3, 0, 2, 1, 3]
            p_cursor = 0
            while len(buf) < target_samples:
                cur_phrase = phrases[phrase_order[p_cursor % len(phrase_order)]]
                p_cursor += 1
                for lead_f, bass_f, beats in cur_phrase:
                    if len(buf) >= target_samples:
                        break
                    n_samp = min(target_samples - len(buf), int(sr * beat_dur * beats))
                    inv_n = 1.0 / max(1, n_samp)
                    for i in range(n_samp):
                        t = i / sr
                        prog = i * inv_n
                        env_lead = min(1.0, i / 450.0) * ((1.0 - prog * 0.65) ** 1.2)
                        env_bass = min(1.0, i / 600.0) * (1.0 - prog * 0.35)
                        lead_v = self._oscillator("triangle", lead_f * t) * env_lead
                        bass_v = math.sin(2.0 * math.pi * bass_f * t) * env_bass * 0.40
                        mix = (lead_v * 0.62 + bass_v * 0.38) * vol * 0.90
                        buf.append(int(max(-32767, min(32767, mix * 32767))))
            return buf.tobytes()

        # ================= เพลงฉากต่อสู้ (STAGE): 6 สไตล์สู้รบไม่ซ้ำกัน! =================
        rng = random.Random(track_id * 6151)
        style_id = (track_id % 6) + 1  # แบ่งเป็น 6 สไตล์ (1..6)

        if style_id == 1:
            # 1. Heavy Metal / Boss Rock (ร็อกหนักหน่วง กลองรัว)
            scale = MUSIC_SCALES[1]
            bpm = 148 + (track_id % 10)
            wave_lead, wave_bass = "saw", "saw"
            drum_pat = ["KICK", "KICK", "SNARE", "KICK", "KICK", "HAT", "SNARE", "KICK"] * 2
        elif style_id == 2:
            # 2. Cyberpunk / Techno Battle (ไซเบอร์อิเล็กทรอนิกส์ เบสเด้ง)
            scale = MUSIC_SCALES[9]
            bpm = 136 + (track_id % 12)
            wave_lead, wave_bass = "pulse", "square"
            drum_pat = ["KICK", "HAT", "SNARE", "HAT", "KICK", "KICK", "SNARE", "HAT"] * 2
        elif style_id == 3:
            # 3. War Drums / Tribal March (กลองศึกเดินทัพ ฮึกเหิม)
            scale = MUSIC_SCALES[4]
            bpm = 126 + (track_id % 10)
            wave_lead, wave_bass = "triangle", "square"
            drum_pat = ["KICK", "TOM", "TOM", "SNARE", "KICK", "TOM", "KICK", "SNARE"] * 2
        elif style_id == 4:
            # 4. Oriental / Samurai Duel (ดวลดาบจอมยุทธ์ กลองไทโกะ)
            scale = MUSIC_SCALES[8]
            bpm = 140 + (track_id % 14)
            wave_lead, wave_bass = "triangle", "saw"
            drum_pat = ["KICK", None, "TOM", "SNARE", "TOM", "KICK", "SNARE", "TOM"] * 2
        elif style_id == 5:
            # 5. Speed Frenzy / Breakbeat (ไล่ล่าความเร็วสูง จังหวะขัด)
            scale = MUSIC_SCALES[7]
            bpm = 156 + (track_id % 12)
            wave_lead, wave_bass = "square", "triangle"
            drum_pat = ["KICK", "HAT", "HAT", "SNARE", "HAT", "KICK", "SNARE", "HAT"] * 2
        else:
            # 6. Dark Orchestral / Epic Boss (ออร์เคสตร้าบอสใหญ่ ทรงพลัง)
            scale = MUSIC_SCALES[6]
            bpm = 130 + (track_id % 10)
            wave_lead, wave_bass = "saw", "triangle"
            drum_pat = ["KICK", None, "KICK", "SNARE", None, "KICK", "SNARE", "TOM"] * 2

        beat_dur = 60.0 / bpm
        if style_id in (1, 6):
            chord_prog = [0, 3, 4, 5]
        elif style_id in (3, 4):
            chord_prog = [0, 2, 3, 1]
        else:
            chord_prog = [0, 5, 3, 4]
        phrases = []

        for p_idx in range(4):
            phrase = []
            c_root = chord_prog[p_idx % len(chord_prog)]
            # สร้างเมโลดี้ 8 โน้ตที่ต่างกันในแต่ละท่อนและแต่ละสไตล์
            melody_seq = []
            for m_i in range(8):
                if rng.random() < 0.16 and m_i not in (0, 4):
                    melody_seq.append(-1)
                else:
                    if style_id == 2:  # Arpeggio ขึ้นลงไวๆ
                        n_i = (c_root + [0, 2, 4, 7, 4, 2, 5, 2][m_i]) % len(scale)
                    elif style_id == 4:  # สำเนียงเอเชียกระโดดคู่ 4 คู่ 5
                        n_i = (c_root + rng.choice([0, 1, 3, 4, 5, 7])) % len(scale)
                    else:
                        n_i = (c_root + rng.choice([0, 0, 2, 3, 4, 5, 7])) % len(scale)
                    melody_seq.append(n_i)

            for step_i in range(16):
                m_idx = melody_seq[step_i // 2]
                if m_idx < 0 or (step_i % 2 == 1 and style_id in (3, 6) and rng.random() < 0.5):
                    note_f = 0.0
                else:
                    oct_mult = 2.0 if (step_i % 4 == 0 or (style_id == 2 and step_i % 2 == 1)) else 1.0
                    note_f = scale[m_idx] * oct_mult

                # ไลน์เบสต่างกันตามสไตล์ (เบสเดินจังหวะ / เบสเด้ง / เบสคุมคอร์ด)
                if style_id == 2 and step_i % 2 == 1:
                    bass_f = scale[c_root] * 1.0  # Off-beat Octave Bass
                elif style_id == 1:
                    bass_f = scale[0 if step_i % 4 != 3 else c_root] * 0.5  # Pedal Metal Bass
                else:
                    b_shift = 0 if step_i < 8 else (2 if p_idx % 2 == 1 else 0)
                    bass_f = scale[(c_root + b_shift) % len(scale)] * 0.5

                drum_type = drum_pat[step_i % len(drum_pat)]
                phrase.append((note_f, bass_f, 0.5, drum_type))
            phrases.append(phrase)

        phrase_order = [0, 1, 0, 2, 1, 3, 2, 3]
        p_cursor = 0
        drum_rng = random.Random(track_id * 99)

        while len(buf) < target_samples:
            cur_phrase = phrases[phrase_order[p_cursor % len(phrase_order)]]
            p_cursor += 1
            for lead_f, bass_f, beats, drum_type in cur_phrase:
                if len(buf) >= target_samples:
                    break
                n_samp = min(target_samples - len(buf), int(sr * beat_dur * beats))
                inv_n = 1.0 / max(1, n_samp)
                for i in range(n_samp):
                    t = i / sr
                    prog = i * inv_n
                    decay_pow = 1.6 if style_id in (1, 2, 5) else 1.1
                    env_lead = min(1.0, i / 65.0) * ((1.0 - prog * 0.72) ** decay_pow)
                    env_bass = min(1.0, i / 55.0) * (1.0 - prog * 0.45)

                    lead_v = self._oscillator(wave_lead, lead_f * t) * env_lead if lead_f > 0 else 0.0
                    # เพิ่มเสียงประสานคู่ 5 (Power Chord) สำหรับสไตล์ร็อกและออร์เคสตร้า
                    if lead_f > 0 and style_id in (1, 6):
                        lead_v = lead_v * 0.72 + self._oscillator("triangle", lead_f * 1.498 * t) * env_lead * 0.28

                    bass_v = self._oscillator(wave_bass, bass_f * t) * env_bass * 0.55

                    drum_v = 0.0
                    if drum_type == "KICK" and t < 0.14:
                        kp = t / 0.14
                        kf = 140.0 * ((1.0 - kp) ** 2.2) + 38.0
                        drum_v = math.sin(2.0 * math.pi * kf * t) * ((1.0 - kp) ** 1.8) * 0.85
                    elif drum_type == "TOM" and t < 0.16:
                        tp = t / 0.16
                        tf = 190.0 * ((1.0 - tp) ** 1.6) + 75.0
                        drum_v = math.sin(2.0 * math.pi * tf * t) * ((1.0 - tp) ** 1.5) * 0.75
                    elif drum_type == "SNARE" and t < 0.11:
                        sp = t / 0.11
                        drum_v = (drum_rng.uniform(-1.0, 1.0) * 0.65 + math.sin(2.0 * math.pi * 175.0 * t) * 0.4) * ((1.0 - sp) ** 2.0) * 0.65
                    elif drum_type == "HAT" and t < 0.04:
                        hp = t / 0.04
                        drum_v = drum_rng.uniform(-1.0, 1.0) * ((1.0 - hp) ** 2.5) * 0.24

                    mix = (lead_v * 0.48 + bass_v * 0.32 + drum_v * 0.42) * vol * 1.15
                    buf.append(int(max(-32767, min(32767, mix * 32767))))

        return buf.tobytes()

    def _build_bgm_async(self, track_id):
        try:
            raw_bytes = self._generate_60sec_bgm(track_id)
            if not hasattr(self, "raw_bgm_buffers"):
                self.raw_bgm_buffers = {}
            self.raw_bgm_buffers[track_id] = raw_bytes
        except Exception as e:
            print("BGM Build Error:", e)
        finally:
            self.building_tracks.discard(track_id)
# ================= sound_system.py (ส่วนที่ 3 / 3) =================
    def _make_sfx(self, notes, wave="triangle", noise=False, vol=0.4):
        sr = 22050
        buf = array.array("h")
        for f1, f2, dur in notes:
            n_samp = int(sr * dur)
            for i in range(n_samp):
                prog = i / max(1, n_samp)
                freq = f1 + (f2 - f1) * prog
                env = min(1.0, i / 80.0) * ((1.0 - prog) ** 1.3)
                if noise:
                    val = random.uniform(-1.0, 1.0)
                else:
                    val = self._oscillator(wave, freq * (i / sr))
                buf.append(int(max(-32767, min(32767, val * env * vol * self.sfx_volume * 32767))))
        return pygame.mixer.Sound(buffer=buf.tobytes())

    def _build_all_sfx(self):
        self.sfx_sounds["MENU"] = self._make_sfx([(660, 880, 0.05), (880, 1046, 0.06)], wave="triangle", vol=0.7)
        self.sfx_sounds["QUEST"] = self._make_sfx([
            (523.25, 523.25, 0.09), (659.25, 659.25, 0.09),
            (783.99, 783.99, 0.09), (1046.5, 1046.5, 0.24)
        ], wave="triangle", vol=0.95)
        self.sfx_sounds["AA"] = self._make_sfx([(460, 170, 0.09)], wave="saw", vol=0.65)
        self.sfx_sounds["SKILL_Z"] = self._make_sfx([(320, 740, 0.14)], wave="saw", vol=0.80)
        self.sfx_sounds["SKILL_X"] = self._make_sfx([(260, 880, 0.17)], wave="square", vol=0.80)
        self.sfx_sounds["SKILL_C"] = self._make_sfx([(580, 220, 0.12), (280, 920, 0.14)], wave="triangle", vol=0.85)
        self.sfx_sounds["SKILL_V"] = self._make_sfx([
            (180, 420, 0.14), (240, 760, 0.18), (360, 1180, 0.28)
        ], wave="saw", vol=1.0)
        self.sfx_sounds["GACHA_TICK"] = self._make_sfx([(980, 1120, 0.03)], wave="triangle", vol=0.55)
        self.sfx_sounds["GACHA_WIN"] = self._make_sfx([
            (440, 554, 0.08), (554, 659, 0.08), (659, 880, 0.10), (880, 1318, 0.30)
        ], wave="triangle", vol=1.0)
        self.sfx_sounds["HONOR"] = self._make_sfx([
            (392.0, 392.0, 0.10), (493.88, 493.88, 0.10),
            (587.33, 587.33, 0.10), (783.99, 987.77, 0.32)
        ], wave="triangle", vol=0.95)
        self.sfx_sounds["UPGRADE"] = self._make_sfx([(480, 720, 0.08), (720, 1080, 0.16)], wave="triangle", vol=0.85)
        self.sfx_sounds["HIT"] = self._make_sfx([(220, 75, 0.08)], noise=True, vol=0.55)
        self.sfx_sounds["KILL"] = self._make_sfx([(300, 95, 0.14)], wave="square", vol=0.65)
        self.sfx_sounds["VICTORY"] = self._make_sfx([
            (523.25, 523.25, 0.12), (523.25, 523.25, 0.12), (523.25, 523.25, 0.12),
            (659.25, 659.25, 0.25), (587.33, 587.33, 0.15), (659.25, 659.25, 0.15),
            (783.99, 1046.5, 0.45)
        ], wave="triangle", vol=1.0)
        self.sfx_sounds["GAMEOVER"] = self._make_sfx([
            (392.0, 369.99, 0.28), (349.23, 329.63, 0.28),
            (311.13, 293.66, 0.28), (261.63, 196.00, 0.55)
        ], wave="triangle", vol=0.95)

    def update_bgm(self, game_state, stage_num=1):
        if not self.ready or self.bgm_channel is None:
            return
        if not self.enabled:
            if self.playing_track_key is not None:
                self.bgm_channel.stop()
                self.playing_track_key = None
                self.current_track_key = None
            return

        if game_state == "PLAYING":
            track_id = self.stage_track_map.get(int(stage_num), ((int(stage_num) - 1) % 30) + 1)
            target_key = f"STAGE_{track_id}"
        elif game_state in ("VICTORY", "GAMEOVER"):
            if self.playing_track_key is not None:
                self.bgm_channel.stop()
                self.playing_track_key = None
                self.current_track_key = None
            return
        else:
            track_id = 0
            target_key = "LOBBY"

        if target_key != self.current_track_key:
            self.bgm_channel.stop()
            self.current_track_key = target_key
            self.playing_track_key = None

        if self.playing_track_key != target_key:
            if hasattr(self, "raw_bgm_buffers") and track_id in self.raw_bgm_buffers:
                raw_data = self.raw_bgm_buffers.pop(track_id)
                self.bgm_cache[track_id] = pygame.mixer.Sound(buffer=raw_data)

            if track_id in self.bgm_cache:
                self.bgm_channel.play(self.bgm_cache[track_id], loops=-1)
                self.playing_track_key = target_key
            elif track_id not in self.building_tracks:
                self.building_tracks.add(track_id)
                threading.Thread(target=self._build_bgm_async, args=(track_id,), daemon=True).start()
        elif not self.bgm_channel.get_busy() and track_id in self.bgm_cache:
            # ถ้าเพลงหยุดเล่นไปเองให้สั่งเล่นต่อทันที
            self.bgm_channel.play(self.bgm_cache[track_id], loops=-1)

    def play_sfx(self, sfx_name):
        if not self.ready or not self.enabled:
            return
        snd = self.sfx_sounds.get(sfx_name)
        if snd:
            ch = pygame.mixer.find_channel(True)
            if ch is not None and ch != self.bgm_channel:
                ch.play(snd)

    def toggle(self):
        self.enabled = not self.enabled
        if not self.enabled and self.ready and self.bgm_channel is not None:
            self.bgm_channel.stop()
            self.playing_track_key = None
            self.current_track_key = None
        return self.enabled
