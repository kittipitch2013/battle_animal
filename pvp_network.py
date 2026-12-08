import socket
import threading
import json
import time


def get_local_ip():
    """ดึงเลข IPv4 ของเครื่อง (รองรับทั้ง LAN และ Radmin VPN / ZeroTier)"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


class PvPNetworkManager:
    def __init__(self, port=5555):
        self.port = port
        self.sock = None
        self.running = False
        self.is_host = False
        self.connected = False
        self.peer_addr = None
        self.status_msg = "ยังไม่เชื่อมต่อ"
        self.last_recv_time = 0.0

        # ข้อมูลฝั่งตรงข้าม (อัปเดตอัตโนมัติผ่าน Thread)
        self.lock = threading.Lock()
        self.remote_hero = "PLAYER"
        self.remote_ready = False
        self.remote_input = {
            "move": [0.0, 0.0],
            "mouse": (640, 360),
            "actions": [],  # เก็บคิวปุ่มที่กด เช่น ["AA", "Z", "X", "C", "V", "Q", "E"]
        }
        self.latest_world_state = None
        self.match_start_signal = False

    def close(self):
        """ปิดการเชื่อมต่อและล้างค่าเมื่อออกจากห้อง"""
        self.running = False
        self.connected = False
        self.is_host = False
        self.peer_addr = None
        self.remote_ready = False
        self.match_start_signal = False
        self.latest_world_state = None
        if self.sock:
            try:
                self.sock.close()
            except Exception:
                pass
            self.sock = None
        self.status_msg = "ปิดการเชื่อมต่อแล้ว"

    # =========================================================
    # 1. ส่วนของหัวหน้าห้อง (HOST)
    # =========================================================
    def start_host(self):
        self.close()
        self.is_host = True
        self.running = True
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.sock.bind(("0.0.0.0", self.port))
            self.sock.settimeout(0.5)
            my_ip = get_local_ip()
            self.status_msg = f"รอเพื่อนเข้าร่วม... IP: {my_ip}"
            threading.Thread(target=self._listen_loop, daemon=True).start()
            return True
        except Exception as e:
            self.status_msg = f"เปิดห้องไม่สำเร็จ: {e}"
            self.running = False
            return False

    # =========================================================
    # 2. ส่วนของผู้เข้าร่วมห้อง (CLIENT)
    # =========================================================
    def join_host(self, host_ip):
        self.close()
        self.is_host = False
        self.running = True
        host_ip = host_ip.strip()
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.sock.settimeout(0.5)
            self.peer_addr = (host_ip, self.port)
            self.status_msg = f"กำลังเชื่อมต่อ {host_ip}..."
            threading.Thread(target=self._listen_loop, daemon=True).start()
            # ส่งแพ็กเกจขอเข้าร่วมห้องทันที
            self._send_raw({"type": "JOIN"})
            return True
        except Exception as e:
            self.status_msg = f"IP ไม่ถูกต้อง: {e}"
            self.running = False
            return False

    # =========================================================
    # 3. ระบบรับ-ส่งข้อมูลเบื้องหลัง (UDP Packets)
    # =========================================================
    def _send_raw(self, payload_dict, addr=None):
        if not self.sock or not self.running:
            return
        target = addr or self.peer_addr
        if not target:
            return
        try:
            raw = json.dumps(payload_dict, separators=(",", ":")).encode("utf-8")
            self.sock.sendto(raw, target)
        except Exception:
            pass

    def _listen_loop(self):
        while self.running and self.sock:
            try:
                data, addr = self.sock.recvfrom(65535)
                msg = json.loads(data.decode("utf-8"))
                self._handle_packet(msg, addr)
            except socket.timeout:
                # Client ส่ง JOIN ซ้ำจนกว่า Host จะตอบรับ
                if not self.is_host and not self.connected and self.peer_addr:
                    self._send_raw({"type": "JOIN"})
                # เช็กหลุดการเชื่อมต่อ (เกิน 6 วินาทีไม่ได้รับข้อมูล)
                if self.connected and (time.time() - self.last_recv_time > 6.0):
                    self.connected = False
                    self.status_msg = "ขาดการเชื่อมต่อกับคู่ต่อสู้"
            except Exception:
                continue

    def _handle_packet(self, msg, addr):
        ptype = msg.get("type")
        self.last_recv_time = time.time()

        with self.lock:
            if self.is_host:
                if ptype == "JOIN":
                    self.peer_addr = addr
                    self.connected = True
                    self.status_msg = f"เพื่อนเข้าร่วมแล้ว ({addr[0]})"
                    self._send_raw({"type": "WELCOME"}, addr)

                elif ptype == "LOBBY_INFO":
                    self.remote_hero = msg.get("hero", "PLAYER")
                    self.remote_ready = msg.get("ready", False)

                elif ptype == "INPUT":
                    self.remote_input["move"] = msg.get("move", [0.0, 0.0])
                    self.remote_input["mouse"] = msg.get("mouse", [640, 360])
                    acts = msg.get("actions", [])
                    if acts:
                        self.remote_input["actions"].extend(acts)

            else:
                # ฝั่ง Client
                if ptype == "WELCOME":
                    self.connected = True
                    self.status_msg = "เชื่อมต่อห้องสำเร็จ!"

                elif ptype == "LOBBY_INFO":
                    self.remote_hero = msg.get("hero", "PLAYER")
                    self.remote_ready = msg.get("ready", False)
                    if msg.get("start", False):
                        self.match_start_signal = True

                elif ptype == "STATE":
                    self.latest_world_state = msg.get("data")
                    if isinstance(self.latest_world_state, dict) and self.latest_world_state.get("started"):
                        self.match_start_signal = True

    # =========================================================
    # 4. ฟังก์ชันเรียกใช้งานจาก main.py ในแต่ละเฟรม
    # =========================================================
    def send_lobby_info(self, my_hero, is_ready, start_match=False):
        """ส่งข้อมูลเลือกฮีโร่และสถานะพร้อม (Ready) ในหน้าห้องรอ"""
        self._send_raw({
            "type": "LOBBY_INFO",
            "hero": my_hero,
            "ready": is_ready,
            "start": start_match,
        })

    def send_client_input(self, move_vec, mouse_pos, action_queue):
        """Client ส่งปุ่มเดิน + เมาส์ + สกิลที่กด ไปให้ Host"""
        if self.is_host or not self.connected:
            return
        self._send_raw({
            "type": "INPUT",
            "move": [round(move_vec[0], 2), round(move_vec[1], 2)],
            "mouse": [int(mouse_pos[0]), int(mouse_pos[1])],
            "actions": list(action_queue),
        })

    def pop_remote_actions(self):
        """Host ดึงคิวสกิลที่ Client กดมาประมวลผลแล้วล้างคิว"""
        with self.lock:
            acts = list(self.remote_input["actions"])
            self.remote_input["actions"].clear()
            return acts, tuple(self.remote_input["move"]), tuple(self.remote_input["mouse"])

    def send_world_state(self, state_dict):
        """Host ส่งพิกัดและเลือดของทั้ง 2 ฝั่งให้ Client วาดภาพ"""
        if not self.is_host or not self.connected:
            return
        self._send_raw({
            "type": "STATE",
            "data": state_dict,
        })

    def get_world_state(self):
        """Client ดึงข้อมูลล่าสุดมาวาดบนหน้าจอ"""
        with self.lock:
            return self.latest_world_state
