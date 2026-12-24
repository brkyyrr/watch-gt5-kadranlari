"""Tanıtım görsellerini çizer (kapak, kurulum adımları, hep açık ekran). Kadranları ../kadranlar klasöründen okur. Çalıştır: python tanitim.py"""
from ortak import *
import kadran_kokpit as kk, struct
KOK = os.path.dirname(YOL); CIK = os.path.join(KOK, "onizleme"); D = 2
KOYU, KART, CIZ, BEYAZ, GRI, VUR, TUR = "#0E1116", "#171C24", "#2A323E", "#F3F5F7", "#A3ADB8", "#FF9445", "#3FE0D0"
def ft(boy, kalin=400):
    f = ImageFont.truetype(os.path.join(YOL, "yazi_tipi", "RobotoFlex-Regular.ttf"), boy * D); f.set_variation_by_axes([max(8, min(144, boy)), kalin, 0, 100] + [a["default"] for a in f.get_variation_axes()[4:]]); return f
EN_KOD = dict(kobalt_blok="Kobalt Blok", kokpit_gece="Kokpit Gece", kasif="Kâşif", safak="Şafak", nabiz="Nabız", yorunge="Yörünge")
def dilli(kod): return os.path.join("en", k.ADLAR[EN_KOD.get(kod, kod.capitalize())].lower().replace(" ", "_")) if INGILIZCE else kod
INGILIZCE = False
def kadran(kod, boy, aod=0, sn=36):
    ikili = zipfile.ZipFile(os.path.join(KOK, "kadranlar", dilli(kod) + ".hwt")).read("com.huawei.watchface"); im = kk.benzet(ikili, kk.ornek(10, 9, sn, 24, 12, 4, 85, 72, 7204, 412, 9, 0), aod)
    m = Image.new("L", (N * 3, N * 3), 0); ImageDraw.Draw(m).ellipse([3, 3, N * 3 - 4, N * 3 - 4], fill=255); im.putalpha(m.resize((N, N), Image.LANCZOS)); return im.resize((boy * D, boy * D), Image.LANCZOS)
