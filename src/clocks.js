// One instant, many answers. Each function takes a Date and returns
// { value, note } describing how some human system would name that moment.
// Everything is computed locally from the viewer's clock; nothing is fetched.

const pad = (n, w = 2) => String(n).padStart(w, "0");
const DAY = 86400000;

function fracOfLocalDay(d) {
  const m = new Date(d); m.setHours(0, 0, 0, 0);
  return (d - m) / DAY;
}
function julianDay(d) { return d.getTime() / DAY + 2440587.5; }

function intlDate(d, cal, opts) {
  try {
    return new Intl.DateTimeFormat("en-u-ca-" + cal, opts || { year: "numeric", month: "long", day: "numeric" }).format(d);
  } catch (e) { return null; }
}

const BRANCHES = [
  ["Zǐ", "Rat"], ["Chǒu", "Ox"], ["Yín", "Tiger"], ["Mǎo", "Rabbit"], ["Chén", "Dragon"], ["Sì", "Snake"],
  ["Wǔ", "Horse"], ["Wèi", "Goat"], ["Shēn", "Monkey"], ["Yǒu", "Rooster"], ["Xū", "Dog"], ["Hài", "Pig"],
];
const TZOLKIN = ["Imix", "Ik'", "Ak'bal", "K'an", "Chikchan", "Kimi", "Manik'", "Lamat", "Muluk", "Ok",
  "Chuwen", "Eb'", "B'en", "Ix", "Men", "K'ib'", "Kab'an", "Etz'nab'", "Kawak", "Ajaw"];
const HAAB = ["Pop", "Wo'", "Sip", "Sotz'", "Sek", "Xul", "Yaxk'in", "Mol", "Ch'en", "Yax", "Sak'", "Keh",
  "Mak", "K'ank'in", "Muwan", "Pax", "K'ayab", "Kumk'u", "Wayeb'"];
const PLANET_DAY = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"];
const CHALDEAN = ["Saturn", "Jupiter", "Mars", "Sun", "Venus", "Mercury", "Moon"];

