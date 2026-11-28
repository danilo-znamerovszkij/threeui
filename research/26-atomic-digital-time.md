# 26 — Atomic and Digital Time

## Core idea
In 1967 humans cut the second loose from the sky. For all of history the unit had been a fraction of a day or a year. After 1967 it became a count of oscillations inside a caesium atom. The day became a number of seconds, and the sky lost its authority. The planet's rotation, now the "inaccurate" clock, has to be patched by committee so that atomic time and sunlight don't drift apart. In 2022 and again in 2026 the committee chose to stop patching. Underneath sits a planetary network that keeps billions of devices agreeing to within milliseconds or better: GPS satellites, NTP servers and smartphones. It is the purest form of the essay's thesis. Time here is fully abstract, uniform, machine-made and universally scheduled, and the Earth is treated as a slightly unreliable peripheral.

## Devices & practices
- **Caesium beam clock (NPL, Teddington, 1955).** Louis Essen and J. V. L. Parry built it, starting in 1953. It was accurate to about 1 s in 300 years, roughly 30 times better than quartz. Its input reached the BBC time signal on 3 June 1955.
- **Quartz.** The Seiko Quartz Astron 35SQ went on sale on 25 Dec 1969. It cost 450,000 yen in an 18k gold case, roughly the price of a Toyota Corolla, and about 100 were made or sold at first. *Correction to the brief:* the Astron's crystal ran at **8,192 Hz (2^13)**. **32,768 Hz (2^15)** became the industry standard *afterward*. That number divides cleanly by 2 fifteen times to give one pulse per second.
- **Three timescales.** **TAI** is pure atomic counting. **UT1** follows the Earth's actual rotation angle. **UTC** is the civil compromise: atomic seconds, with leap seconds inserted so it stays within 0.9 s of UT1.
- **Leap seconds and the "smear."** Google spreads the extra second across about 20 hours of slightly stretched seconds, so its servers never see a 23:59:60.
- **GPS.** It is a constellation of orbiting atomic clocks, and position comes from timing. Relativity makes satellite clocks gain about 45 µs/day from weaker gravity and lose about 7 µs/day from orbital speed. The net is about +38 µs/day. Engineers detune the clocks before launch, to 10.22999999543 MHz instead of 10.23 MHz. Uncorrected, the error would grow by up to about 10 km per day.
- **NTP.** David L. Mills's Network Time Protocol appeared in RFC 958 (Sept 1985). Mills died 17 Jan 2024, known as the internet's "Father Time." Every phone and laptop quietly polls a hierarchy of time servers.
- **Unix time.** Unix counts seconds since 00:00:00 UTC, 1 Jan 1970, and ignores leap seconds. A signed 32-bit counter overflows after 2,147,483,647 s, at **03:14:07 UTC, Tue 19 Jan 2038**, and wraps back to 1901. Unsigned counters fail in 2106.
- **Swatch Internet Time (announced 23 Oct 1998, Biel; Nicholas Negroponte present).** It splits the day into 1,000 ".beats" of 86.4 s each. There are no time zones, and "Biel Mean Time" equals UTC+1. Writing @875 means the same moment everywhere.

## Key dates & numbers (verified)
- **1955**: Essen–Parry caesium clock works. Accuracy about 1 s in 300 years.
- **1967**: 13th CGPM, Resolution 1. The second is defined as 9,192,631,770 periods of caesium-133 hyperfine radiation. It was reworded in 2018/2019 as a fixed constant ΔνCs = 9 192 631 770 Hz.
- **1969 (25 Dec)**: Seiko Astron, the first quartz wristwatch.
- **1970 (1 Jan)**: Unix epoch.
- **1972**: Leap-second UTC begins, already 10 s behind TAI. The first leap second came on 30 June 1972.
- **1972–2016**: 27 leap seconds, all positive. The last was 31 Dec 2016. **TAI−UTC = 37 s.**
- **1985 (Sept)**: NTP, RFC 958.
- **1998 (23 Oct)**: Swatch .beat.
- **2022 (Nov)**: 27th CGPM, Resolution 4. The UT1−UTC tolerance is to be increased "in, or before, 2035."
- **2022 (29 June)**: The shortest day recorded, about 1.59 ms under 24 h. A faster-spinning Earth raised the spectre of a never-tried *negative* leap second.
- **2024 (2 April)**: The White House OSTP Celestial Time Standardization Policy directs NASA to create **Coordinated Lunar Time (LTC)**, tied to UTC. Clocks on the Moon run fast by about 58.7 µs per Earth-day, a figure taken from press reports of the memo. The implementation strategy is due by 31 Dec 2026.
- **2026 (13–15 Oct, Versailles)**: 28th CGPM, Resolution 5. Continuous UTC (no more leap seconds) takes effect on **20 May 2027**. The maximum |UT1−UTC| rises from 0.9 s to **3,600 s (1 hour)**. That is enough for centuries. Per the resolution, the probability of needing a negative leap second would have reached about 30% by 2035.
- **2030 (planned)**: 29th CGPM is the target for redefining the second using optical clocks. Optical clocks are 10–100× more accurate than caesium.

