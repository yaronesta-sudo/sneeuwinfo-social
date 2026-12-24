# Gebruik: python3 compose.py <nl|fr> <map met matrix.png/detail.png/bron.png> <titel matrix> <sub matrix> <titel detail> <sub detail> <uitvoerprefix>
import sys, os
from PIL import Image, ImageDraw, ImageFont
lang, d, t1, s1, t2, s2, out = sys.argv[1:8]
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
f1 = ImageFont.truetype(f"{A}/sg600.ttf", 62); f2 = ImageFont.truetype(f"{A}/sg500.ttf", 40); f4 = ImageFont.truetype(f"{A}/sg600.ttf", 48)
if lang == "fr":
    logo = Image.open(f"{A}/logo-fr.png"); logo = logo.resize((430, int(logo.height * 430 / logo.width)), Image.LANCZOS); bg = (5, 15, 27); lp = (30, 20)
    foot, url = "Les jours 8 à 15 sont une tendance qui peut encore beaucoup changer.", "infoneige.be/expert"
else:
    logo = Image.open(f"{A}/logo-nl.png"); bg = (7, 13, 26); lp = (0, 0)
    foot, url = "Dag 8–15 is een tendens die nog sterk kan veranderen.", "sneeuw.info/expert"
src = Image.open(f"{d}/bron.png").convert("RGB"); ImageDraw.Draw(src).rectangle((2300, 0, src.width, src.height), fill=src.getpixel((2000, src.height // 2)))
def build(crop, title, sub, path):
    W = crop.width; H = 190 + crop.height + 20 + src.height + 20 + 110
    o = Image.new("RGB", (W, H), bg); o.paste(logo, lp); dr = ImageDraw.Draw(o)
    rt = lambda y, t, f, c: dr.text((W - 40 - dr.textlength(t, font=f), y), t, font=f, fill=c)
    rt(55, title, f1, (240, 240, 240)); rt(128, sub, f2, (160, 170, 180))
    y = 190; o.paste(crop, (0, y)); y += crop.height + 20; o.paste(src, (0, y)); y += src.height + 20
    dr.text((40, y + 25), foot, font=f2, fill=(160, 170, 180)); rt(y + 18, url, f4, (80, 210, 235))
    o.save(path); print(path, o.size)
build(Image.open(f"{d}/matrix.png").convert("RGB"), t1, s1, f"{out}-matrix.png")
build(Image.open(f"{d}/detail.png").convert("RGB"), t2, s2, f"{out}-detail.png")
