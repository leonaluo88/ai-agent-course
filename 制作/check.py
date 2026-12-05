import asyncio, sys
from playwright.async_api import async_playwright
URL="file://../index.html"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        errs=[]
        pg=await b.new_page(viewport={"width":1280,"height":900})
        pg.on("pageerror",lambda e:errs.append(str(e)))
        pg.on("console",lambda m: errs.append("console:"+m.text) if m.type=="error" else None)
        await pg.goto(URL); await pg.wait_for_timeout(800)
        await pg.screenshot(path="/home/claude/agent/s1.png")
        # walk all steps via keyboard
        n=0
        for i in range(70):
            await pg.keyboard.press("ArrowRight"); n+=1
        await pg.wait_for_timeout(200)
        print("hash after walk", await pg.evaluate("location.hash"))
        # check leftover raw markup
        bad=[]
        for l in range(9):
            await pg.goto(URL+f"#lesson-L{l}-0"); 
            steps=await pg.evaluate(f"document.querySelectorAll('.srow').length")
            for s in range(steps):
                await pg.evaluate(f"location.hash='lesson-L{l}-{s}'"); await pg.wait_for_timeout(30)
                t=await pg.inner_text("#card")
                for tok in ["<div","</","&lt;","undefined","NaN"]:
                    if tok in t: bad.append((l,s,tok))
        print("bad",bad[:10])
        # answer a question, mastered, undo
        await pg.goto(URL+"#lesson-L0-1"); await pg.wait_for_timeout(200)
        await pg.click(".qc .opt >> nth=0"); await pg.wait_for_timeout(100)
        print("fb:", (await pg.inner_text(".qc .fb"))[:40])
        await pg.click(".qc [data-re]"); print("after redo fb count", await pg.locator(".qc >> nth=0 >> .fb").count())
        await pg.check(".qc [data-mst] >> nth=0"); 
        # map click near toolbar (top row)
        await pg.goto(URL+"#map"); await pg.wait_for_timeout(500)
        box=await pg.locator("#mapbox").bounding_box()
        # find node with smallest y on screen
        nodes=await pg.evaluate("""[...document.querySelectorAll('.node')].map(g=>{const r=g.getBoundingClientRect();return [g.dataset.id,r.x+r.width/2,r.y+r.height/2]})""")
        nodes.sort(key=lambda x:x[2]); top=nodes[0]
        print("top node",top, "box",box)
        await pg.mouse.click(top[1],top[2]); await pg.wait_for_timeout(200)
        print("info:", (await pg.inner_text("#info"))[:60].replace("\n"," "))
        await pg.screenshot(path="/home/claude/agent/s2.png")
        await pg.click("#goL"); await pg.wait_for_timeout(200); print("goL ->", await pg.evaluate("location.hash"))
        # search
        await pg.fill("#q","MCP"); await pg.wait_for_timeout(200)
        print("cnt", await pg.inner_text("#qcnt"))
        await pg.press("#q","Enter"); await pg.wait_for_timeout(300)
        print("after jump", await pg.evaluate("location.hash"), await pg.locator("mark.cur").count(), await pg.inner_text("#qcnt"))
        await pg.keyboard.press("Escape")
        # undo reset
        await pg.click("#bCode"); await pg.click("#creset"); await pg.wait_for_timeout(100)
        await pg.click("#tundo"); print("after undo mastered:", await pg.evaluate("Object.keys(JSON.parse(localStorage.getItem('agent101-v1')).m).length"))
        # practice mistakes
        await pg.goto(URL+"#mistakes"); await pg.wait_for_timeout(200); print("mistakes cards", await pg.locator(".qc").count())
        # mobile dark
        m=await b.new_page(viewport={"width":390,"height":844},color_scheme="dark")
        m.on("pageerror",lambda e:errs.append(str(e)))
        await m.goto(URL+"#lesson-L1-5"); await m.wait_for_timeout(500)
        await m.screenshot(path="/home/claude/agent/s3.png",full_page=False)
        sw=await m.evaluate("document.documentElement.scrollWidth"); print("mobile scrollWidth",sw)
        await m.goto(URL+"#map"); await m.wait_for_timeout(400); await m.screenshot(path="/home/claude/agent/s4.png")
        print("errors",errs)
        await b.close()
asyncio.run(main())
