"""OpenCode Failover Dashboard Web UI (White & Orange, antislop-ui)."""
import json
import re

I18N = {
    "tr": {
        "title": "OpenCode Model Paneli",
        "brand": "OpenCode",
        "brand_sub": "Model Failover",
        "h1": "Model Failover Kontrolü",
        "desc": ("Tüm sohbetleri izler. Bir model hata verdiğinde (kota, anahtar veya erişim) "
                 "sıradaki çalışan modeli boş bir oturumda doğrular; hem hata alan sohbete hem açık sohbete uygular."),
        "watch_off": "İzlemeyi duraklat",
        "watch_on": "İzlemeyi başlat",
        "next_model": "Sıradaki modeli dene",
        "stop": "Durdur",
        "watch_active_badge": "İzleme aktif",
        "watch_off_badge": "İzleme duraklatıldı",
        "open_chat": "Açık sohbet modeli",
        "last_check": "Son kontrol",
        "next_test": "sonraki test {n} sn sonra",
        "no_api_before_error": "Hata algılanmadan API isteği gönderilmez.",
        "idle_note": "İşlem yok — izleme sürüyor",
        "last_op": "Son işlem:",
        "f_all": "Tümü",
        "f_ok": "Çalışan",
        "f_quota": "Kota dolu",
        "f_other": "Diğer hata",
        "f_untested": "Test edilmedi",
        "f_free": "Ücretsiz",
        "f_media": "Medya destekli",
        "search_placeholder": "Model veya sohbet ara...",
        "filter_empty": "Seçili filtrelere uyan model bulunamadı.",
        "filter_reset": "Filtreleri sıfırla",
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
        "phone_hint": "QR kodu telefonunuzla okutun veya adresi tarayıcıya yazın. Tarayıcı menüsünden 'Ana ekrana ekle' ile uygulama gibi açabilirsiniz.",
        "copy": "Adresi kopyala",
        "copied": "Kopyalandı",
        "timeline_empty": "Henüz otomatik geçiş kaydı yok. Bir model hata verdiğinde geçiş geçmişi burada listelenir.",
        "order_title": "Tercih Sırası",
        "order_badge": "Sürükle-bırak",
        "order_desc": ("Sıralama yalnızca modele göre yapılır. Hata durumunda 1. sıradan başlayarak ilk çalışan modele geçilir."),
        "col_model": "Model",
        "col_provider": "Sağlayıcı",
        "col_score": "Puan",
        "col_cost": "Maliyet",
        "col_result": "Durum",
        "col_action": "İşlem",
        "save_order": "Sıralamayı kaydet",
        "reset_order": "Varsayılana dön",
        "move_up": "Yukarı taşı",
        "move_down": "Aşağı taşı",
        "no_model": "Listelenecek model bulunamadı. OpenCode uygulamasının çalıştığından emin olun.",
        "backup": "+{n} yedek",
        "sessions_title": "İzlenen Sohbetler",
        "sessions_badge": "{n} sohbet",
        "col_chat": "Sohbet",
        "col_active_model": "Aktif model",
        "col_last_activity": "Son etkinlik",
        "no_chat": "Aktif sohbet bulunamadı. OpenCode içinde bir sohbet açıldığında burada görünür.",
        "untitled": "(başlıksız)",
        "open_badge": "AÇIK",
        "try_btn": "Test et",
        "testing_btn": "Test ediliyor...",
        "testing_toast": "{name} test ediliyor. Sonuç birkaç saniye içinde güncellenecek.",
        "free": "Ücretsiz",
        "paid": "Ücretli",
        "untested_badge": "Test edilmedi",
        "models_n": "{n} model",
        "hist_title": "Otomatik geçiş geçmişi ({n})",
        "quota_hist": "Geçmiş kota hataları (yerel kayıt — {n})",
        "api_fail": "OpenCode sunucusuna bağlanılamadı. Masaüstü uygulamasının açık olduğundan emin olup sayfayı yenileyin.",
        "api_retry": "Tekrar dene",
        "footer": ("OpenCode Dashboard · {models} model · {providers} sağlayıcı · {ok} çalışan · "
                   "{quota} kota dolu · {chats} sohbet"),
        "telegram": "Telegram kanalı",
        "stale_title": "Panel başka bir sekmede açık",
        "stale_desc": ("Bu eski sekme devre dışı bırakıldı. Tarayıcı izin verirse otomatik kapanır; "
                       "kapanmazsa aşağıdaki düğmeyle kapatabilirsiniz."),
        "stale_close": "Sekmeyi kapat",
        "order_saved": "Sıralama kaydedildi",
        "order_default": "Varsayılan sıralama yüklendi",
        "score_note": ("Puanlar kodlama/vibecoding odaklı tahmini kalite puanıdır "
                       "(HumanEval, MMLU, GSM8K ve LM Arena eğilimleri)."),
        "note_manual": "Manuel model testi",
        "note_ready": "Hazır model seçiliyor...",
        "note_wrap": "Liste bitti, kota işaretleri sıfırlanıp baştan deneniyor...",
        "active_winner": "Seçili",
    },
    "en": {
        "title": "OpenCode Model Dashboard",
        "brand": "OpenCode",
        "brand_sub": "Model Failover",
        "h1": "Model Failover Control",
        "desc": ("Watches every active chat. When a model fails (quota, key, or unavailable), it verifies the "
                 "next working model in an empty session and applies it to both the failing and open chat."),
        "watch_off": "Pause watching",
        "watch_on": "Start watching",
        "next_model": "Try next model",
        "stop": "Stop",
        "watch_active_badge": "Watching active",
        "watch_off_badge": "Watching paused",
        "open_chat": "Open chat model",
        "last_check": "Last check",
        "next_test": "next test in {n}s",
        "no_api_before_error": "No API requests are sent until an error is detected.",
        "idle_note": "Idle — watching",
        "last_op": "Last run:",
        "f_all": "All",
        "f_ok": "Working",
        "f_quota": "Quota full",
        "f_other": "Other error",
        "f_untested": "Untested",
        "f_free": "Free only",
        "f_media": "Media capable",
        "search_placeholder": "Search models or chats...",
        "filter_empty": "No models match the active filters.",
        "filter_reset": "Reset filters",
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
        "phone_hint": "Scan the QR code with your phone or enter the address in your browser. Use 'Add to Home screen' to open it like an app.",
        "copy": "Copy address",
        "copied": "Copied",
        "timeline_empty": "No automatic switches recorded yet. Failover events will appear here when triggered.",
        "order_title": "Priority Order",
        "order_badge": "Drag & drop",
        "order_desc": ("Ordered by model only. On error, failover tries models sequentially starting from #1."),
        "col_model": "Model",
        "col_provider": "Provider",
        "col_score": "Score",
        "col_cost": "Cost",
        "col_result": "Status",
        "col_action": "Action",
        "save_order": "Save order",
        "reset_order": "Reset default",
        "move_up": "Move up",
        "move_down": "Move down",
        "no_model": "No models available. Check that the OpenCode desktop app is running.",
        "backup": "+{n} backup",
        "sessions_title": "Watched Chats",
        "sessions_badge": "{n} chats",
        "col_chat": "Chat",
        "col_active_model": "Active model",
        "col_last_activity": "Last activity",
        "no_chat": "No active chats found. Open a chat in OpenCode to monitor it here.",
        "untitled": "(untitled)",
        "open_badge": "OPEN",
        "try_btn": "Test",
        "testing_btn": "Testing...",
        "testing_toast": "Testing {name}. Results will update here in a few seconds.",
        "free": "Free",
        "paid": "Paid",
        "untested_badge": "Untested",
        "models_n": "{n} models",
        "hist_title": "Automatic switch history ({n})",
        "quota_hist": "Past quota errors (local log — {n})",
        "api_fail": "Cannot reach the OpenCode server. Make sure the desktop app is running, then reload.",
        "api_retry": "Retry",
        "footer": ("OpenCode Dashboard · {models} models · {providers} providers · {ok} working · "
                   "{quota} quota full · {chats} chats"),
        "telegram": "Telegram channel",
        "stale_title": "Dashboard is open in another tab",
        "stale_desc": ("This older tab is no longer active. It will close automatically if allowed, "
                       "or you can close it below."),
        "stale_close": "Close tab",
        "order_saved": "Order saved",
        "order_default": "Default order restored",
        "score_note": ("Scores are estimated coding/vibecoding quality "
                       "(HumanEval, MMLU, GSM8K and LM Arena trends)."),
        "note_manual": "Manual model test",
        "note_ready": "Selecting a ready model...",
        "note_wrap": "List exhausted, quota marks reset and retrying from the top...",
        "active_winner": "Active",
    },
}

