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
 import os,subprocess
 p=b.new_page(locale="en-US",viewport=dict(width=720,height=664),color_scheme="dark")
 p.set_default_timeout(10000)
 calls=[]
 def engine(args):
    op=args["op"]
    assert op in ["bench","check","signal"]
    out=subprocess.check_output([os.getenv("RUNNER_PYTHON","runtime/.env/bin/python"),"runtime/runner.py",
        "signal-test" if op=="signal" else op,args["path"],args["backend"],*[str(int(v)) for v in args.get("options",[])]],text=True)
    calls.append(op)
    return out.strip()
 p.on('pageerror',lambda e:print(e))
 p.expose_function("runner",engine)
 p.add_init_script("""window.isTauri=true;window.__TAURI_INTERNALS__={metadata:{currentWindow:{label:'main'}},transformCallback:()=>1,invoke:async(cmd,args)=>{
 if(cmd==='engine')return window.runner(args);
 return ({versions:['0.2.2','2.13.1'],incoming:[],updates:'off',default_projects:'/Documents/Lume/Projects'})[cmd]??null}}""")
 def click(n):p.get_by_role('button',name=n,exact=True).click()
 def save(n):
    p.wait_for_timeout(450)
    p.screenshot(path='docs/'+n+'.png')
 p.goto('http://127.0.0.1:'+str(srv.server_port))
 save('setup')
 click('Check and measure')
 click('Open library')
 p.set_viewport_size(dict(width=1120,height=760))
 click('Settings')
 save('settings')
 p.reload()
 p.get_by_text('Signal',exact=True).first.wait_for()
 save('gallery')
 def titles():return p.evaluate('JSON.parse(localStorage.player2).files.map(x=>x.doc.title)')
 names=['Signal','Gridline','Drift']
 assert titles()==names
 assert p.locator('.project img').evaluate_all('imgs=>imgs.length===3 && imgs.every(i=>i.naturalWidth>0)')
 for name in names:
    card=p.locator('.project').filter(has_text=name)
    card.get_by_role('button',name='Details').click()
    click('Present')
    p.wait_for_function("document.querySelector('.item:not(:disabled)')!==null")
    assert calls[-1]=='signal'
    card.get_by_role('button',name='Details').click()
    click('Remove from library')
 assert calls==['check','bench','bench','signal','signal','signal'],calls
 p.reload()
 click('Settings')
 assert titles()==[]
 click('Maintenance')
 click('Reset all settings…')
 click('Reset')
 click('Check and measure')
 click('Open library')
 p.locator('.project').nth(2).wait_for()
 assert titles()==names
 p.reload()
 p.locator('.project').nth(2).wait_for()
 assert titles()==names
 p.evaluate("localStorage.removeItem('trioInstalled'); localStorage.signalInstalled='1';localStorage.player2=JSON.stringify({ready:true, files:[]})")
 p.reload()
 p.locator('.project').nth(1).wait_for()
 assert titles()==names[1:]
 print('Three demos, removal, reset and upgrade OK')
