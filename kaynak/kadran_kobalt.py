"""Kobalt Blok kadrani: ust uste dev saat/dakika, sagda mavi veri blogu.
Calistir: python -X utf8 kadran_kobalt.py   (ortak parcalar kadran_uret.py'den gelir)"""
import struct, zipfile
from PIL import Image, ImageDraw
import kadran_uret as k
import kadran_kokpit as kk
from kadran_uret import pb, nokta, yazi, font, N

AD, DOSYA, ONIZLEME = "Kobalt Blok", "kobalt_blok.hwt", "onizleme_kobalt.png"
DOSYA, ONIZLEME, AD = k.kodu(DOSYA[:-4], AD) + ".hwt", "onizleme_%s.png" % k.kodu(ONIZLEME[9:-4], AD), k.adi(AD)
KREM, BUZ, KOBALT, KOYU = "#F6F1E4", "#C9D4FF", "#2446E0", "#1A34AB"
BLOK_X, ORTA = 284, 360                          # mavi blogun sol kenari, blok yazilarinin ortasi
RX, RW, RH, SAAT_Y, DAK_Y = 70, 100, 150, 74, 242  # dev rakamlarin yeri ve kutusu

def ornek(*a):
    d = k.ornek(*a); d.update({kk.HAVA: a[3] % 28, kk.PIL_KADEME: round(a[5] / 10)}); return d

