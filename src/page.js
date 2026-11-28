(function () {
  const mq = window.matchMedia ? window.matchMedia("(prefers-reduced-motion: reduce)") : { matches: false };
  const reduce = mq.matches;
  const NS = "http://www.w3.org/2000/svg";
  const PLAY = "M2 1l9 5-9 5z", PAUSE = "M2 1h3v10H2zM7 1h3v10H7z";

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

  /* ---- The stretchy hour and the real noon ---- */
  const doy = document.getElementById("doy");
  if (doy) {
    const $ = (id) => document.getElementById(id);
    const wrap = $("doy-range"), out = $("doy-out");
    const PLACES = [
      { name: "Thebes", lat: 25.7, lon: 32.6, tz: "Africa/Cairo" },
      { name: "Babylon", lat: 32.5, lon: 44.4, tz: "Asia/Baghdad" },
      { name: "Rome", lat: 41.9, lon: 12.5, tz: "Europe/Rome" },
      { name: "London", lat: 51.5, lon: -0.13, tz: "Europe/London" },
      { name: "Uppsala", lat: 59.9, lon: 17.6, tz: "Europe/Stockholm" },
      { name: "Madrid", lat: 40.4, lon: -3.7, tz: "Europe/Madrid" },
      { name: "Ürümqi", lat: 43.8, lon: 87.6, tz: "Asia/Shanghai" },
    ];
    const myTz = (Intl.DateTimeFormat().resolvedOptions().timeZone) || null;
    const chips = [...document.querySelectorAll("#places button")];
    const geoBtn = $("geo-btn"), geoMsg = $("geo-msg");
    const track = $("ls-track"), pin = $("ls-pin"), zoneBand = $("ls-zone"), lonOut = $("lon-out");
    const dsDay = $("ds-day"), dsNoon = $("ds-noon"), dsSun = $("ds-sun"), dsNow = $("ds-now");
    const playBtn = $("doy-play"), playIco = document.querySelector("#doy-play-ico path");
    let place = { ...PLACES[3] }, raf = 0, playing = false, last = 0, pos = +doy.value;

    // longitude strip: meridians every 15° (one hour of sun), Greenwich bolder
    const svg = $("ls-svg");
    for (let l = -180; l <= 180; l += 15) {
      const x = l + 180, ln = document.createElementNS("http://www.w3.org/2000/svg", "line");
      ln.setAttribute("x1", x); ln.setAttribute("x2", x); ln.setAttribute("y1", l === 0 ? 0 : 10); ln.setAttribute("y2", l === 0 ? 44 : 34);
      ln.setAttribute("class", l === 0 ? "gw" : "mer"); svg.append(ln);
    }

    const dayOfYear = (d) => Math.floor((Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) - Date.UTC(d.getFullYear(), 0, 0)) / 864e5);
    const dateFor = (n) => new Date(new Date().getFullYear(), 0, n, 12);
    function zoneOffsetHours(tz, date) {
      if (!tz) return -date.getTimezoneOffset() / 60;
      try {
        const p = new Intl.DateTimeFormat("en-US", { timeZone: tz, timeZoneName: "shortOffset" }).formatToParts(date).find((x) => x.type === "timeZoneName");
        const m = p && p.value.match(/GMT([+-]\d{1,2})(?::(\d{2}))?/);
        if (!p || p.value === "GMT") return 0;
        if (m) return +m[1] + (m[2] ? Math.sign(+m[1] || 1) * +m[2] / 60 : 0);
      } catch (e) {}
      return -date.getTimezoneOffset() / 60;
    }
    const eot = (n) => { const B = 2 * Math.PI * (n - 81) / 364; return 9.87 * Math.sin(2 * B) - 7.53 * Math.cos(B) - 1.5 * Math.sin(B); }; // minutes, sun fast(+)
    const hm = (h) => { h = ((h % 24) + 24) % 24; let H = Math.floor(h), M = Math.round((h - H) * 60); if (M === 60) { H = (H + 1) % 24; M = 0; } return `${String(H).padStart(2, "0")}:${String(M).padStart(2, "0")}`; };
    const dur = (min) => { min = Math.round(Math.abs(min)); const h = Math.floor(min / 60), m = min % 60; return h ? `${h} h ${String(m).padStart(2, "0")} min` : `${m} min`; };
    const fmtMin = (m) => { const h = Math.floor(m / 60), mm = Math.round(m % 60); return h ? `${h} h ${String(mm).padStart(2, "0")} min` : `${mm} min`; };
    const lonTxt = (l) => `${Math.abs(l).toFixed(1)}° ${l < 0 ? "W" : "E"}`;

    function render() {
      raf = 0;
      const n = +doy.value, date = dateFor(n);
      wrap.style.setProperty("--p", ((n - 1) / 364 * 100).toFixed(2) + "%");
      out.textContent = date.toLocaleDateString("en-GB", { day: "numeric", month: "long" }) + (n === dayOfYear(new Date()) ? " · today" : "");
      const r = unequalHour(n, place.lat);
      $("r-day").textContent = fmtMin(r.dayHour);
      $("r-night").textContent = fmtMin(r.nightHour);
      const zone = zoneOffsetHours(place.tz, date);
      // clock time of the sun's noon: 12h − (sun's offset from UTC − zone offset) − equation of time
      const solarNoon = 12 - (place.lon / 15 - zone) - eot(n) / 60;
      const diffMin = (place.lon / 15 - zone) * 60 + eot(n); // + : sun ahead of the clock
      $("r-noon").textContent = hm(solarNoon);
      $("r-diff").textContent = Math.abs(diffMin) < 1 ? "in step" : `clock ${diffMin < 0 ? "ahead" : "behind"} ${dur(diffMin)}`;
      const isToday = n === dayOfYear(new Date());
      if (isToday) {
        const now = new Date();
        const utcH = now.getUTCHours() + now.getUTCMinutes() / 60 + now.getUTCSeconds() / 3600;
        $("r-sunnow").textContent = hm(utcH + place.lon / 15 + eot(n) / 60);
        $("r-sunnow-l").textContent = "Sun’s time now";
        const clockNow = utcH + zone;
        dsNow.style.opacity = "1"; dsNow.style.left = (((clockNow % 24) + 24) % 24 / 24 * 100) + "%";
      } else { $("r-sunnow").textContent = "—"; $("r-sunnow-l").textContent = "Sun’s time now (today only)"; dsNow.style.opacity = "0"; }
      const rise = solarNoon - r.dayHours / 2;
      dsDay.style.left = (rise / 24 * 100) + "%"; dsDay.style.width = (r.dayHours / 24 * 100) + "%";
      dsSun.style.left = (((solarNoon % 24) + 24) % 24 / 24 * 100) + "%";
      dsNoon.style.left = "50%";
      // longitude strip
      const x = (place.lon + 180) / 360 * 100;
      pin.style.left = x + "%"; track.setAttribute("aria-valuenow", place.lon.toFixed(1)); track.setAttribute("aria-valuetext", lonTxt(place.lon));
      zoneBand.style.left = ((zone * 15 - 7.5 + 180) / 360 * 100) + "%";
      lonOut.textContent = lonTxt(place.lon);
      $("lat-out").textContent = `${Math.abs(place.lat).toFixed(1)}° ${place.lat < 0 ? "S" : "N"} · ${lonTxt(place.lon)}`;
      const zoneMer = zone * 15, off = place.lon - zoneMer;
      $("inst-say").textContent = `${place.name}: the clock keeps the time of the ${Math.abs(zoneMer)}° ${zoneMer < 0 ? "W" : zoneMer > 0 ? "E" : ""} meridian${zone ? ` (UTC${zone > 0 ? "+" : "−"}${Math.abs(zone)})` : " (UTC)"}, ${Math.abs(off).toFixed(1)}° ${off < 0 ? "east" : "west"} of here. At four minutes a degree that is ${dur(off * 4)}${Math.abs(eot(n)) >= 1 ? `, and on this day the sun itself runs ${dur(eot(n))} ${eot(n) > 0 ? "fast" : "slow"}` : ""}. The sun stands highest at ${hm(solarNoon)} on the clock.`;
    }
    const schedule = () => { if (!raf) raf = requestAnimationFrame(render); };
    doy.addEventListener("input", () => { if (playing) stop(); pos = +doy.value; schedule(); });
    $("doy-today").addEventListener("click", () => { if (playing) stop(); doy.value = pos = dayOfYear(new Date()); render(); });

    function choose(p, btn) {
      place = p; chips.forEach((c) => c.setAttribute("aria-pressed", String(c === btn))); schedule();
    }
    chips.forEach((b) => { if (b !== geoBtn) b.addEventListener("click", () => { geoMsg.textContent = ""; choose({ ...PLACES[+b.dataset.i] }, b); }); });

    // My location: ask the browser; where that isn't allowed (inside the artifact viewer), fall back to the strip.
    geoBtn.addEventListener("click", () => {
      const fallback = (why) => {
        geoMsg.textContent = why + " Drag the marker on the longitude strip to where you are; your own clock’s zone is used.";
        choose({ name: "Your place", lat: place.lat, lon: place.lon, tz: myTz }, geoBtn);
        track.focus({ preventScroll: true });
      };
      if (!navigator.geolocation) return fallback("Location isn’t available in this browser.");
      geoMsg.textContent = "Asking for your location…";
      let done = false;
      const t = setTimeout(() => { if (!done) { done = true; fallback("Location didn’t arrive."); } }, 8000);
      try {
        navigator.geolocation.getCurrentPosition((p) => {
          if (done) return; done = true; clearTimeout(t);
          geoMsg.textContent = "Using your location, rounded to a tenth of a degree.";
          choose({ name: "Where you are", lat: Math.round(p.coords.latitude * 10) / 10, lon: Math.round(p.coords.longitude * 10) / 10, tz: myTz }, geoBtn);
        }, () => { if (done) return; done = true; clearTimeout(t); fallback("Location isn’t allowed here."); }, { timeout: 7000, maximumAge: 3600000 });
      } catch (e) { done = true; clearTimeout(t); fallback("Location isn’t allowed here."); }
    });

    // dragging along the longitude strip
    function setLonFromX(clientX) {
      const r = track.getBoundingClientRect();
      const lon = Math.max(-180, Math.min(180, ((clientX - r.left) / r.width) * 360 - 180));
      if (place.name !== "Your place" && place.name !== "Where you are") choose({ name: "This longitude", lat: place.lat, lon, tz: place.tz }, null);
      place.lon = Math.round(lon * 10) / 10; schedule();
    }
    let dragging = false;
    track.addEventListener("pointerdown", (e) => { dragging = true; track.setPointerCapture(e.pointerId); track.classList.add("drag"); setLonFromX(e.clientX); });
    track.addEventListener("pointermove", (e) => { if (dragging) setLonFromX(e.clientX); });
    const end = () => { dragging = false; track.classList.remove("drag"); };
    track.addEventListener("pointerup", end); track.addEventListener("pointercancel", end);
    track.addEventListener("keydown", (e) => {
      const step = e.shiftKey ? 15 : 1;
      if (e.key === "ArrowRight" || e.key === "ArrowUp") place.lon = Math.min(180, place.lon + step);
      else if (e.key === "ArrowLeft" || e.key === "ArrowDown") place.lon = Math.max(-180, place.lon - step);
      else return;
      e.preventDefault(); schedule();
    });

    // Play the year: 365 days in about nine seconds, looping.
    function frame(t) {
      if (!playing) return;
      const dt = last ? Math.min(64, t - last) : 16; last = t;
      pos += dt * 0.04; if (pos > 365) pos -= 364;
      doy.value = Math.round(pos); render();
      requestAnimationFrame(frame);
    }
    function start() { playing = true; last = 0; playBtn.setAttribute("aria-pressed", "true"); playBtn.lastElementChild.textContent = "Pause"; playIco.setAttribute("d", PAUSE); requestAnimationFrame(frame); }
    function stop() { playing = false; playBtn.setAttribute("aria-pressed", "false"); playBtn.lastElementChild.textContent = "Play the year"; playIco.setAttribute("d", PLAY); }
    playBtn.addEventListener("click", () => (playing ? stop() : start()));
    doy.value = pos = dayOfYear(new Date());
    render();
    setInterval(() => { if (!playing && +doy.value === dayOfYear(new Date())) render(); }, 15000);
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
