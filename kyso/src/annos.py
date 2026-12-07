# -*- coding: utf-8 -*-
"""Chú thích ảnh: ghim số đỏ (đốt thẳng vào ảnh), khung nhấn, làm mờ dữ liệu test.
Toạ độ theo khung chụp gốc 1280x665 (ảnh zoom theo khung riêng)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os

SRC = os.path.join(os.path.dirname(__file__), 'img')
OUT = os.path.join(os.path.dirname(__file__), 'img_out')
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
RED = (0, 71, 204)   # navy pin (cta-via)
BOX = (0, 104, 255)  # accent

def B(*boxes, blur=(), S=1.35):
    return dict(marks=[(n + 1, b[0], b[1]) for n, b in enumerate(boxes)], boxes=list(boxes), blur=list(blur), S=S)

A = {
 'a01_pipeline': B((244,104,330,138),(838,268,1097,365),(1264,58,1398,89),(495,104,590,138)),
 'a03_quy_trinh_zoom': B((636,118,794,166),(636,230,794,278),(636,342,794,390),(146,454,1240,504),(40,517,500,538),(636,568,794,616)),
 'a10_form_tao': B((395,170,1021,277),(395,327,1021,360),(395,493,1021,526),(395,562,520,583),(815,594,902,624),(909,594,1027,624)),
 'a11_form_dien': B((395,230,1021,263),(395,322,1021,358),(395,397,1021,430),(395,511,1021,544),(909,594,1027,624)),
 'a12_chi_tiet_b1': B((244,120,570,185),(244,252,970,310),(244,325,970,392),(725,423,843,450),(1015,165,1395,318),(1015,333,1395,540)),
 'a13_hop_hoan_thanh': B((475,192,941,226),(475,303,941,339),(475,396,941,430),(846,594,947,624)),
 'a14_ai_dang_chay': B((500,258,715,318),(261,384,953,438),(261,450,953,482),(261,488,700,522),(893,585,953,610)),
 'a15_ai_bang_vat_tu': B((261,228,953,282),(275,335,938,630),(808,258,932,284)),
 'a16_ai_ap_dung': B((642,280,738,310),(745,280,830,310),(838,280,953,310),(244,345,970,380)),
 'a20_soan_ky_b1': B((294,100,1056,128),(294,185,640,215),(295,323,1119,387),(295,480,1119,530), blur=[(1026,574,1406,660)]),
 'a21_soan_ky_nguoi_ky': B((295,107,1119,351),(295,413,970,442),(954,615,1119,647), blur=[(672,118,842,340)]),
 'a22_dat_truong': B((1142,150,1385,290),(1144,336,1255,382),(245,218,1083,520),(1253,78,1381,106),(489,80,533,104)),
 'a23_can_trinh_ky': B((404,158,577,182),(244,287,970,345),(244,360,970,432),(261,509,953,546),(331,232,400,258)),
 'a24_tab_lien_ket': B((331,232,400,258),(592,400,940,422),(268,437,946,528),(244,565,970,670),(878,287,970,313)),
}

def font(sz):
    return ImageFont.truetype(FONT, sz)

def render(key, scale=1.0):
    a = A[key]
    src = os.path.join(SRC, key + '.jpg')
    if not os.path.exists(src):
        src = os.path.join(SRC, key + '.png')
    im = Image.open(src).convert('RGB')
    for (x0, y0, x1, y1) in a.get('blur', []):
        reg = im.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(9))
        im.paste(reg, (x0, y0))
    # nhẹ tay làm nét
    if a.get('S', 1.35) <= 1.35:
        im = im.filter(ImageFilter.UnsharpMask(radius=1.1, percent=70, threshold=2))
    # phóng nhẹ cho nét chữ ghim
    S = a.get('S', 1.35)
    im = im.resize((int(im.width * S), int(im.height * S)), Image.LANCZOS)
    if S > 1.35:
        im = im.filter(ImageFilter.UnsharpMask(radius=1.4, percent=90, threshold=2))
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for (x0, y0, x1, y1) in a.get('boxes', []):
        d.rounded_rectangle((x0*S-3, y0*S-3, x1*S+3, y1*S+3), radius=9, outline=BOX + (230,), width=2, fill=BOX + (16,))
    f = font(19)
    for (n, x, y) in a.get('marks', []):
        # ghim đặt lệch lên trên-trái của điểm để không che chữ
        cx, cy, r = x*S, y*S, 17
        bx = boxes_for(a, n)
        if bx:
            cx, cy = bx[0]*S - 4, bx[1]*S - 4
            cx = max(r + 2, cx); cy = max(r + 2, cy)
        d.ellipse((cx-r-3, cy-r-3, cx+r+3, cy+r+3), fill=(255, 255, 255, 255))
        d.ellipse((cx-r, cy-r, cx+r, cy+r), fill=RED + (255,))
        t = str(n)
        w = d.textlength(t, font=f)
        d.text((cx - w/2, cy - 12), t, font=f, fill=(255, 255, 255, 255))
    im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB')
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, key + '.jpg')
    im.save(p, quality=90, subsampling=0, optimize=True)
    web = os.path.join(os.path.dirname(__file__), 'web')
    os.makedirs(web, exist_ok=True)
    im.save(os.path.join(web, key + '.webp'), 'WEBP', quality=84, method=6)
    return p, im.size

def boxes_for(a, n):
    bs = a.get('boxes', [])
    idx = [i for i, m in enumerate(a.get('marks', [])) if m[0] == n]
    if idx and idx[0] < len(bs):
        return bs[idx[0]]
    return None

if __name__ == '__main__':
    import sys
    for k in (sys.argv[1:] or A):
        print(render(k))
