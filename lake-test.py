"""Exercise Lake Borgne through the real offline UI."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.getenv('CHROME'),args=['--use-gl=angle','--enable-unsafe-swiftshader','--use-angle=swiftshader'])
    p = b.new_page(viewport={'width':1180,'height':720})
    errors=[]
    def report(msg):
        errors.append(str(msg))
        print(str(msg)[:1000],flush=True)
    p.on('pageerror',report)
    p.on('console',lambda msg: report(msg.text) if msg.type=='error' else None)
    p.goto(Path('index.html').resolve().as_uri())
    def wait(id,content):
        p.wait_for_function("([id,s])=>document.getElementById(id).innerText.includes(s)",arg=[id,content],timeout=45000)
    def click(id):
        p.locator('#'+id).click(timeout=45000)
    def snap(name):
        if os.getenv('SHOTS'):
            p.screenshot(path=str(Path(os.environ['SHOTS'])/(name+'.jpg')),quality=89)
    wait('loc','Cypress bayou')
    snap('bayou')
    click('chart')
    click('watch')
    wait('loc','Lake Borgne')
    for i,clock in enumerate(['10:30 AM','10:50 AM','11:49 AM','12:10 PM','12:40 PM']):
        p.select_option('#moment',str(i))
        if i==0:
            click('play')
        wait('stamp',clock)
        print(clock,p.inner_text('#phase'),flush=True)
        if i==0:snap('line')
        if i==2:
            click('vantage')
            click('labels')
            snap('flagship')
        if i==3:
            snap('capture')
            click('chart')
            click('savepos')
    wait('play','Restart')
    snap('surrender')
    click('play')
    wait('phase','advance')
    click('chart')
    click('loadpos')
    wait('stamp','12:10 PM')
    wait('labels','Show IDs')
    wait('play','Play')
    click('labels')
    click('vantage')
    p.set_viewport_size({'width':390,'height':844})
    snap('lake-mobile')
    click('vantage')
    p.select_option('#moment','2')
    wait('stamp','11:49 AM')
    click('chart')
    p.locator('#list button').first.click()
    wait('loc','Cypress bayou')
    assert p.locator('#battle').is_hidden()
    assert not errors, errors
    b.close()
