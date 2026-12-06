# 날짜를 바꿔 가며 기억 복습·일반 복습 목록이 규칙대로 나오는지 확인 (Playwright 필요)
from datetime import datetime
from playwright.sync_api import sync_playwright
from pathlib import Path
U=(Path(__file__).resolve().parents[1]/'index.html').as_uri()  # 저장소의 index.html
errs=[]
def day(pg,d):
    pg.clock.set_fixed_time(datetime(2026,12,d,9,0)); pg.goto(U); pg.wait_for_timeout(250)
def counts(pg,mode='vi-f2k'):
    return pg.evaluate(f"(()=>{{const d=dailyParts('{mode}');return 'memory='+memoryList('{mode}').length+' daily='+d.all.length+' (new '+d.fresh.length+', wrong '+d.wrong.length+', old '+d.old.length+', waiting '+d.waiting+', ref '+d.ref+')'}})()")
def play(pg,scope,wrong_terms=(),mode='vi-f2k'):
    pg.click(f'[data-act="go"][data-mode="{mode}"][data-scope="{scope}"]'); seen=[]
    for _ in range(200):
        if pg.query_selector('.wrap.quiz h1') and 'mar' not in '': 
            if pg.query_selector('[data-act="rate"]') is None and pg.query_selector('[data-act="flip"]') is None: break
        if pg.query_selector('[data-act="flip"]'): pg.click('[data-act="flip"]')
        term=pg.evaluate("findItem(V.session.cur.id).term"); first=term not in seen; seen.append(term)
        pg.click('[data-act="rate"][data-g="%s"]'%('again' if (term in wrong_terms and first) else 'ok'))
    return seen
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e)))
    day(pg,1)
    pg.evaluate("DB.settings.inputMode='flip';persist()")
    pg.click('[data-act="clear-samples"]')
    pg.click('[data-act="tab"][data-tab="add"]'); pg.click('[data-act="add-lang"][data-v="vi"]')
    pg.fill('#addText','\n'.join(f'từ{i:02d} - 단어{i:02d}' for i in range(1,26))); pg.click('[data-act="add-save"]')
    pg.click('[data-act="tab"][data-tab="home"]')
    print('D1 start  ',counts(pg))
    s=play(pg,'daily',wrong_terms=('từ01','từ02','từ03','từ04'))
    print('D1 played ',len(s),'answers (20 new + 4 retries expected)')
    print('D1 end    ',counts(pg), '| done text:', pg.inner_text('.wrap h1'))
    pg.click('[data-act="tab"][data-tab="home"]');
    day(pg,2); print('D2 start  ',counts(pg))
    s=play(pg,'memory'); print('D2 memory played',len(s),'| first 4 overdue order:',s[:4])
    print('D2 after memory',counts(pg),'  <- wrong-4 should drop out of daily')
    s=play(pg,'daily'); print('D2 daily played',len(s),'(5 new expected)')
    day(pg,3); print('D3 start  ',counts(pg),'  <- 5 new from D2 due; old picks from not-due items')
    olds1=pg.evaluate("dailyParts('vi-f2k').old.map(w=>w.term).join(',')"); pg.reload(); pg.wait_for_timeout(200)
    olds2=pg.evaluate("dailyParts('vi-f2k').old.map(w=>w.term).join(',')"); print('D3 old picks stable after reload:',olds1==olds2, olds1)
    before=pg.evaluate("JSON.stringify(DB.words.filter(w=>'"+olds1+"'.split(',').includes(w.term)).map(w=>w.srs.f2k.due))")
    play(pg,'memory'); play(pg,'daily')
    after=pg.evaluate("JSON.stringify(DB.words.filter(w=>'"+olds1+"'.split(',').includes(w.term)).map(w=>w.srs.f2k.due))")
    print('D3 old picks schedule unchanged when correct (not due yet):',before==after)
    print('D3 end    ',counts(pg))
    day(pg,9); print('D9 (skipped days)',counts(pg))
    order=pg.evaluate("memoryList('vi-f2k').map(w=>w.srs.f2k.due).join(' ')"); print('D9 memory order by due:',order)
    pg.click('[data-act="tab"][data-tab="home"]');
    # setup screen daily
    pg.click('[data-act="setup"][data-mode="vi-f2k"]'); pg.click('[data-act="su-scope"][data-v="daily"]');
    # direction switch + other direction independent
    pg.click('[data-act="tab"][data-tab="home"]'); pg.click('[data-act="dir"][data-lang="vi"][data-v="vi-k2f"]'); print('k2f       ',counts(pg,'vi-k2f'))
    print('ERRORS',errs)
