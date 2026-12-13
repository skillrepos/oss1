# readings_cache.py - reuse saved readings so Lab 2's fit runs in seconds
#
# Fitting is slow on a CPU because the frozen stock model has to read every
# ticket, several times over. The model never changes and neither do the
# tickets, so its readings are the same every time. They were worked out once
# and saved in data/lab2_readings.npz. This file hands those saved readings
# back instead of reading the ticket again. Anything not in the file (a new or
# edited ticket, say) is still read live, so results stay correct.
#
# To rebuild the saved file (only needed if the model or the tickets change):
#     cd decisions
#     LAB2_READINGS=record python fit_router.py

import atexit
import hashlib
import os

import numpy as np
import torch

READINGS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "lab2_readings.npz")
SAME = 0.999         # how closely a live reading must match the saved one (1.0 = identical)


def _key(item, chunk_args):
    h = hashlib.sha1(np.asarray(item["ids"], dtype=np.int32).tobytes())
    h.update(repr(sorted(item["spans"].items())).encode())
    h.update(repr(chunk_args).encode())
    return h.hexdigest()


def _fingerprint(agent):
    import laya
    import vegaml

    engine = agent.vega.engine
    return "|".join([laya.__version__, vegaml.__version__, torch.__version__.split("+")[0],
                     str(engine.backbone), engine.base_sha256()])


def use(agent):
    """Serve this agent's readings from the saved file. Returns how many were loaded."""
    from vegaml._common import Perception

    record = os.environ.get("LAB2_READINGS") == "record"
    fingerprint = _fingerprint(agent)
    saved = {}
    if not record and os.path.exists(READINGS):
        data = np.load(READINGS, allow_pickle=False)
        if str(data["fingerprint"]) == fingerprint:
            saved = {name: data[name] for name in data.files if name != "fingerprint"}
    original = Perception.pooled

    def pooled(self, items, chunks=0, chunk_min_tokens=2048, prefix_min=4096, chunk_tokens=128):
        chunk_args = (chunks, chunk_min_tokens, chunk_tokens) if chunks else None
        keys = [_key(item, chunk_args) for item in items]
        missing = [b for b, k in enumerate(keys) if k + ":i" not in saved]
        if missing:
            out = original(self, [items[b] for b in missing], chunks=chunks,
                           chunk_min_tokens=chunk_min_tokens, prefix_min=prefix_min,
                           chunk_tokens=chunk_tokens)
            item, opt = out[0], out[1]
            p = 0
            for r, b in enumerate(missing):
                k = len(items[b]["spans"]["options"])
                saved[keys[b] + ":i"] = item[r].float().cpu().numpy()
                saved[keys[b] + ":o"] = opt[p:p + k].float().cpu().numpy()
                if chunks:
                    saved[keys[b] + ":c"] = out[2][r].float().cpu().numpy()
                    saved[keys[b] + ":m"] = out[3][r].cpu().numpy()
                p += k
        dev = self.model.device if hasattr(self.model, "device") else "cpu"
        item = torch.stack([torch.from_numpy(saved[k + ":i"]) for k in keys]).to(dev)
        opt = torch.cat([torch.from_numpy(saved[k + ":o"]) for k in keys]).to(dev)
        if not chunks:
            return item, opt
        ch = torch.stack([torch.from_numpy(saved[k + ":c"]) for k in keys]).to(dev)
        cm = torch.stack([torch.from_numpy(saved[k + ":m"]) for k in keys]).to(dev)
        return item, opt, ch, cm

    Perception.pooled = pooled

    if saved and not _spot_check(agent, saved, original):
        saved.clear()          # the model changed since the file was made: read everything live

    if record:
        def write():
            np.savez_compressed(READINGS, fingerprint=np.array(fingerprint), **saved)
            print(f"saved {len(saved) // 2} readings to {READINGS}")
        atexit.register(write)
    return len(saved) // 2


def _spot_check(agent, saved, original):
    """Read the first training ticket live and confirm its saved reading still matches."""
    import json

    from vegaml._common import build_prompt

    engine = agent.vega.engine
    perc = engine.perc
    with open(os.path.join(os.path.dirname(READINGS), "train.jsonl")) as handle:
        row = json.loads(handle.readline())
    q = engine._internal(row["questions"]["team"])
    k = len(row["questions"]["team"]["criteria"])
    ids, spans = build_prompt(perc.tok, row["state"], q, engine.cfg["max_len"],
                              option_order=list(range(k)), opt_max_tokens=engine.cfg["opt_max_tokens"],
                              query_first_max_state=engine.cfg.get("query_first_max_state", 0))
    item = {"ids": np.asarray(ids, dtype=np.int32), "spans": spans}
    key = _key(item, None)
    if key + ":i" not in saved:
        return True            # nothing to compare against; the fingerprint already matched
    live, _ = original(perc, [item], prefix_min=engine.cfg.get("prefix_min_tokens", 4096))
    a = live[0].float().cpu().numpy().ravel()
    b = saved[key + ":i"].ravel()
    similarity = float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12))
    return similarity > SAME
