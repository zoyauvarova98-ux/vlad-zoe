import asyncio, sys, subprocess, time, json
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8769','-d','/home/claude/site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
async def main():
    out={}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        scale = float(sys.argv[1])  # device scale: 220dpi -> 220/96
        for n in (1,2,3):
            for blank in (0,1):
                pg = await b.new_page(viewport={'width':794,'height':1123}, device_scale_factor=scale if blank else 1)
                names='Анна Иванова|Пётр Иванов|Мария Иванова'
                await pg.goto(f'http://localhost:8769/ticket/page.html?n={n}&names={names}'+('&blank=1' if blank else ''))
                await pg.wait_for_timeout(1200)
                f=f'/home/claude/build/page{n}{"-blank" if blank else ""}.png'
                await pg.locator('#page').screenshot(path=f)
                if blank: out[n]=await pg.evaluate('layout()')
                await pg.close()
        await b.close()
    json.dump(out,open('/home/claude/build/layout.json','w'),indent=1)
asyncio.run(main()); srv.terminate()
