# Real-Time Multi-Room Chat Application

A lightweight, multi-threaded messaging app built in Python using Sockets, SQLite, and Tkinter GUI.

## Features
- **Multi-threaded Server**: Handles concurrent connections seamlessly.
- **User Authentication**: Register & Login with SHA-256 password hashing.
- **Multi-Room Chat**: Switch between `General`, `Tech`, and `Random` rooms.
- **Message History**: Loads past 50 room messages from SQLite.
- **Emoji Support**: Renders shortcodes (`:smile:`, `:heart:`, `:fire:`, `:laugh:`, `:thumbsup:`).
- **Unfocused Notifications**: Title updates with `🔔` when new messages arrive while away.
- **Disconnect Alerts**: Notifies room members when someone leaves.

---

## 🔒 Security Transparency Notice
- **Password Storage**: Passwords are saved as SHA-256 hashes in `chat.db`.
- **Encryption Warning**: Sockets stream plain JSON text. Traffic is **not encrypted** with TLS/SSL. Do not send sensitive personal data over untrusted public networks.

---