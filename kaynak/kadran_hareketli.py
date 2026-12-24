"""Kasif, Girdap, Safak, Nabiz ve Poyraz: hareketli ozgun kadranlar. Calistir: python -X utf8 kadran_hareketli.py [kasif|girdap|safak|nabiz|poyraz]"""
from ortak import *
V = (k.ADIM, k.KUTU_ADIM), (k.NABIZ, k.KUTU_NABIZ), (kk.KALORI, kk.KUTU_KAL), (k.PIL, k.KUTU_PIL)
ADIM, NABIZ, KALORI, PIL = V
def deger(y, tur, x, yer, f, w, h, renk_, *ek):
    y.kutu((x - 45, yer - 6, 90, h + 26), tur[1], *ek, y.sayi(takim(f, w, h, renk_), yazi(2 * w + 8, h, "--", f, "#8A8A8A"), x, yer, tur[0]))
def hava(y, x, yer, boy, f, w, h, renk_, dx=8):
    y.kutu((x - boy, yer - 4, 2 * boy, boy + 8), kk.KUTU_HAVA, y.hal([simge(boy, *q) for q in HAVALAR], x - boy, yer, kk.HAVA), y.sayi(takim(f, w, h, renk_), yazi(2 * w + 8, h, "--", f, "#8A8A8A"), x + dx + w, yer + (boy - h) // 2, kk.SICAK))
    y.resim(yazi(w, h, "°", f, renk_), x + dx + 2 * w + 3, yer + (boy - h) // 2)

# ---------- KASIF: halkali gezegen, suzulen gezgin, kuyruklu yildiz, cevrede donen roket ----------
def gezgin(egim, el):
    """Suzulen uzay gezgini, 24'luk izgaraya benzer 100x120 alanda; el: kol acisi"""
    B, G1, CAM, TUR = "#EEF1F4", "#AEB9C4", "#12303F", "#FF9445"
    def boya(d):
        P = lambda *v: [q * S for q in v]; sn, cs = math.sin(math.radians(el)), math.cos(math.radians(el))
        d.rounded_rectangle(P(29, 48, 71, 86), 9 * S, fill="#7F8C99")                                    # sirt cantasi
        for x0, x1, yy in ((38, 34, 112), (62, 68, 108)): d.line(P(x0, 82, x1, yy), fill=G1, width=14 * S); d.ellipse(P(x1 - 9, yy - 5, x1 + 9, yy + 8), fill=B)
        d.line(P(34, 58, 18, 76), fill=G1, width=11 * S); d.ellipse(P(11, 70, 25, 84), fill=B)
        ex, ey = 66 + 26 * cs, 58 - 26 * sn; d.line(P(66, 58, ex, ey), fill=G1, width=11 * S); d.ellipse(P(ex - 7, ey - 7, ex + 7, ey + 7), fill=B)
        d.rounded_rectangle(P(33, 48, 67, 90), 11 * S, fill=B); d.rounded_rectangle(P(41, 62, 59, 74), 3 * S, fill="#2B3E4A"); d.ellipse(P(44, 65, 48, 69), fill=TUR); d.ellipse(P(52, 65, 56, 69), fill="#3FE0D0"); d.rectangle(P(33, 80, 67, 83), fill=TUR)
        d.ellipse(P(26, 6, 74, 54), fill=B); d.ellipse(P(32, 14, 68, 48), fill=CAM); d.arc(P(36, 18, 64, 44), 190, 260, fill="#7FD9E8", width=3 * S); d.ellipse(P(57, 34, 61, 38), fill="#FFB46B")
    return ciz(100, 120, boya).rotate(egim, Image.BICUBIC)

def kasif(kapak, kucuk):
    TUR, TRN, BUZ, GRI = "#3FE0D0", "#FF9445", "#EAF2F6", "#8FA3B0"
    y = Yapi(kapak, kucuk); q = random.Random(3); x, yy, r = izgara(); n = gurultu(21, kaba=3); b = np.clip(1 - np.abs(x * .55 + yy * .83 + (n - .5) * 190) / 120, 0, 1) ** 1.5 * n
    a = rampa(np.clip(b * 1.5, 0, 1), (0, "#020308"), (.35, "#0B1230"), (.7, "#2A1C52"), (1, "#5A3570")); z = resme(a)
    yl = yildizlar(4, 190, lambda a, b: not (70 < a < 396 and 118 < b < 300)); d_ = ciz(N, N, lambda d: yildiz_zemin(d, yl)); z.alpha_composite(d_)
    # halkali gezegen
    gx, gy, R = 346, 362, 60; X, Y = x + C - gx, yy + C - gy; m = np.hypot(X, Y); eg = math.radians(20); u, v = X * math.cos(eg) + Y * math.sin(eg), -X * math.sin(eg) + Y * math.cos(eg)
    bant = np.clip(.5 + .3 * np.sin(v / R * 9 + (gurultu(8, kaba=4) - .5) * 5) + .2 * np.sin(v / R * 23), 0, 1); isik = np.clip(.95 - (X * .7 + Y * .5) / R * .75, .07, 1.15)[..., None]
    halka = np.hypot(u, v / .28); hr = (halka > R * 1.32) & (halka < R * 1.98); hk = np.clip(.55 + .45 * np.sin(halka * .9), .12, 1) * hr * (np.abs(halka - R * 1.72) > 2.2)
    hren = rampa(np.clip((halka / R - 1.3) / .7, 0, 1), (0, "#D7B28A"), (1, "#4E8F94")); golge_ = np.where((np.abs(X * .5 - Y * .7) < R * .75) & (X * .7 + Y * .5 > 0), .25, 1)[..., None]
    z.alpha_composite(resme(hren * golge_, hk * (v < 0) * .8)); z.alpha_composite(resme(rampa(bant, (0, "#1F6F78"), (.45, "#4FB7AE"), (.7, "#E8B27A"), (1, "#F4E3C6")) * isik, np.clip(R - m + .5, 0, 1))); z.alpha_composite(resme(hren, hk * (v >= 0) * .85))
    y.zemin(z)
    def aod(d):
        yildiz_zemin(d, [s for s in yl if s[2] > .6], (110, 118, 124)); d.arc([4 * S, 4 * S, (N - 4) * S, (N - 4) * S], 0, 360, fill="#18222B", width=S)
    y.zemin(buyuk(aod), 1); f = font(27, 600, 92)
    for tur, px, s, c in ((ADIM, 233, "ADIM", TUR), (NABIZ, 120, "NABIZ", "#FF7B8A"), (KALORI, 346, "KALORİ", TRN)): deger(y, tur, px, 246, f, 17, 28, BUZ); y.resim(yazi(80, 18, s, font(13, 600), c), px - 40, 274)
    def kuyruklu(i, d):
        if 2 <= i <= 4:
            t = i - 2; sx, sy = 330 - t * 58, 44 + t * 17
            for j in range(40): u = 1.9 * (1 - j / 40) + .2; a, b = sx + j * 1.75, sy - j * .51; d.ellipse([(a - u) * S, (b - u) * S, (a + u) * S, (b + u) * S], fill=(214, 240, 255, int(255 * (1 - j / 40) ** 1.5)))
    hareket(y, kirpma(yl, "#DDF6FF", kuyruklu))
    gz = []
    for i in range(10):
        t = 2 * math.pi * i / 10; kat = Image.new("RGBA", (N, N)); kat.alpha_composite(gezgin(14 + 7 * math.sin(t), 38 + 26 * math.sin(2 * t)), (72 + round(5 * math.cos(t)), 294 + round(7 * math.sin(t)))); gz.append(kat)
    hareket(y, gz)
    def roket(d):
        P = lambda *v: [q * S for q in v]
        for j in range(34): u = 3.6 * (1 - j / 34) + .4; d.ellipse(P(34 - j - u, 14 + j * j / 430 - u, 34 - j + u, 14 + j * j / 430 + u), fill=(255, 150 + int(60 * (1 - j / 34)), 80, int(210 * (1 - j / 34) ** 1.5)))
        d.polygon(P(34, 6, 42, 11, 42, 17, 34, 22), fill=TRN); d.rounded_rectangle(P(36, 9, 54, 19), 4 * S, fill=BUZ); d.polygon(P(52, 9, 63, 14, 52, 19), fill=TUR); d.ellipse(P(45, 12, 49, 16), fill="#17455A")
    y.ibre(ciz(92, 230, roket), 46, 230, kk.IBRE_SN)
    st = font(118, 700, 88); saat_orta(y, golge(gecisli(st, 70, 94, "#8FF5E6", "#16A9B4")), golge([yazi(26, 94, ":", st, "#5F7380")])[0], 70, 26, 138, ims2=golge(gecisli(st, 70, 94, "#FFD08A", "#F0692E")))
    tarih_kisa(y, C, 76, font(23, 600, 92), BUZ, TRN, 14, 28, ay_w=54, hf_w=54); pil_serit(y, C, 114, 90, 7, TUR, "#1B2B36"); hava(y, 218, 402, 32, font(23, 600), 14, 26, BUZ)
    fa = font(108, 250, 90); saat_orta(y, takim(fa, 64, 86, "#A9B7BF"), yazi(24, 86, ":", fa, "#6B7A84"), 64, 24, 180, 1); tarih_kisa(y, C, 136, font(21, 400, 92), "#7F8E98", "#B06A35", 13, 26, 1, 50, 50); ks.aod_alt(y, "#4E8E88", "#141E24", 290, 338)
    return y.bitir("Kâşif")

# ---------- GIRDAP: dakikada bir tur donen kizil galaksi ----------
def girdap(kapak, kucuk):
    KREM, KOR, GUL, GRI = "#FFF1E2", "#FF6A3D", "#F0486A", "#A08A88"
    y = Yapi(kapak, kucuk); x, yy, r = izgara(); n = gurultu(31, kaba=3)
    z = resme(rampa(np.clip(n * 1.2 - .25 - r / 700, 0, 1), (0, "#040103"), (.5, "#160509"), (1, "#3A0E18"))); yl = yildizlar(9, 150, lambda a, b: math.hypot(a - C, b - C) > 130 and not (118 < a < 348 and 40 < b < 102) and b < 350); z.alpha_composite(ciz(N, N, lambda d: yildiz_zemin(d, yl, (240, 220, 214))))
    def cerceve(d):
        for i in range(60): isin(d, i * 6, 226 if i % 5 else 221, 230, 1.2 if i % 5 else 2.6, "#5A3036" if i % 5 else KREM if i else KOR)
    z.alpha_composite(ciz(N, N, cerceve))
    for px, s, c in ((132, "NABIZ", GUL), (233, "ADIM", KOR), (334, "PİL %", "#F2A65A")): z.alpha_composite(yazi(80, 18, s, font(13, 600), c), (px - 40, 372 + (18 if px == C else 0)))
    y.zemin(z); y.zemin(buyuk(lambda d: [isin(d, i * 30, 212, 226, 2, "#7A3A2C" if i == 0 else "#4A3A3A") for i in range(12)]), 1)
    f = font(28, 600, 92)
    for tur, px in ((NABIZ, 132), (ADIM, 233), (PIL, 334)): deger(y, tur, px, 344 + (18 if px == C else 0), f, 17, 28, KREM)
    B = 272; X, Y, m = izgara(B, B); a = np.arctan2(Y, X); lg = np.log(np.maximum(m, 2) / 14); bz = gurultu(12, B, B, 6, 5)
    kol = (.5 + .5 * np.cos(2 * (a - lg * 2.3) + (bz - .5) * 2.4)) ** 2.4; kol2 = (.5 + .5 * np.cos(2 * (a - lg * 2.3) + 1.5 + (bz - .5) * 3)) ** 5
    son = np.clip((136 - m) / 48, 0, 1); g = kol * (.6 + .85 * bz) * son; cek = np.exp(-(m / 21) ** 2) + .55 * np.exp(-(m / 44) ** 2)
    ren = rampa(np.clip(m / 130, 0, 1), (0, "#FFE9C8"), (.2, "#FFB070"), (.45, "#F0523C"), (.75, "#B5244E"), (1, "#5B1D6B")) * np.clip(.35 + g * 1.1 + cek, 0, 1.15)[..., None]
    al = np.clip(g * 1.25 + cek * 1.05 - kol2 * .22 * (m > 22), 0, 1) * np.clip((134 - m) / 10, 0, 1); gal = resme(ren, al); q = random.Random(5)
    def noktalar(d):
        for _ in range(150):
            t = q.uniform(.4, 4.6); rr = 14 * math.exp(t / 2.3) + q.gauss(0, 5); ac = t + q.choice((0, math.pi)) + q.gauss(0, .16)
            if 16 < rr < 120: u = q.choice((.6, .8, 1.2)); px, py = B / 2 + rr * math.cos(ac), B / 2 + rr * math.sin(ac); d.ellipse([(px - u) * S, (py - u) * S, (px + u) * S, (py + u) * S], fill=q.choice(((255, 236, 214, 235), (160, 220, 255, 220), (255, 170, 190, 220))))
    gal.alpha_composite(ciz(B, B, noktalar)); y.ibre(gal, B // 2, B // 2, kk.IBRE_SN); hareket(y, kirpma(yl, "#FFE6D8"))
    st = font(74, 650, 96); si = font(74, 250, 96); saat_orta(y, golge(takim(st, 47, 60, KREM)), yazi(18, 60, ":", st, KOR), 47, 18, 40, ims2=golge(takim(si, 47, 60, KREM)))
    tarih_kisa(y, C, 408, font(18, 600, 92), "#D9C2BC", KOR, 11, 24, ay_w=44, hf_w=44)
    KN = (10, 2, 4, 200); sa = cubuk(14, 74, 0, (6, 0, 60, KN, 5), (3.6, 2.4, 57.6, KREM, 3)); dk = cubuk(12, 112, 0, (5, 0, 96, KN, 4), (2.6, 2.4, 93.6, KREM, 2)); y.ibre(sa, 7, 74, kk.IBRE_SA); y.ibre(dk, 6, 112, kk.IBRE_DK)
    def sn(d): d.polygon([(8 * S, 0), (14 * S, 11 * S), (8 * S, 8 * S), (2 * S, 11 * S)], fill=KOR)
    y.ibre(ciz(16, 218, sn), 8, 218, kk.IBRE_SN)
    fa = font(104, 250, 92); saat_orta(y, takim(fa, 63, 82, "#BBA59C"), yazi(24, 82, ":", fa, "#8A4A36"), 63, 24, 178, 1); tarih_kisa(y, C, 134, font(21, 400, 92), "#8C7A76", "#A85236", 13, 26, 1, 50, 50); ks.aod_alt(y, "#8A5548", "#211617", 286, 334)
    return y.bitir("Girdap")

# ---------- SAFAK: cift doruklu dag, dogan gunes, parildayan gol ----------
def safak(kapak, kucuk):
    KREM, ALT, GRI = "#FFF6E6", "#FFC265", "#D9C7BE"; UFUK = 296; GX = 306
    y = Yapi(kapak, kucuk); x, yy, r = izgara(); X, Y = x + C, yy + C; q = np.random.default_rng(8)
    def gok(h):
        a = rampa(np.clip(h / UFUK, 0, 1), (0, "#0A1230"), (.35, "#25376E"), (.62, "#8A4F7E"), (.82, "#EE7F56"), (1, "#FFC873")); m = np.hypot(X - GX, (h - 262) * 1.15); return a + (np.exp(-(m / 62) ** 2) * .55)[..., None] * renk("#FFD890") + (np.exp(-m / 130) * .2)[..., None] * renk("#FF9A50")
    a = gok(Y); bl = gurultu(17, kaba=3, kat=5); bl = np.asarray(Image.fromarray(bl.astype("f4")).crop((0, 0, 90, N)).resize((N, N), Image.BICUBIC)); bu = np.clip((bl - .55) * 4, 0, 1) * np.clip((Y - 110) / 80, 0, 1) * np.clip((286 - Y) / 60, 0, 1); a = a * (1 - bu[..., None] * .5) + renk("#FFB48A") * bu[..., None] * .5
    gm = np.hypot(X - GX, Y - 262); a = np.where((gm < 27)[..., None], renk("#FFF0C4"), a)
    def sirt(tepeler, taban, kaba, tohum):
        s = np.full(N, float(taban)); xs = np.arange(N); g = gurultu(tohum, N, 8, kaba, 6)[0] - .5
        for px, h, w, us in tepeler: s = np.maximum(s, taban + h * np.clip(1 - np.abs(xs - px) / w, 0, 1) ** us)
        return UFUK - s - g * 18 * np.clip((s - taban) / 40, .25, 1)
    kar_ = gurultu(23, kaba=14, kat=5)
    for t, (tepe, taban, tohum, r1, r2) in enumerate((([(150, 138, 178, 1.25), (330, 66, 96, 1.2)], 14, 41, "#5B4378", "#C77A6E"), ([(20, 44, 150, 1), (440, 50, 170, 1)], 6, 42, "#2C2350", "#5A3558"))):
        s = sirt(tepe, taban, 9, tohum); ic = np.clip(Y - s[None, :] + .5, 0, 1) * (Y <= UFUK); de = Y - s[None, :]
        c = rampa(np.clip((Y - s.min()) / (UFUK - s.min()), 0, 1), (0, r1), (1, r2))
        if t == 0:
            gec = np.clip((X - 226 + 26 * np.sin(Y / 13)) / 70, 0, 1); gec = gec * gec * (3 - 2 * gec); mz = (gurultu(24, kaba=9, kat=6, oran=.62) - .5)
            isk = lambda sr: 1 - np.clip((X - sr + mz * 150) / 26 + .5, 0, 1)
            yan = isk(150 + 16 * np.sin(Y / 17) + (Y - 150) * .1) * (1 - gec) + isk(330 + 7 * np.sin(Y / 11)) * gec; yan = np.clip(yan + (kar_ - .5) * .7, 0, 1)
            kr = np.clip((62 - de + (kar_ - .5) * 90) / 16, 0, 1) * np.clip((214 - Y) / 24, 0, 1)
            c = c * (.62 + .55 * (1 - yan))[..., None]; c = c * (1 - kr[..., None]) + (rampa(1 - yan, (0, "#7D76B4"), (.5, "#D9B2C8"), (1, "#FFE2C2"))) * kr[..., None]
        a = a * (1 - ic[..., None]) + c * ic[..., None]
    yan_ = a[np.clip((UFUK - (Y - UFUK) * 1.55).astype(int), 0, N - 1), np.clip(X + 2.5 * np.sin(Y * .8), 0, N - 1).astype(int)]; w = np.clip((Y - UFUK) / 170, 0, 1)[..., None]
    a = np.where((Y > UFUK)[..., None], yan_ * (.72 - .5 * w) + renk("#0B1330") * (.12 + .45 * w), a); z = resme(a)
    def cizgi(d):
        for i in range(60):
            if i % 15: isin(d, i * 6, 222 if i % 5 else 208, 228, 1.4 if i % 5 else 4, (255, 246, 230, 150 if i % 5 else 255))
    yl = yildizlar(6, 70, lambda a, b: b < 108 and not (190 < a < 276 and b < 90)); z.alpha_composite(ciz(N, N, lambda d: (yildiz_zemin(d, yl), cizgi(d))))
    fn = font(74, 700, 84); sayilar = Image.new("RGBA", (N, N))
    for s, px, py in (("12", 233, 56), ("3", 420, 233), ("6", 233, 412), ("9", 46, 233)): sayilar.alpha_composite(yazi(96, 64, s, fn, KREM), (px - 48, py - 32)) if s != "3" and s != "9" else sayilar.alpha_composite(yazi(60, 64, s, fn, KREM), (px - 30, py - 32))
    z.alpha_composite(golge([sayilar], 5, .7, "#14122C")[0]); y.zemin(z)
    def aod(d):
        s = sirt([(150, 138, 178, 1.25), (330, 66, 96, 1.2)], 14, 9, 41); d.line([(i * S, s[i] * S) for i in range(20, 447, 2)], fill="#6A4A63", width=2 * S, joint="curve"); d.line([24 * S, UFUK * S, 442 * S, UFUK * S], fill="#4A3340", width=S)
        for i in range(12): isin(d, i * 30, 208, 226, 3 if i % 3 == 0 else 1.5, "#A06A3C" if i == 0 else "#5A5560")
    y.zemin(buyuk(aod), 1); q2 = random.Random(12); isl = [(q2.gauss(0, 1), q2.random(), q2.randrange(10), q2.uniform(8, 26)) for _ in range(70)]
    def canli(i, d):
        for gx_, t, f0, en in isl:                      # golde gunes yolu
            g = (.35, .8, 1, .8, .35)[(i - f0) % 5] if (i - f0) % 10 < 5 else 0
            if g: yer = UFUK + 5 + t * 112; px = GX + gx_ * (9 + t * 20); e = en * (.5 + t * .6) / 2; d.ellipse([(px - e) * S, (yer - 1) * S, (px + e) * S, (yer + 1) * S], fill=(255, 226, 160, int(215 * g * (1 - t * .5))))
        for j, (bx, by, o) in enumerate(((0, 0, 1), (-17, 9, .8), (-33, 3, .75))):     # kus surusu
            px, py = 118 + i * 21 + bx, 118 + by - 6 * math.sin(i * math.pi / 5); u = 8 * o; k_ = (.7, .15, -.35, .15)[(i + j) % 4] if i < 8 else (.5, .1)[i % 2]
            d.line([((px - u) * S, (py - u * k_) * S), ((px - u * .4) * S, (py - u * .35) * S), (px * S, py * S), ((px + u * .4) * S, (py - u * .35) * S), ((px + u) * S, (py - u * k_) * S)], fill="#1A1838", width=round(1.7 * S), joint="curve")
    f = font(22, 650, 92)
    for tur, px, s in ((NABIZ, 132, kk.KALP), (ADIM, 334, kk.AYAK)): deger(y, tur, px, 348, f, 14, 24, KREM); y.resim(simge(20, *s), px - 10, 326)
    hareket(y, kirpma(yl, "#FFFFFF", canli)); tarih_kisa(y, C, 98, font(19, 650, 92), KREM, ALT, 12, 24, ay_w=46, hf_w=46); fd = font(25, 650, 92); saat_orta(y, takim(fd, 16, 28, KREM), yazi(8, 28, ":", fd, ALT), 16, 8, 322); pil_serit(y, C, 356, 64, 5, ALT, "#2A2648")
    KN = (18, 16, 42, 235); sa = cubuk(26, 112, 22, (12, 0, 112, KN, 9), (9, 3, 90, KREM, 7), (3.5, 88, 134, KREM, 3), (3.2, 12, 78, "#E9824F", 3)); dk = cubuk(20, 174, 24, (9, 0, 174, KN, 7), (6.2, 3, 150, KREM, 5), (3, 148, 198, KREM, 3), (2.2, 12, 138, "#E9824F", 2))
    sn = cubuk(18, 196, 44, (.9, 0, 240, ALT, .9), (3, 206, 238, ALT, 3)); sn.alpha_composite(ciz(18, 18, lambda d: (d.ellipse([S, S, 17 * S, 17 * S], fill=ALT), d.ellipse([6 * S, 6 * S, 12 * S, 12 * S], fill="#1A1838"))), (0, 187)); saat_ibresi(y, (sa, 112), (dk, 174), (sn, 196))
    R = "#C9B9A8"; saat_ibresi(y, (cubuk(16, 112, 14, (7, 0, 126, R, 6), (4.4, 2.6, 123, "#000000", 4)), 112), (cubuk(12, 174, 14, (5, 0, 188, R, 4), (2.6, 2.4, 185, "#000000", 2)), 174), aod=1); tarih_kisa(y, C, 98, font(19, 400, 92), "#9A8F8C", "#A8703C", 12, 24, 1, 46, 46); pil_serit(y, C, 340, 80, 6, "#8A6A4C", "#1E1A1E", 1)
    return y.bitir("Şafak")

# ---------- NABIZ: her saniye atan kristal kalp ve akan nabiz cizgisi ----------
def kalp(boy, guc):
    """Kendi cizimimiz: ucgen yuzeyli kristal kalp"""
    n = 26; pts = []
    for i in range(n): t = 2 * math.pi * i / n; pts.append((16 * math.sin(t) ** 3, -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))))
    ic = [(a * .5 + (.8 if i % 2 else -.8), b * .5 - 1.2) for i, (a, b) in enumerate(pts)][::2]; q = random.Random(2)
    def boya(d):
        o = boy / 2; P = lambda p: ((o + p[0] * boy / 36) * S, (o + p[1] * boy / 36 + boy * .02) * S)
        def yuz(u):
            mx, my = sum(p[0] for p in u) / 3, sum(p[1] for p in u) / 3; t = min(1, max(0, .52 - mx / 42 - my / 34 + q.uniform(-.13, .13))) * guc; c = [np.interp(t, (0, .45, .8, 1), v) for v in ((74, 214, 255, 255), (8, 34, 104, 206), (38, 62, 96, 190))]; d.polygon([P(p) for p in u], fill=tuple(int(v) for v in c), outline=(255, 190, 180, 60))
        m = len(ic)
        for i in range(m): a, b, c = pts[2 * i], pts[2 * i + 1], pts[(2 * i + 2) % n]; yuz((a, b, ic[i])); yuz((b, c, ic[(i + 1) % m])); yuz((ic[i], b, ic[(i + 1) % m])); yuz((ic[i], ic[(i + 1) % m], (0, -1.5)))
    return ciz(boy, boy, boya)
def nabiz(kapak, kucuk):
    MER, BUZ, CAM, GRI, MAVI, YES = "#FF5468", "#F3F1F2", "#101218", "#8C8F9A", "#5AB4FF", "#6FE3B0"
    y = Yapi(kapak, kucuk); x, yy, r = izgara(); z = resme(rampa(np.clip(np.hypot(x, yy + 26) / 190, 0, 1), (0, "#3A0D18"), (.5, "#14080F"), (1, "#050508")))
    def boya(d):
        for i in range(120): isin(d, i * 3, 224 if i % 10 else 219, 229, 1 if i % 10 else 2.4, "#33353F" if i % 10 else "#9A9DA8")
        d.rounded_rectangle([88 * S, 280 * S, 378 * S, 344 * S], 14 * S, fill=CAM, outline="#3A2129", width=S)
        for i in range(1, 11): d.line([(186 + i * 17) * S, 286 * S, (186 + i * 17) * S, 338 * S], fill="#1C1F29", width=S)
        for i in range(1, 4): d.line([184 * S, (280 + i * 16) * S, 374 * S, (280 + i * 16) * S], fill="#1C1F29", width=S)
        for px in (92, 374): d.ellipse([(px - 42) * S, 162 * S, (px + 42) * S, 246 * S], fill=CAM)
    z.alpha_composite(ciz(N, N, boya))
    for px, s in ((92, "ADIM"), (374, "KALORİ")): z.alpha_composite(yay_im(92, 38, 6, -135, 135, "#262934"), (px - 46, 158)); z.alpha_composite(yazi(64, 16, s, font(12, 600), GRI), (px - 32, 222))
    z.alpha_composite(yazi(60, 16, "ATIM/DK", font(12, 600, 90), GRI), (108, 324)); y.zemin(z); y.zemin(buyuk(lambda d: [isin(d, i * 30, 214, 226, 2, "#8A3440" if i == 0 else "#42444E") for i in range(12)]), 1)
    f = font(21, 650, 90)
    for tur, px, c, kod in ((ADIM, 92, YES, k.YAY_ADIM), (KALORI, 374, "#FFA24D", kk.YAY_KALORI)): deger(y, tur, px, 193, f, 13, 24, BUZ, y.yay(c, px, 204, 92, 38, 6, (-135, 135), kod))
    deger(y, NABIZ, 138, 287, font(40, 750, 92), 25, 36, MER)
    at = {b: parla(kalp(b, g), 6, .8) for b, g in ((118, .8), (134, 1.08))}; kr = []
    for i in range(10):
        b = 134 if i % 2 else 118; kat = Image.new("RGBA", (180, 180)); im = Image.new("RGBA", (180, 180)); im.paste(kalp(b, 1.1 if i % 2 else .82), (90 - b // 2, 90 - b // 2)); hal = im.filter(ImageFilter.GaussianBlur(11)); hal.putalpha(hal.getchannel("A").point(lambda v: int(v * (.85 if i % 2 else .4)) & 0xF8)); hal.alpha_composite(im); kr.append(hal)
    hareket(y, kr, C - 90, 114)
    def ekg(t):
        t %= 1; return 5 * math.exp(-((t - .2) / .035) ** 2) - 5 * math.exp(-((t - .335) / .012) ** 2) + 25 * math.exp(-((t - .37) / .014) ** 2) - 9 * math.exp(-((t - .405) / .014) ** 2) + 7 * math.exp(-((t - .6) / .05) ** 2)
    ek = []
    for i in range(10):
        def boya(d):
            uc = (i + 1) / 10
            for j in range(380):
                t0, t1 = j / 380, (j + 1) / 380; g = (uc - t0) % 1; al = max(0, 1 - g * 1.12) ** 1.1
                if al > .02: d.line([(4 + t0 * 182) * S, (36 - ekg(t0 * 2)) * S, (4 + t1 * 182) * S, (36 - ekg(t1 * 2)) * S], fill=(255, 84, 104, int(255 * al)), width=round(2.4 * S))
            px, py = 4 + uc * 182, 36 - ekg(uc * 2); d.ellipse([(px - 3.5) * S, (py - 3.5) * S, (px + 3.5) * S, (py + 3.5) * S], fill="#FFE1E4")
        ek.append(ciz(194, 60, boya))
    hareket(y, ek, 182, 282)
    st = font(86, 700, 92); si = font(86, 300, 92); saat_orta(y, takim(st, 53, 70, BUZ), yazi(20, 70, ":", st, MER), 53, 20, 44, ims2=takim(si, 53, 70, BUZ)); tarih_kisa(y, C, 352, font(20, 600, 92), "#C6C8D0", MER, 13, 26, ay_w=48, hf_w=48)
    hava(y, 224, 382, 30, font(20, 600), 13, 24, BUZ); pil_serit(y, C, 420, 80, 6, YES, "#1D2029"); y.ibre(ciz(12, 222, lambda d: d.ellipse([S, 0, 11 * S, 10 * S], fill=MER)), 6, 222, kk.IBRE_SN)
    fa = font(108, 250, 90); saat_orta(y, takim(fa, 64, 86, "#B3AEB2"), yazi(24, 86, ":", fa, "#8A3440"), 64, 24, 176, 1); tarih_kisa(y, C, 132, font(21, 400, 92), "#85868F", "#A84654", 13, 26, 1, 50, 50); ks.aod_alt(y, "#7E5058", "#1A1A20", 286, 334)
    return y.bitir("Nabız")

# ---------- POYRAZ: on iki kenarli cerceve, esen ruzgar izleri, genis ibreler ----------
def poyraz(kapak, kucuk):
    LAC, KUM, SARI, KIR, BUZ = "#0B1C3A", "#F6E7C4", "#FFC933", "#F2503B", "#EAF3FA"
    y = Yapi(kapak, kucuk); x, yy, r = izgara(); n = gurultu(51, kaba=2, kat=4); aci = np.degrees(np.arctan2(x, -yy)) % 360
    kose = r * np.cos(np.radians((aci + 15) % 30 - 15))                 # on iki kenarli uzaklik
    t = np.clip(.5 + (x * .55 + yy * .84) / 430 + (n - .5) * .3, 0, 1); a = rampa(t, (0, "#0C3F8F"), (.35, "#1E7FC4"), (.6, "#7DB9B4"), (.8, "#E9B94A"), (1, "#F08A2C")) * np.clip(1.06 - (r / 260) ** 3, 0, 1)[..., None]
    yuz = np.floor((aci + 15) / 30) % 12; cer = rampa((.5 + .5 * np.cos(np.radians(yuz * 30 - 320))), (0, "#121A26"), (1, "#5D6E86")); cer = np.where((kose > 219)[..., None], cer * .55, cer)
    a = np.where((kose > 190)[..., None], cer, a); a = np.where(((kose > 187.5) & (kose <= 190))[..., None], renk("#070C16"), a); z = resme(a)
    def boya(d):
        for i in range(60):
            if i % 5: isin(d, i * 6, 178, 186, 1.6, (255, 255, 255, 170))
        for i in range(12):
            if i not in (0, 3, 6, 9): isin(d, i * 30, 150, 186, 13, LAC); isin(d, i * 30, 153, 183, 8, "#FFFFFF")
        for px, py, w, h in ((233, 126, 128, 36), (233, 336, 150, 44)): d.rounded_rectangle([(px - w / 2) * S, (py - h / 2) * S, (px + w / 2) * S, (py + h / 2) * S], 8 * S, fill="#0A1424", outline="#2C4A6E", width=S)
        for px in (114, 352): d.ellipse([(px - 45) * S, (C - 45) * S, (px + 45) * S, (C + 45) * S], fill="#0A1424")
    z.alpha_composite(ciz(N, N, boya))
    for i in range(12): egri_yazi(z, str(i * 5 or 60), font(18, 700, 92), SARI if i == 0 else BUZ, i * 30, 206, 3 < i < 9)
    for px in (114, 352): z.alpha_composite(yay_im(92, 40, 6, -135, 135, "#22334E"), (px - 46, C - 46))
    z.alpha_composite(golge([yazi(90, 48, "12", font(56, 800, 96), "#FFFFFF")], 3, .5, LAC)[0], (C - 45, 52)); y.zemin(z)
    def aod(d):
        ks_ = [(C + 212 * math.sin(math.radians(15 + i * 30)), C - 212 * math.cos(math.radians(15 + i * 30))) for i in range(13)]; d.line([(p * S, q * S) for p, q in ks_], fill="#24405E", width=2 * S)
        for i in range(12): isin(d, i * 30, 176, 196, 3 if i % 3 == 0 else 2, "#A8842C" if i == 0 else "#5B6E80")
    y.zemin(buyuk(aod), 1); f = font(22, 650, 90)
    for tur, px, c, kod, ik in ((NABIZ, 114, KIR, kk.YAY_NABIZ, kk.KALP), (ADIM, 352, SARI, k.YAY_ADIM, kk.AYAK)): deger(y, tur, px, C - 10, f, 14, 24, BUZ, y.yay(c, px, C, 92, 40, 6, (-135, 135), kod)); y.resim(simge(20, *ik), px - 10, C + 18)
    izler = [(random.Random(i).uniform(0, 1), random.Random(i + 50).uniform(-140, 140), random.Random(i + 90).uniform(34, 80), random.Random(i + 7).choice((1, 1, 2))) for i in range(16)]
    mk = Image.new("L", (N * S, N * S), 0); dd = ImageDraw.Draw(mk); dd.polygon([((C + 191 * math.sin(math.radians(15 + i * 30))) * S, (C - 191 * math.cos(math.radians(15 + i * 30))) * S) for i in range(12)], fill=255)
    for px, py, w, h in ((233, 126, 128, 36), (233, 336, 150, 44)): dd.rounded_rectangle([(px - w / 2) * S, (py - h / 2) * S, (px + w / 2) * S, (py + h / 2) * S], 8 * S, fill=0)
    for px in (114, 352): dd.ellipse([(px - 46) * S, (C - 46) * S, (px + 46) * S, (C + 46) * S], fill=0)
    mk = mk.resize((N, N), Image.LANCZOS); kr = []; ux, uy = -.82, .57                    # kuzeydogudan guneybatiya
    for i in range(10):
        def boya(d):
            for p, yan, boy, hiz in izler:
                u = ((p + hiz * i / 10) % 1) * 440 - 220
                for j in range(26): g = j / 26; s = u - boy * (1 - g); eg = 6 * math.sin((s + yan) / 38); a, b = C + s * ux - (yan + eg) * uy, C + s * uy + (yan + eg) * ux; e = .4 + 1.1 * g; d.ellipse([(a - e) * S, (b - e) * S, (a + e) * S, (b + e) * S], fill=(255, 255, 255, int(170 * g ** 1.4)))
        im = ciz(N, N, boya); im.putalpha(ImageChops.multiply(im.getchannel("A"), mk)); kr.append(im)
    hareket(y, kr); tarih_kisa(y, C, 114, font(18, 650, 90), BUZ, SARI, 11, 24, ay_w=42, hf_w=42); fd = font(34, 700, 96); saat_orta(y, takim(fd, 22, 34, SARI), yazi(10, 34, ":", fd, SARI), 22, 10, 319); hava(y, 224, 364, 32, font(22, 700), 14, 26, "#0A1424"); pil_serit(y, C, 150, 90, 6, SARI, "#17355E")
    KN = (10, 20, 36, 240); sa = cubuk(34, 108, 20, (16, 0, 108, KN, 6), (12.5, 3.5, 84, "#FFFFFF", 4), (4, 82, 128, "#FFFFFF", 3), (3, 14, 74, LAC, 3)); dk = cubuk(26, 168, 22, (12, 0, 168, KN, 6), (8.6, 3.5, 142, "#FFFFFF", 4), (3.5, 140, 190, "#FFFFFF", 3), (2.4, 14, 130, LAC, 2))
    sn = cubuk(20, 182, 46, (1.3, 0, 228, KIR, 1), (4, 196, 226, KIR, 2)); sn.alpha_composite(ciz(20, 20, lambda d: (d.ellipse([S, S, 19 * S, 19 * S], fill=KIR), d.ellipse([7 * S, 7 * S, 13 * S, 13 * S], fill="#FFFFFF"))), (0, 172)); saat_ibresi(y, (sa, 108), (dk, 168), (sn, 182))
    R = "#A9B8C6"; saat_ibresi(y, (cubuk(20, 108, 14, (9, 0, 122, R, 5), (6.4, 2.6, 119, "#000000", 3)), 108), (cubuk(16, 168, 14, (7, 0, 182, R, 4), (4.5, 2.5, 179, "#000000", 2)), 168), aod=1); tarih_kisa(y, C, 114, font(19, 400, 90), "#7F90A0", "#A8842C", 12, 24, 1, 46, 46); ks.aod_alt(y, "#5F7488", "#141C26", 310, 354)
    return y.bitir("Poyraz")

LISTE = {"kasif": ("Kâşif", kasif), "girdap": ("Girdap", girdap), "safak": ("Şafak", safak), "nabiz": ("Nabız", nabiz), "poyraz": ("Poyraz", poyraz)}
if __name__ == "__main__":
    for kod in sys.argv[1:] or LISTE: uret(kod, *LISTE[kod])