## Quotes (verified)
1. "The second is the duration of 9 192 631 770 periods of the radiation corresponding to the transition between the two hyperfine levels of the ground state of the caesium 133 atom." 13th CGPM (1967), Resolution 1 (English translation; the French text is official). bipm.org
2. "decides that the maximum value for the difference (UT1-UTC) will be increased in, or before, 2035". 27th CGPM (2022), Resolution 4, BIPM.
3. "continuous UTC will become effective on 20 May 2027". 28th CGPM (2026), Resolution 5, "On the technical actions needed to ensure the continuity of UTC," BIPM.
4. "Internet Time exists so that we do not have to think about timezones." Swatch, *Internet Time* web page (swatch.com).
5. "time appears to pass more slowly where gravity is stronger". Steve Welby, OSTP Deputy Director for National Security, OSTP release on the Celestial Time Standardization Policy, 2 April 2024.
6. Optical clocks are "10 to 100 times more accurate than microwave clocks." BIPM, *FAQ concerning the Redefinition of the Second*.

## Strange or delightful details an alien observer would notice
- Humans define their "second" by counting the shivers of a rare soft metal, and then they declare their own planet's spin to be *wrong*.
- For 50 years a committee occasionally added a 61st second to a minute. The result was a clock reading 23:59:60, a time that does not exist on most software. In the end they fixed this by agreeing to let noon drift by up to an hour over the centuries.
- Google's answer was to quietly lie about how long a second is for about 20 hours, stretching each one a little.
- Navigation depends on Einstein. Satellites are launched deliberately out of tune so that relativity tunes them correctly.
- A whole civilization's machines count from an arbitrary Thursday, 1 Jan 1970. Many will panic one Tuesday morning in 2038, when the number gets too big.
- A watch company tried to abolish time zones and hours. It replaced them with 1,000 "beats" centered on a small Swiss town.
- The Moon will get its own time zone. Its clocks run about 58.7 microseconds per day fast, because it has less gravity.
- Almost no one reads a clock anymore to *find out* the time. Phones receive it, invisibly, from a server hierarchy that a single professor designed in 1985.

## Contrast with earlier time
Every earlier system in this essay is anchored to something you can see or feel: the sun's shadow, the stars, the moon, the seasons, bells and work. Even the pendulum and the railway timetable were ultimately calibrated against the sun crossing the meridian. Atomic time breaks that link. The sky becomes the variable and the atom becomes the constant. "Now" is no longer local or observed. It is broadcast from satellites and servers and received passively. Time becomes infrastructure, like electricity, and invisible until it fails (2038, leap-second crashes).

## Visual ideas
- A split timeline: a wobbling Earth-day line (UT1) beside a ruler-straight atomic line (TAI), with UTC as a staircase of 27 leap steps between them, ending flat at 2027.
- A "9,192,631,770" counter-wheel spinning beside a tiny caesium atom.
- The "Flying Bedstead" NPL clock in line-drawing style.
- A quartz tuning fork with a divider chain, halving 15 times from 32,768 to 1.
- An Earth ringed by GPS satellites, each drawn as a pocket watch, with arrows marking +45 µs and −7 µs.
- An odometer rolling over from 2,147,483,647 to −2,147,483,648, with the date flipping from 2038 to 1901.
- A Swatch-style dial labelled @000–@999.
- A Moon wearing a wristwatch that is 58.7 µs/day ahead.

## Sources
- https://bipm.org/committees/cg/cgpm/13-1967/resolution-1
- https://www.bipm.org/en/si-base-units/second
- https://www.bipm.org/en/cgpm-2022/resolution-4
- https://www.bipm.org/en/cgpm-2026/resolution-5
- https://bipm.org/faq-redefinition-second
- https://en.wikipedia.org/wiki/Leap_second
- https://en.wikipedia.org/wiki/DUT1
- https://collection.sciencemuseumgroup.org.uk/objects/co855/caesium-atomic-clock-1955-atomic-clocks
- https://physicsworld.com/a/celebrating-louis-essen-and-the-birth-of-atomic-time/
- https://corporate-origin.epson.biz/en/about/history/milestone-products/1969-12-35sq.html
- https://www.si.edu/object/nmah_1204788
- https://en.wikipedia.org/wiki/Astron_(wristwatch)
- https://courses.ems.psu.edu/geog862/node/1714
- https://www.gpsworld.com/inside-the-box-gps-and-relativity/
- https://udel.edu/udaily/2024/march/in-memoriam-david-mills-network-time-protocol
- https://en.wikipedia.org/wiki/David_L._Mills
- https://en.wikipedia.org/wiki/Year_2038_problem
- https://www.gnu.org/software/gnulib/manual/html_node/Avoiding-the-year-2038-problem.html
- https://www.swatch.com/en-en/internet-time.html
- https://en.wikipedia.org/wiki/Swatch_Internet_Time
- https://bidenwhitehouse.archives.gov/ostp/news-updates/2024/04/02/white-house-office-of-science-and-technology-policy-releases-celestial-time-standardization-policy
- https://www.nbcnews.com/science/space/white-house-nasa-create-standard-time-moon-rcna146373
