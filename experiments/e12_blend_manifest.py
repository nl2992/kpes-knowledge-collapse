"""Frozen item manifest for the BLEnD confirmation study (see reports/blend_preregistration.md).

No model is run here. Rules (fixed before any inference):
  unit        one item per (ID, country) question in BLEnD multiple-choice v1.1 (files 1 and 2)
  variant     primary = the variant with the lowest numeric MCQID suffix among variants with no 'dummy' option;
              if every variant has a dummy option, the lowest suffix overall (has_dummy = True)
              alt     = the next-lowest-suffix variant whose option set differs, same dummy preference
                        (distractor-sensitivity check only)
  cluster     template = '<qtype>-<num>' from ID '<qtype>-<lang>-<num>' (translations and all countries share it)
  split       templates shuffled with seed 20261203; first third calibration, remaining two thirds test
Pinned inputs: BLEnD clone commit and the sha256 of both MC files are asserted below.
Output: experiments/blend/manifest.csv
"""
import hashlib
import json
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
BLEND = ROOT / "external" / "BLEnD"
FILES = [BLEND / "evaluation" / "mc_data" / "v1.1" / f"mc_questions_file-{i}.csv" for i in (1, 2)]
SHA256 = {"mc_questions_file-1.csv": None, "mc_questions_file-2.csv": None}  # filled by --write-hashes on first run, then frozen
EXPECTED_COMMIT = "7b9c131"
SEED = 20261203
HASH_FILE = ROOT / "experiments" / "blend" / "input_hashes.json"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    commit = subprocess.run(["git", "-C", str(BLEND), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    assert commit.startswith(EXPECTED_COMMIT), f"BLEnD at {commit}, expected {EXPECTED_COMMIT}"
    hashes = {f.name: sha(f) for f in FILES}
    HASH_FILE.parent.mkdir(parents=True, exist_ok=True)
    if HASH_FILE.exists():
        assert json.loads(HASH_FILE.read_text())["sha256"] == hashes, "BLEnD MC files differ from the frozen hashes"
    else:
        HASH_FILE.write_text(json.dumps({"blend_commit": commit, "sha256": hashes}, indent=1))
    d = pd.concat([pd.read_csv(f) for f in FILES], ignore_index=True)
    p = d.ID.str.split("-", expand=True)
    d["template"] = p[0] + "-" + p[2]
    d["source_lang"] = p[1]
    d["var"] = d.MCQID.str.rsplit("_", n=1).str[1].astype(int)
    d["has_dummy"] = d.choice_countries.map(lambda s: "dummy" in json.loads(s).values())
    d["optset"] = d.choices.map(lambda s: tuple(sorted(json.loads(s).values())))
    rows = []
    for (qid, country), g in d.groupby(["ID", "country"], sort=True):
        g = g.sort_values(["has_dummy", "var"])          # no-dummy variants first, then lowest suffix
        prim = g.iloc[0]
        alt = g[(g.optset != prim.optset)]
        alt = alt.iloc[0] if len(alt) else None
        rows.append(dict(item_id=f"{qid}|{country}", ID=qid, country=country, template=prim.template, source_lang=prim.source_lang,
                         mcqid=prim.MCQID, answer_idx=prim.answer_idx, has_dummy=bool(prim.has_dummy), n_variants=len(g),
                         mcqid_alt=None if alt is None else alt.MCQID, answer_idx_alt=None if alt is None else alt.answer_idx))
    m = pd.DataFrame(rows)
    tmpl = np.array(sorted(m.template.unique()))
    rng = np.random.default_rng(SEED)
    perm = rng.permutation(len(tmpl))
    cal = set(tmpl[perm[: len(tmpl) // 3]])
    m["split"] = np.where(m.template.isin(cal), "calibration", "test")
    out = ROOT / "experiments" / "blend" / "manifest.csv"
    m.to_csv(out, index=False)
    print("items", len(m), "templates", len(tmpl), "calibration templates", len(cal))
    print("split sizes", m.split.value_counts().to_dict(), " has_dummy", int(m.has_dummy.sum()), " no alt", int(m.mcqid_alt.isna().sum()))
    pc = m.pivot_table(index="country", columns="split", values="item_id", aggfunc="count")
    print(pc.sort_values("calibration").to_string())
    print("gold letters (primary):", m.answer_idx.value_counts(normalize=True).round(3).to_dict())
    print("manifest sha256", sha(out))


if __name__ == "__main__":
    main()
