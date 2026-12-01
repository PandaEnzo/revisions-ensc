from playwright.sync_api import sync_playwright
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=__import__('shutil').which('chromium'))
    pg=b.new_page(viewport={'width':390,'height':800})
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.on('console',lambda m:errs.append('console:'+m.text) if m.type=='error' else None)
    pg.goto(__import__('pathlib').Path(__file__).resolve().parents[1].joinpath('site/revisions.html').as_uri())
    pg.wait_for_timeout(500)
    print('groups',pg.locator('details.mat').count(),'rewards',pg.locator('.rw').count(),pg.inner_text('#gcount'))
    pg.locator('details.mat').nth(3).locator('summary').click()  # SD? index 1
    pg.locator('details.mat').nth(1).locator('summary').click()
    pg.locator('details.mat').nth(1).locator('button[data-id]').first.click()
    n=0
    while pg.locator('.opt').count()>0:
        pg.locator('.opt').first.click(); pg.locator('#next').click(); n+=1
        if n>40: break
    print('questions answered',n, pg.inner_text('.end h2'))
    pg.screenshot(path='/tmp/revisions_s_end.png')
    pg.click('#top')
    print('errors btn',pg.inner_text('#errbtn'))
    pg.locator('details.mat').nth(1).locator('button[data-ex]').click()
    print('exam header',pg.inner_text('.meta'))
    pg.screenshot(path='/tmp/revisions_s_exam.png')
    pg.click('#qx')
    pg.click('#errbtn'); print('err quiz',pg.inner_text('.meta'))
    pg.click('#qx')
    pg.screenshot(path='/tmp/revisions_s_home.png',full_page=False)
    b.close()
print('ERRORS',errs)
