"""Bütün kadranları yeniden üretir. Çalıştır: python uret.py [en]   (en: İngilizce sürüm)"""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
if "en" in sys.argv[1:]: os.environ["DIL"] = "en"
os.chdir(os.path.dirname(os.path.abspath(__file__)))
ISLER = [["kadran_meridyen.py"], ["kadran_kobalt.py"], ["kadran_kokpit.py"], ["kadran_kokpit.py", "gece"]] + \
        [["kadran_hareketli.py", a] for a in ("kasif", "girdap", "safak", "nabiz", "poyraz")] + [["kadran_set.py", a] for a in ("pilot", "saha", "yorunge")]
with ThreadPoolExecutor(4) as h: kodlar = list(h.map(lambda i: subprocess.run([sys.executable, "-X", "utf8", *i]).returncode, ISLER))
sys.exit(any(kodlar))
