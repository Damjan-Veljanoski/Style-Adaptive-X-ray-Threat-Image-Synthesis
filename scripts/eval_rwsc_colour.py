"""Colour fidelity of trained fusion networks on 48 random triplets (dataset seed 999): new combinations
from the same item and background pools as training.

Prints, per checkpoint: mean absolute difference to the bag more than 3 px outside the item (outMAE), to the
multiplicative composite inside the item (inMAE-vs-mult), per-channel mean ratio to the multiplicative composite
inside the item, and the L_LL / L_CSD values. Values in grey levels (0-255).

Usage (from the repo root):
    python scripts/eval_rwsc_colour.py runs/rwsc/rwsc/weights/last.pt [more checkpoints ...]
"""
import sys, torch, torch.nn.functional as F; sys.path.insert(0, "src"); sys.path.insert(0, "scripts")
from pathlib import Path
from xray_tip.rwsc import FusionNet, TripletDataset, losses
from make_synthetic import background_pool
ds = TripletDataset(background_pool(Path("data/pidray_yolo")), 256, 10**6, 999)
b = [ds[i] for i in range(48)]; f, bg, m = [torch.stack(x).cuda() for x in zip(*b)]
mi = m.expand_as(f) > 0.5; out = (1 - F.max_pool2d(m, 7, 1, 3)).expand_as(f) > 0.5
def metr(name, y):
    mult = f * bg
    L = losses(f, bg, y, f, bg)
    inside = [float((y[:, c][mi[:, c]]).mean() / (mult[:, c][mi[:, c]]).mean()) for c in range(3)]
    print(f"{name:28s} outMAE {float((y - bg).abs()[out].mean()) * 255:6.2f}  inMAE-vs-mult {float((y - mult).abs()[mi].mean()) * 255:6.2f}"
          f"  in R/G/B ratio to mult {[round(v, 2) for v in inside]}  ll {float(L['ll']):.3f} csd {float(L['csd']):.3f}")
with torch.no_grad():
    metr("mult", f * bg)
    for w in sys.argv[1:]:
        ck = torch.load(w, weights_only=False); net = FusionNet(**ck["model_args"]).cuda().eval(); net.load_state_dict(ck["state_dict"])
        metr(w.split("/")[-3], net(f, bg, m)[0])
