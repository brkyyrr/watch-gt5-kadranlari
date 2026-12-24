"""Pilot (analog), Saha (kalin dijital) ve Yorunge (gezegen) kadranlari.
Calistir: python -X utf8 kadran_set.py [pilot|saha|yorunge]   (ortak parcalar kadran_kokpit.py ve kadran_uret.py'den gelir)"""
import math, random, struct, sys, zipfile
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import kadran_uret as k
import kadran_kokpit as kk
from kadran_uret import pb, nokta, yazi, font, N, S
from kadran_kokpit import C, simge, yay_im, kis, HAVALAR

class Yapi:
    """Kadran ogelerini biriktirir. aod=1: yalniz hep acik ekranda gorunur."""
    def __init__(self, kapak, kucuk):
        self.dp = k.Depo(); assert self.dp.ekle(kucuk) == "001"
        self.kapak, self.arka, self.kutular, self.oge = self.dp.ekle(kapak), [], [], []
    def _r(self, ims): return [self.dp.ekle(i) for i in ims]
    def _resim(self, no, im, x, y, aod): return (5, pb((1, no), (2, 1), (4, pb((1, self.dp.ekle(im)), (2, nokta(x, y)), (5, aod)))))
    def zemin(self, im, aod=0): self.arka.append(self._resim(len(self.arka), im, 0, 0, aod))
    def resim(self, im, x, y, aod=0): self.oge.append(self._resim(len(self.oge), im, x, y, aod))
    def liste(self, ims, x, y, veri, aod=0): self.oge.append((5, self._l(len(self.oge), ims, x, y, veri, aod)))
    def _l(self, no, ims, x, y, veri, aod=0): return pb((1, no), (2, 2), (5, pb(*[(1, r) for r in self._r(ims)], (2, nokta(x, y)), (3, veri), (6, aod))))
    def ibre(self, im, px, py, veri, aod=0, alan=(0, 0, N, N)):
        self.oge.append((5, pb((1, len(self.oge)), (2, 5), (8, pb((1, self.dp.ekle(im)), (2, nokta(*alan)), (3, nokta(px, py)), (4, 0), (5, 360), (6, veri), (9, aod))))))
    def kutu(self, alan, tur, *og):
        self.kutular.append((8, pb((1, len(self.kutular)), (2, 0), (5, nokta(*alan)), *[(6, f(i)) for i, f in enumerate(og)], (8, tur))))
    def sayi(self, takim, bos, x, y, veri):
        return lambda no: pb((1, no), (2, 3), (6, pb(*[(1, r) for r in self._r(takim)], (3, nokta(x, y)), (4, 1), (5, veri), (6, self.dp.ekle(bos)), (7, 0), (8, 0), (13, 0))))
    def yay(self, renk, x, y, boy, r, w, a, veri):
        return lambda no: pb((1, no), (2, 7), (10, pb((1, self.dp.ekle(yay_im(boy, r, w, *a, renk))), (2, nokta(x - boy // 2, y - boy // 2, boy, boy)),
                             (3, nokta(boy // 2, boy // 2)), (4, r), (5, w), (6, a[0]), (7, a[1]), (8, veri), (12, 0), (13, 1), (15, 1))))
    def hal(self, ims, x, y, veri): return lambda no: self._l(no, ims, x, y, veri)
    def bitir(self, ad):
        ad = k.adi(ad)
        cfg = pb((1, pb((1, 0), (2, 0), (4, self.kapak), *self.arka)), (1, pb((1, 3), (2, 0), *self.kutular)),
                 (1, pb((1, 1), (2, 0), (4, b""), *self.oge)), (2, ad), (3, ad)); assert len(cfg) < 65536
        tablo, veri = b"", b"UUUU\x01\x00\x00\x01"
        for r in self.dp.res: tablo += struct.pack("<II", len(veri), len(r)); veri += r
        return struct.pack("<HHIII", 2, len(cfg), len(tablo), len(veri), 0) + cfg + tablo + veri

def takim(f, w, h, renk): return [yazi(w, h, str(i), f, renk) for i in range(10)]
def ilk(ims): return ims[:1] + ims                # ay ve hafta listelerinin 0. sirasi kullanilmaz
def gun_ay(y, f, renk, x, w, h, yer, aod=0, ay_w=112):
    g = takim(f, w, h, renk); y.liste(g[:4], x, yer, k.GUN1, aod); y.liste(g, x + w, yer, k.GUN2, aod)
    y.liste(ilk([yazi(ay_w, h, s, f, renk, True) for s in k.AYLAR]), x + 2 * w + 6, yer, k.AY, aod)
def saat4(y, st, dk, xs, yer, aod=0):
    for ims, x, v in zip((st[:3], st, dk[:6], dk), xs, (k.H1, k.H2, k.M1, k.M2)): y.liste(ims, x, yer, v, aod)
def buyuk(boya, renk="black"):
    im = Image.new("RGBA", (N * S, N * S), renk); boya(ImageDraw.Draw(im)); return im.resize((N, N), Image.LANCZOS)
def isin(d, a, r0, r1, w, renk):
    s, c = math.sin(math.radians(a)), -math.cos(math.radians(a))
    d.line([(C + r0 * s) * S, (C + r0 * c) * S, (C + r1 * s) * S, (C + r1 * c) * S], fill=renk, width=round(w * S))
def aod_alt(y, dolu, bos, hava_y, pil_y, x=C):
    y.liste(kk.aod_havalar(), x - 18, hava_y, kk.HAVA, 1); y.liste(kk.pil_cubuklari(100, 6, dolu, bos), x - 50, pil_y, kk.PIL_KADEME, 1)

# ---------- 1. PILOT: akrep yelkovanli ----------
def pilot(kapak, kucuk):
    FIL, GRI, VUR, CELIK, KOYU = "#EDE6D3", "#8D8A80", "#F08A3C", "#7FA6B8", "#101316"
    y = Yapi(kapak, kucuk); ALT = [(126, 233), (340, 233), (233, 336)]
    def boya(d):
        for i in range(24): d.ellipse([(C - 208 + i * 2) * S] * 2 + [(C + 208 - i * 2) * S] * 2, fill=(6 + i // 2, 7 + i // 2, 9 + i // 2 + i // 6))
        d.ellipse([(C - 161) * S] * 2 + [(C + 161) * S] * 2, fill="#0B0D0F")
        for i in range(300): isin(d, i * 1.2, 222 if i % 5 else 214, 228, 1 if i % 5 else 2.2, "#4C5052" if i % 5 else FIL)
        for h in range(12):
            if h == 0: continue
            kisa = h % 3 == 0; isin(d, h * 30, 188 if kisa else 164, 205, 11, "#2A2E31"); isin(d, h * 30, 190 if kisa else 166, 203, 7, FIL)
        for x, yy in ALT: d.ellipse([(x - 50) * S, (yy - 50) * S, (x + 50) * S, (yy + 50) * S], fill=KOYU, outline="#2A2F33", width=S)
        d.rounded_rectangle([172 * S, 116 * S, 294 * S, 144 * S], 5 * S, fill=KOYU, outline="#3A4045", width=S)
    z = buyuk(boya); z.alpha_composite(yazi(100, 62, "12", font(66, 700, 88), FIL), (C - 50, 38))
    for (x, yy), s in zip(ALT, ("PİL %", "ADIM")): z.alpha_composite(yay_im(108, 44, 6, -135, 135, "#23282B"), (x - 54, yy - 54)); z.alpha_composite(yazi(70, 18, s, font(14, 600), GRI), (x - 35, yy + 20))
    y.zemin(z)
    def aod(d):
        for i in range(12): isin(d, i * 30, 200, 224, 4 if i % 3 == 0 else 2, "#8A4E22" if i == 0 else "#5C5A54")
        for i in range(60):
            if i % 5: isin(d, i * 6, 220, 225, 1, "#33342F")
    y.zemin(buyuk(aod), 1)
    f = font(23, 600, 90); g, bos = takim(f, 13, 26, FIL), yazi(28, 26, "--", f, GRI)
    y.kutu((78, 185, 96, 96), k.KUTU_PIL, y.yay(CELIK, *ALT[0], 108, 44, 6, (-135, 135), k.YAY_PIL), y.sayi(g, bos, 126, 218, k.PIL))
    y.kutu((292, 185, 96, 96), k.KUTU_ADIM, y.yay(VUR, *ALT[1], 108, 44, 6, (-135, 135), k.YAY_ADIM), y.sayi(g, bos, 340, 218, k.ADIM))
    y.kutu((185, 288, 96, 96), kk.KUTU_HAVA, y.hal([simge(46, *h) for h in HAVALAR], C - 23, 293, kk.HAVA), y.sayi(g, bos, C - 3, 345, kk.SICAK))
    y.resim(yazi(12, 26, "°", f, GRI), C + 13, 345)
    y.liste(ilk([yazi(56, 26, s, font(19, 700), VUR) for s in ("PZT", "SAL", "ÇAR", "PER", "CUM", "CMT", "PAZ")]), 178, 117, k.HAFTA)
    g2 = takim(font(21, 700), 15, 26, FIL); y.liste(g2[:4], 245, 117, k.GUN1); y.liste(g2, 260, 117, k.GUN2)
    def ibre(w, boy, kuyruk, parcalar):
        im = Image.new("RGBA", (w * S, (boy + kuyruk) * S)); d = ImageDraw.Draw(im)
        for x0, y0, x1, y1, yr, renk in parcalar: d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], yr * S, fill=renk)
        return im.resize((w, boy + kuyruk), Image.LANCZOS)
    G = (0, 0, 0, 255)
    y.ibre(ibre(24, 112, 24, [(2, 0, 22, 112, 9, G), (4, 2, 20, 90, 7, FIL), (9, 86, 15, 134, 3, FIL), (9, 10, 15, 82, 3, "#2A2E31")]), 12, 112, kk.IBRE_SA)
    y.ibre(ibre(20, 178, 24, [(2, 0, 18, 178, 7, G), (4, 2, 16, 150, 5, FIL), (7, 146, 13, 200, 3, FIL), (8, 10, 12, 142, 2, "#2A2E31")]), 10, 178, kk.IBRE_DK)
    sn = ibre(18, 200, 46, [(8, 0, 10, 246, 1, VUR), (6, 212, 12, 244, 3, VUR)]); ImageDraw.Draw(sn)
    gb = Image.new("RGBA", (18 * S, 18 * S)); d = ImageDraw.Draw(gb); d.ellipse([0, 0, 18 * S - 1, 18 * S - 1], fill=VUR); d.ellipse([5 * S, 5 * S, 13 * S, 13 * S], fill="#15181A")
    sn.alpha_composite(gb.resize((18, 18), Image.LANCZOS), (0, 191)); y.ibre(sn, 9, 200, kk.IBRE_SN)
    R = "#9C968A"
    aod_alt(y, "#6C757A", "#1E2123", 326, 372)
    y.liste(ilk(kk.gun_seridi("#A5653A", "#45443F")), 114, 116, k.HAFTA, 1); gun_ay(y, font(20, 400), "#8D8A80", 178, 13, 26, 92, 1)
    y.ibre(ibre(16, 112, 14, [(2, 0, 14, 126, 6, R), (4.5, 2.5, 11.5, 123, 4, G)]), 8, 112, kk.IBRE_SA, 1)
    y.ibre(ibre(12, 178, 14, [(2, 0, 10, 192, 4, R), (4, 2, 8, 190, 2, G)]), 6, 178, kk.IBRE_DK, 1)
    return y.bitir("Pilot")

# ---------- 2. SAHA: kalin dijital, haki blok ----------
def saha(kapak, kucuk):
    HAKI, KOYU, KUM, GRI, VUR = "#A9B58A", "#12150D", "#DAD8C4", "#83867A", "#E2873F"
    y = Yapi(kapak, kucuk)
    def boya(d):
        for i in range(-20, 60): d.line([(i * 14 * S, 0), ((i * 14 + N) * S, N * S)], fill="#0C0E09", width=5 * S)
        d.rectangle([0, 138 * S, N * S, 250 * S], fill=HAKI); d.rectangle([0, 138 * S, N * S, 141 * S], fill="#5B6349"); d.rectangle([0, 247 * S, N * S, 250 * S], fill="#5B6349")
        d.rectangle([244 * S, 268 * S, 246 * S, 372 * S], fill="#333828")
        for yy in (302, 340): d.rectangle([78 * S, yy * S, 228 * S, (yy + 1) * S], fill="#262A1E")
        d.arc([4 * S, 4 * S, (N - 4) * S, (N - 4) * S], 0, 360, fill="#2C3123", width=3 * S)
    z = buyuk(boya)
    for s, yy in (("ADIM", 276), ("KALORİ", 312), ("NABIZ", 348)): z.alpha_composite(yazi(70, 20, s, font(15, 600), GRI, True), (82, yy))
    z.alpha_composite(yazi(40, 16, "PİL", font(13, 600), GRI), (C - 20, 412)); z.alpha_composite(yazi(26, 20, "SN", font(13, 700), "#4A513A"), (399, 214))
    y.zemin(z)
    def aod(d):
        for yy in (150, 262): d.rectangle([40 * S, yy * S, (N - 40) * S, (yy + 1) * S], fill="#4B5238")
        for i in range(12): isin(d, i * 30, 217, 226, 2, "#4B5238")
    y.zemin(buyuk(aod), 1)
    f = font(26, 700, 92); g, bos = takim(f, 15, 28, KUM), yazi(32, 28, "--", f, GRI)
    for i, (v, t, yy) in enumerate(((k.ADIM, k.KUTU_ADIM, 272), (kk.KALORI, kk.KUTU_KAL, 308), (k.NABIZ, k.KUTU_NABIZ, 344))): y.kutu((78, yy - 4, 160, 36), t, y.sayi(g, bos, 190, yy, v))
    ft = font(34, 700); y.kutu((258, 264, 130, 110), kk.KUTU_HAVA, y.hal([simge(66, *h) for h in HAVALAR], 285, 262, kk.HAVA), y.sayi(takim(ft, 20, 36, KUM), yazi(40, 36, "--", ft, GRI), 312, 334, kk.SICAK))
    y.resim(yazi(28, 28, "°C", font(18, 600), GRI), 336, 334)
    y.kutu((158, 388, 150, 24), k.KUTU_PIL, y.hal(kk.pil_cubuklari(140, 13, HAKI, "#262A1E", "#D2603F"), C - 70, 393, kk.PIL_KADEME))
    y.liste(ilk([yazi(220, 44, s, font(30, 700), KUM) for s in k.GUNLER]), C - 110, 53, k.HAFTA); gun_ay(y, font(24, 600), VUR, 168, 15, 28, 98)
    fb = font(116, 700, 90); st = takim(fb, 74, 92, KOYU); saat4(y, st, st, (48, 122, 224, 298), 148); y.resim(yazi(28, 92, ":", fb, "#5B6349"), 196, 142)
    fs = font(36, 700); sn = takim(fs, 22, 34, KOYU); y.liste(sn[:6], 388, 178, kk.SN1); y.liste(sn, 410, 178, kk.SN2)
    fa = font(100, 300, 92); ao = takim(fa, 58, 80, "#A3AB8B"); saat4(y, ao, ao, (103, 161, 247, 305), 167, 1); y.resim(yazi(24, 80, ":", fa, "#6C7358"), 221, 162, 1)
    gun_ay(y, font(24, 400), "#8E947A", 170, 15, 28, 110, 1); y.liste(ilk(kk.gun_seridi("#A5653A", "#454A37")), 114, 276, k.HAFTA, 1); aod_alt(y, "#6C7358", "#1C2016", 310, 358)
    return y.bitir("Saha")

# ---------- 3. YORUNGE: gezegen ufku ----------
def gezegen():
    q = random.Random(7); im = Image.new("RGB", (N, N)); d = ImageDraw.Draw(im)
    for _ in range(150):
        v = q.choice((70, 100, 150, 220)); x, yy = q.random() * N, q.random() * 250; r = q.choice((.5, .7, 1.2))
        if 68 < x < 398 and 48 < yy < 222: continue        # yazilarin arkasi temiz kalsin
        d.ellipse([x - r, yy - r, x + r, yy + r], fill=(v, v, int(v * .92)))
    def gurultu(w, h): return Image.frombytes("L", (w, h), bytes(q.randrange(256) for _ in range(w * h))).resize((N, N), Image.BICUBIC)
    n = Image.blend(Image.blend(gurultu(4, 16), gurultu(12, 44), .4), gurultu(50, 90), .22).load(); R, cx, cy = 300, 233, 532; px = im.load()
    for yy in range(200, N):
        for x in range(N):
            m = math.hypot(x - cx, yy - cy)
            if m < R + 26:
                kenar = 1 - (x - 60) / 640                   # isik sol ustten gelir
                if m <= R:
                    t = n[x, yy] / 255; der = (R - m) / 60; g = max(.13, 1 - der * .62) * kenar; a = min(1, max(0, (t - .35) * 3))
                    c1, c2 = (34, 74, 88), (150, 92, 58); c = [(p + (s - p) * a) * g * (.75 + t * .5) for p, s in zip(c1, c2)]
                    if m > R - 5: c = [v + (s - v) * (1 - (R - m) / 5) * .8 for v, s in zip(c, (226, 178, 128))]
                else:
                    g = (1 - (m - R) / 26) ** 2.4 * .7 * kenar; c = [max(o, v * g) for o, v in zip(px[x, yy], (235, 160, 100))]
                px[x, yy] = tuple(int(min(255, max(0, v))) & 0xFC for v in c)
    return im.convert("RGBA")

def yorunge(kapak, kucuk):
    KREM, BAKIR, GRI = "#F0E8DA", "#E9A06A", "#B5AEA3"
    y = Yapi(kapak, kucuk); z = gezegen()
    halka_ = yay_im(N, 219, 1, 0, 359, "#4A4640"); z.alpha_composite(halka_)
    for x, s in ((120, "NABIZ"), (233, "ADIM"), (346, "PİL %")): z.alpha_composite(yazi(80, 18, s, font(14, 600), GRI), (x - 40, 328))
    y.zemin(z)
    def aod(d):
        d.arc([(233 - 300) * S, (532 - 300) * S, 533 * S, 832 * S], 180, 360, fill="#7A5233", width=2 * S)
        q = random.Random(7)
        for _ in range(90):
            x, yy = 30 + q.random() * 406, 24 + q.random() * 210
            if 68 < x < 398 and 48 < yy < 222: continue
            d.ellipse([(x - .7) * S, (yy - .7) * S, (x + .7) * S, (yy + .7) * S], fill="#55524C")
        d.arc([14 * S, 14 * S, (N - 14) * S, (N - 14) * S], 0, 360, fill="#23211E", width=S)
    y.zemin(buyuk(aod), 1)
    f = font(30, 600); g, bos = takim(f, 18, 32, KREM), yazi(38, 32, "--", f, GRI)
    for x, v, t in ((120, k.NABIZ, k.KUTU_NABIZ), (233, k.ADIM, k.KUTU_ADIM), (346, k.PIL, k.KUTU_PIL)): y.kutu((x - 52, 290, 104, 60), t, y.sayi(g, bos, x, 296, v))
    y.kutu((163, 356, 140, 58), kk.KUTU_HAVA, y.hal([simge(50, *h) for h in HAVALAR], 172, 358, kk.HAVA), y.sayi(g, bos, 254, 368, kk.SICAK)); y.resim(yazi(28, 28, "°C", font(18, 500), GRI), 276, 366)
    y.liste(ilk([yazi(160, 24, s, font(20, 400), GRI) for s in k.GUNLER]), C - 80, 52, k.HAFTA); gun_ay(y, font(24, 600), BAKIR, 168, 15, 28, 78)
    fb, fi = font(120, 600, 95), font(120, 300, 95); saat4(y, takim(fb, 70, 96, KREM), takim(fi, 70, 96, KREM), (78, 148, 248, 318), 118); y.resim(yazi(28, 96, ":", fi, BAKIR), 219, 112)
    def uydu(r, renk, koyu):
        im = Image.new("RGBA", (28 * S, 240 * S)); d = ImageDraw.Draw(im); d.ellipse([(14 - r) * S, (14 - r) * S, (14 + r) * S, (14 + r) * S], fill=renk)
        d.ellipse([(12 - r / 6) * S, (11 - r / 6) * S, (12 + r / 4) * S, (11 + r / 4) * S], fill=koyu); d.ellipse([16 * S, 15 * S, 19 * S, 18 * S], fill=koyu); return im.resize((28, 240), Image.LANCZOS)
    y.ibre(uydu(9, "#D9D2C4", "#A79F90"), 14, 233, kk.IBRE_SN); y.ibre(uydu(7, "#857F73", "#5F5A51"), 14, 233, kk.IBRE_DK, 1)
    ao = takim(fi, 70, 96, "#A9A296"); saat4(y, ao, ao, (78, 148, 248, 318), 118, 1); y.resim(yazi(28, 96, ":", fi, "#8A5A36"), 219, 112, 1)
    gun_ay(y, font(22, 400), "#8F887C", 170, 14, 28, 78, 1); y.liste(ilk(kk.gun_seridi("#A5653A", "#4A463F")), 114, 268, k.HAFTA, 1); aod_alt(y, "#7D7566", "#1F1C18", 304, 354)
    return y.bitir("Yörünge")

KADRANLAR = {"pilot": ("Pilot", pilot), "saha": ("Saha", saha), "yorunge": ("Yörünge", yorunge)}

def uret(kod):
    ad, kur = KADRANLAR[kod]; kod, ad = k.kodu(kod, ad), k.adi(ad); dosya = kod + ".hwt"; siyah = Image.new("RGBA", (N, N), "black"); vitrin = kk.ornek(10, 9, 36, 24, 12, 4, 85, 72, 7204, 412, 9, 0)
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
    for i in range(30): kk.benzet(son, kk.ornek(i % 24, i * 2 + 1, i, i % 31 + 1, i % 12 + 1, i % 7 + 1, 100 - i * 3, 200, 99999, 9999, 38, i % 28), i % 2)
    isik = sum(v * a for v, a in enumerate(kk.benzet(son, vitrin, 1).convert("L").histogram())) / (N * N * 255)
    assert isik < .06, ("hep acik ekran fazla parlak", isik)
    haller = [(vitrin, 0), (kk.ornek(23, 58, 8, 30, 9, 3, 100, 188, 12345, 1250, 34, 18), 0), (kk.ornek(4, 47, 51, 1, 1, 1, 9, None, 0, 0, None, 26), 0), (vitrin, 1)]
    say = Image.new("RGB", (4 * 480 + 14, 494), "#3A3936")
    for i, (d, a) in enumerate(haller): say.paste(kk.benzet(son, d, a).convert("RGB"), (14 + i * 480, 14), m)
    say.save(f"onizleme_{kod}.png"); print(dosya, len(ikili), "bayt ikili; hep acik isik %.1f%%; denetim tamam" % (isik * 100))

if __name__ == "__main__":
    for kod in sys.argv[1:] or KADRANLAR: uret(kod)
