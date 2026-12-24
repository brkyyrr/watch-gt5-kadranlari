"""Huawei Watch GT 5 (466x466) icin .hwt kadran uretir. Calistir: python kadran_uret.py
Renk, yazi ve yerlesim asagidaki sabitlerde ve kur() icinde."""
import io, math, os, struct, sys, zipfile
from PIL import Image, ImageDraw, ImageFont
import hwt_oku as oku

AD, YAZAR, DOSYA = "Amber Dijital", "brkyyrr", "amber_dijital.hwt"
N, S = 466, 4
EN = .92                                         # yazi tipi genislik carpani

# ---------- dil: DIL=en ortam degiskeni Ingilizce surumu uretir ----------
DIL = os.environ.get("DIL", "tr")
CEVIRI = dict(zip("""OCAK ŞUBAT MART NİSAN MAYIS HAZİRAN TEMMUZ AĞUSTOS EYLÜL EKİM KASIM ARALIK PAZARTESİ SALI ÇARŞAMBA PERŞEMBE CUMA CUMARTESİ PAZAR
OCA ŞUB MAR NİS MAY HAZ TEM AĞU EYL EKİ KAS ARA PZT SAL ÇAR PER CUM CMT PAZ
ADIM NABIZ KALORİ PİL SN ATIM/DK °C İST TAŞ CAİ RİO KİR""".split(), """JANUARY FEBRUARY MARCH APRIL MAY JUNE JULY AUGUST SEPTEMBER OCTOBER NOVEMBER DECEMBER MONDAY TUESDAY WEDNESDAY THURSDAY FRIDAY SATURDAY SUNDAY
JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC MON TUE WED THU FRI SAT SUN
STEPS HEART KCAL BAT SEC BPM ° IST TAS CAI RIO KIR""".split())); CEVIRI["PİL %"] = "BATT %"
ADLAR = {"Meridyen": "Meridian", "Kâşif": "Explorer", "Girdap": "Vortex", "Şafak": "Dawn", "Nabız": "Pulse", "Poyraz": "Northeaster", "Pilot": "Pilot", "Saha": "Field",
         "Yörünge": "Orbit", "Kokpit": "Cockpit", "Kokpit Gece": "Cockpit Night", "Kobalt Blok": "Cobalt Block"}
def adi(ad): return ADLAR.get(ad, ad) if DIL == "en" else ad
def kodu(kod, ad): return adi(ad).lower().replace(" ", "_") if DIL == "en" else kod
AMBER, MINT, CORAL = "#FFB547", "#5FE0B7", "#FF6B5E"
WHITE, GREY, TRACK = "#F4F1EA", "#8E8C87", "#24231F"
AYLAR = "OCAK ŞUBAT MART NİSAN MAYIS HAZİRAN TEMMUZ AĞUSTOS EYLÜL EKİM KASIM ARALIK".split()
GUNLER = "PAZARTESİ SALI ÇARŞAMBA PERŞEMBE CUMA CUMARTESİ PAZAR".split()

# Saatin veri kodlari (ornek kadranlardan okundu)
H1, H2, M1, M2 = 59, 60, 61, 62
AY, HAFTA, GUN1, GUN2 = 51, 52, 70, 71
ADIM, NABIZ, PIL = 0, 2, 5                      # rakam alanlari (PIL yalniz metin alaninda goruldu)
YAY_ADIM, YAY_PIL = 161, 163
KUTU_ADIM, KUTU_NABIZ, KUTU_PIL = 10, 11, 17    # dokununca acilan bolum

# ---------- protobuf ----------
def vi(v):
    v &= (1 << 64) - 1; o = bytearray()
    while v > 127: o.append(v & 127 | 128); v >>= 7
    o.append(v); return bytes(o)

def pb(*items):
    o = b""
    for f, v in items:
        if isinstance(v, int): o += vi(f << 3) + vi(v)
        else:
            if isinstance(v, str): v = v.encode()
            o += vi(f << 3 | 2) + vi(len(v)) + v
    return o

