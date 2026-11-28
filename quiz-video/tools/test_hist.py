import sys,json; sys.path.insert(0,'src')
from build import build_episode
qs=[
 {"id":"t-tl","category":"history","format":"timeline","difficulty":3,"prompt":"Which came first?","voice":"Which came first?","options":["Oxford University","Aztec Empire","Machu Picchu"],"answer":0,"eliminate":[2,1],"fact":"Teaching at Oxford began around 1096; Tenochtitlan was founded in 1325.","visual":{"years":[1096,1428,1450]}},
 {"id":"t-yr","category":"history","format":"year","difficulty":2,"prompt":"When did the Berlin Wall fall?","voice":"When did the Berlin Wall come down?","options":["1987","1989","1991"],"answer":1,"eliminate":[0,2],"fact":"It fell on 9 November 1989, after a botched press conference.","visual":{"icon":"🧱"}},
 {"id":"t-cl","category":"history","format":"clues","difficulty":3,"prompt":"Who am I?","voice":"Three clues. Who am I?","options":["Cleopatra","Nefertiti","Hatshepsut"],"answer":0,"eliminate":[2,1],"fact":"Cleopatra lived closer in time to the Moon landing than to the Great Pyramid.","visual":{"clues":["I spoke around nine languages","My family was Greek, not Egyptian","Two Roman lovers: Caesar and Antony"]}},
 {"id":"t-qu","category":"history","format":"quote","difficulty":3,"prompt":"Who said it?","voice":"Who said this?","options":["Churchill","Lincoln","Roosevelt"],"answer":0,"eliminate":[2,1],"fact":"Churchill won the Nobel Prize — for Literature, not Peace.","visual":{"quote":"We shall fight on the beaches.","icon":"🎙️"}},
 {"id":"t-im","category":"history","format":"image","difficulty":3,"prompt":"Who painted this?","voice":"Who painted this one?","options":["Van Gogh","Monet","Turner"],"answer":0,"eliminate":[2,1],"fact":"Test image fact.","visual":{"file":"_test/test.jpg","credit":"Test credit"}},
]
th=['ink','paper','chalk','neon','brass']
for q,t in zip(qs,th):
    build_episode(dict(name='h_'+q['id'],questions=[q],theme=t,voice='bf_emma',mode='short',outdir='out/loop2/'+q['id'],hook='Pub quiz, round one'))
