(function () {
  const reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const NS = "http://www.w3.org/2000/svg";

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

  /* ---- Dial: 60 ticks, 12 majors, a sweeping second hand ---- */
  const ticks = document.getElementById("dial-ticks");
  for (let i = 0; i < 60; i++) {
    const a = (i / 60) * Math.PI * 2;
    const major = i % 5 === 0;
    const r1 = 188, r2 = major ? 174 : 181;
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
  const doy = document.getElementById("doy"), lat = document.getElementById("lat");
  if (doy && lat) {
    const out = document.getElementById("doy-out");
    const latOut = document.getElementById("lat-out");
    const fmtMin = (m) => { const h = Math.floor(m / 60), mm = Math.round(m % 60); return h ? `${h} h ${mm} min` : `${mm} min`; };
    function upd() {
      const n = +doy.value;
      const date = new Date(2026, 0, n);
      out.textContent = date.toLocaleDateString("en-GB", { day: "numeric", month: "long" });
      latOut.textContent = lat.options[lat.selectedIndex].text.replace(" · ", " (") + ")";
      const r = unequalHour(n, +lat.value);
      document.getElementById("r-day").textContent = fmtMin(r.dayHour);
      document.getElementById("r-night").textContent = fmtMin(r.nightHour);
      document.getElementById("hb-day").style.flexBasis = (r.dayHours / 24 * 100) + "%";
      document.getElementById("hb-night").style.flexBasis = ((24 - r.dayHours) / 24 * 100) + "%";
    }
    doy.addEventListener("input", upd); lat.addEventListener("change", upd); upd();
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
    const order = [0, 3, 6, 2, 5, 1, 4]; // Saturday, Sunday, Monday, Tuesday, Wednesday, Thursday, Friday
    const d = order.concat(order[0]).map((i) => pt(i).map((v) => v.toFixed(2)).join(",")).join(" ");
    el("polyline", { points: d, class: "star" });
    const trace = el("line", { class: "trace", x1: 0, y1: 0, x2: 0, y2: 0 });
    const nodes = P.map((p, i) => {
      const [x, y] = pt(i);
      const node = el("circle", { cx: x, cy: y, r: 13, class: "node" });
      const [lx, ly] = pt(i, R + 40);
      const t = el("text", { x: lx, y: ly - 2, "text-anchor": "middle" }); t.textContent = p[0];
      const dt = el("text", { x: lx, y: ly + 11, "text-anchor": "middle", class: "day" }); dt.textContent = p[2].toUpperCase();
      const s = el("text", { x: x, y: y + 5, "text-anchor": "middle", class: "sym" }); s.textContent = p[1];
      return { node, s };
    });
    const label = document.getElementById("hept-day");
    let k = 0;
    function step() {
      const from = order[k % 7], to = order[(k + 1) % 7];
      nodes.forEach((n) => n.node.classList.remove("on"));
      nodes[to].node.classList.add("on");
      const [x1, y1] = pt(from), [x2, y2] = pt(to);
      trace.setAttribute("x1", x1); trace.setAttribute("y1", y1); trace.setAttribute("x2", x2); trace.setAttribute("y2", y2);
      label.textContent = P[to][0] + " · " + P[to][2];
      k++;
    }
    // Start showing today's day.
    const today = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"][new Date().getDay()];
    k = (order.findIndex((i) => P[i][0] === today) + 6) % 7;
    step();
    if (!reduce) setInterval(step, 1700);
  }

  /* ---- Hour rail: reading position as canonical hours ---- */
  const rail = document.getElementById("rail-list");
  if (rail) {
    const items = [...rail.querySelectorAll("li")];
    const bead = document.getElementById("rail-bead");
    let ticking = false;
    function onScroll() {
      ticking = false;
      const h = document.documentElement.scrollHeight - innerHeight;
      const p = h > 0 ? Math.min(1, Math.max(0, scrollY / h)) : 0;
      let cur = 0; items.forEach((li, i) => { if (p >= +li.dataset.at) cur = i; });
      items.forEach((li, i) => li.classList.toggle("on", i === cur));
      const first = items[0], last = items[items.length - 1];
      const top = first.offsetTop + p * (last.offsetTop - first.offsetTop) + first.offsetHeight / 2 - 3;
      bead.style.top = top + "px";
    }
    addEventListener("scroll", () => { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
    onScroll();
  }

  /* ---- Plates lift gently into place (they are visible at rest) ---- */
  if (!reduce && "IntersectionObserver" in window) {
    const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } }), { rootMargin: "0px 0px -8% 0px" });
    document.querySelectorAll(".plate").forEach((p) => {
      const r = p.getBoundingClientRect();
      if (r.top > innerHeight) { p.classList.add("lift"); io.observe(p); }
    });
  }

  /* ---- The loop: the last question returns to the first ---- */
  const again = document.getElementById("begin-again");
  if (again) again.addEventListener("click", (e) => { e.preventDefault(); scrollTo({ top: 0, behavior: reduce ? "auto" : "smooth" }); });
})();