_EMOJI_PREFIX_RE = re.compile(r'^[\U0001F300-\U0001FAFF\u2600-\u27BF\u23E9-\u23FA\uFE0F\s]+')


def clean_label(text):
    """Eski state dosyalarindan kalan baslangic emojilerini temizler."""
    return _EMOJI_PREFIX_RE.sub("", str(text or "")).strip()


CSS = """
<style>
:root{
  --bg:#faf9f7;--surface:#ffffff;--surface-sub:#f4f2ee;--surface-hover:#efece6;
  --border:#e5e2dc;--border-strong:#d4cfc7;--text:#18181b;--text-secondary:#52525b;--muted:#71717a;
  --accent:#ea580c;--accent-hover:#c2410c;--accent-soft:#fff7ed;--accent-border:#fdba74;--accent-ink:#9a3412;
  --ok-text:#15803d;--ok-bg:#f0fdf4;--ok-border:#bbf7d0;--ok-dot:#16a34a;
  --warn-text:#b45309;--warn-bg:#fffbeb;--warn-border:#fde68a;--warn-dot:#d97706;
  --bad-text:#b91c1c;--bad-bg:#fef2f2;--bad-border:#fecaca;--bad-dot:#dc2626;
  --neutral-bg:#f4f4f5;--neutral-text:#52525b;--neutral-border:#e4e4e7;
  --ink-btn:#18181b;--ink-btn-hover:#27272a;--shadow-overlay:0 14px 36px rgba(24,24,27,.14);
}
html[data-theme="dark"]{
  --bg:#111113;--surface:#18181b;--surface-sub:#202024;--surface-hover:#27272c;
  --border:#2c2c32;--border-strong:#3f3f46;--text:#f4f4f5;--text-secondary:#d4d4d8;--muted:#a1a1aa;
  --accent:#f97316;--accent-hover:#ea580c;--accent-soft:#2c1810;--accent-border:#9a3412;--accent-ink:#fdba74;
  --ok-text:#4ade80;--ok-bg:#0d2618;--ok-border:#166534;--ok-dot:#22c55e;
  --warn-text:#fbbf24;--warn-bg:#291d0b;--warn-border:#854d0e;--warn-dot:#f59e0b;
  --bad-text:#f87171;--bad-bg:#2c1113;--bad-border:#7f1d1d;--bad-dot:#ef4444;
  --neutral-bg:#27272a;--neutral-text:#a1a1aa;--neutral-border:#3f3f46;
  --ink-btn:#f4f4f5;--ink-btn-hover:#e4e4e7;--shadow-overlay:0 18px 44px rgba(0,0,0,.55);
}
*{box-sizing:border-box}
body{font-family:'Segoe UI',system-ui,-apple-system,BlinkMacSystemFont,Roboto,'Helvetica Neue',sans-serif;background:var(--bg);color:var(--text);margin:0;padding:0;min-height:100vh;line-height:1.45;-webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration:none}
button,input{font-family:inherit}
button:focus-visible,a:focus-visible,input:focus-visible,summary:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.topbar{background:var(--surface);border-bottom:1px solid var(--border);position:sticky;top:0;z-index:40}
.topbar-inner{max-width:1280px;margin:0 auto;padding:12px 24px;display:flex;align-items:center;justify-content:space-between;gap:16px}
.brand{display:flex;align-items:center;gap:10px;min-width:0}
.brand-mark{width:28px;height:28px;border-radius:7px;background:var(--accent);color:#fff;display:inline-flex;align-items:center;justify-content:center;font-weight:800;font-size:13px;letter-spacing:-.02em;flex:none}
.brand-title{font-size:15px;font-weight:700;letter-spacing:-.01em;color:var(--text)}
.brand-sep{color:var(--border-strong)}
.brand-sub{font-size:13px;color:var(--muted);font-weight:500}
.topbar-right{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.seg{display:inline-flex;background:var(--surface-sub);border:1px solid var(--border);border-radius:7px;padding:2px;gap:2px}
.seg a,.seg button{border:none;background:transparent;color:var(--muted);font-size:12px;font-weight:600;padding:5px 9px;border-radius:5px;cursor:pointer;display:inline-flex;align-items:center;gap:4px;transition:background .12s,color .12s;min-height:28px}
.seg a:hover,.seg button:hover{color:var(--text)}
.seg a.on,.seg button.on{background:var(--surface);color:var(--text);box-shadow:0 1px 2px rgba(24,24,27,.08)}
.wrap{max-width:1280px;margin:0 auto;padding:24px 24px 40px}
.cmd-panel{background:var(--surface);border:1px solid var(--border);border-radius:10px;overflow:hidden;margin-bottom:20px}
.cmd-top{padding:20px 22px;display:flex;justify-content:space-between;align-items:flex-start;gap:20px;flex-wrap:wrap}
.cmd-heading h1{margin:0;font-size:22px;font-weight:700;letter-spacing:-.02em;color:var(--text)}
.cmd-heading p{margin:6px 0 0;font-size:13px;color:var(--text-secondary);max-width:640px}
.cmd-actions{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:6px;border:1px solid transparent;border-radius:7px;padding:8px 14px;font-size:13px;font-weight:600;cursor:pointer;white-space:nowrap;min-height:36px;transition:background .12s,border-color .12s,color .12s}
.btn-primary{background:var(--accent);color:#fff}
.btn-primary:hover{background:var(--accent-hover)}
.btn-ink{background:var(--ink-btn);color:var(--bg)}
.btn-ink:hover{background:var(--ink-btn-hover)}
.btn-secondary{background:var(--surface);border-color:var(--border-strong);color:var(--text)}
.btn-secondary:hover{background:var(--surface-sub)}
.btn-danger{background:var(--surface);border-color:var(--bad-border);color:var(--bad-text)}
.btn-danger:hover{background:var(--bad-bg)}
.btn-sm{padding:5px 11px;font-size:12px;min-height:30px}
.btn:disabled{opacity:.55;cursor:not-allowed}
.btn.testing{background:var(--accent-soft);border-color:var(--accent-border);color:var(--accent-ink);cursor:progress}
.cmd-status{padding:14px 22px;background:var(--surface-sub);border-top:1px solid var(--border);display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap}
.status-left{display:flex;align-items:center;gap:14px;flex-wrap:wrap;min-width:0}
.status-pill{display:inline-flex;align-items:center;gap:6px;padding:3px 9px;border-radius:4px;font-size:12px;font-weight:600;border:1px solid}
.status-pill.on{background:var(--ok-bg);color:var(--ok-text);border-color:var(--ok-border)}
.status-pill.off{background:var(--neutral-bg);color:var(--neutral-text);border-color:var(--neutral-border)}
.dot{width:7px;height:7px;border-radius:50%;display:inline-block;flex:none}
.dot.ok{background:var(--ok-dot)}.dot.warn{background:var(--warn-dot)}.dot.bad{background:var(--bad-dot)}.dot.muted{background:var(--muted)}
.active-model-inline{font-size:13px;color:var(--text-secondary)}
.active-model-inline b{color:var(--text);font-weight:600}
.meta-inline{font-size:12px;color:var(--muted)}
.status-right{min-width:260px;flex:1;max-width:380px}
.tstate-text{font-size:12px;color:var(--text-secondary);margin:0;text-align:right}
.progress-track{height:3px;background:var(--border);border-radius:2px;margin-top:6px;overflow:hidden}
.progress-fill{height:100%;width:0%;background:var(--accent);transition:width .25s ease}
.metrics-strip{display:grid;grid-template-columns:repeat(4,1fr);border-top:1px solid var(--border);background:var(--surface)}
.metric-cell{padding:14px 22px;border-right:1px solid var(--border)}
.metric-cell:last-child{border-right:none}
.metric-label{font-size:12px;color:var(--muted);font-weight:500;display:block}
.metric-val{display:block;margin-top:3px;font-size:20px;font-weight:700;letter-spacing:-.02em;color:var(--text);font-variant-numeric:tabular-nums}
.metric-val.sm{font-size:14px;font-weight:600;padding-top:4px}
.metric-val .denom{font-size:14px;font-weight:500;color:var(--muted)}
.workspace{display:grid;grid-template-columns:minmax(0,1.65fr) minmax(320px,1fr);gap:20px;align-items:start}
.col-main,.col-side{display:flex;flex-direction:column;gap:20px;min-width:0}
.filter-bar{background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:12px 16px;display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
.filter-groups{display:flex;align-items:center;gap:6px;flex-wrap:wrap}
.filter-divider{width:1px;height:20px;background:var(--border);margin:0 4px}
.filter{border:1px solid transparent;background:transparent;color:var(--text-secondary);padding:5px 10px;border-radius:6px;font-size:12px;font-weight:600;cursor:pointer;min-height:30px;transition:background .12s,color .12s,border-color .12s}
.filter:hover{background:var(--surface-sub);color:var(--text)}
.filter.on{background:var(--accent-soft);color:var(--accent-ink);border-color:var(--accent-border)}
.search-wrap{position:relative;flex:1;min-width:200px;max-width:280px}
.search-icon{position:absolute;left:10px;top:50%;transform:translateY(-50%);color:var(--muted);pointer-events:none;display:inline-flex}
.search{width:100%;background:var(--surface-sub);border:1px solid var(--border);color:var(--text);border-radius:7px;padding:6px 10px 6px 32px;font-size:13px;min-height:32px;outline:none;transition:border-color .12s,background .12s}
.search:focus{background:var(--surface);border-color:var(--accent)}
.panel-box{background:var(--surface);border:1px solid var(--border);border-radius:10px;overflow:hidden}
.panel-head{padding:14px 18px;border-bottom:1px solid var(--border);display:flex;justify-content:space-between;align-items:center;gap:12px}
.panel-head h2{margin:0;font-size:15px;font-weight:700;letter-spacing:-.01em;color:var(--text)}
.panel-count{font-size:12px;font-weight:600;color:var(--muted);font-variant-numeric:tabular-nums}
.panel-sub{padding:10px 18px;font-size:12px;color:var(--text-secondary);background:var(--surface-sub);border-bottom:1px solid var(--border)}
.table-wrap{overflow-x:auto}
table{width:100%;border-collapse:collapse}
th{text-align:left;color:var(--muted);font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:.04em;padding:9px 14px;background:var(--surface-sub);border-bottom:1px solid var(--border);white-space:nowrap}
td{padding:11px 14px;border-bottom:1px solid var(--border);font-size:13px;vertical-align:top}
tbody tr:last-child td{border-bottom:none}
tbody tr:hover{background:var(--surface-hover)}
.model-name{font-weight:600;color:var(--text);display:flex;align-items:center;gap:6px;flex-wrap:wrap}
.model-id{font-family:'SFMono-Regular',ui-monospace,Consolas,monospace;font-size:11px;color:var(--muted);margin-top:2px}
.winner-tag{display:inline-block;padding:1px 6px;border-radius:4px;font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:.03em;background:var(--accent-soft);color:var(--accent-ink);border:1px solid var(--accent-border)}
.cost-tag{display:inline-block;font-size:12px;color:var(--text-secondary);font-weight:500}
.badge{display:inline-flex;align-items:center;gap:6px;padding:3px 8px;border-radius:4px;font-size:12px;font-weight:600;white-space:nowrap;border:1px solid}
.badge.ok{background:var(--ok-bg);color:var(--ok-text);border-color:var(--ok-border)}
.badge.warn{background:var(--warn-bg);color:var(--warn-text);border-color:var(--warn-border)}
.badge.bad{background:var(--bad-bg);color:var(--bad-text);border-color:var(--bad-border)}
.badge.info{background:var(--neutral-bg);color:var(--neutral-text);border-color:var(--neutral-border)}
.result-detail{font-size:12px;color:var(--text-secondary);margin-top:4px;max-width:340px;word-break:break-word}
.result-reset{font-size:11px;color:var(--warn-text);margin-top:3px;font-weight:500}
.result-time{font-size:11px;color:var(--muted);margin-top:2px;font-variant-numeric:tabular-nums}
.score-val{display:inline-block;font-size:13px;font-weight:700;font-variant-numeric:tabular-nums;min-width:28px}
.score-val.hi{color:var(--ok-text)}.score-val.mid{color:var(--warn-text)}.score-val.lo{color:var(--muted)}
.score-max{font-size:11px;font-weight:400;color:var(--muted)}
.drag-list{max-height:540px;overflow-y:auto}
.drag-item{display:flex;align-items:center;gap:10px;padding:9px 14px;border-bottom:1px solid var(--border);background:var(--surface);cursor:grab;transition:background .12s,opacity .12s}
.drag-item:last-child{border-bottom:none}
.drag-item:hover{background:var(--surface-hover)}
.drag-item.dragging{opacity:.45;background:var(--surface-sub)}
.drag-item.drag-over{background:var(--accent-soft);box-shadow:inset 0 2px 0 var(--accent)}
.drag-handle{color:var(--muted);cursor:grab;user-select:none;touch-action:none;display:inline-flex;padding:4px 2px;flex:none}
.prio-num{font-size:12px;font-weight:700;font-variant-numeric:tabular-nums;width:24px;height:24px;border-radius:5px;display:inline-flex;align-items:center;justify-content:center;background:var(--surface-sub);color:var(--text-secondary);border:1px solid var(--border);flex:none}
.drag-item:first-child .prio-num{background:var(--accent);color:#fff;border-color:var(--accent)}
.drag-info{flex:1;min-width:0}
.drag-title{font-size:13px;font-weight:600;color:var(--text);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.drag-meta{font-size:11px;color:var(--muted);display:flex;align-items:center;gap:6px;margin-top:1px}
.reorder-btns{display:flex;gap:3px;flex:none}
.reorder-btn{width:28px;height:28px;border:1px solid var(--border);background:var(--surface);color:var(--text-secondary);border-radius:5px;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;padding:0;transition:background .12s,border-color .12s,color .12s}
.reorder-btn:hover:not(:disabled){background:var(--accent-soft);border-color:var(--accent-border);color:var(--accent-ink)}
.reorder-btn:disabled{opacity:.3;cursor:default}
.panel-foot{padding:12px 16px;border-top:1px solid var(--border);background:var(--surface-sub);display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.order-status{font-size:12px;color:var(--ok-text);font-weight:600;margin-left:auto}
.sess-table td,.sess-table th{padding:9px 14px}
.sess-model{font-family:'SFMono-Regular',ui-monospace,Consolas,monospace;font-size:11px;color:var(--text-secondary)}
.open-tag{display:inline-block;padding:1px 6px;border-radius:4px;font-size:10px;font-weight:700;letter-spacing:.04em;background:var(--accent-soft);color:var(--accent-ink);border:1px solid var(--accent-border);margin-left:6px;vertical-align:middle}
details.panel-box summary{list-style:none;cursor:pointer;padding:13px 18px;font-size:14px;font-weight:600;color:var(--text);display:flex;align-items:center;justify-content:space-between;user-select:none}
details.panel-box summary::-webkit-details-marker{display:none}
details.panel-box summary:hover{background:var(--surface-hover)}
details.panel-box[open] summary{border-bottom:1px solid var(--border)}
.chev{transition:transform .15s ease;color:var(--muted);display:inline-flex}
details[open] .chev{transform:rotate(180deg)}
.timeline{list-style:none;padding:14px 18px 14px 32px;margin:0;position:relative}
.timeline:before{content:"";position:absolute;left:18px;top:18px;bottom:18px;width:1px;background:var(--border-strong)}
.timeline li{position:relative;padding:6px 0;font-size:12px;color:var(--text-secondary)}
.timeline li:before{content:"";position:absolute;left:-18px;top:12px;width:7px;height:7px;border-radius:50%;background:var(--accent);border:2px solid var(--surface)}
.timeline-time{font-variant-numeric:tabular-nums;color:var(--muted);font-weight:600}
.quota-list{padding:12px 18px 14px 34px;margin:0;font-size:12px;color:var(--text-secondary)}
.quota-list li{margin-bottom:6px}
.empty-box{padding:28px 20px;text-align:center;color:var(--text-secondary);font-size:13px}
.empty-box p{margin:0 0 12px}
.error-banner{background:var(--bad-bg);border:1px solid var(--bad-border);color:var(--bad-text);border-radius:10px;padding:16px 20px;display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;font-size:13px;font-weight:500}
.footer{margin-top:28px;padding-top:16px;border-top:1px solid var(--border);display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;font-size:12px;color:var(--muted)}
.footer a{color:var(--text-secondary);font-weight:600;padding:4px 10px;border:1px solid var(--border);border-radius:6px;background:var(--surface)}
.footer a:hover{border-color:var(--accent-border);color:var(--accent-ink);background:var(--accent-soft)}
.modal{display:none;position:fixed;inset:0;z-index:100;background:rgba(24,24,27,.55);align-items:center;justify-content:center;padding:18px}
.modal-box{background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:22px;max-width:360px;width:100%;text-align:center;box-shadow:var(--shadow-overlay)}
.modal-box h2{margin:0 0 6px;font-size:17px;color:var(--text)}
.modal-box p{margin:0 0 14px;font-size:13px;color:var(--text-secondary)}
.modal-box img{width:200px;height:200px;background:#fff;border:1px solid var(--border);border-radius:8px;padding:8px}
.modal-box code{display:block;background:var(--surface-sub);border:1px solid var(--border);border-radius:7px;padding:9px;margin:12px 0;font-size:12px;color:var(--text);word-break:break-all}
#toast{position:fixed;right:20px;bottom:20px;z-index:99;max-width:min(380px,calc(100vw - 32px));background:var(--text);color:var(--bg);border-radius:8px;padding:12px 40px 12px 14px;font-size:13px;box-shadow:var(--shadow-overlay);transform:translateY(16px);opacity:0;pointer-events:none;transition:transform .2s ease,opacity .2s ease}
#toast.show{transform:translateY(0);opacity:1;pointer-events:auto}
#toast button{position:absolute;right:8px;top:50%;transform:translateY(-50%);background:none;border:none;color:inherit;opacity:.75;cursor:pointer;padding:6px;line-height:1;font-size:14px}
#toast button:hover{opacity:1}
.mobile-tabs{display:none;gap:6px;margin-bottom:14px}
.mobile-tabs button{flex:1;background:var(--surface);border:1px solid var(--border);color:var(--text-secondary);border-radius:7px;padding:9px 8px;font-size:13px;font-weight:600;cursor:pointer;min-height:40px}
.mobile-tabs button.on{background:var(--accent-soft);color:var(--accent-ink);border-color:var(--accent-border)}
@media(max-width:1024px){.workspace{grid-template-columns:1fr}}
@media(max-width:768px){
  .topbar-inner{padding:10px 14px}.brand-sep,.brand-sub{display:none}.wrap{padding:14px 14px 32px}
  .cmd-top{padding:16px}.cmd-status{padding:12px 16px}.status-right{min-width:100%;max-width:none}.tstate-text{text-align:left}
  .metrics-strip{grid-template-columns:repeat(2,1fr)}.metric-cell{padding:12px 16px;border-bottom:1px solid var(--border)}
  .metric-cell:nth-child(2n){border-right:none}.metric-cell:nth-last-child(-n+2){border-bottom:none}
  .filter-bar{padding:12px}.search-wrap{max-width:none;min-width:100%}
  .mobile-tabs{display:flex}.mobile-section{display:none!important}.mobile-section.active{display:flex!important;flex-direction:column;gap:16px}
  .btn{min-height:38px}.reorder-btn{width:34px;height:34px}.footer{flex-direction:column;align-items:flex-start}
}
</style>
"""

