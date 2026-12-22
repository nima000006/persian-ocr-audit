"""Optional browser smoke tests: pip install playwright==1.62.0; playwright install chromium."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import os,json
root=Path(__file__).parent
records=json.loads((root/'data/results.json').read_text())['records']
with sync_playwright() as pw:
    args={'headless':True,'args':['--no-sandbox']}
    if os.environ.get('CHROMIUM_BIN'): args['executable_path']=os.environ['CHROMIUM_BIN']
    browser=pw.chromium.launch(**args)
    print('Chromium',browser.version)
    for w in [1440,390,320]:
        ctx=browser.new_context(viewport={'width':w,'height':900},offline=True,accept_downloads=True)
        page=ctx.new_page()
        errors=[];web=[]
        page.on('pageerror',lambda e: errors.append(str(e)))
        page.on('request',lambda r:web.append(r.url) if r.url.startswith(('http://','https://')) else None)
        page.goto((root/'persian-ocr-audit.html').as_uri())
        page.get_by_role('heading',name='Persian OCR Audit').wait_for()
        assert page.get_by_role('button',name='Sample 01',exact=False).count()==1
        assert '0/12' in page.get_by_label('Summary').inner_text()
        assert page.locator('img').evaluate('(e)=>e.complete&&e.naturalWidth>0')
        page.get_by_label('Image condition').select_option('Low resolution')
        assert page.get_by_role('button',name='Sample 07',exact=False).count()==1
        page.get_by_role('button',name='Sample 08',exact=False).click()
        assert page.locator('pre').nth(1).inner_text()==records[7]['actual']
        assert page.locator('pre').nth(0).inner_text()==records[7]['expected']
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        with page.expect_download() as dl:
            page.get_by_role('button',name='Export summary CSV').click()
        path=dl.value.path()
        assert len(Path(path).read_text().splitlines())==4
        assert not errors and not web
        if w==1440: page.screenshot(path='/tmp/dot-ocr-audit-qc.png',full_page=True)
        print(f'{w}px: sample filter, actual/reference, image, CSV, offline, zero overflow/errors passed')
        ctx.close()
    browser.close()
