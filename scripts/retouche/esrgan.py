# Real-ESRGAN (RRDBNet) sur CPU, par tuiles. Usage : esrgan.py modele.pth scale entree sortie [max_largeur_sortie]
import sys, math
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image, ImageOps

class RDB5(nn.Module):
    def __init__(s, nf=64, gc=32):
        super().__init__()
        s.conv1 = nn.Conv2d(nf, gc, 3, 1, 1); s.conv2 = nn.Conv2d(nf + gc, gc, 3, 1, 1)
        s.conv3 = nn.Conv2d(nf + 2 * gc, gc, 3, 1, 1); s.conv4 = nn.Conv2d(nf + 3 * gc, gc, 3, 1, 1)
        s.conv5 = nn.Conv2d(nf + 4 * gc, nf, 3, 1, 1); s.lrelu = nn.LeakyReLU(0.2, True)
    def forward(s, x):
        x1 = s.lrelu(s.conv1(x)); x2 = s.lrelu(s.conv2(torch.cat((x, x1), 1)))
        x3 = s.lrelu(s.conv3(torch.cat((x, x1, x2), 1))); x4 = s.lrelu(s.conv4(torch.cat((x, x1, x2, x3), 1)))
        return s.conv5(torch.cat((x, x1, x2, x3, x4), 1)) * 0.2 + x

class RRDB(nn.Module):
    def __init__(s, nf):
        super().__init__(); s.rdb1 = RDB5(nf); s.rdb2 = RDB5(nf); s.rdb3 = RDB5(nf)
    def forward(s, x): return s.rdb3(s.rdb2(s.rdb1(x))) * 0.2 + x

class RRDBNet(nn.Module):
    def __init__(s, scale, nf=64, nb=23):
        super().__init__(); s.scale = scale
        in_ch = 3 * (4 if scale == 2 else 1)
        s.conv_first = nn.Conv2d(in_ch, nf, 3, 1, 1)
        s.body = nn.Sequential(*[RRDB(nf) for _ in range(nb)])
        s.conv_body = nn.Conv2d(nf, nf, 3, 1, 1)
        s.conv_up1 = nn.Conv2d(nf, nf, 3, 1, 1); s.conv_up2 = nn.Conv2d(nf, nf, 3, 1, 1)
        s.conv_hr = nn.Conv2d(nf, nf, 3, 1, 1); s.conv_last = nn.Conv2d(nf, 3, 3, 1, 1)
        s.lrelu = nn.LeakyReLU(0.2, True)
    def forward(s, x):
        if s.scale == 2: x = F.pixel_unshuffle(x, 2)
        f = s.conv_first(x); f = f + s.conv_body(s.body(f))
        f = s.lrelu(s.conv_up1(F.interpolate(f, scale_factor=2, mode='nearest')))
        f = s.lrelu(s.conv_up2(F.interpolate(f, scale_factor=2, mode='nearest')))
        return s.conv_last(s.lrelu(s.conv_hr(f)))

_cache = {}
def load(path, scale):
    if path not in _cache:
        m = RRDBNet(scale); sd = torch.load(path, map_location='cpu')
        m.load_state_dict(sd.get('params_ema', sd.get('params', sd)), strict=True); m.eval()
        _cache[path] = m
    return _cache[path]

@torch.no_grad()
def upscale(img, path, scale, tile=256, pad=12):
    m = load(path, scale)
    ow, oh = img.size
    if scale == 2 and (ow % 2 or oh % 2):  # le modèle x2 exige des dimensions paires
        img = img.crop((0, 0, ow - ow % 2, oh - oh % 2))
    a = np.asarray(img.convert('RGB'), dtype=np.float32) / 255.0
    t = torch.from_numpy(a).permute(2, 0, 1)[None]
    _, _, H, W = t.shape
    out = torch.zeros(1, 3, H * scale, W * scale)
    for y in range(0, H, tile):
        for x in range(0, W, tile):
            y0, x0 = max(y - pad, 0), max(x - pad, 0)
            y1, x1 = min(y + tile + pad, H), min(x + tile + pad, W)
            if scale == 2:  # tuiles paires
                y0 -= y0 % 2; x0 -= x0 % 2; y1 -= (y1 - y0) % 2; x1 -= (x1 - x0) % 2
            o = m(t[:, :, y0:y1, x0:x1])
            oy, ox = (y - y0) * scale, (x - x0) * scale
            th, tw = min(tile, H - y) * scale, min(tile, W - x) * scale
            out[:, :, y * scale:y * scale + th, x * scale:x * scale + tw] = o[:, :, oy:oy + th, ox:ox + tw]
    r = (out[0].clamp(0, 1).permute(1, 2, 0).numpy() * 255).round().astype(np.uint8)
    return Image.fromarray(r)

if __name__ == '__main__':
    torch.set_num_threads(4)
    model, scale, src, dst = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
    maxw = int(sys.argv[5]) if len(sys.argv) > 5 else 0
    im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
    up = upscale(im, model, scale)
    if maxw and up.width > maxw: up = up.resize((maxw, round(up.height * maxw / up.width)), Image.LANCZOS)
    up.save(dst, quality=95)