JS = """
let filter='all';
const TAB_ID=(()=>{try{let v=sessionStorage.getItem('ocd_tab');if(!v){v=(crypto.randomUUID?crypto.randomUUID():String(Date.now())+'-'+Math.random().toString(36).slice(2));sessionStorage.setItem('ocd_tab',v);}return v;}catch(e){return String(Date.now())+'-'+Math.random();}})();
let stale=false;
let _phoneTrigger=null;
function setLang(l){try{localStorage.setItem('ocd_lang',l);}catch(e){}document.documentElement.lang=l;}
(function applyLang(){
  let saved=null;
  try{saved=localStorage.getItem('ocd_lang');}catch(e){}
  if(location.search.indexOf('lang=')!==-1){try{localStorage.setItem('ocd_lang',LANG);}catch(e){}document.documentElement.lang=LANG;}
  else if(saved&&saved!==LANG&&(saved==='tr'||saved==='en')){location.replace('?lang='+saved);}
  else{document.documentElement.lang=LANG;}
})();
function setTheme(th){
  try{localStorage.setItem('ocd_theme',th);}catch(e){}
  document.documentElement.setAttribute('data-theme',th);
  document.querySelectorAll('[data-theme-btn]').forEach(b=>b.classList.toggle('on',b.dataset.themeBtn===th));
}
(function applyTheme(){
  let th='light';
  try{th=localStorage.getItem('ocd_theme')||'light';}catch(e){}
  if(th!=='light'&&th!=='dark')th='light';
  setTheme(th);
})();
function showToast(text,sticky){
  const el=document.getElementById('toast');
  const txt=document.getElementById('toastText');
  if(!el||!text)return;
  if(txt)txt.textContent=text;
  else el.textContent=text;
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
function openPhone(trigger){
  _phoneTrigger=trigger||document.activeElement;
  const m=document.getElementById('phoneModal');
  if(m){m.style.display='flex';const b=m.querySelector('button');if(b)b.focus();}
}
function closePhone(){
  const m=document.getElementById('phoneModal');
  if(m)m.style.display='none';
  if(_phoneTrigger&&_phoneTrigger.focus)_phoneTrigger.focus();
}
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'){const m=document.getElementById('phoneModal');if(m&&m.style.display==='flex')closePhone();}
});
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
    document.body.innerHTML='<div style="font-family:Segoe UI,system-ui,sans-serif;background:var(--bg);color:var(--text);height:100vh;margin:0;display:flex;align-items:center;justify-content:center;text-align:center"><div style="padding:28px;background:var(--surface);border:1px solid var(--border);border-radius:10px;max-width:420px"><h2 style="margin:0 0 8px;font-size:18px">'+T.stale_title+'</h2><p style="color:var(--text-secondary);font-size:13px;margin:0 0 18px">'+T.stale_desc+'</p><button onclick="window.close()" style="background:var(--accent);color:#fff;border:none;padding:9px 18px;border-radius:7px;font-weight:600;cursor:pointer">'+T.stale_close+'</button></div></div>';
  },300);
}
function ping(){
  fetch('/api/ping',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id:TAB_ID})})
    .then(r=>r.json()).then(d=>{if(!d.active){markStale();return;}setTimeout(ping,4000);}).catch(()=>setTimeout(ping,6000));
}
function poll(){
  if(stale)return;
  fetch('/api/status?lang='+LANG).then(r=>r.json()).then(d=>{
    const t=document.getElementById('tstate');
    if(d.running){
      const s=document.createElement('span');s.style.color='var(--accent-ink)';s.style.fontWeight='600';
      s.textContent=(d.note||'')+' — '+d.done+'/'+d.total+' — '+(d.current||'');
      t.innerHTML='';t.appendChild(s);
      document.getElementById('bar').style.width=(d.total?(d.done/d.total*100):0)+'%';
    }else{
      t.textContent=d.note||(d.finished?(T.last_op+' '+d.finished):'');
      document.getElementById('bar').style.width='0%';
      if(d.just_finished){try{sessionStorage.setItem('ocd_toast',d.note||'');}catch(e){}location.reload();}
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
  let anyProvider=false;
  document.querySelectorAll('[data-provider-card]').forEach(card=>{
    const rows=[...card.querySelectorAll('tr[data-model-row]')];
    const show=rows.some(r=>r.style.display!=='none');
    card.style.display=show?'':'none';
    if(show)anyProvider=true;
  });
  const emptyEl=document.getElementById('filterEmptyState');
  const hasModels=document.querySelectorAll('tr[data-model-row]').length>0;
  if(emptyEl)emptyEl.style.display=(hasModels&&!anyProvider)?'block':'none';
}
function resetFilters(){
  filter='all';extras={free:false,media:false};
  const s=document.getElementById('searchInput');if(s)s.value='';
  document.querySelectorAll('.filter[data-f]').forEach(b=>b.classList.toggle('on',b.dataset.f==='all'));
  document.querySelectorAll('.filter[data-extra]').forEach(b=>b.classList.remove('on'));
  applyFilters();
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
function closeToast(){const el=document.getElementById('toast');if(el)el.classList.remove('show');}
function post(url,body,cb){
  fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:body?JSON.stringify(body):'{}'})
  .then(r=>r.json()).then(()=>{if(cb)cb();});
}
function toggleWatch(){post('/api/watch',{},()=>location.reload());}
function nextModel(){post('/api/next',{},()=>poll());}
function testOne(btn){
  const key=btn.dataset.key,name=btn.dataset.name||key;
  btn.disabled=true;btn.classList.add('testing');btn.textContent=T.testing_btn||'Testing...';
  showToast((T.testing_toast||'{name}').replace('{name}',name),true);
  post('/api/testone',{key:key},()=>setTimeout(poll,600));
}
function stopTest(){post('/api/stop',{},()=>poll());}
ping();setTimeout(poll,400);
let dragSrc=null;
function initDrag(){
  const list=document.getElementById('orderList');if(!list)return;
  list.querySelectorAll('.drag-item').forEach(item=>{
    item.addEventListener('dragstart',e=>{dragSrc=item;item.classList.add('dragging');e.dataTransfer.effectAllowed='move';});
    item.addEventListener('dragend',()=>{item.classList.remove('dragging');list.querySelectorAll('.drag-item').forEach(x=>x.classList.remove('drag-over'));});
    item.addEventListener('dragover',e=>{e.preventDefault();e.dataTransfer.dropEffect='move';if(item!==dragSrc)item.classList.add('drag-over');});
    item.addEventListener('dragleave',()=>item.classList.remove('drag-over'));
    item.addEventListener('drop',e=>{e.preventDefault();item.classList.remove('drag-over');if(!dragSrc||dragSrc===item)return;
      const items=[...list.querySelectorAll('.drag-item')];
      const srcIdx=items.indexOf(dragSrc),dstIdx=items.indexOf(item);
      if(srcIdx<dstIdx){list.insertBefore(dragSrc,item.nextSibling);}else{list.insertBefore(dragSrc,item);}
      renumber();
    });
  });
}
let touchSrc=null;
function initTouchDrag(){
  const list=document.getElementById('orderList');if(!list||document._ocdTouchDrag)return;
  document._ocdTouchDrag=true;
  list.querySelectorAll('.drag-handle').forEach(h=>{
    h.addEventListener('pointerdown',e=>{if(e.pointerType==='mouse')return;touchSrc=h.closest('.drag-item');if(!touchSrc)return;touchSrc.classList.add('dragging');e.preventDefault();});
  });
  document.addEventListener('pointermove',e=>{
    if(!touchSrc)return;e.preventDefault();
    const under=document.elementFromPoint(e.clientX,e.clientY);
    const item=under&&under.closest('.drag-item');
    if(item&&item!==touchSrc){const r=item.getBoundingClientRect();if(e.clientY<r.top+r.height/2)list.insertBefore(touchSrc,item);else list.insertBefore(touchSrc,item.nextSibling);}
  });
  const end=()=>{if(!touchSrc)return;touchSrc.classList.remove('dragging');touchSrc=null;renumber();};
  document.addEventListener('pointerup',end);document.addEventListener('pointercancel',end);
}
function moveItem(btn,dir){
  const list=document.getElementById('orderList');if(!list)return;
  const item=btn.closest('.drag-item');if(!item)return;
  const items=[...list.querySelectorAll('.drag-item')];
  const i=items.indexOf(item),j=i+dir;
  if(i<0||j<0||j>=items.length)return;
  if(dir<0)list.insertBefore(item,items[j]);else list.insertBefore(item,items[j].nextSibling);
  renumber();
}
function renumber(){
  const list=document.getElementById('orderList');if(!list)return;
  const items=[...list.querySelectorAll('.drag-item')];
  items.forEach((it,i)=>{
    const n=it.querySelector('.prio-num');if(n)n.textContent=i+1;
    const up=it.querySelector('[data-move="-1"]'),down=it.querySelector('[data-move="1"]');
    if(up)up.disabled=i===0;if(down)down.disabled=i===items.length-1;
  });
}
function getOrder(){const list=document.getElementById('orderList');if(!list)return[];return [...list.querySelectorAll('.drag-item')].map(x=>x.dataset.key);}
function saveOrder(){const st=document.getElementById('orderStatus');post('/api/modelorder',{order:getOrder()},()=>{if(st)st.textContent=T.order_saved;setTimeout(()=>{if(st)st.textContent='';},2200);});}
function resetOrder(){const st=document.getElementById('orderStatus');post('/api/modelorder',{order:[]},()=>{if(st)st.textContent=T.order_default;setTimeout(()=>location.reload(),800);});}
document.addEventListener('DOMContentLoaded',()=>{initDrag();initTouchDrag();initFilters();setTab('models');});
setTimeout(()=>{initDrag();initTouchDrag();initFilters();},300);
"""

