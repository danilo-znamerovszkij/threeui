import json, random
OUT='/home/user/threeui/quiz-video/data/questions_geo.json'
Q=[]
def place(fmt, items, seed):
    """items: list of dicts with 'opts'=(correct, weak, strong). Assign balanced positions."""
    rnd=random.Random(seed)
    pos=[i%3 for i in range(len(items))]; rnd.shuffle(pos)
    for n,(it,p) in enumerate(zip(items,pos),1):
        c,w,s=it.pop('opts')
        others=[w,s]
        # wrong-option slots in order
        slots=[i for i in range(3) if i!=p]
        if rnd.random()<0.5: slots=slots[::-1]
        opts=[None]*3; opts[p]=c; opts[slots[0]]=w; opts[slots[1]]=s
        q={'id':f'geo-{fmt}-{n:03d}','category':'geography','format':fmt,'difficulty':it.pop('d'),
           'prompt':it.pop('prompt'),'voice':it.pop('voice'),'options':opts,'answer':p,
           'eliminate':[slots[0],slots[1]],'fact':it.pop('fact')}
        if 'fv' in it: q['fact_voice']=it.pop('fv')
        q['visual']=it.pop('visual')
        # pins / higher need visuals reordered to match options
        if fmt=='pins':
            pc=q['visual'].pop('_pins')
            pins=[None]*3; pins[p]=pc[0]; pins[slots[0]]=pc[1]; pins[slots[1]]=pc[2]
            q['visual']['pins']=pins; q['options']=['A','B','C']
        if fmt=='higher':
            v=q['visual'].pop('_vals')
            vals=[None]*3; vals[p]=v[0]; vals[slots[0]]=v[1]; vals[slots[1]]=v[2]
            q['visual']={'values':vals,'unit':q['visual']['unit']}
        assert not it, it
        Q.append(q)

