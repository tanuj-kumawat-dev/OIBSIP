# server.py
import socket
import threading
import json
from datetime import datetime
import database as db

HOST, PORT = "127.0.0.1", 55555

class ChatServer:
    def __init__(self):
        db.init_db()
        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server.bind((HOST, PORT))
        self.server.listen()
        self.clients = {}  # {sock: {"user": str, "room": str}}
        self.lock = threading.Lock()
        print(f"[SERVER STARTED] Listening on {HOST}:{PORT}...")

    def broadcast(self, room: str, data: dict):
        msg = json.dumps(data).encode('utf-8')
        with self.lock:
            for sock, info in list(self.clients.items()):
                if info.get("room") == room:
                    try:
                        sock.send(msg)
                    except Exception:
                        self.remove(sock)

    def handle_client(self, sock, addr):
        print(f"[CONNECTED] Client connected from {addr}")
        user = None
        while True:
            try:
                raw = sock.recv(1024).decode('utf-8')
                if not raw:
                    break
                req = json.loads(raw)
                t = req.get("type")

                if t == "REGISTER":
                    ok, msg = db.register_user(req["user"], req["pass"])
                    sock.send(json.dumps({"type": "AUTH", "ok": ok, "msg": msg}).encode())

                elif t == "LOGIN":
                    ok = db.authenticate_user(req["user"], req["pass"])
                    if ok:
                        user = req["user"]
                        with self.lock:
                            self.clients[sock] = {"user": user, "room": None}
                    sock.send(json.dumps({"type": "AUTH", "ok": ok, "msg": "Login OK" if ok else "Invalid credentials"}).encode())

                elif t == "JOIN":
                    room = req["room"]
                    with self.lock:
                        if sock in self.clients:
                            self.clients[sock]["room"] = room
                    # Send room history
                    sock.send(json.dumps({"type": "HISTORY", "data": db.get_history(room)}).encode())
                    # System notice
                    ts = datetime.now().strftime("%H:%M")
                    self.broadcast(room, {"type": "SYS", "msg": f"[{ts}] {user} joined '{room}'"})

                elif t == "MSG":
                    room, msg = req["room"], req["msg"]
                    ts = datetime.now().strftime("%H:%M")
                    db.save_msg(room, user, msg, ts)
                    self.broadcast(room, {"type": "CHAT", "ts": ts, "user": user, "msg": msg})

            except Exception:
                break
        self.remove(sock)

    def remove(self, sock):
        with self.lock:
            if sock in self.clients:
                info = self.clients.pop(sock)
                if info.get("user") and info.get("room"):
                    ts = datetime.now().strftime("%H:%M")
                    self.broadcast(info["room"], {"type": "SYS", "msg": f"[{ts}] {info['user']} left the chat"})
        try:
            sock.close()
        except Exception:
            pass

if __name__ == "__main__":
    srv = ChatServer()
    while True:
        s, a = srv.server.accept()
        threading.Thread(target=srv.handle_client, args=(s, a), daemon=True).start()