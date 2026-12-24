"""Kokpit kadrani: cizgili bilezik, donen saniye isareti, dijital saat, uc gosterge, hava durumu.
Calistir: python -X utf8 kadran_kokpit.py [gece]   (gece: goz yormayan sicak tonlar; ortak parcalar kadran_uret.py'den gelir)"""
import math, struct, sys, zipfile
from PIL import Image, ImageDraw, ImageChops
import hwt_oku as oku
import kadran_uret as k
from kadran_uret import pb, nokta, yazi, font, N, S

GECE = "gece" in sys.argv[1:]
if GECE:                                         # kisik, sicak tonlar; tek guclu vurgu bakir
    AD, DOSYA, ONIZLEME = "Kokpit Gece", "kokpit_gece.hwt", "onizleme_kokpit_gece.png"
    BEYAZ, GRI, IZ, CAM = "#D8CBB4", "#80776A", "#231F1A", "#0D0B09"
    TURKUAZ, TURUNCU, MERCAN, SARI = "#8FAE97", "#D9874A", "#C4776C", "#D9A94E"
    CIZGI1, CIZGI2, CERCEVE, PANEL, SONUK = "#2E2923", "#6B6358", "#1F1B17", "#332D26", "#5F574C"
else:
    AD, DOSYA, ONIZLEME = "Kokpit", "kokpit.hwt", "onizleme_kokpit.png"
    BEYAZ, GRI, IZ, CAM = "#F2F5F5", "#8B979B", "#1E272B", "#0C1215"
    TURKUAZ, TURUNCU, MERCAN, SARI = "#2ED9C3", "#FF7A1F", "#FF5C6A", "#FFC83D"
    CIZGI1, CIZGI2, CERCEVE, PANEL, SONUK = "#3A464B", "#93A0A4", "#222C30", "#2B373C", "#66737A"
DOSYA, ONIZLEME, AD = k.kodu(DOSYA[:-4], AD) + ".hwt", "onizleme_%s.png" % k.kodu(ONIZLEME[9:-4], AD), k.adi(AD)
C = N // 2
SN1, SN2, IBRE_SN, HAVA, SICAK, KALORI = 63, 64, 154, 248, 4, 1
YAY_NABIZ, YAY_KALORI, KUTU_KAL, KUTU_HAVA = 157, 158, 12, 21
PIL_KADEME, IBRE_SA, IBRE_DK = 54, 150, 153      # 11 kademeli pil resmi; akrep, yelkovan
GOSTERGE = [(110, "ADIM", TURKUAZ), (233, "NABIZ", MERCAN), (356, "KALORİ", TURUNCU)]
GY, GR, GW, GA = 294, 48, 7, (-135, 135)         # gosterge merkezi y, yaricap, kalinlik, acilar
PR, PW, PA = 193, 6, (-38, 38)                    # ustteki pil yayi

def yay_im(boy, r, w, a0, a1, renk):
    m = Image.new("L", (boy * S, boy * S), 0); d = ImageDraw.Draw(m); c = boy / 2
    d.arc([(c - r - w / 2) * S] * 2 + [(c + r + w / 2) * S] * 2, a0 - 90, a1 - 90, fill=255, width=w * S)
    for a in (a0, a1):
        x, y = c + r * math.sin(math.radians(a)), c - r * math.cos(math.radians(a))
        d.ellipse([(x - w / 2) * S, (y - w / 2) * S, (x + w / 2) * S, (y + w / 2) * S], fill=255)
    im = Image.new("RGBA", (boy, boy), renk); im.putalpha(m.resize((boy, boy), Image.LANCZOS)); return im

