import json, random, sys, time, pathlib
from playwright.sync_api import sync_playwright
qs = [l.strip() for l in open("queries.txt") if l.strip()]
out = pathlib.Path("out"); out.mkdir(exist_ok=True)
status = {"done": 0, "blocked_at": None}
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(locale="en-US")
    for i, q in enumerate(qs):
        pg.goto("https://www.google.com/search?hl=en&gl=us&pws=0&num=20&q=" + q.replace(" ", "+"), timeout=60000)
        time.sleep(2)
        if "/sorry/" in pg.url or pg.locator("form#captcha-form, #recaptcha").count():
            status["blocked_at"] = q; print("BLOCKED at", i, q); break
        res = pg.eval_on_selector_all("#search a:has(h3)", "els => els.map(e => [e.href, e.querySelector('h3').innerText])")
        json.dump({"query": q, "results": res}, open(out / f"{i:03d}.json", "w"))
        status["done"] += 1; print(i, q, len(res), flush=True)
        if len(res) == 0 and i < 2:
            pg.screenshot(path=str(out / f"empty{i}.png")); open(out / f"empty{i}.html", "w").write(pg.content())
        time.sleep(random.uniform(15, 30))
    b.close()
json.dump(status, open(out / "status.json", "w")); print(status)
