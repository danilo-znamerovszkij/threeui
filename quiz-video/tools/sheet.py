import sys, glob
from PIL import Image
d = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else d + '/sheet.jpg'
fs = sorted(glob.glob(d + '/still_*.jpg'), key=lambda f: float(f.split('_')[-1][:-4]))
ims = [Image.open(f) for f in fs]; w, h = ims[0].size; s = 360 / w
ims = [i.resize((int(w * s), int(h * s))) for i in ims]
W = Image.new('RGB', (len(ims) * (ims[0].width + 8), ims[0].height), 'white')
for k, i in enumerate(ims): W.paste(i, (k * (i.width + 8), 0))
W.save(out, quality=88); print(out)
