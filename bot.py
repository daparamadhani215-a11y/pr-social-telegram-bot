#!/usr/bin/env python3
"""
PR.SOCIAL Task Monitor Telegram Bot
- Safe task listing and status tracking.
- Admins can add task links manually.
- Does NOT automate Instagram follows, rotate accounts, or bypass platform limits.
- PR.SOCIAL live sync requires an official API and credentials from PR.SOCIAL.
"""
import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

TOKEN = os.getenv("BOT_TOKEN", "").strip()
ADMIN_IDS = {int(x) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip().isdigit()}
DATA_FILE = Path(os.getenv("DATA_FILE", "bot_data.json"))
API = f"https://api.telegram.org/bot{TOKEN}/"

def load_data():
    if DATA_FILE.exists():
        try:
            return json.loads(DATA_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"tasks": [], "done": {}}

data = load_data()

def save():
    DATA_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

def api(method, params=None):
    body = urllib.parse.urlencode(params or {}).encode()
    req = urllib.request.Request(API + method, data=body)
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.loads(r.read().decode())

def send(chat_id, text):
    api("sendMessage", {"chat_id": chat_id, "text": text, "disable_web_page_preview": "true"})

def is_admin(user_id):
    return user_id in ADMIN_IDS

def handle(msg):
    chat_id = msg["chat"]["id"]
    user_id = msg["from"]["id"]
    text = (msg.get("text") or "").strip()

    if text in ("/start", "/help"):
        send(chat_id,
             "🤖 PR.SOCIAL TASK MONITOR\n\n"
             "Perintah:\n"
             "/tasks — lihat tugas tersedia\n"
             "/done ID — tandai tugas sudah kamu kerjakan\n"
             "/status — lihat jumlah tugas\n\n"
             "Admin:\n"
             "/addtask platform | judul | URL\n"
             "/deltask ID\n\n"
             "Bot ini hanya mengelola daftar dan status tugas. "
             "Follow dilakukan manual melalui aplikasi resmi. "
             "Sinkronisasi PR.SOCIAL otomatis membutuhkan API resmi.")
        return

    if text == "/tasks":
        tasks = data["tasks"]
        if not tasks:
            send(chat_id, "Belum ada tugas. Admin dapat menambahkan tugas dengan /addtask.")
            return
        lines = ["📋 DAFTAR TUGAS"]
        for t in tasks:
            state = "✅ selesai" if str(user_id) in data["done"].get(str(t["id"]), []) else "🟢 tersedia"
            lines.append(f'\n#{t["id"]} [{t["platform"]}] {t["title"]}\n{t["url"]}\nStatus kamu: {state}')
        send(chat_id, "\n".join(lines))
        return

    if text.startswith("/done "):
        try:
            task_id = int(text.split(maxsplit=1)[1])
            if not any(t["id"] == task_id for t in data["tasks"]):
                send(chat_id, "ID tugas tidak ditemukan.")
                return
            users = data["done"].setdefault(str(task_id), [])
            if str(user_id) not in users:
                users.append(str(user_id))
                save()
            send(chat_id, f"Status tugas #{task_id} dicatat. Pastikan tugas benar-benar selesai sesuai aturan platform.")
        except Exception:
            send(chat_id, "Format: /done ID")
        return

    if text == "/status":
        send(chat_id, f'📊 Status bot\nJumlah tugas: {len(data["tasks"])}\nPengguna yang pernah mencatat penyelesaian: {sum(len(v) for v in data["done"].values())}')
        return

    if text.startswith("/addtask "):
        if not is_admin(user_id):
            send(chat_id, "Perintah ini khusus admin.")
            return
        parts = [p.strip() for p in text[len("/addtask "):].split("|", 2)]
        if len(parts) != 3 or not parts[2].startswith(("https://", "http://")):
            send(chat_id, "Format: /addtask platform | judul | URL")
            return
        task_id = max([t["id"] for t in data["tasks"]], default=0) + 1
        data["tasks"].append({"id": task_id, "platform": parts[0], "title": parts[1], "url": parts[2]})
        save()
        send(chat_id, f"Berhasil menambahkan tugas #{task_id}.")
        return

    if text.startswith("/deltask "):
        if not is_admin(user_id):
            send(chat_id, "Perintah ini khusus admin.")
            return
        try:
            task_id = int(text.split(maxsplit=1)[1])
            old = len(data["tasks"])
            data["tasks"] = [t for t in data["tasks"] if t["id"] != task_id]
            data["done"].pop(str(task_id), None)
            save()
            send(chat_id, "Tugas dihapus." if len(data["tasks"]) < old else "ID tugas tidak ditemukan.")
        except Exception:
            send(chat_id, "Format: /deltask ID")
        return

    send(chat_id, "Perintah tidak dikenal. Ketik /help untuk melihat menu.")

def main():
    if not TOKEN:
        raise SystemExit("BOT_TOKEN belum diatur. Lihat README.txt.")
    print("Bot aktif. Tekan Ctrl+C untuk berhenti.")
    offset = None
    while True:
        try:
            params = {"timeout": 30}
            if offset is not None:
                params["offset"] = offset
            result = api("getUpdates", params)
            for update in result.get("result", []):
                offset = update["update_id"] + 1
                if "message" in update:
                    handle(update["message"])
        except KeyboardInterrupt:
            break
        except Exception as e:
            print("Polling error:", e)
            time.sleep(5)

if __name__ == "__main__":
    main()