# ---------- simgeler (24'luk izgarada cizilir) ----------
def simge(boy, *parcalar):
    q = boy * S / 24; im = Image.new("RGBA", (boy * S, boy * S)); d = ImageDraw.Draw(im)
    for tur, renk, *v in parcalar:
        p = [(a * q, b * q) for a, b in v[0]]
        if tur == "daire": x, y = p[0]; r = v[1] * q; d.ellipse([x - r, y - r, x + r, y + r], fill=renk)
        elif tur == "cok": d.polygon(p, fill=renk)
        elif tur == "sil":
            x, y = p[0]; r = v[1] * q; m = Image.new("L", im.size, 255); ImageDraw.Draw(m).ellipse([x - r, y - r, x + r, y + r], fill=0)
            im.putalpha(ImageChops.multiply(im.getchannel("A"), m)); d = ImageDraw.Draw(im)
        else:
            w = v[1] * q; d.line(p, fill=renk, width=round(w), joint="curve")
            for x, y in p: d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=renk)
    im = im.resize((boy, boy), Image.LANCZOS)
    if GECE and boy > 30:                        # hava simgeleri: parlaklik ve mavi kisilir
        a, b, c, sf = im.split(); im = Image.merge("RGBA", (a.point(lambda q: int(q * .86)), b.point(lambda q: int(q * .8)), c.point(lambda q: int(q * .7)), sf))
    return im

def gunes(x, y, r):
    o = [("daire", SARI, [(x, y)], r)]
    for i in range(8):
        a = i * math.pi / 4; o.append(("cizgi", SARI, [(x + (r + f) * math.cos(a), y + (r + f) * math.sin(a)) for f in (2, 3.6)], 1.5))
    return o
def bulut(dy=0, renk="#DDE5E8"):
    return [("daire", renk, [(8, 13 + dy)], 4), ("daire", renk, [(13, 10.5 + dy)], 5.2), ("daire", renk, [(17.5, 13.5 + dy)], 3.6),
            ("cok", renk, [(8, 12 + dy), (17.5, 12 + dy), (17.5, 17.1 + dy), (8, 17 + dy)])]
def damla(n, renk="#4DB5FF", b=3): return [("cizgi", renk, [(x + .8, 17), (x - .4, 17 + b)], 1.5) for x in ([13], [9.5, 16], [8, 12.7, 17.4])[n - 1]]
def kar(n): return [("daire", "#FFFFFF", [(x, y)], 1.2) for x, y in ([(12.5, 19)], [(9, 18.5), (16, 18.5)], [(8, 18), (12.5, 20.8), (17, 18)])[n - 1]]
def ay(x, y, r): return [("daire", "#FFE3A0", [(x, y)], r), ("sil", 0, [(x + r * .55, y - r * .35)], r * .85)]
SIMSEK = [("cok", SARI, [(13.5, 13), (9.5, 18.6), (12.2, 18.6), (11, 23), (15.8, 16.9), (12.9, 16.9)])]
RUZGAR = [("cizgi", "#C9D6DA", [(3, y), (x, y)], 1.8) for y, x in ((7, 16), (12, 21), (17, 13))]
SIS = [("cizgi", "#AEBBC0", [(a, y), (b, y)], 1.7) for y, a, b in ((18.5, 5, 19), (21.8, 8, 16))]
HORTUM = [("cizgi", "#C9D6DA", [(12 - w + s, y), (12 + w + s, y)], 1.8) for y, w, s in ((4, 8, 0), (8.5, 6, .5), (13, 4, 1), (17.5, 2, 0), (21, .5, -1))]
KARTANE = [("cizgi", "#CDEBFF", [(12 - 9 * math.cos(a), 12 - 9 * math.sin(a)), (12 + 9 * math.cos(a), 12 + 9 * math.sin(a))], 1.8) for a in (math.pi / 6, math.pi / 2, 5 * math.pi / 6)]
NEM = [("daire", "#4DB5FF", [(12, 15)], 6), ("cok", "#4DB5FF", [(12, 2.5), (17.4, 12.4), (6.6, 12.4)])]
TOZ = RUZGAR + [("daire", SARI, [(x, y)], 1.1) for x, y in ((18, 17), (20, 6), (17, 21))]
B = lambda *e: bulut(-3) + [p for x in e for p in x]
PG = gunes(15.5, 7.5, 3.4) + bulut(-.5)
YAGIS_GUN = gunes(16, 6, 3) + bulut(-2)
# Sira, ornek kadrandaki (kod 248) 28 simgeyle birebir ayni
HAVALAR = [PG, YAGIS_GUN + damla(2), YAGIS_GUN + kar(2), gunes(12, 12, 5), bulut(-1), B(damla(1)), B(kar(1)), B(damla(3)), B(kar(2)), B(kar(3)),
           B(damla(3, b=5)), RUZGAR, B(damla(2)), B(SIS), B(SIS), B(SIMSEK), KARTANE, TOZ, B(SIMSEK, damla(2)), B(kar(1), damla(2)), B(SIMSEK),
           B(SIMSEK, damla(2)), TOZ, HORTUM, NEM, bulut(-1, "#6B777C"), ay(12, 12, 8), ay(16, 7, 5.5) + bulut(-.5)]
