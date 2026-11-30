"""Tek dosya Windows uygulamasinin giris noktasi.

Bu dosya sadece PyInstaller icindir. Normal kullanimda opencode_dashboard.py
calistirilmaya devam eder. EXE her zaman LAN modunda acilir, tarayiciyi
kendisi baslatir ve OpenCode masaustu uygulamasi kapaliysa onu da acar.
Kullanicinin Python veya komut satiri kurmasina gerek yoktur.
"""
import os
import subprocess
import sys

# EXE icin varsayilan: LAN erisimi acik + tarayici otomatik acilsin.
sys.argv = [sys.argv[0], "--lan"]


def ensure_opencode_running():
    """OpenCode zaten acik degilse masaustu uygulamasini baslat (sessiz)."""
    exe = os.path.join(os.environ.get("LOCALAPPDATA", ""),
                       "Programs", "ai.opencode.desktop", "OpenCode.exe")
    if not os.path.exists(exe):
        return
    try:
        out = subprocess.run(
            ["tasklist", "/FI", "IMAGENAME eq OpenCode.exe"],
            capture_output=True, text=True, timeout=6,
        ).stdout.lower()
        if "opencode.exe" not in out:
            flags = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(
                subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
            subprocess.Popen([exe], creationflags=flags)
    except Exception:
        pass


ensure_opencode_running()

import opencode_dashboard  # noqa: E402  (argv ustte ayarlanmali)

opencode_dashboard.main()
