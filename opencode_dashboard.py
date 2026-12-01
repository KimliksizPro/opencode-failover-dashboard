import os
import re
import io
import json
import sys
import time
import base64
import socket
import sqlite3
import threading
import subprocess
import webbrowser
import http.server
import socketserver
import urllib.request
import urllib.error
import urllib.parse
from datetime import datetime
from html import escape as _html_escape


def esc(value):
    """HTML'e basilan dinamik metinleri kacir (sohbet basligi, hata metni vb.)."""
    return _html_escape(str(value if value is not None else ""), quote=True)

PORT = 8089
# Guvenli varsayilan: sadece bu bilgisayar. Telefon/LAN erisimi icin --lan.
HOST = os.environ.get("DASHBOARD_HOST", "").strip() or ("0.0.0.0" if "--lan" in sys.argv else "127.0.0.1")
# EXE (PyInstaller) tek dosya olarak temp dizine acilir; durum dosyasi exe'nin
# yaninda kalsin ki kullanici ayarlari her seferinde sifirlanmasin.
APP_DIR = (os.path.dirname(sys.executable) if getattr(sys, "frozen", False)
           else os.path.dirname(os.path.abspath(__file__)))
STATE_FILE = os.path.join(APP_DIR, "test_state.json")
def _find_cli():
    # Sirali arama: OPENCODE_CLI env > OpenCode masaustu kurulumu > PATH.
    env = os.environ.get("OPENCODE_CLI", "").strip()
    if env and os.path.exists(env):
        return env
    local = os.environ.get("LOCALAPPDATA", "")
    if local:
        cand = os.path.join(local, "Programs", "ai.opencode.desktop", "resources", "opencode-cli.exe")
        if os.path.exists(cand):
            return cand
    return "opencode-cli"


CLI = _find_cli()
MEDIA_POLL_SECONDS = 1.0
SERVICE_JSON = os.path.join(os.environ.get("USERPROFILE", ""), ".config", "opencode", "service.json")
DB = os.path.join(os.environ.get("USERPROFILE", ""), ".local", "share", "opencode", "opencode.db")
PROBE_DIR = os.path.join(os.environ.get("LOCALAPPDATA", os.environ.get("TEMP", "")), "Temp", "opencode", "probe")
TEST_TEXT = "selamün aleyküm sen kimsin"
POLL_TIMEOUT = 30
# Hata taramasi kisa araliklarla calisir; ayni hata handled_errors ile tekrar islenmez.
# Global cooldown taramayi engellemez (ikinci sohbetteki yeni hata bekletilmesin).
WATCH_INTERVAL = 3
MAX_SESSIONS = 25
FAILURE_CACHE_SECONDS = 5 * 60
QUOTA_CACHE_SECONDS = 30 * 60
COOLDOWN_SECONDS = 15

# Saglayici gorunen adlari kodda tutulmaz; her kurulum kendi
# OpenCode ayarindan (/api/provider) okur. Boylece yayina kisisel veri gitmez.

# Kodlama / vibecoding odakli tahmini kalite puanlari (0-100).
# Benchmark (HumanEval, MMLU, GSM8K) ve LM Arena egilimlerinden turetilmistir.
MODEL_SCORES = {
    "deepseek-v4.1-flash-free": 94,
    "ds-free": 90,
    "iceman-free": 86,
    "big-pickle": 83,
    "hy4-flash-free": 81,
    "tidepool-alpha-free": 79,
    "longcat-2.5-free": 76,
    "nemotron-3.5-super-vl-free": 73,
    "beam-free": 71,
    "mimo-v2.6-flash-free": 68,
    "nemotron-3.5-lightning-free": 65,
    "flint-40b-free": 60,
    "jev-1.13-free": 56,
}
MODEL_SCORE_NOTE = ("Puanlar kodlama/vibecoding odakli tahmini kalite puanidir "
                    "(HumanEval, MMLU, GSM8K ve LM Arena egilimleri).")

# --------------------------------------------------------------------------
# Arayuz dilleri (TR varsayilan). Yeni metin eklerken iki dile de yaz.
# --------------------------------------------------------------------------
TELEGRAM_URL = "https://t.me/yeb_dbm"
# Panel simgesi (PWA/telefon). EXE tek dosya oldugu icin icine gomulu.
APP_ICON_PNG_B64 = "iVBORw0KGgoAAAANSUhEUgAAAQAAAAEACAYAAABccqhmAAAIHUlEQVR4nO3du3IdRRCA4WOXixfYwKlTYqcOeWxCUmKn+wJ6BqgTmDKyLmd359I9/X0hRYGE1X/Pjlbiw8ffPv9zA0r6OPsDAOYRAChMAKAwAYDCBAAKEwAoTACgMAGAwgQAChMAKEwAoLBPt4K+/P199odAUPvX32+VfFj9h4EMO1ftC0dhuQAYeHrbFwrCEgEw9MyyJ49B6gAYfKLYk4YgXQAMPdHtiWKQJgAtB//pj2/N/lmsZfvzr1IhSBGAK8Nv2JkZhT14BEIH4OzgG3qixWAPGoKQATgz+IaeDDHYg4UgXACODr/BJ1sI9kARCBWAR4ff0JM9BnuQCIQIwJGtb/hZ6USwTw7B9ADY+qxqS3AamBqAR4bfxqdCCPZJEZj2+wAMP1U8PfDi2aw3XKcEwPBTzVPQCAx/BHjvk3Tkp/ojwT7wcWDoCcDww+3dJTfyJDAsAIYf4kVgSAAMP8SMQPcAGH6IG4GpvxbchR/cps5B1wC8VS/DD4/NQ89TQLcAGH6IH4EuAfB7+yDHXA3/PwM5+ufU8nflPari18rTH9+G/rdufgJw9F/PjOGv7Gngo8Cw7wJUrDnnVf96eRr0+TcNgGf/9dj+8bScs2YBcPRfz6zhr779Rz4KTH0RCJirSQBs//XY/jVOAV1PAI5yEHuOPALwC9u/jssBcPO/Frf+uVydv24nAMd/iD9PlwJg+69l5va3MObMYZcTgD/MfBz94+sxVy4Bmc7CmOd0ABz/12H753d2HpufANQcXy/9tJ4vjwDF2f61CUBhs4ffaTFpAF573vAHCv29Nmdn7gGcAIqavf2JQQAKijD8TosxCAAUJgDF2P5cCoALQFjnItAJoBDbn+cEoIgIw088AgCFCUABUba/b/3FIwCLizL8xCQADGH7xyQAC7P9eY8A0J3tH5cALMr25xECsKBIw2/7xyYAUJgALCbS9ic+AVhItOF3/I9PAKAwAViE7c8ZAgCFCcACbH/OEoDkog0/uQgATbn5z0UAErP9uUoAkjL8tCAANOP4n48AJGT704oA0ITtn5MAJGP705IAJBJ1+G3/vAQAChOAJGx/ehCABKIOP/kJABQmAMFF3v4u//ITgMAiDz9rEABOsf3XIABB2f6MIAAcZvuvQwACsv0ZRQCCMfyMJAAc4vi/FgEIxPZnNAEIIsPw2/7rEQAoTAACsP2ZRQCgMAGYzPZnpk9T/+3FZRj+TB/ncy4t3+cEwJIM/2MEYJKsW5W1CMAEhr8v2/9xAsBSDP8xAjCY7U8kAsAybP/jBGAg278fw3+OAAxi+Psx/OcJABQmAAPY/v3Y/tcIQGeGvx/Df50AQGEC0JHt34/t34YAkI7hb0cAOrH9yUAAOjD8/dj+bQkAaRj+9gSgMdu/D8PfhwA0ZPjJRgAIz/bvRwAasf37MPx9CQAUJgAN2P592P79CcBFhr8Pwz+GAEBhAnCB7d+H7T+OAJxk+Psw/GMJAGEY/vEE4ATbn1UIACHY/nMIwEG2f3uGfx4BOMDwsxoBYCrbfy4BeJDt357hn+/T7A8gi6xfrMLFW5wAmCJrUFcjAAuLuv0NfxwCAIUJAEPZ/rEIAMMY/ngEgCEMf0wCsKioF4DEIgB0Z/vHJQB0ZfhjEwAoTADoxvaPTwAWFOEC0PDnIABQmADQnO2fhwDQlOHPRQBoxvDnIwCLiXABSB4CQBO2f04CwGWGPy8BgMIEYCEznv9t/9wEgNMMf34CAIUJAKfY/msQAA4z/OsQgEV4AYgzBIBDbP+1CAAPM/zrEQAeYvjXJABQmAAsoPcFoO2/LgHgTYZ/bQIAhQkAr7L91ycAvMjw1yAAyXkDkCsEgF/Y/nUIAP9j+GsRAP5j+OsRAChMABJreQFo+9ckABj+wgQAChOA4hz9axOAwgw/ApCUNwBpQQCKsv25E4CCDD8/CEAxhp+fCQAUJgCFLgBtf54TgCIMPy8RAChMAAqw/WkWgP3r7y/+dS+mxGT417S9cg/02ny+xgkgGaGlJQFYmO3PewRgUYafRwgAFHYqAC4CYz//2/5r2xpdAN45ASzG8HOEACzE8DM9AL5NBf20nq/TATjzvEE/tn9t+8l59AiwQPkNP2d1CYDHAMgxV5cC4DFgPtuf/cLjeLdHAKeA/gx/HVuH7d8kAE4BMM/V+XMJmLT+tj8tdA2Ax4A+DH8tW6fjf7MAvHUMEYG2DH8t2xvD3+Lx2yMAFNYsAE4B/dn+tWydt3/zE4DvCPT7IjD89JizYY8A7gIg3rw0D4BHgfZs/1q2AUf/aZeATgLHGP5atkGbv2sA3AVAjrnqdgLwKABxj/5DHgFEAOIO//QXgdwHwG3qHHQPwHv1EgEq294Z/t73aUNOACIA8YZ/6COACECs4R9+ByACcAsz/HcfPv72+Z/bYF/+/v7u3+MFGFazPXDZN/odminfBXjkk3Q5yEq2gMM/9duAIkAVW9Dhn/YIcPRx4M4jAdlsD35/f+ar89MDcCQCd0JAdNuBF3tm/9xMiAD84DRAdluCrR82AEdPA3dOBMy2HXyVN8rwhwzAmQjcCQGjbSfe4Y80/GEDcCUEd2JAL9vJH9yJNvgpAnA1BHdiwFXbhZ/Wizr4qQJwNQLPiQIjXkDbgw9/qgD0CAH0kGHw0wbgZ2JAFHuioV8mAD8IAbPsSQd/qQD8TAzobU8+9EsH4DlB4Kp9oYEvF4CXiAIVh/0lJQMABPi14MBcAgCFCQAUJgBQmABAYQIAhQkAFCYAUJgAQGECALe6/gXhbMOzQygLfQAAAABJRU5ErkJggg=="
LANGS = ("tr", "en")

