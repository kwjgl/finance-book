"""고운 바탕 TTF를 부분 글꼴 OTF(CFF)로 바꾼다.

왜: PDF(Typst)에 고운 바탕 TTF를 넣으면 macOS 미리보기에서 굵은 글자가 네모(□)로 깨졌다.
    CFF 방식(OTF)으로 바꿔 넣으면 같은 글자가 정상으로 나온다.
쓰는 법: book/ 폴더에서  python3 tools/make_gowun_otf.py  (fonttools, brotli 필요)
원본 TTF는 tools/src/ 에 둔다(저장소에는 올리지 않는다: Google Fonts의 ofl/gowunbatang).
"""
import glob, sys
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.cu2quPen import Cu2QuPen  # noqa (미사용 표시 방지용)

# 글자 모음: 한글 KS X 1001 2,350자 + 책에 쓰인 글자 + 기호 범위
cs = set()
for hi in range(0xB0, 0xC9):
    for lo in range(0xA1, 0xFF):
        try:
            cs.add(ord(bytes([hi, lo]).decode('cp949')))
        except Exception:
            pass
for f in glob.glob('**/*.qmd', recursive=True) + glob.glob('**/*.R', recursive=True) + glob.glob('typst/*.typ'):
    cs |= {ord(c) for c in open(f, encoding='utf8').read()}
for a, b in [(0x20, 0x7e), (0xa0, 0xff), (0x2000, 0x206f), (0x2190, 0x21ff), (0x2200, 0x22ff),
             (0x25a0, 0x25ff), (0x3000, 0x303f), (0x3130, 0x318f), (0x1100, 0x11ff),
             (0xff00, 0xffef), (0x2460, 0x24ff)]:
    cs |= set(range(a, b + 1))

for style in ["Regular", "Bold"]:
    src = f"tools/src/GowunBatang-{style}.ttf"
    t = TTFont(src)
    o = subset.Options(); o.layout_features = []; o.notdef_outline = True
    s = subset.Subsetter(o); s.populate(unicodes=cs); s.subset(t)
    gs = t.getGlyphSet(); order = t.getGlyphOrder(); cmap = t.getBestCmap()
    charstrings = {}
    for g in order:
        pen = T2CharStringPen(t['hmtx'][g][0], gs)  # 2차 곡선은 BasePen이 3차로 바꿔 준다
        gs[g].draw(pen)
        charstrings[g] = pen.getCharString()
    fb = FontBuilder(1000, isTTF=False)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    ps = f"GowunBatang-{style}"
    fb.setupCFF(ps, {"FullName": f"Gowun Batang {style}", "FamilyName": "Gowun Batang"}, charstrings, {})
    fb.setupHorizontalMetrics({g: (t['hmtx'][g][0], 0) for g in order})
    fb.setupHorizontalHeader(ascent=t['hhea'].ascent, descent=t['hhea'].descent)
    fb.setupNameTable({"familyName": "Gowun Batang", "styleName": style, "psName": ps,
                       "uniqueFontIdentifier": ps + "-subset", "fullName": f"Gowun Batang {style}",
                       "version": "Version 1.0", "licenseDescription": "SIL Open Font License 1.1"})
    fb.setupOS2(sTypoAscender=t['OS/2'].sTypoAscender, sTypoDescender=t['OS/2'].sTypoDescender,
                sTypoLineGap=t['OS/2'].sTypoLineGap, usWinAscent=t['OS/2'].usWinAscent,
                usWinDescent=t['OS/2'].usWinDescent, usWeightClass=700 if style == "Bold" else 400,
                fsType=0, fsSelection=0x20 if style == "Bold" else 0x40)
    fb.setupPost()
    fb.font['head'].macStyle = 1 if style == "Bold" else 0
    fb.save(f"fonts/GowunBatang-{style}.otf")
    print(style, len(order), "glyphs")
