// Context for each way of naming the moment: when and where it comes from, what it means,
// a sentence that reads the current value aloud, and the rings its dial should draw.
// Ring spec: { n, labels?, labelEvery?, frac, sub?, weights?, mark? }  (frac: 0..1 position of the marker)

const ANIMALS = ["Rat", "Ox", "Tiger", "Rabbit", "Dragon", "Snake", "Horse", "Goat", "Monkey", "Rooster", "Dog", "Pig"];
const STEMS = ["Jiǎ", "Yǐ", "Bǐng", "Dīng", "Wù", "Jǐ", "Gēng", "Xīn", "Rén", "Guǐ"];
const BR = ["Zǐ", "Chǒu", "Yín", "Mǎo", "Chén", "Sì", "Wǔ", "Wèi", "Shēn", "Yǒu", "Xū", "Hài"];
const OFFICES = [["Vigils", 0], ["Lauds", 3], ["Prime", 6], ["Terce", 9], ["Sext", 12], ["None", 15], ["Vespers", 18], ["Compline", 21]];
const SYM = { Saturn: "♄", Jupiter: "♃", Mars: "♂", Sun: "☉", Venus: "♀", Mercury: "☿", Moon: "☽" };

function dayFrac(d) { const m = new Date(d); m.setHours(0, 0, 0, 0); return (d - m) / 86400000; }
function moon(d) {
  const syn = 29.530588853, ref = Date.UTC(2000, 0, 6, 18, 14);
  let age = ((d - ref) / 86400000) % syn; if (age < 0) age += syn;
  const f = age / syn;
  const name = f < 0.03 || f > 0.97 ? "new" : f < 0.22 ? "a waxing crescent" : f < 0.28 ? "at first quarter" : f < 0.47 ? "waxing gibbous"
    : f < 0.53 ? "full" : f < 0.72 ? "waning gibbous" : f < 0.78 ? "at last quarter" : "a waning crescent";
  return { age, f, name };
}
function mayaDays(d) {
  const local = new Date(d.getFullYear(), d.getMonth(), d.getDate(), 12);
  return Math.floor(local.getTime() / 86400000 + 2440587.5 + 0.5) - 584283;
}
function intlParts(d, cal) {
  try { return new Intl.DateTimeFormat("en-u-ca-" + cal, { year: "numeric", month: "long", day: "numeric" }).formatToParts(d); } catch (e) { return []; }
}
const part = (ps, t) => (ps.find((p) => p.type === t) || {}).value;
const pad2 = (n) => String(n).padStart(2, "0");

