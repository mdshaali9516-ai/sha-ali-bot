# 🤖 Sha Ali Bot — Discord Bot

A general-purpose Discord bot for Sha Ali's **Helping Service** server,
written in Python with discord.py 2.x. Easy to read, easy to change —
every part has comments in simple English.

## What it can do

| Group | Commands |
|---|---|
| 👋 Welcome | Welcomes new members, says goodbye when someone leaves |
| 🛡️ Moderation | `!kick`, `!ban`, `!unban`, `!timeout`, `!clear`, `!warn`, `!warnings` |
| 💬 Auto-reply | Replies to `salam`, `hello`, `kemon acho`, `thanks`, … (edit the list in `bot.py`) |
| 🛠️ Utility | `!ping`, `!help`, `!serverinfo`, `!userinfo` |
| 🎵 Music | `!play <song or YouTube link>`, `!queue`, `!skip`, `!stop` |
| 📋 Logging | Joins, leaves and moderation actions go to a log channel |

Full command list: type `!help` in Discord after the bot is online.

## Setup (do it once)

### 1. Install Python 3.10 or newer
Check: `python3 --version`

### 2. Install the libraries
```bash
cd discord-bot
python3 -m venv venv
source venv/bin/activate        # on Windows: venv\Scripts\activate
pip install -r requirements.txt
```

You also need **FFmpeg** for music (already installed on this machine):
- Ubuntu/Debian: `sudo apt install ffmpeg`
- Windows: download from https://ffmpeg.org and add it to PATH

### 3. Set the token (NEVER share it with anyone)
```bash
cp .env.example .env
```
Then open `.env` and replace `your_token_here` with the real bot token
from the Discord Developer Portal (Bot section → Reset Token).
**Do not paste the token in a chat, screenshot, or in any file you share.**

### 4. Set your channel IDs (in `bot.py`, top "CONFIG" section)
1. In Discord: Settings → Advanced → turn ON **Developer Mode**
2. Right-click a channel → **Copy Channel ID**
3. Paste the numbers into `bot.py`:
   - `WELCOME_CHANNEL_ID` — where welcome messages go
   - `GOODBYE_CHANNEL_ID` — where goodbye messages go
   - `LOG_CHANNEL_ID` — where joins/leaves/moderation are logged
   - Leave any of them as `0` to turn that feature off

### 5. Run it
```bash
python bot.py
```
You should see: `✅ Logged in as Sha Ali Bot#1151` and the bot turns
**online** in your server (green dot).

If you see `ERROR: DISCORD_TOKEN not set`, your `.env` file is missing
or the token line is empty — check step 3.

## Keep it running 24/7

**Option A — your own Linux server / VPS (free if you already have one):**
use the included `sha-ali-bot.service` file. Instructions are written
at the top of that file (copy it to `/etc/systemd/system/`, then
`sudo systemctl enable --now sha-ali-bot`).

**Option B — Railway (free tier):**
1. Push this folder to a GitHub repo
2. https://railway.app → New Project → Deploy from GitHub
3. In Variables, add `DISCORD_TOKEN` = your token
4. Deploy — Railway keeps it running

**Option C — Render (free tier):**
1. Push to GitHub, then https://render.com → New → Background Worker
2. Build command: `pip install -r requirements.txt`
3. Start command: `python bot.py`
4. Add environment variable `DISCORD_TOKEN` = your token

**Option D — Replit (free tier):**
1. Import the GitHub repo into https://replit.com
2. Add a Secret named `DISCORD_TOKEN` with your token
3. Press Run (free tier sleeps when idle — use UptimeRobot to ping it,
   or accept that it may go offline sometimes)

## Files

- `bot.py` — the whole bot (read the comments to learn how it works)
- `requirements.txt` — Python libraries needed
- `.env.example` — copy to `.env` and put your token there
- `sha-ali-bot.service` — example systemd file for 24/7 hosting
- `warnings.json` — created automatically when someone is warned

## Changing things (for learning)

- **Welcome message:** search for `on_member_join` in `bot.py`
- **Auto-replies:** edit the `AUTO_REPLIES` dictionary at the top
- **Add a command:** copy the `ping` command and change the name/text
- **Change prefix:** change `PREFIX = "!"` at the top of `bot.py`
