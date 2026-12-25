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
 for locale,details,present,status in [('it-IT','Dettagli','Presenta','Apertura presentazione…'),('en-US','Details','Present','Opening presentation…')]:
    p=b.new_page(locale=locale,screen=dict(width=1000,height=750),viewport=dict(width=900,height=645))
    p.set_default_timeout(3000)
    p.on("pageerror",lambda e:print(e))
    p.add_init_script("""window.calls=[];localStorage.signalInstalled="1";window.isTauri=true;window.__TAURI_INTERNALS__={metadata:{currentWindow:{label:'main'}},transformCallback:()=>1,invoke:async(cmd,args)=>{
      calls.push([cmd,args]);
      if(cmd==='engine'){
        if(args.op==='inspect')return JSON.stringify(JSON.parse(localStorage.player2).files[0].doc);
        await new Promise(r=>setTimeout(r,800));throw 'File non valido'
      }
      return ({default_projects:'/Projects',versions:['0.2.2','2.13.1'],incoming:[],updates:'off',details:[290,1775000000]})[cmd]??null}}""")
    p.goto('http://127.0.0.1:'+str(srv.server_port))
    p.evaluate("doc=>localStorage.player2=JSON.stringify({ready:true,files:[{path:'/test.lume',doc}]})",json.loads(Path('runtime/Orbit.lume').read_text()))
    p.reload()
    p.get_by_role('button',name=details,exact=True).click()
    p.get_by_role('button',name=present,exact=True).click()
    p.get_by_role('status').get_by_text(status).or_(p.get_by_text(status,exact=True)).first.wait_for()
    p.get_by_text('File non valido' if locale=='it-IT' else 'Invalid file.',exact=True).wait_for()
    assert p.evaluate("calls.filter(([k])=>k==='engine').map(([,v])=>v.op)")==['inspect','play']
    sizes=p.evaluate("calls.filter(([k])=>k.endsWith('set_min_size')||k.endsWith('set_size'))")
    print(sizes)
    assert len(sizes)==2
    p.close()
 b.close()
 print('PASS')
