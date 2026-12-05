from src.neuron_model import (
    generate_prototypes,
    replicate_neurons,
    estimate_representations,
    compute_spike_pulses,
)

def test_prototype_count():
    prototypes = generate_prototypes(104, seed=1)
    assert len(prototypes) == 104
    assert prototypes[0]["id"] == 0
    assert prototypes[0]["cell_type"] in ("excitatory", "inhibitory")

def test_representation_estimate():
    assert estimate_representations(104, 200000) == 20800000
    assert estimate_representations(104, 200000) > 20000000

def test_replicate_uses_prototypes_cyclically():
    prototypes = generate_prototypes(104, seed=42)
    neurons = replicate_neurons(prototypes, total=250, seed=42)
    assert len(neurons) == 250
    assert neurons[0]["prototype_id"] == 0
    assert neurons[104]["prototype_id"] == 0
    assert len(neurons[0]["position"]) == 3

def test_spike_pulses_deterministic():
    first = compute_spike_pulses(1000, step=3, seed=7)
    second = compute_spike_pulses(1000, step=3, seed=7)
    assert first == second
    assert all(0 <= i < 1000 for i in first)
    assert len(first) == 20

def test_spike_pulses_change_between_steps():
    step_a = compute_spike_pulses(1000, step=0, seed=7)
    step_b = compute_spike_pulses(1000, step=1, seed=7)
    assert step_a != step_b

def test_empty_neuron_count():
    assert compute_spike_pulses(0) == []
    assert replicate_neurons([], total=10) == []
