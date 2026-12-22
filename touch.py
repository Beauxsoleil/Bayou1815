from playwright.sync_api import sync_playwright
from pathlib import Path
import os
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROME',None),args=['--use-gl=angle','--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader'])
 p=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(Path('index.html').resolve().as_uri())
 p.wait_for_function("document.querySelector('#loc').innerText==='Cypress bayou'")
 def tap(s):p.locator(s).tap(timeout=45000)
 tap('#actions button:first-child')
 p.wait_for_function("document.querySelector('#info').innerText.includes('Heron')")
 print('heron OK')
 tap('#chart')
 tap('#savepos')
 tap('#chart')
 tap('#list button:nth-child(3)')
 print('city',p.locator('#loc').text_content())
 tap('#chart')
 tap('#loadpos')
 p.wait_for_function("document.querySelector('#info').innerText.includes('Heron')")
 print('resumed flight',p.locator('#loc').text_content())
 tap('#chart')
 tap('#begin')
 tap('#witness')
 tap('#letter')
 print('route',p.locator('#loc').text_content())
 print('errors',errors);assert not errors
 b.close()
