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

I18N = {
    "tr": {
        "title": "OpenCode Model Paneli",
        "h1": "⚡ OpenCode Model Paneli",
        "desc": ("Tüm sohbetleri izler. Hangi sohbette model hata verirse (kota, anahtar, model yok...) "
                 "sıradaki çalışan modeli boş bir oturumda test eder; hem hata alan sohbete hem açık sohbete uygular. "
                 "Modeli elle seçmiş olman fark etmez. Model sırasını sürükle-bırak ile düzenleyebilirsin."),
        "watch_off": "⏸ İzlemeyi kapat",
        "watch_on": "▶ İzlemeyi aç",
        "next_model": "Açık sohbette sıradakini dene",
        "stop": "⏹ Durdur",
        "watch_active_badge": "🟢 İzleme aktif",
        "watch_off_badge": "⏸ İzleme kapalı",
        "open_chat": "Şu an açık sohbet:",
        "last_check": "Son kontrol:",
        "next_test": "sonraki test {n} sn sonra",
        "no_api_before_error": "Hata algılanmadan hiçbir API isteği yapılmaz.",
        "idle_note": "İşlem yok — izleme sürüyor",
        "last_op": "Son işlem:",
        "f_all": "Tümü",
        "f_ok": "✅ Çalışan",
        "f_quota": "🔴 Kota dolu",
        "f_other": "⚠ Diğer hata",
        "f_untested": "⏭ Test edilmeyen",
        "f_free": "Ücretsiz",
        "f_media": "Medya destekleyen",
        "search_placeholder": "Model veya sohbet ara...",
        "kpi_working": "Çalışan model",
        "kpi_quota": "Kota dolu",
        "kpi_chats": "İzlenen sohbet",
        "kpi_last_switch": "Son geçiş",
        "no_switch": "Henüz yok",
        "tab_chats": "Sohbetler",
        "tab_models": "Modeller",
        "tab_history": "Geçmiş",
        "close": "Kapat",
        "theme_light": "Açık tema",
        "theme_dark": "Koyu tema",
        "phone_open": "Telefondan aç",
        "phone_title": "Telefondan aç",
        "phone_hint": "QR kodu telefondan okutun veya adresi tarayıcıya yazın. Tarayıcı menüsünden 'Ana ekrana ekle' ile uygulama gibi açılır.",
        "copy": "Kopyala",
        "copied": "Kopyalandı",
        "timeline_empty": "Geçiş kaydı yok",
        "order_title": "🎯 Model Sıralaması (sürükle-bırak)",
        "order_badge": "Tercih sırası",
        "order_desc": ("Sıralama yalnızca modele göre yapılır; sağlayıcı sıralama ölçütü değildir. "
                       "Sağdaki <b>puan</b> kodlama/vibecoding kalitesidir. 1. sıradaki model ilk tercih edilir; "
                       "hata olursa 2. sıradakine geçilir."),
        "col_model": "Model",
        "col_provider": "Sağlayıcı",
        "col_score": "Puan",
        "col_cost": "Maliyet",
        "col_result": "Test sonucu",
        "col_action": "İşlem",
        "save_order": "💾 Sıralamayı Kaydet",
        "reset_order": "↺ Varsayılan",
        "move_up": "Yukarı taşı",
        "move_down": "Aşağı taşı",
        "no_model": "Model bulunamadı",
        "backup": "+{n} yedek",
        "sessions_title": "👁 İzlenen sohbetler",
        "sessions_badge": "{n} sohbet izleniyor",
        "col_chat": "Sohbet",
        "col_active_model": "Aktif model",
        "col_last_activity": "Son etkinlik",
        "no_chat": "Sohbet bulunamadı",
        "untitled": "(başlıksız)",
        "open_badge": "AÇIK",
        "try_btn": "Test et",
        "testing_btn": "⏳ Test ediliyor…",
        "testing_toast": "{name} test ediliyor… Sonuç birkaç saniye içinde burada görünecek.",
        "free": "Ücretsiz",
        "paid": "Ücretli",
        "untested_badge": "⏭ Test edilmedi",
        "models_n": "{n} model",
        "hist_title": "Otomatik geçiş geçmişi ({n})",
        "quota_hist": "Geçmiş kota hataları (yerel kayıt — {n}):",
        "api_fail": "OpenCode sunucusuna bağlanılamadı. Uygulamanın açık olduğundan emin olun.",
        "footer": ("OpenCode Dashboard • {models} model • {providers} sağlayıcı • {ok} çalışan • "
                   "{quota} kota dolu • {chats} sohbet izleniyor"),
        "telegram": "💬 Telegram kanalı",
        "stale_title": "Dashboard başka bir sekmede açık",
        "stale_desc": ("Bu eski sekme artık kullanılmıyor. Tarayıcı izin verirse otomatik kapanacak; "
                       "kapanmazsa aşağıdaki düğmeyle kapatabilirsin."),
        "stale_close": "Bu sekmeyi kapat",
        "order_saved": "Kaydedildi ✓",
        "order_default": "Varsayılan",
        "score_note": ("Puanlar kodlama/vibecoding odaklı tahmini kalite puanıdır "
                       "(HumanEval, MMLU, GSM8K ve LM Arena eğilimleri)."),
        "note_manual": "Manuel model testi",
        "note_ready": "Hazır model seçiliyor...",
        "note_wrap": "Liste bitti, kota işaretleri sıfırlanıp baştan deneniyor...",
    },
    "en": {
        "title": "OpenCode Model Dashboard",
        "h1": "⚡ OpenCode Model Dashboard",
        "desc": ("Watches every chat. When a model fails in any chat (quota, key, missing model...), it tests the "
                 "next working model in an empty session and applies it to both the failing chat and the open chat. "
                 "It does not matter if you picked the model manually. Drag and drop to reorder models."),
        "watch_off": "⏸ Pause watching",
        "watch_on": "▶ Start watching",
        "next_model": "Try next in open chat",
        "stop": "⏹ Stop",
        "watch_active_badge": "🟢 Watching",
        "watch_off_badge": "⏸ Watching off",
        "open_chat": "Open chat:",
        "last_check": "Last check:",
        "next_test": "next test in {n}s",
        "no_api_before_error": "No API requests are made until an error is detected.",
        "idle_note": "Idle — watching",
        "last_op": "Last run:",
        "f_all": "All",
        "f_ok": "✅ Working",
        "f_quota": "🔴 Quota full",
        "f_other": "⚠ Other error",
        "f_untested": "⏭ Untested",
        "f_free": "Free only",
        "f_media": "Media capable",
        "search_placeholder": "Search models or chats...",
        "kpi_working": "Working models",
        "kpi_quota": "Quota full",
        "kpi_chats": "Watched chats",
        "kpi_last_switch": "Last switch",
        "no_switch": "None yet",
        "tab_chats": "Chats",
        "tab_models": "Models",
        "tab_history": "History",
        "close": "Close",
        "theme_light": "Light theme",
        "theme_dark": "Dark theme",
        "phone_open": "Open on phone",
        "phone_title": "Open on phone",
        "phone_hint": "Scan the QR code with your phone or type the address in its browser. Use 'Add to Home screen' in the browser menu to open it like an app.",
        "copy": "Copy",
        "copied": "Copied",
        "timeline_empty": "No switch recorded",
        "order_title": "🎯 Model Priority (drag & drop)",
        "order_badge": "Preference order",
        "order_desc": ("Ordering is by model only; the provider is not a ranking factor. "
                       "The <b>score</b> on the right is coding/vibecoding quality. The model at #1 is tried first; "
                       "if it fails, the next one is used."),
        "col_model": "Model",
        "col_provider": "Provider",
        "col_score": "Score",
        "col_cost": "Cost",
        "col_result": "Test result",
        "col_action": "Action",
        "save_order": "💾 Save order",
        "reset_order": "↺ Reset",
        "move_up": "Move up",
        "move_down": "Move down",
        "no_model": "No models found",
        "backup": "+{n} backup",
        "sessions_title": "👁 Watched chats",
        "sessions_badge": "{n} chats watched",
        "col_chat": "Chat",
        "col_active_model": "Active model",
        "col_last_activity": "Last activity",
        "no_chat": "No chats found",
        "untitled": "(untitled)",
        "open_badge": "OPEN",
        "try_btn": "Test",
        "testing_btn": "⏳ Testing…",
        "testing_toast": "{name} is being tested… The result will appear here in a few seconds.",
        "free": "Free",
        "paid": "Paid",
        "untested_badge": "⏭ Not tested",
        "models_n": "{n} models",
        "hist_title": "Automatic switch history ({n})",
        "quota_hist": "Past quota errors (local log — {n}):",
        "api_fail": "Cannot reach the OpenCode server. Make sure the app is running.",
        "footer": ("OpenCode Dashboard • {models} models • {providers} providers • {ok} working • "
                   "{quota} quota full • {chats} chats watched"),
        "telegram": "💬 Telegram channel",
        "stale_title": "Dashboard is open in another tab",
        "stale_desc": ("This old tab is no longer used. It will close automatically if the browser allows; "
                       "otherwise use the button below."),
        "stale_close": "Close this tab",
        "order_saved": "Saved ✓",
        "order_default": "Default",
        "score_note": ("Scores are estimated coding/vibecoding quality "
                       "(HumanEval, MMLU, GSM8K and LM Arena trends)."),
        "note_manual": "Manual model test",
        "note_ready": "Selecting a ready model...",
        "note_wrap": "List exhausted, quota marks reset and retrying from the top...",
    },
}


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
            return "quota", "🔴 İstek limiti (rate limit)", msg or "Çok fazla istek gönderildi.", reset
        return "quota", "🔴 Kota doldu", msg or "Bu modelin kotası veya kontörü tükendi.", reset
    if status == 401 or any(k in full for k in ["api key", "unauthorized", "invalid key", "authentication"]):
        return "auth", "🔴 API anahtarı geçersiz", msg or "Kimlik doğrulama başarısız.", reset
    if status == 403 or any(k in full for k in ["forbidden", "access denied", "permission"]):
        return "auth", "🔴 Erişim reddedildi", msg or "Bu modele erişim izni yok.", reset
    if status == 404 or any(k in full for k in ["model not found", "unknown model", "does not exist"]):
        return "model", "🔴 Model bulunamadı", msg or "Model sağlayıcıda bulunamadı.", reset
    if status and status >= 500:
        return "server", "🔴 Sunucu hatası", msg or f"Sağlayıcı HTTP {status} döndürdü.", reset
    if "aborted" in typ or "interrupt" in full:
        return "aborted", "⚪ İşlem durduruldu", msg or "Test kullanıcı tarafından durduruldu.", reset
    if "timeout" in full or "etimedout" in full:
        return "timeout", "🔴 Zaman aşımı", msg or "Model zamanında yanıt vermedi.", reset
    return "other", "🔴 Hata", (msg or "Bilinmeyen bir hata oluştu.")[:250], reset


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
                "label": "🔴 Hata",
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
        return make_result(model, "other", "🔴 Modele geçilemedi", str(e)[:200])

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
        return make_result(model, "other", "🔴 Mesaj gönderilemedi", str(e)[:200])

    deadline = time.time() + POLL_TIMEOUT
    last_assistant = None
    while time.time() < deadline:
        if stop_flag.is_set():
            return make_result(model, "aborted", "⚪ İşlem durduruldu", "Test kullanıcı tarafından durduruldu.")
        try:
            msgs = api("GET", f"/api/session/{sid}/message", timeout=15).get("data") or []
        except Exception as e:
            return make_result(model, "other", "🔴 Yanıt okunamadı", str(e)[:200])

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
                return make_result(model, "aborted", "⚪ İşlem durduruldu", "Yanıt üretimi kesildi.")
            tokens = (last_assistant or {}).get("tokens") or {}
            detail = f"Yanıt verdi — {tokens.get('input', 0)} giriş + {tokens.get('output', 0)} çıkış token"
            cached = (tokens.get("cache") or {}).get("read", 0)
            if cached:
                detail += f", {cached} önbellek"
            return make_result(model, "ok", "✅ Çalışıyor (limit var)", detail)

        time.sleep(1)

    return make_result(model, "timeout", "🔴 Zaman aşımı", f"{POLL_TIMEOUT} saniye içinde yanıt gelmedi.")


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
            fail_label = "⚠️ Kota/Limite takıldı" if is_quota else "🔴 Hata verdi"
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
        return make_result(model, "other", "🔴 Modele geçilemedi", str(e)[:200])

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
        return make_result(model, "other", "🔴 Mesaj gönderilemedi", str(e)[:200])

    deadline = time.time() + 20  # buffer probe kisa
    last_assistant = None
    while time.time() < deadline:
        try:
            msgs = api("GET", f"/api/session/{sid}/message", timeout=15).get("data") or []
        except Exception as e:
            return make_result(model, "other", "🔴 Yanıt okunamadı", str(e)[:200])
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
                return make_result(model, "aborted", "⚪ İşlem durduruldu", "Yanıt üretimi kesildi.")
            if outcome == "succeeded":
                text = str(last_assistant.get("text", "")) if last_assistant else ""
                detail = text.strip()[:120] or "Yanıt alındı"
                return make_result(model, "ok", "🟢 Çalışıyor", detail)
        time.sleep(2)
    return make_result(model, "timeout", "🔴 Zaman aşımı", "20 saniye içinde yanıt gelmedi.")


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
                            label = explain_error((failure or {}).get("error") or {})[1] if failure else "🔴 Hata"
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
# Web UI
# --------------------------------------------------------------------------

