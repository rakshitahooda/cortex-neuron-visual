"""Generate sample data for the web visual.

Run:
    python generate_data.py
Writes data/prototypes.json, data/sample_neurons.json and data/stats.json
"""
import json
from pathlib import Path

from src.neuron_model import (
    generate_prototypes,
    replicate_neurons,
    estimate_representations,
    PROTOTYPE_COUNT,
    REPLICATION_BLOCKS,
)

ROOT = Path(__file__).parent
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)

prototypes = generate_prototypes(104, seed=42)
sample = replicate_neurons(prototypes, total=20000, seed=42)

(DATA / "prototypes.json").write_text(json.dumps(prototypes, indent=2), encoding="utf-8")
(DATA / "sample_neurons.json").write_text(json.dumps(sample, indent=2), encoding="utf-8")

stats = {
    "prototype_count": PROTOTYPE_COUNT,
    "replication_blocks": REPLICATION_BLOCKS,
    "estimated_representations": estimate_representations(),
    "sample_neurons_in_file": len(sample),
    "note": "Representation count is an arithmetic estimate only. Sample file holds 20000 synthetic points for browser performance.",
    "sources": [
        "H01 release: https://h01-release.storage.googleapis.com/landing.html",
        "Science paper: https://www.science.org/doi/10.1126/science.adk4858",
        "NiiVue demo images: https://github.com/niivue/niivue-demo-images",
    ],
}
(DATA / "stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
print("Wrote data/prototypes.json, data/sample_neurons.json, data/stats.json")
print(f"Prototypes: {len(prototypes)}, sample neurons: {len(sample)}")
print(f"Estimated representations: {estimate_representations():,}")
