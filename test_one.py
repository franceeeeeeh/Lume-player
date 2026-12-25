from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
from pathlib import Path
from playwright.sync_api import sync_playwright
import json
Path("screens").mkdir(exist_ok=True)
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory='dist'))
Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=__import__('os').getenv('CHROME','/usr/bin/chromium'))
 p=b.new_page(locale="it-IT",viewport=dict(width=1080,height=680,device_scale_factor=1.25))
 p.goto('http://127.0.0.1:'+str(srv.server_port))
 p.set_default_timeout(4000)
 p.add_init_script("""localStorage.signalInstalled="1";window.isTauri=true;window.__TAURI_INTERNALS__={metadata:{currentWindow:{label:'main'}},transformCallback:()=>1,invoke:async(cmd,args)=>{if(cmd==='reset_access')sessionStorage.reset='yes';return ({versions:['0.2.2','2.13.1'],incoming:[],updates:'off',details:[290,1775000000],default_projects:'/Documenti/Lume/Projects'})[cmd]??null}}""")
 files=[dict(path='/Progetti/'+'Percorso lungo/'*7+x.name,doc=json.loads(x.read_text()),fav=i==0) for i,x in enumerate([Path('runtime/Orbit.lume')]*3)]
 for i,x in enumerate(files):
    title=["Atlante","Sintesi","Forma"][i];x["path"]="/Progetti/"+title+".lume";x["doc"]["title"]=title;x["doc"]["scenes"][0][0]=title;x["doc"]["assets"]["blu"]["color"]=["#fa9a70","#75aaff","#63d7af"][i]
 def btn(n):return p.get_by_role('button',name=n,exact=True)
 def shot(n):
    p.wait_for_timeout(330)
    p.screenshot(path='screens/'+n+'.png')
    assert p.evaluate("document.querySelector('header').scrollWidth<=innerWidth+1")
 def state():return p.evaluate('JSON.parse(localStorage.player2)')
 for theme,width in [('Carta',620),('Scuro',910),('Chiaro',1100)]:
    p.emulate_media(reduced_motion="reduce")
    p.set_viewport_size(dict(width=width,height=730))
    p.evaluate("a=>localStorage.player2=JSON.stringify(a)",dict(ready=True,folder='/Progetti',theme=theme,files=files,name='Test'))
    p.reload()
    btn('Lista').wait_for()
    shot('Raccolta'+theme)
    assert state()['schema']==2 and state()['files']==files
    btn('Dettagli').last.click()
    shot('Dettagli'+theme)
    btn('Chiudi dettagli').click()
    btn('Impostazioni').click()
    shot('Preferenze'+theme)
    btn('Chiudi').click()
 btn('Nuovo gruppo').click()
 p.locator('dialog input').fill('Incontri')
 btn('Conferma').click()
 def drag():p.locator('.project:not(.stack)').first.drag_to(p.locator('.stack .item').first)
 drag()
 p.reload()
 p.locator('.stack .item').first.click()
 assert p.locator('.project').count()==1
 btn('Togli dal gruppo').click()
 p.locator('.toolbar h2 button').click()
 drag()
 btn('Rinomina gruppo').click()
 p.locator('dialog input').fill('Idee')
 btn('Conferma').click()
 shot('Singolo')
 btn('Sciogli gruppo').click()
 btn('Sciogli').click()
 assert len(state()['files'])==3 and not state()['groups']
 p.locator('.project').first.drag_to(p.locator('.project').last)
 p.locator('dialog input').fill('Prove')
 btn('Conferma').click()
 assert sum(bool(x.get('group')) for x in state()['files'])==2
 shot('Gruppo')
 p.get_by_placeholder('Cerca').click()
 assert p.locator('.search input').evaluate('e=>getComputedStyle(e).outlineStyle==="none"&&getComputedStyle(e.parentElement).outlineStyle==="solid"')
 shot('Focus')
 btn('Lista').click()
 shot('Lista')
 btn('Impostazioni').click()
 btn('Manutenzione').click()
 btn('Ripristina tutte le impostazioni…').click()
 btn('Ripristina').click()
 p.get_by_placeholder('Il tuo nome').wait_for()
 assert p.evaluate("sessionStorage.reset==='yes'&&!localStorage.player2")
 print('PASS')
 b.close()