CSS = """
<style>
:root{
  --bg:#020617;--card1:#111d33;--card2:#0d1729;--border:#223049;--border2:#1e293b;
  --text:#e2e8f0;--muted:#94a3b8;--panel:#020617;--btn:#0e7490;--btn-hover:#0891b2;
  --ghost:#1e293b;--accent:#22d3ee;--accent2:#67e8f9;--shadow:rgba(2,6,23,.55);--hover:#1e293b55;
}
html[data-theme="light"]{
  --bg:#f1f5f9;--card1:#ffffff;--card2:#f8fafc;--border:#cbd5e1;--border2:#e2e8f0;
  --text:#0f172a;--muted:#475569;--panel:#f8fafc;--btn:#0891b2;--btn-hover:#0e7490;
  --ghost:#e2e8f0;--accent:#0e7490;--accent2:#0369a1;--shadow:rgba(15,23,42,.10);--hover:#e2e8f080;
}
body{font-family:ui-sans-serif,system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;
  background:radial-gradient(900px 520px at 12% -8%,rgba(14,116,144,.20),transparent 62%),
             radial-gradient(800px 480px at 100% -4%,rgba(79,70,229,.16),transparent 60%),var(--bg);
  color:var(--text);margin:0;padding:26px;min-height:100vh;transition:background .25s,color .25s}
.t-text{color:var(--text)}.t-muted{color:var(--muted)}
.t-accent{color:var(--accent)}.t-cyan{color:var(--accent2)}.t-violet{color:#818cf8}
.card{background:linear-gradient(180deg,var(--card1),var(--card2));border:1px solid var(--border);border-radius:18px;padding:18px;margin-bottom:16px;box-shadow:0 12px 34px var(--shadow)}
.card.hero{border-color:#155e75;box-shadow:0 16px 44px rgba(8,145,178,.10)}
html[data-theme="light"] .card.hero{border-color:#0891b2;box-shadow:0 12px 28px rgba(8,145,178,.12)}
.card h1,.card h2{letter-spacing:-.01em}
.card h1{text-shadow:0 0 24px rgba(34,211,238,.18)}
th{text-align:left;color:var(--muted);font-size:11px;text-transform:uppercase;letter-spacing:.05em;padding:8px 12px}
td{padding:9px 12px;border-bottom:1px solid var(--border2);font-size:13px;vertical-align:top}
tr:hover{background:var(--hover)}
.btn{background:var(--btn);color:#fff;border:none;padding:9px 16px;border-radius:999px;font-weight:600;cursor:pointer;font-size:13px;transition:background .15s,transform .12s,box-shadow .15s}
.btn:hover{background:var(--btn-hover);transform:translateY(-1px);box-shadow:0 6px 16px rgba(8,145,178,.25)}
.btn:active{transform:translateY(0)}
.btn.sm{padding:5px 11px;font-size:11px}
.btn.red{background:#9f1239}.btn.red:hover{background:#be123c}
.btn.green{background:#166534}.btn.green:hover{background:#15803d}
.btn.ghost{background:var(--ghost);border:1px solid var(--border);color:var(--text)}.btn.ghost:hover{background:var(--hover)}
.btn.testing{background:#0e7490;border-color:#0e7490;cursor:progress;animation:pulse .9s ease-in-out infinite alternate}
@keyframes pulse{from{opacity:.55}to{opacity:1}}
.badge{padding:3px 9px;border-radius:999px;font-size:11px;font-weight:600;white-space:nowrap;display:inline-block}
.ok{background:#052e16;color:#4ade80;border:1px solid #166534}
.bad{background:#450a0a;color:#fca5a5;border:1px solid #7f1d1d}
.warn{background:#422006;color:#fcd34d;border:1px solid #78350f}
.info{background:#1e293b;color:#cbd5e1;border:1px solid #334155}
.dim{color:var(--muted);font-size:11px}
.panel{background:var(--panel)}
.filter{padding:6px 13px;border-radius:999px;border:1px solid var(--border);background:var(--panel);color:var(--muted);cursor:pointer;font-size:12px}
.filter.on{background:#164e63;color:#67e8f9;border-color:#0e7490}
.search{background:var(--panel);border:1px solid var(--border);color:var(--text);border-radius:999px;padding:8px 14px;font-size:12px;min-width:210px;outline:none}
.search:focus{border-color:#0e7490;box-shadow:0 0 0 3px rgba(14,116,144,.15)}
.smalltable td,.smalltable th{padding:6px 10px}
.drag-item{display:flex;align-items:center;gap:10px;padding:8px 12px;border-bottom:1px solid var(--border2);cursor:grab;transition:background .15s,opacity .15s}
.drag-item:hover{background:var(--hover)}
.drag-item.dragging{opacity:.4;background:var(--ghost)}
.drag-item.drag-over{background:#164e63;border-top:2px solid #22d3ee}
.drag-handle{color:var(--muted);cursor:grab;font-size:16px;user-select:none;touch-action:none;padding:6px 2px}
.reorder-btns{display:flex;flex-direction:column;gap:2px;flex:none}
.reorder-btn{width:30px;height:26px;line-height:1;border:1px solid var(--border);background:var(--ghost);color:var(--muted);border-radius:8px;cursor:pointer;font-size:10px;padding:0}
.reorder-btn:hover:not(:disabled){background:#164e63;color:#67e8f9;border-color:#0e7490}
.reorder-btn:disabled{opacity:.28;cursor:default}
.prio-num{background:var(--ghost);color:var(--accent2);border-radius:999px;padding:2px 8px;font-size:11px;font-weight:700;min-width:28px;text-align:center}
.score-pill{border-radius:999px;padding:3px 9px;font-size:12px;font-weight:700;min-width:52px;text-align:center;font-variant-numeric:tabular-nums}
.score-pill.hi{background:#052e16;color:#4ade80;border:1px solid #166534}
.score-pill.mid{background:#422006;color:#fbbf24;border:1px solid #854d0e}
.score-pill.lo{background:#450a0a;color:#f87171;border:1px solid #991b1b}
.kpi-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:14px 0}
.kpi{background:var(--panel);border:1px solid var(--border);border-radius:14px;padding:12px}
.kpi b{display:block;font-size:22px;line-height:1.2;color:var(--text);font-variant-numeric:tabular-nums}
.kpi span{font-size:11px;color:var(--muted)}
.timeline{list-style:none;padding:0;margin:10px 0 0;border-left:2px solid var(--border);padding-left:14px}
.timeline li{position:relative;margin:8px 0;font-size:12px;color:var(--muted)}
.timeline li:before{content:"";position:absolute;left:-20px;top:4px;width:9px;height:9px;border-radius:50%;background:#22d3ee;box-shadow:0 0 0 3px rgba(34,211,238,.15)}
.mobile-tabs{display:none;gap:6px;margin-bottom:12px}
.mobile-tabs button{flex:1;background:var(--ghost);border:1px solid var(--border);color:var(--muted);border-radius:999px;padding:9px 6px;font-size:12px;cursor:pointer}
.mobile-tabs button.on{background:#164e63;color:#67e8f9;border-color:#0e7490}
.modal{display:none;position:fixed;inset:0;z-index:100;background:rgba(2,6,23,.72);align-items:center;justify-content:center;padding:18px}
.modal-box{background:linear-gradient(180deg,var(--card1),var(--card2));border:1px solid var(--border);border-radius:18px;padding:20px;max-width:360px;width:100%;text-align:center;box-shadow:0 20px 50px rgba(2,6,23,.6)}
.modal-box img{width:200px;height:200px;background:#fff;border-radius:12px;padding:8px}
.modal-box code{display:block;background:var(--panel);border:1px solid var(--border);border-radius:10px;padding:9px;margin:12px 0;font-size:12px;color:var(--text);word-break:break-all}
#toast{position:fixed;right:18px;bottom:18px;z-index:99;max-width:min(380px,calc(100vw - 36px));
  background:linear-gradient(180deg,#0f2942,#0b1729);border:1px solid #155e75;border-radius:14px;
  padding:12px 44px 12px 14px;color:#e2e8f0;font-size:12px;box-shadow:0 18px 40px rgba(2,6,23,.6);
  transform:translateY(20px);opacity:0;pointer-events:none;transition:transform .25s,opacity .25s}
#toast.show{transform:translateY(0);opacity:1;pointer-events:auto}
#toast button{position:absolute;right:8px;top:8px;background:none;border:none;color:#94a3b8;cursor:pointer;font-size:15px}
@media(max-width:640px){
  body{padding:12px}
  .card{padding:14px;border-radius:14px}
  .card h1{font-size:21px}
  .card h2{font-size:15px}
  .btn{min-height:38px;padding:8px 14px}
  .btn.sm{min-height:34px;padding:6px 10px}
  .reorder-btn{width:40px;height:34px;font-size:13px}
  .drag-item{flex-wrap:wrap;gap:7px;padding:10px}
  .drag-item>span:nth-child(3){flex-basis:100%;order:3}
  .filter{padding:8px 12px;min-height:36px}
  .kpi-grid{grid-template-columns:repeat(2,1fr)}
  .search{width:100%;min-width:0;margin-top:8px}
  .mobile-tabs{display:flex}
  .mobile-section{display:none!important}
  .mobile-section.active{display:block!important}
  .smalltable td,.smalltable th{white-space:nowrap}
  #toast{right:12px;bottom:12px}
}
</style>
"""