const context = {
  civil: {
    era: "1884 to now", place: "Worldwide", origin: 1884, chapter: "one-noon",
    about: "Twenty-four equal hours counted from midnight, in zones agreed after the 1884 Meridian Conference made Greenwich the zero line. Your device receives it from atomic clocks through the network.",
    read: (d) => `${pad2(d.getHours())}:${pad2(d.getMinutes())} in ${Intl.DateTimeFormat().resolvedOptions().timeZone || "your zone"}. Somewhere else on the planet it is a different number, and everyone agrees that is fine.`,
    dial: (d) => [{ n: 24, labels: [...Array(24)].map((_, i) => String(i)), frac: dayFrac(d) }, { n: 60, labelEvery: 0, frac: (d.getMinutes() + d.getSeconds() / 60) / 60, inner: true }],
  },
  unix: {
    era: "1970 to 2038", place: "Computers", origin: 1970, chapter: "atom",
    about: "Most machines count seconds from midnight UTC on Thursday 1 January 1970, ignoring leap seconds. Stored as a signed 32-bit number, the count runs out at 03:14:07 UTC on 19 January 2038.",
    read: (d) => { const t = d.getTime() / 1000, max = 2147483647; return `The 32-bit counter is ${(t / max * 100).toFixed(4)}% full. ${Math.ceil((max - t) / 86400).toLocaleString("en-US")} days until it overflows.`; },
    dial: (d) => {
      const max = 2147483647, yrs = [1970, 1980, 1990, 2000, 2010, 2020, 2030, 2038];
      return [{ n: 68, ticksOnly: true, frac: d.getTime() / 1000 / max, markers: yrs.map((y) => [Date.UTC(y, 0, 1) / 1000 / max, String(y)]) }];
    },
  },
  babylon: {
    era: "c. 1000 BCE", place: "Mesopotamia", origin: -1000, chapter: "sky",
    about: "The day was twelve bēru, ‘double hours’, of thirty UŠ each: 360 in all. One UŠ was about four minutes and also one degree of sky. Our sixties come from here.",
    read: (d) => { let f = dayFrac(d) - 0.75; if (f < 0) f += 1; const us = f * 360; return `${Math.floor(us / 30)} double hours and ${Math.floor(us % 30)} UŠ since sunset (taken as 18:00). One bēru is two of your hours; one UŠ is four minutes, or one degree of the sky’s turn.`; },
    dial: (d) => { let f = dayFrac(d) - 0.75; if (f < 0) f += 1; return [{ n: 12, labels: [..."123456789"].concat(["10", "11", "12"]), frac: f, sub: 30, centered: true }]; },
  },
  china: {
    era: "Han dynasty to 1912", place: "China", origin: -200, chapter: "other-rooms",
    about: "Twelve double hours, shí, named for the earthly branches and their animals, the Rat beginning at 23:00. Alongside ran a count of 100 kè, made 96 in 1628. Night watches were drummed from the Drum Tower until 1924.",
    read: (d) => { const h = d.getHours() + d.getMinutes() / 60, i = Math.floor(((h + 1) % 24) / 2); const s = (i * 2 + 23) % 24; return `The hour of the ${ANIMALS[i]} (${BR[i]}) runs from ${pad2(s)}:00 to ${pad2((s + 2) % 24)}:00. This is kè ${Math.floor(dayFrac(d) * 96) + 1} of 96; each kè is fifteen minutes.`; },
    dial: (d) => [{ n: 12, labels: ANIMALS, frac: ((dayFrac(d) * 24 + 1) % 24) / 24, centered: true }, { n: 96, labelEvery: 0, frac: dayFrac(d), inner: true }],
  },
  monastery: {
    era: "c. 530 onward", place: "Latin Christendom", origin: 530, chapter: "bells",
    about: "The Rule of St Benedict set eight offices of prayer through the day and night. A monk rang the bell for each one, judging the hour by the stars or by psalms sung. Noon is None, the ninth hour, which drifted from mid-afternoon to midday.",
    read: (d) => { const h = d.getHours(); let i = 0; OFFICES.forEach(([, s], j) => { if (h >= s) i = j; }); const nx = OFFICES[(i + 1) % 8]; return `The bell would have rung for ${OFFICES[i][0]} at about ${pad2(OFFICES[i][1])}:00. Next comes ${nx[0]}, at about ${pad2(nx[1])}:00. The real offices moved with sunrise and sunset.`; },
    dial: (d) => [{ n: 8, labels: OFFICES.map((o) => o[0]), frac: dayFrac(d), centered: true }],
  },
  swahili: {
    era: "Traditional", place: "East Africa, Ethiopia", origin: null, chapter: "other-rooms",
    about: "Near the equator the sun rises at about six all year, so the count starts there. Seven in the morning is saa moja, hour one; at seven in the evening the hours of the night begin again at one.",
    read: (d) => { const h = (d.getHours() + 18) % 12 || 12; const day = d.getHours() >= 6 && d.getHours() < 18; return `Your ${pad2(d.getHours())}:${pad2(d.getMinutes())} is hour ${h} ${day ? "of the day" : "of the night"}. The visitor calls it ${d.getHours() % 12 || 12}; both are correct.`; },
    dial: (d) => { let f = dayFrac(d) - 0.25; if (f < 0) f += 1; return [{ n: 24, labels: [...Array(24)].map((_, i) => String((i % 12) + 1)), frac: f, split: true }]; },
  },
  decimal: {
    era: "1793 to 1795", place: "Revolutionary France", origin: 1793, chapter: "erasures",
    about: "The Republic made the day ten hours of a hundred minutes of a hundred seconds. Clockmakers built dials with both scales. Compulsory use was suspended after about six months; the metre and gram from the same reforms survived.",
    read: () => "One decimal hour is 2 h 24 min of yours; a decimal minute is 86.4 of your seconds, a decimal second 0.864. Midday is 5 o’clock.",
    dial: (d) => [{ n: 10, labels: [..."0123456789"], frac: dayFrac(d), sub: 10 }, { n: 100, labelEvery: 0, frac: (dayFrac(d) * 10) % 1, inner: true }],
  },
  beat: {
    era: "1998", place: "Swatch, Biel", origin: 1998, chapter: "atom",
    about: "Swatch divided the day into 1,000 .beats on Biel Mean Time (UTC+1): the same number everywhere on Earth at once, no time zones. It was a marketing scheme, and it did not catch on.",
    read: () => "One .beat is 1 minute 26.4 seconds. Anyone, anywhere, reading Internet Time right now would see the same number.",
    dial: (d) => { const s = (d.getUTCHours() * 3600 + d.getUTCMinutes() * 60 + d.getUTCSeconds() + d.getUTCMilliseconds() / 1000 + 3600) % 86400; return [{ n: 10, labels: ["@000", "@100", "@200", "@300", "@400", "@500", "@600", "@700", "@800", "@900"], frac: s / 86400, sub: 100 }]; },
  },
  planet: {
    era: "Hellenistic era onward", place: "Mediterranean", origin: -150, chapter: "seven",
    about: "Each hour was ruled by a planet in the Chaldean order: Saturn, Jupiter, Mars, Sun, Venus, Mercury, Moon. The ruler of a day’s first hour named the day, which is how the week got its order.",
    read: (d) => { const r = clocks.find((c) => c.id === "planet").fn(d); return `This is the ${r.value.replace("hour of ", "hour of ")}, ${r.note}. Hours are counted from 06:00 here as a stand-in for sunrise; the next hour passes to the next planet down the list.`; },
    dial: (d) => { const order = ["Saturn", "Jupiter", "Mars", "Sun", "Venus", "Mercury", "Moon"]; const r = clocks.find((c) => c.id === "planet").fn(d); const i = order.indexOf(r.value.replace("hour of ", "")); return [{ n: 7, labels: order.map((o) => SYM[o]), symbols: true, frac: (i + 0.5) / 7, centered: true, snap: true }]; },
  },
  maya: {
    era: "36 BCE (oldest dated stela)", place: "Mesoamerica", origin: -36, chapter: "wheel",
    about: "A count of days from a creation on 11 August 3114 BCE in units of 1, 20, 360, 7,200 and 144,000 days. Beside it, a 260-day sacred count and a 365-day year meshed like gears and repeated every 52 years.",
    read: (d) => { const n = mayaDays(d); return `${n.toLocaleString("en-US")} days since creation. In the sacred count today is ${((n + 3) % 13) + 1} ${["Imix", "Ik'", "Ak'bal", "K'an", "Chikchan", "Kimi", "Manik'", "Lamat", "Muluk", "Ok", "Chuwen", "Eb'", "B'en", "Ix", "Men", "K'ib'", "Kab'an", "Etz'nab'", "Kawak", "Ajaw"][(n + 19) % 20]}: number and name advance together, and meet again in 260 days.`; },
    dial: (d) => { const n = mayaDays(d); return [
      { n: 20, labels: ["Imix", "Ik'", "Ak'bal", "K'an", "Chikchan", "Kimi", "Manik'", "Lamat", "Muluk", "Ok", "Chuwen", "Eb'", "B'en", "Ix", "Men", "K'ib'", "Kab'an", "Etz'nab'", "Kawak", "Ajaw"], frac: (((n + 19) % 20) + 0.5) / 20, centered: true, snap: true },
      { n: 13, labels: [...Array(13)].map((_, i) => String(i + 1)), frac: (((n + 3) % 13) + 0.5) / 13, centered: true, snap: true, inner: true, counter: true }]; },
  },
  hebrew: {
    era: "Fixed rules since c. 359 CE", place: "Jewish calendar", origin: 359, chapter: "arrow",
    about: "Months follow the moon; seven leap months in every nineteen years keep the festivals in their seasons. Years are counted from Creation, and the day begins at sunset.",
    read: (d) => { const m = moon(d); return `Day ${part(intlParts(d, "hebrew"), "day")} of ${part(intlParts(d, "hebrew"), "month")}. The moon is ${m.name}, ${m.age.toFixed(1)} days into its 29.5-day cycle.`; },
    dial: (d) => { const day = +part(intlParts(d, "hebrew"), "day") || 1; return [{ n: 30, labelEvery: 5, labels: [...Array(30)].map((_, i) => String(i + 1)), frac: (day - 0.5) / 30, centered: true, moon: moon(d).f }]; },
  },
  hijri: {
    era: "622 to now", place: "Islamic world", origin: 622, chapter: "other-rooms",
    about: "Twelve lunar months of 354 or 355 days, with no leap month, so the year slides through the seasons. Each month begins with the crescent; this uses the Umm al-Qura tables.",
    read: (d) => { const m = moon(d); return `Day ${part(intlParts(d, "islamic-umalqura"), "day")} of ${part(intlParts(d, "islamic-umalqura"), "month")}. The moon is ${m.name}. Each year begins about eleven days earlier against the sun, so Ramadan laps the seasons in about 33 years.`; },
    dial: (d) => { const day = +part(intlParts(d, "islamic-umalqura"), "day") || 1; return [{ n: 30, labelEvery: 5, labels: [...Array(30)].map((_, i) => String(i + 1)), frac: (day - 0.5) / 30, centered: true, moon: moon(d).f }]; },
  },
  sexagenary: {
    era: "Shang dynasty to now", place: "China, East Asia", origin: -1250, chapter: "other-rooms",
    about: "Ten heavenly stems paired with twelve earthly branches give sixty combinations, used to count days since the Shang dynasty and years since the Han. The cycle starts again at jiǎ-zǐ.",
    read: (d) => { const y = +part(intlParts(d, "chinese"), "relatedYear") || d.getFullYear(); const i = (((y - 4) % 60) + 60) % 60; return `A ${STEMS[i % 10]}-${BR[i % 12]} year, the year of the ${ANIMALS[i % 12]}: stem ${(i % 10) + 1} of 10 and branch ${(i % 12) + 1} of 12, year ${i + 1} of the sixty. The last one like it was ${y - 60}.`; },
    dial: (d) => { const y = +part(intlParts(d, "chinese"), "relatedYear") || d.getFullYear(); const i = (((y - 4) % 60) + 60) % 60; return [
      { n: 12, labels: ANIMALS, frac: ((i % 12) + 0.5) / 12, centered: true, snap: true },
      { n: 10, labels: STEMS, frac: ((i % 10) + 0.5) / 10, centered: true, snap: true, inner: true, counter: true }]; },
  },
  kali: {
    era: "Epoch 3102 BCE", place: "India", origin: -3102, chapter: "wheel",
    about: "Four ages in the proportion 4:3:2:1 make a mahayuga of 4,320,000 years; a thousand of those make one day of Brahma. The present Kali Yuga, the shortest and worst, began at midnight on 17/18 February 3102 BCE.",
    read: (d) => { const yrs = (d.getTime() / 86400000 + 2440587.5 - 588465.5) / 365.25636; return `${Math.floor(yrs).toLocaleString("en-US")} of the Kali Yuga’s 432,000 years have passed: ${(yrs / 4320).toFixed(2)}%. On this dial the whole of recorded history is the thin sliver after the last division.`; },
    dial: (d) => { const yrs = (d.getTime() / 86400000 + 2440587.5 - 588465.5) / 365.25636; return [{ n: 4, weights: [4, 3, 2, 1], labels: ["Krita", "Treta", "Dvapara", "Kali"], frac: 0.9 + yrs / 4320000, centered: true }]; },
  },
  caesium: {
    era: "1967 to now", place: "SI second", origin: 1967, chapter: "atom",
    about: "Since 1967 a second has been 9,192,631,770 oscillations of radiation from a caesium-133 atom, no longer a fraction of the Earth’s day. Leap seconds kept the clocks in step with the planet; they are due to stop by 2035.",
    read: () => "The hand marks the second. To show the atom it would have to go round 9.19 billion times while you read this sentence’s first word.",
    dial: (d) => [{ n: 60, labelEvery: 5, labels: [...Array(60)].map((_, i) => String(i)), frac: (d.getSeconds() + d.getMilliseconds() / 1000) / 60 }, { n: 10, labelEvery: 0, frac: (d.getMilliseconds() / 1000), inner: true, wave: true }],
  },
};