assert len(HAVALAR) == 28
KALP = [("daire", MERCAN, [(8, 9)], 4.7), ("daire", MERCAN, [(16, 9)], 4.7), ("cok", MERCAN, [(4.2, 11.8), (19.8, 11.8), (12, 21)])]
ALEV = [("daire", TURUNCU, [(12, 15.5)], 6), ("cok", TURUNCU, [(13, 2), (17.8, 13), (6.4, 13), (8.5, 8.5), (10.5, 10)]), ("daire", CAM, [(12, 17.5)], 2.6)]
AYAK = [("daire", TURKUAZ, [(7.5, 9)], 3.6), ("daire", TURKUAZ, [(8, 15.5)], 2.3), ("daire", TURKUAZ, [(16.5, 12)], 3.6), ("daire", TURKUAZ, [(16, 18.8)], 2.3)]

def zemin_ciz():
    im = Image.new("RGBA", (N * S, N * S), "black"); d = ImageDraw.Draw(im)
    def cizgi(a, r0, r1, w, renk):
        s, c = math.sin(math.radians(a)), -math.cos(math.radians(a))
        d.line([(C + r0 * s) * S, (C + r0 * c) * S, (C + r1 * s) * S, (C + r1 * c) * S], fill=renk, width=round(w * S))
    for i in range(240):
        if i % 4: cizgi(i * 1.5, 222, 226, 1, CIZGI1)
    for i in range(60):
        ana = i % 5 == 0; cizgi(i * 6, 211 if ana else 217, 227, 4 if ana else 1.8, (TURUNCU if i == 0 else BEYAZ) if ana else CIZGI2)
    d.ellipse([(C - 206) * S, (C - 206) * S, (C + 206) * S, (C + 206) * S], outline=CERCEVE, width=S)
    # saat paneli: kenarlari kirik cam blok
    x0, x1, y0, y1, q = 50, 416, 130, 234, 14
    kose = [(x0 + q, y0), (x1 - q, y0), (x1, y0 + q), (x1, y1 - q), (x1 - q, y1), (x0 + q, y1), (x0, y1 - q), (x0, y0 + q)]
    d.polygon([(a * S, b * S) for a, b in kose], fill=CAM); d.line([(a * S, b * S) for a, b in kose + kose[:1]], fill=PANEL, width=2 * S)
    for a, b in ((x0 + q, x0 + q + 46), (x1 - q - 46, x1 - q)): d.line([a * S, y0 * S, b * S, y0 * S], fill=TURKUAZ, width=3 * S)
    for x, *_ in GOSTERGE: d.ellipse([(x - GR) * S, (GY - GR) * S, (x + GR) * S, (GY + GR) * S], fill=CAM)
    im = im.resize((N, N), Image.LANCZOS)
    for x, s, _ in GOSTERGE:
        im.alpha_composite(yay_im(108, GR, GW, *GA, IZ), (x - 54, GY - 54)); im.alpha_composite(yazi(70, 18, s, font(14, 600), GRI), (x - 35, GY + 28))
    for x, p in zip((110, 233, 356), (AYAK, KALP, ALEV)): im.alpha_composite(simge(20, *p), (x - 10, GY - 36))
    im.alpha_composite(yay_im(N, PR, PW, *PA, IZ))
    im.alpha_composite(yazi(40, 18, "PİL", font(14, 600), GRI), (C - 53, 56)); im.alpha_composite(yazi(20, 20, "%", font(16, 600), GRI), (C + 24, 55))
    im.alpha_composite(yazi(40, 16, "SN", font(13, 600), GRI), (355, 208)); im.alpha_composite(yazi(30, 30, "°C", font(20, 500), GRI), (277, 366))
    return im

