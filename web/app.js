import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const wrap = document.getElementById('canvas-wrap');
const countInput = document.getElementById('count');
const countLabel = document.getElementById('count-label');
const surfaceToggle = document.getElementById('show-surface');
const spikesToggle = document.getElementById('show-spikes');
const pauseButton = document.getElementById('pause');
const rotateButton = document.getElementById('rotate-toggle');

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0d0420);
const camera = new THREE.PerspectiveCamera(45, 1, 0.1, 100);
camera.position.set(0, 0.6, 3.2);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
wrap.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.8;

scene.add(new THREE.AmbientLight(0x8f7bff, 0.7));
const light = new THREE.PointLight(0xb4baff, 1.5);
light.position.set(2, 2, 2);
scene.add(light);

// Brain-like shell
const shellGeo = new THREE.SphereGeometry(1, 96, 96);
const pos = shellGeo.attributes.position;
for (let i = 0; i < pos.count; i++) {
  const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
  const fold = 1 + 0.035 * Math.sin(5 * Math.atan2(y, x)) * Math.sin(3 * z);
  pos.setXYZ(i, x * 1.05 * fold, y * 0.88 * fold, z * 0.75 * fold);
}
shellGeo.computeVertexNormals();
const shellMat = new THREE.MeshStandardMaterial({
  color: 0x4b2b8f, roughness: 0.55, metalness: 0.15,
  emissive: 0x1a0a3d, transparent: true, opacity: 0.92
});
const shell = new THREE.Mesh(shellGeo, shellMat);
scene.add(shell);

let allData = [];
let visibleCount = 20000;
let neuronPoints = null;
let spikePoints = null;
let step = 0;
let spikePaused = false;
let rotatePaused = false;

function hashRandom(seed) {
  let s = seed >>> 0;
  return () => {
    s = (s * 1664525 + 1013904223) >>> 0;
    return s / 4294967296;
  };
}

function spikeIndices(total, stepValue) {
  const rand = hashRandom(7 + stepValue * 9973);
  const k = Math.max(1, Math.floor(total * 0.02));
  const used = new Set();
  while (used.size < k) used.add(Math.floor(rand() * total));
  return [...used];
}

function makePoints(indices, color, size, opacity) {
  const positions = new Float32Array(indices.length * 3);
  const colors = new Float32Array(indices.length * 3);
  const c = new THREE.Color(color);
  indices.forEach((idx, i) => {
    const p = allData[idx].position;
    positions[i * 3] = p[0]; positions[i * 3 + 1] = p[1]; positions[i * 3 + 2] = p[2];
    colors[i * 3] = c.r; colors[i * 3 + 1] = c.g; colors[i * 3 + 2] = c.b;
  });
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  geo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  const mat = new THREE.PointsMaterial({
    size, vertexColors: true, transparent: true, opacity,
    blending: THREE.AdditiveBlending, depthWrite: false
  });
  return new THREE.Points(geo, mat);
}

function rebuild() {
  if (neuronPoints) { scene.remove(neuronPoints); neuronPoints.geometry.dispose(); }
  if (spikePoints) { scene.remove(spikePoints); spikePoints.geometry.dispose(); }
  const idx = allData.slice(0, visibleCount).map((_, i) => i);
  neuronPoints = makePoints(idx, 0x8f7bff, 0.012, 0.85);
  scene.add(neuronPoints);
  if (spikesToggle.checked) {
    spikePoints = makePoints(spikeIndices(visibleCount, step), 0xffd34d, 0.045, 1);
    scene.add(spikePoints);
  }
}

function resize() {
  const w = wrap.clientWidth, h = wrap.clientHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h);
}
window.addEventListener('resize', resize);

countInput.addEventListener('input', () => {
  visibleCount = Number(countInput.value);
  countLabel.textContent = String(visibleCount);
  rebuild();
});
surfaceToggle.addEventListener('change', () => { shell.visible = surfaceToggle.checked; });
spikesToggle.addEventListener('change', rebuild);
pauseButton.addEventListener('click', () => {
  spikePaused = !spikePaused;
  pauseButton.textContent = spikePaused ? 'Resume spikes' : 'Pause spikes';
});
rotateButton.addEventListener('click', () => {
  rotatePaused = !rotatePaused;
  controls.autoRotate = !rotatePaused;
  rotateButton.textContent = rotatePaused ? 'Resume rotation' : 'Pause rotation';
});

fetch('../data/sample_neurons.json').then(r => r.json()).then(data => {
  allData = data;
  rebuild();
  resize();
  animate();
}).catch(err => {
  wrap.innerHTML = '<div style="padding:28px;color:#d8d0ff">Could not load sample data. Run python generate_data.py first, then serve from the project root.</div>';
  console.error(err);
});

let last = 0;
function animate(time) {
  requestAnimationFrame(animate);
  if (!spikePaused && time - last > 160) {
    step += 1;
    if (spikesToggle.checked && allData.length) {
      if (spikePoints) { scene.remove(spikePoints); spikePoints.geometry.dispose(); }
      spikePoints = makePoints(spikeIndices(visibleCount, step), 0xffd34d, 0.045, 1);
      scene.add(spikePoints);
    }
    last = time;
  }
  controls.update();
  renderer.render(scene, camera);
}
resize();
