# 가짜 Supabase 서버로 기기 3대의 동기화(추가·수정·삭제·충돌·토큰 만료)를 확인 (Playwright 필요)
import json, time, urllib.parse
from datetime import datetime, timezone, timedelta
from playwright.sync_api import sync_playwright
from pathlib import Path
U=(Path(__file__).resolve().parents[1]/'index.html').as_uri()  # 저장소의 index.html
STORE={}  # (user,id)->row
clock=[datetime(2026,11,29,8,0,tzinfo=timezone.utc)]
def now_iso():
    clock[0]+=timedelta(microseconds=1500); return clock[0].isoformat().replace('+00:00','Z')
calls=[]
def handler(route,req):
    u=urllib.parse.urlparse(req.url); q=urllib.parse.parse_qs(u.query); p=u.path
    hdr=req.headers; calls.append((req.method,p))
    def ok(body,status=200): route.fulfill(status=status,content_type='application/json',body=json.dumps(body))
    if hdr.get('apikey')!='sb_publishable_test': return ok({'message':'Invalid API key'},401)
    if p=='/auth/v1/token':
        b=json.loads(req.post_data or '{}')
        if q['grant_type'][0]=='password':
            if b['password']!='secret12': return ok({'error_code':'invalid_credentials','msg':'Invalid login credentials'},400)
            em=b['email']
        else: em=b['refresh_token'].split(':',1)[1]
        return ok({'access_token':'tok:'+em,'refresh_token':'ref:'+em,'expires_in':3600,'expires_at':int(time.time())+3600,'user':{'email':em}})
    auth=hdr.get('authorization','')
    if not auth.startswith('Bearer tok:'): return ok({'message':'JWT invalid'},401)
    user=auth.split(':',1)[1]
    if p=='/rest/v1/items':
        rows=[r for (uu,_),r in STORE.items() if uu==user]
        if 'server_at' in q: since=q['server_at'][0][3:]; rows=[r for r in rows if r['server_at']>since]
        rows.sort(key=lambda r:(r['server_at'],r['id']))
        off=int(q.get('offset',['0'])[0]); lim=int(q.get('limit',['1000'])[0])
        return ok(rows[off:off+lim])
    if p=='/rest/v1/rpc/push_items':
        for r in json.loads(req.post_data)['rows']:
            k=(user,r['id']); cur=STORE.get(k)
            if cur is None or cur['updated_at']<r['updated_at']:
                STORE[k]=dict(id=r['id'],kind=r['kind'],data=r['data'],updated_at=r['updated_at'],deleted=bool(r.get('deleted')),server_at=now_iso())
        return ok(None,200)
    ok({'message':'not found'},404)

def words(pg,lang='vi'): return pg.evaluate(f"DB.words.filter(w=>w.lang==='{lang}').map(w=>w.term+'='+w.meaning).sort().join(', ')")
def sync(pg): pg.evaluate("syncNow()"); pg.wait_for_function("!SYNC.busy"); return pg.evaluate("SYNC.state+' '+SYNC.msg")
def signin(pg):
    pg.click('[data-act="tab"][data-tab="set"]')
    pg.fill('#sbUrl','https://mock.supabase.co'); pg.fill('#sbKey','sb_publishable_test'); pg.fill('#sbEmail','me@example.com'); pg.fill('#sbPw','secret12')
    pg.click('[data-act="sync-in"]'); pg.wait_for_function("SC.session && !SYNC.busy && SYNC.state!=='busy'"); pg.wait_for_timeout(200)
def add(pg,lang,text):
    pg.click('[data-act="tab"][data-tab="add"]'); pg.click(f'[data-act="add-lang"][data-v="{lang}"]'); pg.fill('#addText',text); pg.click('[data-act="add-save"]')
