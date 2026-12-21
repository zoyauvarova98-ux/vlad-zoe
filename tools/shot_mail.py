import asyncio, sys, subprocess, time
from playwright.async_api import async_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8770','-d','/home/claude/site'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(device_scale_factor=2)
        await pg.goto('http://localhost:8770/mail/header.html'); await pg.wait_for_timeout(1200)
        await pg.locator('#head').screenshot(path='/home/claude/site/assets/mail/header.png')
        await pg.locator('#foot').screenshot(path='/home/claude/site/assets/mail/sign.png')
        await b.close()
asyncio.run(main()); srv.terminate()