def kur(kapak, kucuk):
    dp = k.Depo(); assert dp.ekle(kucuk) == "001"
    zemin = Image.new("RGBA", (N, N), "black")
    ImageDraw.Draw(zemin).rectangle([BLOK_X, 0, N, N], fill=KOBALT)
    zemin.alpha_composite(k.halka(k.R, k.G, *k.ADIMYAY, KOYU))
    for y, s in ((236, "NABIZ"), (298, "ADIM"), (360, "PİL %")):
        zemin.alpha_composite(yazi(90, 20, s, font(16, 500), BUZ), (ORTA - 45, y))
    ImageDraw.Draw(zemin).rectangle([ORTA - 44, 188, ORTA + 43, 189], fill=BUZ)
    r_zemin, r_kapak = dp.ekle(zemin), dp.ekle(kapak)
    r_siyah = dp.ekle(Image.new("RGBA", (N, N), "black"))

    def resim(no, r, x, y, aod=0): return pb((1, no), (2, 1), (4, pb((1, r), (2, nokta(x, y)), (5, aod))))
    def liste(no, rs, x, y, veri, aod=0):
        return (5, pb((1, no), (2, 2), (5, pb(*[(1, r) for r in rs], (2, nokta(x, y)), (3, veri), (6, aod)))))
    def rakamlar(no, rs, bos, x, y, veri):
        return pb((1, no), (2, 3), (6, pb(*[(1, r) for r in rs], (3, nokta(x, y)), (4, 1), (5, veri),
                                          (6, bos), (7, 0), (8, 0), (13, 0))))
    def yay(no, r, a, veri):
        return pb((1, no), (2, 7), (10, pb((1, r), (2, nokta(0, 0, N, N)), (3, nokta(N // 2, N // 2)),
                  (4, k.R), (5, k.G), (6, a[0]), (7, a[1]), (8, veri), (12, 0), (13, 1), (15, 1))))
    def kutu(no, alan, tur, *og): return (8, pb((1, no), (2, 0), (5, nokta(*alan)), *[(6, o) for o in og], (8, tur)))
    def takim(f, w, h, renk): return [dp.ekle(yazi(w, h, str(i), f, renk)) for i in range(10)]

    arka = pb((1, 0), (2, 0), (4, r_kapak), (5, resim(0, r_zemin, 0, 0)), (5, resim(1, r_siyah, 0, 0, 1)))

    f = font(32, 600); v = takim(f, 18, 32, KREM); bos = dp.ekle(yazi(40, 32, "--", f, BUZ))
    bilgi = pb((1, 3), (2, 0),
        kutu(0, (BLOK_X + 16, 200, 120, 58), k.KUTU_NABIZ, rakamlar(0, v, bos, ORTA, 204, k.NABIZ)),
        kutu(1, (BLOK_X + 16, 262, 120, 58), k.KUTU_ADIM, yay(0, dp.ekle(k.halka(k.R, k.G, *k.ADIMYAY, KREM)), k.ADIMYAY, k.YAY_ADIM),
             rakamlar(1, v, bos, ORTA, 266, k.ADIM)),
        kutu(2, (BLOK_X + 16, 324, 120, 58), k.KUTU_PIL, rakamlar(0, v, bos, ORTA, 328, k.PIL)))

    def tarih(no, gun_f, renk1, renk2, aod):     # gun rakami, ay, hafta gunu: hepsi blok ortasinda
        g = takim(gun_f, 27, 46, renk1)
        ay = [dp.ekle(yazi(96, 24, s, font(20, 600), renk1)) for s in k.AYLAR]
        hf = [dp.ekle(yazi(110, 22, s, font(17, 400), renk2)) for s in k.GUNLER]
        return [liste(no, g[:4], ORTA - 27, 82, k.GUN1, aod), liste(no + 1, g, ORTA, 82, k.GUN2, aod),
                liste(no + 2, ay[:1] + ay, ORTA - 48, 132, k.AY, aod), liste(no + 3, hf[:1] + hf, ORTA - 55, 158, k.HAFTA, aod)]
    takvim = pb((1, 2), (2, 0), (4, b""), *tarih(0, font(46, 700), KREM, BUZ, 0),
                *tarih(4, font(46, 300), "#8088A8", "#5C6382", 1),
                liste(8, [dp.ekle(q) for q in kk.aod_havalar()], ORTA - 18, 204, kk.HAVA, 1),
                liste(9, [dp.ekle(q) for q in kk.pil_cubuklari(90, 7, "#6F7BB8", "#1C2033")], ORTA - 45, 262, kk.PIL_KADEME, 1))

    def saat(no, f1, f2, r1, r2, aod):
        a, b = takim(f1, RW, RH, r1), takim(f2, RW, RH, r2)
        return [liste(no, a[:3], RX, SAAT_Y, k.H1, aod), liste(no + 1, a, RX + RW, SAAT_Y, k.H2, aod),
                liste(no + 2, b[:6], RX, DAK_Y, k.M1, aod), liste(no + 3, b, RX + RW, DAK_Y, k.M2, aod)]
    zaman = pb((1, 1), (2, 0), (4, b""), *saat(0, font(202, 700, 88), font(202, 300, 88), KREM, KREM, 0),
               *saat(4, font(202, 300, 88), font(202, 300, 88), "#A9A69C", "#6F7BB8", 1))

    cfg = pb((1, arka), (1, bilgi), (1, takvim), (1, zaman), (2, AD), (3, AD)); assert len(cfg) < 65536
    tablo, veri = b"", b"UUUU\x01\x00\x00\x01"
    for r in dp.res: tablo += struct.pack("<II", len(veri), len(r)); veri += r
    return struct.pack("<HHIII", 2, len(cfg), len(tablo), len(veri), 0) + cfg + tablo + veri

if __name__ == "__main__":
    siyah = Image.new("RGBA", (N, N), "black"); vitrin = ornek(10, 28, 24, 12, 4, 85, 72, 7204)
    kapak = k.benzet(kur(siyah, siyah.resize((250, 250))), vitrin)
    m = Image.new("L", (N * 2, N * 2), 0); ImageDraw.Draw(m).ellipse([0, 0, N * 2 - 1, N * 2 - 1], fill=255)
    m = m.resize((N, N), Image.LANCZOS); kapak.putalpha(m)
    ikili = kur(kapak, kapak.resize((250, 250), Image.LANCZOS))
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
        z.writestr("preview/aod.jpg", k.jpg(k.benzet(ikili, vitrin, 1), 466))
    son = zipfile.ZipFile(DOSYA).read("com.huawei.watchface"); assert son == ikili
    # yuvarlak ekranin disina tasan yazi var mi: daire disinda zeminden farkli piksel kalmamali
    from PIL import ImageChops
    dis = m.point(lambda p: 255 if p < 128 else 0); taban = {}
    def denet(d, aod):
        im = k.benzet(son, d, aod).convert("RGB")
        ref = Image.new("RGB", (N, N))
        if not aod: ImageDraw.Draw(ref).rectangle([BLOK_X, 0, N, N], fill=KOBALT)
        fark = ImageChops.multiply(ImageChops.difference(im, ref).convert("L").point(lambda p: 255 if p > 12 else 0), dis)
        assert fark.getbbox() is None, ("daire disi", d, aod, fark.getbbox())
    for h in range(24): denet(ornek(h, (h * 7) % 60, 28, 5, 4, 100, 200, 99999), h % 2)
    for i in range(10): denet(ornek(i, i * 5 + i % 5, i + 10, 1, 1, i, None, i), 0); denet(ornek(i, 59 - i, 8, 6, 6, i, 88, 88888), 1)
    for ay in range(1, 13):
        for hf in range(1, 8): denet(ornek(0, 0, 31, ay, hf, 100, 200, 99999), hf % 2)
    haller = [(vitrin, 0), (ornek(23, 59, 30, 9, 3, 100, 188, 12345), 0), (ornek(4, 7, 1, 1, 1, 9, None, 0), 0), (vitrin, 1)]
    say = Image.new("RGB", (4 * 480 + 14, 494), "#3A3936")
    for i, (d, a) in enumerate(haller): say.paste(k.benzet(son, d, a).convert("RGB"), (14 + i * 480, 14), m)
    say.save(ONIZLEME); print(DOSYA, len(ikili), "bayt ikili; denetim tamam")
