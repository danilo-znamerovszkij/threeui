(function () {
  const mq = window.matchMedia ? window.matchMedia("(prefers-reduced-motion: reduce)") : { matches: false };
  const reduce = mq.matches;
  const NS = "http://www.w3.org/2000/svg";
  const PLAY = "M2 1l9 5-9 5z", PAUSE = "M2 1h3v10H2zM7 1h3v10H7z";

  /* ---- Live answers ---- */
  const grid = document.getElementById("answer-grid");
  const cells = clocks.map((c) => {
    const wrap = document.createElement("div");
    wrap.className = "answer " + c.id;
    const dt = document.createElement("dt");
    dt.textContent = c.label;
    const dd = document.createElement("dd");
    const v = document.createElement("span"); v.className = "v";
    const n = document.createElement("span"); n.className = "n";
    const o = document.createElement("span"); o.className = "o"; o.textContent = c.origin;
    dd.append(v, n, o); wrap.append(dt, dd); grid.append(wrap);
    return { c, v, n };
  });
  function paint() {
    const d = new Date();
    for (const cell of cells) {
      try {
        const r = cell.c.fn(d);
        if (cell.v.textContent !== r.value) cell.v.textContent = r.value;
        if (cell.n.textContent !== r.note) cell.n.textContent = r.note;
      } catch (e) { cell.v.textContent = "—"; }
    }
  }
  paint();
  setInterval(paint, reduce ? 1000 : 250);

  /* ---- Dial: 60 ticks and a sweeping second hand ---- */
  const ticks = document.getElementById("dial-ticks");
  for (let i = 0; i < 60; i++) {
    const a = (i / 60) * Math.PI * 2, major = i % 5 === 0, r1 = 188, r2 = major ? 174 : 181;
    const l = document.createElementNS(NS, "line");
    l.setAttribute("x1", (Math.sin(a) * r1).toFixed(2)); l.setAttribute("y1", (-Math.cos(a) * r1).toFixed(2));
    l.setAttribute("x2", (Math.sin(a) * r2).toFixed(2)); l.setAttribute("y2", (-Math.cos(a) * r2).toFixed(2));
    l.setAttribute("class", "tick " + (major ? "major" : "minor"));
    ticks.append(l);
  }
  const hand = document.getElementById("hand-sec");
  function sweep() {
    const d = new Date();
    const s = d.getSeconds() + (reduce ? 0 : d.getMilliseconds() / 1000);
    hand.setAttribute("transform", "rotate(" + (s * 6).toFixed(2) + ")");
    if (!reduce) requestAnimationFrame(sweep);
  }
  sweep();
  if (reduce) setInterval(sweep, 1000);

  /* ---- The stretchy hour ---- */
  const doy = document.getElementById("doy");
  if (doy) {
    const wrap = document.getElementById("doy-range");
    const out = document.getElementById("doy-out");
    const seg = document.getElementById("lat");
    const segBtns = [...seg.querySelectorAll("button")];
    const segThumb = seg.querySelector(".thumb");
    const latOut = document.getElementById("lat-out");
    const bar = document.querySelector(".hour-bar");
    const hbDay = document.getElementById("hb-day"), hbNight = document.getElementById("hb-night");
    const rDay = document.getElementById("r-day"), rNight = document.getElementById("r-night");
    const playBtn = document.getElementById("doy-play");
    const playIco = document.querySelector("#doy-play-ico path");
    let lat = 51.5, raf = 0, playing = false, last = 0, pos = +doy.value;
    const fmtMin = (m) => { const h = Math.floor(m / 60), mm = Math.round(m % 60); return h ? `${h} h ${String(mm).padStart(2, "0")} min` : `${mm} min`; };

    function render() {
      raf = 0;
      const n = +doy.value;
      wrap.style.setProperty("--p", ((n - 1) / 364 * 100).toFixed(2) + "%");
      out.textContent = new Date(2026, 0, n).toLocaleDateString("en-GB", { day: "numeric", month: "long" });
      const r = unequalHour(n, lat);
      rDay.textContent = fmtMin(r.dayHour);
      rNight.textContent = fmtMin(r.nightHour);
      hbDay.style.flexBasis = (r.dayHours / 24 * 100).toFixed(2) + "%";
      hbNight.style.flexBasis = ((24 - r.dayHours) / 24 * 100).toFixed(2) + "%";
    }
    const schedule = () => { if (!raf) raf = requestAnimationFrame(render); };
    doy.addEventListener("input", () => { bar.classList.add("live"); if (playing) stop(); pos = +doy.value; schedule(); });
    doy.addEventListener("change", () => bar.classList.remove("live"));

    function placeThumb() {
      const i = segBtns.findIndex((b) => b.getAttribute("aria-pressed") === "true");
      segThumb.style.transform = `translateX(${i * 100}%)`;
    }
    segBtns.forEach((b) => b.addEventListener("click", () => {
      segBtns.forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
      lat = +b.dataset.lat;
      latOut.textContent = lat.toFixed(1) + "° N";
      placeThumb(); bar.classList.remove("live"); schedule();
    }));
    seg.addEventListener("keydown", (e) => {
      if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
      const i = segBtns.indexOf(document.activeElement); if (i < 0) return;
      const j = (i + (e.key === "ArrowRight" ? 1 : -1) + segBtns.length) % segBtns.length;
      segBtns[j].focus(); segBtns[j].click(); e.preventDefault();
    });

    // Play the year: 365 days in about nine seconds, looping.
    function frame(t) {
      if (!playing) return;
      const dt = last ? Math.min(64, t - last) : 16; last = t;
      pos += dt * 0.04; if (pos > 365) pos -= 364;
      doy.value = Math.round(pos);
      render();
      requestAnimationFrame(frame);
    }
    function start() { playing = true; last = 0; bar.classList.add("live"); playBtn.setAttribute("aria-pressed", "true"); playBtn.lastElementChild.textContent = "Pause"; playIco.setAttribute("d", PAUSE); requestAnimationFrame(frame); }
    function stop() { playing = false; bar.classList.remove("live"); playBtn.setAttribute("aria-pressed", "false"); playBtn.lastElementChild.textContent = "Play the year"; playIco.setAttribute("d", PLAY); }
    playBtn.addEventListener("click", () => (playing ? stop() : start()));
    placeThumb(); render();
  }

  /* ---- Heptagram of the planetary week ---- */
  const hept = document.getElementById("heptagram");
  if (hept) {
    const P = [
      ["Saturn", "♄︎", "Saturday"], ["Jupiter", "♃︎", "Thursday"], ["Mars", "♂︎", "Tuesday"],
      ["Sun", "☉︎", "Sunday"], ["Venus", "♀︎", "Friday"], ["Mercury", "☿︎", "Wednesday"], ["Moon", "☽︎", "Monday"],
    ];
    const R = 118;
    const pt = (i, r = R) => { const a = (i / 7) * Math.PI * 2; return [Math.sin(a) * r, -Math.cos(a) * r]; };
    const el = (tag, attrs, parent = hept) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); parent.append(e); return e; };
    el("circle", { r: R, class: "circ" });
    const order = [0, 3, 6, 2, 5, 1, 4]; // Saturday → Friday
    el("polyline", { points: order.concat(order[0]).map((i) => pt(i).map((v) => v.toFixed(2)).join(",")).join(" "), class: "star" });
    const trace = el("line", { class: "trace", x1: 0, y1: 0, x2: 0, y2: 0 });
    const nodes = P.map((p, i) => {
      const [x, y] = pt(i);
      const g = el("g", { class: "planet", tabindex: "0", role: "button", "aria-label": `${p[0]}, ${p[2]}` });
      el("circle", { cx: x, cy: y, r: 24, class: "hit" }, g);
      const inner = el("g", { class: "g" }, g);
      el("circle", { cx: x, cy: y, r: 13, class: "node" }, inner);
      const s = el("text", { x: x, y: y + 5, "text-anchor": "middle", class: "sym" }, inner); s.textContent = p[1];
      const [lx, ly] = pt(i, R + 40);
      const t = el("text", { x: lx, y: ly - 2, "text-anchor": "middle" }); t.textContent = p[0];
      const dt = el("text", { x: lx, y: ly + 11, "text-anchor": "middle", class: "day" }); dt.textContent = p[2].toUpperCase();
      return g;
    });
    const label = document.getElementById("hept-day");
    const btn = document.getElementById("hept-play"), ico = document.querySelector("#hept-play-ico path");
    let k = 0, timer = 0, auto = !reduce;
    function show(toIdx, fromIdx) {
      nodes.forEach((n) => n.classList.remove("on"));
      nodes[toIdx].classList.add("on");
      const [x1, y1] = pt(fromIdx), [x2, y2] = pt(toIdx);
      const len = Math.hypot(x2 - x1, y2 - y1);
      trace.style.transition = "none";
      trace.setAttribute("x1", x1); trace.setAttribute("y1", y1); trace.setAttribute("x2", x2); trace.setAttribute("y2", y2);
      trace.style.strokeDasharray = len; trace.style.strokeDashoffset = reduce ? 0 : len;
      trace.getBoundingClientRect();
      trace.style.transition = ""; trace.style.strokeDashoffset = 0;
      label.textContent = P[toIdx][0] + " · " + P[toIdx][2];
    }
    function step() { const from = order[k % 7]; k = (k + 1) % 7; show(order[k], from); }
    function setAuto(on) {
      auto = on; clearInterval(timer);
      if (on) timer = setInterval(step, 1700);
      btn.setAttribute("aria-pressed", String(on));
      btn.lastElementChild.textContent = on ? "Pause" : "Play";
      ico.setAttribute("d", on ? PAUSE : PLAY);
    }
    nodes.forEach((g, i) => {
      const pick = () => { const from = order[k]; k = order.indexOf(i); show(i, from); setAuto(false); };
      g.addEventListener("click", pick);
      g.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); pick(); } });
    });
    btn.addEventListener("click", () => setAuto(!auto));
    const today = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"][new Date().getDay()];
    k = order.findIndex((i) => P[i][0] === today);
    show(order[k], order[(k + 6) % 7]);
    setAuto(auto);
  }

  /* ---- Plates: load well ahead of the reader, then quietly preload the rest ---- */
  const lazy = [...document.querySelectorAll("img[data-src]")];
  function loadImg(img) {
    if (!img.dataset.src) return Promise.resolve();
    return new Promise((res) => {
      const ph = img.parentElement;
      img.classList.add("loading");
      img.addEventListener("load", () => {
        requestAnimationFrame(() => img.classList.remove("loading"));
        setTimeout(() => ph.classList.add("done"), 450);
        res();
      }, { once: true });
      img.addEventListener("error", () => { img.classList.remove("loading"); res(); }, { once: true });
      img.src = img.dataset.src;
      img.removeAttribute("data-src");
    });
  }
  if ("IntersectionObserver" in window) {
    const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { io.unobserve(e.target); loadImg(e.target); } }),
      { rootMargin: "2200px 0px 2200px 0px" });
    lazy.forEach((img) => io.observe(img));
  } else lazy.forEach(loadImg);
  // After the page settles, fetch the remaining plates one at a time, in reading order.
  const idle = window.requestIdleCallback || ((f) => setTimeout(f, 400));
  addEventListener("load", () => idle(async () => { for (const img of lazy) await loadImg(img); }), { once: true });
  document.querySelectorAll(".plate .ph > img:not([data-src])").forEach((img) => {
    if (img.complete) img.parentElement.classList.add("done");
    else img.addEventListener("load", () => img.parentElement.classList.add("done"), { once: true });
  });

  /* ---- Lightbox ---- */
  const lb = document.getElementById("lightbox"), lbImg = document.getElementById("lb-img"), lbCap = document.getElementById("lb-cap");
  let lastFocus = null;
  function openLb(fig) {
    const img = fig.querySelector("img");
    lbImg.src = img.dataset.src || img.src; lbImg.alt = img.alt;
    const cap = fig.querySelector("figcaption > span:last-child");
    lbCap.innerHTML = cap ? cap.innerHTML : "";
    lastFocus = document.activeElement;
    lb.classList.add("on"); lb.setAttribute("tabindex", "-1"); lb.focus({ preventScroll: true });
  }
  function closeLb() { lb.classList.remove("on"); if (lastFocus) lastFocus.focus({ preventScroll: true }); }
  document.querySelectorAll(".plate").forEach((fig) => {
    const frame = fig.querySelector(".frame");
    frame.setAttribute("tabindex", "0"); frame.setAttribute("role", "button"); frame.setAttribute("aria-label", "Enlarge plate");
    frame.addEventListener("click", () => openLb(fig));
    frame.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); openLb(fig); } });
  });
  lb.addEventListener("click", (e) => { if (!e.target.closest("a")) closeLb(); });

  /* ---- Quick bar: current chapter, prev/next, contents drawer, progress as canonical hours ---- */
  const chapters = JSON.parse(document.getElementById("chapters-data").textContent);
  const secs = chapters.map((c) => document.getElementById(c.id));
  const bar = document.getElementById("qbar"), list = document.getElementById("qb-list");
  const curBtn = document.getElementById("qb-cur"), nEl = document.getElementById("qb-n"), tEl = document.getElementById("qb-t");
  const prev = document.getElementById("qb-prev"), next = document.getElementById("qb-next");
  const hourEl = document.getElementById("qb-hour"), fill = document.getElementById("qb-fill"), scrim = document.getElementById("qb-scrim");
  const HOURS = ["Vigils", "Lauds", "Prime", "Terce", "Sext", "None", "Vespers", "Compline"];
  const links = chapters.map((c) => {
    const li = document.createElement("li");
    const a = document.createElement("a"); a.href = "#" + c.id;
    a.innerHTML = `<span class="n">${c.num}</span><span class="t">${c.title}</span>`;
    a.addEventListener("click", () => setOpen(false));
    li.append(a); list.append(li); return a;
  });
  let cur = -1, open = false;
  function setOpen(v) {
    open = v; bar.classList.toggle("open", v); scrim.classList.toggle("on", v);
    curBtn.setAttribute("aria-expanded", String(v));
    if (v && links[cur]) links[cur].focus({ preventScroll: true });
  }
  curBtn.addEventListener("click", () => setOpen(!open));
  scrim.addEventListener("click", () => setOpen(false));
  addEventListener("keydown", (e) => {
    if (e.key === "Escape") { if (lb.classList.contains("on")) closeLb(); else if (open) { setOpen(false); curBtn.focus(); } }
  });
  const go = (i) => { if (secs[i]) secs[i].scrollIntoView({ behavior: reduce ? "auto" : "smooth" }); };
  prev.addEventListener("click", () => go(Math.max(0, cur - 1)));
  next.addEventListener("click", () => go(Math.min(secs.length - 1, cur < 0 ? 0 : cur + 1)));

  const hero = document.getElementById("contents");
  let ticking = false;
  function onScroll() {
    ticking = false;
    const y = scrollY, h = document.documentElement.scrollHeight - innerHeight;
    const p = h > 0 ? Math.min(1, Math.max(0, y / h)) : 0;
    fill.style.transform = `scaleX(${p.toFixed(4)})`;
    hourEl.textContent = HOURS[Math.min(7, Math.floor(p * 8))];
    bar.classList.toggle("show", y > hero.offsetTop + hero.offsetHeight - 80 || open);
    let i = -1; const line = innerHeight * 0.35;
    for (let j = 0; j < secs.length; j++) if (secs[j].getBoundingClientRect().top <= line) i = j;
    if (i !== cur) {
      cur = i; const c = chapters[Math.max(0, i)];
      nEl.textContent = c.num; tEl.textContent = c.title;
      links.forEach((a, j) => a.setAttribute("aria-current", String(j === i)));
      prev.disabled = i <= 0; next.disabled = i >= secs.length - 1;
    }
  }
  addEventListener("scroll", () => { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
  addEventListener("resize", onScroll, { passive: true });
  onScroll();

  /* ---- The loop: the last question returns to the first ---- */
  const again = document.getElementById("begin-again");
  if (again) again.addEventListener("click", (e) => { e.preventDefault(); scrollTo({ top: 0, behavior: reduce ? "auto" : "smooth" }); });
})();
