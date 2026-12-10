"""Deterministic response cache keyed on (verifier, revision, prompt). Fails loudly on non-finite values."""
import hashlib, json, math
from pathlib import Path


class VerifierCache:
    def __init__(self, path):
        self.path = Path(path); self.d = json.loads(self.path.read_text()) if self.path.exists() else {}
        self.hits = self.misses = 0

    @staticmethod
    def key(model, revision, prompt, labels):
        return hashlib.sha256(json.dumps([model, revision, prompt, list(labels)]).encode()).hexdigest()

    def get_or_compute(self, key, fn):
        if key in self.d: self.hits += 1; return self.d[key]
        v = fn(); assert all(math.isfinite(x) for x in v), "non-finite verifier output"
        self.d[key] = list(map(float, v)); self.misses += 1; return self.d[key]

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp"); tmp.write_text(json.dumps(self.d)); tmp.replace(self.path)