SVG_SEARCH = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>'
SVG_GRIP = '<svg width="14" height="14" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><circle cx="5.5" cy="3.5" r="1.2"/><circle cx="10.5" cy="3.5" r="1.2"/><circle cx="5.5" cy="8" r="1.2"/><circle cx="10.5" cy="8" r="1.2"/><circle cx="5.5" cy="12.5" r="1.2"/><circle cx="10.5" cy="12.5" r="1.2"/></svg>'
SVG_UP = '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m18 15-6-6-6 6"/></svg>'
SVG_DOWN = '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>'
SVG_SUN = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/></svg>'
SVG_MOON = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/></svg>'
SVG_PHONE = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect width="14" height="20" x="5" y="2" rx="2" ry="2"/><path d="M12 18h.01"/></svg>'


def render(od, lang="tr"):
    LANGS = od.LANGS
    get_models = od.get_models
    fetch_sessions = od.fetch_sessions
    state_lock = od.state_lock
    state = od.state
    mkey = od.mkey
    primary_from_sessions = od.primary_from_sessions
    ordered_models = od.ordered_models
    dedupe_models = od.dedupe_models
    score_for = od.score_for
    provider_label = od.provider_label
    tr = od.tr
    esc = od.esc
    supports_media = od.supports_media
    refkey = od.refkey
    fmt_ms = od.fmt_ms
    db_quota_errors = od.db_quota_errors
    localize_note = od.localize_note
    qr_png = od.qr_png
    lan_url = od.lan_url
    TELEGRAM_URL = od.TELEGRAM_URL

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
        alt_txt = f'<span>· {esc(tr(lang, "backup", n=alt))}</span>' if alt > 0 else ""
        score_cls = "hi" if score >= 85 else ("mid" if score >= 70 else "lo")
        order_items += f"""
        <div class="drag-item" draggable="true" data-key="{esc(mid)}" data-idx="{i}">
          <span class="drag-handle" aria-hidden="true">{SVG_GRIP}</span>
          <span class="prio-num">{i + 1}</span>
          <div class="drag-info">
            <div class="drag-title">{esc(m.get('name', mid))}</div>
            <div class="drag-meta"><span>{esc(pname)}</span>{alt_txt}</div>
          </div>
          <span class="score-val {score_cls}" title="{esc(tr(lang, 'score_note'))}">{score}</span>
          <span class="reorder-btns">
            <button class="reorder-btn" data-move="-1" aria-label="{esc(tr(lang, 'move_up'))}" title="{esc(tr(lang, 'move_up'))}" onclick="moveItem(this,-1)" {'disabled' if i == 0 else ''}>{SVG_UP}</button>
            <button class="reorder-btn" data-move="1" aria-label="{esc(tr(lang, 'move_down'))}" title="{esc(tr(lang, 'move_down'))}" onclick="moveItem(this,1)" {'disabled' if i == last_idx else ''}>{SVG_DOWN}</button>
          </span>
        </div>"""
    if not order_items:
        order_items = f'<div class="empty-box"><p>{tr(lang, "no_model")}</p></div>'
    order_card = f"""
    <section class="panel-box" aria-label="{esc(tr(lang, 'order_title'))}">
      <div class="panel-head">
        <h2>{tr(lang, "order_title")}</h2>
        <span class="panel-count">{tr(lang, "order_badge")}</span>
      </div>
      <div class="panel-sub">{tr(lang, "order_desc")}</div>
      <div id="orderList" class="drag-list">{order_items}</div>
      <div class="panel-foot">
        <button class="btn btn-ink btn-sm" onclick="saveOrder()">{tr(lang, "save_order")}</button>
        <button class="btn btn-secondary btn-sm" onclick="resetOrder()">{tr(lang, "reset_order")}</button>
        <span id="orderStatus" class="order-status" role="status" aria-live="polite"></span>
      </div>
    </section>"""

    cards = ""
    for pid, mlist in grouped.items():
        rows = ""
        for m in mlist:
            key = mkey(m)
            r = results.get(key)
            if not r:
                cell = f'<span class="badge info"><span class="dot muted"></span>{tr(lang, "untested_badge")}</span>'
                kind = "untested"
            else:
                kind = r.get("kind", "other")
                cls = "ok" if kind == "ok" else ("warn" if kind == "quota" else "bad")
                dot_cls = "ok" if kind == "ok" else ("warn" if kind == "quota" else "bad")
                lbl = clean_label(r.get("label", "")) or tr(lang, "untested_badge")
                cell = f'<span class="badge {cls}"><span class="dot {dot_cls}"></span>{esc(lbl)}</span>'
                if r.get("detail"):
                    cell += f'<div class="result-detail">{esc(r["detail"])}</div>'
                if r.get("reset"):
                    cell += f'<div class="result-reset">{esc(r["reset"])}</div>'
                if r.get("tested"):
                    cell += f'<div class="result-time">{esc(r["tested"])}</div>'
            counts[kind] = counts.get(kind, 0) + 1
            free_bool = not m.get("cost") or all(
                (c.get("input", 0) == 0 and c.get("output", 0) == 0) for c in m.get("cost", []))
            free = tr(lang, "free") if free_bool else tr(lang, "paid")
            media_bool = supports_media(m)
            blob = esc(f"{m.get('name', '')} {m.get('id', '')} {provider_label(pid)}".lower())
            winner_html = f'<span class="winner-tag">{tr(lang, "active_winner")}</span>' if key == winner else ""
            sc = score_for(m)
            sc_cls = "hi" if sc >= 85 else ("mid" if sc >= 70 else "lo")
            rows += f"""
            <tr data-kind="{kind}" data-model-row="1" data-free="{1 if free_bool else 0}" data-media="{1 if media_bool else 0}" data-search="{blob}">
              <td>
                <div class="model-name">{esc(m.get('name'))}{winner_html}</div>
                <div class="model-id">{esc(m.get('id'))}</div>
              </td>
              <td><span class="cost-tag">{free}</span></td>
              <td><span class="score-val {sc_cls}" title="{esc(tr(lang, 'score_note'))}">{sc}<span class="score-max">/100</span></span></td>
              <td>{cell}</td>
              <td><button class="btn btn-secondary btn-sm" data-key="{esc(key)}" data-name="{esc(m.get('name') or m.get('id') or key)}" onclick="testOne(this)">{tr(lang, "try_btn")}</button></td>
            </tr>"""
        cards += f"""
        <section class="panel-box" data-provider-card="1">
          <div class="panel-head">
            <h2>{esc(provider_label(pid))}</h2>
            <span class="panel-count">{tr(lang, "models_n", n=len(mlist))}</span>
          </div>
          <div class="table-wrap">
            <table>
              <thead><tr><th>{tr(lang, "col_model")}</th><th>{tr(lang, "col_cost")}</th><th>{tr(lang, "col_score")}</th><th>{tr(lang, "col_result")}</th><th>{tr(lang, "col_action")}</th></tr></thead>
              <tbody>{rows}</tbody>
            </table>
          </div>
        </section>"""

    filter_empty_html = f"""
    <div id="filterEmptyState" class="panel-box empty-box" style="display:none">
      <p>{tr(lang, "filter_empty")}</p>
      <button class="btn btn-secondary btn-sm" onclick="resetFilters()">{tr(lang, "filter_reset")}</button>
    </div>"""

    sess_rows = ""
    for s in sorted(recent, key=lambda x: (x.get("time") or {}).get("viewed")
                    or (x.get("time") or {}).get("updated") or 0, reverse=True)[:8]:
        m = s.get("model") or {}
        mk = refkey(m)
        mname = names.get(mk, m.get("id", "—"))
        is_primary = primary and s.get("id") == primary.get("id")
        mark = f'<span class="open-tag">{tr(lang, "open_badge")}</span>' if is_primary else ""
        raw_title = (s.get('title') or tr(lang, 'untitled'))[:44]
        title = esc(raw_title)
        blob = esc(f"{raw_title} {mname}".lower())
        sess_rows += f"""<tr data-chat-row="1" data-search="{blob}">
          <td><strong>{title}</strong>{mark}</td>
          <td class="sess-model">{esc(mname)}</td>
          <td class="result-time">{fmt_ms((s.get('time') or {}).get('updated'))}</td>
        </tr>"""

    sess_card = f"""
    <section class="panel-box" aria-label="{esc(tr(lang, 'sessions_title'))}">
      <div class="panel-head">
        <h2>{tr(lang, "sessions_title")}</h2>
        <span class="panel-count">{tr(lang, "sessions_badge", n=len(recent))}</span>
      </div>
      <div class="table-wrap">
        <table class="sess-table">
          <thead><tr><th>{tr(lang, "col_chat")}</th><th>{tr(lang, "col_active_model")}</th><th>{tr(lang, "col_last_activity")}</th></tr></thead>
          <tbody>{sess_rows or f'<tr><td colspan="3" class="empty-box">{tr(lang, "no_chat")}</td></tr>'}</tbody>
        </table>
      </div>
    </section>"""

    if failovers:
        items = "".join(
            f'<li><span class="timeline-time">{esc(f["time"])}</span> · '
            f'<strong>{esc(f.get("session", ""))}</strong>: {esc(names.get(f.get("from"), f.get("from")))} → '
            f'<strong style="color:var(--ok-text)">{esc(names.get(f.get("to"), f.get("to")))}</strong> '
            f'<span>({esc(clean_label(str(f.get("reason", ""))[:70]))})</span></li>' for f in reversed(failovers))
        hist = (f'<details class="panel-box"><summary>{tr(lang, "hist_title", n=len(failovers))}'
                f'<span class="chev">{SVG_DOWN}</span></summary>'
                f'<ul class="timeline">{items}</ul></details>')
    else:
        hist = f'<div class="panel-box empty-box"><p>{tr(lang, "timeline_empty")}</p></div>'

    qerr = db_quota_errors()
    qhtml = ""
    if qerr:
        items = "".join(
            f'<li><strong>HTTP {int(e["status"])}</strong> — {esc(e["message"])} '
            f'{("<span class=result-reset>" + esc(e["reset"]) + "</span>") if e["reset"] else ""}</li>'
            for e in qerr[:8])
        qhtml = (f'<details class="panel-box"><summary style="color:var(--bad-text)">'
                 f'{tr(lang, "quota_hist", n=len(qerr))}<span class="chev">{SVG_DOWN}</span></summary>'
                 f'<ul class="quota-list">{items}</ul></details>')

    if not api_ok:
        cards = (f'<div class="error-banner" role="alert"><span>{tr(lang, "api_fail")}</span>'
                 f'<button class="btn btn-secondary btn-sm" onclick="location.reload()">{tr(lang, "api_retry")}</button></div>')

    watch_badge = (f'<span class="status-pill on"><span class="dot ok"></span>{tr(lang, "watch_active_badge")}</span>'
                   if watching else
                   f'<span class="status-pill off"><span class="dot muted"></span>{tr(lang, "watch_off_badge")}</span>')
    watch_btn = tr(lang, "watch_off") if watching else tr(lang, "watch_on")
    watch_btn_cls = "btn-secondary" if watching else "btn-ink"

    note_text = clean_label(localize_note(note, lang)) or tr(lang, "idle_note")
    last_switch = esc((failovers[-1].get("time") if failovers else "") or tr(lang, "no_switch"))
    qr_ok = qr_png(lan_url()) is not None
    phone_btn = (f'<button class="btn btn-secondary btn-sm" onclick="openPhone(this)">{SVG_PHONE} {tr(lang, "phone_open")}</button>'
                 if qr_ok else "")
    js_strings = {k: tr(lang, k) for k in ("stale_title", "stale_desc", "stale_close",
                                           "last_op", "order_saved", "order_default", "close", "copied",
                                           "testing_btn", "testing_toast")}

    html = f"""<!DOCTYPE html><html lang="{lang}" data-theme="light"><head><meta charset="UTF-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <meta name="theme-color" content="#ea580c">
    <link rel="manifest" href="/manifest.webmanifest">
    <title>{tr(lang, "title")}</title>{CSS}</head>
    <body>
    <header class="topbar">
      <div class="topbar-inner">
        <div class="brand">
          <span class="brand-mark" aria-hidden="true">OC</span>
          <span class="brand-title">{tr(lang, "brand")}</span>
          <span class="brand-sep" aria-hidden="true">/</span>
          <span class="brand-sub">{tr(lang, "brand_sub")}</span>
        </div>
        <div class="topbar-right">
          {phone_btn}
          <div class="seg" role="group" aria-label="Language">
            <a class="{'on' if lang == 'tr' else ''}" href="?lang=tr" onclick="setLang('tr')">TR</a>
            <a class="{'on' if lang == 'en' else ''}" href="?lang=en" onclick="setLang('en')">EN</a>
          </div>
          <div class="seg" role="group" aria-label="Theme">
            <button data-theme-btn="light" class="on" aria-label="{esc(tr(lang, 'theme_light'))}" title="{esc(tr(lang, 'theme_light'))}" onclick="setTheme('light')">{SVG_SUN}</button>
            <button data-theme-btn="dark" aria-label="{esc(tr(lang, 'theme_dark'))}" title="{esc(tr(lang, 'theme_dark'))}" onclick="setTheme('dark')">{SVG_MOON}</button>
          </div>
        </div>
      </div>
    </header>

    <main class="wrap">
      <section class="cmd-panel" aria-label="{esc(tr(lang, 'h1'))}">
        <div class="cmd-top">
          <div class="cmd-heading">
            <h1>{tr(lang, "h1")}</h1>
            <p>{tr(lang, "desc")}</p>
          </div>
          <div class="cmd-actions">
            <button class="btn btn-primary" onclick="nextModel()">{tr(lang, "next_model")}</button>
            <button class="btn {watch_btn_cls}" onclick="toggleWatch()">{watch_btn}</button>
            <button class="btn btn-danger" onclick="stopTest()">{tr(lang, "stop")}</button>
          </div>
        </div>

        <div class="cmd-status">
          <div class="status-left">
            {watch_badge}
            <span class="active-model-inline">{tr(lang, "open_chat")}: <b>{esc(active_name)}</b></span>
            <span class="meta-inline">{tr(lang, "last_check")}: {esc(wcheck or '—')}{(' · ' + esc(werror)) if werror else ''}</span>
          </div>
          <div class="status-right">
            <p id="tstate" class="tstate-text">{esc(note_text)}</p>
            <div class="progress-track"><div id="bar" class="progress-fill"></div></div>
          </div>
        </div>

        <div class="metrics-strip">
          <div class="metric-cell">
            <span class="metric-label">{tr(lang, "kpi_working")}</span>
            <span class="metric-val">{counts.get('ok',0)}<span class="denom">/{len(models)}</span></span>
          </div>
          <div class="metric-cell">
            <span class="metric-label">{tr(lang, "kpi_quota")}</span>
            <span class="metric-val">{counts.get('quota',0)}</span>
          </div>
          <div class="metric-cell">
            <span class="metric-label">{tr(lang, "kpi_chats")}</span>
            <span class="metric-val">{len(recent)}</span>
          </div>
          <div class="metric-cell">
            <span class="metric-label">{tr(lang, "kpi_last_switch")}</span>
            <span class="metric-val sm">{last_switch}</span>
          </div>
        </div>
      </section>

      <nav class="mobile-tabs" aria-label="Sections">
        <button data-tab-btn="models" class="on" onclick="setTab('models')">{tr(lang, "tab_models")}</button>
        <button data-tab-btn="chats" onclick="setTab('chats')">{tr(lang, "tab_chats")}</button>
        <button data-tab-btn="history" onclick="setTab('history')">{tr(lang, "tab_history")}</button>
      </nav>

      <div class="workspace">
        <div class="col-main mobile-section active" data-tab="models">
          <div class="filter-bar">
            <div class="filter-groups">
              <button class="filter on" data-f="all" onclick="setFilter('all')">{tr(lang, "f_all")} ({len(models)})</button>
              <button class="filter" data-f="ok" onclick="setFilter('ok')">{tr(lang, "f_ok")} ({counts.get('ok',0)})</button>
              <button class="filter" data-f="quota" onclick="setFilter('quota')">{tr(lang, "f_quota")} ({counts.get('quota',0)})</button>
              <button class="filter" data-f="other" onclick="setFilter('other')">{tr(lang, "f_other")} ({counts.get('other',0)})</button>
              <button class="filter" data-f="untested" onclick="setFilter('untested')">{tr(lang, "f_untested")} ({counts.get('untested',0)})</button>
              <span class="filter-divider" aria-hidden="true"></span>
              <button class="filter" data-extra="free" onclick="toggleExtra(this,'free')">{tr(lang, "f_free")}</button>
              <button class="filter" data-extra="media" onclick="toggleExtra(this,'media')">{tr(lang, "f_media")}</button>
            </div>
            <div class="search-wrap">
              <span class="search-icon">{SVG_SEARCH}</span>
              <input id="searchInput" class="search" type="search" placeholder="{esc(tr(lang, 'search_placeholder'))}" aria-label="{esc(tr(lang, 'search_placeholder'))}">
            </div>
          </div>
          {cards}
          {filter_empty_html}
          {qhtml}
        </div>

        <aside class="col-side">
          <div class="mobile-section" data-tab="chats">{sess_card}</div>
          <div class="mobile-section active" data-tab="models">{order_card}</div>
          <div class="mobile-section" data-tab="history">{hist}</div>
        </aside>
      </div>

      <footer class="footer">
        <span>{tr(lang, "footer", models=len(models), providers=len(grouped), ok=counts.get('ok',0), quota=counts.get('quota',0), chats=len(recent))} · {tr(lang, "no_api_before_error")}</span>
        <a href="{TELEGRAM_URL}" target="_blank" rel="noopener">{tr(lang, "telegram")}</a>
      </footer>
    </main>

    <div id="phoneModal" class="modal" role="dialog" aria-modal="true" aria-labelledby="phoneModalTitle" onclick="if(event.target===this)closePhone()">
      <div class="modal-box">
        <h2 id="phoneModalTitle">{tr(lang, "phone_title")}</h2>
        <p>{tr(lang, "phone_hint")}</p>
        <img src="/qr.png" width="200" height="200" alt="QR">
        <code id="phoneUrl">{esc(lan_url())}</code>
        <div style="display:flex;gap:8px;justify-content:center">
          <button class="btn btn-primary btn-sm" onclick="copyPhoneUrl(this)">{tr(lang, "copy")}</button>
          <button class="btn btn-secondary btn-sm" onclick="closePhone()">{tr(lang, "close")}</button>
        </div>
      </div>
    </div>
    <div id="toast" role="status" aria-live="polite"><span id="toastText"></span><button onclick="closeToast()" aria-label="{esc(tr(lang, 'close'))}">✕</button></div>
    <script>const LANG={json.dumps(lang)};const T={json.dumps(js_strings, ensure_ascii=False)};</script>
    <script>{JS}</script>
    </body></html>"""
    return html.encode("utf-8")
