"""OpenCode Failover Dashboard Web UI (Tabler 1.2 + White/Orange, antislop-ui)."""
import json
import re

I18N = {
    "tr": {
        "title": "OpenCode Model Paneli",
        "brand": "OpenCode",
        "brand_sub": "Failover",
        "nav_group_ops": "Operasyon",
        "nav_group_sys": "Sistem",
        "nav_models": "Modeller",
        "nav_order": "Tercih Sırası",
        "nav_chats": "İzlenen Sohbetler",
        "nav_history": "Geçmiş & Kota",
        "collapse_sidebar": "Kenar çubuğunu daralt",
        "open_menu": "Menüyü aç",
        "h1": "Model Failover Kontrolü",
        "desc": ("Tüm sohbetleri izler. Bir model hata verdiğinde sıradaki çalışan modeli boş oturumda doğrular ve aktif sohbete uygular."),
        "watch_off": "İzlemeyi duraklat",
        "watch_on": "İzlemeyi başlat",
        "watch_label": "Otomatik izleme",
        "next_model": "Sıradaki modeli dene",
        "stop": "Durdur",
        "watch_active_badge": "İzleme aktif",
        "watch_off_badge": "İzleme duraklatıldı",
        "open_chat": "Aktif sohbet modeli",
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
        "search_placeholder": "Model, sağlayıcı veya sohbet ara...",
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
        "theme_light": "Açık",
        "theme_dark": "Koyu",
        "phone_open": "Telefondan aç",
        "phone_title": "Telefondan aç",
        "phone_hint": "QR kodu telefonunuzla okutun veya adresi tarayıcıya yazın. Tarayıcı menüsünden 'Ana ekrana ekle' ile uygulama gibi açabilirsiniz.",
        "copy": "Adresi kopyala",
        "copied": "Kopyalandı",
        "timeline_empty": "Henüz otomatik geçiş kaydı yok. Bir model hata verdiğinde failover geçmişi burada listelenir.",
        "quota_empty": "Yerel veritabanında kayıtlı kota hatası bulunmuyor.",
        "order_title": "Tercih Sırası",
        "order_badge": "Sürükle-bırak",
        "order_desc": "Sıralama yalnızca modele göre yapılır. Hata durumunda 1. sıradan başlayarak ilk çalışan modele geçilir.",
        "col_rank": "Sıra",
        "col_model": "Model",
        "col_provider": "Sağlayıcı",
        "col_score": "Kalite Puanı",
        "col_cost": "Maliyet",
        "col_result": "Test Durumu",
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
        "no_chat": "Aktif sohbet bulunamadı. OpenCode içinde bir sohbet açıldığında burada listelenir.",
        "untitled": "(başlıksız)",
        "open_badge": "AÇIK",
        "try_btn": "Test et",
        "testing_btn": "Test ediliyor...",
        "testing_toast": "{name} test ediliyor. Sonuç birkaç saniye içinde güncellenecek.",
        "free": "Ücretsiz",
        "paid": "Ücretli",
        "untested_badge": "Test edilmedi",
        "models_n": "{n} model",
        "hist_title": "Otomatik geçiş geçmişi",
        "quota_hist": "Geçmiş kota hataları (yerel kayıt)",
        "api_fail": "OpenCode sunucusuna bağlanılamadı. Masaüstü uygulamasının açık olduğundan emin olup sayfayı yenileyin.",
        "api_retry": "Tekrar dene",
        "footer": "OpenCode Dashboard · {models} model · {providers} sağlayıcı · {ok} çalışan · {quota} kota dolu · {chats} sohbet",
        "telegram": "Telegram kanalı",
        "stale_title": "Panel başka bir sekmede açık",
        "stale_desc": "Bu eski sekme devre dışı bırakıldı. Tarayıcı izin verirse otomatik kapanır; kapanmazsa aşağıdaki düğmeyle kapatabilirsiniz.",
        "stale_close": "Sekmeyi kapat",
        "order_saved": "Sıralama kaydedildi",
        "order_default": "Varsayılan sıralama yüklendi",
        "score_note": "Puanlar kodlama/vibecoding odaklı tahmini kalite puanıdır (HumanEval, MMLU, GSM8K ve LM Arena eğilimleri).",
        "note_manual": "Manuel model testi",
        "note_ready": "Hazır model seçiliyor...",
        "note_wrap": "Liste bitti, kota işaretleri sıfırlanıp baştan deneniyor...",
        "active_winner": "Aktif",
    },
    "en": {
        "title": "OpenCode Model Dashboard",
        "brand": "OpenCode",
        "brand_sub": "Failover",
        "nav_group_ops": "Operations",
        "nav_group_sys": "System",
        "nav_models": "Models",
        "nav_order": "Priority Order",
        "nav_chats": "Watched Chats",
        "nav_history": "History & Quota",
        "collapse_sidebar": "Collapse sidebar",
        "open_menu": "Open menu",
        "h1": "Model Failover Control",
        "desc": "Watches every active chat. On model failure, verifies the next working model in an empty session and switches automatically.",
        "watch_off": "Pause watching",
        "watch_on": "Start watching",
        "watch_label": "Auto-watch",
        "next_model": "Try next model",
        "stop": "Stop",
        "watch_active_badge": "Watching active",
        "watch_off_badge": "Watching paused",
        "open_chat": "Active chat model",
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
        "search_placeholder": "Search models, providers, or chats...",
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
        "theme_light": "Light",
        "theme_dark": "Dark",
        "phone_open": "Open on phone",
        "phone_title": "Open on phone",
        "phone_hint": "Scan the QR code with your phone or enter the address in your browser. Use 'Add to Home screen' to open it like an app.",
        "copy": "Copy address",
        "copied": "Copied",
        "timeline_empty": "No automatic switches recorded yet. Failover events will appear here when triggered.",
        "quota_empty": "No past quota errors recorded in the local database.",
        "order_title": "Priority Order",
        "order_badge": "Drag & drop",
        "order_desc": "Ordered by model only. On error, failover tries models sequentially starting from #1.",
        "col_rank": "Rank",
        "col_model": "Model",
        "col_provider": "Provider",
        "col_score": "Quality Score",
        "col_cost": "Cost",
        "col_result": "Test Status",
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
        "hist_title": "Automatic switch history",
        "quota_hist": "Past quota errors (local log)",
        "api_fail": "Cannot reach the OpenCode server. Make sure the desktop app is running, then reload.",
        "api_retry": "Retry",
        "footer": "OpenCode Dashboard · {models} models · {providers} providers · {ok} working · {quota} quota full · {chats} chats",
        "telegram": "Telegram channel",
        "stale_title": "Dashboard is open in another tab",
        "stale_desc": "This older tab is no longer active. It will close automatically if allowed, or you can close it below.",
        "stale_close": "Close tab",
        "order_saved": "Order saved",
        "order_default": "Default order restored",
        "score_note": "Scores are estimated coding/vibecoding quality (HumanEval, MMLU, GSM8K and LM Arena trends).",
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
:root,[data-bs-theme="light"]{
  --tblr-primary:#ea580c;--tblr-primary-rgb:234,88,12;--tblr-primary-darken:#c2410c;--tblr-primary-lt:#fff7ed;
  --tblr-link-color:#ea580c;--tblr-link-hover-color:#c2410c;
  --tblr-body-bg:#f6f5f2;--tblr-bg-surface:#ffffff;--tblr-bg-surface-secondary:#faf9f7;--tblr-bg-surface-tertiary:#f1efe9;
  --tblr-border-color:#e5e2db;--tblr-border-color-translucent:rgba(28,25,23,.10);
  --tblr-body-color:#1c1917;--tblr-secondary-color:#57534e;--tblr-muted:#78716c;
  --tblr-font-sans-serif:'IBM Plex Sans',-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;
  --tblr-font-monospace:'IBM Plex Mono',ui-monospace,SFMono-Regular,Consolas,monospace;
  --tblr-border-radius:6px;--tblr-border-radius-sm:4px;--tblr-border-radius-lg:8px;
  --oc-sidebar-w:248px;--oc-sidebar-collapsed-w:68px;
  --oc-accent:#ea580c;--oc-accent-soft:#fff7ed;--oc-accent-border:#fdba74;--oc-accent-ink:#9a3412;
}
[data-bs-theme="dark"]{
  --tblr-primary:#f97316;--tblr-primary-rgb:249,115,22;--tblr-primary-darken:#ea580c;--tblr-primary-lt:rgba(249,115,22,.14);
  --tblr-body-bg:#111113;--tblr-bg-surface:#18181b;--tblr-bg-surface-secondary:#202024;--tblr-bg-surface-tertiary:#27272c;
  --tblr-border-color:#2c2c32;--tblr-border-color-translucent:rgba(255,255,255,.09);
  --tblr-body-color:#f4f4f5;--tblr-secondary-color:#a1a1aa;--tblr-muted:#8b8b94;
  --oc-accent:#f97316;--oc-accent-soft:rgba(249,115,22,.14);--oc-accent-border:rgba(249,115,22,.4);--oc-accent-ink:#fdba74;
}
body{font-family:var(--tblr-font-sans-serif);background:var(--tblr-body-bg);color:var(--tblr-body-color);margin:0}
code,.font-mono{font-family:var(--tblr-font-monospace)!important}
button:focus-visible,a:focus-visible,input:focus-visible{outline:2px solid var(--oc-accent)!important;outline-offset:2px}
.oc-shell{display:flex;min-height:100vh}
.oc-sidebar{width:var(--oc-sidebar-w);flex:none;background:var(--tblr-bg-surface);border-right:1px solid var(--tblr-border-color);display:flex;flex-direction:column;position:sticky;top:0;height:100vh;z-index:50;transition:width .16s ease}
.oc-shell.collapsed .oc-sidebar{width:var(--oc-sidebar-collapsed-w)}
.oc-brand-row{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:14px 14px;border-bottom:1px solid var(--tblr-border-color);min-height:58px}
.oc-brand{display:flex;align-items:center;gap:10px;min-width:0;text-decoration:none;color:var(--tblr-body-color)}
.oc-brand-mark{width:30px;height:30px;border-radius:6px;background:var(--oc-accent);color:#fff;display:inline-flex;align-items:center;justify-content:center;font-weight:700;font-size:13px;letter-spacing:-.02em;flex:none}
.oc-brand-text{display:flex;flex-direction:column;line-height:1.15;min-width:0}
.oc-brand-name{font-weight:700;font-size:14px;letter-spacing:-.01em}
.oc-brand-sub{font-size:11px;color:var(--tblr-muted)}
.oc-collapse-btn{width:28px;height:28px;border:1px solid var(--tblr-border-color);background:transparent;color:var(--tblr-secondary-color);border-radius:5px;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;flex:none;padding:0}
.oc-collapse-btn:hover{background:var(--tblr-bg-surface-tertiary);color:var(--tblr-body-color)}
.oc-shell.collapsed .oc-brand-text,.oc-shell.collapsed .oc-nav-label,.oc-shell.collapsed .oc-nav-group-title,.oc-shell.collapsed .oc-nav-count,.oc-shell.collapsed .oc-side-foot-full{display:none}
.oc-shell.collapsed .oc-brand-row{justify-content:center;padding:14px 8px}
.oc-shell.collapsed .oc-collapse-btn{position:absolute;right:-13px;top:15px;background:var(--tblr-bg-surface);z-index:2}
.oc-nav{flex:1;overflow-y:auto;padding:12px 10px}
.oc-nav-group-title{font-size:10px;font-weight:600;text-transform:uppercase;letter-spacing:.06em;color:var(--tblr-muted);padding:8px 10px 4px}
.oc-nav-btn{width:100%;display:flex;align-items:center;gap:10px;padding:8px 10px;margin-bottom:2px;border:none;border-radius:6px;background:transparent;color:var(--tblr-secondary-color);font-size:13.5px;font-weight:500;cursor:pointer;text-align:left;position:relative;min-height:38px;transition:background .12s,color .12s}
.oc-nav-btn:hover{background:var(--tblr-bg-surface-tertiary);color:var(--tblr-body-color)}
.oc-nav-btn.active{background:var(--oc-accent-soft);color:var(--oc-accent-ink);font-weight:600}
.oc-nav-btn.active:before{content:"";position:absolute;left:0;top:7px;bottom:7px;width:3px;border-radius:0 3px 3px 0;background:var(--oc-accent)}
.oc-nav-count{margin-left:auto;font-size:11px;font-weight:600;font-variant-numeric:tabular-nums;padding:1px 6px;border-radius:4px;background:var(--tblr-bg-surface-tertiary);color:var(--tblr-secondary-color)}
.oc-nav-btn.active .oc-nav-count{background:rgba(234,88,12,.14);color:var(--oc-accent-ink)}
.oc-shell.collapsed .oc-nav-btn{justify-content:center;padding:8px}
.oc-side-foot{border-top:1px solid var(--tblr-border-color);padding:12px 12px;display:flex;flex-direction:column;gap:10px;background:var(--tblr-bg-surface-secondary)}
.oc-shell.collapsed .oc-side-foot{align-items:center;padding:10px 6px}
.oc-watch-row{display:flex;align-items:center;justify-content:space-between;gap:8px;font-size:12.5px;font-weight:600}
.oc-util-row{display:flex;align-items:center;justify-content:space-between;gap:6px}
.oc-seg{display:inline-flex;background:var(--tblr-bg-surface-tertiary);border:1px solid var(--tblr-border-color);border-radius:6px;padding:2px;gap:2px}
.oc-seg a,.oc-seg button{border:none;background:transparent;color:var(--tblr-secondary-color);font-size:11.5px;font-weight:600;padding:4px 8px;border-radius:4px;cursor:pointer;text-decoration:none;display:inline-flex;align-items:center;gap:4px;min-height:26px}
.oc-seg a.on,.oc-seg button.on{background:var(--tblr-bg-surface);color:var(--tblr-body-color);box-shadow:0 1px 2px rgba(0,0,0,.07)}
.oc-main{flex:1;min-width:0;display:flex;flex-direction:column}
.oc-mobile-bar{display:none;align-items:center;justify-content:space-between;gap:10px;padding:10px 14px;background:var(--tblr-bg-surface);border-bottom:1px solid var(--tblr-border-color);position:sticky;top:0;z-index:45}
.oc-backdrop{display:none;position:fixed;inset:0;background:rgba(28,25,23,.45);z-index:48}
.oc-backdrop.show{display:block}
.oc-header{background:var(--tblr-bg-surface);border-bottom:1px solid var(--tblr-border-color);padding:18px 28px 0}
.oc-header-top{display:flex;align-items:flex-start;justify-content:space-between;gap:16px;flex-wrap:wrap;padding-bottom:16px}
.oc-header h1{margin:0;font-size:21px;font-weight:700;letter-spacing:-.02em}
.oc-header-sub{display:flex;align-items:center;gap:12px;flex-wrap:wrap;margin-top:6px;font-size:13px;color:var(--tblr-secondary-color)}
.oc-datagrid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));border-top:1px solid var(--tblr-border-color);margin:0 -28px;background:var(--tblr-bg-surface-secondary)}
.oc-dg-item{padding:12px 28px;border-right:1px solid var(--tblr-border-color)}
.oc-dg-item:last-child{border-right:none}
.oc-dg-title{font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:.04em;color:var(--tblr-muted)}
.oc-dg-val{font-size:18px;font-weight:700;font-variant-numeric:tabular-nums;margin-top:2px;color:var(--tblr-body-color)}
.oc-dg-val.sm{font-size:13.5px;font-weight:600;padding-top:3px}
.oc-dg-val .denom{font-size:13px;font-weight:500;color:var(--tblr-muted)}
.oc-progress-bar-wrap{height:3px;background:transparent;width:100%;overflow:hidden}
.oc-progress-fill{height:100%;width:0%;background:var(--oc-accent);transition:width .25s ease}
.oc-body{padding:22px 28px 36px;max-width:1360px;width:100%}
.oc-view{display:none}.oc-view.active{display:block}
.btn-primary{--tblr-btn-bg:var(--oc-accent);--tblr-btn-border-color:var(--oc-accent);--tblr-btn-hover-bg:#c2410c;--tblr-btn-hover-border-color:#c2410c;font-weight:600}
.card{box-shadow:none!important;border:1px solid var(--tblr-border-color);background:var(--tblr-bg-surface)}
.card-header{background:transparent;border-bottom:1px solid var(--tblr-border-color);padding:12px 18px}
.card-title{font-size:14.5px;font-weight:700;margin:0}
.table thead th{background:var(--tblr-bg-surface-secondary);font-size:11px;font-weight:600;letter-spacing:.04em;color:var(--tblr-muted);border-bottom:1px solid var(--tblr-border-color)}
.table td{vertical-align:middle;font-size:13px;border-color:var(--tblr-border-color)}
.table-hover tbody tr:hover{background:var(--tblr-bg-surface-secondary)}
.oc-filter-bar{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-bottom:16px;padding:10px 14px;background:var(--tblr-bg-surface);border:1px solid var(--tblr-border-color);border-radius:var(--tblr-border-radius-lg)}
.oc-filter-pills{display:flex;align-items:center;gap:4px;flex-wrap:wrap}
.oc-fbtn{border:1px solid transparent;background:transparent;color:var(--tblr-secondary-color);padding:5px 10px;border-radius:5px;font-size:12.5px;font-weight:600;cursor:pointer;min-height:30px}
.oc-fbtn:hover{background:var(--tblr-bg-surface-tertiary);color:var(--tblr-body-color)}
.oc-fbtn.on{background:var(--oc-accent-soft);color:var(--oc-accent-ink);border-color:var(--oc-accent-border)}
.oc-fsep{width:1px;height:18px;background:var(--tblr-border-color);margin:0 4px}
.oc-search-box{min-width:230px;max-width:300px;flex:1}
.oc-score-cell{display:flex;align-items:center;gap:8px;min-width:104px}
.oc-score-num{font-weight:700;font-variant-numeric:tabular-nums;min-width:26px;font-size:13px}
.oc-score-bar{flex:1;height:5px;background:var(--tblr-bg-surface-tertiary);border-radius:3px;overflow:hidden}
.oc-score-bar > span{display:block;height:100%;border-radius:3px}
.oc-status{display:inline-flex;align-items:center;gap:6px;padding:3px 8px;border-radius:4px;font-size:12px;font-weight:600;border:1px solid;white-space:nowrap}
.oc-status .sdot{width:6px;height:6px;border-radius:50%;flex:none}
.oc-status.ok{background:#f0fdf4;color:#15803d;border-color:#bbf7d0}.oc-status.ok .sdot{background:#16a34a}
.oc-status.warn{background:#fffbeb;color:#b45309;border-color:#fde68a}.oc-status.warn .sdot{background:#d97706}
.oc-status.bad{background:#fef2f2;color:#b91c1c;border-color:#fecaca}.oc-status.bad .sdot{background:#dc2626}
.oc-status.info{background:var(--tblr-bg-surface-tertiary);color:var(--tblr-secondary-color);border-color:var(--tblr-border-color)}.oc-status.info .sdot{background:var(--tblr-muted)}
[data-bs-theme="dark"] .oc-status.ok{background:#0d2618;color:#4ade80;border-color:#166534}
[data-bs-theme="dark"] .oc-status.warn{background:#291d0b;color:#fbbf24;border-color:#854d0e}
[data-bs-theme="dark"] .oc-status.bad{background:#2c1113;color:#f87171;border-color:#7f1d1d}
.drag-item{display:flex;align-items:center;gap:12px;padding:10px 16px;border-bottom:1px solid var(--tblr-border-color);background:var(--tblr-bg-surface);cursor:grab;transition:background .12s,opacity .12s}
.drag-item:last-child{border-bottom:none}
.drag-item:hover{background:var(--tblr-bg-surface-secondary)}
.drag-item.dragging{opacity:.45}
.drag-item.drag-over{background:var(--oc-accent-soft);box-shadow:inset 0 2px 0 var(--oc-accent)}
.drag-handle{color:var(--tblr-muted);cursor:grab;touch-action:none;display:inline-flex}
.prio-num{width:26px;height:26px;border-radius:5px;font-size:12px;font-weight:700;font-variant-numeric:tabular-nums;display:inline-flex;align-items:center;justify-content:center;flex:none;background:var(--tblr-bg-surface-tertiary);color:var(--tblr-secondary-color);border:1px solid var(--tblr-border-color)}
.drag-item:first-child .prio-num{background:var(--oc-accent);color:#fff;border-color:var(--oc-accent)}
.reorder-btns{display:flex;gap:4px;flex:none}
.reorder-btn{width:30px;height:30px;border:1px solid var(--tblr-border-color);background:var(--tblr-bg-surface);color:var(--tblr-secondary-color);border-radius:5px;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;padding:0}
.reorder-btn:hover:not(:disabled){background:var(--oc-accent-soft);border-color:var(--oc-accent-border);color:var(--oc-accent-ink)}
.reorder-btn:disabled{opacity:.3;cursor:default}
.oc-modal{display:none;position:fixed;inset:0;z-index:1060;background:rgba(28,25,23,.55);align-items:center;justify-content:center;padding:18px}
.oc-modal.show{display:flex}
.oc-modal-box{background:var(--tblr-bg-surface);border:1px solid var(--tblr-border-color);border-radius:8px;padding:22px;max-width:360px;width:100%;text-align:center;box-shadow:0 16px 40px rgba(0,0,0,.18)}
.oc-modal-box img{width:200px;height:200px;background:#fff;border:1px solid var(--tblr-border-color);border-radius:6px;padding:8px}
.oc-modal-box code{display:block;background:var(--tblr-bg-surface-secondary);border:1px solid var(--tblr-border-color);border-radius:6px;padding:8px;margin:12px 0;font-size:12px;word-break:break-all}
#toast{position:fixed;right:20px;bottom:20px;z-index:1080;max-width:min(380px,calc(100vw - 32px));background:#1c1917;color:#fafaf9;border-radius:7px;padding:12px 40px 12px 14px;font-size:13px;box-shadow:0 14px 34px rgba(0,0,0,.22);transform:translateY(16px);opacity:0;pointer-events:none;transition:transform .2s ease,opacity .2s ease}
[data-bs-theme="dark"] #toast{background:#f4f4f5;color:#18181b}
#toast.show{transform:translateY(0);opacity:1;pointer-events:auto}
#toast button{position:absolute;right:8px;top:50%;transform:translateY(-50%);background:none;border:none;color:inherit;opacity:.75;cursor:pointer;padding:6px;line-height:1}
.oc-footer{margin-top:auto;padding:14px 28px;border-top:1px solid var(--tblr-border-color);display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;font-size:12px;color:var(--tblr-muted);background:var(--tblr-bg-surface)}
@media(max-width:991.98px){
  .oc-mobile-bar{display:flex}
  .oc-sidebar{position:fixed;left:0;top:0;bottom:0;transform:translateX(-100%);transition:transform .18s ease;width:264px!important}
  .oc-sidebar.open{transform:translateX(0)}
  .oc-collapse-btn{display:none}
  .oc-header{padding:14px 16px 0}
  .oc-datagrid{grid-template-columns:repeat(2,minmax(0,1fr));margin:0 -16px}
  .oc-dg-item{padding:10px 16px;border-bottom:1px solid var(--tblr-border-color)}
  .oc-dg-item:nth-child(2n){border-right:none}.oc-dg-item:nth-last-child(-n+2){border-bottom:none}
  .oc-body{padding:16px 16px 28px}.oc-footer{padding:12px 16px}.oc-search-box{max-width:none;min-width:100%}
}
</style>
"""

JS = """
let filter='all';
const TAB_ID=(()=>{try{let v=sessionStorage.getItem('ocd_tab');if(!v){v=(crypto.randomUUID?crypto.randomUUID():String(Date.now())+'-'+Math.random().toString(36).slice(2));sessionStorage.setItem('ocd_tab',v);}return v;}catch(e){return String(Date.now())+'-'+Math.random();}})();
let stale=false, _phoneTrigger=null, _drawerTrigger=null;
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
  document.documentElement.setAttribute('data-bs-theme',th);
  document.querySelectorAll('[data-theme-btn]').forEach(b=>b.classList.toggle('on',b.dataset.themeBtn===th));
}
(function applyTheme(){
  let th='light';
  try{th=localStorage.getItem('ocd_theme')||'light';}catch(e){}
  if(th!=='light'&&th!=='dark')th='light';
  setTheme(th);
})();
function setView(name){
  document.querySelectorAll('.oc-view').forEach(v=>v.classList.toggle('active',v.dataset.view===name));
  document.querySelectorAll('[data-nav]').forEach(b=>{
    const on=b.dataset.nav===name;b.classList.toggle('active',on);
    if(on)b.setAttribute('aria-current','page'); else b.removeAttribute('aria-current');
  });
  try{sessionStorage.setItem('ocd_view',name);}catch(e){}
  closeDrawer();
}
function toggleSidebar(){
  const sh=document.getElementById('ocShell'),btn=document.getElementById('collapseBtn');if(!sh)return;
  const col=sh.classList.toggle('collapsed');if(btn)btn.setAttribute('aria-expanded',String(!col));
  try{localStorage.setItem('ocd_collapsed',col?'1':'0');}catch(e){}
}
function openDrawer(trigger){_drawerTrigger=trigger||document.activeElement;document.getElementById('ocSidebar')?.classList.add('open');document.getElementById('ocBackdrop')?.classList.add('show');}
function closeDrawer(){
  const sb=document.getElementById('ocSidebar'),wasOpen=sb&&sb.classList.contains('open');
  sb?.classList.remove('open');document.getElementById('ocBackdrop')?.classList.remove('show');
  if(wasOpen&&_drawerTrigger&&_drawerTrigger.focus)_drawerTrigger.focus();
}
function showToast(text,sticky){
  const el=document.getElementById('toast'),txt=document.getElementById('toastText');if(!el||!text)return;
  if(txt)txt.textContent=text; else el.textContent=text;
  el.classList.add('show');clearTimeout(window._toastTimer);
  window._toastTimer=setTimeout(()=>el.classList.remove('show'),sticky?120000:7000);
}
(function restoreToast(){let text='';try{text=sessionStorage.getItem('ocd_toast')||'';sessionStorage.removeItem('ocd_toast');}catch(e){}if(text)setTimeout(()=>showToast(text),400);})();
function openPhone(trigger){_phoneTrigger=trigger||document.activeElement;const m=document.getElementById('phoneModal');if(m){m.classList.add('show');const b=m.querySelector('button');if(b)b.focus();}}
function closePhone(){const m=document.getElementById('phoneModal');if(m)m.classList.remove('show');if(_phoneTrigger&&_phoneTrigger.focus)_phoneTrigger.focus();}
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'){
    if(document.getElementById('phoneModal')?.classList.contains('show'))closePhone();
    if(document.getElementById('ocSidebar')?.classList.contains('open'))closeDrawer();
  }
});
function copyPhoneUrl(btn){
  const u=document.getElementById('phoneUrl')?.textContent||'';
  const done=()=>{const old=btn.textContent;btn.textContent=T.copied;setTimeout(()=>btn.textContent=old,1500);};
  if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(u).then(done).catch(()=>done()); else done();
}
function markStale(){
  if(stale)return; stale=true;try{window.open('','_self');window.close();}catch(e){}
  setTimeout(()=>{document.body.innerHTML='<div style="height:100vh;display:flex;align-items:center;justify-content:center;padding:20px;background:var(--tblr-body-bg);color:var(--tblr-body-color)"><div class="card" style="max-width:420px"><div class="card-body text-center p-4"><h2 class="h3 mb-2">'+T.stale_title+'</h2><p class="text-secondary mb-3">'+T.stale_desc+'</p><button class="btn btn-primary" onclick="window.close()">'+T.stale_close+'</button></div></div></div>';},300);
}
function ping(){fetch('/api/ping',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id:TAB_ID})}).then(r=>r.json()).then(d=>{if(!d.active){markStale();return;}setTimeout(ping,4000);}).catch(()=>setTimeout(ping,6000));}
function poll(){
  if(stale)return;
  fetch('/api/status?lang='+LANG).then(r=>r.json()).then(d=>{
    const t=document.getElementById('tstate'),b=document.getElementById('bar');
    if(d.running){
      if(t){t.style.color='var(--oc-accent-ink)';t.style.fontWeight='600';t.textContent=(d.note||'')+' — '+d.done+'/'+d.total+' — '+(d.current||'');}
      if(b)b.style.width=(d.total?(d.done/d.total*100):0)+'%';
    }else{
      if(t){t.style.color='';t.style.fontWeight='';t.textContent=d.note||(d.finished?(T.last_op+' '+d.finished):'');}
      if(b)b.style.width='0%';
      if(d.just_finished){try{sessionStorage.setItem('ocd_toast',d.note||'');}catch(e){}location.reload();}
    }
    setTimeout(poll,1500);
  }).catch(()=>setTimeout(poll,4000));
}
let extras={free:false,media:false};
function applyFilters(){
  const q=(document.getElementById('searchInput')?.value||'').trim().toLocaleLowerCase();
  document.querySelectorAll('tr[data-model-row]').forEach(r=>{
    const ok=(filter==='all'||r.dataset.kind===filter)&&(!extras.free||r.dataset.free==='1')&&(!extras.media||r.dataset.media==='1')&&(!q||(r.dataset.search||'').includes(q));
    r.style.display=ok?'':'none';
  });
  document.querySelectorAll('tr[data-chat-row]').forEach(r=>{r.style.display=(!q||(r.dataset.search||'').includes(q))?'':'none';});
  let anyProvider=false;
  document.querySelectorAll('[data-provider-card]').forEach(card=>{
    const show=[...card.querySelectorAll('tr[data-model-row]')].some(r=>r.style.display!=='none');
    card.style.display=show?'':'none';if(show)anyProvider=true;
  });
  const emptyEl=document.getElementById('filterEmptyState');
  if(emptyEl)emptyEl.style.display=(document.querySelectorAll('tr[data-model-row]').length>0&&!anyProvider)?'block':'none';
}
function resetFilters(){
  filter='all';extras={free:false,media:false};
  const s=document.getElementById('searchInput');if(s)s.value='';
  document.querySelectorAll('.oc-fbtn[data-f]').forEach(b=>b.classList.toggle('on',b.dataset.f==='all'));
  document.querySelectorAll('.oc-fbtn[data-extra]').forEach(b=>b.classList.remove('on'));
  applyFilters();
}
function setFilter(f){filter=f;document.querySelectorAll('.oc-fbtn[data-f]').forEach(b=>b.classList.toggle('on',b.dataset.f===f));applyFilters();}
function toggleExtra(btn,name){extras[name]=!extras[name];btn.classList.toggle('on',extras[name]);applyFilters();}
function initFilters(){if(document._ocdFilters)return;document._ocdFilters=true;document.getElementById('searchInput')?.addEventListener('input',applyFilters);applyFilters();}
function closeToast(){document.getElementById('toast')?.classList.remove('show');}
function post(url,body,cb){fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:body?JSON.stringify(body):'{}'}).then(r=>r.json()).then(()=>{if(cb)cb();});}
function toggleWatch(){post('/api/watch',{},()=>location.reload());}
function nextModel(){post('/api/next',{},()=>poll());}
function testOne(btn){const key=btn.dataset.key,name=btn.dataset.name||key;btn.disabled=true;btn.textContent=T.testing_btn||'Testing...';showToast((T.testing_toast||'{name}').replace('{name}',name),true);post('/api/testone',{key:key},()=>setTimeout(poll,600));}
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
      const items=[...list.querySelectorAll('.drag-item')],srcIdx=items.indexOf(dragSrc),dstIdx=items.indexOf(item);
      if(srcIdx<dstIdx)list.insertBefore(dragSrc,item.nextSibling);else list.insertBefore(dragSrc,item);renumber();
    });
  });
}
let touchSrc=null;
function initTouchDrag(){
  const list=document.getElementById('orderList');if(!list||document._ocdTouchDrag)return;document._ocdTouchDrag=true;
  list.querySelectorAll('.drag-handle').forEach(h=>{h.addEventListener('pointerdown',e=>{if(e.pointerType==='mouse')return;touchSrc=h.closest('.drag-item');if(!touchSrc)return;touchSrc.classList.add('dragging');e.preventDefault();});});
  document.addEventListener('pointermove',e=>{
    if(!touchSrc)return;e.preventDefault();
    const item=document.elementFromPoint(e.clientX,e.clientY)?.closest('.drag-item');
    if(item&&item!==touchSrc){const r=item.getBoundingClientRect();if(e.clientY<r.top+r.height/2)list.insertBefore(touchSrc,item);else list.insertBefore(touchSrc,item.nextSibling);}
  });
  const end=()=>{if(!touchSrc)return;touchSrc.classList.remove('dragging');touchSrc=null;renumber();};
  document.addEventListener('pointerup',end);document.addEventListener('pointercancel',end);
}
function moveItem(btn,dir){
  const list=document.getElementById('orderList'),item=btn.closest('.drag-item');if(!list||!item)return;
  const items=[...list.querySelectorAll('.drag-item')],i=items.indexOf(item),j=i+dir;
  if(i<0||j<0||j>=items.length)return;
  if(dir<0)list.insertBefore(item,items[j]);else list.insertBefore(item,items[j].nextSibling);renumber();
}
function renumber(){
  const list=document.getElementById('orderList');if(!list)return;
  const items=[...list.querySelectorAll('.drag-item')];
  items.forEach((it,i)=>{const n=it.querySelector('.prio-num');if(n)n.textContent=i+1;const u=it.querySelector('[data-move="-1"]'),d=it.querySelector('[data-move="1"]');if(u)u.disabled=i===0;if(d)d.disabled=i===items.length-1;});
}
function getOrder(){const list=document.getElementById('orderList');return list?[...list.querySelectorAll('.drag-item')].map(x=>x.dataset.key):[];}
function saveOrder(){const st=document.getElementById('orderStatus');post('/api/modelorder',{order:getOrder()},()=>{if(st)st.textContent=T.order_saved;setTimeout(()=>{if(st)st.textContent='';},2200);});}
function resetOrder(){const st=document.getElementById('orderStatus');post('/api/modelorder',{order:[]},()=>{if(st)st.textContent=T.order_default;setTimeout(()=>location.reload(),800);});}
document.addEventListener('DOMContentLoaded',()=>{
  initDrag();initTouchDrag();initFilters();
  try{
    if(localStorage.getItem('ocd_collapsed')==='1'){document.getElementById('ocShell')?.classList.add('collapsed');document.getElementById('collapseBtn')?.setAttribute('aria-expanded','false');}
    const v=sessionStorage.getItem('ocd_view');if(v&&['models','order','chats','history'].includes(v))setView(v);
  }catch(e){}
});
"""

ICO_COLLAPSE = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect width="18" height="18" x="3" y="3" rx="2"/><path d="M9 3v18"/><path d="m16 15-3-3 3-3"/></svg>'
ICO_CPU = '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect width="12" height="12" x="6" y="6" rx="1"/><path d="M9 1v5M15 1v5M9 18v5M15 18v5M1 9h5M1 15h5M18 9h5M18 15h5"/></svg>'
ICO_SORT = '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m3 9 4-4 4 4M7 5v14M21 15l-4 4-4-4M17 19V5"/></svg>'
ICO_CHAT = '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 14a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>'
ICO_HIST = '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/><path d="M12 7v5l4 2"/></svg>'
ICO_SUN = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/></svg>'
ICO_MOON = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/></svg>'
ICO_MENU = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16"/></svg>'
ICO_NEXT = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="me-1" aria-hidden="true"><polygon points="5 4 15 12 5 20 5 4"/><line x1="19" x2="19" y1="5" y2="19"/></svg>'
ICO_QR = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="me-1" aria-hidden="true"><rect width="5" height="5" x="3" y="3" rx="1"/><rect width="5" height="5" x="16" y="3" rx="1"/><rect width="5" height="5" x="3" y="16" rx="1"/><path d="M21 16h-3a2 2 0 0 0-2 2v3M21 21v.01M12 7v3a2 2 0 0 1-2 2H7"/></svg>'
ICO_SEARCH = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>'
ICO_GRIP = '<svg width="14" height="14" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><circle cx="5.5" cy="3.5" r="1.2"/><circle cx="10.5" cy="3.5" r="1.2"/><circle cx="5.5" cy="8" r="1.2"/><circle cx="10.5" cy="8" r="1.2"/><circle cx="5.5" cy="12.5" r="1.2"/><circle cx="10.5" cy="12.5" r="1.2"/></svg>'
ICO_UP = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m18 15-6-6-6 6"/></svg>'
ICO_DOWN = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>'
ICO_TG = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" class="me-1" aria-hidden="true"><path d="m15 10-4 4 6 6 4-16-18 7 4 2 2 6 3-4"/></svg>'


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
        failovers = list(state["failovers"])[-10:]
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
    for pid, mlist in grouped.items():
        rows = ""
        for m in mlist:
            key = mkey(m)
            r = results.get(key)
            if not r:
                cell = f'<span class="oc-status info"><span class="sdot"></span>{tr(lang, "untested_badge")}</span>'
                kind = "untested"
            else:
                kind = r.get("kind", "other")
                cls = "ok" if kind == "ok" else ("warn" if kind == "quota" else "bad")
                lbl = clean_label(r.get("label", "")) or tr(lang, "untested_badge")
                cell = f'<span class="oc-status {cls}"><span class="sdot"></span>{esc(lbl)}</span>'
                if r.get("detail"):
                    cell += f'<div class="text-secondary small mt-1" style="max-width:340px">{esc(r["detail"])}</div>'
                if r.get("reset"):
                    cell += f'<div class="small mt-1" style="color:#b45309;font-weight:500">{esc(r["reset"])}</div>'
                if r.get("tested"):
                    cell += f'<div class="text-muted font-mono" style="font-size:11px;margin-top:2px">{esc(r["tested"])}</div>'
            counts[kind] = counts.get(kind, 0) + 1
            free_bool = not m.get("cost") or all(
                (c.get("input", 0) == 0 and c.get("output", 0) == 0) for c in m.get("cost", []))
            free = tr(lang, "free") if free_bool else tr(lang, "paid")
            media_bool = supports_media(m)
            blob = esc(f"{m.get('name', '')} {m.get('id', '')} {provider_label(pid)}".lower())
            winner_badge = f' <span class="badge ms-1" style="background:var(--oc-accent-soft);color:var(--oc-accent-ink);border:1px solid var(--oc-accent-border)">{tr(lang, "active_winner")}</span>' if key == winner else ""
            sc = score_for(m)
            bar_color = "#16a34a" if sc >= 85 else ("#ea580c" if sc >= 70 else "#a8a29e")
            rows += f"""
            <tr data-kind="{kind}" data-model-row="1" data-free="{1 if free_bool else 0}" data-media="{1 if media_bool else 0}" data-search="{blob}">
              <td>
                <div class="fw-semibold">{esc(m.get('name'))}{winner_badge}</div>
                <div class="text-muted font-mono" style="font-size:11.5px">{esc(m.get('id'))}</div>
              </td>
              <td class="text-secondary">{free}</td>
              <td>
                <div class="oc-score-cell" title="{esc(tr(lang, 'score_note'))}">
                  <span class="oc-score-num">{sc}</span>
                  <div class="oc-score-bar"><span style="width:{sc}%;background:{bar_color}"></span></div>
                </div>
              </td>
              <td>{cell}</td>
              <td class="text-end">
                <button class="btn btn-sm btn-outline-secondary" data-key="{esc(key)}" data-name="{esc(m.get('name') or m.get('id') or key)}" onclick="testOne(this)">{tr(lang, "try_btn")}</button>
              </td>
            </tr>"""
        cards += f"""
        <div class="card mb-3" data-provider-card="1">
          <div class="card-header d-flex justify-content-between align-items-center">
            <h2 class="card-title">{esc(provider_label(pid))}</h2>
            <span class="text-muted small fw-semibold">{tr(lang, "models_n", n=len(mlist))}</span>
          </div>
          <div class="table-responsive">
            <table class="table table-vcenter table-hover card-table mb-0">
              <thead><tr><th>{tr(lang, "col_model")}</th><th>{tr(lang, "col_cost")}</th><th>{tr(lang, "col_score")}</th><th>{tr(lang, "col_result")}</th><th class="text-end">{tr(lang, "col_action")}</th></tr></thead>
              <tbody>{rows}</tbody>
            </table>
          </div>
        </div>"""

    if not api_ok:
        cards = f"""
        <div class="alert alert-danger d-flex align-items-center justify-content-between" role="alert">
          <div>{tr(lang, "api_fail")}</div>
          <button class="btn btn-sm btn-outline-danger" onclick="location.reload()">{tr(lang, "api_retry")}</button>
        </div>"""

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
        sc = score_for(m)
        pname = provider_label(m.get("providerID", ""))
        alt = alt_counts.get(mid, 1) - 1
        alt_txt = f' · {esc(tr(lang, "backup", n=alt))}' if alt > 0 else ""
        bar_color = "#16a34a" if sc >= 85 else ("#ea580c" if sc >= 70 else "#a8a29e")
        order_items += f"""
        <div class="drag-item" draggable="true" data-key="{esc(mid)}" data-idx="{i}">
          <span class="drag-handle" aria-hidden="true">{ICO_GRIP}</span>
          <span class="prio-num">{i + 1}</span>
          <div class="flex-fill" style="min-width:0">
            <div class="fw-semibold text-truncate">{esc(m.get('name', mid))}</div>
            <div class="text-muted small"><span class="font-mono">{esc(mid)}</span> · {esc(pname)}{alt_txt}</div>
          </div>
          <div class="oc-score-cell d-none d-sm-flex" title="{esc(tr(lang, 'score_note'))}">
            <span class="oc-score-num">{sc}</span>
            <div class="oc-score-bar"><span style="width:{sc}%;background:{bar_color}"></span></div>
          </div>
          <span class="reorder-btns">
            <button class="reorder-btn" data-move="-1" aria-label="{esc(tr(lang, 'move_up'))}" title="{esc(tr(lang, 'move_up'))}" onclick="moveItem(this,-1)" {'disabled' if i == 0 else ''}>{ICO_UP}</button>
            <button class="reorder-btn" data-move="1" aria-label="{esc(tr(lang, 'move_down'))}" title="{esc(tr(lang, 'move_down'))}" onclick="moveItem(this,1)" {'disabled' if i == last_idx else ''}>{ICO_DOWN}</button>
          </span>
        </div>"""
    if not order_items:
        order_items = f'<div class="empty py-5"><p class="empty-subtitle text-secondary">{tr(lang, "no_model")}</p></div>'

    sess_rows = ""
    for s in sorted(recent, key=lambda x: (x.get("time") or {}).get("viewed")
                    or (x.get("time") or {}).get("updated") or 0, reverse=True):
        m = s.get("model") or {}
        mk = refkey(m)
        mname = names.get(mk, m.get("id", "—"))
        is_primary = primary and s.get("id") == primary.get("id")
        mark = f' <span class="badge ms-1" style="background:var(--oc-accent-soft);color:var(--oc-accent-ink);border:1px solid var(--oc-accent-border)">{tr(lang, "open_badge")}</span>' if is_primary else ""
        raw_title = (s.get('title') or tr(lang, 'untitled'))[:64]
        blob = esc(f"{raw_title} {mname}".lower())
        sess_rows += f"""<tr data-chat-row="1" data-search="{blob}">
          <td class="fw-semibold">{esc(raw_title)}{mark}</td>
          <td class="font-mono small text-secondary">{esc(mname)}</td>
          <td class="text-muted font-mono small">{fmt_ms((s.get('time') or {}).get('updated'))}</td>
        </tr>"""

    if failovers:
        hist_items = "".join(
            f'<div class="list-group-item d-flex flex-wrap align-items-center justify-content-between gap-2">'
            f'<div><span class="fw-semibold">{esc(f.get("session", ""))}</span>'
            f'<div class="small text-secondary mt-1">{esc(names.get(f.get("from"), f.get("from")))} '
            f'→ <strong style="color:#15803d">{esc(names.get(f.get("to"), f.get("to")))}</strong> '
            f'<span class="text-muted">({esc(clean_label(str(f.get("reason", ""))[:80]))})</span></div></div>'
            f'<span class="font-mono small text-muted">{esc(f["time"])}</span></div>'
            for f in reversed(failovers))
        hist_body = f'<div class="list-group list-group-flush">{hist_items}</div>'
    else:
        hist_body = f'<div class="card-body text-secondary small">{tr(lang, "timeline_empty")}</div>'

    qerr = db_quota_errors()
    if qerr:
        q_items = "".join(
            f'<div class="list-group-item"><span class="oc-status bad me-2"><span class="sdot"></span>HTTP {int(e["status"])}</span>'
            f'<span class="small">{esc(e["message"])}</span>'
            f'{("<div class=small style=color:#b45309;margin-top:4px>" + esc(e["reset"]) + "</div>") if e["reset"] else ""}</div>'
            for e in qerr[:12])
        q_body = f'<div class="list-group list-group-flush">{q_items}</div>'
    else:
        q_body = f'<div class="card-body text-secondary small">{tr(lang, "quota_empty")}</div>'

    watch_status = (f'<span class="oc-status ok"><span class="sdot"></span>{tr(lang, "watch_active_badge")}</span>'
                    if watching else
                    f'<span class="oc-status info"><span class="sdot"></span>{tr(lang, "watch_off_badge")}</span>')
    watch_btn = tr(lang, "watch_off") if watching else tr(lang, "watch_on")
    note_text = clean_label(localize_note(note, lang)) or tr(lang, "idle_note")
    last_switch = esc((failovers[-1].get("time") if failovers else "") or tr(lang, "no_switch"))
    qr_ok = qr_png(lan_url()) is not None
    phone_btn = (f'<button class="btn btn-sm btn-outline-secondary" onclick="openPhone(this)">{ICO_QR}{tr(lang, "phone_open")}</button>'
                 if qr_ok else "")
    js_strings = {k: tr(lang, k) for k in ("stale_title", "stale_desc", "stale_close",
                                           "last_op", "order_saved", "order_default", "close", "copied",
                                           "testing_btn", "testing_toast")}

    html = f"""<!DOCTYPE html><html lang="{lang}" data-bs-theme="light"><head><meta charset="UTF-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <meta name="theme-color" content="#ea580c">
    <link rel="manifest" href="/manifest.webmanifest">
    <title>{tr(lang, "title")}</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600;700&display=swap">
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@tabler/core@1.2.0/dist/css/tabler.min.css">
    {CSS}
    </head>
    <body>
    <div id="ocShell" class="oc-shell">
      <div id="ocBackdrop" class="oc-backdrop" onclick="closeDrawer()"></div>
      <aside id="ocSidebar" class="oc-sidebar" aria-label="Sidebar Navigation">
        <div class="oc-brand-row">
          <a class="oc-brand" href="#models" onclick="event.preventDefault();setView('models')">
            <span class="oc-brand-mark" aria-hidden="true">OC</span>
            <span class="oc-brand-text">
              <span class="oc-brand-name">{tr(lang, "brand")}</span>
              <span class="oc-brand-sub">{tr(lang, "brand_sub")}</span>
            </span>
          </a>
          <button id="collapseBtn" class="oc-collapse-btn" aria-expanded="true" aria-label="{esc(tr(lang, 'collapse_sidebar'))}" title="{esc(tr(lang, 'collapse_sidebar'))}" onclick="toggleSidebar()">
            {ICO_COLLAPSE}
          </button>
        </div>

        <nav class="oc-nav" aria-label="Primary">
          <div class="oc-nav-group-title">{tr(lang, "nav_group_ops")}</div>
          <button class="oc-nav-btn active" data-nav="models" aria-current="page" title="{esc(tr(lang, 'nav_models'))}" onclick="setView('models')">
            {ICO_CPU}
            <span class="oc-nav-label">{tr(lang, "nav_models")}</span>
            <span class="oc-nav-count">{len(models)}</span>
          </button>
          <button class="oc-nav-btn" data-nav="order" title="{esc(tr(lang, 'nav_order'))}" onclick="setView('order')">
            {ICO_SORT}
            <span class="oc-nav-label">{tr(lang, "nav_order")}</span>
          </button>
          <button class="oc-nav-btn" data-nav="chats" title="{esc(tr(lang, 'nav_chats'))}" onclick="setView('chats')">
            {ICO_CHAT}
            <span class="oc-nav-label">{tr(lang, "nav_chats")}</span>
            <span class="oc-nav-count">{len(recent)}</span>
          </button>
          <button class="oc-nav-btn" data-nav="history" title="{esc(tr(lang, 'nav_history'))}" onclick="setView('history')">
            {ICO_HIST}
            <span class="oc-nav-label">{tr(lang, "nav_history")}</span>
            <span class="oc-nav-count">{len(failovers)}</span>
          </button>
        </nav>

        <div class="oc-side-foot">
          <div class="oc-side-foot-full">
            <div class="oc-watch-row mb-2">
              <span>{tr(lang, "watch_label")}</span>
              <label class="form-check form-switch m-0">
                <input class="form-check-input" type="checkbox" {'checked' if watching else ''} onchange="toggleWatch()" aria-label="{esc(tr(lang, 'watch_label'))}">
              </label>
            </div>
            <div class="oc-util-row">
              <div class="oc-seg" role="group" aria-label="Language">
                <a class="{'on' if lang == 'tr' else ''}" href="?lang=tr" onclick="setLang('tr')">TR</a>
                <a class="{'on' if lang == 'en' else ''}" href="?lang=en" onclick="setLang('en')">EN</a>
              </div>
              <div class="oc-seg" role="group" aria-label="Theme">
                <button data-theme-btn="light" class="on" aria-label="{esc(tr(lang, 'theme_light'))}" title="{esc(tr(lang, 'theme_light'))}" onclick="setTheme('light')">{ICO_SUN}</button>
                <button data-theme-btn="dark" aria-label="{esc(tr(lang, 'theme_dark'))}" title="{esc(tr(lang, 'theme_dark'))}" onclick="setTheme('dark')">{ICO_MOON}</button>
              </div>
            </div>
          </div>
        </div>
      </aside>

      <div class="oc-main">
        <div class="oc-mobile-bar">
          <button class="btn btn-sm btn-outline-secondary" aria-label="{esc(tr(lang, 'open_menu'))}" onclick="openDrawer(this)">{ICO_MENU}</button>
          <span class="fw-bold">{tr(lang, "brand")} {tr(lang, "brand_sub")}</span>
          <div class="oc-seg" role="group" aria-label="Theme">
            <button data-theme-btn="light" class="on" aria-label="{esc(tr(lang, 'theme_light'))}" onclick="setTheme('light')">{ICO_SUN}</button>
            <button data-theme-btn="dark" aria-label="{esc(tr(lang, 'theme_dark'))}" onclick="setTheme('dark')">{ICO_MOON}</button>
          </div>
        </div>

        <header class="oc-header">
          <div class="oc-header-top">
            <div>
              <h1>{tr(lang, "h1")}</h1>
              <div class="oc-header-sub">
                {watch_status}
                <span>{tr(lang, "open_chat")}: <strong class="font-mono">{esc(active_name)}</strong></span>
                <span class="text-muted">{tr(lang, "last_check")}: {esc(wcheck or '—')}{(' · ' + esc(werror)) if werror else ''}</span>
                <span id="tstate" class="text-muted">{esc(note_text)}</span>
              </div>
            </div>
            <div class="d-flex align-items-center gap-2 flex-wrap">
              <button class="btn btn-primary btn-sm" onclick="nextModel()">{ICO_NEXT}{tr(lang, "next_model")}</button>
              <button class="btn btn-outline-secondary btn-sm" onclick="toggleWatch()">{watch_btn}</button>
              <button class="btn btn-outline-danger btn-sm" onclick="stopTest()">{tr(lang, "stop")}</button>
              {phone_btn}
            </div>
          </div>
          <div class="oc-datagrid">
            <div class="oc-dg-item">
              <div class="oc-dg-title">{tr(lang, "kpi_working")}</div>
              <div class="oc-dg-val">{counts.get('ok',0)}<span class="denom">/{len(models)}</span></div>
            </div>
            <div class="oc-dg-item">
              <div class="oc-dg-title">{tr(lang, "kpi_quota")}</div>
              <div class="oc-dg-val">{counts.get('quota',0)}</div>
            </div>
            <div class="oc-dg-item">
              <div class="oc-dg-title">{tr(lang, "kpi_chats")}</div>
              <div class="oc-dg-val">{len(recent)}</div>
            </div>
            <div class="oc-dg-item">
              <div class="oc-dg-title">{tr(lang, "kpi_last_switch")}</div>
              <div class="oc-dg-val sm font-mono">{last_switch}</div>
            </div>
          </div>
          <div class="oc-progress-bar-wrap"><div id="bar" class="oc-progress-fill"></div></div>
        </header>

        <main class="oc-body">
          <section class="oc-view active" data-view="models">
            <div class="oc-filter-bar">
              <div class="oc-filter-pills">
                <button class="oc-fbtn on" data-f="all" onclick="setFilter('all')">{tr(lang, "f_all")} ({len(models)})</button>
                <button class="oc-fbtn" data-f="ok" onclick="setFilter('ok')">{tr(lang, "f_ok")} ({counts.get('ok',0)})</button>
                <button class="oc-fbtn" data-f="quota" onclick="setFilter('quota')">{tr(lang, "f_quota")} ({counts.get('quota',0)})</button>
                <button class="oc-fbtn" data-f="other" onclick="setFilter('other')">{tr(lang, "f_other")} ({counts.get('other',0)})</button>
                <button class="oc-fbtn" data-f="untested" onclick="setFilter('untested')">{tr(lang, "f_untested")} ({counts.get('untested',0)})</button>
                <span class="oc-fsep" aria-hidden="true"></span>
                <button class="oc-fbtn" data-extra="free" onclick="toggleExtra(this,'free')">{tr(lang, "f_free")}</button>
                <button class="oc-fbtn" data-extra="media" onclick="toggleExtra(this,'media')">{tr(lang, "f_media")}</button>
              </div>
              <div class="input-icon oc-search-box">
                <span class="input-icon-addon">{ICO_SEARCH}</span>
                <input id="searchInput" class="form-control form-control-sm" type="search" placeholder="{esc(tr(lang, 'search_placeholder'))}" aria-label="{esc(tr(lang, 'search_placeholder'))}">
              </div>
            </div>
            {cards}
            <div id="filterEmptyState" class="card" style="display:none">
              <div class="empty py-4">
                <p class="empty-subtitle text-secondary mb-3">{tr(lang, "filter_empty")}</p>
                <button class="btn btn-sm btn-outline-secondary" onclick="resetFilters()">{tr(lang, "filter_reset")}</button>
              </div>
            </div>
          </section>

          <section class="oc-view" data-view="order">
            <div class="card">
              <div class="card-header d-flex justify-content-between align-items-center flex-wrap gap-2">
                <div>
                  <h2 class="card-title">{tr(lang, "order_title")}</h2>
                  <div class="text-secondary small mt-1">{tr(lang, "order_desc")}</div>
                </div>
                <div class="d-flex align-items-center gap-2">
                  <span id="orderStatus" class="small fw-semibold" style="color:#15803d" role="status" aria-live="polite"></span>
                  <button class="btn btn-primary btn-sm" onclick="saveOrder()">{tr(lang, "save_order")}</button>
                  <button class="btn btn-outline-secondary btn-sm" onclick="resetOrder()">{tr(lang, "reset_order")}</button>
                </div>
              </div>
              <div id="orderList">{order_items}</div>
            </div>
          </section>

          <section class="oc-view" data-view="chats">
            <div class="card">
              <div class="card-header d-flex justify-content-between align-items-center">
                <h2 class="card-title">{tr(lang, "sessions_title")}</h2>
                <span class="text-muted small fw-semibold">{tr(lang, "sessions_badge", n=len(recent))}</span>
              </div>
              <div class="table-responsive">
                <table class="table table-vcenter table-hover card-table mb-0">
                  <thead><tr><th>{tr(lang, "col_chat")}</th><th>{tr(lang, "col_active_model")}</th><th>{tr(lang, "col_last_activity")}</th></tr></thead>
                  <tbody>{sess_rows or f'<tr><td colspan="3" class="text-center text-secondary py-4">{tr(lang, "no_chat")}</td></tr>'}</tbody>
                </table>
              </div>
            </div>
          </section>

          <section class="oc-view" data-view="history">
            <div class="row g-3">
              <div class="col-lg-7">
                <div class="card">
                  <div class="card-header d-flex justify-content-between align-items-center">
                    <h2 class="card-title">{tr(lang, "hist_title")}</h2>
                    <span class="text-muted small fw-semibold">{len(failovers)}</span>
                  </div>
                  {hist_body}
                </div>
              </div>
              <div class="col-lg-5">
                <div class="card">
                  <div class="card-header d-flex justify-content-between align-items-center">
                    <h2 class="card-title">{tr(lang, "quota_hist")}</h2>
                    <span class="text-muted small fw-semibold">{len(qerr)}</span>
                  </div>
                  {q_body}
                </div>
              </div>
            </div>
          </section>
        </main>

        <footer class="oc-footer">
          <span>{tr(lang, "footer", models=len(models), providers=len(grouped), ok=counts.get('ok',0), quota=counts.get('quota',0), chats=len(recent))} · {tr(lang, "no_api_before_error")}</span>
          <a class="btn btn-sm btn-outline-secondary" href="{TELEGRAM_URL}" target="_blank" rel="noopener">{ICO_TG}{tr(lang, "telegram")}</a>
        </footer>
      </div>
    </div>

    <div id="phoneModal" class="oc-modal" role="dialog" aria-modal="true" aria-labelledby="phoneModalTitle" onclick="if(event.target===this)closePhone()">
      <div class="oc-modal-box">
        <h2 id="phoneModalTitle" class="h3 mb-1">{tr(lang, "phone_title")}</h2>
        <p class="text-secondary small mb-3">{tr(lang, "phone_hint")}</p>
        <img src="/qr.png" width="200" height="200" alt="QR">
        <code id="phoneUrl">{esc(lan_url())}</code>
        <div class="d-flex gap-2 justify-content-center">
          <button class="btn btn-primary btn-sm" onclick="copyPhoneUrl(this)">{tr(lang, "copy")}</button>
          <button class="btn btn-outline-secondary btn-sm" onclick="closePhone()">{tr(lang, "close")}</button>
        </div>
      </div>
    </div>
    <div id="toast" role="status" aria-live="polite"><span id="toastText"></span><button onclick="closeToast()" aria-label="{esc(tr(lang, 'close'))}">✕</button></div>
    <script>const LANG={json.dumps(lang)};const T={json.dumps(js_strings, ensure_ascii=False)};</script>
    <script>{JS}</script>
    <script defer src="https://cdn.jsdelivr.net/npm/@tabler/core@1.2.0/dist/js/tabler.min.js"></script>
    </body></html>"""
    return html.encode("utf-8")
