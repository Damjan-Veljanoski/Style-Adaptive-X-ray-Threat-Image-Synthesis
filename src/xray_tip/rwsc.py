"""RWSC-Fusion (Duan et al., CVPR 2023), implemented from the paper (no official code exists; L-013).

Network (paper Fig. 2-5):
    shared encoder      Conv -> EA-Dense block -> Conv, applied to the item image I_f and the bag I_b
    fusion              RWSC module (region-wise style control) or, for the ablation, plain concatenation
    decoders            Conv -> EA-Dense block -> Conv; one shared decoder reconstructs I_f and I_b,
                        one decodes the fused image I_fb
EA module (Eq. 5-6):    w = sigmoid(mean_c |AvgPool3x3(F) - F|),  F~ = w * F
RWSC module (Eq. 8-9):  F_fb = conv(F_f ++ F_b); mean maps by mask average pooling inside the item
                        mask; deviation maps = F_fb - mean; separate convs give gamma^fb, beta^fb;
                        the same on F_b gives gamma^b, beta^b; gamma = M*gamma^fb + (1-M)*gamma^b
                        (same for beta); output = gamma * Norm(F_b) + beta
Losses (Eq. 14-18):     L = L_LL + L_CSD + L_recon
    L_LL   = 1 - [log l(I_f, I_fb, w1) + log l(I_b, I_fb, w2)],
             l(x, y, w) = (2 mu_x mu_y + eps) / (mu_x^(4w) + mu_y^2 + eps), local means;
             the optimum drives mu_fb to mu_f^w1 * mu_b^w2. We use w1 = w2 = 1 (the paper's sum
             of 2, without its per-channel weight estimation), i.e. the multiplicative X-ray rule.
    L_CSD  = 1 - [CC(D_f, 1 - S_f) + CC(D_b, 1 - S_b)] / 2,
             D_b = (1 - S_fb) / (1 - S_f), D_f = (1 - S_fb) / (1 - S_b), S = HSV saturation
    L_recon = |I_f - I~_f|_1 + |I_b - I~_b|_1
The network has no down-sampling, so it trains on 256x256 crops and runs on any crop size.

v2 (experiments C v2, D v2; configs/rwsc_v2.yaml): 30 * L_LL + L_CSD + L_recon on raw lab items (L-016).
v3 (experiments C3, D3; configs/rwsc.yaml, D-020, D-021, D-024): the item I_f is calibrated first (raised
to per-class, per-channel exponents, synthesis.calibrate_item), and the loss is
    30 * L_LL(windows 1, 3, 7) + L_sat + L_recon + 10 * L_grad + 10 * L_bg
    L_sat  = |(1 - S_fb) - (1 - S_f)(1 - S_b)| on the item mask dilated by 7 px (pointwise, replaces L_CSD)
    L_grad = |grad log(I_fb + eps) - grad log(I_f * I_b + eps)| on the same region (from Eq. 3-4)
    L_bg   = |I_fb - I_b| more than 3 px outside the item
because the v2 losses constrain only 7x7 means and a scale-invariant correlation, which let the network
dither and over-saturate the item (L-017). All v3 terms are options of `losses`, off by default.
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path

import cv2
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from xray_tip.paths import pick_device

ROOT = Path(__file__).resolve().parents[2]


# ----------------------------------------------------------------------------- network

class EdgeAttention(nn.Module):
    def forward(self, x):
        w = torch.sigmoid((F.avg_pool2d(x, 3, 1, 1, count_include_pad=False) - x).abs().mean(1, keepdim=True))
        return w * x


class EADense(nn.Module):
    """Four densely connected conv blocks; each sees all previous outputs and the edge-enhanced input."""

    def __init__(self, cin: int, growth: int = 16, n: int = 4, ea: bool = True):
        super().__init__()
        self.ea = EdgeAttention() if ea else nn.Identity()  # ea=False: the no-edge-attention ablation (D-006)
        self.blocks = nn.ModuleList(
            nn.Sequential(nn.Conv2d(2 * cin + i * growth, growth, 3, 1, 1), nn.LeakyReLU(0.2, True))
            for i in range(n))
        self.cout = cin + n * growth

    def forward(self, x):
        e = self.ea(x)
        feats = [x]
        for blk in self.blocks:
            feats.append(blk(torch.cat(feats + [e], 1)))
        return torch.cat(feats, 1)


def _stage(cin: int, cmid: int, cout: int, last_act: bool = True, ea: bool = True) -> nn.Sequential:
    dense = EADense(cmid, ea=ea)
    layers = [nn.Conv2d(cin, cmid, 3, 1, 1), nn.LeakyReLU(0.2, True), dense, nn.Conv2d(dense.cout, cout, 3, 1, 1)]
    if last_act:
        layers.append(nn.LeakyReLU(0.2, True))
    return nn.Sequential(*layers)


def masked_mean(x, m):
    return (x * m).sum((2, 3), keepdim=True) / m.sum((2, 3), keepdim=True).clamp_min(1.0)


class RWSCModule(nn.Module):
    def __init__(self, c: int):
        super().__init__()
        self.mix = nn.Sequential(nn.Conv2d(2 * c, c, 1), nn.LeakyReLU(0.2, True))
        self.gamma_fb, self.beta_fb = nn.Conv2d(2 * c, c, 3, 1, 1), nn.Conv2d(2 * c, c, 3, 1, 1)
        self.gamma_b, self.beta_b = nn.Conv2d(2 * c, c, 3, 1, 1), nn.Conv2d(2 * c, c, 3, 1, 1)
        self.norm = nn.InstanceNorm2d(c, affine=False)

    def forward(self, ff, fb, m):
        ffb = self.mix(torch.cat([ff, fb], 1))
        mean_fb = masked_mean(ffb, m).expand_as(ffb)  # mask average pooling, broadcast
        s_fb = torch.cat([mean_fb, ffb - mean_fb], 1)  # mean maps + deviation maps
        mean_b = masked_mean(fb, 1 - m).expand_as(fb)
        s_b = torch.cat([mean_b, fb - mean_b], 1)
        gamma = m * self.gamma_fb(s_fb) + (1 - m) * self.gamma_b(s_b)
        beta = m * self.beta_fb(s_fb) + (1 - m) * self.beta_b(s_b)
        return gamma * self.norm(fb) + beta


class ConcatFusion(nn.Module):
    """Ablation (experiment D): plain feature concatenation instead of region-wise style control."""

    def __init__(self, c: int):
        super().__init__()
        self.net = nn.Sequential(nn.Conv2d(2 * c, c, 1), nn.LeakyReLU(0.2, True), nn.Conv2d(c, c, 3, 1, 1))

    def forward(self, ff, fb, m):
        return self.net(torch.cat([ff, fb], 1))


class FusionNet(nn.Module):
    def __init__(self, fusion: str = "rwsc", c: int = 64, cmid: int = 32, ea: bool = True):
        super().__init__()
        self.fusion_type = fusion
        self.encoder = _stage(3, cmid, c, ea=ea)
        self.fusion = RWSCModule(c) if fusion == "rwsc" else ConcatFusion(c)
        self.dec_rec = _stage(c, c, 3, last_act=False, ea=ea)
        self.dec_fused = _stage(c, c, 3, last_act=False, ea=ea)

    def forward(self, i_f, i_b, m):
        ff, fb = self.encoder(i_f), self.encoder(i_b)
        fused = torch.sigmoid(self.dec_fused(self.fusion(ff, fb, m)))
        return fused, torch.sigmoid(self.dec_rec(ff)), torch.sigmoid(self.dec_rec(fb))


# ----------------------------------------------------------------------------- losses

def _local_mean(x, win: int = 7):
    """Mean over a win x win window; win = 1 is the pixel itself."""
    return x if win == 1 else F.avg_pool2d(x, win, 1, win // 2, count_include_pad=False)


def _log_l(x, y, w: float = 1.0, eps: float = 1e-4, win: int = 7):
    mx, my = _local_mean(x, win), _local_mean(y, win)
    return torch.log((2 * mx * my + eps) / (mx.clamp_min(1e-4) ** (4 * w) + my ** 2 + eps))


def _saturation(x, eps: float = 1e-4):
    mx, mn = x.max(1, keepdim=True)[0], x.min(1, keepdim=True)[0]
    return (mx - mn) / (mx + eps)


def _cc(a, b, eps: float = 1e-6):
    a, b = a.flatten(1), b.flatten(1)
    a, b = a - a.mean(1, keepdim=True), b - b.mean(1, keepdim=True)
    return (a * b).sum(1) / (a.norm(dim=1) * b.norm(dim=1) + eps)


def _cc_masked(a, b, region, eps: float = 1e-6):
    """Correlation coefficient over the pixels where `region` is 1 (per sample)."""
    a, b, r = a.flatten(1), b.flatten(1), region.flatten(1)
    n = r.sum(1, keepdim=True).clamp_min(1.0)
    a = (a - (a * r).sum(1, keepdim=True) / n) * r
    b = (b - (b * r).sum(1, keepdim=True) / n) * r
    return (a * b).sum(1) / (a.norm(dim=1) * b.norm(dim=1) + eps)


def _dilate(m, r: int):
    """Binary mask grown by r pixels (square structuring element)."""
    return m if r <= 0 else F.max_pool2d(m, 2 * r + 1, 1, r)


def _log_grad(i_f, i_b, fused, region, eps: float = 0.02):
    """Log-gradient term (from the paper's Eq. 3-4, log I_fb = log I_f + log I_b): L1 between the spatial
    gradients of log(fused + eps) and of log(I_f * I_b + eps), on neighbouring pixel pairs inside `region`.
    It is zero for the multiplicative composite and ties the fused image's edges and texture to the item's and
    the bag's, which local means cannot do (L-017). eps keeps noise in near-black pixels from dominating."""
    d = torch.log(fused + eps) - torch.log(i_f * i_b + eps)  # gradient of a difference = difference of gradients
    rx, ry = region[..., :, 1:] * region[..., :, :-1], region[..., 1:, :] * region[..., :-1, :]
    gx = ((d[..., :, 1:] - d[..., :, :-1]).abs() * rx).sum() / (3 * rx.sum() + 1)
    gy = ((d[..., 1:, :] - d[..., :-1, :]).abs() * ry).sum() / (3 * ry.sum() + 1)
    return gx + gy


def losses(i_f, i_b, fused, rec_f, rec_b, w1: float = 1.0, w2: float = 1.0, m=None,
           lam_ll: float = 1.0, lam_bg: float = 0.0, ll_windows: tuple[int, ...] = (7,), lam_grad: float = 0.0,
           grad_eps: float = 0.02, region_dilate: int = 7, csd: str = "global", ll_eps: float = 1e-4) -> dict:
    """Paper losses with the defaults (lam_ll = 1, lam_bg = 0, one 7x7 luminance window, global L_CSD).

    Options, none of them in the paper (L-016, L-017, D-020):
        lam_ll > 1       weights the luminance loss more.
        lam_bg > 0       adds an L1 term keeping the output equal to the bag more than 3 px outside the mask `m`.
        ll_windows       the luminance loss is averaged over these window sizes; (1, 3, 7) adds the per-pixel
                         (window 1) and 3x3 scales, so texture inside a 7x7 window is constrained too.
        ll_eps           eps inside the luminance loss. With 1e-4 the optimum for dark item values (below
                         about 0.05, common for calibrated metal) is several times brighter than I_f * I_b;
                         a smaller eps moves it back to the composite (L-019, scripts/check_rwsc_losses.py).
        lam_grad > 0     adds the log-gradient term (_log_grad) on the item mask dilated by `region_dilate` px.
        csd              "global": the paper's correlation over the whole crop; "masked": the same correlation
                         over the dilated item region only; "pointwise": |(1 - S_fb) - (1 - S_f)(1 - S_b)| on
                         that region (no scale invariance, so a stronger saturation contrast is not rewarded).
    `i_f` is the item image the network sees: the calibrated item when calibration is on (D-021)."""
    l_ll = sum(1 - (_log_l(i_f, fused, w1, ll_eps, k) + _log_l(i_b, fused, w2, ll_eps, k)).mean()
               for k in ll_windows) / len(ll_windows)
    s_f, s_b, s_fb = _saturation(i_f), _saturation(i_b), _saturation(fused)
    region = _dilate(m, region_dilate) if (csd != "global" or lam_grad > 0) else None
    if csd == "pointwise":
        l_csd = (((1 - s_fb) - (1 - s_f) * (1 - s_b)).abs() * region).sum() / (region.sum() + 1)
    else:
        d_b = (1 - s_fb) / (1 - s_f).clamp_min(0.05)
        d_f = (1 - s_fb) / (1 - s_b).clamp_min(0.05)
        if csd == "masked":
            l_csd = 1 - (_cc_masked(d_f, 1 - s_f, region) + _cc_masked(d_b, 1 - s_b, region)).mean() / 2
        elif csd == "global":
            l_csd = 1 - (_cc(d_f, 1 - s_f) + _cc(d_b, 1 - s_b)).mean() / 2
        else:
            raise ValueError(csd)
    l_rec = (rec_f - i_f).abs().mean() + (rec_b - i_b).abs().mean()
    l_bg = fused.new_zeros(())
    if lam_bg > 0:
        outside = 1 - F.max_pool2d(m, 7, 1, 3)
        l_bg = ((fused - i_b).abs() * outside).sum() / (3 * outside.sum() + 1)
    l_grad = fused.new_zeros(())
    if lam_grad > 0:
        l_grad = _log_grad(i_f, i_b, fused, region, grad_eps)
    return {"total": lam_ll * l_ll + l_csd + l_rec + lam_bg * l_bg + lam_grad * l_grad, "ll": l_ll, "csd": l_csd,
            "recon": l_rec, "bg": l_bg, "grad": l_grad}


def loss_options(cfg: dict) -> dict:
    """Keyword arguments for `losses` from a configs/rwsc.yaml dictionary (missing keys = v2 behaviour)."""
    return {"w1": cfg["w1"], "w2": cfg["w2"], "lam_ll": cfg.get("lambda_ll", 1.0), "lam_bg": cfg.get("lambda_bg", 0.0),
            "ll_windows": tuple(cfg.get("ll_windows", [7])), "lam_grad": cfg.get("lambda_grad", 0.0),
            "grad_eps": cfg.get("grad_eps", 0.02), "region_dilate": cfg.get("region_dilate", 7),
            "csd": cfg.get("csd", "global"), "ll_eps": float(cfg.get("ll_eps", 1e-4))}


# ----------------------------------------------------------------------------- optional adversarial style term

class PatchDiscriminator(nn.Module):
    """Small patch discriminator for the optional adversarial style term (brief Phase 7; not part of v3).

    Three stride-2 convolutions and a 3x3 head give one real/fake score per 8x8 cell, each seeing about
    38x38 pixels: local texture, noise and colour, not whole object shapes (real PIDray items have other
    shapes than the lab items, which the generator cannot change)."""

    def __init__(self, c: int = 48):
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(3, c, 4, 2, 1), nn.LeakyReLU(0.2, True),
            nn.Conv2d(c, 2 * c, 4, 2, 1), nn.InstanceNorm2d(2 * c), nn.LeakyReLU(0.2, True),
            nn.Conv2d(2 * c, 4 * c, 4, 2, 1), nn.InstanceNorm2d(4 * c), nn.LeakyReLU(0.2, True),
            nn.Conv2d(4 * c, 1, 3, 1, 1))

    def forward(self, x):
        return self.net(x)


