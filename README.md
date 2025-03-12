# 📡 Callsign Bot

Telegram bot that generates operation codenames and cross-references them against the paranormal events registry (haunted-api). Because sometimes your callsign might already be on file.

## What it does

1. **Generates a callsign** — hits [codename-generator](../codename-generator) API, picks a style, language, word count
2. **Runs an FBI check** — queries [haunted-api](../haunted-api) to see if the codename appears in known paranormal incident records
3. **Issues a dossier** — threat level, lunar activity, clearance rating, full incident cross-reference if found

## Commands

| Command | Description |
|---------|-------------|
| `/start` | Intro + quick generate |
| `/callsign` | Generate callsign with style picker |
| `/callsign military` | Generate directly with a style |
| `/check <name>` | Run FBI check on any name |
| `/styles` | List available generation styles |
| `/status` | API health status |
| `/help` | Command reference |

## Architecture

```
callsign-bot/
├── bot/
│   ├── main.py               # entry point, dp setup
│   ├── config.py             # settings from env
│   ├── handlers/
│   │   ├── start.py          # /start, /help
│   │   ├── callsign.py       # /callsign, /check
│   │   └── status.py         # /status, /styles
│   ├── services/
│   │   ├── codename.py       # codename-generator API client
│   │   ├── haunted.py        # haunted-api client
│   │   └── dossier.py        # dossier assembly logic
│   ├── keyboards/
│   │   └── inline.py         # inline keyboards
│   └── middlewares/
│       └── throttle.py       # rate limiting
└── tests/
    └── test_dossier.py
```

## Setup

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# fill in BOT_TOKEN, CODENAME_API_URL, HAUNTED_API_URL

python -m bot.main
```

## Environment variables

| Variable | Default | Description |
|----------|---------|-------------|
| `BOT_TOKEN` | — | Telegram Bot API token |
| `CODENAME_API_URL` | `http://localhost:8000` | codename-generator base URL |
| `HAUNTED_API_URL` | `http://localhost:8001` | haunted-api base URL |
| `RATE_LIMIT_SECONDS` | `3` | Throttle per user |
| `DEFAULT_NAMESPACE` | `telegram` | Codename namespace |
| `LOG_LEVEL` | `INFO` | Logging verbosity |

## Running both APIs + bot

```bash
# terminal 1 — codename-generator on :8000
cd ../codename-generator && uvicorn app.main:app --port 8000

# terminal 2 — haunted-api on :8001
cd ../haunted-api && uvicorn app.main:app --port 8001

# terminal 3 — bot
cd callsign-bot && python -m bot.main
```

Or with Docker Compose (all three services):

```bash
docker compose up
```

---

> *"What's in a name? Everything, if the wrong people are already watching."*
