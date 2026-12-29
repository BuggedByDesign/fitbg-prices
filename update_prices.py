import csv,datetime,io,json,os,re,sys,urllib.request,zipfile
# food: (category-free include regex, exclude regex)
F={'Кисело мляко 2%':(r'кис\w*\.? мляко.*\b2([.,]0)?\s?%',r'козе|овче|биволско|плод'),
'Прясно мляко 1.5%':(r'(прясно|пр\.) ?мляко.*1[.,]5\s?%',r'козе|какао|шоко'),
'Краве сирене':(r'краве сирене|сирене.*краве',r'топено|крема|козе|овче'),
'Кашкавал':(r'кашкавал',r'пане|топен|чипс|хапки|сандвич|пица'),
'Извара':(r'извара',r'десерт|баница|плод'),
'Яйца':(r'^(?!.*пъдпъд).*яйца',r'шоко|паста|спагети|юфка|майонез|киндер|великден|боя'),
'Пилешко филе (сурово)':(r'пил\w*\.? ?филе|филе от пил',r'пуш|шунка|пане|хапки|марин|нарязан|котк|куче'),
'Свинско месо (сурово)':(r'свинск\w* (плешка|бут|врат)',r'пуш|консерв|шунка|варен|печен|марин'),
'Кайма смес (сурова)':(r'\bкайма\b',r'веган|растител'),
'Риба тон в собствен сос':(r'тон.*собствен|риба тон.*с\.? ?с',r'котк|куче'),
'Боб (сух)':(r'\b(боб|фасул)\b',r'консерв|зелен|буркан|доматен|чорба|готов|стерил'),
'Леща (суха)':(r'\bлеща\b',r'консерв|буркан|супа|чорба|готов|стерил'),
'Ориз (суров)':(r'\bориз\b',r'мляко|напитка|вафл|бисквит|готов|оризов|храна|суши'),
'Овесени ядки':(r'овесени ядки',r'бисквит|напитка|бар'),
'Хляб бял':(r'хляб.*бял|бял.*хляб',r'сух'),
'Хляб пълнозърнест':(r'хляб.*пълнозърн|пълнозърн.*хляб',r'сух'),
'Картофи (сурови)':(r'картофи',r'чипс|пържен|замраз|пюре|сладки|салата|снакс|клинчета'),
'Домати':(r'^(?!.*(пюре|паста|сос|белени|консерв|кубчета|пасиран|passata|резан|нарязан)).*\bдомати\b',r'кетчуп|сок|сушен|чери|боб|риба|скумрия|чорба|супа'),
'Краставици':(r'краставици',r'консерв|кисели|стерил|буркан|мариновани|корниш|туршия'),
'Броколи':(r'броколи',r'супа|пюре|микс'),
'Ябълка':(r'\bябълки\b',r'сок|чипс|пюре|сушени|оцет|щрудел|чай'),
'Банан':(r'\bбанани\b',r'чипс|сушени|мляко|шоко'),
'Орехи':(r'орехови ядки|ядки орех|\bорехи\b',r'бисквит|шоко|локум|сладко'),
'Олио / зехтин':(r'слънчогледово олио|олио слънчогл',r'риба|тон|майонез'),
}
F['Луканка']=('\\bлуканка','пица|сандвич')
F['Шунка']=('\\bшунка','пица|сандвич|паста')
F['Кренвирши']=('кренвирш','тесто|баничка')
F['Скумрия']=('скумрия','консерв|сос|салата|пушен')
F['Кисело мляко 3.6%']=('кис\\w*\\.? мляко.*3[.,]6\\s?%','козе|овче|биволско|плод')
F['Айрян']=('\\bайрян','плод')
F['Краве масло']=('краве масло','бисквит')
F['Макарони (сухи)']=('\\bмакарони|\\bспагети','сос|готов|болонезе')
F['Лютеница']=('лютеница','чипс')
F['Моркови']=('\\bморкови\\b','сок|консерв|бебе|грах|салата|картоф|сьомга')
F['Лук']=('^лук\\b|кромид','чеснов|зелен')
F['Чушки']=('^(пресни )?(чушки|пипер)\\b.*кг','печен|консерв|пълнен|лют|черен|червен пипер мл')
F['Портокал']=('\\bпортокали\\b','сок|нектар|напитка')
F['Боза']=('\\bбоза\\b','бонбон')
F['Мед']=('^(пчелен )?мед\\b|пчелен мед','бисквит|медальон')
F['Захар']=('^(бяла )?(кристална )?захар\\b|захар бяла','пудра|ванил|кафява|заместител')
def grams(n):
    n=n.lower().replace(',','.')
    m=re.search(r'(\d+)\s*[xх]\s*(\d+(\.\d+)?)\s*(кг|гр|г|мл|л)\b',n)
    mult=1
    if m: mult=int(m[1]); v=float(m[2]); u=m[4]
    else:
        m=re.search(r'(\d+(\.\d+)?)\s*(кг|гр|г|мл|л)(?![а-я])',n)
        if not m: return 1000 if re.search(r'\bкг\b|/кг| кг$',n) else None
        v=float(m[1]); u=m[3]
    return mult*v*(1000 if u in('кг','л') else 1)