# ---------- SILHOUETTE ----------
S=lambda d,iso,opts,prompt,voice,fact,rot=0:dict(d=d,opts=opts,prompt=prompt,voice=voice,fact=fact,visual={'iso':iso,'rotate':rot})
sil=[
S(1,'380',('Italy','Croatia','Greece'),'Name this boot-shaped country','Easy one to warm up. Whose boot is this?','Italy completely surrounds two other countries: San Marino and Vatican City.'),
S(1,'152',('Chile','Norway','Peru'),'Whose noodle-thin outline is this?','Long, thin and full of wine. Which country?','Chile is over 4,000 km long but averages under 180 km wide.'),
S(1,'826',('United Kingdom','Ireland','Iceland'),'Which country is this?','Rain, tea and queues. Name the shape.','Nowhere in the UK is more than about 113 km (70 miles) from the sea.'),
S(1,'392',('Japan','Philippines','New Zealand'),'Name this island nation','A curved chain of islands. Which country?','Japan is made up of over 14,000 islands, according to a 2023 recount.'),
S(1,'076',('Brazil','Argentina','Colombia'),'Which giant is this?','The biggest shape on the continent. Who is it?','Brazil borders every South American country except Chile and Ecuador.'),
S(2,'484',('Mexico','Turkey','Peru'),'Which country is this?','Tacos on the line. Name this country.','Mexico has more native Spanish speakers than any other country, Spain included.'),
S(2,'578',('Norway','Sweden','Finland'),'Name this Nordic outline','A ragged northern coastline. Which Nordic country?','Counting fjords and islands, Norway\'s coastline is over 100,000 km long.'),
S(2,'450',('Madagascar','Sri Lanka','Cuba'),'Which island country is this?','A big island off a big continent. Which one?','About 90% of Madagascar\'s wildlife is found nowhere else on Earth.'),
S(2,'724',('Spain','Portugal','France'),'Name this European country','Sun, siestas, and a very square peninsula. Who is it?','Spain has a town, Llívia, completely surrounded by France.'),
S(2,'554',('New Zealand','Japan','Philippines'),'Which country is this?','Two big islands, lots of sheep. Name it.','In 1893 New Zealand became the first self-governing country to give women the vote.'),
S(3,'704',('Vietnam','Laos','Malaysia'),'Whose S-shaped outline is this?','A long letter S hugging the coast. Which country?','At its narrowest point Vietnam is only about 50 km wide.'),
S(3,'496',('Mongolia','Kazakhstan','Bolivia'),'Name this landlocked country','Big, landlocked, and wedged between two giants.','Mongolia is the most sparsely populated sovereign country in the world.'),
S(3,'604',('Peru','Ecuador','Bolivia'),'Which country is this?','Llamas, ceviche and this outline. Who is it?','About 60% of Peru is covered by Amazon rainforest.'),
S(3,'246',('Finland','Sweden','Norway'),'Name this northern outline','Saunas and a waving arm on top. Which country?','Finland has around 188,000 lakes.'),
S(3,'591',('Panama','Costa Rica','Cuba'),'Which country is this?','A skinny S joining two continents. Name it.','Thanks to its S-shape, in Panama you can watch the sun rise over the Pacific.'),
S(4,'068',('Bolivia','Paraguay','Zambia'),'Name this landlocked country','No coast at all. Which country is this?','Landlocked Bolivia still has a navy, which patrols its rivers and Lake Titicaca.'),
S(4,'418',('Laos','Cambodia','Nepal'),'Which country is this?','A jagged, landlocked shape. Who could it be?','Laos is the most heavily bombed country per person in history.'),
S(4,'454',('Malawi','Uganda','Togo'),'Name this slim African country','Long, thin, and mostly lake on one side. Who?','Lake Malawi has more fish species than any other lake on Earth.'),
S(4,'270',('Gambia','Belize','Lebanon'),'Whose tiny sliver is this?','A sliver of a country. Which one?','The Gambia is surrounded by Senegal on every side except its short coast.',),
S(4,'858',('Uruguay','Paraguay','Suriname'),'Which country is this?','Small, South American and football mad. Name it.','Uruguay hosted and won the first ever FIFA World Cup, in 1930.'),
S(5,'417',('Kyrgyzstan','Tajikistan','Turkmenistan'),'Which "-stan" is this?','One of the stans. But which one?','Around 90% of Kyrgyzstan is covered by mountains.',90),
S(5,'232',('Eritrea','Djibouti','Oman'),'Name this Red Sea country','A wedge on the Red Sea. Only experts know this.','Eritrea\'s capital, Asmara, is a UNESCO World Heritage Site for its modernist buildings.'),
S(5,'204',('Benin','Togo','Ghana'),'Which West African country is this?','A narrow West African strip. Which one?','Benin has a national Vodun (Voodoo) public holiday every 10 January.'),
S(5,'064',('Bhutan','Nepal','Bangladesh'),'Name this Himalayan kingdom','A kingdom in the clouds. Name the shape.','Bhutan is carbon negative, absorbing more CO2 than it emits.',180),
S(5,'600',('Paraguay','Bolivia','Uruguay'),'Which country is this?','Tilted to make it nasty. Which country?','Paraguay\'s flag has different emblems on its front and back.',90),
]
place('silhouette',sil,1)

