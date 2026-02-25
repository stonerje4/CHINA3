# Premier League Goal Poster 🔴⚽

Automatically detects Premier League goals and posts video clips to Discord with commentary.

## Features

- 📊 **Live Match Monitoring** — Polls ESPN API for live PL scores
- ⚽ **Goal Detection** — Detects score changes in real-time
- 🎥 **Clip Finding** — Searches r/soccer for goal video clips
- 📱 **Discord Posting** — Posts clips with commentary to your Discord channel
- 🎭 **Custom Commentary** — Optional "drunk Russian" persona with roasts

## How It Works

```
ESPN API (live scores)
    ↓
Goal Detector (score change?)
    ↓
Reddit Search (find clip)
    ↓
Discord Post (with commentary)
```

## Setup

### 1. Install Dependencies

```bash
pip install requests python-dotenv
```

### 2. Create Discord Bot

1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Create new application → Bot
3. Copy bot token
4. Enable Message Content Intent
5. Invite bot to server with `Send Messages` + `Embed Links` permissions

### 3. Configure Environment

```bash
cp .env.example .env
```

Edit `.env`:
```
DISCORD_BOT_TOKEN=your_bot_token_here
DISCORD_CHANNEL_ID=your_channel_id_here
```

### 4. Run

**One-time check:**
```bash
python goal_detector.py
```

**Continuous monitoring (recommended: run via cron every 1-2 min):**
```bash
# Add to crontab
*/2 * * * * cd /path/to/prem-goals && python goal_detector.py --quiet
```

## Files

| File | Purpose |
|------|---------|
| `goal_detector.py` | Main detector — polls ESPN, finds goals, triggers posts |
| `goal_watcher.py` | Discord posting logic |
| `league_rosters.py` | Fantasy team mappings + commentary generator |
| `rosters.json` | Your fantasy league rosters (optional) |

## Optional: Fantasy League Integration

If you want the bot to mention whose fantasy team a scorer is on:

1. Create `rosters.json` with your league's rosters
2. Update `league_rosters.py` with your friend group names

## API Sources

- **ESPN** — Live match scores (free, no auth)
- **Reddit** — Goal clips from r/soccer (free, no auth)
- **Discord** — Bot API for posting

## License

MIT — do whatever you want with it
