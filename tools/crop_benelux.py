import sys
from PIL import Image, ImageDraw
import numpy as np
src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGB'); a = np.asarray(im).astype(int); W, H = im.size
bg = np.array([5,14,26])
rows = (np.abs(a[:, W//2-150:W//2+150] - bg).sum(2) < 6).mean(1)
top = next(y for y in range(H) if rows[y] < 0.05)          # einde kop
bot = next(y for y in range(H-1, 0, -1) if rows[y] < 0.05) + 1  # begin voet
m = a[top:bot]; nd = (np.abs(m - np.array([31,32,31])).sum(2) < 8).mean(0)
L = max([x for x in range(0, W//4) if nd[x] > 0.05], default=-1) + 1
R = min([x for x in range(3*W//4, W) if nd[x] > 0.05], default=W)
if L == 0 and R == W:
    im.save(out); print('geen lege stroken, ongewijzigd'); sys.exit(0)
nw = R - L
print('kop tot', top, 'voet vanaf', bot, 'L', L, 'R', R, 'nieuwe breedte', nw)
new = Image.new('RGB', (nw, H), tuple(bg))
def split(y0, y1):
    # grootste lege tussenruimte in de band: links blijft links, rechts blijft rechts
    band = (np.abs(a[y0:y1] - bg).sum(2) > 30).any(0); xs = np.where(band)[0]
    g = max(range(len(xs) - 1), key=lambda i: xs[i+1] - xs[i])
    lend, rstart = xs[g] + 16, xs[g+1] - 16
    assert lend + (W - rstart) <= nw, 'kop/voet past niet'
    new.paste(im.crop((0, y0, lend, y1)), (0, y0))
    new.paste(im.crop((rstart, y0, W, y1)), (nw - (W - rstart), y0))
split(0, top)
new.paste(im.crop((L, top, R, bot)), (0, top))
# kader linksboven: zelfde marge tot de rand
box = (25, top + 22, 602, top + 290)
patch = im.crop(box); mask = Image.new('L', patch.size, 0)
ImageDraw.Draw(mask).rounded_rectangle((0, 0, patch.size[0]-1, patch.size[1]-1), radius=20, fill=255)
sea = new.getpixel((12, box[3] + 20))
ImageDraw.Draw(new).rectangle((0, box[1] - 4, box[2] - L + 8, box[3] + 4), fill=sea)
new.paste(patch, (box[0], box[1]), mask)
split(bot, H)
new.save(out, quality=90)