def aod_zemin(renk=None, vurgu=None):
    """Hep acik ekran: 60 ince cizgi, 12'si belirgin."""
    renk, vurgu = renk or SONUK, vurgu or ("#8A562F" if GECE else "#A85216")
    im = Image.new("RGBA", (N * S, N * S), "black"); d = ImageDraw.Draw(im)
    for i in range(60):
        s, c, ana = math.sin(i * math.pi / 30), -math.cos(i * math.pi / 30), i % 5 == 0; r0 = 212 if ana else 221
        d.line([(C + r0 * s) * S, (C + r0 * c) * S, (C + 226 * s) * S, (C + 226 * c) * S], fill=vurgu if i == 0 else renk if ana else CIZGI1, width=(2 if ana else 1) * S)
    return im.resize((N, N), Image.LANCZOS)

def kis(im, oran):
    a, b, c, sf = im.split(); q = lambda x: x.point(lambda v: int(v * oran)); return Image.merge("RGBA", (q(a), q(b), q(c), sf))

def aod_havalar(): return [kis(simge(36, *h), .5) for h in HAVALAR]

def pil_cubuklari(w, h, dolu, bos, uyari="#B0523F"):
    """0..10 dolu bolmeli 11 pil resmi; ilk ikisi uyari renginde."""
    o = []
    for n in range(11):
        im = Image.new("RGBA", (w * S, h * S)); d = ImageDraw.Draw(im); b = w / 10
        for i in range(10): d.rounded_rectangle([(i * b + 1) * S, 0, ((i + 1) * b - 1) * S, h * S - 1], 1.5 * S, fill=(uyari if n < 3 else dolu) if i < n else bos)
        o.append(im.resize((w, h), Image.LANCZOS))
    return o

def gun_seridi(secili_renk, renk, punto=15):
    o = []
    for secili in range(7):
        im = Image.new("RGBA", (238, 22))
        for i, s in enumerate(("PZT", "SAL", "ÇAR", "PER", "CUM", "CMT", "PAZ")):
            im.alpha_composite(yazi(34, 22, s, font(punto, 700 if i == secili else 500), secili_renk if i == secili else renk), (i * 34, 0))
        o.append(im)
    return o

