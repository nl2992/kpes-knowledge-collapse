"""Write an immutable baseline manifest (WP1.2). Refuses to overwrite an existing file."""
import hashlib, json, os, platform, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports/upgrade_v3/baseline_manifest.json"
HF = Path.home() / ".cache/huggingface/hub"

def sha(p, big=False):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()

def main():
    if OUT.exists():
        sys.exit(f"{OUT} exists; baseline manifests are immutable")
    m = {"git_head": git("rev-parse", "HEAD"), "git_dirty": bool(git("status", "--porcelain")),
         "python": platform.python_version(), "platform": platform.platform()}
    try:
        import importlib.metadata as md
        m["packages"] = {p: md.version(p) for p in
                         ("numpy", "scipy", "scikit-learn", "pandas", "torch", "transformers") if _has(md, p)}
    except Exception as e:
        m["packages_error"] = str(e)
    m["gpu"] = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total,driver_version",
                               "--format=csv,noheader"], capture_output=True, text=True).stdout.strip()
    m["hf_snapshots"] = {d.name: sorted(x.name for x in (d / "snapshots").iterdir())
                         for d in sorted(HF.glob("*")) if (d / "snapshots").is_dir()}
    files = {}
    for pat in ("data/processed/**/*", "experiments/*.json", "experiments/*.npz",
                "experiments/results/**/*.json", "reports/data_integrity_audit.json"):
        for p in sorted(ROOT.glob(pat)):
            if p.is_file() and p.stat().st_size < 200_000_000:
                files[p.relative_to(ROOT).as_posix()] = {"sha256": sha(p), "bytes": p.stat().st_size}
    m["files"] = files
    m["raw_data_dir"] = {"path": "data/raw", "hashed": False,
                         "note": "8.3 GB; not hashed in this manifest; hash per benchmark before confirmation"}
    OUT.write_text(json.dumps(m, indent=1))
    print(OUT, len(files), "files hashed")

def _has(md, p):
    try: md.version(p); return True
    except md.PackageNotFoundError: return False

if __name__ == "__main__":
    main()
