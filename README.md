# Cortex Neuron Visual

[![Checks](https://github.com/rakshitahooda/cortex-neuron-visual/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/rakshitahooda/cortex-neuron-visual/actions/workflows/checks.yml)

An original portfolio prototype that shows a brain-like cortex surface
with neuron points and animated spike flashes.

This project was inspired by a public discussion about visualizing about
20 million neuron representations with open neuroscience data. This repo
does not reproduce that work and it does not model biology.

## Tech stack

- Public MRI brain surface: FreeSurfer sample subject (Massachusetts
  General Hospital) via NiiVue demo images
- H01 neurons: Lichtman Lab (Harvard) and Google Connectomics
- Shapson-Coe et al., Science 2024 (CC BY 4.0)
- 104 proofread (hand-checked) neurons replicated about 200,000 times
  to reach about 20 million representations
- Yellow spike flashes along reconstructed axons
- Browser rendering: Three.js 0.160.0 (pinned import map) with OrbitControls and vanilla JavaScript
- Data generation: Python with NumPy; prototype module works with or without NumPy installed
- No H01 or NiiVue assets are bundled or loaded; the surface is a procedural shell only

## What you see

- A deep purple 3D scene with a folded ellipsoid shell for the cortex surface.
- Up to 20,000 sample neuron points loaded from generated data.
- Yellow spike flashes that change each animation step.
- Controls for visible neuron count, surface visibility, spikes and rotation.

The full estimate uses simple arithmetic:

104 prototypes times 200,000 replication blocks equals 20,800,000
representations.

That number counts repeated representations. It is not a count of distinct
real neurons.

## Data

- Data concept is the H01 concept of 104 hand-checked neurons replicated
  about 200,000 times to reach about 20M representations.
- Brain surface shape follows the FreeSurfer sample subject via NiiVue
  demo images concept.
- Yellow spike flashes represent spikes along reconstructed axons.
- Shapson-Coe et al., Science 2024 (CC BY 4.0) is the H01 companion paper.
- This demo does not bundle H01 data or NiiVue images. The browser sample
  holds 20,000 synthetic points for performance. The full 20.8M figure is
  an arithmetic estimate only.
- Provenance: data/stats.json records the 104 count, the 200,000 blocks,
  the estimate and the source links above.

Python creates 104 synthetic prototype records with:

- cell type: excitatory or inhibitory
- arbor radius
- axon length
- base firing rate

The prototypes are replicated across an ellipsoid shell. Each step picks a
small deterministic subset to pulse as spikes.

Generated files:

- data/prototypes.json: 104 prototype records
- data/sample_neurons.json: 20,000 sample points for the browser
- data/stats.json: counts, estimate and source links

## Sources

- H01, Lichtman Lab (Harvard) and Google Connectomics:
  https://h01-release.storage.googleapis.com/landing.html
  The release lists 104 proofread (hand-checked) cells at
  gs://h01-release/data/20210601/proofread_104
- Shapson-Coe et al., Science 2024 (CC BY 4.0): A petavoxel fragment of
  human cerebral cortex reconstructed at nanoscale resolution,
  Science 384, eadk4858.
  https://www.science.org/doi/10.1126/science.adk4858
- Brain surface shape: FreeSurfer sample subject (Massachusetts General
  Hospital) via NiiVue demo images:
  https://github.com/niivue/niivue-demo-images
  This project uses the idea of a public brain surface only. It does not
  bundle NiiVue images.

Please check each source for its own terms before reuse.

## Limits

This is an artistic representation, not a scientific simulation.

- Prototype values are synthetic and made for teaching and visuals.
- A real cortex has about 16 billion neurons and varies by region.
- H01 covers about one cubic millimeter of tissue from a surgical sample.
- Spike timing here is visual only and is not based on firing data.
- No medical, clinical or diagnostic claims are made.

## AI agent lesson

Fast agents still need clear architecture and human checks. This build used
a detailed spec for the data model, UI controls and tests, then verified
the outputs by running them.

## Run on Windows with PowerShell

From the project folder:

```powershell
python --version
pip install -r requirements.txt
python generate_data.py
python -m pytest tests -v
python -m http.server 8000
```

Then open:

http://localhost:8000/web/

Note: the app fetches ../data/sample_neurons.json, so serve from the
project root instead of opening index.html by double click.

## Run on macOS/Linux

From the project folder:

```sh
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python generate_data.py
python -m pytest tests -v
python -m http.server 8000
```

Then open `http://localhost:8000/web/`. As on Windows, serve from the project root instead of opening `index.html` by double click, because the app fetches `../data/sample_neurons.json`.

## Run the demo video script

```powershell
python tools/make_video.py
```

This writes assets/demo.mp4. The same file is included in this repo.

## Demo video

assets/demo.mp4 shows the rotating cortex surface with neuron points
and yellow spike flashes. Duration is about 10 seconds.

## Tests

```powershell
python -m pytest tests -v
```

Tests cover prototype count, representation math, cyclic replication,
deterministic spike selection and empty input handling.

## Project structure

```
cortex-neuron-visual/
  src/neuron_model.py
  generate_data.py
  web/index.html
  web/app.js
  web/style.css
  tests/test_neuron_model.py
  tools/make_video.py
  assets/demo.mp4
  data/
```

## License

MIT. See LICENSE.