# ---------- ZOOM ----------
Z=lambda d,iso,z,opts,voice,fact,prompt='Which country is this?':dict(d=d,opts=opts,prompt=prompt,voice=voice,fact=fact,visual={'iso':iso,'start_zoom':z})
zoom=[
Z(1,'702',20,('Singapore','Brunei','Bahrain'),'Tiny island city-state. Watch it zoom out.','Land reclamation has grown Singapore by around 25% since 1965.','Which tiny nation is this?'),
Z(1,'492',30,('Monaco','Andorra','San Marino'),'Glitzy, tiny and on the Med. Which country?','Monaco is smaller than New York\'s Central Park.'),
Z(2,'442',14,('Luxembourg','Liechtenstein','Belgium'),'Small, rich and very European. Name it.','In 2020 Luxembourg made all public transport free nationwide.'),
Z(2,'470',18,('Malta','Cyprus','Bahrain'),'A little island nation. Which one?','Malta has around 360 churches for roughly half a million people.','Which island nation is this?'),
Z(3,'020',20,('Andorra','Monaco','Liechtenstein'),'Tiny and mountainous. Which country is it?','Andorra has two heads of state: France\'s president and a Spanish bishop.','Which mountain microstate is this?'),
Z(3,'634',10,('Qatar','Bahrain','Kuwait'),'A peninsula poking into the Gulf. Who?','Qatar\'s only land border is with Saudi Arabia.'),
Z(4,'438',24,('Liechtenstein','San Marino','Andorra'),'Blink and you miss it. Which microstate?','Liechtenstein is one of only two doubly landlocked countries.','Which microstate is this?'),
Z(4,'096',12,('Brunei','Bahrain','Timor-Leste'),'Small, oil rich, on a big island. Name it.','Brunei is split into two parts, separated by Malaysian territory.'),
Z(5,'674',28,('San Marino','Vatican City','Monaco'),'Surrounded on all sides. Which microstate?','San Marino claims to be the world\'s oldest republic, founded in 301 AD.','Which microstate is this?'),
Z(5,'748',8,('Eswatini','Lesotho','Rwanda'),'Small, landlocked, African. Which one?','Eswatini is one of the world\'s last absolute monarchies.','Which African country is this?'),
]
place('zoom',zoom,2)

# ---------- PINS ----------
P=lambda d,target,bbox,c,w,s,voice,fact:dict(d=d,opts=(target,w[0],s[0]),prompt=f'Which pin is {target}?',voice=voice,fact=fact,
    visual={'bbox':bbox,'target':target,'_pins':[c,w[1],s[1]]})
