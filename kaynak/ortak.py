"""Hareketli kadranlarin ortak parcalari: acik lisansli yazi tipi, dogal dokular, yildiz ve goz kirpma kareleri, paketleme.
Hareket iki yolla yapilir: saniye ibresine baglanan katman dakikada bir tur doner; saniyenin birler basamagina
baglanan 10 karelik liste her saniye bir kare ilerler ve basa sarar."""
import math, os, random, sys, zipfile
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
import kadran_uret as k, kadran_kokpit as kk, kadran_set as ks
from kadran_uret import yazi, N, S
from kadran_kokpit import C, simge, yay_im, kis, HAVALAR
from kadran_set import Yapi, takim, ilk, buyuk, isin

YOL = os.path.dirname(os.path.abspath(__file__)); G = (0, 0, 0, 0)
GUN3 = ("PZT", "SAL", "ÇAR", "PER", "CUM", "CMT", "PAZ"); AY3 = "OCA ŞUB MAR NİS MAY HAZ TEM AĞU EYL EKİ KAS ARA".split()

def font(boy, kalin=400, en=100):
    f = ImageFont.truetype(os.path.join(YOL, "yazi_tipi", "RobotoFlex-Regular.ttf"), boy * S)
    f.set_variation_by_axes([max(8, min(144, boy)), kalin, 0, en] + [a["default"] for a in f.get_variation_axes()[4:]]); return f
k.font = kk.font = ks.font = font                 # ortak parcalar da ayni yazi tipini kullansin

# ---------- doku ----------
def gurultu(tohum, w=N, h=N, kaba=4, kat=6, oran=.55):
    r = np.random.default_rng(tohum); t = np.zeros((h, w)); g = top = 1.0; top = 0
    for i in range(kat):
        n = kaba * 2 ** i; a = Image.fromarray(r.random((n + 1, n + 1)).astype("f4")).resize((w, h), Image.BICUBIC)
        t += np.asarray(a) * g; top += g; g *= oran
    t /= top; return np.clip((t - t.min()) / (t.max() - t.min()), 0, 1)