from dashboard_ui import I18N, CSS, JS, clean_label, render as _render_ui


def tr(lang, key, **kw):
    """Arayuz metni. Bilinmeyen anahtar TR'ye, o da yoksa anahtara duser."""
    table = I18N.get(lang) or I18N["tr"]
    text = table.get(key) or I18N["tr"].get(key) or key
    if kw:
        try:
            return text.format(**kw)
        except Exception:
            return text
    return text


def localize_note(note, lang):
    """Sunucu tarafinda uretilen durum notlarini secili dile cevirir."""
    if not note or lang == "tr":
        return note
    out = note
    for src, repl in (("Manuel model testi", tr(lang, "note_manual")),
                      ("→ Hazır model seçiliyor...", "→ " + tr(lang, "note_ready")),
                      ("→ Liste bitti, kota işaretleri sıfırlanıp baştan deneniyor...",
                       "→ " + tr(lang, "note_wrap"))):
        out = out.replace(src, repl)
    return out


# Ayni model birden fazla saglayicida varsa once ucretsiz olan denenir.

BASE_URL = None
PASSWORD = None
finish_signal = False
stop_flag = threading.Event()
operation_lock = threading.Lock()
prewarm_lock = threading.Lock()
last_prewarm_at = 0

state = {
    "running": False,
    "done": 0,
    "total": 0,
    "current": "",
    "current_key": "",
    "results": {},
    "winner": "",
    "started": "",
    "finished": "",
    "note": "",
    "watch_enabled": True,
    "primary_sid": "",
    "watch_model": "",
    "watch_last_check": "",
    "watch_error": "",
    "cooldown_until": 0,
    "failovers": [],
    "session_baselines": {},
    "handled_errors": {},
    "tab_ping": 0,
    "model_order": [],
    "buffer_key": "",
    "buffer_ready_at": "",
    "last_good_key": "",
    "last_good_at": "",
    "model_failures": {},
    "pending_retry": {},
}
state_lock = threading.Lock()
last_tab_ping = 0
_last_ping_save = 0

# Ayni anda tek bir dashboard sekmesi "aktif" olur; digerleri eski sayilir.
TAB_TTL = 25
tabs_lock = threading.Lock()
tabs = {}
active_tab = None


def register_ping(tid):
    """Sekme kalp atisi. Ilk gelen yeni sekme aktif olur, eskiler pasiflesir."""
    global active_tab, last_tab_ping, _last_ping_save
    now = time.time()
    tid = (tid or "")[:80]
    with tabs_lock:
        for k, v in list(tabs.items()):
            if now - v > TAB_TTL:
                tabs.pop(k, None)
        if not tid:
            return {"active": True, "peers": len(tabs)}
        if tid not in tabs:
            active_tab = tid
        tabs[tid] = now
        active = (active_tab == tid)
        peers = max(0, len(tabs) - 1)
    was_zero = state.get("tab_ping", 0) == 0
    last_tab_ping = now
    with state_lock:
        state["tab_ping"] = int(now)
        if was_zero or now - _last_ping_save > 5:
            _last_ping_save = now
            save_state()
    return {"active": active, "peers": peers}


# --------------------------------------------------------------------------
# OpenCode server connection
# --------------------------------------------------------------------------

def discover_base():
    global BASE_URL
    if BASE_URL:
        return BASE_URL
    try:
        out = subprocess.run([CLI, "service", "status"], capture_output=True, text=True, timeout=10).stdout
        m = re.search(r"https?://127\.0\.0\.1:\d+", out)
        BASE_URL = m.group(0) if m else "http://127.0.0.1:28894"
    except Exception:
        BASE_URL = "http://127.0.0.1:28894"
    return BASE_URL


def get_password():
    global PASSWORD
    if PASSWORD:
        return PASSWORD
    try:
        with open(SERVICE_JSON, "r", encoding="utf-8") as f:
            PASSWORD = json.load(f).get("password", "")
    except Exception:
        PASSWORD = ""
    return PASSWORD


class ApiError(Exception):
    def __init__(self, status, body):
        self.status = status
        self.body = body
        super().__init__(f"HTTP {status}: {body[:200]}")


def api(method, path, body=None, timeout=20, _retry=True):
    global PASSWORD
    headers = {
        "Authorization": "Basic " + base64.b64encode(("opencode:" + get_password()).encode()).decode(),
        "Content-Type": "application/json",
    }
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(discover_base() + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "ignore")
        if e.code == 401 and _retry:
            PASSWORD = None
            return api(method, path, body, timeout, False)
        raise ApiError(e.code, raw)
    except urllib.error.URLError as e:
        raise ApiError(0, str(e.reason))


_PROVIDER_LABELS = {}
_PROVIDER_LABELS_AT = 0.0


def provider_label(pid):
    """Saglayici adini kullanicinin kendi OpenCode kurulumundan okur (5 dk cache)."""
    global _PROVIDER_LABELS_AT
    pid = str(pid or "")
    if not pid:
        return pid
    if not _PROVIDER_LABELS or time.time() - _PROVIDER_LABELS_AT > 300:
        try:
            data = api("GET", "/api/provider", timeout=5).get("data") or []
            labels = {}
            for p in data:
                if isinstance(p, dict) and p.get("id"):
                    labels[str(p["id"])] = str(p.get("name") or p["id"])
            if labels:
                _PROVIDER_LABELS.clear()
                _PROVIDER_LABELS.update(labels)
        except Exception:
            pass
        _PROVIDER_LABELS_AT = time.time()
    return _PROVIDER_LABELS.get(pid, pid)


