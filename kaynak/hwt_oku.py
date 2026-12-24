"""Huawei .hwt kadran dosyasini cozup yapisini yazdirir. Kullanim: python hwt_oku.py dosya.hwt [--img klasor]"""
import io, struct, sys, zipfile

RLE = 0x23456789


def varint(b, p):
    v = s = 0
    while True:
        c = b[p]; p += 1
        v |= (c & 127) << s; s += 7
        if c < 128: return v, p


def fields(b):
    """protobuf -> [(alan, tur, deger)]; gecersizse ValueError"""
    p, out = 0, []
    try:
        while p < len(b):
            k, p = varint(b, p); f, w = k >> 3, k & 7
            if f == 0: raise ValueError
            if w == 0: v, p = varint(b, p)
            elif w == 2:
                n, p = varint(b, p)
                if p + n > len(b): raise ValueError
                v = b[p:p + n]; p += n
            elif w == 5: v = struct.unpack_from("<I", b, p)[0]; p += 4
            elif w == 1: v = struct.unpack_from("<Q", b, p)[0]; p += 8
            else: raise ValueError
            out.append((f, w, v))
    except (IndexError, struct.error):
        raise ValueError
    return out


def show(b, ind=0):
    for f, w, v in fields(b):
        pad = "  " * ind + f"{f}: "
        if w != 2:
            print(pad + str(v - (1 << 64) if v >> 63 else v)); continue
        if v and all(32 <= c < 127 for c in v):
            print(pad + repr(v.decode())); continue
        try:
            sub = fields(v)
        except ValueError:
            print(pad + "bytes " + v.hex()); continue
        flat = [x for x in sub]
        if flat and all(x[1] == 0 for x in flat):
            print(pad + "{" + ", ".join(f"{a}:{c - (1 << 64) if c >> 63 else c}" for a, _, c in flat) + "}")
        else:
            print(pad + "{"); show(v, ind + 1); print("  " * ind + "}")


def load(path):
    z = zipfile.ZipFile(path)
    raw = z.read("com.huawei.watchface")
    if raw[:2] == b"PK":
        raw = zipfile.ZipFile(io.BytesIO(raw)).read("watchface.bin")
    ver, xl, ml, bl, blank = struct.unpack_from("<HHIII", raw)
    cfg, mp, data = raw[16:16 + xl], raw[16 + xl:16 + xl + ml], raw[16 + xl + ml:]
    table = [struct.unpack_from("<II", mp, i) for i in range(0, ml, 8)]
    return z, (ver, xl, ml, bl, blank, len(raw)), cfg, table, data


def decode(img):
    from PIL import Image
    magic, w, h = struct.unpack_from("<IHH", img)
    if magic != 0x88882345: return magic, w, h, None
    out, p = bytearray(), 8
    while p + 4 <= len(img) and len(out) < w * h * 4:
        if struct.unpack_from("<I", img, p)[0] == RLE:
            out += img[p + 4:p + 8] * struct.unpack_from("<I", img, p + 8)[0]; p += 12
        else:
            out += img[p:p + 4]; p += 4
    return magic, w, h, Image.frombytes("RGBA", (w, h), bytes(out[:w * h * 4]), "raw", "BGRA")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    z, head, cfg, table, data = load(sys.argv[1])
    print([(i.filename, i.file_size, i.compress_type) for i in z.infolist()])
    print(z.read("description.xml").decode("utf-8-sig"))
    print("baslik", head, "ilk veri", data[:16].hex(), "tablo", table[:3], len(table))
    show(cfg)
    print("GORSELLER:", " ".join("%d:%dx%d%s" % (i + 1, w, h, "" if m == 0x88882345 else "/%x" % m)
          for i, (o, s) in enumerate(table) if s >= 8 for m, w, h in [struct.unpack_from("<IHH", data, o)]))
