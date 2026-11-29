"""waifu2x neural super-resolution on CPU via ncnn (models in kitob/models, MIT licence).

    from sr import upscale2x
    out_rgb_uint8 = upscale2x(rgb_uint8, model="upconv_7_photo", noise=1)   # 2x, tiled

Models: upconv_7_photo (photos), upconv_7_anime_style_art_rgb and cunet (flat drawings / icons).
Alpha is handled by the caller (upscale the alpha channel with Lanczos).
"""
import numpy as np
import ncnn

HERE = __file__.rsplit("/tools/", 1)[0]
_nets = {}


def _net(model, noise):
    key = (model, noise)
    if key not in _nets:
        n = ncnn.Net()
        n.opt.use_vulkan_compute = False
        n.opt.num_threads = max(1, __import__("os").cpu_count() or 1)
        base = f"{HERE}/models/models-{model}/"
        name = f"noise{noise}_scale2.0x_model" if noise >= 0 else "scale2.0x_model"
        n.load_param(base + name + ".param")
        n.load_model(base + name + ".bin")
        _nets[key] = n
    return _nets[key]


def _run_tile(net, tile):                      # tile: h x w x 3 float32 0..1
    h, w, _ = tile.shape
    mat = ncnn.Mat.from_pixels(np.ascontiguousarray((tile * 255).astype(np.uint8)), ncnn.Mat.PixelType.PIXEL_RGB, w, h)
    mat.substract_mean_normalize([0, 0, 0], [1 / 255.0] * 3)
    ex = net.create_extractor()
    ex.input("Input1", mat)
    _, out = ex.extract("Eltwise4")
    o = np.array(out)                          # 3 x H x W
    return np.clip(np.transpose(o, (1, 2, 0)), 0, 1)


PREPAD = {"upconv_7_photo": 7, "upconv_7_anime_style_art_rgb": 7, "cunet": 18}


def upscale2x(rgb, model="upconv_7_photo", noise=1, tile=96, prepad=None):
    """rgb: H x W x 3 uint8 -> 2H x 2W x 3 uint8."""
    net = _net(model, noise)
    prepad = prepad or PREPAD[model]
    img = rgb.astype(np.float32) / 255.0
    H, W, _ = img.shape
    pad = np.pad(img, ((prepad, prepad), (prepad, prepad), (0, 0)), mode="edge")
    out = np.zeros((H * 2, W * 2, 3), np.float32)
    for y in range(0, H, tile):
        for x in range(0, W, tile):
            y1, x1 = min(y + tile, H), min(x + tile, W)
            t = pad[y:y1 + 2 * prepad, x:x1 + 2 * prepad]
            o = _run_tile(net, t)
            # network output is already trimmed by `prepad` px per side (x2), so o is exactly 2*(tile) in size
            out[y * 2:y1 * 2, x * 2:x1 * 2] = o
    return (out * 255 + 0.5).astype(np.uint8)
