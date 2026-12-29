# Gebruik: python3 reel.py <nl|fr> <map met matrix.png/detail.png> <uitvoer.mp4>
# Maakt een Reel van 1080x1920 (4 scènes, ±13 s) over de sneeuwtendens rond oud en nieuw (teksten en cijfers per run aanpassen).
import sys, os, subprocess
from PIL import Image, ImageDraw, ImageFont
lang, d, out = sys.argv[1:4]
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
F = lambda w, s: ImageFont.truetype(f"{A}/sg{w}.ttf", s)
W, H = 1080, 1920
bg = (5, 15, 27) if lang == "fr" else (7, 13, 26)
logo = Image.open(f"{A}/logo-{lang}.png").convert("RGB")
if lang == "fr": logo = logo.resize((430, int(logo.height * 430 / logo.width)), Image.LANCZOS)
TX = {"nl": dict(t1="Sneeuw na\nnieuwjaar?", s1="Sauerland: grote kans\nook op 6 januari", d1="Tendens van 28 december",
                 t2="Tendens\n5 tot 11 januari", c2="Sauerland 6 januari: grote kans.\nHoge Venen en Eifel: redelijke\nkans tot 7 januari, daarna\nkleine kans. Laagland: hoogstens\nkleine kans.",
                 t3="Drie\nmodelfamilies", c3="Sauerland (Kahler Asten), 6 januari:\nberekeningen met sneeuw per familie.\nTwee van de drie: grote kans.",
                 t4="Nog ruim een week:\neen tendens,\ngeen verwachting.", c4="Volg de kansen live", url="sneeuw.info/expert"),
      "fr": dict(t1="De la neige\naprès le\nNouvel An ?", s1="Sauerland : forte probabilité\naussi le 6 janvier", d1="Tendance du 28 décembre",
                 t2="Tendance\ndu 5 au 11 janvier", c2="Sauerland, 6 janvier :\nforte probabilité. Hautes Fagnes,\nEifel : risque réel jusqu'au 7,\npuis faible risque. Plaine :\ntout au plus un faible risque.",
                 t3="Les trois familles\nde modèles", c3="Sauerland (Kahler Asten), 6 janvier :\ncalculs avec neige par famille.\nDeux sur trois : forte probabilité.",
                 t4="Plus d'une semaine :\nune tendance,\npas une prévision.", c4="Suivez les chances en direct", url="infoneige.be/expert")}[lang]