def lan_ip():
    """Telefonun paneli acacagi yerel ag adresi (disari veri gondermez)."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))  # UDP connect: paket gondermez, sadece yerel arayuzu secer
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        try:
            return socket.gethostbyname(socket.gethostname())
        except Exception:
            return "127.0.0.1"


def lan_url():
    return f"http://{lan_ip()}:{PORT}"


def qr_png(url):
    """QR kodu yerelde uretir; segno yoksa None (buton gizlenir)."""
    try:
        import segno
    except Exception:
        return None
    try:
        buf = io.BytesIO()
        segno.make(url, error="m").save(buf, kind="png", scale=5, border=2)
        return buf.getvalue()
    except Exception:
        return None


def now_ms():
    return int(time.time() * 1000)


def stamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def fmt_ms(ms):
    try:
        return datetime.fromtimestamp(int(ms) / 1000).strftime("%d.%m %H:%M")
    except Exception:
        return "—"


def chronological(msgs):
    """OpenCode /message listesi EN YENİDEN ESKİYE doğru gelir.

    'Son mesaj' seçerken hep bunu kullan; aksi halde en eski kullanıcı mesajı
    'son mesaj' sanılıp tekrar gönderilir.
    """
    return sorted(msgs or [], key=lambda m: (m.get("time") or {}).get("created", 0))


def mkey(model):
    return f"{model.get('providerID')}::{model.get('id')}"


def refkey(ref):
    return f"{ref.get('providerID')}::{ref.get('id')}"


def score_for(model):
    """Modelin kodlama kalite puani (0-100). Bilinmeyen model icin 50."""
    return MODEL_SCORES.get(model.get("id", ""), 50)


def is_free(model):
    costs = model.get("cost") or []
    if not costs:
        return True
    return all((c.get("input", 0) == 0 and c.get("output", 0) == 0) for c in costs)


def supports_media(model):
    """Model medya (resim/ses/video) girdisi destekliyor mu?"""
    try:
        inputs = (model.get("capabilities") or {}).get("input") or []
        return any(i and i != "text" for i in inputs)
    except Exception:
        return False


def provider_rank(model):
    # Ucretsiz saglayici once, sonra saglayici kimligine gore sabit sira.
    return (0 if is_free(model) else 1, str(model.get("providerID", "")))


def dedupe_models(models):
    """Ayni modeli tek satirda goster: en iyi saglayiciyi sec."""
    best = {}
    for m in models:
        mid = m.get("id", "")
        cur = best.get(mid)
        if cur is None or provider_rank(m) < provider_rank(cur):
            best[mid] = m
    return list(best.values())


# --------------------------------------------------------------------------
# State
# --------------------------------------------------------------------------

def save_state():
    try:
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=1)
    except Exception as e:
        print("kayit hatasi:", e)


def load_state():
    if not os.path.exists(STATE_FILE):
        return
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            d = json.load(f)
        for k in ["results", "winner", "finished", "watch_enabled", "primary_sid", "watch_model",
                  "watch_last_check", "cooldown_until", "failovers", "session_baselines",
                  "handled_errors", "tab_ping", "model_order", "buffer_key", "buffer_ready_at",
                  "pending_retry", "last_good_key", "last_good_at",
                  "model_failures"]:
            if k in d:
                state[k] = d[k]
    except Exception as e:
        print("okuma hatasi:", e)


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------

def get_models():
    data = api("GET", "/api/model", timeout=20).get("data") or []
    return [m for m in data if m.get("enabled", True)]


def fetch_sessions(limit=MAX_SESSIONS):
    """Return (all top-level sessions, most-recently-updated slice)."""
    data = api("GET", "/api/session", timeout=20).get("data") or []
    data = [s for s in data if not s.get("parentID") and not (s.get("time") or {}).get("archived")]
    by_updated = sorted(data, key=lambda s: (s.get("time") or {}).get("updated", 0), reverse=True)
    return data, by_updated[:limit]


def primary_from_sessions(sessions):
    """Kullanicinin uygulamada acik tuttugu sohbet: en son goruntulenen (viewed)."""
    if not sessions:
        return None
    viewed = [s for s in sessions if (s.get("time") or {}).get("viewed")]
    if viewed:
        return max(viewed, key=lambda s: (s.get("time") or {}).get("viewed") or 0)
    return max(sessions, key=lambda s: (s.get("time") or {}).get("updated") or 0)


def get_primary_session():
    try:
        sessions, _ = fetch_sessions()
        s = primary_from_sessions(sessions)
        return s["id"] if s else None
    except Exception:
        return None


def current_model(sid):
    try:
        return api("GET", f"/api/session/{sid}", timeout=10).get("data", {}).get("model") or {}
    except Exception:
        return {}


def make_temp_session(sid=None):
    # Bos bir dizinde acilir: proje talimatlari yuklenmedigi icin test ~40 kat az token yer.
    os.makedirs(PROBE_DIR, exist_ok=True)
    return api("POST", "/api/session",
               {"title": "dashboard-test", "location": {"directory": PROBE_DIR}}, timeout=15)["data"]["id"]


def drop_session(sid):
    try:
        api("DELETE", f"/api/session/{sid}", timeout=10)
    except Exception:
        pass


def cleanup_temp_sessions():
    """Panelin actigi bos test sohbetlerini siler.

    Yalnizca basligi 'dashboard-test' olan ve PROBE_DIR altinda acilmis
    oturumlara dokunur; kullanicinin kendi sohbetlerini asla silmez.
    """
    if state.get("running") or operation_lock.locked():
        return 0
    try:
        sessions = api("GET", "/api/session", timeout=15).get("data") or []
    except Exception:
        return 0
    probe = os.path.normcase(os.path.normpath(PROBE_DIR))
    keep = {state.get("primary_sid") or ""}
    removed = 0
    for s in sessions:
        if not isinstance(s, dict) or s.get("title") != "dashboard-test":
            continue
        sid = s.get("id") or ""
        if not sid or sid in keep:
            continue
        d = str((s.get("location") or {}).get("directory") or "")
        if not d or os.path.normcase(os.path.normpath(d)) != probe:
            continue
        try:
            api("DELETE", f"/api/session/{sid}", timeout=10)
            removed += 1
        except Exception:
            pass
    return removed


def is_failure(msg):
    """Herhangi bir gercek hata (kota, kimlik, model yok, sunucu...). Iptal haric."""
    if msg.get("type") not in ("assistant", "idle", "system"):
        return False
    err = msg.get("error") or {}
    if not err:
        # OpenCode bazen hatayi assistant metni olarak verir (error alani bos).
        txt = msg_error_text(msg)
        return any(k in txt for k in STRONG_ERROR_MARKERS)
    typ = str(err.get("type", "")).lower()
    text = str(err.get("message", "")).lower()
    if "aborted" in typ or "interrupt" in text:
        return False
    return True


def is_quota_error(msg):
    if msg.get("type") not in ("assistant", "idle", "system"):
        return False
    err = msg.get("error") or {}
    typ = str(err.get("type", "")).lower()
    status = err.get("status")
    text = str(err.get("message", "")).lower()
    if not err:
        txt = msg_error_text(msg)
        return any(k in txt for k in STRONG_ERROR_MARKERS)
    if "quota" in typ or "rate" in typ or "free-limit" in typ or "free_limit" in typ or status in (402, 429):
        return True
    return any(k in text for k in [
        "quota", "rate limit", "limit exceeded", "insufficient credit", "more credit", "kota",
        "free usage limit", "usage limit reached", "limit reached", "free limit",
    ])


def extract_reset(retry_ms, text):
    if retry_ms:
        try:
            v = int(retry_ms)
            return f"{v / 1000:.0f} saniye içinde sıfırlanacak" if v >= 1000 else f"{v} ms içinde sıfırlanacak"
        except Exception:
            pass
    m = re.search(
        r'(?:retry[- ]?after|reset(?:sAt|At)?|sıfırlanma)["\':= ]{0,8}'
        r'([0-9]{1,6}\s*(?:ms|s|sn|saniye|dakika|saat|gün|second|minute|hour|day)?)',
        text or "", re.I)
    return m.group(0)[-70:] if m else ""


def explain_error(err, assistant=None):
    err = err or {}
    typ = str(err.get("type", "")).lower()
    msg = str(err.get("message", "") or "")
    status = err.get("status")
    body = str((err.get("response") or {}).get("body", "") or "")
    full = (typ + " " + msg + " " + body).lower()
    reset = extract_reset(err.get("retryAfterMs"), body + " " + msg)
    if not status:
        mh = re.search(r"http\s*(\d{3})", full)
        if mh:
            status = int(mh.group(1))

    if not msg and assistant:
        for part in assistant.get("content", []) or []:
            if part.get("type") == "text":
                msg = str(part.get("text", ""))[:250]
                break

    if "quota" in typ or "rate" in typ or "free-limit" in typ or "free_limit" in typ or status in (402, 429) or any(
            k in full for k in ["quota", "rate limit", "insufficient credit", "more credit", "limit exceeded", "kota",
                                 "free usage limit", "usage limit reached", "limit reached", "free limit"]):
        if status == 429 or "rate" in typ:
            return "quota", "İstek limiti (rate limit)", msg or "Çok fazla istek gönderildi.", reset
        return "quota", "Kota doldu", msg or "Bu modelin kotası veya kontörü tükendi.", reset
    if status == 401 or any(k in full for k in ["api key", "unauthorized", "invalid key", "authentication"]):
        return "auth", "API anahtarı geçersiz", msg or "Kimlik doğrulama başarısız.", reset
    if status == 403 or any(k in full for k in ["forbidden", "access denied", "permission"]):
        return "auth", "Erişim reddedildi", msg or "Bu modele erişim izni yok.", reset
    if status == 404 or any(k in full for k in ["model not found", "unknown model", "does not exist"]):
        return "model", "Model bulunamadı", msg or "Model sağlayıcıda bulunamadı.", reset
    if status and status >= 500:
        return "server", "Sunucu hatası", msg or f"Sağlayıcı HTTP {status} döndürdü.", reset
    if "aborted" in typ or "interrupt" in full:
        return "aborted", "İşlem durduruldu", msg or "Test kullanıcı tarafından durduruldu.", reset
    if "timeout" in full or "etimedout" in full:
        return "timeout", "Zaman aşımı", msg or "Model zamanında yanıt vermedi.", reset
    return "other", "Hata", (msg or "Bilinmeyen bir hata oluştu.")[:250], reset


def make_result(model, kind, label, detail, reset=""):
    return {
        "key": mkey(model),
        "name": model.get("name", model.get("id", "")),
        "provider": model.get("providerID", ""),
        "kind": kind,
        "label": label,
        "detail": detail,
        "reset": reset,
        "tested": stamp(),
    }


def latest_error_created(msgs):
    best = 0
    for m in msgs or []:
        if is_failure(m):
            best = max(best, (m.get("time") or {}).get("created", 0))
    return best


def recent_failure(key):
    # Sohbette yeni hata alan model, eski "çalışıyor" kaydı ezilmemiş olsa bile
    # kısa süre hazır havuza/probe listesine girmesin.
    ev = (state.get("model_failures") or {}).get(key)
    if ev and time.time() - float(ev) < FAILURE_CACHE_SECONDS:
        return True
    r = state["results"].get(key)
    if not r or r.get("kind") == "ok":
        return False
    try:
        t = datetime.strptime(r["tested"], "%Y-%m-%d %H:%M:%S")
        if r.get("kind") == "quota":
            # Kota dolan model ayni gun icinde tekrar denenmesin.
            return t.date() == datetime.now().date()
        age = (datetime.now() - t).total_seconds()
        return age < FAILURE_CACHE_SECONDS
    except Exception:
        return False


def mark_model_failed(model, reason=""):
    """Yeniden gonderimde hata veren modeli kisa sure havuzdan cikar."""
    key = mkey(model)
    with state_lock:
        state.setdefault("model_failures", {})[key] = time.time()
        r = state["results"].get(key)
        if r and r.get("kind") == "ok":
            r.update({
                "kind": "other",
                "label": "Hata",
                "detail": (reason or "Yeniden gönderimde hata verdi")[:200],
                "tested": stamp(),
            })
        if state.get("last_good_key") == key:
            state["last_good_key"] = ""
            state["last_good_at"] = ""
        save_state()


def fresh_ok(key):
    """Model son 30 dk icinde gercekten calistigi dogrulandi mi?

    Failover'da probe beklemeden kullanilabilir model havuzu bunu kullanir.
    Buffer/last_good tek basina yeterli degil: baska bir sohbette hata alan
    model bunlardan biri olabilir; havuzdaki diger modeller devreye girer.
    """
    r = state["results"].get(key)
    if not r or r.get("kind") != "ok":
        return False
    try:
        t = datetime.strptime(r["tested"], "%Y-%m-%d %H:%M:%S")
        return (datetime.now() - t).total_seconds() < QUOTA_CACHE_SECONDS
    except Exception:
        return False


def order_ids():
    """Kaydedilmis siralamayi model kimliklerine cevir (eski 'saglayici::model' kayitlariyla uyumlu)."""
    ids = []
    for k in state.get("model_order") or []:
        mid = str(k).split("::", 1)[-1] if "::" in str(k) else str(k)
        if mid and mid not in ids:
            ids.append(mid)
    return ids


def ordered_models(models):
    """Modelleri sadece modele gore sirala. Saglayici siralama olcutu degildir.

    Ayni modelin farkli saglayicilari yan yana durur; once tercih edilen saglayici gelir.
    Siralama kaydi yoksa kalite puani (yuksek -> dusuk) kullanilir.
    """
    ids = order_ids()
    if not ids:
        return sorted(models, key=lambda m: (-score_for(m), provider_rank(m), m.get("id", "")))
    rank = {mid: i for i, mid in enumerate(ids)}
    known = [m for m in models if m.get("id", "") in rank]
    unknown = [m for m in models if m.get("id", "") not in rank]
    known.sort(key=lambda m: (rank.get(m.get("id", ""), 9999), provider_rank(m)))
    unknown.sort(key=lambda m: (-score_for(m), provider_rank(m), m.get("id", "")))
    return known + unknown


def candidates_for(models, ref, need_media=False):
    """Tercih siralamasina gore, mevcut model haric tum modelleri sirala.

    need_media=True ise medya (resim/ses/video) desteklemeyen modeller elenir;
    siralama yine dashboard listesindeki 1. siradan son siraya dogrudur.
    """
    ordered = ordered_models(models)
    current_key = refkey(ref)
    out = [m for m in ordered if mkey(m) != current_key]
    if need_media:
        out = [m for m in out if supports_media(m)]
    return out


# --------------------------------------------------------------------------
# Test a model in a throwaway session (minimum tokens, real chat untouched)
# --------------------------------------------------------------------------

def test_model(model, sid):
    key = mkey(model)
    ref = {"id": model["id"], "providerID": model["providerID"]}
    with state_lock:
        state["current"] = model.get("name", model["id"])
        state["current_key"] = key

    try:
        api("POST", f"/api/session/{sid}/model", {"model": ref}, timeout=15)
    except Exception as e:
        return make_result(model, "other", "Modele geçilemedi", str(e)[:200])

    try:
        before = api("GET", f"/api/session/{sid}/message", timeout=15).get("data") or []
    except Exception:
        before = []
    idle_before = max([m.get("time", {}).get("created", 0) for m in before if m.get("type") == "idle"], default=0)

    try:
        resp = api("POST", f"/api/session/{sid}/prompt", {"text": TEST_TEXT}, timeout=20)
        start = ((resp.get("data") or {}).get("time") or {}).get("created") or now_ms()
    except ApiError as e:
        try:
            err = json.loads(e.body).get("error", {})
        except Exception:
            err = {"message": e.body, "status": e.status}
        kind, label, detail, reset = explain_error(err)
        return make_result(model, kind, label, detail, reset)
    except Exception as e:
        return make_result(model, "other", "Mesaj gönderilemedi", str(e)[:200])

    deadline = time.time() + POLL_TIMEOUT
    last_assistant = None
    while time.time() < deadline:
        if stop_flag.is_set():
            return make_result(model, "aborted", "İşlem durduruldu", "Test kullanıcı tarafından durduruldu.")
        try:
            msgs = api("GET", f"/api/session/{sid}/message", timeout=15).get("data") or []
        except Exception as e:
            return make_result(model, "other", "Yanıt okunamadı", str(e)[:200])

        fresh = chronological([m for m in msgs if (m.get("time") or {}).get("created", 0) > idle_before])
        assistants = [m for m in fresh if m.get("type") == "assistant"]
        if assistants:
            last_assistant = assistants[-1]
        idles = [m for m in fresh if m.get("type") == "idle"
                 and (m.get("time") or {}).get("created", 0) >= start - 1500]

        if idles:
            idle = idles[-1]
            err = idle.get("error") or (last_assistant or {}).get("error")
            outcome = idle.get("outcome", "")
            if err or outcome == "failed":
                kind, label, detail, reset = explain_error(err, last_assistant)
                return make_result(model, kind, label, detail, reset)
            if outcome == "interrupted":
                return make_result(model, "aborted", "İşlem durduruldu", "Yanıt üretimi kesildi.")
            tokens = (last_assistant or {}).get("tokens") or {}
            detail = f"Yanıt verdi — {tokens.get('input', 0)} giriş + {tokens.get('output', 0)} çıkış token"
            cached = (tokens.get("cache") or {}).get("read", 0)
            if cached:
                detail += f", {cached} önbellek"
            return make_result(model, "ok", "Çalışıyor (limit var)", detail)

        time.sleep(1)

    return make_result(model, "timeout", "Zaman aşımı", f"{POLL_TIMEOUT} saniye içinde yanıt gelmedi.")


def finish_run(note):
    global finish_signal
    with state_lock:
        state["running"] = False
        state["current"] = ""
        state["current_key"] = ""
        state["finished"] = stamp()
        state["note"] = note
        save_state()
    finish_signal = True


# --------------------------------------------------------------------------
# Failover: test the next models in a throwaway session, switch the target chat
# --------------------------------------------------------------------------

def apply_model(sid, model):
    """Secili modeli sohbete uygula; gerekiyorsa varyantlari sirayla dene."""
    base = {"id": model["id"], "providerID": model["providerID"]}
    variants = [None] + [v.get("id") for v in (model.get("variants") or []) if v.get("id")]
    for variant in variants:
        ref = dict(base)
        if variant:
            ref["variant"] = variant
        try:
            api("POST", f"/api/session/{sid}/model", {"model": ref}, timeout=15)
            return True
        except Exception:
            continue
    return False


def get_last_user_text(sid):
    """Sohbetin son kullanici mesajinin metnini döndür."""
    try:
        msgs = chronological(api("GET", f"/api/session/{sid}/message", timeout=15).get("data") or [])
        user_msgs = [m for m in msgs if m.get("type") == "user"]
        if not user_msgs:
            return ""
        last = user_msgs[-1]
        return str(last.get("text", "") or "").strip()
    except Exception:
        return ""


def user_files(sid, created):
    """Belirli bir kullanici mesajinin dosyalarini (medya) dondurur.

    Resim/foto gibi ekler mesaj listesinde ayri bir 'user' kaydi olarak
    'files' alaniyla gelir. Metin mesajindan hemen sonra olusturulurlar;
    bu yuzden created zamanina en yakin sonraki files'li kayit alınır.
    """
    try:
        msgs = chronological(api("GET", f"/api/session/{sid}/message", timeout=15).get("data") or [])
        # 1) Ayni created zamanina sahip files'li kayit
        same = [m for m in msgs
                if m.get("type") == "user" and m.get("files")
                and (m.get("time") or {}).get("created", 0) == created]
        if same:
            return same[-1].get("files") or []
        # 2) Metinden sonraki en yakin files'li kayit (5 sn pencere)
        after = [m for m in msgs
                 if m.get("type") == "user" and m.get("files")
                 and 0 <= (m.get("time") or {}).get("created", 0) - created <= 5000]
        if after:
            return after[-1].get("files") or []
    except Exception:
        pass
    return []


STRONG_ERROR_MARKERS = (
    "free usage limit reached", "usage limit reached", "limit reached",
    "rate limit exceeded", "provider.free-limit", "invalid or missing api key",
)

FAIL_TEXT_MARKERS = STRONG_ERROR_MARKERS + (
    "free usage limit", "free limit", "quota", "rate limit", "api key",
    "model not found", "insufficient",
)


def msg_error_text(msg):
    """Mesajin hata metnini (varsa) dondurur."""
    err = msg.get("error") or {}
    parts = [str(err.get("message", "") or ""), str(err.get("type", "") or "")]
    body = err.get("response") or {}
    if isinstance(body, dict):
        parts.append(str(body.get("body", "") or ""))
    for part in (msg.get("content") or []):
        if isinstance(part, dict) and part.get("type") == "text":
            parts.append(str(part.get("text", "") or ""))
    return " ".join(parts).lower()


def last_turn_needs_retry(sid):
    """Gercekten son gonderilen kullanici mesajini bul; yarim/yanitsiz/hataliysa dondur.

    OpenCode mesaj listesi ters kronolojik geldigi once chronological() ile duzeltiyoruz.
    Tamamlanmis, basarili yanitlanmis mesaj icin (None, "") dondurur.
    """
    try:
        msgs = chronological(api("GET", f"/api/session/{sid}/message", timeout=15).get("data") or [])
        user_msgs = [m for m in msgs if m.get("type") == "user"]
        if not user_msgs:
            return None, ""
        last_user = user_msgs[-1]  # artik GERCEKTEN en yeni kullanici mesaji
        user_created = (last_user.get("time") or {}).get("created", 0)
        user_text = str(last_user.get("text", "") or "").strip()
        if not user_text:
            return None, ""

        # Bu kullanici mesajindan SONRA gelen olaylar
        after = [(m.get("time") or {}).get("created", 0) > user_created for m in msgs]
        after_msgs = [m for m, ok in zip(msgs, after) if ok]

        asst_after = [m for m in after_msgs if m.get("type") == "assistant"]
        idle_after = [m for m in after_msgs if m.get("type") == "idle"]

        # 1) Son mesajdan sonra GERCEK model hatasi var mi? -> yeniden gonder.
        #    compaction / system / model-switched / interrupt sistem olaylarini sayma.
        for m in after_msgs:
            if m.get("type") not in ("assistant", "idle"):
                continue
            err = m.get("error") or {}
            if err and str(err.get("message") or "").strip():
                return user_created, user_text
            if m.get("outcome") == "failed":
                return user_created, user_text
            txt = msg_error_text(m)
            if txt and any(marker in txt for marker in FAIL_TEXT_MARKERS):
                return user_created, user_text

        # 2) Hic assistant yaniti / basarili idle yoksa -> sunucuya ulasmamis/yanitsiz
        if not asst_after and not any(m.get("outcome") == "succeeded" for m in idle_after):
            return user_created, user_text

        # 3) Basarili idle + assistant varsa -> tamamlandi, bosuna tekrar gonderme
        if any(m.get("outcome") == "succeeded" for m in idle_after):
            return None, ""

        # 4) Assistant var ama idle yok -> hala uretiliyor olabilir, dokunma
        if asst_after:
            return None, ""

        return None, ""
    except Exception:
        return None, ""


def capture_pending_retry(sid, err_created=0):
    """Hata TESPIT EDILDIGI ANDA son kullanici mesajini yakala.

    Revert islemi basarisiz mesaji silebildigi icin, sonradan mesaj listesinden
    'son mesaj' aramak yanlis/ tamamlanmis eski mesaji bulur. Bu yuzden metni
    hata aninda kaydedip failover'da onu kullaniriz.
    """
    try:
        msgs = chronological(api("GET", f"/api/session/{sid}/message", timeout=15).get("data") or [])
        users = [m for m in msgs if m.get("type") == "user"]
        if not users:
            return None
        cand = None
        if err_created:
            prior = [m for m in users if (m.get("time") or {}).get("created", 0) <= err_created]
            if prior:
                cand = prior[-1]
        if cand is None:
            cand = users[-1]
        uc = (cand.get("time") or {}).get("created", 0)
        text = str(cand.get("text", "") or "").strip()
        if not text:
            return None
        # Bu mesajdan once basarili yanit varsa zaten tamamlanmistir, resend edilmez.
        between = [m for m in msgs if uc < (m.get("time") or {}).get("created", 0) <= err_created]
        if err_created and any(m.get("outcome") == "succeeded" for m in between):
            return None
        # Medya ekleri de yakala: revert onlari da silebilir.
        files = user_files(sid, uc)
        pending = {"sid": sid, "text": text, "created": uc, "captured": stamp()}
        if files:
            pending["files"] = files
        with state_lock:
            state["pending_retry"] = pending
            save_state()
        return pending
    except Exception:
        return None


def revert_and_resend(sid, user_text, winner, revert_if_match=True, files=None, captured_created=0):
    """Basarisiz yaniti geri al, modele gec ve kullanici mesajini yeniden gonder.

    revert_if_match=True ise sadece sohbetteki son kullanici mesaji bu metinse revert yapilir.
    Hata alan mesaj otomatik silinmisse revert atlanir, dogrudan yeniden gonderilir.
    files verilirse medya ekleri de yeniden gonderilir (data URI formatina cevrilir).
    captured_created: yakalanan mesajin zaman damgasi. Daha yeni bir kullanici mesaji
    geldiyse eski mesaji tekrar gonderme (duplicate korumasi).
    """
    if not user_text:
        return False
    try:
        # 1. Basarisiz/yanitsiz mesaji geri al (kullanici mesajina kadar revert)
        msgs = chronological(api("GET", f"/api/session/{sid}/message", timeout=15).get("data") or [])
        user_msgs = [m for m in msgs if m.get("type") == "user"]
        asst_after = False
        reverted = False
        should_revert = True
        if user_msgs:
            last_user = user_msgs[-1]
            last_user_id = last_user.get("id")
            user_created = (last_user.get("time") or {}).get("created", 0)
            current_text = str(last_user.get("text", "") or "").strip()
            if revert_if_match and current_text != str(user_text).strip():
                # Kullanici bu arada yeni bir mesaj yazdiysa eski mesaji tekrar gonderme.
                try:
                    newer = int(captured_created or 0) and user_created > int(captured_created)
                except Exception:
                    newer = False
                if newer:
                    return False
                # Hata alan mesaj zaten silinmis: tamamlanmis eski mesaji revert etme.
                should_revert = False
            asst_after = any(m.get("type") == "assistant"
                             and (m.get("time") or {}).get("created", 0) > user_created
                             for m in msgs)
            if should_revert:
                try:
                    api("POST", f"/api/session/{sid}/revert/stage",
                        {"messageID": last_user_id}, timeout=15)
                    api("POST", f"/api/session/{sid}/revert/commit", {}, timeout=15)
                    reverted = True
                except Exception:
                    try:
                        api("DELETE", f"/api/session/{sid}/revert", timeout=10)
                    except Exception:
                        pass

        # Metin hala sohbette, yanit yoksa ve revert basarisizsa duplicate olmasin diye gonderme.
        if should_revert and user_msgs and (not asst_after) and (not reverted):
            apply_model(sid, winner)
            return False

        # 2. Modele gec
        apply_model(sid, winner)

        # 3. Kullanici mesajini yeniden gonder (medya ekleriyle)
        body = {"text": user_text}
        if files:
            send_files = []
            for f in files:
                if not isinstance(f, dict) or not f.get("data"):
                    continue
                mime = str(f.get("mime") or "application/octet-stream")
                send_files.append({
                    "id": f.get("id") or f.get("name") or "file",
                    "name": str(f.get("name") or "file"),
                    "mime": mime,
                    "uri": f"data:{mime};base64,{f['data']}",
                })
            if send_files:
                body["files"] = send_files
        try:
            r = api("POST", f"/api/session/{sid}/prompt", body, timeout=20)
        except ApiError:
            # Model istegi aninda reddetti (or. medya desteklemiyor / 400).
            return "failed"
        start = ((r.get("data") or {}).get("time") or {}).get("created") or now_ms()

        # 4. Yeni yaniti bekle (max 60s)
        deadline = time.time() + 60
        while time.time() < deadline:
            try:
                mlist = api("GET", f"/api/session/{sid}/message", timeout=15).get("data") or []
            except Exception:
                break
            for m in mlist:
                if m.get("type") == "idle" and (m.get("time") or {}).get("created", 0) >= start - 1500:
                    err = m.get("error") or {}
                    outcome = m.get("outcome", "")
                    if err or outcome == "failed":
                        # Model mesaji kabul etmedi: failover siradaki adaya gecebilir.
                        return "failed"
                    if outcome == "succeeded":
                        return True
            time.sleep(2)
        return False
    except Exception:
        return False


def failover(sid=None, reason="Limit doldu", force=False, trigger_created=None, ref_hint=None):
    global last_prewarm_at
    if not operation_lock.acquire(blocking=False):
        return False
    temp = None
    try:
        with state_lock:
            if state["running"]:
                return False
            stop_flag.clear()
            state["running"] = True
            state["done"] = 0
            if force:
                state["results"] = {}
            state["started"] = stamp()
            state["finished"] = ""
            state["note"] = reason
            save_state()

        if not sid:
            sid = get_primary_session()
        if not sid:
            finish_run("Açık sohbet bulunamadı.")
            return True

        try:
            sinfo = api("GET", f"/api/session/{sid}", timeout=10).get("data", {})
        except Exception:
            sinfo = {}
        stitle = (sinfo.get("title") or sid[:14])[:40]

        models = get_models()
        # Izleyici sohbetin modelini zaten biliyor: /api/session failsa bile hata
        # alan model dogru tespit edilsin ve hazir havuzdan cikarilmasin.
        ref = ref_hint if (ref_hint and ref_hint.get("id")) else current_model(sid)

        # Hataya dusen modeli hemen "basarisiz" olarak kaydet: tekrar tekrar test edilmesin.
        ref_k = refkey(ref)
        if ref_k and ref_k != "None::None":
            reason_low = (reason or "").lower()
            is_quota = any(x in reason_low for x in ["kota", "limit", "quota", "rate", "429", "402", "ücretsiz kullanım"])
            fail_kind = "quota" if is_quota else "other"
            fail_label = "Kota/Limite takıldı" if is_quota else "Hata verdi"
            with state_lock:
                prev = state["results"].get(ref_k, {})
                # Mevcut basarili kaydi ezme; hata/kota ise guncelle.
                if prev.get("kind") != "ok" or is_quota:
                    state["results"][ref_k] = {
                        "key": ref_k,
                        "name": prev.get("name") or ref.get("id", ref_k),
                        "provider": ref.get("providerID", ""),
                        "id": ref.get("id", ""),
                        "kind": fail_kind,
                        "label": fail_label,
                        "detail": (reason or "")[:200],
                        "reset": prev.get("reset", ""),
                        "tested": stamp(),
                    }
                # Hataya dusen model artik "iyi" sayilmaz.
                if state.get("last_good_key") == ref_k:
                    state["last_good_key"] = ""
                    state["last_good_at"] = ""
                # Kisa sureli hata olayi: "Hata" etiketi genel olsa bile bu model
                # havuzdan/probe listesinden cikar (ayni model tekrar secilmesin).
                fails = state.setdefault("model_failures", {})
                for old in [k for k, v in fails.items() if time.time() - float(v) > 86400]:
                    fails.pop(old, None)
                fails[ref_k] = time.time()
                save_state()

        # Medya ihtiyaci: hata aninda yakalanan mesajda (varsa) dosya eki var mi?
        _p = state.get("pending_retry") or {}
        need_media = bool(_p.get("sid") == sid and _p.get("files"))
        if not need_media:
            try:
                _msgs = chronological(api("GET", f"/api/session/{sid}/message", timeout=10).get("data") or [])
                _users = [m for m in _msgs if m.get("type") == "user"]
                if _users:
                    _uc = (_users[-1].get("time") or {}).get("created", 0)
                    need_media = bool(user_files(sid, _uc))
            except Exception:
                need_media = False

        order = candidates_for(models, ref, need_media=need_media)
        # Medya destekleyen model kalmadiysa tum listeyle devam et (medya olsa bile).
        if need_media and not order:
            order = candidates_for(models, ref)
        with state_lock:
            state["total"] = len(order)
            save_state()

        winner = None
        skipped_keys = []
        skipped_set = set()

        # 0) Son 30 dk icinde calisan TUM modelleri probe yapmadan kullan.
        #    last_good / tampon oncelikli; digerleri siralama sırasına gore.
        #    Boylece baska bir sohbette hata alan model tampon olsa bile
        #    havuzdaki baska bir model aninda devreye girer.
        lg_key = state.get("last_good_key", "")
        buf_key = state.get("buffer_key", "")
        pref = [k for k in (lg_key, buf_key) if k]
        ready = []
        for idx, m in enumerate(order):
            k = mkey(m)
            if fresh_ok(k) and not recent_failure(k):
                ready.append((pref.index(k) if k in pref else len(pref), idx, k, m))
        if ready:
            ready.sort(key=lambda x: (x[0], x[1]))
            _, _, rk, winner = ready[0]
            with state_lock:
                state["done"] = 1
                state["total"] = 1
                state["note"] = reason + " → Hazır model seçiliyor..."
                save_state()

        # 2) Tampon yoksa siradaki modelleri hizli dene.
        if not winner:
            for retry_skipped in (False, True):
                for m in order:
                    if stop_flag.is_set():
                        break
                    key = mkey(m)
                    if key == buf_key and not force:
                        continue  # tampon denendi/basarisizdi
                    if not retry_skipped:
                        if not force and recent_failure(key):
                            skipped_keys.append(key)
                            skipped_set.add(key)
                            continue
                    elif key not in skipped_set:
                        continue
                    else:
                        prev = state["results"].get(key, {})
                        if prev.get("kind") == "quota":
                            continue
                    if temp is None:
                        temp = make_temp_session()
                    res = test_model(m, temp)
                    with state_lock:
                        state["results"][res["key"]] = res
                        state["done"] += 1
                        save_state()
                    if res["kind"] == "ok":
                        winner = m
                        with state_lock:
                            state["buffer_key"] = mkey(m)
                            state["buffer_ready_at"] = stamp()
                            state["last_good_key"] = mkey(m)
                            state["last_good_at"] = stamp()
                            save_state()
                        break
                if winner or stop_flag.is_set():
                    break

        # Liste bitti, kullanilabilir model kalmadiysa: ayni gun kota isaretlerini sifirla ve bastan dene.
        if not winner and not stop_flag.is_set():
            quota_keys = [mkey(m) for m in order
                          if state["results"].get(mkey(m), {}).get("kind") == "quota"]
            if quota_keys:
                with state_lock:
                    for k in quota_keys:
                        r = state["results"].get(k)
                        if r and r.get("kind") == "quota":
                            r["tested"] = "2000-01-01 00:00:00"
                            r["note"] = "Gün sonu sıfırlama - tekrar denenecek"
                    state["note"] = reason + " → Liste bitti, kota işaretleri sıfırlanıp baştan deneniyor..."
                    save_state()
                for m in order:
                    if stop_flag.is_set():
                        break
                    key = mkey(m)
                    if recent_failure(key):
                        continue
                    if temp is None:
                        temp = make_temp_session()
                    res = test_model(m, temp)
                    with state_lock:
                        state["results"][res["key"]] = res
                        state["done"] += 1
                        save_state()
                    if res["kind"] == "ok":
                        winner = m
                        with state_lock:
                            state["buffer_key"] = mkey(m)
                            state["buffer_ready_at"] = stamp()
                            state["last_good_key"] = mkey(m)
                            state["last_good_at"] = stamp()
                            save_state()
                        break

        # Secilen modeli hem hata alan sohbete hem de o an acik olan sohbete uygula.
        # Sadece yarim/yanitsiz/basarisiz son mesaj varsa revert+resend yap.
        # Tamamlanmis eski mesaji bosuna tekrar gonderme.
        applied = []
        resent = False
        open_sid = get_primary_session()

        # Once hata aninda yakalanan mesaji kullan (revert ile silinmis olabilir).
        pending = state.get("pending_retry") or {}
        retry_text = ""
        retry_files = None
        retry_created = 0
        if pending.get("sid") == sid and pending.get("text"):
            try:
                cap = datetime.strptime(pending["captured"], "%Y-%m-%d %H:%M:%S")
                if (datetime.now() - cap).total_seconds() < 600:
                    retry_text = str(pending["text"])
                    retry_files = pending.get("files")
                    retry_created = int(pending.get("created") or 0)
            except Exception:
                pass
        if not retry_text:
            retry_created, retry_text = last_turn_needs_retry(sid)
            if retry_created:
                retry_files = user_files(sid, retry_created)

        # Mesajda medya varsa yeni model medya desteklemek zorunda.
        need_media = bool(retry_files)

        # Kullanici failover surerken elle baska bir model sectiyse ona dokunma.
        manual_override = False
        if winner and not force:
            try:
                cur_now = current_model(sid)
            except Exception:
                cur_now = {}
            now_key = refkey(cur_now) if cur_now.get("id") else ""
            if now_key and now_key not in (refkey(ref), mkey(winner)):
                manual_override = True

        if winner and not manual_override:
            tried = set()
            for _attempt in range(3):
                if not winner:
                    break
                tried.add(mkey(winner))
                # Hata alan sohbette: yarim/yanitsiz mesaj varsa revert + resend
                if retry_text:
                    outcome = revert_and_resend(
                        sid, retry_text, winner, revert_if_match=True,
                        files=retry_files, captured_created=retry_created)
                    if outcome == "failed":
                        # Secilen model mesaji kabul etmedi (or. medya desteklemiyor):
                        # hemen siradaki uygun modele gec, ayni modelde takilma.
                        mark_model_failed(winner, reason)
                        winner = None
                        for cand in order:
                            ck = mkey(cand)
                            if ck in tried or recent_failure(ck):
                                continue
                            if need_media and not supports_media(cand):
                                continue
                            winner = cand
                            break
                        continue
                    if outcome:
                        applied.append(sid)
                        resent = True
                        break
                if apply_model(sid, winner):
                    applied.append(sid)
                break

            # Acik sohbet (farkliysa) sadece model degistir
            if winner and open_sid and open_sid != sid:
                if apply_model(open_sid, winner):
                    applied.append(open_sid)

        if retry_text:
            with state_lock:
                state["pending_retry"] = {}
                save_state()

        # Yeniden gonderim basarisiz olduysa yeni hata da "islenmis" sayilsin:
        # ayni mesaji 3 saniyede bir tekrar tekrar gonderme.
        if retry_text and sid not in applied:
            try:
                tmsgs = api("GET", f"/api/session/{sid}/message", timeout=15).get("data") or []
                tcreated = latest_error_created(tmsgs)
            except Exception:
                tcreated = 0
            if tcreated:
                with state_lock:
                    state["handled_errors"][sid] = max(
                        state["handled_errors"].get(sid, 0), tcreated)

        # Modeli degistirdigimiz sohbetlerdeki eski hata mesajlarini "islenmis" say.
        for t in applied:
            try:
                tmsgs = api("GET", f"/api/session/{t}/message", timeout=15).get("data") or []
                tcreated = latest_error_created(tmsgs)
            except Exception:
                tcreated = 0
            with state_lock:
                state["handled_errors"][t] = max(state["handled_errors"].get(t, 0), tcreated)

        now = now_ms()
        with state_lock:
            if not winner:
                state["pending_retry"] = {}
            state["cooldown_until"] = time.time() + COOLDOWN_SECONDS
            state["session_baselines"][sid] = {"updated": now, "last_created": now}
            for t in applied:
                state["session_baselines"][t] = {"updated": now, "last_created": now}
            if winner and applied:
                wk = mkey(winner)
                state["winner"] = wk
                state["primary_sid"] = applied[-1]
                state["watch_model"] = wk
                state["last_good_key"] = wk
                state["last_good_at"] = stamp()
                # Tampon tuketildiyse temizle; watcher siradaki 1 modeli tekrar hazirlar.
                if state.get("buffer_key") == wk:
                    state["buffer_key"] = ""
                    state["buffer_ready_at"] = ""
                where = "açık sohbetine" if applied[-1] != sid else f"'{stitle}' sohbetine"
                if resent:
                    note = f"{reason} → {winner.get('name')} {where} seçildi. Yarım/yanıtsız mesaj geri alınıp yeniden gönderildi, kaldığın yerden devam edebilirsin."
                elif retry_text:
                    note = f"{reason} → {winner.get('name')} {where} seçildi. Yarım/yanıtsız mesaj algılandı; modeli değiştirdim, tekrar göndermek için gönder'e basabilirsin."
                else:
                    note = f"{reason} → {winner.get('name')} {where} seçildi. Tamamlanmış mesajlara dokunulmadı, kaldığın yerden devam edebilirsin."
                state["failovers"].append({"time": stamp(), "session": stitle, "from": refkey(ref),
                                           "to": mkey(winner), "reason": reason,
                                           "applied": applied, "resent": resent})
            elif stop_flag.is_set():
                note = "İşlem durduruldu."
            elif manual_override:
                note = (f"{reason} → kullanıcı bu arada başka bir model seçti; "
                        "otomatik değişiklik yapılmadı, seçimin korundu.")
            else:
                extra = f" ({len(skipped_keys)} model önce denendi, tekrar denendi)" if skipped_keys else ""
                note = f"'{stitle}': {reason} → çalışan model bulunamadı{extra}."
            state["failovers"] = state["failovers"][-20:]
            if trigger_created and sid:
                state["handled_errors"][sid] = max(state["handled_errors"].get(sid, 0), trigger_created)
        finish_run(note)
        if winner and applied:
            last_prewarm_at = 0  # siradaki tamponu hemen hazirla
        return True
    except Exception as e:
        finish_run(f"Hata: {str(e)[:150]}")
        if trigger_created and sid:
            with state_lock:
                state["handled_errors"][sid] = max(state["handled_errors"].get(sid, 0), trigger_created)
                save_state()
        return True
    finally:
        # Hata/erken cikis dahil her durumda bos test sohbetini sil.
        if temp:
            drop_session(temp)
        operation_lock.release()


def run_one(key, force=False):
    if not operation_lock.acquire(blocking=False):
        return
    temp = None
    try:
        with state_lock:
            if state["running"]:
                return
            stop_flag.clear()
            state["running"] = True
            state["total"] = 1
            state["done"] = 0
            state["started"] = stamp()
            state["finished"] = ""
            state["note"] = "Manuel model testi"
            save_state()
        sid = get_primary_session()
        models = get_models()
        model = next((m for m in models if mkey(m) == key), None)
        if not sid or not model:
            finish_run("Sohbet veya model bulunamadı.")
            return
        temp = make_temp_session()
        res = test_model(model, temp)
        drop_session(temp)
        temp = None
        if res["kind"] == "ok":
            apply_model(sid, model)
            with state_lock:
                state["winner"] = key
                state["primary_sid"] = sid
                state["watch_model"] = key
        with state_lock:
            state["results"][key] = res
            state["done"] = 1
            state["cooldown_until"] = time.time() + COOLDOWN_SECONDS
        msg = f"{model.get('name')}: {res['label']}"
        if res["kind"] == "ok":
            msg += " — açık sohbete seçildi, kaldığın yerden devam edebilirsin."
        finish_run(msg)
    except Exception as e:
        finish_run(f"Hata: {str(e)[:150]}")
    finally:
        if temp:
            drop_session(temp)
        operation_lock.release()


# --------------------------------------------------------------------------
# Buffer: keep next preferred model pre-warmed for fast failover
# --------------------------------------------------------------------------

def prewarm_buffer():
    """Siradaki 1 modeli arka planda test et; limit gelince hizli gecis icin hazir dursun."""
    if state["running"]:
        return
    try:
        models = get_models()
        if not models:
            return
        # Mevcut modeli belirle
        ref = {}
        sid = get_primary_session()
        if sid:
            ref = current_model(sid)
        if not ref.get("id"):
            wk = state.get("watch_model", "")
            if wk and "::" in wk:
                p, i = wk.split("::", 1)
                ref = {"providerID": p, "id": i}

        cands = candidates_for(models, ref) if ref.get("id") else ordered_models(models)
        # Hazir havuzu buyut: taze "ok" modelleri gec, ilk test edilmemis adayi
        # probe et. Tum adaylar hazirsa ilkini tampon olarak isaretle ve cik.
        # (Tek bir tampon baska sohbette hata verirse yetersiz kalabilir.)
        target = None
        ready = []
        for m in cands:
            k = mkey(m)
            if fresh_ok(k) and not recent_failure(k):
                ready.append(m)
                continue
            if not recent_failure(k):
                target = m
                break
        if target is None:
            if ready:
                with state_lock:
                    state["buffer_key"] = mkey(ready[0])
                    state["buffer_ready_at"] = stamp()
                    if not state.get("last_good_key"):
                        state["last_good_key"] = mkey(ready[0])
                        state["last_good_at"] = stamp()
                    save_state()
            return

        # Hizli probe: temp session, kisa bekleme
        temp = None
        try:
            temp = make_temp_session()
            res = test_model_quiet(target, temp)
        finally:
            if temp:
                drop_session(temp)

        with state_lock:
            state["results"][res["key"]] = res
            if res["kind"] == "ok":
                state["buffer_key"] = res["key"]
                state["buffer_ready_at"] = stamp()
                state["last_good_key"] = res["key"]
                state["last_good_at"] = stamp()
            else:
                # Bu model olmadiysa buffer'i temizle; sonraki dongude digerine bakilir
                if state.get("buffer_key") == res["key"]:
                    state["buffer_key"] = ""
                    state["buffer_ready_at"] = ""
            save_state()
    except Exception:
        pass


def test_model_quiet(model, sid):
    """Buffer prewarm icin sessiz test - state['running']/UI notlarini kirletmez."""
    key = mkey(model)
    ref = {"id": model["id"], "providerID": model["providerID"]}
    try:
        api("POST", f"/api/session/{sid}/model", {"model": ref}, timeout=15)
    except Exception as e:
        return make_result(model, "other", "Modele geçilemedi", str(e)[:200])

    try:
        before = api("GET", f"/api/session/{sid}/message", timeout=15).get("data") or []
    except Exception:
        before = []
    idle_before = max([m.get("time", {}).get("created", 0) for m in before if m.get("type") == "idle"], default=0)

    try:
        resp = api("POST", f"/api/session/{sid}/prompt", {"text": TEST_TEXT}, timeout=20)
        start = ((resp.get("data") or {}).get("time") or {}).get("created") or now_ms()
    except ApiError as e:
        try:
            err = json.loads(e.body).get("error", {})
        except Exception:
            err = {"message": e.body, "status": e.status}
        kind, label, detail, reset = explain_error(err)
        return make_result(model, kind, label, detail, reset)
    except Exception as e:
        return make_result(model, "other", "Mesaj gönderilemedi", str(e)[:200])

    deadline = time.time() + 20  # buffer probe kisa
    last_assistant = None
    while time.time() < deadline:
        try:
            msgs = api("GET", f"/api/session/{sid}/message", timeout=15).get("data") or []
        except Exception as e:
            return make_result(model, "other", "Yanıt okunamadı", str(e)[:200])
        fresh = chronological([m for m in msgs if (m.get("time") or {}).get("created", 0) > idle_before])
        assistants = [m for m in fresh if m.get("type") == "assistant"]
        if assistants:
            last_assistant = assistants[-1]
        idles = [m for m in fresh if m.get("type") == "idle"
                 and (m.get("time") or {}).get("created", 0) >= start - 1500]
        if idles:
            idle = idles[-1]
            err = idle.get("error") or (last_assistant or {}).get("error")
            outcome = idle.get("outcome", "")
            if err or outcome == "failed":
                kind, label, detail, reset = explain_error(err, last_assistant)
                return make_result(model, kind, label, detail, reset)
            if outcome == "interrupted":
                return make_result(model, "aborted", "İşlem durduruldu", "Yanıt üretimi kesildi.")
            if outcome == "succeeded":
                text = str(last_assistant.get("text", "")) if last_assistant else ""
                detail = text.strip()[:120] or "Yanıt alındı"
                return make_result(model, "ok", "Çalışıyor", detail)
        time.sleep(2)
    return make_result(model, "timeout", "Zaman aşımı", "20 saniye içinde yanıt gelmedi.")


def maybe_prewarm():
    global last_prewarm_at
    now = time.time()
    if now - last_prewarm_at < 45:
        return
    if state.get("running"):
        return
    # Aktif model haric en az 2 taze calisan model hazirsa atla. Aktif modeli
    # saymak yaniltir: o model zaten hata veren sohbette kullanilamaz.
    cur = state.get("watch_model", "")
    with state_lock:
        ready_count = sum(1 for k in list(state["results"]) if k != cur and fresh_ok(k))
    if ready_count >= 2:
        return
    if not prewarm_lock.acquire(blocking=False):
        return
    last_prewarm_at = now

    def _run():
        try:
            prewarm_buffer()
        finally:
            prewarm_lock.release()

    threading.Thread(target=_run, daemon=True).start()


# --------------------------------------------------------------------------
# Watcher: monitors EVERY recent chat (local-only, no external API calls)
# --------------------------------------------------------------------------

def watcher_loop():
    last_full = 0.0
    last_cleanup = 0.0
    while True:
        try:
            # Kullanici mesaji gonderirken modeli ASLA otomatik degistirme.
            # Model secimi sadece gercek bir hata goruldugunde (failover) yapilir.

            # Periyodik temizlik: yarida kalmis bos test sohbetlerini sil.
            if time.time() - last_cleanup > 300 and not state["running"]:
                last_cleanup = time.time()
                cleanup_temp_sessions()

            # Hata taramasi daha seyrek (WATCH_INTERVAL).
            if time.time() - last_full < WATCH_INTERVAL:
                time.sleep(MEDIA_POLL_SECONDS)
                continue
            last_full = time.time()
            if state["watch_enabled"] and not state["running"]:
                with state_lock:
                    state["watch_last_check"] = stamp()
                save_state()
            # Cooldown taramayi ENGELLEMEZ: ayni hata handled_errors ile atlanir,
            # baska sohbette yeni hata olursa hemen gorulur. Global bekleme
            # "bazen 15 sn sonra tepki veriyor" sorununun ana nedeniydi.
            if state["watch_enabled"] and not state["running"]:
                sessions, recent = fetch_sessions()
                primary = primary_from_sessions(sessions)
                baselines = state["session_baselines"]
                valid_ids = set(s["id"] for s in recent)

                for k in list(baselines.keys()):
                    if k not in valid_ids:
                        baselines.pop(k, None)
                for k in list(state["handled_errors"].keys()):
                    if k not in valid_ids:
                        state["handled_errors"].pop(k, None)

                with state_lock:
                    if primary:
                        state["primary_sid"] = primary["id"]
                        try:
                            state["watch_model"] = refkey(primary.get("model") or {})
                        except Exception:
                            pass

                trigger = None
                for s in recent:
                    sid = s["id"]
                    updated = (s.get("time") or {}).get("updated", 0)
                    base = baselines.get(sid)
                    if base is None:
                        try:
                            msgs = api("GET", f"/api/session/{sid}/message", timeout=15).get("data") or []
                        except Exception:
                            msgs = []
                        start_err = latest_error_created(msgs)
                        baselines[sid] = {"updated": updated, "last_created": updated}
                        with state_lock:
                            state["handled_errors"][sid] = max(
                                state["handled_errors"].get(sid, 0), start_err)
                        continue
                    if updated <= base.get("updated", 0):
                        continue

                    try:
                        msgs = api("GET", f"/api/session/{sid}/message", timeout=15).get("data") or []
                    except Exception:
                        continue

                    err_created = latest_error_created(msgs)
                    already = state["handled_errors"].get(sid, 0)
                    if err_created > already:
                        users = [m for m in msgs if m.get("type") == "user"]
                        last_user_created = max(
                            ((m.get("time") or {}).get("created", 0) for m in users),
                            default=0)
                        # Hata, en son kullanici mesajindan ONCE olustuysa eski tura
                        # aittir. Kullanici o arada yeni bir mesaj gonderdiyse onu
                        # ele gecirip modelini degistirme.
                        if last_user_created and err_created < last_user_created:
                            with state_lock:
                                state["handled_errors"][sid] = max(already, err_created)
                        # Eski (10 dakikadan onceki) hatalara dokunma, ama isaretle.
                        elif now_ms() - err_created < 10 * 60 * 1000:
                            failure = next((m for m in msgs if is_failure(m)
                                            and (m.get("time") or {}).get("created", 0) == err_created), None)
                            label = explain_error((failure or {}).get("error") or {})[1] if failure else "Hata"
                            title = (s.get("title") or sid[:14])[:40]
                            trigger = (sid, f"{title}: {label}", err_created, s.get("model") or {})
                            break  # baseline'i ilerletme: islenene kadar tekrar denenir
                        else:
                            with state_lock:
                                state["handled_errors"][sid] = max(already, err_created)

                    base["updated"] = updated
                    base["last_created"] = max(base.get("last_created", 0), updated)

                with state_lock:
                    state["watch_last_check"] = stamp()
                    state["watch_error"] = ""
                    save_state()

                if trigger:
                    # Hata aninda son kullanici mesajini yakala: revert sonrasi kaybolmasin.
                    capture_pending_retry(trigger[0], trigger[2])
                    failover(sid=trigger[0], reason=trigger[1], trigger_created=trigger[2],
                             ref_hint=trigger[3])
                    # Failover sonrasi yedek modeli hemen hazirla (cooldown beklemeden).
                    global last_prewarm_at
                    last_prewarm_at = 0
                    maybe_prewarm()
                else:
                    # Limit gelince hizli gecis icin siradaki 1 modeli hazir tut.
                    maybe_prewarm()
        except Exception as e:
            with state_lock:
                state["watch_error"] = str(e)[:120]
        time.sleep(MEDIA_POLL_SECONDS)


# --------------------------------------------------------------------------
# Historical quota errors from local DB (read-only)
# --------------------------------------------------------------------------

def db_quota_errors():
    errors = []
    if not os.path.exists(DB):
        return errors
    try:
        con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
        seen = set()
        for (data,) in con.execute("SELECT data FROM session_message"):
            s = str(data)
            low = s.lower()
            if not any(k in low for k in ["quota", "rate limit", "insufficient", "402", "429", "free usage limit", "usage limit reached", "limit reached"]):
                continue
            msg, status = "", ""
            try:
                err = (json.loads(data).get("error") or {})
                msg, status = str(err.get("message", "")), str(err.get("status", ""))
            except Exception:
                m = re.search(r'"message":"([^"]{5,200})"', s)
                msg = m.group(1) if m else ""
            key = (msg[:80], status)
            if not msg or key in seen:
                continue
            seen.add(key)
            errors.append({"message": msg[:130], "status": status, "reset": extract_reset(None, s)})
        con.close()
    except Exception:
        pass
    return errors


# --------------------------------------------------------------------------
# Web UI (delegated to dashboard_ui.py)
# --------------------------------------------------------------------------

def render(lang="tr"):
    return _render_ui(sys.modules[__name__], lang=lang)


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def _json(self, obj, status=200):
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        global finish_signal
        try:
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length) or b"{}")
        except Exception:
            body = {}
        if self.path == "/api/ping":
            return self._json(register_ping(body.get("id", "")))
        if self.path == "/api/modelorder":
            new_order = body.get("order", [])
            if isinstance(new_order, list):
                ids = []
                for k in new_order:
                    mid = str(k).split("::", 1)[-1] if "::" in str(k) else str(k)
                    if mid and mid not in ids:
                        ids.append(mid)
                with state_lock:
                    state["model_order"] = ids
                    save_state()
            return self._json({"ok": True, "order": state.get("model_order", [])})
        if self.path == "/api/watch":
            with state_lock:
                state["watch_enabled"] = bool(body.get("enabled", not state["watch_enabled"]))
                enabled = state["watch_enabled"]
                save_state()
            return self._json({"ok": True, "enabled": enabled})
        if self.path in ("/api/next", "/api/autotest"):
            threading.Thread(target=failover,
                             kwargs={"sid": None, "reason": "Manuel: sıradaki model", "force": True},
                             daemon=True).start()
            return self._json({"ok": True})
        if self.path == "/api/testone":
            threading.Thread(target=run_one, args=(body.get("key", ""),), daemon=True).start()
            return self._json({"ok": True})
        if self.path == "/api/stop":
            stop_flag.set()
            return self._json({"ok": True})
        self.send_error(404)

    def do_GET(self):
        global finish_signal
        parsed = urllib.parse.urlparse(self.path)
        route = parsed.path
        qs = urllib.parse.parse_qs(parsed.query)
        lang = (qs.get("lang", ["tr"])[0] or "tr").lower()
        if lang not in LANGS:
            lang = "tr"
        if route == "/icon.png":
            data = base64.b64decode(APP_ICON_PNG_B64)
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        if route == "/manifest.webmanifest":
            data = json.dumps({
                "name": "OpenCode Model Dashboard",
                "short_name": "OpenCode",
                "start_url": "/",
                "display": "standalone",
                "background_color": "#faf9f7",
                "theme_color": "#ea580c",
                "icons": [{"src": "/icon.png", "sizes": "256x256", "type": "image/png"}],
            }, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/manifest+json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        if route == "/qr.png":
            data = qr_png(lan_url())
            if not data:
                return self.send_error(404)
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        if route == "/api/modelorder":
            with state_lock:
                return self._json({"ok": True, "order": list(state.get("model_order", []))})
        if route == "/api/status":
            with state_lock:
                d = {
                    "running": state["running"],
                    "done": state["done"],
                    "total": state["total"],
                    "current": state["current"],
                    "note": localize_note(state["note"], lang),
                    "finished": state["finished"],
                    "just_finished": finish_signal,
                    "watch_enabled": state["watch_enabled"],
                    "watch_model": state["watch_model"],
                    "watch_last_check": state["watch_last_check"],
                }
            finish_signal = False
            return self._json(d)
        if route in ("/", "/index.html"):
            try:
                data = render(lang)
            except Exception as e:
                data = f"<h3 style='color:#b91c1c'>Hata: {e}</h3>".encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        self.send_error(404)


class Server(socketserver.ThreadingTCPServer):
    # Windows'ta SO_REUSEADDR ayni portu iki surece acar; eski kod hizmet vermeye devam eder.
    allow_reuse_address = os.name != "nt"
    daemon_threads = True


def recent_tab_open():
    """Son TAB_TTL saniye icinde bir dashboard sekmesi kalp atisi gonderdiyse True."""
    try:
        return (time.time() - float(state.get("tab_ping", 0) or 0)) < TAB_TTL
    except Exception:
        return False


def port_busy():
    s = socket.socket()
    try:
        s.bind((HOST, PORT))
        return False
    except OSError:
        return True
    finally:
        s.close()


def log_crash():
    import traceback
    try:
        path = os.path.join(APP_DIR, "opencode_dashboard.log")
        with open(path, "a", encoding="utf-8") as f:
            f.write("\n--- %s ---\n" % datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            traceback.print_exc(file=f)
    except Exception:
        pass


def main():
    try:
        load_state()
        if port_busy():
            print(f"Dashboard zaten calisiyor: http://localhost:{PORT}")
        else:
            print(f"Dashboard http://localhost:{PORT} adresinde calisiyor...")
            if HOST == "0.0.0.0":
                print(f"LAN erisimi acik (0.0.0.0:{PORT}). Sadece guvenli agda kullanin.")
            # Yakinda acilmis bir dashboard sekmesi varsa yenisini acma (sekme spamini onler).
            if recent_tab_open():
                print("Acik dashboard sekmesi bulundu, yeni sekme acilmadi.")
            else:
                threading.Timer(1.0, lambda: webbrowser.open(f"http://localhost:{PORT}")).start()
            threading.Thread(target=cleanup_temp_sessions, daemon=True).start()
            threading.Thread(target=watcher_loop, daemon=True).start()
            with Server((HOST, PORT), Handler) as httpd:
                try:
                    httpd.serve_forever()
                except KeyboardInterrupt:
                    pass
    except Exception:
        log_crash()
        raise


if __name__ == "__main__":
    main()
