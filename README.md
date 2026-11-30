# OpenCode Failover Dashboard

[![Türkçe](https://img.shields.io/badge/T%C3%BCrk%C3%A7e%20%F0%9F%87%B9%F0%9F%87%B7-README-green)](README.tr.md) [![English](https://img.shields.io/badge/English%20%F0%9F%87%AC%F0%9F%87%A7-README-green)](README.md) [![Telegram](https://img.shields.io/badge/Telegram-%F0%9F%92%AC%20yeb__dbm-26A5E4?logo=telegram&logoColor=white)](https://t.me/yeb_dbm)

[![💻 Download Windows EXE](https://img.shields.io/badge/Windows-download%20EXE-0078D4?logo=windows&logoColor=white)](https://github.com/balyiyen/opencode-failover-dashboard/releases/download/v1.1/OpenCode.Dashboard.exe) [![📱 Download Android APK](https://img.shields.io/badge/Android-download%20APK-3DDC84?logo=android&logoColor=white)](https://github.com/balyiyen/opencode-failover-dashboard/releases/download/v1.1/OpenCode.Panel.apk)

A local dashboard for [OpenCode](https://opencode.ai) that watches your chats and
automatically moves them to the next working model when a model hits a quota,
rate limit, missing API key, or another provider error.

Everything runs on your own machine. The dashboard talks only to the local
OpenCode server and never sends your data to a third-party service.

![Dashboard view](docs/dashboard.jpeg)

> **Status:** experimental. The OpenCode HTTP API it uses is still marked
> experimental upstream, so endpoints may change between OpenCode releases.

## ✨ Features

- 🔁 **Automatic failover** – watches every recent chat. When a model fails, the
  next model in your order is tested in a throwaway session and applied to the
  chat that failed (even if you picked the model manually). Your model is never
  changed before sending or when there is no error.
- 📨 **Real retry, not a duplicate** – on a quota/limit error the last
  *unanswered* user message is reverted and re-sent with the new model.
  Completed messages are never re-sent. If you send a newer message while a
  failover is running, the old message is not re-sent.
- 🖼️ **Media-aware failover** – when the failed message contains an image,
  audio, or video attachment, only media-capable models are considered. Your
  model is not switched before you press send; the model you picked is tried
  first.
- 🏷️ **Quality scores** – each model shows an estimated 0–100 coding quality score.
  Drag and drop to change the failover order.
- 🧠 **Quota memory** – a model that hit its quota is skipped for the rest of
  the day. If the whole list is exhausted, the quota marks are reset once and
  the list is tried again.
- ⚡ **Ready-model pool** – models verified in the last 30 minutes are reused
  without a probe; a second backup is prepared in the background. Errors are
  scanned about every 3 seconds and a cooldown never delays a new error in
  another chat.
- 🌐 **TR / EN interface** – 🇹🇷/🇬🇧 buttons at the top of the dashboard switch
  every visible text; your choice is remembered in the browser. Error labels
  (quota, rate limit, API key, access, missing model, server error, timeout) are
  plain and localized.
- 🔎 **Search and smart filters** – search models or chats; show only free or
  media-capable models. 📊 A KPI strip and a switch timeline make the state
  readable at a glance.
- 📱 **Mobile layout** – tabbed navigation on phones, ▲/▼ or ☰ reordering with
  large touch targets. 🌙/☀️ theme switcher and short toast notifications are
  included; preferences are stored in the browser.
- 📱 **Phone/LAN access (optional)** – start with `--lan` to open the dashboard
  from another device on your network.
- 📦 **No extra dependencies** – Python standard library only.

## Requirements

- Windows 10/11
- Python 3.10 or newer
- OpenCode desktop app (the dashboard reads the local OpenCode server)

The paths and the process handling are Windows-specific. The core API logic
could be ported, but that is not supported out of the box.

## Quick start

1. Install and start OpenCode. Open at least one chat once so the local server
   and `~/.config/opencode/service.json` exist.
2. Download or clone this repository.
3. Run:

   ```bat
   python opencode_dashboard.py
   ```

4. Open <http://localhost:8089>.

### 🖱️ One-click Windows (EXE)

Download the [latest v1.1 EXE](https://github.com/balyiyen/opencode-failover-dashboard/releases/download/v1.1/OpenCode.Dashboard.exe) and **double-click it**. No Python,
terminal, or dependencies are needed: it opens the browser itself, starts
OpenCode if it is closed, and enables LAN access. Its state file lives next to the EXE.

To rebuild from source: `python -m PyInstaller --onefile --noconsole --name "OpenCode Dashboard" --icon docs/app_icon.ico dashboard_app.py`.

### 📲 Phone (APK)

Download the [latest v1.1 APK](https://github.com/balyiyen/opencode-failover-dashboard/releases/download/v1.1/OpenCode.Panel.apk) to your phone, open it, allow installation
from unknown sources, and install. On first launch it asks for the PC address
(also available from the 📲 button/QR in the dashboard), e.g.
`http://192.168.1.130:8089`; the menu can change it later. Keep the dashboard
running on the PC and use the same Wi-Fi.

The APK is debug-signed (a release signature is needed for Play Store). If you
prefer no install, scan the QR from **📲 Open on phone** and use **Add to Home
screen** in the browser instead.

The dashboard finds the OpenCode CLI automatically:

1. `OPENCODE_CLI` environment variable
2. `%LOCALAPPDATA%\Programs\ai.opencode.desktop\resources\opencode-cli.exe`
3. `opencode-cli` on `PATH`

To start without a console window, use `pythonw.exe`:

```bat
start "" pythonw opencode_dashboard.py
```

## 📖 How it works

1. The watcher polls the local OpenCode server (`http://127.0.0.1:<port>`) and
   reads sessions and messages. It uses the Basic-auth password from
   `~/.config/opencode/service.json`; the password is read locally and is never
   displayed or transmitted anywhere else.
2. When an error is detected, the failing model is marked and the next models
   are tested one by one in an empty temporary session (small token cost).
3. The first working model is applied to the affected chat. If the last user
   message was not answered, it is reverted and re-sent with the new model.
4. Temporary test sessions are deleted afterwards. Leftover empty
   `dashboard-test` sessions under the probe directory are also swept at startup
   and every 5 minutes, so no test chats pile up in the sidebar.

The dashboard only deletes the temporary sessions it creates itself. It does
not delete your chats.

## Media and model selection

The dashboard does **not** change your model while you are sending a message. A
model is only replaced after a real error (quota, rate limit, 400, etc.), so the
model you picked manually is tried first.

If the failed message contains an image/audio/video attachment, failover only
considers media-capable models. If the chosen model rejects the attachment as
well, the dashboard immediately moves to the next media-capable model in the
same run instead of getting stuck.

If you pick another model while failover is running, that choice is kept and no
automatic change is made. An error from an older turn never overrides the model
of a newly sent message.

## 🔒 Network exposure and security

- By default the dashboard listens on **127.0.0.1 only**.
- Start with `--lan` (or set `DASHBOARD_HOST=0.0.0.0`) to allow phone/LAN
  access. The dashboard has **no authentication**; anyone who can reach the
  port can control it. Only use this on a trusted private network, and use the
  included firewall script if you need to open the port.
- No telemetry, analytics, or external requests. The only network traffic is to
  the local OpenCode server.
- Credentials are read from your local OpenCode config; nothing is hard-coded.
- The local state file contains chat IDs and session metadata. It is listed in
  `.gitignore` and must not be committed.

## Configuration

| Setting | Default | Description |
| --- | --- | --- |
| `--lan` | off | Listen on all interfaces for phone/LAN access |
| `DASHBOARD_HOST` | `127.0.0.1` | Override the bind address |
| `OPENCODE_CLI` | auto | Path to the OpenCode CLI executable |

The port is `8089`.

## Files

| File | Purpose |
| --- | --- |
| `opencode_dashboard.py` | Dashboard, watcher, failover logic, web UI |
| `OpenCode-Dashboard-Opener.bat` | Starts the dashboard and OpenCode without a console |
| `dashboard_firewall.bat` / `.ps1` | Optional Windows Firewall rule for LAN access |
| `LICENSE` | MIT license |

## Limitations

- Model quality scores are estimates, not official benchmarks.
- Automatic failover can consume a small number of tokens while testing models.
- The OpenCode HTTP API is experimental and may change.
- The dashboard controls OpenCode; review the code before running it.

## 📄 License

MIT. See [LICENSE](LICENSE).

---

[![💬 Telegram'dan yazın](https://img.shields.io/badge/Contact%20on%20Telegram-%F0%9F%92%AC%20%40yeb__dbm-26A5E4?logo=telegram&logoColor=white)](https://t.me/yeb_dbm)

> 🧠 Bu proje vibecoding ile geliştirildi.