def renk(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
def rampa(t, *duraklar):
    """t: 0..1 dizi; duraklar: (konum, "#renk")"""
    p = [d[0] for d in duraklar]; r = np.array([renk(d[1]) for d in duraklar]); return np.stack([np.interp(t, p, r[:, i]) for i in range(3)], -1)
def resme(a, alfa=None, adim=4):
    a = (np.clip(a, 0, 255) // adim * adim).astype("u1")
    if alfa is not None: a = np.dstack([a, np.clip(alfa * 255, 0, 255).astype("u1") // adim * adim])
    return Image.fromarray(a, "RGB" if alfa is None else "RGBA").convert("RGBA")
def izgara(w=N, h=N, cx=None, cy=None):
    y, x = np.mgrid[0:h, 0:w].astype(float); x -= w / 2 - .5 if cx is None else cx; y -= h / 2 - .5 if cy is None else cy; return x, y, np.hypot(x, y)

def ciz(w, h, boya):
    im = Image.new("RGBA", (w * S, h * S)); boya(ImageDraw.Draw(im)); return im.resize((w, h), Image.LANCZOS)
def parla(im, r, guc=1.0):
    """Cizimin arkasina yumusak isik ekler."""
    p = Image.new("RGBA", (im.width, im.height)); p.paste(im, (0, 0)); b = p.filter(ImageFilter.GaussianBlur(r)); a = b.getchannel("A").point(lambda v: min(255, int(v * guc)) & 0xFC); b.putalpha(a)
    b.alpha_composite(im); return b

# ---------- yildizlar ----------
def yildizlar(tohum, n, uygun):
    q = random.Random(tohum); o = []
    while len(o) < n:
        x, y = q.uniform(12, N - 12), q.uniform(12, N - 12)
        if math.hypot(x - C, y - C) < 222 and uygun(x, y): o.append((x, y, q.random()))
    return o
def yildiz_zemin(d, liste, ton=(230, 232, 240)):
    for x, y, p in liste:
        r = .5 + p ** 4 * .9; v = .25 + p * .55; d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=tuple(int(c * v) for c in ton))
def kirpma(liste, renk_="#FFFFFF", ek=None):
    """10 kare: parlak yildizlar sirayla acilip soner. ek(kare_no, cizim) baska hareketleri ayni karelere cizer."""
    o = []; parlak = sorted(liste, key=lambda s: -s[2])[:max(10, len(liste) // 4)]
    for i in range(10):
        def boya(d):
            for j, (x, y, p) in enumerate(parlak):
                g = (0, .45, 1, .45)[min(3, (i - j * 3) % 10)] if (i - j * 3) % 10 < 4 else 0
                if not g: continue
                u, r = (2.5 + 4.5 * p) * g, .9 + .8 * g; c = tuple(int(v) for v in renk(renk_)) + (int(255 * (.4 + .6 * g)),)
                d.polygon([((x + a) * S, (y + b) * S) for a, b in ((0, -u), (.5, -.5), (u, 0), (.5, .5), (0, u), (-.5, .5), (-u, 0), (-.5, -.5))], fill=c); d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=c)
            if ek: ek(i, d)
        o.append(ciz(N, N, boya))
    return o

# ---------- yazi ve ibre ----------
def egri_yazi(tuval_, s, f, renk_, aci, r, ic=False):
    """Yaziyi cember uzerine yerlestirir; ic=True ise alt yarida okunacak yonde."""
    im = yazi(90, 30, s, f, renk_); buyuk_ = im.resize((360, 120), Image.LANCZOS).rotate(-aci + (180 if ic else 0), Image.BICUBIC, expand=True)
    im = buyuk_.resize((round(buyuk_.width / 4), round(buyuk_.height / 4)), Image.LANCZOS); x, y = C + r * math.sin(math.radians(aci)), C - r * math.cos(math.radians(aci))
    tuval_.alpha_composite(im, (round(x - im.width / 2), round(y - im.height / 2)))
def cubuk(w, boy, kuyruk, *parca):
    """Ibre: parcalar (yarim en, bastan, sona, renk[, yuvarlak]); uzaklik uctan olculur."""
    def boya(d):
        for e, y0, y1, r, *q in parca: d.rounded_rectangle([(w / 2 - e) * S, y0 * S, (w / 2 + e) * S, y1 * S], (q[0] if q else e) * S, fill=r)
    return ciz(w, boy + kuyruk, boya)
def saat_ibresi(y, sa, dk, sn=None, aod=0):
    for h, v in ((sa, kk.IBRE_SA), (dk, kk.IBRE_DK), (sn, kk.IBRE_SN)):
        if h: im, boy = h; y.ibre(im, im.width // 2, boy, v, aod)
def tarih_kisa(y, x, yer, f, r1, r2, w, h, aod=0, ay_w=50, hf_w=50):
    """PER 24 ARA; x: yazi blogunun ortasi"""
    x -= (hf_w + 2 * w + ay_w + 12) // 2
    y.liste(ilk([yazi(hf_w, h, s, f, r1) for s in GUN3]), x, yer, k.HAFTA, aod); g = takim(f, w, h, r2)
    y.liste(g[:4], x + hf_w + 6, yer, k.GUN1, aod); y.liste(g, x + hf_w + 6 + w, yer, k.GUN2, aod)
    y.liste(ilk([yazi(ay_w, h, s, f, r1) for s in AY3]), x + hf_w + 12 + 2 * w, yer, k.AY, aod)
def pil_serit(y, x, yer, w, h, dolu, bos, aod=0): y.liste(kk.pil_cubuklari(w, h, dolu, bos), x - w // 2, yer, kk.PIL_KADEME, aod)

# ---------- paket, denetim, onizleme ----------
def uret(kod, ad, kur, vitrin_saat=(10, 9, 36)):
    kod, ad = k.kodu(kod, ad), k.adi(ad); dosya = kod + ".hwt"; siyah = Image.new("RGBA", (N, N), "black"); vitrin = kk.ornek(*vitrin_saat, 24, 12, 4, 85, 72, 7204, 412, 9, 0)
    kapak = kk.benzet(kur(siyah, siyah.resize((250, 250))), vitrin)
    m = Image.new("L", (N * 2, N * 2), 0); ImageDraw.Draw(m).ellipse([0, 0, N * 2 - 1, N * 2 - 1], fill=255); m = m.resize((N, N), Image.LANCZOS)
    kapak.putalpha(m); ikili = kur(kapak, kapak.resize((250, 250), Image.LANCZOS))
    xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<HwTheme>
  <title>{ad}</title>
  <title-cn>{ad}</title-cn>
  <author>{k.YAZAR}</author>
  <designer>{k.YAZAR}</designer>
  <screen>HWHD09</screen>
  <version>2.1.1</version>
  <font>Default</font>
  <font-cn>默认</font-cn>
  <briefinfo>{{}}</briefinfo>
</HwTheme>
'''
    with zipfile.ZipFile(dosya, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("com.huawei.watchface", ikili); z.writestr("description.xml", xml)
        z.writestr("preview/cover.jpg", k.jpg(kapak, 960)); z.writestr("preview/icon_small.jpg", k.jpg(kapak, 250)); z.writestr("preview/aod.jpg", k.jpg(kk.benzet(ikili, vitrin, 1), 466))
    son = zipfile.ZipFile(dosya).read("com.huawei.watchface"); assert son == ikili
    dis = m.point(lambda q: 255 if q < 60 else 0)
    for i in range(30):                              # uc degerlerle tasma denetimi
        kk.benzet(son, kk.ornek(i % 24, i * 2 + 1, i, i % 31 + 1, i % 12 + 1, i % 7 + 1, 100 - i * 3, 200, 99999, 9999, 38, i % 28), i % 2)
    isik = float(np.asarray(kk.benzet(son, vitrin, 1).convert("L")).mean() / 255); assert isik < .06, ("hep acik ekran fazla parlak", isik)
    haller = [(vitrin, 0), (kk.ornek(23, 58, 8, 30, 9, 3, 100, 188, 12345, 1250, 34, 18), 0), (kk.ornek(4, 47, 51, 1, 1, 1, 9, None, 0, 0, None, 26), 0), (vitrin, 1)]
    say = Image.new("RGB", (4 * 480 + 14, 494), "#3A3936")
    for i, (d, a) in enumerate(haller): say.paste(kk.benzet(son, d, a).convert("RGB"), (14 + i * 480, 14), m)
    say.save(f"onizleme_{kod}.png")
    kareler = []
    for sn in range(20):
        t = Image.new("RGB", (N, N), "#17181A"); t.paste(kk.benzet(son, kk.ornek(vitrin_saat[0], vitrin_saat[1], sn, 24, 12, 4, 85, 72, 7204, 412, 9, 0)).convert("RGB"), (0, 0), m); kareler.append(t.resize((300, 300), Image.LANCZOS))
    kareler[0].save(f"hareket_{kod}.webp", save_all=True, append_images=kareler[1:], duration=500, loop=0, quality=80)
    print(dosya, "ikili %.2f MB, paket %.2f MB; hep acik isik %.1f%%; denetim tamam" % (len(ikili) / 1e6, os.path.getsize(dosya) / 1e6, isik * 100))

# ---------- hareketli katman ve veri yardimcilari ----------
def hareket(y, kareler, x=0, yer=0):
    """10 kareyi ortak dolu alanina kirpip saniyenin birler basamagina baglar."""
    assert len(kareler) == 10; b = None
    for im in kareler:
        c = im.getbbox()
        if c: b = c if b is None else (min(b[0], c[0]), min(b[1], c[1]), max(b[2], c[2]), max(b[3], c[3]))
    y.liste([im.crop(b) for im in kareler], x + b[0], yer + b[1], kk.SN2)
def gecisli(f, w, h, r1, r2, ust=0., alt=1.):
    """Dikey renk gecisli rakam takimi."""
    t = np.clip((np.linspace(0, 1, h) - ust) / (alt - ust), 0, 1)[:, None]; g = np.repeat(rampa(t, (0, r1), (1, r2)), w, 1); o = []
    for i in range(10): im = resme(g, adim=2); im.putalpha(yazi(w, h, str(i), f, "#FFFFFF").getchannel("A")); o.append(im)
    return o
def golge(ims, r=3, guc=1.4, renk_="#000000"):
    o = []
    for im in ims:
        a = im.getchannel("A").filter(ImageFilter.GaussianBlur(r)).point(lambda v: min(255, int(v * guc)) & 0xF8); z = Image.new("RGBA", im.size, renk_); z.putalpha(a); z.alpha_composite(im); o.append(z)
    return o
def saat_orta(y, ims, iki, w, iw, yer, aod=0, x=C, ims2=None):
    """SS:DD, ortalanmis"""
    ims2 = ims2 or ims; s = x - (4 * w + iw) // 2; ks.saat4(y, ims, ims2, (s, s + w, s + 2 * w + iw, s + 3 * w + iw), yer, aod); y.resim(iki, s + 2 * w, yer, aod)
