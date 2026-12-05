import asyncio
from playwright.async_api import async_playwright
U="file://../index.html"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        pg=await b.new_page(viewport={"width":1280,"height":900})
        await pg.clock.install()
        await pg.goto(U+"#lesson-L3-1"); await pg.wait_for_timeout(300)
        print("timer collapsed:", await pg.locator("#tOpen").count())
        await pg.clock.run_for(200000)
        await pg.mouse.move(400,400); await pg.wait_for_timeout(100)
        print("away:", (await pg.inner_text("#away"))[:30])
        await pg.click("#awN")
        print("time after 不算:", await pg.evaluate("JSON.parse(localStorage.getItem('agent101-v1')).time['L3/1']"))
        p2=await b.new_page()
        await p2.goto(U+"#lesson-L7-5")
        for i in range(20):
            await p2.keyboard.press("ArrowRight"); await p2.wait_for_timeout(40)
        print("end:", await p2.evaluate("location.hash"))
        await p2.keyboard.press("ArrowUp"); await p2.wait_for_timeout(50); print("up:", await p2.evaluate("location.hash"))
        m=await b.new_page(viewport={"width":390,"height":844})
        await m.goto(U+"#lesson-L6-4"); await m.wait_for_timeout(400); await m.screenshot(path="m1.png")
        await b.close()
asyncio.run(main())
