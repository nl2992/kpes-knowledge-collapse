"""Fetch public datasets into data/raw/<name>/ via the Hugging Face Hub.

Usage: python -I scripts/fetch_data.py llmrouterbench routerbench culturalbench globalmmlu
Requires `huggingface_hub` (in pyproject). Check sizes on the HF page first; Global-MMLU is large.
Git-hosted sources (Kim et al., BLEnD) are already shallow-cloned into external/.
"""
import sys
from pathlib import Path

from huggingface_hub import snapshot_download

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    # name: (repo_id, allow_patterns or None)
    "llmrouterbench": ("NPULH/LLMRouterBench", None),
    "routerbench": ("withmartian/routerbench", None),
    "culturalbench": ("kellycyy/CulturalBench", None),  # verify repo id against the paper
    "globalmmlu": ("CohereLabs/Global-MMLU", None),
}

for name in sys.argv[1:] or SOURCES:
    repo, patterns = SOURCES[name]
    dest = ROOT / "data" / "raw" / name
    print(f"-> {repo} into {dest}")
    snapshot_download(repo_id=repo, repo_type="dataset", local_dir=dest, allow_patterns=patterns)
