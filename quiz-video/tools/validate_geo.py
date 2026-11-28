import json,sys,collections
Q=json.load(open('/home/user/threeui/quiz-video/data/questions_geo.json'))
topo=json.load(open('/home/user/threeui/quiz-video/assets/countries-50m.json'))
ids={g.get('id') for g in topo['objects']['countries']['geometries']}
riv={f['properties'].get('name') for f in json.load(open('/home/user/threeui/quiz-video/assets/rivers-50m.json'))['features']}
F={'silhouette','zoom','pins','borders','flag','river','classic','higher'}
err=[];seen=set()
for q in Q:
  i=q['id']
  def E(m): err.append(f'{i}: {m}')
  if i in seen: E('dup id')
  seen.add(i)
  req=['id','category','format','difficulty','prompt','voice','options','answer','eliminate','fact','visual']
  for k in req:
    if k not in q: E('missing '+k)
  if q['category']!='geography':E('cat')
  if q['format'] not in F or not i.startswith(f"geo-{q['format']}-"):E('format')
  if q['difficulty'] not in range(1,6):E('diff')
  if len(q['prompt'])>48:E(f"prompt {len(q['prompt'])}")
  if len(q['voice'].split())>14:E(f"voice words {len(q['voice'].split())}")
  if len(q['fact'])>95:E(f"fact {len(q['fact'])}")
  if 'fact_voice' in q and len(q['fact_voice'].split())>16:E('fv')
  o=q['options']
  if len(o)!=3 or len(set(o))!=3 or any(len(x)>18 for x in o):E(f'options {o}')
  a=q['answer']
  if a not in (0,1,2):E('answer')
  el=q['eliminate']
  if sorted(el+[a])!=[0,1,2]:E('eliminate')
  v=q['visual'];f=q['format']
  if f in('silhouette','zoom'):
    if v['iso'] not in ids:E('iso '+v['iso'])
    if f=='zoom' and not 6<=v['start_zoom']<=30:E('zoom')
  if f=='borders':
    for x in v['highlight']:
      if x not in ids:E('iso '+x)
    if len(v['highlight'])!=3:E('hl')
  if f=='river' and v['name'] not in riv:E('river '+v['name'])
  if f=='flag' and not (len(v['iso2'])==2 and v['iso2'].islower()):E('iso2')
  if f=='pins':
    if o!=['A','B','C']:E('pin opts')
    b=v['bbox']
    for lon,lat in v['pins']:
      if not(b[0]<=lon<=b[2] and b[1]<=lat<=b[3]):E('pin outside bbox')
    if len(v['pins'])!=3:E('pins')
  if f=='higher':
    vals=v['values']
    if len(vals)!=3 or vals.index(max(vals))!=a or vals.count(max(vals))>1:E('higher max')
  if f=='classic' and not v.get('icon'):E('icon')
c=collections.Counter(q['format'] for q in Q)
print(len(Q),dict(c))
for f in F:
  print(f,dict(sorted(collections.Counter(q['difficulty'] for q in Q if q['format']==f).items())),dict(sorted(collections.Counter(q['answer'] for q in Q if q['format']==f).items())))
print('answer overall',collections.Counter(q['answer'] for q in Q))
print('\n'.join(err) or 'OK')
