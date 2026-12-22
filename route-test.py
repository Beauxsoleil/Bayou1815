from pathlib import Path
from playwright.sync_api import sync_playwright
import subprocess,os
src=Path('game.js').read_text().replace('requestAnimationFrame(tick)\n}',"""window.probe={walk:(x,z,frames=400)=>{
 let n=0
 while(hypot(x-pos.x,z-pos.z)>1&&n++<frames&&$('panel').hidden){yaw=atan2(x-pos.x,pos.z-z);keys.W=true;update(.033)}
 keys.W=false;vel=0;display()
 return [n,...pos.toArray(),mode,chapter,$('panel').hidden]
},get:()=>[...pos.toArray(),mode,chapter],tick:()=>update(.08,true)}
}""")
Path('qa.js').write_text(src)
subprocess.run(['node','-e',Path('build.cjs').read_text().replace('game.js','qa.js').replace('index.html','qa.html')],check=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROME',None),args=['--use-gl=angle','--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader'])
 p=b.new_page(viewport={'width':1024,'height':610})
 p.on('pageerror',lambda e:print(str(e)))
 p.goto(Path('qa.html').resolve().as_uri())
 p.wait_for_function('!!window.probe')
 def click(i):
  p.evaluate("document.querySelector('#%s').click()"%i)
  p.evaluate("probe.tick()")
 def move(x,z,frames=400):
  a=p.evaluate(f'probe.walk({x},{z},{frames})');print(a);return a
 def key(k):
  p.keyboard.press(k);p.evaluate("probe.tick()")
 move(290,-50,140)
 key('e')
 print(p.evaluate('probe.get()'));assert p.evaluate('probe.get()[3]')=='walk'
 key('e');assert p.evaluate('probe.get()[3]')=='boat'
 for i in ['chart','begin','witness','letter']:click(i)
 for x,z,c in [(64,-470,2),(40,-4,3),(98,110,4),(-174,-15,5),(50,-52,6)]:
  a=move(x,z,900)
  if c==6:key('f')
  assert a[5]==c and p.locator('#panel').is_visible(),a
  click('advance')
 print(p.locator('#content').inner_text())
 assert p.evaluate("localStorage['bayou1815.complete']==='yes'")
 b.close()
for f in ['qa.html','qa.js']:Path(f).unlink()
