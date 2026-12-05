"""Neuron prototype model for the cortex visual prototype.

This module is intentionally small and educational. It creates 104 synthetic
prototype records inspired by the public H01 release description, replicates
them across a brain-like shell, and computes deterministic spike pulses for
animation. It does not reproduce H01 data and does not model biology.
"""

import math

try:
    import numpy as np
except ImportError:
    np = None

PROTOTYPE_COUNT = 104
REPLICATION_BLOCKS = 200000

def generate_prototypes(count=104, seed=42):
    """Return a list of synthetic prototype dicts."""
    if np is not None:
        rng = np.random.default_rng(seed)
    else:
        import random
        rng = random.Random(seed)
    prototypes = []
    for i in range(count):
        if np is not None:
            arbor = float(rng.uniform(0.05, 0.35))
            axon = float(rng.uniform(0.5, 3.0))
            rate = float(rng.uniform(0.1, 5.0))
            is_exc = bool(rng.random() < 0.8)
        else:
            arbor = rng.uniform(0.05, 0.35)
            axon = rng.uniform(0.5, 3.0)
            rate = rng.uniform(0.1, 5.0)
            is_exc = rng.random() < 0.8
        prototypes.append({
            "id": i,
            "cell_type": "excitatory" if is_exc else "inhibitory",
            "arbor_radius": round(arbor, 4),
            "axon_length": round(axon, 4),
            "base_firing_rate": round(rate, 4),
        })
    return prototypes

def estimate_representations(prototypes=104, blocks=200000):
    """Estimate representation count: prototypes times replication blocks."""
    return int(prototypes * blocks)

def surface_point(rng, a=1.0, b=0.85, c=0.72):
    """Random point on an ellipsoid with a small fold perturbation."""
    if np is not None:
        u = rng.uniform(-1.0, 1.0)
        theta = rng.uniform(0.0, 2.0 * math.pi)
        r_xy = math.sqrt(max(0.0, 1.0 - u * u))
        x = a * r_xy * math.cos(theta)
        y = b * r_xy * math.sin(theta)
        z = c * u
        fold = 0.04 * math.sin(5.0 * theta) * math.sin(3.0 * u)
        scale = 1.0 + fold
        return (x * scale, y * scale, z * scale)
    import random
    u = rng.uniform(-1.0, 1.0)
    theta = rng.uniform(0.0, 2.0 * math.pi)
    r_xy = math.sqrt(max(0.0, 1.0 - u * u))
    x = a * r_xy * math.cos(theta)
    y = b * r_xy * math.sin(theta)
    z = c * u
    return (x, y, z)

def replicate_neurons(prototypes, total=20000, seed=42):
    """Replicate prototypes across the shell. Returns list of dicts."""
    if not prototypes:
        return []
    if np is not None:
        rng = np.random.default_rng(seed)
    else:
        import random
        rng = random.Random(seed)
    neurons = []
    for i in range(total):
        proto = prototypes[i % len(prototypes)]
        pos = surface_point(rng)
        neurons.append({
            "index": i,
            "prototype_id": proto["id"],
            "cell_type": proto["cell_type"],
            "base_firing_rate": proto["base_firing_rate"],
            "position": [round(float(pos[0]), 4), round(float(pos[1]), 4), round(float(pos[2]), 4)],
        })
    return neurons

def compute_spike_pulses(neuron_count, step=0, seed=7, fraction=0.02):
    """Deterministic active indices for a given animation step.

    Returns a sorted list of indices that pulse at this step. The pattern
    shifts each step so the animation appears to travel without storing
    large arrays.
    """
    if neuron_count <= 0:
        return []
    if np is not None:
        rng = np.random.default_rng(seed + step)
        k = max(1, int(neuron_count * fraction))
        chosen = rng.choice(neuron_count, size=min(k, neuron_count), replace=False)
        return sorted(int(x) for x in chosen)
    import random
    rng = random.Random(seed + step)
    k = max(1, int(neuron_count * fraction))
    return sorted(rng.sample(range(neuron_count), min(k, neuron_count)))

__all__ = [
    "PROTOTYPE_COUNT",
    "REPLICATION_BLOCKS",
    "generate_prototypes",
    "estimate_representations",
    "surface_point",
    "replicate_neurons",
    "compute_spike_pulses",
]