def nokta(*v): return pb(*enumerate(v, 1))

# ---------- gorseller ----------
class Depo:
    def __init__(self): self.res, self.idx = [], {}
    def ekle(self, im):
        b = kodla(im)
        if b not in self.idx: self.res.append(b); self.idx[b] = "%03d" % len(self.res)
        return self.idx[b]

def kodla(im):
    im = im.convert("RGBA"); w, h = im.size
    px = struct.unpack("<%dI" % (w * h), im.tobytes("raw", "BGRA"))
    o, i = bytearray(struct.pack("<IHH", 0x88882345, w, h)), 0
    while i < len(px):
        j = i + 1
        while j < len(px) and px[j] == px[i]: j += 1
        if j - i > 2 or px[i] == oku.RLE: o += struct.pack("<III", oku.RLE, px[i], j - i)
        else: o += struct.pack("<I", px[i]) * (j - i)
        i = j
    return bytes(o)

def font(size, weight=400, width=100):
    f = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), "yazi_tipi", "RobotoFlex-Regular.ttf"), size * S)
    f.set_variation_by_axes([max(8, min(144, size)), weight, 0, width * EN] + [a["default"] for a in f.get_variation_axes()[4:]]); return f

def tuval(w, h, renk=(0, 0, 0, 0)):
    im = Image.new("RGBA", (w * S, h * S), renk); return im, ImageDraw.Draw(im)