def eggs(n):
    m=re.search(r'(\d+)\s*(бр)',n.lower()); return int(m[1])*55 if m else None
T={'04279': 'Благоевград', '07079': 'Бургас', '10135': 'Варна', '10447': 'Велико Търново', '10971': 'Видин', '12259': 'Враца', '14218': 'Габрово', '72624': 'Добрич', '40909': 'Кърджали', '41112': 'Кюстендил', '43952': 'Ловеч', '48489': 'Монтана', '55155': 'Пазарджик', '55871': 'Перник', '56722': 'Плевен', '56784': 'Пловдив', '61710': 'Разград', '63427': 'Русе', '66425': 'Силистра', '67338': 'Сливен', '67653': 'Смолян', '68134': 'София', '68850': 'Стара Загора', '73626': 'Търговище', '77195': 'Хасково', '83510': 'Шумен', '87374': 'Ямбол'}

def download():
    # Днешният файл се появява след полунощ; ако го няма, пробваме предишните
    for back in range(4):
        day=str(datetime.date.today()-datetime.timedelta(days=back))
        url=f'https://kolkostruva.bg/opendata_files/{day}.zip'
        try:
            req=urllib.request.Request(url,headers={'User-Agent':'FitBG price updater'})
            data=urllib.request.urlopen(req,timeout=120).read()
            zipfile.ZipFile(io.BytesIO(data))
            return day,data
        except Exception as e:
            print(day,e)
    sys.exit('No price file found')

day,data=download()
z=zipfile.ZipFile(io.BytesIO(data))
out={};found=set()
for info in z.infolist():
    f=info.filename
    if not info.flag_bits & 0x800:
        try: f=f.encode('cp437').decode('utf-8')
        except UnicodeError: pass
    chain='Lidl' if 'Лидл' in f else 'Billa' if 'Билла' in f else 'Kaufland' if 'Кауфланд_България' in f else None
    if not chain: continue
    found.add(chain)
    for r in list(csv.reader(io.TextIOWrapper(z.open(info),encoding='utf-8-sig')))[1:]:
        town,store,name,code,cat,reg,promo=r
        low=name.lower()
        if re.search(r'пюре|бебе|bebelan|hipp|гулаш|около|\bок\.|\d ?м\+|тенекия|/ ?\d+ ?кг',low): continue
        for food,(inc,exc) in F.items():
            if re.search(inc,low) and not re.search(exc,low):
                g=eggs(low) if food=='Яйца' else grams(low)
                if chain=='Billa':
                    if low.strip() in ('картофи','банани','моркови','краставици','ябълки','портокали','лук','домати','лук кромид','краставици късоплодни'): g=1000
                    if food=='Яйца':
                        m=re.search(r'яйца [sml]{1,2}(\d+)',low)
                        if m: g=int(m[1])*55
                try: p=float(promo or reg)
                except: continue
                if not g or g<80 or g>2500 or p<=0: continue
                k=(town,chain,food); kg=p/g*1000
                if k not in out or kg<out[k][0]: out[k]=(round(kg,2),name,p)
json.dump([[*k,*v] for k,v in out.items()],open('/tmp/out.json','w'),ensure_ascii=False)


P={n:{} for n in T.values()}
for (t,c,food),v in out.items():
    if t in T: P[T[t]].setdefault(food,{})[c]=[v[0],v[1]]
if not found: sys.exit('No chain files in the ZIP')

# Ако някоя верига липсва днес, пазим старите ѝ цени
if os.path.exists('prices.json'):
    old=json.load(open('prices.json',encoding='utf-8'))['prices']
    for chain in {'Lidl','Billa','Kaufland'}-found:
        for town,foods in old.items():
            for food,chains in foods.items():
                if chain in chains and town in P: P[town].setdefault(food,{})[chain]=chains[chain]

json.dump({'date':day,'prices':P},open('prices.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print('OK',day,sorted(found))