def kur(kapak, kucuk):
    dp = k.Depo(); assert dp.ekle(kucuk) == "001"
    r_zemin, r_kapak = dp.ekle(zemin_ciz()), dp.ekle(kapak); r_siyah = dp.ekle(aod_zemin())
    def resim(no, r, x, y, aod=0): return (5, pb((1, no), (2, 1), (4, pb((1, r), (2, nokta(x, y)), (5, aod)))))
    def liste(no, rs, x, y, veri, aod=0, f=5): return (f, pb((1, no), (2, 2), (5, pb(*[(1, r) for r in rs], (2, nokta(x, y)), (3, veri), (6, aod)))))
    def rakamlar(no, rs, bos, x, y, veri):
        return (6, pb((1, no), (2, 3), (6, pb(*[(1, r) for r in rs], (3, nokta(x, y)), (4, 1), (5, veri), (6, bos), (7, 0), (8, 0), (13, 0)))))
    def yay(no, r, x, y, boy, yr, w, a, veri):
        return (6, pb((1, no), (2, 7), (10, pb((1, r), (2, nokta(x, y, boy, boy)), (3, nokta(boy // 2, boy // 2)), (4, yr), (5, w), (6, a[0]), (7, a[1]),
                                               (8, veri), (12, 0), (13, 1), (15, 1)))))
    def ibre(no, r, px, py, veri, aod=0):
        return (5, pb((1, no), (2, 5), (8, pb((1, r), (2, nokta(0, 0, N, N)), (3, nokta(px, py)), (4, 0), (5, 360), (6, veri), (9, aod)))))
    def kutu(no, alan, tur, *og): return (8, pb((1, no), (2, 0), (5, nokta(*alan)), *og, (8, tur)))
    def takim(f, w, h, renk): return [dp.ekle(yazi(w, h, str(i), f, renk)) for i in range(10)]
    arka = pb((1, 0), (2, 0), (4, r_kapak), resim(0, r_zemin, 0, 0), resim(1, r_siyah, 0, 0, 1))

    f = font(25, 600, 90); g = takim(f, 14, 26, BEYAZ); bos = dp.ekle(yazi(30, 26, "--", f, GRI))
    p = takim(font(20, 700), 13, 22, TURKUAZ); pbos = dp.ekle(yazi(28, 22, "--", font(20, 700), GRI))
    sc = takim(font(34, 600), 20, 36, BEYAZ); sbos = dp.ekle(yazi(40, 36, "--", font(34, 600), GRI))
    kutular = [kutu(0, (185, 40, 96, 34), k.KUTU_PIL, yay(0, dp.ekle(yay_im(N, PR, PW, *PA, TURKUAZ)), 0, 0, N, PR, PW, PA, k.YAY_PIL),
                    rakamlar(1, p, pbos, C + 5, 54, k.PIL))]
    for i, ((x, _, renk), tur, y_kod, r_kod) in enumerate(zip(GOSTERGE, (k.KUTU_ADIM, k.KUTU_NABIZ, KUTU_KAL),
                                                              (k.YAY_ADIM, YAY_NABIZ, YAY_KALORI), (k.ADIM, k.NABIZ, KALORI)), 1):
        kutular.append(kutu(i, (x - 48, GY - 48, 96, 96), tur, yay(0, dp.ekle(yay_im(108, GR, GW, *GA, renk)), x - 54, GY - 54, 108, GR, GW, GA, y_kod),
                            rakamlar(1, g, bos, x, GY - 9, r_kod)))
    kutular.append(kutu(4, (160, 352, 146, 60), KUTU_HAVA, liste(0, [dp.ekle(simge(54, *h)) for h in HAVALAR], 170, 352, HAVA, f=6),
                        rakamlar(1, sc, sbos, 254, 362, SICAK)))
    bilgi = pb((1, 3), (2, 0), *kutular)

    def tarih(no, y, r1, f1, aod):
        gr = takim(f1, 16, 28, r1); a = [dp.ekle(yazi(112, 28, s, f1, r1, True)) for s in k.AYLAR]
        return [liste(no, gr[:4], 168, y, k.GUN1, aod), liste(no + 1, gr, 184, y, k.GUN2, aod), liste(no + 2, a[:1] + a, 206, y, k.AY, aod)]
    seritler = [dp.ekle(q) for q in gun_seridi(TURUNCU, SONUK)]
    aod_serit = [dp.ekle(q) for q in gun_seridi("#A5653A", CIZGI1 if GECE else "#3F4A4F")]
    takvim = pb((1, 2), (2, 0), (4, b""), *tarih(0, 78, BEYAZ, font(24, 600), 0), liste(3, seritler[:1] + seritler, 114, 106, k.HAFTA),
                *tarih(4, 288, GRI, font(24, 300), 1), liste(7, aod_serit[:1] + aod_serit, 114, 150, k.HAFTA, 1),
                liste(8, [dp.ekle(q) for q in aod_havalar()], C - 18, 104, HAVA, 1),
                liste(9, [dp.ekle(q) for q in pil_cubuklari(120, 7, SONUK, CERCEVE)], C - 60, 336, PIL_KADEME, 1))

    fb, fa = font(110, 600, 92), font(110, 300, 92); st, dk = takim(fb, 63, 88, BEYAZ), takim(fb, 63, 88, TURKUAZ)
    sn = takim(font(38, 500), 23, 36, TURUNCU); nk, ank = [dp.ekle(yazi(22, 88, ":", ff, rr)) for ff, rr in ((fb, GRI), (fa, GRI))]
    ao = takim(fa, 63, 88, "#A89C88" if GECE else "#B8C2C5"); y = 138
    isaret = Image.new("RGBA", (26 * S, 236 * S)); d = ImageDraw.Draw(isaret)
    d.polygon([(4 * S, 3 * S), (22 * S, 3 * S), (13 * S, 24 * S)], fill=TURUNCU); isaret = isaret.resize((26, 236), Image.LANCZOS)
    zaman = pb((1, 1), (2, 0), (4, b""),
        liste(0, st[:3], 66, y, k.H1), liste(1, st, 129, y, k.H2), resim(2, nk, 192, y - 6), liste(3, dk[:6], 214, y, k.M1), liste(4, dk, 277, y, k.M2),
        liste(5, sn[:6], 352, 166, SN1), liste(6, sn, 375, 166, SN2), ibre(7, dp.ekle(isaret), 13, 233, IBRE_SN),
        liste(8, ao[:3], 96, 186, k.H1, 1), liste(9, ao, 159, 186, k.H2, 1), resim(10, ank, 222, 180, 1),
        liste(11, ao[:6], 244, 186, k.M1, 1), liste(12, ao, 307, 186, k.M2, 1))
    cfg = pb((1, arka), (1, bilgi), (1, takvim), (1, zaman), (2, AD), (3, AD)); assert len(cfg) < 65536
    tablo, veri = b"", b"UUUU\x01\x00\x00\x01"
    for r in dp.res: tablo += struct.pack("<II", len(veri), len(r)); veri += r
    return struct.pack("<HHIII", 2, len(cfg), len(tablo), len(veri), 0) + cfg + tablo + veri

# ---------- saat taklidi: uretilen dosyayi yeniden cozer ----------
ONBELLEK = {}
def benzet(bin_, d, aod=0):
    _, xl, ml, bl, _ = struct.unpack_from("<HHIII", bin_)
    cfg, mp, data = bin_[16:16 + xl], bin_[16 + xl:16 + xl + ml], bin_[16 + xl + ml:]; assert len(data) == bl
    al = lambda b, f: [v for q, _, v in oku.fields(b) if q == f]
    tek = lambda b, f: al(b, f)[0]; imza = lambda v: v - (1 << 64) if v >> 63 else v; pt = lambda b: [c for *_, c in oku.fields(b)]
    def g(ad):
        o, s = struct.unpack_from("<II", mp, 8 * (int(ad) - 1)); ham = data[o:o + s]
        if ham not in ONBELLEK: ONBELLEK[ham] = oku.decode(ham)[3]
        return ONBELLEK[ham]
    ek = Image.new("RGBA", (N, N), "black")
    def koy(im, x, y):
        assert 0 <= x and 0 <= y and x + im.width <= N and y + im.height <= N, ("tasma", x, y, im.size); ek.alpha_composite(im, (x, y))
    def oge(o):
        t = tek(o, 2)
        if t == 1:
            v = tek(o, 4)
            if tek(v, 5) == aod: koy(g(tek(v, 1)), *pt(tek(v, 2)))
        elif t == 2:
            v = tek(o, 5)
            if tek(v, 6) == aod: koy(g(al(v, 1)[d[tek(v, 3)]]), *pt(tek(v, 2)))
        elif t == 5:
            v = tek(o, 8)
            if tek(v, 9) == aod:
                px, py = pt(tek(v, 3)); x, yy, w, h = pt(tek(v, 2)); mx, my = x + w // 2, yy + h // 2   # donme merkezi kutunun ortasi
                kat = Image.new("RGBA", (N, N)); kat.paste(g(tek(v, 1)), (mx - px, my - py))
                koy(kat.rotate(-360 * d[tek(v, 6)], Image.BICUBIC, center=(mx, my)), 0, 0)
        elif aod: pass
        elif t == 3:
            v = tek(o, 6); x, yy = pt(tek(v, 3)); r = d["r%d" % tek(v, 5)]
            ims = [g(tek(v, 6))] if r is None else [g(al(v, 1)[int(c)]) for c in str(r)]
            x -= sum(i.width for i in ims) // 2
            for i in ims: koy(i, x, yy); x += i.width
        elif t == 7:
            v = tek(o, 10); im = g(tek(v, 1)); x, yy, w, h = pt(tek(v, 2)); assert im.size == (w, h)
            a0, a1 = imza(tek(v, 6)), imza(tek(v, 7)); fr = d[tek(v, 8)]; m = Image.new("L", (w, h), 0)
            if fr > 0: ImageDraw.Draw(m).pieslice([-9, -9, w + 9, h + 9], a0 - 98, a0 + (a1 - a0) * fr - 90 + (8 if fr >= 1 else 0), fill=255)
            koy(Image.composite(im, Image.new("RGBA", (w, h)), m), x, yy)
        else: raise AssertionError(t)
    for w in al(cfg, 1):
        for o in al(w, 5): oge(o)
        for q in al(w, 8):
            for o in al(q, 6): oge(o)
    return ek

def ornek(sa, dk, sn, gun, ay_, hafta, pil, nabiz, adim, kal, sic, hava):
    d = k.ornek(sa, dk, gun, ay_, hafta, pil, nabiz, adim)
    d.update({SN1: sn // 10, SN2: sn % 10, IBRE_SN: sn / 60, HAVA: hava, "r4": sic, "r1": kal, YAY_NABIZ: min(1, (nabiz or 0) / 200), YAY_KALORI: min(1, (kal or 0) / 600),
              PIL_KADEME: round(pil / 10), IBRE_SA: (sa % 12 + dk / 60) / 12, IBRE_DK: dk / 60})
    return d

if __name__ == "__main__":
    siyah = Image.new("RGBA", (N, N), "black"); vitrin = ornek(10, 28, 36, 24, 12, 4, 85, 72, 7204, 412, 9, 0)
    kapak = benzet(kur(siyah, siyah.resize((250, 250))), vitrin)
    m = Image.new("L", (N * 2, N * 2), 0); ImageDraw.Draw(m).ellipse([0, 0, N * 2 - 1, N * 2 - 1], fill=255); m = m.resize((N, N), Image.LANCZOS)
    kapak.putalpha(m); ikili = kur(kapak, kapak.resize((250, 250), Image.LANCZOS))
    xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<HwTheme>
  <title>{AD}</title>
  <title-cn>{AD}</title-cn>
  <author>{k.YAZAR}</author>
  <designer>{k.YAZAR}</designer>
  <screen>HWHD09</screen>
  <version>2.1.1</version>
  <font>Default</font>
  <font-cn>默认</font-cn>
  <briefinfo>{{}}</briefinfo>
</HwTheme>
'''
    with zipfile.ZipFile(DOSYA, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("com.huawei.watchface", ikili); z.writestr("description.xml", xml)
        z.writestr("preview/cover.jpg", k.jpg(kapak, 960)); z.writestr("preview/icon_small.jpg", k.jpg(kapak, 250))
        z.writestr("preview/aod.jpg", k.jpg(benzet(ikili, vitrin, 1), 466))
    son = zipfile.ZipFile(DOSYA).read("com.huawei.watchface"); assert son == ikili
    dis = m.point(lambda q: 255 if q < 128 else 0)
    def denet(d, a):
        im = benzet(son, d, a).convert("RGB"); fark = ImageChops.multiply(im.convert("L").point(lambda q: 255 if q > 12 else 0), dis)
        assert fark.getbbox() is None, ("daire disi", a, fark.getbbox())
    for i in range(60): denet(ornek(i % 24, i, i, i % 31 + 1, i % 12 + 1, i % 7 + 1, 100, 200, 99999, 9999, 38, i % 28), i % 2)
    for i in range(28): denet(ornek(23, 59, 59, 30, i % 12 + 1, i % 7 + 1, 9, None, 0, None, None, i), 0)
    haller = [(vitrin, 0), (ornek(23, 59, 8, 30, 9, 3, 100, 188, 12345, 1250, 34, 18), 0), (ornek(4, 7, 51, 1, 1, 1, 9, None, 0, 0, None, 26), 0), (vitrin, 1)]
    say = Image.new("RGB", (4 * 480 + 14, 494), "#3A3936")
    for i, (d, a) in enumerate(haller): say.paste(benzet(son, d, a).convert("RGB"), (14 + i * 480, 14), m)
    say.save(ONIZLEME)
    s = Image.new("RGB", (14 * 58, 116), "black")
    for i, h in enumerate(HAVALAR): t = simge(54, *h); s.paste(t, (i % 14 * 58, i // 14 * 58), t)
    s.save("simgeler_kokpit_gece.png" if GECE else "simgeler_kokpit.png"); print(DOSYA, len(ikili), "bayt ikili; denetim tamam")