def base():
    im = Image.new("RGB", (W, H), bg); lw = 380; l = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    im.paste(l, ((W - lw) // 2, 90)); dr = ImageDraw.Draw(im)
    src = {"nl": "Bron: ECMWF (ENS, AIFS ENS) en NOAA (GEFS), CC BY 4.0 · bewerking SneeuwInfo", "fr": "Sources : ECMWF (ENS, AIFS ENS) et NOAA (GEFS), CC BY 4.0 · traitement InfoNeige"}[lang]
    f = ImageFont.truetype(f"{A}/sg500.ttf", 26); dr.text(((W - dr.textlength(src, font=f)) / 2, H - 120), src, font=f, fill=(130, 140, 150)); return im, dr
def ctext(dr, y, t, f, c, sp=14):
    for line in t.split("\n"):
        w = dr.textlength(line, font=f); dr.text(((W - w) / 2, y), line, font=f, fill=c); y += f.size + sp
    return y
WH, GR, CY = (242, 244, 247), (160, 170, 180), (80, 210, 235)
m = Image.open(f"{d}/matrix.png").convert("RGB"); det = Image.open(f"{d}/detail.png").convert("RGB")
# scène 1
im, dr = base(); y = ctext(dr, 640, TX["t1"], F(600, 120), WH, 20); y = ctext(dr, y + 60, TX["s1"], F(500, 58), CY); ctext(dr, y + 60, TX["d1"], F(500, 44), GR); im.save("/tmp/reel1.png")
# scène 2: labelkolom + kolommen di 5 t/m ma 11 (tendens)
lab = m.crop((0, 0, 320, 665)); cols = m.crop((1330, 0, 2310, 665))
mm = Image.new("RGB", (lab.width + cols.width, 665), m.getpixel((5, 300))); mm.paste(lab, (0, 0)); mm.paste(cols, (lab.width, 0))
sc = (W - 40) / mm.width; mm = mm.resize((W - 40, int(mm.height * sc)), Image.LANCZOS)
leg = m.crop((30, 695, 960 if lang == "fr" else 900, 750)); leg = leg.resize((W - 80, int(leg.height * (W - 80) / leg.width)), Image.LANCZOS)
im, dr = base(); y = ctext(dr, 330, TX["t2"], F(600, 84), WH, 10); im.paste(mm, (20, y + 30)); y += 30 + mm.height + 20
im.paste(leg, (40, y)); y += leg.height + 50; ctext(dr, y, TX["c2"], F(500, 46), WH, 12); im.save("/tmp/reel2.png")
# scène 3: eigen balken per familie + verloop uit /expert
# Sauerland (Kahler Asten), wo 6 januari, ECMWF ENS/AIFS ENS 28 dec 12 UTC, GEFS 28 dec 00 UTC (uit /expert)
KWS = {"nl": {"g": "grote kans", "r": "redelijke kans", "k": "kleine kans", "z": "zeer kleine kans"}, "fr": {"g": "forte probabilité", "r": "risque réel", "k": "faible risque", "z": "très faible risque"}}[lang]
FAM = [("ECMWF ENS", (102, 222, 242), 34, 50, True, "g"), ("ECMWF AIFS ENS", (232, 170, 225), 27, 51, False, "r"), ("GEFS (GFS)", (242, 178, 52), 20, 31, True, "g")]
im, dr = base(); y = ctext(dr, 330, TX["t3"], F(600, 84), WH, 10) + 50
for name, col, k, n, up, kw in FAM:
    dr.text((60, y), name, font=F(600, 46), fill=col)
    r = f"{KWS[kw]} · {k}/{n}" + ("  ↑" if up else ""); dr.text((W - 60 - dr.textlength(r, font=F(500, 40)), y + 6), r, font=F(500, 40), fill=WH)
    y += 70; dr.rounded_rectangle((60, y, W - 60, y + 34), 17, fill=(30, 40, 54)); dr.rounded_rectangle((60, y, 60 + int((W - 120) * k / n), y + 34), 17, fill=col); y += 90
ver = det.crop((0, int(det.height * 0.68), det.width, det.height)); sc = (W - 40) / ver.width; ver = ver.resize((W - 40, int(ver.height * sc)), Image.LANCZOS)
im.paste(ver, (20, y)); y += ver.height + 50
ctext(dr, y, TX["c3"], F(500, 40), WH, 14); im.save("/tmp/reel3.png")
# scène 4
im, dr = base(); y = ctext(dr, 650, TX["t4"], F(600, 92), WH, 16); y = ctext(dr, y + 80, TX["c4"], F(500, 52), GR); ctext(dr, y + 30, TX["url"], F(600, 72), CY); im.save("/tmp/reel4.png")
dur = [3, 4, 4, 3]; fr = 30; inp = []; flt = []
for i, t in enumerate(dur):
    inp += ["-i", f"/tmp/reel{i+1}.png"]
    flt.append(f"[{i}:v]scale=1188:2112,zoompan=z='min(1+0.0008*on,1.1)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={t*fr}:s={W}x{H}:fps={fr},format=yuv420p[v{i}]")
x1 = dur[0] - 0.4; x2 = x1 + dur[1] - 0.4; x3 = x2 + dur[2] - 0.4
flt.append(f"[v0][v1]xfade=transition=fade:duration=0.4:offset={x1}[a];[a][v2]xfade=transition=fade:duration=0.4:offset={x2}[b];[b][v3]xfade=transition=fade:duration=0.4:offset={x3},tpad=stop_mode=clone:stop_duration=1.5[out]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-filter_complex", ";".join(flt), "-map", "[out]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], check=True)
print(out)
