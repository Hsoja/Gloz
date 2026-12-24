"""Browser checks for the static demo: flows, layout, hostile input and accessibility.

Run after `python demo/build.py`:  python demo/tests/browser_check.py
"""

import functools
import http.server
import json
import re
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
DIST = HERE.parent / "dist"
AXE = (HERE / "node_modules" / "axe-core" / "axe.min.js").read_text(encoding="utf-8")
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(DIST));H.func.log_message=lambda *a:None
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=s.serve_forever,daemon=True).start()
B=f'http://127.0.0.1:{s.server_port}/';res=[]
def ok(n,c,x=''): res.append(bool(c)); c or print('FAIL',n,x)
BAD = re.compile(r'\bcasas?\b|\bcompr(a|ar|as)\b|\bventa\b|hipoteca|enganche',re.I)
with sync_playwright() as p:
    b=p.chromium.launch()
    for w,h in ((390,664),(390,844),(768,1024),(1280,900)):
        ctx=b.new_context(viewport={'width':w,'height':h},reduced_motion='reduce');g=ctx.new_page();errs=[];ext=[];dialogs=[]
        g.on('console',lambda m:errs.append(m.text) if m.type in('error','warning') else None);g.on('pageerror',lambda e:errs.append(str(e)))
        g.on('request',lambda r:None if r.url.startswith(B) else ext.append(r.url));g.on('dialog',lambda d:(dialogs.append(1),d.dismiss()))
        T=f'{w}x{h}';t=lambda s:g.inner_text(s)
        over=lambda n:ok(f'{T} {n} sin scroll horizontal',g.evaluate('document.documentElement.scrollWidth<=innerWidth'))
        words=lambda n:ok(f'{T} {n} sin palabras de compraventa',not BAD.search(g.evaluate("document.body.textContent+document.title+[...document.querySelectorAll('[aria-label],[alt],[placeholder],meta[content]')].map(e=>(e.getAttribute('aria-label')||'')+' '+(e.alt||'')+' '+(e.placeholder||'')+' '+(e.getAttribute('content')||'')).join(' ')")))
        g.goto(B+'index.html');g.wait_for_selector('.home-card')
        ok(f'{T} título',t('h1.display')=='Rentar sin sorpresas.' and g.title()=='Depas en renta | Gloz demo')
        m=g.locator('.modes').bounding_box();ok(f'{T} modos visibles sin scroll',m['y']+m['height']<=h,m)
        ok(f'{T} sin Comprar',g.locator('#f-deal').count()==0)
        ok(f'{T} 9 depas',t('#count')=='9 depas',t('#count'))
        ok(f'{T} rentas al mes',all(x.endswith('/ mes') for x in g.locator('.home-card .price').all_inner_texts()))
        y=g.locator('.home-card').first.bounding_box()['y'];print(T,'primera tarjeta en y=',round(y));ok(f'{T} primera tarjeta asoma',y<h,y)
        over('inicio');words('inicio')
        g.select_option('#f-city','Toronto');ok(f'{T} contador ciudad',t('#count')=='3 depas en Toronto',t('#count'))
        ok(f'{T} filtros plegados',not g.is_visible('#sheet'));g.click('#open-filters');ok(f'{T} filtros abren',g.is_visible('#sheet'))
        g.click('#sheet .chip:has(input[name=pets])');g.click('#sheet .chip:has(input[name=beds][value="1"])')
        if w<761: g.click('#close-filters');g.wait_for_timeout(300);ok(f'{T} panel cierra',not g.is_visible('#sheet'))
        chips=g.locator('.active-chip');ok(f'{T} chips',chips.all_inner_texts()==['Toronto ×','1+ recámaras ×','Mascotas ×'],chips.all_inner_texts())
        ok(f'{T} contador filtrado',t('#count')=='1 depa en Toronto',t('#count'))
        g.click('#mode-owner');ok(f'{T} modo dueño',g.is_visible('#wizard') and not g.is_visible('#filters') and not g.is_visible('#comparar') and g.get_attribute('#mode-owner','aria-pressed')=='true')
        over('dueño');words('dueño');g.fill('#w-sqm','60');[g.click('#next') for _ in range(4)];ok(f'{T} simulador y cuentas',g.is_visible('#preview img') and 'Ingreso neto' in t('#estimate'));words('vista previa')
        g.focus('#mode-search');g.keyboard.press('Enter');ok(f'{T} filtros se conservan',t('#count')=='1 depa en Toronto' and chips.count()==3)
        g.click('.demo-nav >> text=Publicar depa');ok(f'{T} nav publicar',g.is_visible('#wizard') and g.input_value('#w-sqm')=='60')
        g.click('.demo-nav >> text=Comparar');ok(f'{T} nav comparar',g.is_visible('#comparar') and chips.count()==3)
        g.click('.demo-nav >> text=Depas');ok(f'{T} nav depas conserva',t('#count')=='1 depa en Toronto')
        chips.filter(has_text='Mascotas').click();ok(f'{T} quitar mascotas',t('#count')=='3 depas en Toronto' and not g.is_checked('input[name=pets]'))
        chips.filter(has_text='recámaras').press('Enter');chips.filter(has_text='Toronto').click();ok(f'{T} quitar todo',t('#count')=='9 depas' and chips.count()==0 and g.input_value('#f-city')=='')
        g.fill('#f-q','<img src=x onerror=alert(1)>');ok(f'{T} XSS',t('#count')=='0 depas' and g.is_visible('#empty') and not dialogs and g.locator('#active-filters img').count()==0)
        chips.first.click();g.select_option('#f-maxPrice','3000');ok(f'{T} renta máx',t('#count')=='4 depas' and chips.first.inner_text()=='Hasta $3,000 ×',t('#count'));chips.first.click()
        ok(f'{T} comparador vacío',g.is_visible('#nothing'))
        btn=g.locator('.home-card .btn')
        for i in range(3): btn.nth(i).click()
        ok(f'{T} comparador 3',g.locator('#table thead th').count()==4);over('con comparador')
        g.goto(B+'index.html');g.wait_for_selector('.home-card')
        if not g.is_visible('#sheet'): g.click('#open-filters')
        g.click('#sheet .chip:has(input[name=beds][value="2"])')
        if w<761: g.click('#close-filters')
        before=t('#count');g.fill('#f-q','mi nombre');g.fill('#f-q','')
        g.click('.home-card h3 a >> nth=0');g.click('.back-link');g.wait_for_selector('.home-card')
        ok(f'{T} filtros al volver',t('#count')==before!='9 depas',(before,t('#count')))
        g.fill('#f-q','mi nombre');kept=g.evaluate('JSON.stringify(localStorage)+JSON.stringify(sessionStorage)')
        ok(f'{T} texto libre no se guarda','mi nombre' not in kept and not g.evaluate('document.cookie'),kept)
        g.evaluate("sessionStorage.setItem('gloz-demo-filters',JSON.stringify({city:'<img>',beds:'99'}))")
        g.goto(B+'index.html');g.wait_for_selector('.home-card')
        ok(f'{T} almacenamiento alterado',t('#count')=='9 depas',t('#count'))
        for i in range(3): g.locator('.home-card .btn[aria-pressed=false]').first.click() if g.locator('.home-card .btn[aria-pressed=true]').count()<3 else None
        btn=g.locator('.home-card .btn')
        g.click('#tray a');g.wait_for_timeout(200);ok(f'{T} ver comparación baja',g.locator('#comparar').bounding_box()['y']<h/2)
        g.click('#table thead button >> nth=0');ok(f'{T} quitar repinta',g.locator('#table thead th').count()==3 and btn.nth(0).inner_text()=='Comparar')
        g.click('#clear');ok(f'{T} vaciar repinta',g.is_visible('#nothing') and g.locator('.home-card .btn[aria-pressed=true]').count()==0)
        g.select_option('#add','heritage-manor');ok(f'{T} agregar',g.locator('#table thead th').count()==2)
        ok(f'{T} total en tarjeta',g.locator('.home-card .total-cost').count()==9 and 'CAD' in t('#results-head'))
        ok(f'{T} mapa según pantalla',g.is_visible('#map')==(w>960))
        g.click('#map-box summary') if w<961 else None
        g.click('.pin >> nth=1');ok(f'{T} pin',g.locator('.home-card.is-active').count()==1)
        links=g.evaluate("[...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href'))")
        for l in sorted(set(links)):
            if l.startswith('#'): ok(f'{T} ancla {l}',g.locator(l).count()==1)
            elif not l.startswith('http'):
                path=l.split('?')[0].split('#')[0];ok(f'{T} enlace {l}',(DIST/path).is_file())
        ids=g.evaluate('GLOZ_HOMES.map(h=>h.id)')
        for i in ids:
            g.goto(B+'home.html?id='+i)
            ok(f'{T} detalle {i}',t('#price').endswith('/ mes') and 'Total:' in t('#total') and g.locator('#rules li').count()==4 and g.locator('#payment').count()==0);words(i);over(i)
        g.click('#visit-open');g.click('#visit button[type=submit]');ok(f'{T} visita',t('#visit-text').startswith('Visita simulada'))
        g.click('.demo-nav >> text=Publicar depa');g.wait_for_selector('#wizard');ok(f'{T} publicar desde detalle',g.is_visible('#wizard'))
        g.goto(B+'compare.html?home=gallery-loft&home=skyline-tower');ok(f'{T} compare.html',g.locator('#table thead th').count()==3);words('compare');over('compare')
        g.goto(B+'agents.html');words('agentes');over('agentes')
        g.goto(B+'index.html?deal=sale&city=Guelph#comparar');g.wait_for_selector('.home-card');ok(f'{T} enlace viejo',t('#count')=='2 depas en Guelph')
        ok(f'{T} consola',not errs,errs);ok(f'{T} sin externas',not ext,ext)
        ctx.close()
    for query in ('maxPrice=-3', 'maxPrice=abc', 'maxPrice=1e99', 'q=%3Cscript%3Ealert(1)%3C/script%3E', 'city=%3Cimg%3E'):
        page = b.new_page()
        dialogs = []
        page.on('dialog', lambda d: (dialogs.append(1), d.dismiss()))
        page.goto(B + 'index.html?' + query)
        page.wait_for_selector('#count')
        ok(f'URL hostil {query}', not dialogs and page.locator('#active-filters img').count() == 0)
        page.close()
    for width in (1280, 390):
        page = b.new_page(viewport={'width': width, 'height': 844}, reduced_motion='reduce')
        for path in ('index.html', 'home.html?id=cedar-townhouse', 'compare.html?home=cedar-townhouse&home=gallery-loft',
                     'agents.html', 'index.html#publicar'):
            page.goto(B + path)
            page.evaluate(AXE)
            found = page.evaluate("axe.run(document,{runOnly:['wcag2a','wcag2aa','wcag21aa','best-practice']})")['violations']
            ok(f'axe {width} {path}', not found, [(v['id'], [n['target'] for n in v['nodes']][:3]) for v in found])
        page.goto(B + 'index.html')
        page.click('#open-filters')
        page.wait_for_timeout(400)
        page.evaluate(AXE)
        found = page.evaluate('axe.run()')['violations']
        ok(f'axe {width} filtros', not found, [(v['id'], [n['target'] for n in v['nodes']][:3]) for v in found])
        page.close()
    b.close()
print(sum(res),'/',len(res))
sys.exit(0 if all(res) else 1)