pins=[
P(1,'Sydney',[112,-44,154,-10],[151.21,-33.87],('Perth',[115.86,-31.95]),('Darwin',[130.84,-12.46]),'Find Sydney. Three pins, one harbour.','The Sydney Opera House roof is covered in over one million tiles.'),
P(1,'Rome',[6,36,19,47.5],[12.50,41.90],('Palermo',[13.36,38.12]),('Milan',[9.19,45.46]),'All roads lead here. Which pin is Rome?','Rome contains an entire country inside it: Vatican City.'),
P(1,'Istanbul',[25,35.5,45,42.5],[28.98,41.01],('Izmir',[27.14,38.42]),('Ankara',[32.85,39.93]),'Spot Istanbul. Should be easy, right?','Istanbul isn\'t Turkey\'s capital; Ankara has been since 1923.'),
P(2,'Rio de Janeiro',[-74,-34,-34,6],[-43.17,-22.91],('Salvador',[-38.50,-12.97]),('São Paulo',[-46.63,-23.55]),'Two pins are close. Which one is Rio?','Rio was Brazil\'s capital until 1960, when Brasília took over.'),
P(2,'Hamburg',[5.5,47,15.5,55.2],[9.99,53.55],('Munich',[11.58,48.14]),('Frankfurt',[8.68,50.11]),'Germany\'s great port city. Which pin?','Hamburg has more bridges than Venice and Amsterdam combined.'),
P(2,'Wellington',[166,-47.5,179,-34],[174.78,-41.29],('Christchurch',[172.64,-43.53]),('Auckland',[174.76,-36.85]),'New Zealand\'s capital. Which pin is it?','Wellington is the southernmost capital city of any sovereign state.'),
P(3,'Edinburgh',[-8.5,49.8,2,59],[-3.19,55.95],('Aberdeen',[-2.10,57.15]),('Glasgow',[-4.25,55.86]),'Scotland\'s capital. Careful, it\'s a close one.','Edinburgh lies further west than Bristol.'),
P(3,'Lagos',[-18,0,16,20],[3.38,6.52],('Dakar',[-17.45,14.69]),('Accra',[-0.19,5.60]),'Africa\'s megacity. Which pin is Lagos?','Lagos stopped being Nigeria\'s capital in 1991, when Abuja took over.'),
P(3,'Hanoi',[102,8,110,23.5],[105.85,21.03],('Da Nang',[108.22,16.05]),('Ho Chi Minh City',[106.70,10.78]),'Vietnam\'s capital. North, middle or south?','Hanoi was founded as the royal capital Thăng Long in 1010.'),
P(4,'Astana',[46,40,88,56],[71.43,51.13],('Shymkent',[69.60,42.32]),('Almaty',[76.89,43.24]),'Kazakhstan\'s capital. Not the one you think?','Astana was officially called Nur-Sultan from 2019 to 2022.'),
P(4,'Bern',[5.9,45.8,10.5,47.9],[7.45,46.95],('Geneva',[6.14,46.20]),('Zurich',[8.54,47.37]),'Switzerland\'s seat of government. Which pin?','Switzerland has no official capital; Bern is called the "federal city".'),
P(4,'Canberra',[138,-40,154,-30],[149.13,-35.28],('Melbourne',[144.96,-37.81]),('Sydney',[151.21,-33.87]),'Australia\'s capital. Don\'t say Sydney.','Canberra was purpose-built as a compromise between rivals Sydney and Melbourne.'),
P(5,'Sucre',[-70,-23,-57,-9.5],[-65.26,-19.04],('Santa Cruz',[-63.18,-17.78]),('La Paz',[-68.15,-16.50]),'Bolivia\'s constitutional capital. Which pin?','Sucre is Bolivia\'s constitutional capital, but government sits in La Paz.'),
P(5,'Dodoma',[29,-12,41,-1],[35.74,-6.17],('Arusha',[36.68,-3.39]),('Dar es Salaam',[39.28,-6.79]),'Tanzania\'s official capital. Which pin?','Dodoma is Tanzania\'s official capital, but Dar es Salaam is far bigger.'),
P(5,'Yamoussoukro',[-8.6,4.3,-2.5,10.8],[-5.28,6.82],('Bouaké',[-5.03,7.69]),('Abidjan',[-4.01,5.36]),'Ivory Coast\'s capital. Good luck with this one.','Yamoussoukro\'s basilica is listed by Guinness as the world\'s largest church.'),
]
place('pins',pins,3)

# ---------- BORDERS ----------
B=lambda d,hl,opts,voice,fact:dict(d=d,opts=opts,prompt='Which country borders all three?',voice=voice,fact=fact,visual={'highlight':hl})
bor=[
B(1,['250','040','380'],('Switzerland','Slovenia','Germany'),'France, Austria and Italy. Who touches all three?','Switzerland has four official languages, including Romansh.'),
B(1,['056','528','250'],('Germany','Switzerland','Luxembourg'),'Belgium, the Netherlands, France. Who borders all three?','Germany shares land borders with nine different countries.'),
B(2,['032','068','076'],('Paraguay','Chile','Uruguay'),'Argentina, Bolivia and Brazil. Who\'s in the middle?','Paraguay and Bolivia are South America\'s only landlocked countries.'),
B(2,['348','804','100'],('Romania','Slovakia','Serbia'),'Hungary, Ukraine, Bulgaria. Which country touches all three?','Romania\'s Palace of the Parliament is the world\'s heaviest building.'),
B(3,['764','704','156'],('Laos','Myanmar','Cambodia'),'Thailand, Vietnam and China. Who borders the lot?','Laos is Southeast Asia\'s only landlocked country.'),
B(3,['818','434','148'],('Sudan','Niger','South Sudan'),'Egypt, Libya and Chad. Who borders all three?','Sudan has more pyramids than Egypt: over 200 of them.'),
B(4,['705','804','688'],('Hungary','Romania','Croatia'),'Slovenia, Ukraine and Serbia. One country touches all three.','Lake Hévíz in Hungary is the largest thermal lake you can swim in.'),
B(4,['686','012','384'],('Mali','Mauritania','Guinea'),'Senegal, Algeria, Ivory Coast. Who links them all?','Timbuktu in Mali holds hundreds of thousands of medieval manuscripts.'),
B(5,['004','156','860'],('Tajikistan','Turkmenistan','Kyrgyzstan'),'Afghanistan, China, Uzbekistan. Which stan borders all three?','Tajik is a form of Persian, unlike the Turkic languages next door.'),
B(5,['894','516','716'],('Botswana','Angola','South Africa'),'Zambia, Namibia, Zimbabwe. Who touches all three?','Botswana and Zambia share a border only about 150 metres long.'),
]
place('borders',bor,4)