def saat(kod, boy, aod=0, sn=36):
    """Sade bir saat gövdesi içinde kadran; boy: ekran çapı"""
    p = boy * .075; w = int(boy + 2 * p) + 14; B = 4; im = Image.new("RGBA", (w * B, w * B)); d = ImageDraw.Draw(im); c = w / 2; r = boy / 2 + p
    d.rounded_rectangle([(c + r - 4) * B, (c - boy * .19) * B, (c + r + 6) * B, (c - boy * .07) * B], 3 * B, fill="#59626E")
    for q, renk_ in ((0, "#59626E"), (2, "#2B313A"), (p * .55, "#0A0C0F")): d.ellipse([(c - r + q) * B, (c - r + q) * B, (c + r - q) * B, (c + r - q) * B], fill=renk_)
    im = im.resize((w * D, w * D), Image.LANCZOS); k_ = kadran(kod, boy, aod, sn); im.alpha_composite(k_, ((im.width - k_.width) // 2, (im.height - k_.height) // 2)); return im
def zemin(w, h, renk_=KOYU):
    im = Image.new("RGBA", (w * D, h * D), renk_); return im, ImageDraw.Draw(im)
def orta(im, k_, x, y): im.alpha_composite(k_, (int(x * D - k_.width / 2), int(y * D - k_.height / 2)))
def satirlar(d, x, y, s, f, renk_, ara, anchor="ls"):
    for i, t in enumerate(s.split("\n")): d.text((x * D, (y + i * ara) * D), t, font=f, fill=renk_, anchor=anchor)
def yaz(im, ad): im.convert("RGB").save(os.path.join(CIK, ad), optimize=True); print(ad, im.size)

M = {"tr": dict(ek="", b1="Watch GT 5 için\n12 ücretsiz kadran", b2="Altısı hareketli. Hepsi Türkçe.\nReklam yok, kaynak kodu açık.",
        ad=[("İndirin", "Seçtiğiniz kadranın\nindirme bağlantısına dokunun"), ("Uygulama Yöneticisi", "Gadgetbridge'de saatinizin\naltındaki simgeye dokunun"), ("Kurun", "Kur'a dokunun, dosyayı\nseçin, yeniden Kur'a dokunun"), ("Saatte seçin", "Ekrana uzun basın,\nkaydırıp kadranı bulun")], indir="girdap.hwt", inen="İndirildi", saat="Saatim", bag="Bağlı", kur="Kur", uz="uzun basın", ad3="Girdap"),
     "en": dict(ek="_en", b1="12 free faces for\nthe Watch GT 5", b2="Six are animated. English and Turkish.\nNo ads, open source.",
        ad=[("Download", "Tap the download link\nunder the face you like"), ("App Manager", "In Gadgetbridge, tap the\nicon under your watch"), ("Install", "Tap Install, pick the file,\nthen tap Install again"), ("Select", "Press and hold the screen,\nswipe to the new face")], indir="vortex.hwt", inen="Downloaded", saat="My watch", bag="Connected", kur="Install", uz="press and hold", ad3="Vortex")}
def kapak(m):
    im, d = zemin(1280, 480); x, y, r = izgara(1280 * D, 480 * D, 930 * D, 230 * D); g = np.exp(-(r / (420 * D)) ** 2)[..., None]; im.alpha_composite(resme(renk(KOYU) * (1 - g) + renk("#233047") * g, adim=1)); d = ImageDraw.Draw(im)
    satirlar(d, 56, 196, m["b1"], ft(46, 750), BEYAZ, 56); satirlar(d, 58, 308, m["b2"], ft(20, 400), GRI, 30)
    for kod, px, py, b in (("poyraz", 632, 356, 128), ("nabiz", 1180, 366, 138), ("safak", 666, 138, 150), ("meridyen", 1166, 136, 160), ("girdap", 806, 262, 212), ("kasif", 1000, 246, 262)): orta(im, saat(kod, b), px, py)
    yaz(im, f"kapak{m['ek']}.png")
def adimlar(m):
    im, d = zemin(1280, 470); W = 290
    for i, (bas, acik) in enumerate(m["ad"]):
        x = 30 + i * (W + 20); d.rounded_rectangle([x * D, 24 * D, (x + W) * D, 446 * D], 20 * D, fill=KART, outline=CIZ, width=D); cx = x + W / 2
        d.ellipse([(x + 20) * D, 44 * D, (x + 54) * D, 78 * D], fill=VUR); d.text(((x + 37) * D, 61.5 * D), str(i + 1), font=ft(19, 800), fill="#1A1208", anchor="mm"); d.text(((x + 66) * D, 62 * D), bas, font=ft(21, 700), fill=BEYAZ, anchor="lm"); satirlar(d, cx, 398, acik, ft(16, 450), GRI, 22, "ms")
        P = lambda a, b, c_, e: [(cx + a) * D, b * D, (cx + c_) * D, e * D]
        if i < 3: d.rounded_rectangle(P(-78, 96, 78, 368), 20 * D, fill="#59626E"); d.rounded_rectangle(P(-74, 100, 74, 364), 17 * D, fill="#0B0E13"); d.ellipse(P(-4, 107, 4, 115), fill="#2B313A")
        if i == 0:
            orta(im, kadran("girdap", 106), cx, 184); d.rounded_rectangle(P(-58, 256, 58, 292), 10 * D, fill=TUR); d.text((cx * D, 274 * D), m["indir"], font=ft(14, 700), fill="#06221F", anchor="mm")
            d.line([cx * D, 304 * D, cx * D, 324 * D], fill=BEYAZ, width=3 * D); d.polygon([((cx - 8) * D, 320 * D), ((cx + 8) * D, 320 * D), (cx * D, 331 * D)], fill=BEYAZ); d.text((cx * D, 346 * D), m["inen"], font=ft(12, 500), fill=GRI, anchor="mm")
        if i == 1:
            d.rounded_rectangle(P(-64, 136, 64, 262), 12 * D, fill="#1B222C"); orta(im, kadran("kasif", 44), cx - 36, 168); d.text(((cx - 6) * D, 160 * D), m["saat"], font=ft(14, 700), fill=BEYAZ, anchor="lm"); d.text(((cx - 6) * D, 179 * D), m["bag"], font=ft(12, 450), fill=TUR, anchor="lm")
            for j in range(3):
                q = -40 + j * 40; sec = j == 1; d.rounded_rectangle(P(q - 15, 214, q + 15, 244), 8 * D, fill=VUR if sec else "#2A323E")
                if sec:
                    for a in (0, 1):
                        for b in (0, 1): d.rounded_rectangle(P(q - 8 + a * 9, 221 + b * 9, q - 1 + a * 9, 228 + b * 9), 2 * D, fill="#1A1208")
                else: d.ellipse(P(q - 5, 224, q + 5, 234), fill="#59626E")
            d.ellipse(P(-22, 207, 22, 251), outline=VUR, width=2 * D)
            for j in range(2): d.rounded_rectangle(P(-64, 276 + j * 36, 64, 304 + j * 36), 9 * D, fill="#141A22")
        if i == 2:
            orta(im, kadran("girdap", 112), cx, 194); d.text((cx * D, 270 * D), m["ad3"], font=ft(16, 700), fill=BEYAZ, anchor="mm"); d.rounded_rectangle(P(-46, 292, 46, 328), 18 * D, fill=VUR); d.text((cx * D, 310 * D), m["kur"], font=ft(15, 750), fill="#1A1208", anchor="mm")
        if i == 3:
            for yy, k_ in ((92, -1), (290, 1)): d.polygon([((cx - 50) * D, (yy + (24 if k_ < 0 else 0)) * D), ((cx + 50) * D, (yy + (24 if k_ < 0 else 0)) * D), ((cx + 42) * D, (yy + (0 if k_ < 0 else 46)) * D), ((cx - 42) * D, (yy + (0 if k_ < 0 else 46)) * D)], fill="#2B313A")
            orta(im, saat("girdap", 172), cx, 204); ek = Image.new("RGBA", im.size); e = ImageDraw.Draw(ek)
            for r, al in ((30, 60), (21, 110), (12, 235)): e.ellipse([(cx + 26 - r) * D, (244 - r) * D, (cx + 26 + r) * D, (244 + r) * D], fill=(255, 255, 255, al))
            im.alpha_composite(ek); d = ImageDraw.Draw(im); d.rounded_rectangle(P(-62, 338, 62, 364), 13 * D, fill="#2A323E"); d.text((cx * D, 351 * D), m["uz"], font=ft(13, 650), fill=BEYAZ, anchor="mm")
    yaz(im, f"adimlar{m['ek']}.png")
def hep_acik():
    K = "meridyen kasif girdap safak nabiz poyraz".split(); im, d = zemin(1280, 236)
    for i, a in enumerate(K): orta(im, saat(a, 160, 1), 113 + i * 211, 118)
    yaz(im, "hep_acik_en.png" if INGILIZCE else "hep_acik.png")
def sade():
    for a in "pilot saha yorunge kokpit kokpit_gece kobalt_blok".split():
        im, d = zemin(150, 150, "#17181A"); im.paste(kadran(a, 146).convert("RGB"), (4, 4), kadran(a, 146)); yaz(im, dilli(a) + ".png")
if __name__ == "__main__":
    for dil, m in M.items(): INGILIZCE = dil == "en"; kapak(m); adimlar(m); hep_acik(); sade()
