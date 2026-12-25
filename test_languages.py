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
 url='http://127.0.0.1:'+str(srv.server_port)
 for tag,lang in [('it-IT','it'),('de-DE','en'),('en-US','en')]:
    p=b.new_page(locale=tag,viewport=dict(width=720,height=664))
    p.set_default_timeout(3000)
    p.goto(url)
    def button(name):return p.get_by_role('button',name=name,exact=True)
    def combo():return p.get_by_role('combobox').first
    def check(l):
        p.wait_for_function("l=>document.documentElement.lang===l",arg=l)
        assert combo().inner_text().strip()==('Italiano' if l=='it' else 'English')
        assert p.locator('.flag[aria-hidden=true]').count()
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
    def change(l):
        combo().click()
        p.get_by_role('option',name='English' if l=='en' else 'Italiano',exact=True).click()
        check(l)
    def shot(name):
        p.wait_for_timeout(300)
        p.screenshot(path='screens/'+name+'.png')
    check(lang)
    if tag=='de-DE':p.close();continue
    shot('Setup-'+lang)
    combo().click()
    shot('Menu-'+lang)
    p.keyboard.press('Escape')
    change('en' if lang=='it' else 'it')
    change(lang)
    p.reload()
    check(lang)
    p.evaluate("""doc=>{let a=JSON.parse(localStorage.player2);doc.title='Nome';doc.scenes[0][0]='Scuro';a.files=[{path:'/sample.lume',doc}];a.ready=true;localStorage.player2=JSON.stringify(a)}""",json.loads(Path('demo.json').read_text()))
    p.set_viewport_size(dict(width=1120,height=760))
    p.reload()
    p.get_by_text('Nome',exact=True).first.wait_for()
    assert p.get_by_text('Scuro',exact=True).count()==1
    shot('Gallery-'+lang)
    button('Settings' if lang=='en' else 'Impostazioni').click()
    check(lang)
    shot('General-'+lang)
    change('it');change('en')
    for tab in ['Appearance','Playback','Graphics','System','About','Maintenance']:
        button(tab).first.click()
        p.wait_for_timeout(100)
        text=p.locator('.prefs').inner_text()
        print(tab,text[:140])
        assert p.locator('.prefs').evaluate('x=>x.scrollWidth<=x.clientWidth+1')
    button('Reset all settings…').click()
    button('Reset').click()
    p.get_by_placeholder('Il tuo nome' if lang=='it' else 'Your name').wait_for()
    check(lang)
    p.close()
 b.close()
 print('PASS')
