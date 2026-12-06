# 기기 음성 목록을 흉내 내서 언어에 맞는 목소리를 고르는지, 없으면 안내하는지 확인
from playwright.sync_api import sync_playwright
from pathlib import Path
U=(Path(__file__).resolve().parents[1]/'index.html').as_uri()  # 저장소의 index.html
FAKE="""(()=>{const vs=[{name:'Samantha',lang:'en-US',voiceURI:'en1',localService:true},{name:'Yuna',lang:'ko-KR',voiceURI:'ko1',localService:true},
 {name:'Kyoko',lang:'ja-JP',voiceURI:'ja1',localService:true},{name:'Linh',lang:'vi-VN',voiceURI:'vi1',localService:true},{name:'Linh (향상된 음질)',lang:'vi_VN',voiceURI:'vi2',localService:true}];
 window.__spoken=[];window.SpeechSynthesisUtterance=function(t){this.text=t};
 Object.defineProperty(window,'speechSynthesis',{value:{getVoices:()=>window.__noVi?vs.filter(v=>!v.lang.startsWith('vi')):vs,cancel(){},speak(u){window.__spoken.push([u.text,u.lang,u.voice&&u.voice.name,u.rate])},addEventListener(){}}})})()"""
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    for noVi in (False,True):
        pg=b.new_page(viewport={'width':390,'height':844}); pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.add_init_script(("window.__noVi=true;" if noVi else "")+FAKE); pg.goto(U); pg.wait_for_timeout(200)
        pg.click('[data-act="tab"][data-tab="ex"]'); pg.click('[data-act="ex-lang"][data-v="vi"]'); pg.click('.excard [data-act="speak"]'); pg.wait_for_timeout(100)
        print('noVi' if noVi else 'withVi', '| spoken:',pg.evaluate("JSON.stringify(window.__spoken)"),'| toast:',pg.inner_text('#toast') if pg.is_visible('#toast') else '-')
        pg.click('[data-act="tab"][data-tab="set"]')
        if not noVi:
            pg.select_option('#voice-vi','vi1'); pg.wait_for_timeout(100); print('  after choosing Linh:',pg.evaluate("JSON.stringify(window.__spoken.at(-1))"),'saved:',pg.evaluate("JSON.stringify(DB.settings.voice)"))
    print('ERRORS',errs)