JS = """
let filter='all';
const TAB_ID=(()=>{try{let v=sessionStorage.getItem('ocd_tab');if(!v){v=(crypto.randomUUID?crypto.randomUUID():String(Date.now())+'-'+Math.random().toString(36).slice(2));sessionStorage.setItem('ocd_tab',v);}return v;}catch(e){return String(Date.now())+'-'+Math.random();}})();
let stale=false;
function setLang(l){
  try{localStorage.setItem('ocd_lang',l);}catch(e){}
  document.documentElement.lang=l;
}
(function applyLang(){
  let saved=null;
  try{saved=localStorage.getItem('ocd_lang');}catch(e){}
  if(location.search.indexOf('lang=')!==-1){
    try{localStorage.setItem('ocd_lang',LANG);}catch(e){}
    document.documentElement.lang=LANG;
  }else if(saved&&saved!==LANG&&(saved==='tr'||saved==='en')){
    location.replace('?lang='+saved);
  }else{
    document.documentElement.lang=LANG;
  }
})();
function setTheme(th){
  try{localStorage.setItem('ocd_theme',th);}catch(e){}
  document.documentElement.setAttribute('data-theme',th);
  document.querySelectorAll('[data-theme-btn]').forEach(b=>b.classList.toggle('on',b.dataset.themeBtn===th));
}
(function applyTheme(){
  let th='dark';
  try{th=localStorage.getItem('ocd_theme')||'dark';}catch(e){}
  if(th!=='light'&&th!=='dark')th='dark';
  setTheme(th);
})();
function showToast(text,sticky){
  const el=document.getElementById('toast');
  if(!el||!text)return;
  el.textContent=text;
  el.classList.add('show');
  clearTimeout(window._toastTimer);
  window._toastTimer=setTimeout(()=>el.classList.remove('show'),sticky?120000:7000);
}
(function restoreToast(){
  let text='';
  try{text=sessionStorage.getItem('ocd_toast')||'';sessionStorage.removeItem('ocd_toast');}catch(e){}
  if(text)setTimeout(()=>showToast(text),400);
})();
function setTab(name){
  document.querySelectorAll('[data-tab-btn]').forEach(b=>b.classList.toggle('on',b.dataset.tabBtn===name));
  document.querySelectorAll('.mobile-section').forEach(s=>s.classList.toggle('active',s.dataset.tab===name));
}
function openPhone(){
  const m=document.getElementById('phoneModal');
  if(m)m.style.display='flex';
}
function closePhone(){
  const m=document.getElementById('phoneModal');
  if(m)m.style.display='none';
}
function copyPhoneUrl(btn){
  const u=document.getElementById('phoneUrl')?.textContent||'';
  const done=()=>{const old=btn.textContent;btn.textContent=T.copied;setTimeout(()=>btn.textContent=old,1500);};
  if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(u).then(done).catch(()=>done());
  else done();
}
function markStale(){
  if(stale)return; stale=true;
  try{window.open('','_self');window.close();}catch(e){}
  setTimeout(()=>{
    document.body.innerHTML='<div style="font-family:Segoe UI,sans-serif;background:#020617;color:#e2e8f0;height:100vh;margin:0;display:flex;align-items:center;justify-content:center;text-align:center"><div style="padding:24px"><div style="font-size:42px">🗂️</div><h2 style="margin:12px 0 6px">'+T.stale_title+'</h2><p style="color:#94a3b8;max-width:430px;margin:0 auto 18px">'+T.stale_desc+'</p><button onclick="window.close()" style="background:#0e7490;color:#fff;border:none;padding:10px 20px;border-radius:999px;font-weight:600;cursor:pointer">'+T.stale_close+'</button></div></div>';
  },300);
}
function ping(){
  fetch('/api/ping',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id:TAB_ID})})
    .then(r=>r.json()).then(d=>{
      if(!d.active){markStale();return;}
      setTimeout(ping,4000);
    }).catch(()=>setTimeout(ping,6000));
}
function poll(){
  if(stale)return;
  fetch('/api/status?lang='+LANG).then(r=>r.json()).then(d=>{
    const t=document.getElementById('tstate');
    if(d.running){
      const s=document.createElement('span');s.style.color='#67e8f9';
      s.textContent=(d.note||'')+' — '+d.done+'/'+d.total+' — '+(d.current||'');
      t.innerHTML='';t.appendChild(s);
      document.getElementById('bar').style.width=(d.total?(d.done/d.total*100):0)+'%';
    }else{
      t.textContent=d.note||(d.finished?(T.last_op+' '+d.finished):'');
      document.getElementById('bar').style.width='0%';
      if(d.just_finished){
        try{sessionStorage.setItem('ocd_toast',d.note||'');}catch(e){}
        location.reload();
      }
    }
    setTimeout(poll,1500);
  }).catch(()=>setTimeout(poll,4000));
}
let extras={free:false,media:false};
function applyFilters(){
  const q=(document.getElementById('searchInput')?.value||'').trim().toLocaleLowerCase();
  document.querySelectorAll('tr[data-model-row]').forEach(r=>{
    const kindOK=(filter==='all'||r.dataset.kind===filter);
    const extraOK=(!extras.free||r.dataset.free==='1')&&(!extras.media||r.dataset.media==='1');
    const queryOK=!q||(r.dataset.search||'').includes(q);
    r.style.display=(kindOK&&extraOK&&queryOK)?'':'none';
  });
  document.querySelectorAll('tr[data-chat-row]').forEach(r=>{
    r.style.display=(!q||(r.dataset.search||'').includes(q))?'':'none';
  });
  document.querySelectorAll('[data-provider-card]').forEach(card=>{
    const rows=[...card.querySelectorAll('tr[data-model-row]')];
    card.style.display=rows.some(r=>r.style.display!=='none')?'':'none';
  });
}
function setFilter(f){
  filter=f;
  document.querySelectorAll('.filter[data-f]').forEach(b=>b.classList.toggle('on',b.dataset.f===f));
  applyFilters();
}
function toggleExtra(btn,name){
  extras[name]=!extras[name];
  btn.classList.toggle('on',extras[name]);
  applyFilters();
}
function initFilters(){
  if(document._ocdFilters)return;
  document._ocdFilters=true;
  const s=document.getElementById('searchInput');
  if(s)s.addEventListener('input',applyFilters);
  applyFilters();
}
function closeToast(){
  const el=document.getElementById('toast');
  if(el)el.classList.remove('show');
}
function post(url,body,cb){
  fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:body?JSON.stringify(body):'{}'})
  .then(r=>r.json()).then(()=>{if(cb)cb();});
}
function toggleWatch(){post('/api/watch',{},()=>location.reload());}
function nextModel(){post('/api/next',{},()=>poll());}
function testOne(btn){
  const key=btn.dataset.key,name=btn.dataset.name||key;
  btn.disabled=true;
  btn.classList.add('testing');
  btn.textContent=T.testing_btn||'⏳';
  showToast((T.testing_toast||'{name}').replace('{name}',name),true);
  post('/api/testone',{key:key},()=>setTimeout(poll,600));
}
function stopTest(){post('/api/stop',{},()=>poll());}
ping();
setTimeout(poll,400);

// ---- Drag-and-drop model siralama ----
let dragSrc=null;
function initDrag(){
  const list=document.getElementById('orderList');
  if(!list)return;
  list.querySelectorAll('.drag-item').forEach(item=>{
    item.addEventListener('dragstart',e=>{dragSrc=item;item.classList.add('dragging');e.dataTransfer.effectAllowed='move';});
    item.addEventListener('dragend',()=>{item.classList.remove('dragging');list.querySelectorAll('.drag-item').forEach(x=>x.classList.remove('drag-over'));});
    item.addEventListener('dragover',e=>{e.preventDefault();e.dataTransfer.dropEffect='move';if(item!==dragSrc)item.classList.add('drag-over');});
    item.addEventListener('dragleave',()=>item.classList.remove('drag-over'));
    item.addEventListener('drop',e=>{e.preventDefault();item.classList.remove('drag-over');if(!dragSrc||dragSrc===item)return;
      const items=[...list.querySelectorAll('.drag-item')];
      const srcIdx=items.indexOf(dragSrc), dstIdx=items.indexOf(item);
      if(srcIdx<dstIdx){list.insertBefore(dragSrc,item.nextSibling);}else{list.insertBefore(dragSrc,item);}
      renumber();
    });
  });
}
// Dokunmatik surukleme: sadece tutamac kullanilir; sayfa kaydirma bozulmaz.
// Fare kullaniclari icin HTML5 drag DROP asagida kalir.
let touchSrc=null;
function initTouchDrag(){
  const list=document.getElementById('orderList');
  if(!list||document._ocdTouchDrag)return;
  document._ocdTouchDrag=true;
  list.querySelectorAll('.drag-handle').forEach(h=>{
    h.addEventListener('pointerdown',e=>{
      if(e.pointerType==='mouse')return;
      touchSrc=h.closest('.drag-item');
      if(!touchSrc)return;
      touchSrc.classList.add('dragging');
      e.preventDefault();
    });
  });
  document.addEventListener('pointermove',e=>{
    if(!touchSrc)return;
    e.preventDefault();
    const under=document.elementFromPoint(e.clientX,e.clientY);
    const item=under&&under.closest('.drag-item');
    if(item&&item!==touchSrc){
      const r=item.getBoundingClientRect();
      if(e.clientY<r.top+r.height/2)list.insertBefore(touchSrc,item);
      else list.insertBefore(touchSrc,item.nextSibling);
    }
  });
  const end=()=>{
    if(!touchSrc)return;
    touchSrc.classList.remove('dragging');
    touchSrc=null;
    renumber();
  };
  document.addEventListener('pointerup',end);
  document.addEventListener('pointercancel',end);
}
function moveItem(btn,dir){
  const list=document.getElementById('orderList');
  if(!list)return;
  const item=btn.closest('.drag-item');
  if(!item)return;
  const items=[...list.querySelectorAll('.drag-item')];
  const i=items.indexOf(item), j=i+dir;
  if(i<0||j<0||j>=items.length)return;
  if(dir<0)list.insertBefore(item,items[j]);
  else list.insertBefore(item,items[j].nextSibling);
  renumber();
}
function renumber(){
  const list=document.getElementById('orderList');
  if(!list)return;
  const items=[...list.querySelectorAll('.drag-item')];
  items.forEach((it,i)=>{
    const n=it.querySelector('.prio-num');
    if(n)n.textContent=i+1;
    const up=it.querySelector('[data-move="-1"]'), down=it.querySelector('[data-move="1"]');
    if(up)up.disabled=i===0;
    if(down)down.disabled=i===items.length-1;
  });
}
function getOrder(){
  const list=document.getElementById('orderList');
  if(!list)return[];
  return [...list.querySelectorAll('.drag-item')].map(x=>x.dataset.key);
}
function saveOrder(){
  const st=document.getElementById('orderStatus');
  post('/api/modelorder',{order:getOrder()},()=>{if(st)st.textContent=T.order_saved;setTimeout(()=>{if(st)st.textContent='';},2000);});
}
function resetOrder(){
  const st=document.getElementById('orderStatus');
  post('/api/modelorder',{order:[]},()=>{if(st)st.textContent=T.order_default;setTimeout(()=>location.reload(),800);});
}
document.addEventListener('DOMContentLoaded',()=>{initDrag();initTouchDrag();initFilters();setTab('models');});
setTimeout(()=>{initDrag();initTouchDrag();initFilters();},300);
"""


