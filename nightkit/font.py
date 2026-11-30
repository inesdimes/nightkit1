"""5x7 pixel font. Every character used on screen must exist here: check(text) raises if one is missing."""
from PIL import ImageDraw
_R={'A':"01110100011000111111100011000110001",'B':"11110100011000111110100011000111110",'C':"01111100001000010000100001000001111",
'D':"11110100011000110001100011000111110",'E':"11111100001000011110100001000011111",'F':"11111100001000011110100001000010000",
'G':"01110100011000010111100011000101111",'H':"10001100011000111111100011000110001",'I':"01110001000010000100001000010001110",
'J':"00111000100001000010100101001001100",'K':"10001100101010011000101001001010001",'L':"10000100001000010000100001000011111",
'M':"10001110111010110101100011000110001",'N':"10001110011010110011100011000110001",'O':"01110100011000110001100011000101110",
'P':"11110100011000111110100001000010000",'Q':"01110100011000110001101011001001101",'R':"11110100011000111110101001001010001",
'S':"01111100001000001110000010000111110",'T':"11111001000010000100001000010000100",'U':"10001100011000110001100011000101110",
'V':"10001100011000110001100010101000100",'W':"10001100011000110101101011101110001",'X':"10001100010101000100010101000110001",
'Y':"10001100010101000100001000010000100",'Z':"11111000010001000100010001000011111",
'0':"01110100011001110101110011000101110",'1':"00100011000010000100001000010001110",'2':"01110100010000100110010001000011111",
'3':"11110000010000101110000010000111110",'4':"00010001100101010010111110001000010",'5':"11111100001111000001000011000101110",
'6':"00110010001000011110100011000101110",'7':"11111000010001000100010000100001000",'8':"01110100011000101110100011000101110",
'9':"01110100011000101111000010001001100",'.':"00000000000000000000000000110001100",',':"00000000000000000000001100010001000",
':':"00000011000110000000011000110000000",'!':"00100001000010000100001000000000100",'?':"01110100010000100110001000000000100",
'/':"00001000010001000100010001000010000",'-':"00000000000000011111000000000000000",'_':"00000000000000000000000000000011111",
"'":"00100001000100000000000000000000000",'#':"01010010101111101010111110101001010",'%':"11001110010001000100010001001110011",
' ':"0"*35,'+':"00000001000010011111001000010000000",'=':"00000000001111100000111110000000000",
# Turkish (24 Nov 2026): accents squeezed into the 5x7 cell. Write Turkish text already upper-case (I with dot = 'İ', dotless = 'I').
'Ç':"01111100001000010000011110010001100",'Ş':"01111100000111000001111100010001100",'Ö':"01010000000111010001100011000101110",
'Ü':"01010000001000110001100011000101110",'Ğ':"01110000000111110000100111000101111",'İ':"00100000000111000100001000010001110"}
FONT={k:[v[i*5:(i+1)*5] for i in range(7)] for k,v in _R.items()}
def check(s):
    miss=sorted(set(c for c in s.upper() if c not in FONT))
    if miss: raise ValueError(f"glyphs missing from font: {miss}")
def width(s,sc=1): return (len(s)*6-1)*sc
def text(d,s,x,y,col,sc=1,shadow=(0,0,0)):
    check(s)
    for k,ch in enumerate(s.upper()):
        for j,row in enumerate(FONT[ch]):
            for i,b in enumerate(row):
                if b=='1':
                    X=x+(k*6+i)*sc; Y=y+j*sc
                    if shadow: d.rectangle([X+sc,Y+sc,X+2*sc-1,Y+2*sc-1],fill=shadow)
                    d.rectangle([X,Y,X+sc-1,Y+sc-1],fill=col)
def ctext(d,s,y,col,W,sc=1,shadow=(0,0,0)): text(d,s,(W-width(s,sc))//2,y,col,sc,shadow)

# ---- Japanese (30 Nov 2026, levelup_fairy JA): the 5x7 cells cannot hold kana/kanji -> a TrueType path with the same look
# (black outline). jp_px(sc) gives a size whose glyphs stand about as tall as 7*sc pixel-font capitals.
JP_FONTS = (r'C:\Windows\Fonts\YuGothB.ttc', r'C:\Windows\Fonts\msgothic.ttc')
_jf = {}
def jp_font(px):
    from PIL import ImageFont
    if px not in _jf:
        for p in JP_FONTS:
            try: _jf[px] = ImageFont.truetype(p, px); break
            except OSError: continue
    return _jf[px]
def jp_px(sc): return int(round(7 * sc * 1.2))
def jp_width(s, px, o=0):
    l, t, r, b = jp_font(px).getbbox(s, stroke_width=o); return r - l
def jp_text(d, s, x, y, col, px, o=4, h=None, sfill=(0, 0, 0)):
    """left of the ink at x; the ink of a full-height glyph ('回') starts at y, or is centred in the band y..y+h (every string on one baseline)"""
    f = jp_font(px); l = f.getbbox(s, stroke_width=o, anchor='ls')[0]; _, t0, _, b0 = f.getbbox('回', anchor='ls')
    yb = y - t0 + ((h - (b0 - t0)) / 2 if h else 0)
    d.text((x - l, yb), s, font=f, fill=col, stroke_width=o, stroke_fill=sfill, anchor='ls')
