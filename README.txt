PR.SOCIAL TASK MONITOR — TELEGRAM BOT

PENTING
- Paket ini adalah starter bot untuk daftar tugas dan pencatatan status.
- Bot belum terhubung langsung ke PR.SOCIAL karena integrasi live membutuhkan dokumentasi/API resmi dan kredensial yang sah.
- Bot tidak melakukan auto-follow, pergantian akun untuk menghindari limit, atau tindakan massal di Instagram.

MENJALANKAN DI SERVER LINUX / VPS
1. Buat bot lewat @BotFather dan salin token.
2. Upload folder ini ke VPS.
3. Atur environment variable:
   export BOT_TOKEN='TOKEN_DARI_BOTFATHER'
   export ADMIN_IDS='ID_TELEGRAM_ADMIN'
4. Jalankan:
   python3 bot.py

Mendapatkan Telegram user ID:
- Jalankan bot, lalu kirim /start.
- Untuk mengetahui ID, gunakan bot ID Telegram tepercaya atau tambahkan sementara print(msg["from"]["id"]) di fungsi handle.
- Jangan pernah membagikan token bot kepada siapa pun.

PERINTAH PENGGUNA
/start atau /help — bantuan
/tasks — daftar tugas
/done ID — catat tugas selesai
/status — ringkasan status

PERINTAH ADMIN
/addtask platform | judul | URL
/deltask ID

CONTOH
/addtask Instagram | Follow akun contoh | https://www.instagram.com/

AGAR BOT TERHUBUNG KE PR.SOCIAL
Minta PR.SOCIAL memberikan dokumentasi API resmi, izin akses, dan metode autentikasi yang diperbolehkan. Jangan kirim password atau cookie akun ke bot.