def adversarial_losses(d_real, d_fake, m_real, m_fake) -> tuple[torch.Tensor, torch.Tensor]:
    """Least-squares GAN losses on item regions only. `d_*` are patch scores, `m_*` item masks at full
    resolution; a score cell counts if it contains item pixels. Returns (discriminator loss for real and a
    detached fake batch, generator loss for the fake batch)."""
    wr, wf = F.max_pool2d(m_real, 8), F.max_pool2d(m_fake, 8)
    mean = lambda v, w: (v * w).sum() / (w.sum() + 1)  # noqa: E731
    return mean((d_real - 1) ** 2, wr) + mean(d_fake ** 2, wf), mean((d_fake - 1) ** 2, wf)


class RealItemDataset(torch.utils.data.Dataset):
    """256x256 crops of real PIDray train images around a knife, wrench or scissors, with the instance
    masks of all three classes in the crop: the "real" side of the adversarial style term. Only images of
    our own train split are used (no validation or test image, D-005)."""

    NAMES = ("Knife", "Wrench", "Scissors")

    def __init__(self, size: int = 256, length: int = 100000, seed: int = 0):
        d = json.loads((ROOT / "pidray" / "annotations" / "xray_train.json").read_text())
        ours = set((ROOT / "data" / "pidray_yolo" / "splits" / "train.txt").read_text().split())
        cats = {c["id"] for c in d["categories"] if c["name"] in self.NAMES}
        ims = {i["id"]: i for i in d["images"]}
        self.by_image: dict[str, list] = {}
        for a in d["annotations"]:
            im = ims[a["image_id"]]
            if a["category_id"] in cats and a["segmentation"] and im["file_name"] in ours \
                    and min(im["width"], im["height"]) >= size:
                self.by_image.setdefault(im["file_name"], []).append((a["bbox"], a["segmentation"]))
        self.files, self.size, self.length, self.seed = sorted(self.by_image), size, length, seed

    def __len__(self):
        return self.length

    def __getitem__(self, idx):
        rng = random.Random(self.seed * 7_000_003 + idx)
        name = rng.choice(self.files)
        img = cv2.imread(str(ROOT / "pidray" / "train" / name))
        H, W = img.shape[:2]
        m = np.zeros((H, W), np.uint8)
        for _, seg in self.by_image[name]:
            for poly in seg:
                cv2.fillPoly(m, [np.round(np.array(poly).reshape(-1, 2)).astype(np.int32)], 1)
        x, y, w, h = rng.choice(self.by_image[name])[0]
        s = self.size
        x0 = int(min(max(x + w / 2 - s / 2 + rng.randint(-20, 20), 0), W - s))
        y0 = int(min(max(y + h / 2 - s / 2 + rng.randint(-20, 20), 0), H - s))
        return to_tensor(img[y0:y0 + s, x0:x0 + s]), torch.from_numpy(m[y0:y0 + s, x0:x0 + s].astype(np.float32))[None]


