# client.py
import socket
import threading
import json
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext

HOST, PORT = "127.0.0.1", 55555
EMOJIS = {":smile:": "😊", ":laugh:": "😂", ":heart:": "❤️", ":thumbsup:": "👍", ":fire:": "🔥"}

class ChatClient:
    def __init__(self, root):
        self.root = root
        self.root.title("Chat App")
        self.root.geometry("500x450")
        self.sock = None
        self.user = ""
        self.room = "General"
        self.focused = True

        self.root.bind("<FocusIn>", lambda e: self.set_focus(True))
        self.root.bind("<FocusOut>", lambda e: self.set_focus(False))

        self.build_auth_ui()

    def set_focus(self, state):
        self.focused = state
        if state:
            self.root.title(f"Chat App - Room: {self.room}")

    def connect(self):
        if not self.sock:
            try:
                self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self.sock.connect((HOST, PORT))
                threading.Thread(target=self.receive, daemon=True).start()
            except Exception as e:
                messagebox.showerror("Connection Error", "Server is not running! Start server.py first.")
                self.sock = None
                return False
        return True

    def build_auth_ui(self):
        self.auth = ttk.Frame(self.root, padding=20)
        self.auth.pack(expand=True)
        ttk.Label(self.auth, text="Chat Application", font=("Helvetica", 14, "bold")).grid(row=0, columnspan=2, pady=10)
        
        ttk.Label(self.auth, text="Username:").grid(row=1, column=0, pady=5, sticky="e")
        self.u_ent = ttk.Entry(self.auth)
        self.u_ent.grid(row=1, column=1, pady=5)

        ttk.Label(self.auth, text="Password:").grid(row=2, column=0, pady=5, sticky="e")
        self.p_ent = ttk.Entry(self.auth, show="*")
        self.p_ent.grid(row=2, column=1, pady=5)

        ttk.Button(self.auth, text="Login", command=lambda: self.send_auth("LOGIN")).grid(row=3, column=0, pady=15)
        ttk.Button(self.auth, text="Register", command=lambda: self.send_auth("REGISTER")).grid(row=3, column=1, pady=15)

    def send_auth(self, act):
        if self.connect():
            u, p = self.u_ent.get().strip(), self.p_ent.get().strip()
            if u and p:
                self.user = u
                self.send_payload({"type": act, "user": u, "pass": p})

    def build_chat_ui(self):
        self.auth.destroy()
        self.root.title(f"Chat App - Room: {self.room}")

        # Header Frame
        hdr = ttk.Frame(self.root, padding=5)
        hdr.pack(fill="x")
        ttk.Label(hdr, text="Room:").pack(side="left")
        self.rm_box = ttk.Combobox(hdr, values=["General", "Tech", "Random"], state="readonly", width=10)
        self.rm_box.set(self.room)
        self.rm_box.pack(side="left", padx=5)
        self.rm_box.bind("<<ComboboxSelected>>", self.change_room)
        ttk.Label(hdr, text=f"User: {self.user}", font=("Helvetica", 9, "bold")).pack(side="right")

        # Chat Text Box
        self.chat = scrolledtext.ScrolledText(self.root, state="disabled", wrap="word")
        self.chat.pack(expand=True, fill="both", padx=10, pady=5)

        # Input Frame
        inp = ttk.Frame(self.root, padding=5)
        inp.pack(fill="x")
        self.msg_ent = ttk.Entry(inp)
        self.msg_ent.pack(side="left", expand=True, fill="x", padx=5)
        self.msg_ent.bind("<Return>", lambda e: self.send_msg())
        ttk.Button(inp, text="Send", command=self.send_msg).pack(side="right")

        self.join_room(self.room)

    def change_room(self, event):
        new_rm = self.rm_box.get()
        if new_rm != self.room:
            self.room = new_rm
            self.root.title(f"Chat App - Room: {self.room}")
            self.join_room(new_rm)

    def join_room(self, rm):
        self.send_payload({"type": "JOIN", "room": rm})

    def send_msg(self):
        txt = self.msg_ent.get().strip()
        if txt and self.sock:
            for k, v in EMOJIS.items():
                txt = txt.replace(k, v)
            if self.send_payload({"type": "MSG", "room": self.room, "msg": txt}):
                self.msg_ent.delete(0, tk.END)

    def send_payload(self, payload: dict) -> bool:
        """Safely send JSON payloads without throwing WinError 10053."""
        try:
            if self.sock:
                self.sock.send(json.dumps(payload).encode('utf-8'))
                return True
        except (OSError, ConnectionAbortedError, AttributeError):
            messagebox.showerror("Disconnected", "Lost connection to the server!")
            self.sock = None
        return False

    def write(self, line):
        self.chat.config(state="normal")
        self.chat.insert(tk.END, line + "\n")
        self.chat.see(tk.END)
        self.chat.config(state="disabled")

    def receive(self):
        while True:
            try:
                data_raw = self.sock.recv(1024)
                if not data_raw:
                    break
                data = json.loads(data_raw.decode('utf-8'))
                t = data.get("type")

                if t == "AUTH":
                    if data["ok"]:
                        self.root.after(0, self.build_chat_ui)
                    else:
                        messagebox.showwarning("Auth Failed", data["msg"])

                elif t == "HISTORY":
                    self.chat.config(state="normal")
                    self.chat.delete("1.0", tk.END)
                    for ts, u, m in data["data"]:
                        self.chat.insert(tk.END, f"[{ts}] {u}: {m}\n")
                    self.chat.see(tk.END)
                    self.chat.config(state="disabled")

                elif t == "CHAT":
                    self.root.after(0, self.write, f"[{data['ts']}] {data['user']}: {data['msg']}")
                    if not self.focused:
                        self.root.after(0, lambda: self.root.title(f"🔔 (New Message) - Room: {self.room}"))

                elif t == "SYS":
                    self.root.after(0, self.write, data["msg"])

            except Exception:
                break

if __name__ == "__main__":
    root = tk.Tk()
    app = ChatClient(root)
    root.mainloop()