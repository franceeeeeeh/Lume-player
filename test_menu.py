from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import os
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory='dist'))
Thread(target=server.serve_forever,daemon=True).start()
os.makedirs('screens',exist_ok=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME','/usr/bin/chromium'))
 p=b.new_page(locale="it-IT",viewport=dict(width=720,height=604))
 p.on('pageerror',lambda e:print(e))
 p.set_default_timeout(3500)
 p.goto('http://127.0.0.1:'+str(server.server_port))
 import json
 from pathlib import Path
 d=json.loads(Path('demo.json').read_text())
 p.evaluate("d=>localStorage.player2=JSON.stringify({ready:true,name:'Locale',files:[{doc:d,path:'/test.lume',fav:true,tag:'Prova'}]})",d)
 p.reload()
 def menu(t):return p.get_by_role('combobox',name=t,exact=True)
 def choose(t,v):
    menu(t).click()
    p.get_by_role('option',name=v,exact=True).click()
 choose('Filtra','#Prova')
 choose('Ordina','Nome')
 p.get_by_role('button',name='Impostazioni').click()
 choose('All’avvio','Preferiti')
 choose('Ordina per','Scene')
 p.get_by_text('Riproduzione',exact=True).click()
 m=menu('Avvio')
 m.click()
 p.keyboard.press('End')
 p.keyboard.press('Escape')
 assert m.inner_text()=='Schermo intero' and m.evaluate('e=>e===document.activeElement')
 m.press('Enter')
 p.keyboard.press('ArrowDown')
 p.keyboard.press('Enter')
 assert m.inner_text()=='Finestra'
 p.get_by_text('Grafica',exact=True).click()
 menu('Backend').click()
 p.locator('header').click()
 assert p.get_by_role('listbox').count()==0
 choose('Backend','Software CPU')
 choose('Limite fotogrammi','30 fps')
 assert p.evaluate("()=>{const a=JSON.parse(localStorage.player2);return a.name==='Locale'&&a.fps===30&&!a.fullscreen&&a.backend==='cpu'&&a.startup==='Preferiti'&&a.sort==='Scene'}")
 assert not p.locator('select').count()
 b.close()
 print('PASS')