# ---------- FLAG ----------
F=lambda d,iso2,opts,voice,fact,prompt='Whose flag is this?':dict(d=d,opts=opts,prompt=prompt,voice=voice,fact=fact,visual={'iso2':iso2})
flg=[
F(1,'jp',('Japan','Palau','Bangladesh'),'A red sun on white. Whose flag?','Japan\'s flag is officially called Nisshōki, the "sun-mark flag".'),
F(1,'ca',('Canada','Lebanon','Peru'),'Red, white and a leaf. Easy one.','Canada\'s maple leaf flag only became official in 1965.'),
F(1,'br',('Brazil','Portugal','Guyana'),'Green, gold and a starry globe. Whose?','The stars on Brazil\'s flag show the sky over Rio on 15 November 1889.'),
F(2,'ch',('Switzerland','Tonga','Denmark'),'A white cross on red. Careful now.','Switzerland and Vatican City have the only square national flags.','Whose square flag is this?'),
F(2,'np',('Nepal','Sri Lanka','Bhutan'),'Not even a rectangle. Whose flag?','Nepal\'s is the only national flag that isn\'t a rectangle.'),
F(2,'id',('Indonesia','Poland','Monaco'),'Red over white. Three suspects.','Indonesia and Monaco have the same flag; only the proportions differ.'),
F(3,'ci',('Ivory Coast','Italy','Ireland'),'Orange, white, green. Not who you think.','Ireland\'s flag is green-white-orange; Ivory Coast\'s is its mirror image.'),
F(3,'cy',('Cyprus','Greece','Malta'),'A map on a flag. Whose?','The copper-coloured island nods to Cyprus, which gave copper its name.'),
F(3,'mz',('Mozambique','Zimbabwe','Angola'),'A book, a hoe and a rifle. Whose?','Mozambique\'s is the only national flag featuring a modern rifle, an AK-47.'),
F(4,'td',('Chad','Andorra','Romania'),'Blue, yellow, red. Look very closely.','Chad\'s and Romania\'s flags differ only by a slightly darker shade of blue.'),
F(4,'lr',('Liberia','Togo','Malaysia'),'Stripes and a lone star. Whose flag?','Liberia\'s 11 stripes honour the signatories of its 1847 declaration of independence.'),
F(4,'mu',('Mauritius','Gabon','Seychelles'),'Four bright stripes. Which island nation?','Mauritius was the only home of the dodo, extinct by the late 1600s.'),
F(5,'tm',('Turkmenistan','Uzbekistan','Azerbaijan'),'Green with carpet patterns. Whose flag?','Turkmenistan\'s flag features five intricate traditional carpet patterns.'),
F(5,'dm',('Dominica','Saint Lucia','Grenada'),'A parrot in the middle. Whose flag?','Dominica\'s sisserou parrot makes it one of the very few flags using purple.'),
F(5,'ls',('Lesotho','Botswana','Eswatini'),'A hat on a flag. Whose?','The emblem on Lesotho\'s flag is a mokorotlo, a traditional Basotho hat.'),
]
place('flag',flg,5)