def kucult(im): return im.resize((im.width // S, im.height // S), Image.LANCZOS)

def yazi(w, h, s, f, renk, sola=False):
    """Yaziyi buyuk harf yuksekligine gore w x h kutuya ortalar; tasarsa hata verir."""
    if DIL == "en": s = CEVIRI.get(s, s)
    p = 40 * S                                   # tasmayi gorebilmek icin genis tuvalde ciz
    m = Image.new("L", (w * S + 2 * p, h * S + 2 * p), 0)
    y = h * S / 2 - f.getbbox("H", anchor="ls")[1] / 2
    ImageDraw.Draw(m).text((p + (S if sola else w * S / 2), p + y), s, font=f, fill=255, anchor="ls" if sola else "ms")
    b = m.getbbox()
    if not sola:                                 # gorunen kismi yatayda tam ortala
        k = (b[0] + b[2]) // 2 - (p + w * S // 2); m = m.transform(m.size, Image.AFFINE, (1, 0, k, 0, 1, 0)); b = m.getbbox()
    if max(p - b[0], b[2] - p - w * S) > 0:       # az tasan yaziyi yatayda daralt
        o = min(1, (w * S - 4) / (b[2] - b[0])); x0 = p if sola else p + w * S / 2; assert o > .8, ("yazi cok genis", s, w)
        m = m.transform(m.size, Image.AFFINE, (1 / o, 0, (b[0] if sola else x0) - x0 / o, 0, 1, 0), Image.BICUBIC); b = m.getbbox()
    t = S                                        # cengel ve sapkada 1 piksele kadar pay
    assert b[0] >= p - t and b[1] >= p - t and b[2] <= p + w * S + t and b[3] <= p + h * S + t, ("yazi sigmadi", s, b, w, h)
    m = m.crop((p, p, p + w * S, p + h * S))
    im = Image.new("RGBA", (w, h), renk); im.putalpha(m.resize((w, h), Image.LANCZOS)); return im

def halka(r, w, a0, a1, renk):
    """Saat acisi (0=ust, saat yonu) ile uclari yuvarlak yay."""
    m = Image.new("L", (N * S, N * S), 0); d = ImageDraw.Draw(m); c = N / 2
    lo, hi = sorted((a0, a1))
    d.arc([(c - r - w / 2) * S] * 2 + [(c + r + w / 2) * S] * 2, lo - 90, hi - 90, fill=255, width=w * S)
    for a in (lo, hi):
        x, y = c + r * math.sin(math.radians(a)), c - r * math.cos(math.radians(a))
        d.ellipse([(x - w / 2) * S, (y - w / 2) * S, (x + w / 2) * S, (y + w / 2) * S], fill=255)
    im = Image.new("RGBA", (N, N), renk); im.putalpha(m.resize((N, N), Image.LANCZOS)); return im

# ---------- kadran ----------
R, G = 219, 10                                   # yay yaricapi ve kalinligi
PILYAY, ADIMYAY = (215, 325), (145, 35)          # bastan sona dolma yonu

def kur(kapak, kucuk):
    dp = Depo()
    r_kucuk = dp.ekle(kucuk); assert r_kucuk == "001"

    zemin = Image.new("RGBA", (N, N), "black")
    for a in (PILYAY, ADIMYAY): zemin.alpha_composite(halka(R, G, *a, TRACK))
    for x, s in ((120, "PİL %"), (233, "NABIZ"), (346, "ADIM")):
        zemin.alpha_composite(yazi(90, 24, s, font(18, 500), GREY), (x - 45, 355))
    r_zemin, r_kapak = dp.ekle(zemin), dp.ekle(kapak)
    r_siyah = dp.ekle(Image.new("RGBA", (N, N), "black"))

    def resim_ogesi(no, r, x, y, aod=0): return pb((1, no), (2, 1), (4, pb((1, r), (2, nokta(x, y)), (5, aod))))
    def liste(no, rs, x, y, veri, aod=0):
        return pb((1, no), (2, 2), (5, pb(*[(1, r) for r in rs], (2, nokta(x, y)), (3, veri), (6, aod))))
    def rakamlar(no, rs, bos, x, y, veri):       # x: sayinin ortasi
        return pb((1, no), (2, 3), (6, pb(*[(1, r) for r in rs], (3, nokta(x, y)), (4, 1), (5, veri),
                                          (6, bos), (7, 0), (8, 0), (13, 0))))
    def yay(no, r, a, veri):
        return pb((1, no), (2, 7), (10, pb((1, r), (2, nokta(0, 0, N, N)), (3, nokta(N // 2, N // 2)),
                  (4, R), (5, G), (6, a[0]), (7, a[1]), (8, veri), (12, 0), (13, 1), (15, 1))))
    def kutu(no, alan, tur, *ogeler): return pb((1, no), (2, 0), (5, nokta(*alan)), *[(6, o) for o in ogeler], (8, tur))
    def takim(f, w, h, renk): return [dp.ekle(yazi(w, h, str(i), f, renk)) for i in range(10)]

    arka = pb((1, 0), (2, 0), (4, r_kapak), (5, resim_ogesi(0, r_zemin, 0, 0)), (5, resim_ogesi(1, r_siyah, 0, 0, 1)))

    def veri_rakam(renk):
        f = font(36, 600); return takim(f, 21, 38, renk), dp.ekle(yazi(42, 38, "--", f, GREY))
    p, pb_ = veri_rakam(MINT); n, nb = veri_rakam(CORAL); a, ab = veri_rakam(AMBER)
    bilgi = pb((1, 3), (2, 0),
        (8, kutu(0, (70, 305, 100, 80), KUTU_PIL, yay(0, dp.ekle(halka(R, G, *PILYAY, MINT)), PILYAY, YAY_PIL), rakamlar(1, p, pb_, 120, 316, PIL))),
        (8, kutu(1, (183, 305, 100, 80), KUTU_NABIZ, rakamlar(0, n, nb, 233, 316, NABIZ))),
        (8, kutu(2, (296, 305, 100, 80), KUTU_ADIM, yay(0, dp.ekle(halka(R, G, *ADIMYAY, AMBER)), ADIMYAY, YAY_ADIM), rakamlar(1, a, ab, 346, 316, ADIM))))

    # tarih: "22" + "ARALIK" yan yana, altinda gun adi; sonda her zaman acik ekran kopyasi
    def tarih(no, x, gw, y1, y2, f1, f2, renk1, renk2, aod):
        g = takim(f1, gw, 36, renk1)
        ay = [dp.ekle(yazi(118, 36, s, f1, renk1, True)) for s in AYLAR]
        hf = [dp.ekle(yazi(150, 32, s, f2, renk2)) for s in GUNLER]
        return [(5, liste(no, g[:4], x, y1, GUN1, aod)), (5, liste(no + 1, g, x + gw, y1, GUN2, aod)),
                (5, liste(no + 2, ay[:1] + ay, x + 2 * gw + 7, y1, AY, aod)), (5, liste(no + 3, hf[:1] + hf, 158, y2, HAFTA, aod))]
    takvim = pb((1, 2), (2, 0), (4, b""),
        *tarih(0, 176, 16, 74, 108, font(26, 600), font(22, 400), WHITE, GREY, 0),
        *tarih(4, 184, 13, 294, 326, font(22, 400), font(20, 400), "#77746E", "#5E5B56", 1))

    st, dk = takim(font(152, 700, 82), 64, 116, WHITE), takim(font(152, 300, 82), 64, 116, AMBER)
    ao = takim(font(118, 300, 88), 54, 92, "#B9B6AF")
    iki = dp.ekle(yazi(26, 92, ":", font(118, 300, 88), "#B9B6AF"))
    zaman = pb((1, 1), (2, 0), (4, b""),
        (5, liste(0, st[:3], 99, 167, H1)), (5, liste(1, st, 163, 167, H2)),
        (5, liste(2, dk[:6], 239, 167, M1)), (5, liste(3, dk, 303, 167, M2)),
        (5, liste(4, ao[:3], 112, 180, H1, 1)), (5, liste(5, ao, 166, 180, H2, 1)),
        (5, resim_ogesi(6, iki, 220, 176, 1)),
        (5, liste(7, ao[:6], 246, 180, M1, 1)), (5, liste(8, ao, 300, 180, M2, 1)))

    cfg = pb((1, arka), (1, bilgi), (1, takvim), (1, zaman), (2, AD), (3, AD))
    tablo, veri = b"", b"UUUU\x01\x00\x00\x01"
    for r in dp.res: tablo += struct.pack("<II", len(veri), len(r)); veri += r
    assert len(cfg) < 65536
    return struct.pack("<HHIII", 2, len(cfg), len(tablo), len(veri), 0) + cfg + tablo + veri

# ---------- saat taklidi: uretilen dosyayi yeniden cozup cizer ----------
def benzet(bin_, d, aod=0):
    _, xl, ml, bl, _ = struct.unpack_from("<HHIII", bin_)
    cfg, mp, data = bin_[16:16 + xl], bin_[16 + xl:16 + xl + ml], bin_[16 + xl + ml:]
    assert len(data) == bl
    al = lambda b, f: [v for k, _, v in oku.fields(b) if k == f]
    tek = lambda b, f: al(b, f)[0]
    def g(ad):
        o, s = struct.unpack_from("<II", mp, 8 * (int(ad) - 1)); assert o + s <= bl
        im = oku.decode(data[o:o + s])[3]; assert im is not None; return im
    ek = Image.new("RGBA", (N, N), "black")
    def koy(im, x, y):
        assert 0 <= x and 0 <= y and x + im.width <= N and y + im.height <= N, ("tasma", x, y, im.size)
        ek.alpha_composite(im, (x, y))
    def oge(o):
        t = tek(o, 2)
        if t == 1:
            v = tek(o, 4)
            if tek(v, 5) == aod: koy(g(tek(v, 1)), *[c for *_, c in oku.fields(tek(v, 2))])
        elif t == 2:
            v = tek(o, 5)
            if tek(v, 6) == aod: koy(g(al(v, 1)[d[tek(v, 3)]]), *[c for *_, c in oku.fields(tek(v, 2))])
        elif t == 3 and not aod:
            v = tek(o, 6); x, y = [c for *_, c in oku.fields(tek(v, 3))]; r = d["r%d" % tek(v, 5)]
            ims = [g(tek(v, 6))] if r is None else [g(al(v, 1)[int(c)]) for c in str(r)]
            x -= sum(i.width for i in ims) // 2
            for i in ims: koy(i, x, y); x += i.width
        elif t == 7 and not aod:
            v = tek(o, 10); im = g(tek(v, 1)); a0, a1 = tek(v, 6), tek(v, 7); f = d[tek(v, 8)]
            m = Image.new("L", (N, N), 0); lo, hi = sorted((a0, a0 + (a1 - a0) * f))
            ImageDraw.Draw(m).pieslice([-9, -9, N + 9, N + 9], lo - 93 * (a1 > a0) - 90 * (a1 < a0), hi - 90 * (a1 > a0) - 87 * (a1 < a0), fill=255)
            koy(Image.composite(im, Image.new("RGBA", (N, N)), m), 0, 0)
    for w in al(cfg, 1):
        if tek(w, 1) == 3:
            for k in al(w, 8):
                for o in al(k, 6): oge(o)
        else:
            for o in al(w, 5): oge(o)
    return ek

def ornek(sa, dk, gun, ay, hafta, pil, nabiz, adim, hedef=10000):
    return {H1: sa // 10, H2: sa % 10, M1: dk // 10, M2: dk % 10, GUN1: gun // 10, GUN2: gun % 10, AY: ay, HAFTA: hafta,
            "r5": pil, "r2": nabiz, "r0": adim, YAY_PIL: pil / 100, YAY_ADIM: min(1, adim / hedef)}

def jpg(im, n):
    b = io.BytesIO(); im.convert("RGB").resize((n, n), Image.LANCZOS).save(b, "JPEG", quality=90); return b.getvalue()

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    bos = Image.new("RGBA", (N, N), "black"); vitrin = ornek(10, 8, 22, 12, 2, 85, 72, 7204)
    kapak = benzet(kur(bos, bos.resize((250, 250))), vitrin)          # once bos kapakla, sonra gercegiyle
    m = Image.new("L", (N * 2, N * 2), 0); ImageDraw.Draw(m).ellipse([0, 0, N * 2 - 1, N * 2 - 1], fill=255)
    kapak.putalpha(m.resize((N, N), Image.LANCZOS))
    ikili = kur(kapak, kapak.resize((250, 250), Image.LANCZOS))
    xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<HwTheme>
  <title>{AD}</title>
  <title-cn>{AD}</title-cn>
  <author>{YAZAR}</author>
  <designer>{YAZAR}</designer>
  <screen>HWHD09</screen>
  <version>2.1.1</version>
  <font>Default</font>
  <font-cn>默认</font-cn>
  <briefinfo>{{}}</briefinfo>
</HwTheme>
'''
    with zipfile.ZipFile(DOSYA, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("com.huawei.watchface", ikili); z.writestr("description.xml", xml)
        z.writestr("preview/cover.jpg", jpg(kapak, 960)); z.writestr("preview/icon_small.jpg", jpg(kapak, 250))
        z.writestr("preview/aod.jpg", jpg(benzet(ikili, vitrin, 1), 466))
    son = zipfile.ZipFile(DOSYA).read("com.huawei.watchface"); assert son == ikili
    for h in range(24):                                              # tum degerlerle tasma/eksik gorsel denetimi
        for mi in range(60): benzet(son, ornek(h, mi, 1, 1, 1, 1, None, 0), 1) if mi % 10 == h % 10 else None
    for ay in range(1, 13):
        for hf in range(8): benzet(son, ornek(0, 0, 31, ay, hf, 100, 200, 99999))
    haller = [(vitrin, 0), (ornek(23, 59, 30, 9, 3, 100, 188, 12345), 0), (ornek(4, 7, 1, 1, 1, 9, None, 0), 0), (vitrin, 1)]
    say = Image.new("RGB", (4 * 480 + 14, 494), "#3A3936"); m = m.resize((N, N), Image.LANCZOS)
    for i, (d, a) in enumerate(haller): say.paste(benzet(son, d, a).convert("RGB"), (14 + i * 480, 14), m)
    say.save("onizleme.png"); print(DOSYA, len(ikili), "bayt ikili; denetim tamam")