export const clocks = [
  {
    id: "civil", label: "Your device", origin: "Civil time, set by treaty and satellite",
    fn: (d) => ({
      value: `${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`,
      note: Intl.DateTimeFormat().resolvedOptions().timeZone || "local zone",
    }),
  },
  {
    id: "unix", label: "Unix", origin: "Seconds since 1 January 1970, midnight UTC",
    fn: (d) => ({ value: Math.floor(d.getTime() / 1000).toLocaleString("en-US"), note: "the machines’ count" }),
  },
  {
    id: "babylon", label: "Babylon", origin: "12 bēru of 30 UŠ, counted from sunset",
    fn: (d) => {
      // Day taken to begin at 18:00 local, a stand-in for sunset.
      let f = fracOfLocalDay(d) - 0.75; if (f < 0) f += 1;
      const us = f * 360;
      const beru = Math.floor(us / 30);
      return { value: `bēru ${beru + 1} · UŠ ${Math.floor(us % 30) + 1}`, note: "one UŠ ≈ 4 minutes, also one degree of sky" };
    },
  },
  {
    id: "china", label: "Imperial China", origin: "12 shí of the earthly branches; 96 kè",
    fn: (d) => {
      const h = d.getHours() + d.getMinutes() / 60;
      const i = Math.floor(((h + 1) % 24) / 2);
      const ke = Math.floor(fracOfLocalDay(d) * 96) + 1;
      return { value: `${BRANCHES[i][0]} shí`, note: `hour of the ${BRANCHES[i][1]} · kè ${ke} of 96` };
    },
  },
  {
    id: "monastery", label: "A Benedictine house", origin: "Canonical hours, rung by a bell",
    fn: (d) => {
      const h = d.getHours();
      const hours = [[0, "Vigils"], [3, "Lauds"], [6, "Prime"], [9, "Terce"], [12, "Sext"], [15, "None"], [18, "Vespers"], [21, "Compline"]];
      let name = "Vigils"; for (const [s, n] of hours) if (h >= s) name = n;
      return { value: name, note: "approximate: the real hours moved with the light" };
    },
  },
  {
    id: "swahili", label: "Swahili & Ethiopian", origin: "Hours counted from dawn",
    fn: (d) => {
      const h = (d.getHours() + 18) % 12 || 12;
      const part = d.getHours() >= 6 && d.getHours() < 18 ? "of the day" : "of the night";
      return { value: `saa ${h}:${pad(d.getMinutes())}`, note: `hour ${h} ${part}` };
    },
  },
  {
    id: "decimal", label: "French Republic", origin: "10 hours of 100 minutes of 100 seconds, 1793",
    fn: (d) => {
      const f = fracOfLocalDay(d) * 100000;
      const h = Math.floor(f / 10000), m = Math.floor((f % 10000) / 100), s = Math.floor(f % 100);
      return { value: `${h}h ${pad(m)}m ${pad(s)}s`, note: "decreed 1793, suspended 1795" };
    },
  },
  {
    id: "beat", label: "Internet Time", origin: "1,000 .beats a day from Biel, Switzerland, 1998",
    fn: (d) => {
      const s = (d.getUTCHours() * 3600 + d.getUTCMinutes() * 60 + d.getUTCSeconds() + 3600) % 86400;
      return { value: "@" + (s / 86.4).toFixed(2).padStart(6, "0"), note: "the same for everyone on Earth" };
    },
  },
  {
    id: "planet", label: "Planetary hour", origin: "Day ruled by one planet, hour by another",
    fn: (d) => {
      const dayRuler = PLANET_DAY[d.getDay()];
      // Equal hours from 06:00 as a simple stand-in for sunrise.
      let h = d.getHours() - 6; if (h < 0) h += 24;
      const start = CHALDEAN.indexOf(dayRuler);
      const hourRuler = CHALDEAN[(start + h) % 7];
      return { value: `hour of ${hourRuler}`, note: `in the day of ${dayRuler}` };
    },
  },
  {
    id: "maya", label: "Maya Long Count", origin: "Days since 11 August 3114 BCE",
    fn: (d) => {
      const jdn = Math.floor(julianDay(d) + 0.5);
      // Use local calendar date, not UTC, so the day turns at local midnight.
      const local = new Date(d.getFullYear(), d.getMonth(), d.getDate(), 12);
      const n = Math.floor(julianDay(local) + 0.5) - 584283;
      const b = Math.floor(n / 144000), k = Math.floor(n % 144000 / 7200), t = Math.floor(n % 7200 / 360),
        w = Math.floor(n % 360 / 20), ki = n % 20;
      const tz = `${((n + 3) % 13) + 1} ${TZOLKIN[(n + 19) % 20]}`;
      const hd = (n + 348) % 365;
      const haab = `${hd % 20} ${HAAB[Math.floor(hd / 20)]}`;
      void jdn;
      return { value: `${b}.${k}.${t}.${w}.${ki}`, note: `${tz} · ${haab}` };
    },
  },
  {
    id: "hebrew", label: "Hebrew", origin: "Years from Creation, months from the moon",
    fn: (d) => ({ value: intlDate(d, "hebrew") || "—", note: "the day began at the last sunset" }),
  },
  {
    id: "hijri", label: "Hijri", origin: "Purely lunar, from the Hijra of 622",
    fn: (d) => ({ value: (intlDate(d, "islamic-umalqura") || "—").replace(" AH", ""), note: "Ramadan laps the seasons every ~33 years" }),
  },
  {
    id: "sexagenary", label: "Sixty-year cycle", origin: "Heavenly stem × earthly branch",
    fn: (d) => {
      let name = "—";
      try {
        const p = new Intl.DateTimeFormat("en-u-ca-chinese", { year: "numeric" }).formatToParts(d);
        const y = p.find((x) => x.type === "yearName"); if (y) name = y.value;
      } catch (e) {}
      return { value: name.replace(/-/g, " "), note: intlDate(d, "chinese", { month: "long", day: "numeric" }) || "" };
    },
  },
  {
    id: "kali", label: "Kali Yuga", origin: "From midnight, 17/18 February 3102 BCE, at Ujjain",
    fn: (d) => {
      const days = julianDay(d) - 588465.5;
      const yrs = days / 365.25636;
      return { value: `year ${Math.floor(yrs) + 1}`, note: `${(432000 - yrs).toLocaleString("en-US", { maximumFractionDigits: 0 })} years of this age remain` };
    },
  },
  {
    id: "caesium", label: "Caesium-133", origin: "9,192,631,770 oscillations make one second",
    fn: (d) => {
      const ms = d.getTime() % 60000;
      return { value: Math.floor(ms * 9192631.77).toLocaleString("en-US"), note: "oscillations so far this minute" };
    },
  },
];

// Day length and the length of one "unequal" hour, for the stretchy-hour instrument.
export function unequalHour(dayOfYear, latDeg) {
  const decl = 23.44 * Math.sin((2 * Math.PI * (284 + dayOfYear)) / 365);
  const phi = (latDeg * Math.PI) / 180, del = (decl * Math.PI) / 180;
  let c = -Math.tan(phi) * Math.tan(del);
  c = Math.max(-1, Math.min(1, c));
  const dayHours = (2 * Math.acos(c) * 180) / Math.PI / 15;
  return { dayHours, dayHour: (dayHours / 12) * 60, nightHour: ((24 - dayHours) / 12) * 60 };
}
