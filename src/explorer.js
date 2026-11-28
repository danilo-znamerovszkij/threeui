// "This moment, answered fifteen ways": a list of systems and, for the chosen one,
// a slowly tilting three.js dial, its value, a sentence reading it aloud, and where it sits in history.
(function () {
  const root = document.getElementById("explorer");
  if (!root) return;
  const reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  const list = document.getElementById("ex-list");
  const stage = document.getElementById("ex-stage");
  const el = (id) => document.getElementById(id);
  const vEl = el("ex-value"), nEl = el("ex-note"), tEl = el("ex-title"), eraEl = el("ex-era"), readEl = el("ex-read"),
    aboutEl = el("ex-about"), linkEl = el("ex-link"), tlDot = el("ex-tl-dot"), tlLabel = el("ex-tl-label");

  /* ---- list ---- */
  const items = clocks.map((c, i) => {
    const ctx = context[c.id];
    const b = document.createElement("button");
    b.type = "button"; b.className = "ex-item"; b.setAttribute("role", "tab"); b.id = "ex-tab-" + c.id;
    b.setAttribute("aria-controls", "ex-panel");
    b.innerHTML = `<span class="ex-i-top"><span class="ex-i-name"></span><span class="ex-i-era"></span></span><span class="ex-i-val"></span>`;
    b.querySelector(".ex-i-name").textContent = c.label;
    b.querySelector(".ex-i-era").textContent = ctx.era;
    b.addEventListener("click", () => select(i, true));
    list.append(b);
    return { c, ctx, b, val: b.querySelector(".ex-i-val") };
  });
  list.addEventListener("keydown", (e) => {
    const k = e.key; if (!["ArrowDown", "ArrowUp", "ArrowRight", "ArrowLeft", "Home", "End"].includes(k)) return;
    e.preventDefault();
    let j = cur + (k === "ArrowDown" || k === "ArrowRight" ? 1 : k === "ArrowUp" || k === "ArrowLeft" ? -1 : 0);
    if (k === "Home") j = 0; if (k === "End") j = items.length - 1;
    j = (j + items.length) % items.length; select(j, true); items[j].b.focus();
  });

  /* ---- timeline scale: compress the deep past, open up the recent ---- */
  const tlX = (y) => 1 - Math.sqrt((2101 - y) / 5601);
  const tl = el("ex-tl-ticks");
  [[-3000, "3000 BCE"], [-1000, "1000 BCE"], [1, "1 CE"], [1000, "1000"], [1800, "1800"], [2026, "now"]].forEach(([y, l]) => {
    const s = document.createElement("span"); s.style.left = (tlX(y) * 100).toFixed(2) + "%"; s.textContent = l; tl.append(s);
  });

  /* ---- selection ---- */
  let cur = -1;
  function select(i, user) {
    if (i === cur) return;
    cur = i;
    const it = items[i];
    items.forEach((x, j) => { x.b.setAttribute("aria-selected", String(j === i)); x.b.tabIndex = j === i ? 0 : -1; });
    if (user && matchMedia("(max-width: 52rem)").matches) it.b.scrollIntoView({ block: "nearest", inline: "center", behavior: reduce ? "auto" : "smooth" });
    tEl.textContent = it.c.label;
    eraEl.textContent = `${it.ctx.era} · ${it.ctx.place}`;
    aboutEl.textContent = it.ctx.about;
    if (it.ctx.origin == null) { tlDot.style.opacity = "0"; tlLabel.textContent = "No single date of origin"; tlLabel.style.left = "50%"; }
    else {
      tlDot.style.opacity = "1"; const x = (tlX(it.ctx.origin) * 100).toFixed(2) + "%"; tlDot.style.left = x;
      tlLabel.style.left = `clamp(3rem, ${x}, calc(100% - 3rem))`;
      tlLabel.textContent = it.ctx.origin < 0 ? `${-it.ctx.origin} BCE` : it.ctx.origin < 1000 ? `${it.ctx.origin} CE` : String(it.ctx.origin);
    }
    const chap = document.getElementById(it.ctx.chapter);
    const num = chap ? chap.querySelector(".ch-num").textContent : "";
    const name = chap ? chap.querySelector("h2").textContent : "";
    linkEl.href = "#" + it.ctx.chapter; linkEl.textContent = `Read more in ${num === "Prologue" || num === "Coda" ? num : "Chapter " + num}, ${name}`;
    root.dataset.sys = it.c.id;
    stage.classList.remove("swap"); void stage.offsetWidth; stage.classList.add("swap");
    tick(true);
    if (dial) dial.build(it.ctx.dial(new Date()), it.c.id);
  }

  /* ---- live values ---- */
  let lastRead = 0;
  function tick(force) {
    const d = new Date();
    items.forEach((x) => { try { const r = x.c.fn(d); if (x.val.textContent !== r.value) x.val.textContent = r.value; } catch (e) {} });
    const it = items[cur]; if (!it) return;
    try {
      const r = it.c.fn(d);
      if (vEl.textContent !== r.value) vEl.textContent = r.value;
      if (nEl.textContent !== r.note) nEl.textContent = r.note;
    } catch (e) {}
    if (force || d - lastRead > 1000) { lastRead = +d; try { const t = it.ctx.read(d); if (readEl.textContent !== t) readEl.textContent = t; } catch (e) {} }
  }
  setInterval(() => tick(false), reduce ? 1000 : 200);

  /* ---- three.js dial ---- */
  let dial = null;
  const canvasWrap = el("ex-canvas");
  function css(name) { return getComputedStyle(document.documentElement).getPropertyValue(name).trim() || "#000"; }

  function makeDial() {
    if (!window.THREE) return null;
    const T = window.THREE;
    let renderer;
    try { renderer = new T.WebGLRenderer({ antialias: true, alpha: true }); } catch (e) { return null; }
    renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
    canvasWrap.append(renderer.domElement);
    const scene = new T.Scene();
    const cam = new T.PerspectiveCamera(32, 1, 0.1, 100);
    cam.position.set(0, 0, 9.2);
    const tiltGroup = new T.Group(); scene.add(tiltGroup);
    let content = new T.Group(); tiltGroup.add(content);
    let colors = {};
    const readColors = () => { colors = { ink: new T.Color(css("--ink")), ink2: new T.Color(css("--ink-2")), rule: new T.Color(css("--rule")), acc: new T.Color(css("--verdigris")), gilt: new T.Color(css("--gilt")) }; };
    readColors();

    // A faint armillary: an equator and two meridians around a small globe.
    const sphere = new T.Group(); scene.add(sphere);
    const ringGeo = (r, seg = 128) => { const g = new T.BufferGeometry(); const p = []; for (let i = 0; i <= seg; i++) { const a = (i / seg) * Math.PI * 2; p.push(Math.cos(a) * r, Math.sin(a) * r, 0); } g.setAttribute("position", new T.Float32BufferAttribute(p, 3)); return g; };
    const armMat = new T.LineBasicMaterial({ color: colors.rule, transparent: true, opacity: 0.55 });
    [[0, 0], [Math.PI / 2, 0], [Math.PI / 2, Math.PI / 2]].forEach(([rx, ry]) => { const l = new T.Line(ringGeo(0.55), armMat); l.rotation.set(rx, ry, 0); sphere.add(l); });
    const axis = new T.Line(new T.BufferGeometry().setFromPoints([new T.Vector3(0, -0.8, 0), new T.Vector3(0, 0.8, 0)]), armMat); sphere.add(axis);
    sphere.rotation.z = 0.41; // the Earth's tilt, 23.4°

    const texCache = new Map();
    function label(text, size, color, font) {
      const key = text + size + color.getHexString() + font;
      let tex = texCache.get(key);
      const scale = 2;
      const c = document.createElement("canvas"); const g = c.getContext("2d");
      const px = size * 64;
      g.font = `${px}px ${font}`;
      const w = Math.ceil(g.measureText(text).width) + 8, h = Math.ceil(px * 1.35);
      if (!tex) {
        c.width = w * scale; c.height = h * scale; g.scale(scale, scale);
        g.font = `${px}px ${font}`; g.fillStyle = "#" + color.getHexString(); g.textAlign = "center"; g.textBaseline = "middle";
        g.fillText(text, w / 2, h / 2 + px * 0.04);
        tex = new T.CanvasTexture(c); tex.anisotropy = 4; tex.needsUpdate = true; tex.userData = { w, h };
        texCache.set(key, tex);
      }
      const m = new T.SpriteMaterial({ map: tex, transparent: true, depthWrite: false });
      const s = new T.Sprite(m);
      const k = 1 / 64;
      s.scale.set(tex.userData.w * k * 1, tex.userData.h * k * 1, 1);
      return s;
    }

    let rings = [], hands = [], spinWave = null;
    function build(spec, id) {
      readColors(); armMat.color = colors.rule;
      tiltGroup.remove(content); content.traverse((o) => { if (o.geometry) o.geometry.dispose(); if (o.material && o.material.map === undefined) o.material.dispose && o.material.dispose(); });
      content = new T.Group(); tiltGroup.add(content); rings = []; hands = []; spinWave = null;
      const fontDisp = `"IM Fell English", Georgia, serif`, fontMono = `"IBM Plex Mono", monospace`, fontSym = `"Noto Sans Symbols", "Segoe UI Symbol", sans-serif`;
      spec.forEach((r, ri) => {
        const R = r.inner ? 1.75 : 2.6;
        const g = new T.Group(); content.add(g);
        const line = new T.Line(ringGeo(R, 180), new T.LineBasicMaterial({ color: r.inner ? colors.rule : colors.ink, transparent: true, opacity: r.inner ? 0.9 : 1 }));
        g.add(line);
        // segment boundaries (weighted for the yugas)
        const weights = r.weights || Array(r.n).fill(1);
        const total = weights.reduce((a, b) => a + b, 0);
        const bounds = [0]; weights.forEach((w, i) => bounds.push(bounds[i] + w / total));
        const angle = (f) => Math.PI / 2 - f * Math.PI * 2; // 0 at top, clockwise
        const tickPts = [];
        bounds.slice(0, -1).forEach((f) => { const a = angle(f); const r1 = R + (r.inner ? -0.1 : 0.14), r0 = R - (r.inner ? 0.1 : 0.14); tickPts.push(new T.Vector3(Math.cos(a) * r0, Math.sin(a) * r0, 0), new T.Vector3(Math.cos(a) * r1, Math.sin(a) * r1, 0)); });
        if (r.sub) { for (let i = 0; i < r.n * r.sub; i++) { if (i % r.sub === 0) continue; const a = angle(i / (r.n * r.sub)); const r0 = R - 0.06; tickPts.push(new T.Vector3(Math.cos(a) * r0, Math.sin(a) * r0, 0), new T.Vector3(Math.cos(a) * R, Math.sin(a) * R, 0)); } }
        g.add(new T.LineSegments(new T.BufferGeometry().setFromPoints(tickPts), new T.LineBasicMaterial({ color: colors.ink2, transparent: true, opacity: 0.8 })));
        // labels
        const every = r.labelEvery === undefined ? 1 : r.labelEvery;
        if (r.labels && every) {
          const many = r.n > 14;
          r.labels.forEach((t, i) => {
            if (i % every) return;
            const f = r.centered ? (bounds[i] + bounds[i + 1]) / 2 : bounds[i];
            const a = angle(f); const rr = R + (r.inner ? -0.42 : 0.52);
            const size = r.symbols ? 0.34 : many ? 0.2 : r.n > 10 ? 0.21 : 0.25;
            const s = label(t, size, r.inner ? colors.ink2 : colors.ink, r.symbols ? fontSym : /^[@\d]/.test(t) ? fontMono : fontDisp);
            s.position.set(Math.cos(a) * rr, Math.sin(a) * rr, 0); g.add(s);
          });
        }
        if (r.markers) r.markers.forEach(([f, t]) => {
          const a = angle(f); const s = label(t, 0.2, colors.ink2, fontMono); s.position.set(Math.cos(a) * (R + 0.5), Math.sin(a) * (R + 0.5), 0); g.add(s);
          g.add(new T.LineSegments(new T.BufferGeometry().setFromPoints([new T.Vector3(Math.cos(a) * (R - 0.16), Math.sin(a) * (R - 0.16), 0), new T.Vector3(Math.cos(a) * (R + 0.16), Math.sin(a) * (R + 0.16), 0)]), new T.LineBasicMaterial({ color: colors.ink })));
        });
        // filled arc from 0 to the marker
        const arcGeo = new T.BufferGeometry(); arcGeo.setAttribute("position", new T.Float32BufferAttribute(new Float32Array(3 * 241), 3));
        const arc = new T.Line(arcGeo, new T.LineBasicMaterial({ color: colors.acc, transparent: true, opacity: 0.9 }));
        arc.position.z = 0.01; g.add(arc);
        // hand and bead
        const handGeo = new T.BufferGeometry().setFromPoints([new T.Vector3(0, 0, 0), new T.Vector3(0, R - 0.02, 0)]);
        const hand = new T.Line(handGeo, new T.LineBasicMaterial({ color: colors.acc, transparent: true, opacity: r.inner ? 0.5 : 0.9 }));
        g.add(hand);
        const bead = new T.Mesh(new T.CircleGeometry(r.inner ? 0.07 : 0.1, 32), new T.MeshBasicMaterial({ color: colors.acc }));
        bead.position.z = 0.02; g.add(bead);
        const halo = new T.Mesh(new T.RingGeometry(0.15, 0.17, 48), new T.MeshBasicMaterial({ color: colors.acc, transparent: true, opacity: 0.5 }));
        halo.position.z = 0.02; g.add(halo);
        rings.push({ r, R, arc, hand, bead, halo, shown: r.frac, angle });
        if (r.moon !== undefined) {
          // a moon in the centre: lit part drawn on a canvas
          const c = document.createElement("canvas"); c.width = c.height = 256; const x = c.getContext("2d");
          const f = r.moon, lit = "#" + colors.ink.getHexString(), dark = "#" + colors.rule.getHexString();
          x.fillStyle = dark; x.beginPath(); x.arc(128, 128, 110, 0, Math.PI * 2); x.fill();
          x.fillStyle = lit; x.beginPath();
          const k = Math.cos(f * Math.PI * 2); // 1 new, -1 full
          const waxing = f < 0.5;
          x.arc(128, 128, 110, -Math.PI / 2, Math.PI / 2, !waxing);
          x.ellipse(128, 128, Math.abs(k) * 110, 110, 0, Math.PI / 2, -Math.PI / 2, (k > 0) === waxing ? !waxing : waxing);
          x.fill();
          const tex = new T.CanvasTexture(c);
          const m = new T.Mesh(new T.CircleGeometry(0.62, 64), new T.MeshBasicMaterial({ map: tex, transparent: true }));
          m.position.z = 0.05; content.add(m); sphere.visible = false;
        } else sphere.visible = true;
        if (r.wave) {
          const wg = new T.BufferGeometry(); wg.setAttribute("position", new T.Float32BufferAttribute(new Float32Array(3 * 361), 3));
          spinWave = { line: new T.Line(wg, new T.LineBasicMaterial({ color: colors.acc, transparent: true, opacity: 0.55 })), R: R - 0.35 };
          content.add(spinWave.line);
        }
      });
      content.scale.setScalar(0.92); content.userData.t = 0;
      dialId = id; resize();
    }
    let dialId = "";
    function setArc(ring, f) {
      const pos = ring.arc.geometry.attributes.position; const n = 240;
      const f0 = ring.r.markers ? 0 : 0;
      for (let i = 0; i <= n; i++) { const a = ring.angle(f0 + (f - f0) * (i / n)); pos.setXYZ(i, Math.cos(a) * ring.R, Math.sin(a) * ring.R, 0); }
      pos.needsUpdate = true;
    }
    function update(d, dt) {
      const it = items[cur]; if (!it) return;
      let spec; try { spec = it.ctx.dial(d); } catch (e) { return; }
      rings.forEach((ring, i) => {
        const target = spec[i] ? ((spec[i].frac % 1) + 1) % 1 : ring.shown;
        let cur = ring.shown;
        let delta = target - cur; if (delta > 0.5) delta -= 1; if (delta < -0.5) delta += 1;
        // fast systems (seconds) track directly; slow ones glide
        const k = reduce ? 1 : Math.min(1, dt * (spec[i] && spec[i].snap ? 10 : 7));
        cur = Math.abs(delta) < 1e-5 ? target : cur + delta * k;
        cur = ((cur % 1) + 1) % 1; ring.shown = cur;
        const a = ring.angle(cur);
        ring.hand.rotation.z = a - Math.PI / 2;
        ring.bead.position.set(Math.cos(a) * ring.R, Math.sin(a) * ring.R, 0.02);
        ring.halo.position.copy(ring.bead.position);
        const pulse = 1 + 0.18 * Math.sin(performance.now() / 420);
        ring.halo.scale.setScalar(pulse);
        setArc(ring, cur);
      });
      if (spinWave) {
        const pos = spinWave.line.geometry.attributes.position, ph = performance.now() / 60;
        for (let i = 0; i <= 360; i++) { const a = (i / 360) * Math.PI * 2; const r = spinWave.R + 0.06 * Math.sin(a * 48 + ph); pos.setXYZ(i, Math.cos(a) * r, Math.sin(a) * r, 0); }
        pos.needsUpdate = true;
      }
    }
    function resize() {
      const w = canvasWrap.clientWidth, h = canvasWrap.clientHeight;
      if (!w || !h) return;
      renderer.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix();
      const wide = w / h > 1.2;
      // Fit the dial and its labels (radius ~3.25) with a margin; on wide stages shift it right of the readout.
      const halfH = 3.45, need = wide ? halfH : Math.max(halfH, 3.45 / (w / h));
      cam.position.z = need / Math.tan((cam.fov / 2) * Math.PI / 180);
      const halfW = halfH * (w / h);
      tiltGroup.position.x = wide ? Math.max(0, halfW - 3.35) : 0;
      sphere.position.x = tiltGroup.position.x;
    }
    new ResizeObserver(resize).observe(canvasWrap);
    let mx = 0, my = 0, tx = 0, ty = 0;
    canvasWrap.addEventListener("pointermove", (e) => { const r = canvasWrap.getBoundingClientRect(); tx = ((e.clientX - r.left) / r.width - 0.5) * 2; ty = ((e.clientY - r.top) / r.height - 0.5) * 2; });
    canvasWrap.addEventListener("pointerleave", () => { tx = 0; ty = 0; });
    let visible = true, last = performance.now();
    new IntersectionObserver((es) => { visible = es[0].isIntersecting; if (visible) { last = performance.now(); requestAnimationFrame(loop); } }).observe(canvasWrap);
    function loop(now) {
      if (!visible) return;
      const dt = Math.min(0.05, (now - last) / 1000); last = now;
      mx += (tx - mx) * Math.min(1, dt * 4); my += (ty - my) * Math.min(1, dt * 4);
      const t = now / 1000;
      tiltGroup.rotation.x = -0.42 + (reduce ? 0 : Math.sin(t * 0.21) * 0.05) + my * 0.12;
      tiltGroup.rotation.y = (reduce ? 0 : Math.sin(t * 0.17) * 0.09) + mx * 0.22;
      sphere.rotation.y += reduce ? 0 : dt * 0.25;
      sphere.rotation.x = tiltGroup.rotation.x * 0.5;
      // entrance
      const s = content.scale.x; content.scale.setScalar(s + (1 - s) * Math.min(1, dt * 6));
      update(new Date(), dt);
      renderer.render(scene, cam);
      requestAnimationFrame(loop);
    }
    requestAnimationFrame(loop);
    const reTheme = () => { texCache.clear(); const it = items[cur]; if (it) build(it.ctx.dial(new Date()), it.c.id); };
    if (window.matchMedia) matchMedia("(prefers-color-scheme: dark)").addEventListener("change", reTheme);
    new MutationObserver(reTheme).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
    return { build };
  }

  function start() {
    dial = makeDial();
    if (!dial) root.classList.add("no-gl");
    select(0, false);
  }
  const fontsReady = document.fonts && document.fonts.load
    ? Promise.all([document.fonts.load('20px "IM Fell English"'), document.fonts.load('20px "IBM Plex Mono"'), document.fonts.load('20px "Noto Sans Symbols"', "♄♃♂☉♀☿☽")]).catch(() => {})
    : Promise.resolve();
  Promise.race([fontsReady, new Promise((r) => setTimeout(r, 1500))]).then(start);
})();
