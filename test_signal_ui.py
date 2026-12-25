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
 click('Details')
 click('Present')
 p.wait_for_timeout(1500)
 assert calls==['check','bench','bench','signal'],calls
 click('Details')
 click('Remove from library')
 p.reload()
 click('Settings')
 assert p.evaluate('JSON.parse(localStorage.player2).files.length===0')
 print('Signal OK')
