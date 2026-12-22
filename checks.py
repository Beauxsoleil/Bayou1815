from playwright.sync_api import sync_playwright
from pathlib import Path
import os
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROME',None),args=['--use-gl=angle','--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader'])
 p=b.new_page(viewport={'width':720,'height':460})
 err=[]
 p.on('pageerror',lambda e:err.append(str(e)))
 p.on('console',lambda m:err.append(m.text[:600]) if m.type=='error' else None)
 p.goto(Path('index.html').resolve().as_uri())
 p.wait_for_function("document.querySelector('#loc').innerText==='Cypress bayou'")
 def info():return p.locator('#info').text_content()
 def k(key):p.keyboard.press(key);print(key,info())
 def atlas(i):
  p.evaluate("document.getElementById('chart').click()")
  p.evaluate("document.querySelectorAll('#list button')[%s].click()"%i)
 assert 'pirogue' in info()
 k('f');p.wait_for_function("document.querySelector('#info').innerText.includes('Heron')")
 k('e');p.wait_for_function("document.querySelector('#info').innerText.includes('pirogue')")
 atlas(1);assert 'On foot' in info()
 k('f');k('f');p.wait_for_function("document.querySelector('#info').innerText.includes('On foot')")
 for i in range(10):
  atlas(i);print(i,info(),p.locator('#loc').text_content())
  if i==3:
   p.eval_on_selector('#time',"""e=>{e.value=62;e.dispatchEvent(new Event('input'))}""")
   p.wait_for_function("document.querySelector('#phase').innerText.includes('falters')")
   p.eval_on_selector('#reset','e=>e.click()')
 p.set_viewport_size({'width':390,'height':844})
 atlas(3);p.screenshot(path='/tmp/phone.jpg')
 print('Errors',err);assert not err
 b.close()