# ---------- RIVER ----------
R=lambda d,name,opts,voice,fact:dict(d=d,opts=opts,prompt='Name this river',voice=voice,fact=fact,visual={'name':name})
riv=[
R(1,'Nile',('Nile','Niger','Congo'),'Follow the blue line. Which river is it?','Ancient Egyptians built their calendar around the Nile\'s yearly flood.'),
R(1,'Mississippi',('Mississippi','Colorado','Missouri'),'Old Man River. Or is it?','The Missouri is actually slightly longer than the Mississippi.'),
R(2,'Danube',('Danube','Elbe','Rhine'),'A river that loves a waltz. Which one?','The Danube flows through ten countries, more than any other river.'),
R(2,'Volga',('Volga','Dnieper','Don'),'Europe\'s biggest. Name this river.','The Volga is Europe\'s longest river and ends in the landlocked Caspian Sea.'),
R(3,'Mekong',('Mekong','Yangtze','Irrawaddy'),'Southeast Asia\'s great river. Which?','The Mekong\'s Tonlé Sap tributary reverses its flow every rainy season.'),
R(3,'Zambezi',('Zambezi','Orange','Limpopo'),'Thundering waterfalls ahead. Which river?','The Zambezi plunges over Victoria Falls, the largest sheet of falling water.'),
R(4,'Orinoco',('Orinoco','Amazon','Magdalena'),'South America, but not the obvious one.','The Orinoco is linked to the Amazon basin by a natural canal, the Casiquiare.'),
R(5,'Murray',('Murray','Fitzroy','Darling'),'Down Under\'s big river. Which one?','The Murray is Australia\'s longest river, at about 2,500 km.'),
]
place('river',riv,6)

# ---------- CLASSIC ----------
C=lambda d,icon,prompt,opts,voice,fact:dict(d=d,opts=opts,prompt=prompt,voice=voice,fact=fact,visual={'icon':icon})
cls=[
C(1,'🦘','What is the capital of Australia?',('Canberra','Melbourne','Sydney'),'Australia\'s capital. Don\'t overthink it.','Canberra was designed by American architects Walter Burley Griffin and Marion Mahony.'),
C(1,'🌊','Which is the largest ocean?',('Pacific','Indian','Atlantic'),'Biggest ocean on the planet. Go.','The Pacific is larger than all of Earth\'s land area combined.'),
C(1,'🦙','Machu Picchu is in which country?',('Peru','Mexico','Bolivia'),'The famous Inca citadel. Where is it?','Machu Picchu sits at about 2,430 m and its walls were built without mortar.'),
C(2,'🏜️','What is the largest desert on Earth?',('Antarctica','Gobi','Sahara'),'The biggest desert of all. Think carefully.','Antarctica is the largest desert; the Sahara is only the largest hot one.'),
C(2,'🛶','Which country has the most lakes?',('Canada','Russia','Finland'),'Most lakes in the world. Which country?','Canada holds more lakes than the rest of the world combined.'),
C(2,'❄️','Lake Baikal is in which country?',('Russia','Kazakhstan','Mongolia'),'The world\'s deepest lake. Where is it?','Lake Baikal holds about a fifth of the world\'s unfrozen surface fresh water.'),
C(3,'🕐','Which country has the most time zones?',('France','USA','Russia'),'Most time zones of any country. Think big.','Thanks to its overseas territories, France spans 12 time zones.'),
C(3,'🗽','Which city is furthest south?',('New York','Barcelona','Rome'),'Three cities. Which one sits furthest south?','Rome is further north than New York; ocean currents keep Europe mild.'),
C(3,'🐪','Which is Africa\'s largest country?',('Algeria','Sudan','DR Congo'),'Africa\'s biggest country by area. Who?','Algeria became Africa\'s largest country when South Sudan split off in 2011.'),
C(4,'🦞','Which US state is closest to Africa?',('Maine','Massachusetts','Florida'),'Closest US state to Africa. It\'s not the obvious one.','Quoddy Head in Maine is the easternmost point of the contiguous US.'),
C(4,'🏛️','Ouagadougou is the capital of…?',('Burkina Faso','Niger','Mali'),'Say it with me: Wah-gah-doo-goo. Whose capital?','Burkina Faso means "land of upright people".'),
C(4,'🌴','The Darién Gap links Panama and…?',('Colombia','Venezuela','Costa Rica'),'A roadless jungle. Panama and which country?','The Darién Gap is the only break in the Pan-American Highway.'),
C(5,'🐢','Which sea has no coastline?',('Sargasso Sea','Coral Sea','Caspian Sea'),'A sea with no shore at all. Which one?','The Sargasso Sea is bounded only by ocean currents, not land.'),
C(5,'🏝️','Which country has the most islands?',('Sweden','Philippines','Indonesia'),'Most islands in the world. Brace yourself.','Sweden has about 267,000 islands; fewer than 1,000 are inhabited.'),
C(5,'🛰️','Point Nemo, Earth\'s remotest spot, is in…?',('Pacific Ocean','Indian Ocean','Southern Ocean'),'The most remote point at sea. Which ocean?','At Point Nemo the nearest humans are often astronauts on the ISS.'),
]
place('classic',cls,7)

