// Viewer 3D de .bbmodel (Blockbench 'free'/'generic' e afins) — TransformersMOD
// Lê cubos com rotação própria, meshes, grupos aninhados (outliner),
// textura embutida (data URI) ou externa e animações por bone.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
const VIEWER_VERSION = 'v4'; // subir a cada correcao (index.html usa ?v= igual)

const viewEl = document.getElementById('view');
const statusEl = document.getElementById('status');
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0b0e14);

const camera = new THREE.PerspectiveCamera(45, 1, 0.1, 5000);
camera.position.set(95, 85, -150);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
viewEl.prepend(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.autoRotateSpeed = 1.2;

scene.add(new THREE.AmbientLight(0xffffff, 0.75));
const sun = new THREE.DirectionalLight(0xffffff, 1.6);
sun.position.set(80, 140, -90);
scene.add(sun);
const fill = new THREE.DirectionalLight(0x88aaff, 0.5);
fill.position.set(-90, 40, 110);
scene.add(fill);

const grid = new THREE.GridHelper(320, 32, 0x2563eb, 0x1f2937);
grid.position.y = 0;
scene.add(grid);
scene.add(new THREE.AxesHelper(40));

// ---------- utilidades de vetor ----------
const deg = THREE.MathUtils.degToRad;
function rotEuler(r) {
  return new THREE.Euler(deg(r?.[0] || 0), deg(r?.[1] || 0), deg(r?.[2] || 0), 'YXZ');
}
function applyElemRot(p, e) {
  const o = e.origin || [0, 0, 0];
  const v = new THREE.Vector3(p[0] - o[0], p[1] - o[1], p[2] - o[2]);
  v.applyEuler(rotEuler(e.rotation));
  return new THREE.Vector3(v.x + o[0], v.y + o[1], v.z + o[2]);
}

// faces do cubo: cantos no sentido anti-horário vistos de fora + normal
function cubeFaces(x0, y0, z0, x1, y1, z1) {
  return {
    north: { n: [0, 0, -1], pts: [[x1, y1, z0], [x0, y1, z0], [x0, y0, z0], [x1, y0, z0]] },
    south: { n: [0, 0, 1], pts: [[x0, y1, z1], [x1, y1, z1], [x1, y0, z1], [x0, y0, z1]] },
    east: { n: [1, 0, 0], pts: [[x1, y1, z1], [x1, y1, z0], [x1, y0, z0], [x1, y0, z1]] },
    west: { n: [-1, 0, 0], pts: [[x0, y1, z0], [x0, y1, z1], [x0, y0, z1], [x0, y0, z0]] },
    up: { n: [0, 1, 0], pts: [[x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0]] },
    down: { n: [0, -1, 0], pts: [[x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1]] },
  };
}
// qual canto da textura (pixel) cada vértice da face recebe
function faceUV(dir, uv) {
  const [u1, v1, u2, v2] = uv;
  const TL = [u1, v1], TR = [u2, v1], BR = [u2, v2], BL = [u1, v2];
  // ordem dos pts acima: TL, TR, BR, BL para north/south/east/west/up;
  // 'down' está girado, mas mantemos a mesma ordem (costuma ficar correto).
  return [TL, TR, BR, BL];
}

function buildBoneGeometry(elementsInBone, groupOrigin, texW, texH) {
  const pos = [], nor = [], uv = [], idx = [];
  let vi = 0;
  const pushV = (p, n, u) => {
    pos.push(p.x - groupOrigin[0], p.y - groupOrigin[1], p.z - groupOrigin[2]);
    nor.push(n.x, n.y, n.z);
    uv.push(u[0] / texW, 1 - u[1] / texH);
    return vi++;
  };
  for (const e of elementsInBone) {
    if (e.type === 'mesh') {
      const verts = e.vertices || {};
      for (const face of Object.values(e.faces || {})) {
        const ids = face.vertices || [];
        const fuv = face.uv || {};
        const done = [];
        for (let k = 1; k < ids.length - 1; k++) {
          const tri = [ids[0], ids[k], ids[k + 1]];
          // vertices de mesh no .bbmodel sao RELATIVOS a origem do elemento
          const eo = e.origin || [0, 0, 0];
          const pts = tri.map(id => { const v = verts[id] || [0, 0, 0]; return applyElemRot([v[0]+eo[0], v[1]+eo[1], v[2]+eo[2]], e); });
          const ab = pts[1].clone().sub(pts[0]);
          const ac = pts[2].clone().sub(pts[0]);
          const n = new THREE.Vector3().crossVectors(ab, ac).normalize();
          const idxs = tri.map((id, j) => {
            const t = fuv[id] || [0, 0];
            const v = pushV(pts[j], n, t);
            done.push(v);
            return v;
          });
          idx.push(idxs[0], idxs[1], idxs[2]);
        }
      }
    } else {
      const [x0, y0, z0] = e.from || [0, 0, 0];
      const [x1, y1, z1] = e.to || [0, 0, 0];
      const faces = cubeFaces(x0, y0, z0, x1, y1, z1);
      const rot = rotEuler(e.rotation);
      for (const [dir, fdesc] of Object.entries(faces)) {
        const face = (e.faces || {})[dir];
        let uvArr = face?.uv;
        if (!uvArr) { const fu = (e.uv || {})[dir]; if (fu?.uv) uvArr = [fu.uv[0], fu.uv[1], fu.uv[0]+fu.uv[2], fu.uv[1]+fu.uv[3]]; }
        if (!uvArr) continue;
        const n = new THREE.Vector3(...fdesc.n).applyEuler(rot).normalize();
        const uvPx = faceUV(dir, uvArr);
        const idxs = fdesc.pts.map((p, j) => pushV(applyElemRot(p, e), n, uvPx[j]));
        idx.push(idxs[0], idxs[1], idxs[2], idxs[0], idxs[2], idxs[3]);
      }
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  return g;
}

// ---------- estado ----------
let root = null;
let groupsByUuid = new Map(); // uuid -> {obj, basePos, baseRot, name}
let currentModel = null;
let material = null;
let anim = null; // {data, tracks: Map uuid -> {channel: [{time, vec, interp}]}}
let animTime = 0, playing = false, speed = 1;
const $ = id => document.getElementById(id);

function resetPose() {
  for (const g of groupsByUuid.values()) {
    g.obj.position.copy(g.basePos);
    g.obj.rotation.copy(g.baseRot);
    g.obj.scale.set(1, 1, 1);
  }
}

function sampleTrack(frames, t) {
  if (!frames?.length) return null;
  if (t <= frames[0].time) return frames[0].vec;
  for (let i = 0; i < frames.length - 1; i++) {
    const a = frames[i], b = frames[i + 1];
    if (t < b.time) {
      if (a.interp === 'step') return a.vec;
      const k = (t - a.time) / Math.max(1e-9, b.time - a.time);
      return [0, 1, 2].map(j => a.vec[j] + (b.vec[j] - a.vec[j]) * k);
    }
  }
  return frames[frames.length - 1].vec;
}

function applyAnimation(t) {
  resetPose();
  if (!anim) return;
  for (const [uuid, channels] of anim.tracks) {
    const g = groupsByUuid.get(uuid);
    if (!g) continue;
    const p = sampleTrack(channels.position, t);
    if (p) g.obj.position.set(g.basePos.x + p[0], g.basePos.y + p[1], g.basePos.z + p[2]);
    const r = sampleTrack(channels.rotation, t);
    if (r) g.obj.rotation.set(deg(r[0]), deg(r[1]), deg(r[2]), 'YXZ');
    const s = sampleTrack(channels.scale, t);
    if (s) g.obj.scale.set(s[0], s[1], s[2]);
  }
}

// ---------- carregamento ----------
async function loadTexture(m, modelUrl) {
  const tex = (m.textures || [])[0];
  if (!tex) return null;
  const img = new Image();
  if (tex.source && tex.source.startsWith('data:')) {
    img.src = tex.source;
  } else if (tex.path || tex.name) {
    const base = modelUrl ? modelUrl.replace(/[^/]*$/, '') : '';
    img.src = base + (tex.path ? tex.path.split(/[\\/]/).pop() : tex.name);
  }
  await img.decode().catch(() => {});
  const t = new THREE.CanvasTexture(img);
  t.magFilter = THREE.NearestFilter;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function validateInBrowser(m, elementsByUuid, groups) {
  const out = [];
  const W = m.resolution?.width || 16, H = m.resolution?.height || 16;
  let oob = 0;
  for (const e of m.elements || []) {
    if (e.type === 'mesh') {
      for (const f of Object.values(e.faces || {}))
        for (const uv of Object.values(f.uv || {}))
          if (uv[0] < 0 || uv[1] < 0 || uv[0] > W || uv[1] > H) oob++;
    } else {
      for (const f of Object.values(e.faces || {})) {
        const u = f.uv;
        if (u && (u[0] < 0 || u[1] < 0 || u[2] > W || u[3] > H)) oob++;
      }
      for (const f of Object.values(e.uv || {})) {
        const u = f.uv;
        if (u && (u[0] < 0 || u[1] < 0 || u[0]+u[2] > W || u[1]+u[3] > H)) oob++;
      }
    }
  }
  const badNames = groups.map(g => g.name).filter(n => !/^[A-Za-z0-9_.\-]+$/.test(n || ''));
  const meshes = (m.elements || []).filter(e => e.type === 'mesh').length;
  out.push(`<span class="ok">✅</span> Formato: <code>${m.meta?.model_format || '?'}</code> · textura ${W}x${H}`);
  out.push(oob === 0 ? `<span class="ok">✅</span> UV fora da textura: <b>0</b>` : `<span class="err">❌</span> UV fora da textura: <b>${oob}</b> faces`);
  out.push(meshes ? `<span class="warn">⚠️</span> Meshes (viewer OK, Minecraft não): <b>${meshes}</b>` : `<span class="ok">✅</span> Sem meshes`);
  out.push(badNames.length ? `<span class="warn">⚠️</span> Nomes não-Geckolib: <b>${badNames.length}</b> (ex.: ${badNames.slice(0, 3).join(', ')})` : `<span class="ok">✅</span> Nomes de bone OK`);
  return out.join('<br>');
}

async function buildModel(m, modelUrl, label) {
  if (root) { scene.remove(root); root.traverse(o => { o.geometry?.dispose?.(); }); }
  groupsByUuid = new Map();
  const elementsByUuid = new Map((m.elements || []).map(e => [e.uuid, e]));
  const W = m.resolution?.width || 16, H = m.resolution?.height || 16;
  const texture = await loadTexture(m, modelUrl);
  material = new THREE.MeshLambertMaterial({ map: texture, side: THREE.DoubleSide, transparent: !texture });
  if (!texture) material.color.set(0x888888);

  root = new THREE.Group();
  const allGroups = [];

  function buildGroup(node, parentObj, parentOrigin) {
    const origin = node.origin || [0, 0, 0];
    const obj = new THREE.Group();
    obj.name = node.name || '?';
    obj.position.set(origin[0] - parentOrigin[0], origin[1] - parentOrigin[1], origin[2] - parentOrigin[2]);
    obj.rotation.copy(rotEuler(node.rotation));
    parentObj.add(obj);
    const rec = { obj, basePos: obj.position.clone(), baseRot: obj.rotation.clone(), name: node.name };
    if (node.uuid) groupsByUuid.set(node.uuid, rec);
    allGroups.push(node);

    const ownElements = [];
    for (const child of node.children || []) {
      if (typeof child === 'string') {
        const e = elementsByUuid.get(child);
        if (e) ownElements.push(e);
      }
    }
    if (ownElements.length) {
      const mesh = new THREE.Mesh(buildBoneGeometry(ownElements, origin, W, H), material);
      mesh.name = (node.name || 'bone') + ' (malha)';
      obj.add(mesh);
    }
    for (const child of node.children || []) {
      if (typeof child !== 'string') buildGroup(child, obj, origin);
    }
    return obj;
  }

  const loose = [];
  for (const node of m.outliner || []) {
    if (typeof node === 'string') {
      const e = elementsByUuid.get(node);
      if (e) loose.push(e);
    } else {
      buildGroup(node, root, [0, 0, 0]);
    }
  }
  if (loose.length) {
    const mesh = new THREE.Mesh(buildBoneGeometry(loose, [0, 0, 0], W, H), material);
    root.add(mesh);
  }
  scene.add(root);

  // centraliza mira
  const box = new THREE.Box3().setFromObject(root);
  const center = box.getCenter(new THREE.Vector3());
  controls.target.set(center.x, center.y, center.z);

  currentModel = m;
  setupAnimations(m);
  $('info').innerHTML =
    `📛 <b>${m.name || label}</b><br>🧊 Cubos: ${(m.elements || []).filter(e => e.type !== 'mesh').length} · 🗿 Meshes: ${(m.elements || []).filter(e => e.type === 'mesh').length}` +
    `<br>📁 Grupos: ${allGroups.length} · 🎬 Animações: ${(m.animations || []).length}` +
    `<br>📐 Caixa: ${box.max.x.toFixed(0)}×${box.max.y.toFixed(0)}×${box.max.z.toFixed(0)} un (${((box.max.y - box.min.y) / 16).toFixed(1)} blocos de altura)`;
  $('checks').innerHTML = validateInBrowser(m, elementsByUuid, allGroups);
  buildTree(m.outliner || []);
  statusEl.textContent = `✅ ${label} carregado — ${$('anim').selectedOptions[0]?.textContent || ''} · viewer ${VIEWER_VERSION}`;
}

function buildTree(outliner) {
  const el = $('tree');
  el.innerHTML = '';
  function render(node, container, depth) {
    if (typeof node === 'string') return;
    const row = document.createElement('div');
    row.className = 'g';
    row.style.marginLeft = depth * 12 + 'px';
    const g = groupsByUuid.get(node.uuid);
    const cb = document.createElement('input');
    cb.type = 'checkbox'; cb.checked = true;
    cb.addEventListener('change', () => { if (g) g.obj.visible = cb.checked; });
    const label = document.createElement('label');
    label.append(cb, document.createTextNode('📁 ' + (node.name || '?')));
    row.appendChild(label);
    container.appendChild(row);
    const sub = document.createElement('div');
    container.appendChild(sub);
    for (const c of node.children || []) if (typeof c !== 'string') render(c, sub, depth + 1);
  }
  for (const n of outliner) if (typeof n !== 'string') render(n, el, 0);
}

function setupAnimations(m) {
  const sel = $('anim');
  sel.innerHTML = '';
  for (const a of m.animations || []) {
    const o = document.createElement('option');
    o.value = a.uuid || a.name;
    o.textContent = `${a.name} (${a.length}s · ${a.loop})`;
    o.dataset.name = a.name;
    sel.appendChild(o);
  }
  sel.onchange = () => selectAnimation();
  selectAnimation();
}

function selectAnimation() {
  if (!currentModel) return;
  const sel = $('anim');
  const opt = sel.selectedOptions[0];
  const a = (currentModel.animations || []).find(x => (x.uuid || x.name) === sel.value);
  anim = null; animTime = 0;
  if (a) {
    const tracks = new Map();
    for (const [uuid, animator] of Object.entries(a.animators || {})) {
      if (animator.type && animator.type !== 'bone') continue;
      const ch = {};
      for (const kf of animator.keyframes || []) {
        const dp = kf.data_points?.[0];
        if (!dp) continue;
        const vec = ['x', 'y', 'z'].map(k => {
          const v = parseFloat(dp[k]);
          return Number.isFinite(v) ? v : 0;
        });
        (ch[kf.channel] ||= []).push({ time: kf.time, vec, interp: kf.interpolation });
      }
      for (const frames of Object.values(ch)) frames.sort((p, q) => p.time - q.time);
      tracks.set(uuid, ch);
    }
    anim = { data: a, tracks };
    $('scrub').max = a.length || 1;
  }
  applyAnimation(0);
  $('time').textContent = `0.00s / ${opt?.dataset.name ? a.length : 0}s`;
  statusEl.textContent = `🎬 ${opt?.textContent || 'sem animação'}`;
}

// ---------- UI ----------
$('play').addEventListener('click', () => {
  playing = !playing;
  $('play').textContent = playing ? '⏸ Pausar' : '▶ Tocar';
  $('play').classList.toggle('active', playing);
});
$('scrub').addEventListener('input', e => { animTime = parseFloat(e.target.value); applyAnimation(animTime); });
$('speed').addEventListener('input', e => { speed = parseFloat(e.target.value); $('speedv').textContent = speed.toFixed(1) + 'x'; });
$('wire').addEventListener('change', e => { if (material) material.wireframe = e.target.checked; });
$('grid').addEventListener('change', e => { grid.visible = e.target.checked; });
$('spin').addEventListener('change', e => { controls.autoRotate = e.target.checked; });

async function loadFromUrl(url, label) {
  statusEl.textContent = `⏳ Carregando ${label}…`;
  try {
    const r = await fetch(url, { cache: 'no-store' }); // sem cache: modelo atualizado aparece na hora
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    const m = await r.json();
    await buildModel(m, url, label);
  } catch (err) {
    statusEl.innerHTML = `❌ Erro ao carregar ${label}: ${err.message}. Sirva o repositório (python3 -m http.server) ou abra o arquivo manualmente.`;
  }
}
document.querySelectorAll('.model-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.model-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    loadFromUrl(btn.dataset.url, btn.dataset.label);
  });
});
$('file').addEventListener('change', async e => {
  const f = e.target.files[0];
  if (!f) return;
  const m = JSON.parse(await f.text());
  await buildModel(m, null, f.name);
});
viewEl.addEventListener('dragover', e => { e.preventDefault(); $('drop').style.display = 'grid'; });
viewEl.addEventListener('dragleave', () => { $('drop').style.display = 'none'; });
viewEl.addEventListener('drop', async e => {
  e.preventDefault(); $('drop').style.display = 'none';
  const f = e.dataTransfer.files[0];
  if (f) { const m = JSON.parse(await f.text()); await buildModel(m, null, f.name); }
});

// ---------- loop ----------
function resize() {
  const w = viewEl.clientWidth, h = viewEl.clientHeight;
  if (!w || !h) return;
  renderer.setSize(w, h);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
}
new ResizeObserver(resize).observe(viewEl);
resize();

const clock = new THREE.Clock();
function tick() {
  requestAnimationFrame(tick);
  const dt = clock.getDelta() * speed;
  if (playing && anim) {
    animTime += dt;
    const len = anim.data.length || 1;
    if (animTime > len) {
      if (anim.data.loop === 'loop') animTime %= len;
      else { animTime = len; playing = false; $('play').textContent = '▶ Tocar'; $('play').classList.remove('active'); }
    }
    $('scrub').value = animTime;
    $('time').textContent = `${animTime.toFixed(2)}s / ${len}s`;
    applyAnimation(animTime);
  }
  controls.update();
  renderer.render(scene, camera);
}
tick();

loadFromUrl('../modelos-referencia/Sideswipe-GT-V12.bbmodel', 'Sideswipe GT V12');
