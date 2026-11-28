"""Synthetic respondent panels, sampled from public demographic statistics.

US adults: age and education shares from the US Census Bureau (ACS 2022 / CPS 2022, adults 18+ and 25+),
           region shares from Census 2020.
US 18-24 (2006): matches the National Geographic–Roper 2006 sample (ages 18-24; about half enrolled in college).
TikTok audience: Pew Research Center (2024) share of US adults using TikTok by age (18-29: 62%, 30-49: 39%,
           50-64: 24%, 65+: 10%) weighted by Census population shares; country mix assumed US 60 / UK 25 / other 15.
"""
import json, random

AGE_US = [('18-24', 12), ('25-34', 18), ('35-44', 17), ('45-54', 16), ('55-64', 16), ('65-80', 21)]
EDU_US = [('high school or less', 37), ('some college / associate degree', 25), ("bachelor's degree", 23), ('graduate degree', 15)]
REGION_US = [('the Northeast', 17), ('the Midwest', 21), ('the South', 38), ('the West', 24)]
# Pew 2024 TikTok use by age x Census share: 18-29 .62*.20, 30-49 .39*.34, 50-64 .24*.24, 65+ .10*.22
AGE_TT = [('18-24', 23), ('25-29', 14), ('30-39', 21), ('40-49', 19), ('50-64', 17), ('65-75', 6)]
COUNTRY_TT = [('United States', 60), ('United Kingdom', 25), ('Canada', 6), ('Australia', 5), ('Ireland', 4)]
JOBS = ['nurse', 'electrician', 'retail assistant', 'software developer', 'teacher', 'warehouse operative', 'accountant',
        'hairdresser', 'student', 'chef', 'delivery driver', 'marketing coordinator', 'retired', 'stay-at-home parent',
        'bartender', 'civil servant', 'lorry/truck driver', 'call-centre agent', 'graphic designer', 'plumber',
        'paramedic', 'sales rep', 'lab technician', 'farmer', 'barista', 'solicitor/lawyer', 'mechanic', 'care worker']
HABITS = ['rarely follows the news', 'reads the news most days', 'watches a lot of sport', 'plays pub quizzes now and then',
          'has travelled abroad a lot', 'has never left the country', 'likes history documentaries', 'mostly on social media for memes',
          'into video games', 'into gardening', 'listens to podcasts', 'reads novels', 'not into trivia at all', 'loves trivia apps']


def pick(r, table):
    tot = sum(w for _, w in table)
    x = r.uniform(0, tot)
    for v, w in table:
        x -= w
        if x <= 0:
            return v
    return table[-1][0]


def age_in(r, band):
    a, b = map(int, band.split('-'))
    return r.randint(a, b)


def make(group, n, seed):
    r = random.Random(seed)
    out = []
    for i in range(n):
        sex = r.choice(['man', 'woman'])
        if group == 'us_adults':
            age = age_in(r, pick(r, AGE_US)); edu = pick(r, EDU_US) if age >= 25 else r.choice(['high school', 'in college'])
            where = f"in {pick(r, REGION_US)} of the United States"
        elif group == 'us_18_24_2006':
            age = r.randint(18, 24); edu = pick(r, [('high school diploma, not in college', 40), ('currently in college', 50), ('college graduate', 10)])
            where = f"in {pick(r, REGION_US)} of the United States, in 2006"
        else:
            age = age_in(r, pick(r, AGE_TT)); edu = pick(r, EDU_US) if age >= 25 else r.choice(['high school', 'in college / university'])
            c = pick(r, COUNTRY_TT); where = f"in {c}"
        job = 'student' if (age < 23 and r.random() < .5) else ('retired' if age >= 67 else r.choice([j for j in JOBS if j not in ('student', 'retired')]))
        pool = [h for h in HABITS if not (group == 'us_18_24_2006' and h in ('loves trivia apps', 'mostly on social media for memes', 'listens to podcasts'))]
        habits = r.sample(pool, 2)
        bio = f"{age}-year-old {sex} living {where}; education: {edu}; works as: {job}; {habits[0]}, {habits[1]}."
        out.append({'id': f'{group}-{i + 1:02d}', 'group': group, 'age': age, 'sex': sex, 'edu': edu, 'bio': bio})
    return out


if __name__ == '__main__':
    P = make('us_adults', 16, 1) + make('us_18_24_2006', 16, 2) + make('tiktok', 24, 3)
    json.dump(P, open('personas.json', 'w'), indent=1)
    for p in P[:3] + P[16:18] + P[32:35]:
        print(p['bio'])