# ----------------------------------------------------------------------------- training data

class TripletDataset(torch.utils.data.Dataset):
    """Random (item, bag, mask) triplets as 256x256 crops around a randomly placed lab item.

    Bags: PIDray train-split images with none of our classes (D-005). Items: hand-labelled lab
    items (D-016). Placement follows the synthesis protocol (random rotation/flip, bag region).
    With `calibration` (synthesis.load_calibration) every item is raised to its class's exponents first
    (D-021), so the network sees the same calibrated items as at rendering time. The random choices do
    not depend on it: the same seed gives the same triplets with and without calibration."""

    def __init__(self, backgrounds: list[str], size: int = 256, length: int = 100000, seed: int = 0,
                 calibration: dict | None = None):
        from xray_tip import synthesis as S
        self.bgs, self.size, self.length, self.seed = backgrounds, size, length, seed
        self.items = S.load_items()
        self.calibration = calibration

    def __len__(self):
        return self.length

    def __getitem__(self, idx):
        from xray_tip import synthesis as S  # imported here: modules cannot be pickled to Windows workers
        rng = random.Random(self.seed * 1_000_003 + idx)
        size = self.size
        while True:
            bag = cv2.imread(rng.choice(self.bgs))
            H, W = bag.shape[:2]
            if H < size or W < size:
                continue
            it = rng.choice(self.items)
            angle, flip = rng.uniform(0, 360), rng.random() < 0.5
            long_side = S.rotated_long_side(it, angle, flip)
            scale = min(rng.uniform(0.5, 1.3), (size - 24) / long_side)
            img, a = S.transform_item(it, angle, flip, scale)
            h, w = a.shape
            if h > H or w > W:
                continue
            bm = S.bag_mask(bag)
            ok = False
            for _ in range(30):
                x0, y0 = rng.randrange(0, W - w + 1), rng.randrange(0, H - h + 1)
                if (bm[y0:y0 + h, x0:x0 + w] * (a > 0.5)).sum() >= 0.9 * (a > 0.5).sum():
                    ok = True
                    break
            if ok:
                break
        cx0 = min(max(x0 + w // 2 - size // 2 + rng.randint(-20, 20), 0), W - size)
        cy0 = min(max(y0 + h // 2 - size // 2 + rng.randint(-20, 20), 0), H - size)
        cx0, cy0 = min(cx0, x0), min(cy0, y0)
        cx0, cy0 = max(cx0, x0 + w - size), max(cy0, y0 + h - size)
        if self.calibration is not None:
            img = S.calibrate_item(img, self.calibration[it.cls])
        canvas = np.full((H, W, 3), 255, np.uint8)
        alpha = np.zeros((H, W), np.float32)
        canvas[y0:y0 + h, x0:x0 + w], alpha[y0:y0 + h, x0:x0 + w] = img, a
        sl = (slice(cy0, cy0 + size), slice(cx0, cx0 + size))
        return to_tensor(canvas[sl]), to_tensor(bag[sl]), torch.from_numpy((alpha[sl] >= 0.5).astype(np.float32))[None]


def to_tensor(bgr: np.ndarray) -> torch.Tensor:
    return torch.from_numpy(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0).permute(2, 0, 1)


def to_bgr(t: torch.Tensor) -> np.ndarray:
    x = (t.clamp(0, 1).permute(1, 2, 0).cpu().numpy() * 255.0).round().astype(np.uint8)
    return cv2.cvtColor(x, cv2.COLOR_RGB2BGR)


# ----------------------------------------------------------------------------- inference

class Fuser:
    """Fuse a placed item into a full-resolution bag with a trained network.

    Runs on a crop around the item (at least 256x256, native resolution) and pastes the result
    back; pixels more than a few px outside the item keep the original bag values."""

    def __init__(self, weights: str | Path, device: str | None = None):
        device = pick_device(device)  # cuda, else mps (Apple Silicon), else cpu
        ck = torch.load(weights, map_location=device, weights_only=False)
        self.net = FusionNet(**ck["model_args"]).to(device).eval()
        self.net.load_state_dict(ck["state_dict"])
        self.device = device
        self.calibration = ck.get("calibration")  # exponents the network was trained with (None = raw items)

    @torch.no_grad()
    def __call__(self, bag: np.ndarray, item: np.ndarray, alpha: np.ndarray, return_crop: bool = False):
        H, W = bag.shape[:2]
        ys, xs = np.nonzero(alpha > 0.01)
        pad = 32
        x0, x1 = max(xs.min() - pad, 0), min(xs.max() + 1 + pad, W)
        y0, y1 = max(ys.min() - pad, 0), min(ys.max() + 1 + pad, H)
        if x1 - x0 < 256:
            x0 = max(min(x0, W - 256), 0); x1 = min(x0 + 256, W)
        if y1 - y0 < 256:
            y0 = max(min(y0, H - 256), 0); y1 = min(y0 + 256, H)
        sl = (slice(y0, y1), slice(x0, x1))
        m = torch.from_numpy((alpha[sl] >= 0.5).astype(np.float32))[None, None].to(self.device)
        fused, _, _ = self.net(to_tensor(item[sl])[None].to(self.device), to_tensor(bag[sl])[None].to(self.device), m)
        fused = to_bgr(fused[0])
        wgt = cv2.GaussianBlur(cv2.dilate((alpha[sl] > 0.01).astype(np.float32), np.ones((7, 7), np.uint8)), (0, 0), 1.5)
        out = bag.copy()
        out[sl] = np.clip(bag[sl] * (1 - wgt[..., None]) + fused * wgt[..., None], 0, 255).round().astype(np.uint8)
        return (out, fused, sl) if return_crop else out


def save_checkpoint(path: Path, net: FusionNet, model_args: dict, it: int, calibration: dict | None = None) -> None:
    """`calibration`: the item exponents used in training, stored so rendering can check it uses the same."""
    path.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": net.state_dict(), "model_args": model_args, "iteration": it,
                "calibration": calibration}, path)