errs=[]
with sync_playwright() as pw:
    b=pw.chromium.launch()
    A=b.new_context(viewport={'width':390,'height':844}).new_page(); B=b.new_context(viewport={'width':390,'height':844}).new_page()
    for pg in (A,B):
        pg.route('https://mock.supabase.co/**',handler); pg.on('pageerror',lambda e:errs.append(str(e))); pg.goto(U); pg.wait_for_timeout(300)
    # wrong password message
    A.click('[data-act="tab"][data-tab="set"]'); A.fill('#sbUrl','https://mock.supabase.co'); A.fill('#sbKey','sb_publishable_test'); A.fill('#sbEmail','me@example.com'); A.fill('#sbPw','nope')
    A.click('[data-act="sync-in"]'); A.wait_for_timeout(300); print('1 wrong pw ->', A.inner_text('#syncStatus'))
    A.click('[data-act="clear-samples"]'); add(A,'vi','bố - [명사] 아빠\nmẹ - 엄마'); add(A,'en','Nice to meet you. | 만나서 반가워요.')
    signin(A); print('2 A after login:', A.evaluate("SYNC.state"), 'server rows', len(STORE))
    signin(B); print('3 B pulled vi:', words(B), '| samples left on B:', B.evaluate("DB.words.filter(w=>w.sample).length+DB.sentences.filter(s=>s.sample).length"), '| en:', B.evaluate("DB.sentences.map(s=>s.en).join('/')"))
    # B edits bố and deletes mẹ through the UI; A adds anh
    B.click('[data-act="tab"][data-tab="lib"]'); B.click('[data-act="lib-lang"][data-v="vi"]')
    B.click('xpath=//button[@data-act="edit"][.//div[contains(text(),"bố")]]'); B.fill('#eMean','아버지'); B.click('[data-act="edit-save"]')
    B.click('xpath=//button[@data-act="edit"][.//div[contains(text(),"mẹ")]]'); B.click('[data-act="del"]'); B.click('[data-act="del"]')
    add(A,'vi','anh - 형')
    print('4 sync B:',sync(B),'| sync A:',sync(A),'| sync B:',sync(B))
    print('5 A vi:',words(A)); print('   B vi:',words(B))
    # study on A -> srs + log reach B
    A.click('[data-act="tab"][data-tab="home"]'); A.click('[data-act="setup"][data-mode="vi-f2k"]'); A.click('[data-act="su-scope"][data-v="free"]'); A.click('[data-act="su-input"][data-v="flip"]'); A.click('[data-act="start"]')
    A.click('[data-act="flip"]'); A.click('[data-act="rate"][data-g="perfect"]'); A.click('[data-act="quit"]')
    sync(A); sync(B)
    print('6 levels A:',A.evaluate("DB.words.map(w=>w.term+':'+w.srs.f2k.level).sort().join(' ')"),'| B:',B.evaluate("DB.words.map(w=>w.term+':'+w.srs.f2k.level).sort().join(' ')"))
    print('   log A:',A.evaluate("JSON.stringify(DB.log)"),'B:',B.evaluate("JSON.stringify(DB.log)"))
    # conflict: both edit anh offline; B edits later -> B wins everywhere
    A.evaluate("(()=>{const w=DB.words.find(w=>w.term==='anh');w.meaning='오빠(A)';touch(w);persist()})()"); A.wait_for_timeout(20)
    B.evaluate("(()=>{const w=DB.words.find(w=>w.term==='anh');w.meaning='형(B)';touch(w);persist()})()")
    sync(A); sync(B); sync(A)
    print('7 conflict A:',words(A),'| B:',words(B))
    # hard bookmark + reset propagation
    B.evaluate("toggleHard(DB.words.find(w=>w.term==='bố').id)"); sync(B); sync(A)
    print('8 hard on A:',A.evaluate("DB.words.find(w=>w.term==='bố').hard"))
    print('9 dirty left A/B:',A.evaluate("Object.keys(DB.sync.dirty).length"),B.evaluate("Object.keys(DB.sync.dirty).length"))
    A.click('[data-act="tab"][data-tab="home"]'); 
    # expired token -> refresh path
    A.evaluate("SC.session.expires_at=1;saveSC()"); print('10 after refresh:',sync(A), 'new exp ok:',A.evaluate("SC.session.expires_at>Date.now()/1000"))
    # new device C logs in after everything: gets full state
    C=b.new_context().new_page(); C.route('https://mock.supabase.co/**',handler); C.on('pageerror',lambda e:errs.append(str(e))); C.goto(U); C.wait_for_timeout(200); signin(C)
    print('11 C vi:',words(C),'| en:',C.evaluate("DB.sentences.length"))
    print('ERRORS',errs)
