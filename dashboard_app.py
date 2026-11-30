"""Tek dosya Windows uygulamasinin giris noktasi.

Bu dosya sadece PyInstaller icindir. Normal kullanimda opencode_dashboard.py
calistirilmaya devam eder. EXE her zaman LAN modunda acilir ve tarayiciyi
kendisi baslatir; kullanici kurulum yapmaz.
"""
import sys

# EXE icin varsayilan: LAN erisimi acik + tarayici otomatik acilsin.
sys.argv = [sys.argv[0], "--lan"]

import opencode_dashboard  # noqa: E402  (argv ustte ayarlanmali)

opencode_dashboard.main()
