"""Browsertest af Blå bog-værksted. Kræver Python-pakken playwright og Chrome. Kør: python3 tests/test.py"""
from playwright.sync_api import sync_playwright
import tempfile,pathlib,json
APP=(pathlib.Path(__file__).parent.parent/'index.html').as_uri(); O=tempfile.mkdtemp()+'/'
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome'); c=b.new_context(viewport={'width':1300,'height':1000}); g=c.new_page(); err=[]
    g.on('pageerror',lambda e:err.append(str(e))); g.on('console',lambda m:m.type=='error' and err.append(m.text))
    def gem(e,n):
        with g.expect_download() as d: g.click(f'[data-gem={e}]')
        d.value.save_as(O+n); return d.value.suggested_filename
    klar=lambda:g.wait_for_selector('body[data-klar]',state='attached')
    T=lambda:g.inner_text('#paper'); S=lambda x:g.evaluate('s.'+x)
    g.goto(APP); klar(); g.screenshot(path=O+'tom.png'); assert g.is_disabled('#export') and g.evaluate("!tegnAlt().t.includes('Vælg foto')")
    # testfoto med fire farvede felter, liggende
    g.evaluate("""()=>{let c=document.createElement('canvas');c.width=1200;c.height=800;let x=c.getContext('2d');['#ff0000','#00ff00','#0000ff','#ffff00'].forEach((f,i)=>{x.fillStyle=f;x.fillRect(i%2*600,(i>>1)*400,600,400)});window.D=c.toDataURL('image/png')}""")
    import base64; pathlib.Path(O,'foto.png').write_bytes(base64.b64decode(g.evaluate('D').split(',')[1]))
    g.fill('[data-s=navn]','Karen Prøve'); g.set_input_files('#fotofil',O+'foto.png'); g.wait_for_selector('#paper image')
    assert 'mangler kredit' in g.inner_text('#status'); g.fill('[data-s=fkredit]','Foto: Prøve'); assert 'mangler' not in g.inner_text('#status') and 'Foto: Prøve' in T()
    # farven i et punkt af det udsnit, læseren får
    PX="""async([x,y])=>{let i=new Image();i.src=document.querySelector('#paper image').getAttribute('href');await i.decode();let c=document.createElement('canvas');c.width=i.width;c.height=i.height;let k=c.getContext('2d');k.drawImage(i,0,0);return[...k.getImageData(x*(i.width-1)|0,y*(i.height-1)|0,1,1).data].slice(0,3).map(v=>v>128?1:0).join('')}"""
    assert g.evaluate(PX,[.05,.05])=='100' and g.evaluate(PX,[.95,.05])=='010'
    # træk mod højre: udsnittet flytter til venstre side. Kan fortrydes
    r=g.locator('#paper image').bounding_box(); g.mouse.move(r['x']+20,r['y']+60); g.mouse.down(); g.mouse.move(r['x']+400,r['y']+60,steps=4); g.mouse.up()
    assert S('fx')==0 and g.evaluate(PX,[.8,.05])=='100'; g.click('#undo'); assert S('fx')==.5; g.click('#redo')
    g.check('[data-s=fsh]'); assert g.evaluate(PX,[.5,.1]) in('000','111'); g.uncheck('[data-s=fsh]')
    # udsnittet passer til formen, og fotoet i koden er kun udsnittet
    for f,h in dict(staaende=1.25,kvadrat=1,rund=1,liggende=2/3).items():
        g.select_option('[data-s=fform]',f); r=g.evaluate("(()=>{let i=document.querySelector('#paper image');return i.getAttribute('height')/i.getAttribute('width')})()"); assert abs(r-h)<.01
    assert g.evaluate("tegnAlt().t.length")<120000
    # fotoet er der efter genindlæsning og kan fjernes
    g.reload(); klar(); assert g.locator('#paper image').count()==1; g.click('#fjernfoto'); assert g.locator('#paper image').count()==0; g.click('#undo'); assert g.locator('#paper image').count()==1
    # foto til og fra: hele hovedet får pladsen, intet ligger i koden, og udsnittet huskes
    g.evaluate("()=>{s.fz=2;sync();commit()}"); g.click('[data-foto="0"]'); assert g.is_hidden('#fotofelt') and g.is_hidden('#ffplads') and g.locator('#paper image,#paper [data-vaelgfoto]').count()==0 and 'data:image' not in g.evaluate('skærm()+iframe()') and 'mangler' not in g.inner_text('#status')
    g.reload(); klar(); assert not S('visfoto'); g.screenshot(path=O+'uden.png'); g.click('[data-foto="1"]'); assert g.locator('#paper image').count()==1 and S('fz')==2
    assert g.evaluate("[{fplads:'ingen'},{},{visfoto:false}].map(x=>tjek({v:1,punkter:[],...x}).visfoto)")==[False,True,False]
    # et indsat (kopieret) billede og en fil, der ikke er et billede
    g.evaluate("""async()=>{let d=new DataTransfer(),c=document.createElement('canvas');c.width=c.height=200;d.items.add(new File([await new Promise(r=>c.toBlob(r))],'x.png',{type:'image/png'}));dispatchEvent(new ClipboardEvent('paste',{clipboardData:d}))}"""); g.wait_for_function("s.fkredit===''"); assert '200 x 200' in g.inner_text('#msg')
    pathlib.Path(O,'x.jpg').write_text('ikke et billede'); før=S('foto'); g.set_input_files('#fotofil',O+'x.jpg'); g.wait_for_function("document.querySelector('#msg').innerText.includes('kan ikke læses')"); assert S('foto')==før
    # alder
    A=lambda t:g.evaluate("t=>alder(t,new Date(2026,11,29))",t)
    assert [A(x) for x in('29. december 1975','30. december 1975','1/2-1980','1.2.1980','31. februar 1980','1975','12. marts 1975 i Næstved')]==[51,50,46,46,None,None,51]
    g.fill('#punkter>li[data-n="0"] textarea','1. januar 1970 (12 år)'); g.click('.alder'); assert '(12 år)' not in S('punkter[0].t') and ' år)' in S('punkter[0].t') and g.locator('.alder').count()==0
    # årstal
    R=g.evaluate("t=>rækker(t)","2015-2019: A\n2015 – 2019 B\n2015: C\n2015-: D\n2015- E\nSiden 2020: F\n2015-nu: G\n2015 - H\nLærer i 2015\n20155 biler\n2015-2016")
    assert R==[['2015-2019','A'],['2015-2019','B'],['2015','C'],['2015-','D'],['2015-','E'],['Siden 2020','F'],['2015-','G'],['2015','H'],['','Lærer i 2015'],['','20155 biler'],['2015-2016','']],R
    # indsæt fra tekst
    L=g.evaluate("t=>læs(t)","Blå bog\nBent Prøve\nBorgmester\nFødt: 12. marts 1975\nKarriere:\n2003-2015: Lærer\n2015: Skoleleder\nTillidshverv:\n- Formand\n- Kasserer\nCitat: \"Vi går kl. 14:30\"")
    assert (L['navn'],L['titel'])==('Bent Prøve','Borgmester') and [(q['n'],q['y'],q['i']) for q in L['punkter']]==[('Født','tekst','kage'),('Karriere','aar','job'),('Tillidshverv','liste','valg'),('','citat','tale')],L
    g.click('#reset'); g.click('#ind'); g.fill('#indtekst',"Bent Prøve\nBorgmester\nBopæl: Faxe"); g.click('#indok'); assert S('navn')=='Bent Prøve' and 'Faxe' in T()
    # tilføj, flyt, fjern alle
    g.click('[data-ny="Citat"]'); g.keyboard.type('Hej'); assert '”Hej”' in T() and g.locator('[data-ny="Citat"]').count()==0
    while g.locator('#punkter>li').count(): g.click('#punkter>li [data-a=fjern]')
    assert 'Bent' in T() and g.locator('[data-ny]').count()==11
    # eksempel i alle former
    g.click('#reset'); g.click('#eks'); g.wait_for_selector('#paper image'); g.screenshot(path=O+'app.png',full_page=True)
    for bredde,retning in(('smal','lodret'),('bred','lodret'),('bred','vandret')):
        g.click(f'[data-r={retning}]'); retning=='lodret' and g.select_option('[data-s=bredde]',bredde); n=bredde if retning=='lodret' else retning
        for form in('staaende','rund','liggende'):
            g.select_option('[data-s=fform]',form)
            for pl in('venstre','hoejre','stort'): g.select_option('[data-s=fplads]',pl); (form,pl) in(('staaende','venstre'),('rund','hoejre'),('staaende','stort'),('liggende','stort')) and gem('png',f'{n}-{form}-{pl}.png')
        g.select_option('[data-s=fplads]','venstre'); g.select_option('[data-s=fform]','rund'); print(gem('pdf',n+'.pdf'))
        g.select_option('[data-s=fform]','staaende')
    gem('html','v.html'); gem('svg','v.svg'); gem('json','p.json')
    # embed-koder
    g.click('#export'); codes=[]
    for i in '0123': g.select_option('#format',i); codes.append(g.input_value('#code'))
    g.click('#copy'); g.wait_for_timeout(200); g.screenshot(path=O+'modal.png'); g.click('#close'); assert '<script' not in ''.join(codes); print('kB',[len(x)//1024 for x in codes])
    pathlib.Path(O,'embed.html').write_text('<!doctype html><meta charset="utf-8"><body style="margin:0">'+codes[0]); h=c.new_page()
    for w in(375,598,700,900):
        h.set_viewport_size({'width':w,'height':1400}); h.goto(pathlib.Path(O,'embed.html').as_uri()); h.wait_for_timeout(200)
        d=h.frames[1].evaluate('[document.documentElement.scrollHeight,innerHeight,[...document.querySelectorAll("body>div>svg")].findIndex(e=>getComputedStyle(e).display!=="none")]'); assert abs(d[0]-d[1])<=2 and d[2]==(1 if w<600 else 0),(w,d)
        if w in(375,900): h.screenshot(path=O+f'embed{w}.png')
    h.close()
    # foto fra URL: en server, der lader appen læse fotoet, og en, der ikke gør
    png=pathlib.Path(O,'foto.png').read_bytes()
    c.route('https://foto.test/**',lambda r:r.fulfill(status=404) if 'findes-ikke' in r.request.url else r.abort() if 'lukket' in r.request.url and r.request.headers.get('origin') else r.fulfill(body=png,content_type='image/png',headers={'Access-Control-Allow-Origin':'*'}))
    def hent(u): g.fill('#fotourl',u); g.click('#henturl'); g.wait_for_function("!document.querySelector('#henturl').disabled")
    def kode(i):
        g.click('#export'); g.select_option('#format',str(i)); k,t=g.input_value('#code'),g.inner_text('#info'); g.click('#close'); return k,t
    før=S('foto')
    for u in('http://foto.test/a.png','javascript:alert(1)','foto.jpg'): hent(u); assert S('foto')==før and 'https://' in g.inner_text('#msg')
    err.clear(); hent('https://foto.test/findes-ikke.png'); assert S('foto')==før and 'kan ikke hentes' in g.inner_text('#msg'); err.clear()
    hent('https://foto.test/aaben.png?a=1&b="2'); assert S('flink') and g.evaluate('foto().ren'); k,t=kode(1); assert 'data:image' not in k and 'foto.test/aaben.png?a=1&amp;b=%222' in k and 'Fotoet hentes fra foto.test' in t and len(k)<25000,len(k)
    gem('png','url.png'); gem('pdf','url.pdf')
    # linket og indlagt foto viser samme udsnit. Uden sandbox, for Playwright kan ikke svare for foto.test inde i en
    h=c.new_page(); h.on('crash',lambda _:print('FANEN GIK NED')); h.set_viewport_size({'width':960,'height':900})
    from PIL import Image,ImageChops; import io
    def foto_af(k): pathlib.Path(O,'k.html').write_text('<!doctype html><meta charset="utf-8"><body style="margin:0">'+k); h.goto(pathlib.Path(O,'k.html').as_uri()); h.wait_for_timeout(300); return Image.open(io.BytesIO(h.screenshot(clip={'x':30,'y':30,'width':300,'height':320}))).convert('RGB')
    for form in('staaende','rund','liggende'):
        for sh in(False,True):
            g.select_option('[data-s=fform]',form); g.evaluate("sh=>{Object.assign(s,{fz:1.4,fx:.2,fy:.7,fsh:sh,flink:true,retning:'vandret'});sync();commit()}",sh); a=foto_af(kode(2)[0]); i=foto_af(kode(0)[0].replace('sandbox=""','')); g.uncheck('[data-s=flink]'); l,t=kode(2); assert 'data:image' in l and 'foto.test' not in l; e=foto_af(l)
            for x in(a,i):
                d=ImageChops.difference(x,e).convert('L').histogram(); n=sum(d[60:]); assert n<900,(form,sh,n)
    a.save(O+'link.png'); h.close()
    g.evaluate("()=>{s.fsh=false;sync();commit()}"); hent('https://foto.test/lukket.png'); assert not g.evaluate('foto().ren') and g.is_disabled('[data-s=flink]') and 'PNG' in g.inner_text('#msg')
    g.select_option('[data-s=fform]','staaende'); g.locator('#paper svg svg').scroll_into_view_if_needed(); R=g.locator('#paper svg svg').bounding_box(); g.mouse.move(R['x']+R['width']/2,R['y']+60); g.mouse.down(); g.mouse.move(R['x']+900,R['y']+60,steps=4); g.mouse.up(); assert S('fx')==0
    g.click('[data-gem=png]'); assert 'kan ikke komme med' in g.inner_text('#msg'); gem('json','u.json'); g.reload(); klar(); assert g.locator('#paper image').count()==1
    g.click('#reset'); g.set_input_files('#file',O+'u.json'); g.wait_for_selector('#paper image'); assert S('furl')=='https://foto.test/lukket.png' and S('flink')
    g.set_input_files('#fotofil',O+'foto.png'); g.wait_for_function("s.furl===''"); assert not S('flink') and g.is_hidden('#fflink')
    # projektfil med foto
    g.click('#reset'); assert S('foto')==''; g.set_input_files('#file',O+'p.json'); g.wait_for_selector('#paper image'); assert S('navn')=='Karen Eksempel' and S('retning')=='vandret'
    d=json.load(open(O+'p.json')); d['foto']='javascript:alert(1)'; d['data']['punkter'][0].update(i='__proto__',y='<b>'); d['data']['fz']=99; json.dump(d,open(O+'q.json','w')); g.set_input_files('#file',O+'q.json'); g.wait_for_function("s.foto===''"); assert S('punkter[0].i')=='punkt' and S('punkter[0].y')=='tekst' and S('fz')==4
    # intet løber ud over kanten med lange ord, og alle symboler virker i PDF
    g.click('#undo')
    g.evaluate("""()=>{let K=Object.keys(IKON),L='Speciallægepraksisplanlægningsstabilisering';Object.assign(s,{navn:'Bartholomæus-Christoffersen '+L,titel:'Formand for '+L,intro:'En lang tekst om personen & <mere>. '.repeat(6),maerkat:'Blå bog om en meget lang titel',fkredit:'Foto: '+L,kilde:'Kilde: Fødevarestyrelsen & Næstved Kommune, Faxe Kommune og Slagelse'});
      s.punkter=K.slice(0,20).map((k,i)=>({i:k,n:i%5?L+' '+k:'',y:Object.keys(TYPER)[i%4],t:'Siden 2015: '+L+' og en del mere tekst\\n2015-2019: Kort\\nUden årstal'}));sync();commit()}""")
    for fo in('smal','bred','vandret'):
        for pl in('venstre','hoejre','stort','ingen'):
            g.evaluate("p=>{s.visfoto=p!=='ingen';if(s.visfoto)s.fplads=p}",pl)
            bad=g.evaluate("""fo=>{let d=document.createElement('div'),w=FORM[fo].w;d.style.width=w+'px';d.innerHTML=tegnAlt(fo).t;document.body.append(d);let o=d.getBoundingClientRect(),T=[...d.querySelectorAll('text')].map(t=>[t.textContent,t.getBoundingClientRect()]),r=T.filter(([t,b])=>b.x-o.x<38||b.right-o.x>w-38||b.bottom>o.bottom).map(x=>x[0]);
            for(let i=0;i<T.length;i++)for(let j=0;j<i;j++){let a=T[i][1],b=T[j][1];if(Math.min(a.right,b.right)-Math.max(a.x,b.x)>1&&Math.min(a.bottom,b.bottom)-Math.max(a.y,b.y)>5)r.push('OVERLAP '+T[i][0]+' / '+T[j][0])}d.remove();return r}""",fo); assert not bad,(fo,pl,bad[:4])
    g.evaluate("()=>{s.visfoto=true;s.punkter=Object.keys(IKON).slice(8).map(k=>({i:k,n:IKON[k][0],y:'tekst',t:'Tekst'}));sync();commit()}"); g.select_option('[data-s=fplads]','venstre'); gem('pdf','ikoner.pdf'); gem('png','ikoner.png')
    m=b.new_page(viewport={'width':375,'height':800}); m.goto(APP); m.wait_for_selector('body[data-klar]',state='attached'); m.click('#eks'); m.wait_for_selector('#paper image'); m.screenshot(path=O+'mobilapp.png',full_page=True); assert m.evaluate('document.documentElement.scrollWidth')<=375
    err=[e for e in err if 'net::ERR_FAILED' not in e] # den lukkede server ovenfor
    assert not err,err; b.close(); print('Alle test bestået. Filer:',O)