def render(lang="tr"):
    lang = lang if lang in LANGS else "tr"
    try:
        models = get_models()
        sessions, recent = fetch_sessions()
        api_ok = True
    except Exception:
        models, sessions, recent = [], [], []
        api_ok = False

    with state_lock:
        results = dict(state["results"])
        running = state["running"]
        done = state["done"]
        total = state["total"]
        note = state["note"]
        winner = state["winner"]
        watching = state["watch_enabled"]
        wmodel = state["watch_model"]
        wcheck = state["watch_last_check"]
        werror = state["watch_error"]
        failovers = list(state["failovers"])[-6:]
        primary_sid = state["primary_sid"]

    names = {mkey(m): m.get("name", m.get("id")) for m in models}
    primary = next((s for s in sessions if s.get("id") == primary_sid), None)
    if not primary:
        primary = primary_from_sessions(sessions)
    active_name = names.get(wmodel, wmodel or "—")
    counts = {"ok": 0, "quota": 0, "other": 0, "untested": 0}
    grouped = {}
    for m in models:
        grouped.setdefault(m.get("providerID", "diğer"), []).append(m)

    cards = ""

    # Model siralama karti (drag-and-drop) — sirali liste sadece modele gore
    ordered = ordered_models(models)
    alt_counts = {}
    for m in models:
        mid = m.get("id", "")
        alt_counts[mid] = alt_counts.get(mid, 0) + 1
    order_items = ""
    unique_models = dedupe_models(ordered)
    last_idx = len(unique_models) - 1
    for i, m in enumerate(unique_models):
        mid = m.get("id", "")
        score = score_for(m)
        pname = provider_label(m.get("providerID", ""))
        alt = alt_counts.get(mid, 1) - 1
        alt_badge = (f'<span class="dim" style="font-size:10px">{tr(lang, "backup", n=alt)}</span>'
                     if alt > 0 else "")
        score_cls = "hi" if score >= 85 else ("mid" if score >= 70 else "lo")
        order_items += f"""
        <div class="drag-item" draggable="true" data-key="{esc(mid)}" data-idx="{i}">
          <span class="drag-handle">☰</span>
          <span class="prio-num">{i + 1}</span>
          <span style="flex:1;min-width:0">
            <span class="t-text">{esc(m.get('name', mid))}</span>
            <span class="dim" style="font-family:monospace;font-size:11px;margin-left:6px">{esc(mid)}</span>
          </span>
          <span class="badge info" style="font-size:9px">{esc(pname)}</span>
          {alt_badge}
          <span class="score-pill {score_cls}" title="{esc(tr(lang, 'score_note'))}">{score}<span style="font-size:9px;opacity:.7">/100</span></span>
          <span class="reorder-btns">
            <button class="reorder-btn" data-move="-1" title="{esc(tr(lang, 'move_up'))}" onclick="moveItem(this,-1)" {'disabled' if i == 0 else ''}>▲</button>
            <button class="reorder-btn" data-move="1" title="{esc(tr(lang, 'move_down'))}" onclick="moveItem(this,1)" {'disabled' if i == last_idx else ''}>▼</button>
          </span>
        </div>"""
    if not order_items:
        order_items = f'<div class="dim" style="padding:12px">{tr(lang, "no_model")}</div>'
    order_card = f"""
    <div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid var(--border2);padding-bottom:10px;margin-bottom:8px">
        <h2 class="t-accent" style="font-size:17px;margin:0">{tr(lang, "order_title")}</h2>
        <span class="badge info">{tr(lang, "order_badge")}</span>
      </div>
      <div class="dim" style="margin-bottom:10px">{tr(lang, "order_desc")}</div>
      <div class="t-muted" style="display:flex;align-items:center;gap:10px;padding:0 12px 6px;font-size:10px;text-transform:uppercase;letter-spacing:.05em">
        <span style="flex:1">{tr(lang, "col_model")}</span><span>{tr(lang, "col_provider")}</span><span style="min-width:52px;text-align:right">{tr(lang, "col_score")}</span>
      </div>
      <div id="orderList" class="panel" style="border-radius:12px;overflow:hidden">{order_items}</div>
      <div style="margin-top:10px;display:flex;gap:8px">
        <button class="btn sm" onclick="saveOrder()">{tr(lang, "save_order")}</button>
        <button class="btn sm ghost" onclick="resetOrder()">{tr(lang, "reset_order")}</button>
        <span id="orderStatus" class="dim" style="align-self:center"></span>
      </div>
    </div>"""
    for pid, mlist in grouped.items():
        rows = ""
        for m in mlist:
            key = mkey(m)
            r = results.get(key)
            if not r:
                cell = f'<span class="badge info">{tr(lang, "untested_badge")}</span>'
                kind = "untested"
            else:
                kind = r.get("kind", "other")
                cls = "ok" if kind == "ok" else ("warn" if kind == "quota" else "bad")
                cell = f'<span class="badge {cls}">{esc(r["label"])}</span>'
                if r.get("detail"):
                    cell += f'<div class="dim" style="margin-top:4px;max-width:330px">{esc(r["detail"])}</div>'
                if r.get("reset"):
                    cell += f'<div style="color:#fcd34d;font-size:11px;margin-top:3px">🕐 {esc(r["reset"])}</div>'
                if r.get("tested"):
                    cell += f'<div class="dim" style="margin-top:3px">{esc(r["tested"])}</div>'
            counts[kind] = counts.get(kind, 0) + 1
            free_bool = not m.get("cost") or all(
                (c.get("input", 0) == 0 and c.get("output", 0) == 0) for c in m.get("cost", []))
            free = tr(lang, "free") if free_bool else tr(lang, "paid")
            media_bool = supports_media(m)
            blob = esc(f"{m.get('name', '')} {m.get('id', '')}".lower())
            star = ' <span style="color:#4ade80">★</span>' if key == winner else ""
            rows += f"""
            <tr data-kind="{kind}" data-model-row="1" data-free="{1 if free_bool else 0}" data-media="{1 if media_bool else 0}" data-search="{blob}">
              <td class="t-text">{esc(m.get('name'))}{star}<div class="dim" style="font-family:monospace">{esc(m.get('id'))}</div></td>
              <td><span class="badge info">{free}</span></td>
              <td><span class="score-pill {'hi' if score_for(m) >= 85 else ('mid' if score_for(m) >= 70 else 'lo')}">{score_for(m)}</span></td>
              <td>{cell}</td>
              <td><button class="btn sm ghost" data-key="{esc(key)}" data-name="{esc(m.get('name') or m.get('id') or key)}" onclick="testOne(this)">{tr(lang, "try_btn")}</button></td>
            </tr>"""
        cards += f"""
        <div class="card" data-provider-card="1">
          <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid var(--border2);padding-bottom:10px;margin-bottom:4px">
            <h2 class="t-violet" style="font-size:17px;margin:0">🏢 {esc(provider_label(pid))}</h2>
            <span class="badge info">{tr(lang, "models_n", n=len(mlist))}</span>
          </div>
          <div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse">
            <thead><tr><th>{tr(lang, "col_model")}</th><th>{tr(lang, "col_cost")}</th><th>{tr(lang, "col_score")}</th><th>{tr(lang, "col_result")}</th><th>{tr(lang, "col_action")}</th></tr></thead>
            <tbody>{rows}</tbody>
          </table></div>
        </div>"""

    # watched sessions
    sess_rows = ""
    for s in sorted(recent, key=lambda x: (x.get("time") or {}).get("viewed")
                    or (x.get("time") or {}).get("updated") or 0, reverse=True)[:8]:
        m = s.get("model") or {}
        mk = refkey(m)
        mname = names.get(mk, m.get("id", "—"))
        is_primary = primary and s.get("id") == primary.get("id")
        mark = f' <span class="badge ok" style="font-size:9px">{tr(lang, "open_badge")}</span>' if is_primary else ""
        raw_title = (s.get('title') or tr(lang, 'untitled'))[:46]
        title = esc(raw_title)
        blob = esc(f"{raw_title} {mname}".lower())
        sess_rows += f"""<tr data-chat-row="1" data-search="{blob}">
          <td class="t-text">{title}{mark}</td>
          <td class="t-cyan" style="font-family:monospace;font-size:11px">{esc(mname)}</td>
          <td class="dim">{fmt_ms((s.get('time') or {}).get('updated'))}</td>
        </tr>"""

    sess_card = f"""
    <div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid var(--border2);padding-bottom:10px;margin-bottom:6px">
        <h2 class="t-accent" style="font-size:17px;margin:0">{tr(lang, "sessions_title")}</h2>
        <span class="badge ok">{tr(lang, "sessions_badge", n=len(recent))}</span>
      </div>
      <table class="smalltable" style="width:100%;border-collapse:collapse">
        <thead><tr><th>{tr(lang, "col_chat")}</th><th>{tr(lang, "col_active_model")}</th><th>{tr(lang, "col_last_activity")}</th></tr></thead>
        <tbody>{sess_rows or f'<tr><td class="dim" colspan=3>{tr(lang, "no_chat")}</td></tr>'}</tbody>
      </table>
    </div>"""

    hist = ""
    if failovers:
        items = "".join(
            f'<li><b class="t-cyan">{esc(f["time"])}</b> — '
            f'<b class="t-text">{esc(f.get("session", ""))}</b>: {esc(names.get(f.get("from"), f.get("from")))} → '
            f'<b style="color:#4ade80">{esc(names.get(f.get("to"), f.get("to")))}</b> '
            f'<span class="dim">({esc(str(f.get("reason", ""))[:70])})</span></li>' for f in reversed(failovers))
        hist = (f'<details class="card"><summary class="t-cyan" style="cursor:pointer;font-size:13px">'
                f'{tr(lang, "hist_title", n=len(failovers))}</summary>'
                f'<ul class="timeline">{items}</ul></details>')

    qerr = db_quota_errors()
    qhtml = ""
    if qerr:
        items = "".join(
            f'<li style="margin-bottom:4px">HTTP {int(e["status"])} — {esc(e["message"])} {("🕐 " + esc(e["reset"])) if e["reset"] else ""}</li>'
            for e in qerr[:8])
        qhtml = f"""<details class="card"><summary style="cursor:pointer;color:#fca5a5;font-size:13px">
        {tr(lang, "quota_hist", n=len(qerr))}</summary>
        <ul class="t-muted" style="font-size:12px;margin-top:10px">{items}</ul></details>"""

    if not api_ok:
        cards = f'<div class="card" style="color:#fca5a5">{tr(lang, "api_fail")}</div>'

    watch_badge = (f'<span class="badge ok">{tr(lang, "watch_active_badge")}</span>' if watching
                   else f'<span class="badge info">{tr(lang, "watch_off_badge")}</span>')
    watch_btn = tr(lang, "watch_off") if watching else tr(lang, "watch_on")

    note_text = localize_note(note, lang) or tr(lang, "idle_note")
    last_switch = esc((failovers[-1].get("time") if failovers else "") or tr(lang, "no_switch"))
    qr_ok = qr_png(lan_url()) is not None
    phone_btn = (f'<button class="btn ghost" onclick="openPhone()">📲 {tr(lang, "phone_open")}</button>'
                 if qr_ok else "")
    lang_btn = "green" if lang == "tr" else "ghost"
    lang_btn_en = "green" if lang == "en" else "ghost"
    js_strings = {k: tr(lang, k) for k in ("stale_title", "stale_desc", "stale_close",
                                           "last_op", "order_saved", "order_default", "close", "copied",
                                           "testing_btn", "testing_toast")}

    html = f"""<!DOCTYPE html><html lang="{lang}"><head><meta charset="UTF-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <meta name="theme-color" content="#0e7490">
    <link rel="manifest" href="/manifest.webmanifest">
    <title>{tr(lang, "title")}</title>{CSS}</head>
    <body>
    <div style="max-width:1150px;margin:0 auto">
      <div style="display:flex;justify-content:flex-end;gap:8px;margin-bottom:12px">
        <a class="btn sm {lang_btn}" href="?lang=tr" onclick="setLang('tr')">🇹🇷 Türkçe</a>
        <a class="btn sm {lang_btn_en}" href="?lang=en" onclick="setLang('en')">🇬🇧 English</a>
        <button class="btn sm ghost" data-theme-btn="dark" title="{esc(tr(lang, 'theme_dark'))}" onclick="setTheme('dark')">🌙</button>
        <button class="btn sm ghost" data-theme-btn="light" title="{esc(tr(lang, 'theme_light'))}" onclick="setTheme('light')">☀️</button>
      </div>
      <div class="card hero">
        <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:16px;flex-wrap:wrap">
          <div>
            <h1 class="t-accent" style="font-size:26px;margin:0">{tr(lang, "h1")}</h1>
            <div class="dim" style="margin-top:6px">{tr(lang, "desc")}</div>
          </div>
          <div style="display:flex;gap:8px">
            <button class="btn {'ghost' if watching else 'green'}" onclick="toggleWatch()">{watch_btn}</button>
            <button class="btn" onclick="nextModel()">{tr(lang, "next_model")}</button>
            <button class="btn red" onclick="stopTest()">{tr(lang, "stop")}</button>
            {phone_btn}
          </div>
        </div>
        <div style="margin-top:14px;padding-top:14px;border-top:1px solid var(--border2);display:flex;justify-content:space-between;gap:20px;flex-wrap:wrap">
          <div>
            <div style="font-size:14px">{watch_badge} <span class="dim" style="margin-left:8px">{tr(lang, "open_chat")}</span> <b class="t-text">{esc(active_name)}</b></div>
            <div class="dim" style="margin-top:5px">{tr(lang, "last_check")} {esc(wcheck or '—')} {('• ' + esc(werror)) if werror else ''}</div>
            <div class="dim" style="margin-top:3px">{tr(lang, "no_api_before_error")}</div>
          </div>
          <div style="min-width:300px">
            <p id="tstate" class="t-muted" style="font-size:12px;margin:0">{esc(note_text)}</p>
            <div style="background:var(--ghost);height:5px;border-radius:99px;margin-top:8px;overflow:hidden">
              <div id="bar" style="background:#22d3ee;height:100%;width:0%;transition:width .4s"></div>
            </div>
          </div>
        </div>
        <div style="display:flex;gap:8px;margin-top:14px;flex-wrap:wrap">
          <button class="filter on" data-f="all" onclick="setFilter('all')">{tr(lang, "f_all")} ({len(models)})</button>
          <button class="filter" data-f="ok" onclick="setFilter('ok')">{tr(lang, "f_ok")} ({counts.get('ok',0)})</button>
          <button class="filter" data-f="quota" onclick="setFilter('quota')">{tr(lang, "f_quota")} ({counts.get('quota',0)})</button>
          <button class="filter" data-f="other" onclick="setFilter('other')">{tr(lang, "f_other")} ({counts.get('other',0)})</button>
          <button class="filter" data-f="untested" onclick="setFilter('untested')">{tr(lang, "f_untested")} ({counts.get('untested',0)})</button>
          <button class="filter" data-extra="free" onclick="toggleExtra(this,'free')">{tr(lang, "f_free")}</button>
          <button class="filter" data-extra="media" onclick="toggleExtra(this,'media')">{tr(lang, "f_media")}</button>
          <input id="searchInput" class="search" type="search" placeholder="{esc(tr(lang, 'search_placeholder'))}" aria-label="{esc(tr(lang, 'search_placeholder'))}">
        </div>
      </div>
      <div class="kpi-grid">
        <div class="kpi"><b>{counts.get('ok',0)}/{len(models)}</b><span>🟢 {tr(lang, "kpi_working")}</span></div>
        <div class="kpi"><b>{counts.get('quota',0)}</b><span>🔴 {tr(lang, "kpi_quota")}</span></div>
        <div class="kpi"><b>{len(recent)}</b><span>👁 {tr(lang, "kpi_chats")}</span></div>
        <div class="kpi"><b style="font-size:14px">{last_switch}</b><span>⚡ {tr(lang, "kpi_last_switch")}</span></div>
      </div>
      <div class="mobile-tabs">
        <button data-tab-btn="chats" onclick="setTab('chats')">{tr(lang, "tab_chats")}</button>
        <button data-tab-btn="models" class="on" onclick="setTab('models')">{tr(lang, "tab_models")}</button>
        <button data-tab-btn="history" onclick="setTab('history')">{tr(lang, "tab_history")}</button>
      </div>
      <div class="mobile-section" data-tab="chats">{sess_card}</div>
      <div class="mobile-section active" data-tab="models">{order_card}{cards}{qhtml}</div>
      <div class="mobile-section" data-tab="history">{hist}</div>
      <div class="t-muted" style="text-align:center;font-size:11px;margin-top:28px;border-top:1px solid var(--border2);padding-top:14px">
        {tr(lang, "footer", models=len(models), providers=len(grouped), ok=counts.get('ok',0), quota=counts.get('quota',0), chats=len(recent))}
      </div>
      <div style="text-align:center;margin:14px 0 6px">
        <a class="btn ghost" href="{TELEGRAM_URL}" target="_blank" rel="noopener">{tr(lang, "telegram")}</a>
      </div>
    </div>
    <div id="phoneModal" class="modal" onclick="if(event.target===this)closePhone()">
      <div class="modal-box">
        <h2 class="t-accent" style="font-size:18px;margin:0 0 8px">{tr(lang, "phone_title")}</h2>
        <div class="dim" style="margin-bottom:12px">{tr(lang, "phone_hint")}</div>
        <img src="/qr.png" alt="QR">
        <code id="phoneUrl">{esc(lan_url())}</code>
        <div style="display:flex;gap:8px;justify-content:center">
          <button class="btn sm" onclick="copyPhoneUrl(this)">{tr(lang, "copy")}</button>
          <button class="btn sm ghost" onclick="closePhone()">{tr(lang, "close")}</button>
        </div>
      </div>
    </div>
    <div id="toast"><button onclick="closeToast()" aria-label="{esc(tr(lang, 'close'))}">✕</button></div>
    <script>const LANG={json.dumps(lang)};const T={json.dumps(js_strings, ensure_ascii=False)};</script>
    <script>{JS}</script>
    </body></html>"""
    return html.encode("utf-8")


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
                "background_color": "#020617",
                "theme_color": "#0e7490",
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
                data = f"<h3 style='color:#fca5a5'>Hata: {e}</h3>".encode("utf-8")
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