# ---------- HIGHER ----------
H=lambda d,prompt,unit,o,v,voice,fact:dict(d=d,opts=o,prompt=prompt,voice=voice,fact=fact,visual={'unit':unit,'_vals':v})
hig=[
H(1,'Which mountain is tallest?','m',('Everest','Kilimanjaro','K2'),[8849,5895,8611],'Three giants. Which one is tallest?','Everest grows a few millimetres a year as India pushes into Asia.'),
H(1,'Which country is biggest?','km²',('Russia','China','Canada'),[17098246,9596961,9984670],'Biggest country by area. Easy money.','Russia\'s area is larger than the entire surface of Pluto.'),
H(2,'Which has the most people?','million',('India','USA','China'),[1451,345,1419],'Most populous country on Earth. Has it changed?','India overtook China as the world\'s most populous country in 2023.'),
H(2,'Which river is longest?','km',('Yangtze','Volga','Mekong'),[6300,3530,4350],'Longest river of these three. Go.','The Yangtze is the longest river flowing entirely within one country.'),
H(3,'Which has the most people?','million',('Nigeria','Egypt','Ethiopia'),[228,116,132],'Africa\'s most populous country. Which one?','Nigeria has more people than Russia.'),
H(3,'Which country is biggest?','km²',('Brazil','Argentina','Australia'),[8515767,2780400,7692024],'Biggest by area. Closer than you think.','Brazil is larger than the contiguous United States.'),
H(4,'Which island is biggest?','km²',('New Guinea','Madagascar','Borneo'),[785753,587041,743330],'Biggest island here. No Greenland allowed.','New Guinea is the world\'s second-largest island, after Greenland.'),
H(4,'Which lake is deepest?','m',('Baikal','Caspian Sea','Tanganyika'),[1642,1025,1470],'Deepest lake of the three. Dive in.','Lake Baikal is over 1.6 km deep and around 25 million years old.'),
H(4,'Which mountain is tallest?','m',('Aconcagua','Elbrus','Denali'),[6961,5642,6190],'Continental high points. Which is tallest?','Aconcagua is the highest mountain outside Asia.'),
H(5,'Which has the most people?','million',('Bangladesh','Japan','Russia'),[174,124,145],'Most people of these three. Prepare to be surprised.','Bangladesh fits more people than Russia into under 1% of Russia\'s area.'),
H(5,'Which country is biggest?','km²',('Algeria','Saudi Arabia','DR Congo'),[2381741,2149690,2344858],'Three huge countries. Which is the biggest?','Algeria is more than four times the size of mainland France.'),
H(5,'Which country is biggest?','km²',('Argentina','Mongolia','Kazakhstan'),[2780400,1564116,2724900],'Biggest by area. A real photo finish.','Kazakhstan is the world\'s largest landlocked country.'),
]
place('higher',hig,8)

json.dump(Q,open(OUT,'w'),ensure_ascii=False,indent=1)
print(len(Q))
