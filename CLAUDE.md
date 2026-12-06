# 언어 공부 노트 — 개발 인수인계 문서

> 다른 AI나 새 대화가 이 프로젝트를 이어받을 때 **가장 먼저 읽는 문서**예요. 2026-12-06 기준 (앱 버전 v5).
> 이 문서 하나만 읽고도 앱을 고치고 배포할 수 있도록 결정사항, 구조, 로직, 작업 방법을 모두 정리했어요.

---

## 1. 한눈에 보기

| 항목 | 내용 |
|---|---|
| 무엇 | 영어 작문 + 베트남어·일본어 단어 암기용 **개인 학습 웹앱(PWA)** |
| 사용자 | 본인 1명 (한국어 사용자, 개발자 아님). 아이폰, 아이패드(펜슬), 삼성폰에서 사용 |
| 앱 주소 | https://meso0419-svg.github.io/lang-note/ (GitHub Pages) |
| 저장소 | https://github.com/meso0419-svg/lang-note (Public, `main` 브랜치에 올리면 1~2분 뒤 자동 반영) |
| 데이터 동기화 | 사용자 본인의 Supabase 무료 프로젝트 (Seoul). URL·키는 저장소에 없고 **앱 설정 화면에만** 입력됨 |
| 비용 | 0원. AI 채점(선택)을 켜면 사용자 본인 Anthropic API 키로 월 1~3달러 수준 |
| 빌드 | 없음. `index.html` 한 파일이 앱 전체 (HTML+CSS+JS) |

### 사용자와 대화할 때
- **쉬운 한국어로, 단계별로** 설명하기. 버튼 이름과 메뉴 위치까지 구체적으로 알려주기.
- 화면 캡처를 자주 보내 줌. 막히면 캡처를 요청하기.
- 큰 변경은 먼저 제안하고 확인받은 뒤 만들기. 사용자가 더 나은 방법을 제안해 달라고 하는 편이에요.

---

## 2. 지금까지의 결정사항 (이유 포함)

| 결정 | 이유 |
|---|---|
| 혼자 쓰는 앱 | 로그인·서버·과금 관리 최소화 |
| **네이티브 앱 대신 웹앱(PWA)** | Apple 개발자 계정(연 99달러) 없이 아이폰·아이패드·삼성폰에 "홈 화면에 추가"로 설치 |
| **단어는 텍스트 붙여넣기로 등록** | 처음엔 이미지 업로드+AI 인식을 기획했으나, 사용자가 텍스트로 정리해서 넣기로 함 → AI 비용 0원 |
| **베트남어 성조 판정 필수** | 철자는 맞고 성조만 틀리면 "부분 정답", 어느 음절에 어떤 성조가 와야 하는지 안내. 설정에서 엄격 채점 끌 수 있음 |
| **일본어는 한자·히라가나 모두 정답** | 가타카나로 써도 히라가나로 바꿔 비교 |
| 영어는 작문 중심 | 빈칸 채우기 + 한→영 작문 (원문과 비교, 또는 API 키가 있으면 AI 첨삭) |
| AI는 선택 사항 | 기본은 "Claude에게 묻기" 버튼(질문이 채워진 claude.ai 링크, 무료). API 키를 넣으면 앱 안에서 작문 채점·손글씨 읽기 |
| 인스타 "한글 카페" 앱 참고 | 학습 설정 화면, 나중에 버튼, 북마크, 단계 그래프, 예문 탭, Claude에게 묻기를 가져옴 |
| 노션 DB 검토 후 미채택 | 노션 API는 브라우저에서 직접 못 부르고(CORS) 느림. 사용자가 속도 저하를 싫어함 |
| **Supabase로 동기화** | 무료 500MB = 단어 1개 약 2.4KB(실측), 월 100개씩 넣어도 100년 이상. 무료 플랜은 카드 등록이 없어 과금 위험 없음. 7일 미사용 시 일시정지 가능(대시보드에서 Restore) |
| **Netlify 대신 GitHub Pages** | Netlify 무료는 월 300크레딧, 배포 1회 15크레딧(월 약 20회), 새 프로젝트는 비공개로 시작. GitHub Pages는 제한 없음 |
| **복습 두 종류** (사용자 요청 + 보완) | 기억 복습(망각곡선) / 일반 복습(새 단어+지난번 틀린 것+약한 예전 단어). 자세한 규칙은 5장 |
| 하루 새 단어 기본 20개, 예전 단어 5개 | 한꺼번에 많이 올려도 며칠 뒤 복습이 몰리지 않게 |
| 베트남어 발음 | 기기의 음성 엔진(speechSynthesis) 사용. 베트남어 언어팩이 없으면 영어 규칙으로 읽어서 틀림 → 언어에 맞는 음성을 직접 고르고, 없으면 안내. 사용자 기기에 언어팩 설치 후 정상 확인함 |

---

## 3. 저장소 파일

| 파일 | 내용 |
|---|---|
| `index.html` | 앱 전체. **유일한 소스**. 직접 고치면 됨 |
| `sw.js` | 서비스 워커(오프라인 실행). 앱을 고칠 때마다 맨 위 `VERSION='vN'`을 1 올리기 |
| `manifest.webmanifest`, `icon-180/192/512.png` | 홈 화면 이름·아이콘. 바꾸면 아이폰은 홈 화면에 다시 추가해야 새 아이콘이 보임 |
| `supabase-setup.sql` | Supabase 동기화 테이블·보안 규칙·RPC. 여러 번 실행해도 안전 |
| `설치방법.md` | 사용자용 설치·동기화·복습·발음 안내 |
| `README.md` | 저장소 소개 |
| `tests/` | 자동 테스트 (8장) |
| `CLAUDE.md` | 이 문서 |

`index.html` 맨 앞의 작은 `<style>`(safe-area, body margin)은 예전 미리보기 틀에서 온 것이라 그대로 두면 됨.

---

## 4. index.html 구조

### 4-1. `<script id="core">` — 순수 로직 (DOM 없음, Node에서 테스트 가능)
맨 끝 `module.exports`로 내보냄. 테스트할 때 이 블록만 잘라서 `require`.
- **SRS**: `INTERVALS=[1,3,7,14,30,60,120,240]`(일), `nextSrs(s, grade)`, `intervalLabel`
  - `again` → level 0, 내일 / `partial` → level−1, 내일 / `ok` → level+1, INTERVALS[level] / `perfect` → level+2, INTERVALS[level+1]
- **붙여넣기 파싱**: `parseWordLines(text, lang)`, `parseSentenceLines(text)`, `parseJaTerm`, `parsePos`
  - 단어: `단어 - 뜻 - 예문 - 예문 번역` (구분: ` - `, 탭, `|`, 2칸일 때는 `:` `=`도 됨). 뜻 앞 `[명사]`는 품사로 분리
  - 일본어: `漢字 / かな - 뜻` 또는 `漢字(かな) - 뜻`
  - 영어: `English | 한국어 | 메모` (탭 가능). 영어만 있으면 빈칸 채우기 전용
- **채점**
  - `viGrade(input, target)` → `{result: correct|partial|wrong, kind: exact|tone|mark|wrong|empty, diffs}`. NFC 정규화, 성조 부호(U+0300/0301/0303/0309/0323)만 다르면 `tone`, 모음 부호(ă â ê ô ơ ư đ)까지 다르면 `mark`
  - `jaGrade(input, word)` → 한자 표기나 읽기(히라가나) 중 하나와 같으면 정답. 가타카나는 히라가나로 변환해 비교
  - `koGrade(input, meaning)` → 뜻을 `,` `;` `/`로 나눈 것 중 하나, 괄호 무시. 3글자 이상에서 1글자 차이는 `partial`
  - `enBlankGrade` → 대소문자·문장부호 무시, 4글자 이상에서 1글자 오타는 `typo`
  - `pickBlanks(tokens, diff)` → 불용어 제외, 쉬움 1개/중간 2개/어려움 45%
- `findTerm` → 예문 안의 단어 위치(일본어는 활용형 대비 어간도 찾음)

### 4-2. 메인 `<script>` 주요 부분 (위에서부터)
1. **저장소**: `KEY='language-notebook.v1'`, `DEFAULT_SETTINGS`, `mkWord/mkSent`, `sampleData`(예시, `sample:true`), `migrate`(옛 데이터에 새 필드 채우기), `persist()`(저장만) / `save()`(저장+동기화 예약)
2. **변경 추적**: `markDirty(id)`, `touch(item)`(updatedAt 갱신+dirty), `tombstone(item)`(삭제 기록)
3. **언어·모드**: `LANG`, `MODES`(6개: en-blank, en-write, vi-f2k, vi-k2f, ja-f2k, ja-k2f), `LANG_MODES`, `DIR_LABEL`, `SCOPES`
4. **복습 목록**: `memoryList`, `dailyParts`, `oldPicks`, `lastStudyDay`, `poolFor(mode, scope, pos)` (5장)
5. **발음**: `pickVoice`, `speak`, `voiceSettingsHtml` (7장)
6. **Claude에게 묻기**: `askWordPrompt`, `askSentPrompt`, `askLink` → `https://claude.ai/new?q=...` + 클릭할 때 질문을 클립보드에 복사
7. **동기화**: `SKEY='language-notebook.sync'`, `sbFetch`, `signIn/signUp/signOut`, `syncNow`, `applyRemote`, `collectDirty` (6장)
8. **AI(선택)**: `askClaude`(브라우저 직접 호출, `anthropic-dangerous-direct-browser-access` 헤더), `readHandwriting`, `gradeWriting`. 기본 모델 `claude-haiku-4-5`, 선택지 `claude-sonnet-4-6`, 직접 입력 가능
9. **화면**: `render()` → `homeView / exView / libView / addView / settingsView / setupView / sessionView`
   - 문제 화면: `blankView`, `writeView`, `wordView`, `detailCard`, `rateView`
   - 펜슬: `initPad`, `padImage`(Pointer Events, 펜 감지 시 손바닥 터치 무시, 필압)
10. **이벤트**: 모든 버튼은 `data-act="이름"` → `ACT` 객체의 함수. 설정 입력은 `data-set="키"`

### 4-3. 화면 구성
- 하단 탭: **홈 / 예문 / 보관함 / 추가 / 설정**
- 홈: 날짜와 동기화 상태 배지, 요약(기억 복습 N · 일반 복습 M · 연속 학습), 언어 카드 3개(방향 선택 → 기억 복습/일반 복습 버튼 → "다른 방식으로 공부하기"), 외운 단계 그래프(0~8단계, 언어별 색), 이번 주 학습량
- 학습 설정(다른 방식으로 공부하기): 방식, 출제 범위(기억/일반/자유/어려운 것/오늘 틀린 것), 품사, 문제 수 또는 하루 새 단어·예전 단어 수, 답하는 방법(펜슬/키보드/카드 넘기기), 빈칸 난이도, 발음 자동 재생
- 문제 화면: 북마크, 나중에(뒤로 보내기), 정답 후 단어 상세(뜻·품사·성조·예문·메모·단계·틀린 횟수·Claude에게 묻기), 평가 버튼(다시/괜찮음/완벽 + 다음 복습일 표시). 틀린 문제는 같은 회차 끝에 한 번 더 나옴
- 예문 탭: 번역 가리기/원문 가리기, 탭해서 보기, ✓/✗, 북마크
- 보관함: 언어별 목록, 검색, 어려운 것만, 수정·삭제(두 번 눌러 확정)
- 설정: 기기 간 동기화, 발음 목소리, 학습(성조 엄격, 발음 자동, 하루 새 단어, 예전 단어 수), AI(선택), 백업 코드 복사/가져오기, 예시 지우기, 전체 초기화

### 4-4. 디자인
- 색 토큰(`:root`에 밝은 테마, 다크 모드 두 블록): 기본 `--ink #1B2333`, 영어 `--en #2448B8`, 베트남어 `--vi #A33A0A`, 일본어 `--ja #5B3CC4`, 정답/부분/오답 `--good/--warn/--bad`
- 글꼴: 제목 IBM Plex Sans KR, 본문 Noto Sans KR, 영어 Source Serif 4, 베트남어 Be Vietnam Pro, 일본어 Noto Sans JP (Google Fonts)
- 휴대폰 한 열, 900px 이상(아이패드 가로)에서 문제 화면 두 열

---

## 5. 데이터 모델과 복습 규칙

### 5-1. localStorage `language-notebook.v1`
```js
DB = {
  v: 2,
  settings: { apiKey, model, count, strictTone, inputMode:'pen'|'kb'|'flip', blankDiff, autoAudio,
              newPerDay:20, oldPerDay:5, dir:{en,vi,ja}, voice:{vi,ja,en} },
  log: { 'YYYY-MM-DD': 푼 문제 수 },          // 연속 학습, 이번 주 그래프
  words: [ { id, lang:'vi'|'ja', term, reading, meaning, pos, example, exampleKo, memo,
             hard, wrong, lastWrong, created, updatedAt, sample?,
             srs:{ f2k:{level,due,reps}, k2f:{...} },
             seenOn:{f2k:'날짜',...}, firstOn:{...}, wrongOn:{...} } ],
  sentences: [ { id, en, ko, note, tags, hard, wrong, lastWrong, created, updatedAt,
                 srs:{ blank, write }, seenOn, firstOn, wrongOn } ],
  sync: { dirty:{id:시각}, tomb:{id:{at,kind}}, cursor:'서버 시각', lastAt },
  plan: { [mode]: { date, n, ids } }          // 그날의 "예전 단어" 추첨 결과 (기기별)
}
```
- 방향(모드)마다 SRS가 따로임 (베→한과 한→베는 별개 진도)
- 날짜는 항상 **기기 현지 날짜** `ymd(new Date())` (toISOString 금지)
- 새 필드를 추가하면 `migrate()`에 기본값을 넣을 것. **KEY 이름은 바꾸지 말 것** (사용자 데이터가 사라짐)

### 5-2. 기억 복습 `memoryList(mode)`
- 한 번 이상 푼 것(`srs.reps>0`) 중 `due <= 오늘`. **due가 오래된 것부터**(가장 많이 잊었을 것부터)
- 문제 수 제한(10/20/전부)은 앞에서부터 자름

### 5-3. 일반 복습 `dailyParts(mode)` = fresh + wrong + old
- **fresh**: 아직 안 푼 것, 등록 순. 하루 한도 = `newPerDay − 오늘 이미 시작한 수(firstOn==오늘)`
- **wrong**: `wrongOn[모드] == 지난 학습일`. 지난 학습일 = 오늘 이전 `seenOn` 중 가장 최근 날짜(어제가 아니라 마지막으로 공부한 날)
- **old**: 오늘 복습일이 아닌(`due>오늘`) 예전 항목 중 가중 랜덤 `oldPerDay`개. 가중치 = (1+안 본 날수/7) × (1+틀린 횟수×0.5, 최대 6회) × (1+(8−단계)/4) × (북마크면 1.5). **하루 동안 고정**(`DB.plan`)
- 오늘 이미 푼 것(`seenOn==오늘`)은 빠짐 → 기억 복습과 겹쳐도 한쪽에서 풀면 다른 쪽에서 사라짐

### 5-4. 평가 `rate(grade)`
- 항상: `seenOn[모드]=오늘`, 처음이면 `firstOn`, 로그 +1, `touch`
- 다시/부분: SRS 갱신(내일), `wrong++`, `lastWrong`, `wrongOn[모드]=오늘`, 이번 회차 끝에 한 번 더
- 괜찮음/완벽: **복습일이 된 것만** SRS를 올림. 복습일 전인 것(자유 학습, 예전 단어)은 "단계 유지"
- 예시 항목(`sample`)은 동기화에 올라가지 않음

---

## 6. 동기화 (Supabase)

- 설정 키 `language-notebook.sync` = `{url, key, email, session:{access_token, refresh_token, expires_at, email}}`. 백업 코드에 포함되지 않음
- 인증: 이메일+비밀번호 (`/auth/v1/token?grant_type=password`, `/auth/v1/signup`, refresh). 앱 전용 계정이며 GitHub/Supabase 로그인과 별개
- 테이블 `public.items(user_id, id, kind:'word'|'sentence'|'meta', data jsonb, updated_at bigint, deleted bool, server_at timestamptz)` + RLS(본인 행만). `supabase-setup.sql` 참고
- **받기**: `GET /rest/v1/items?server_at=gt.(cursor−5초)` 1000개씩. 항목마다 `updated_at`이 더 새로운 쪽이 이김. `deleted`면 삭제 기록 반영
- **올리기**: `POST /rest/v1/rpc/push_items {rows}` (500개씩). 서버 함수가 `updated_at`이 더 새로울 때만 덮어씀
- 학습 로그는 `meta:log` 한 행, 날짜별 **큰 값으로 합침**
- 처음 로그인하면 `startFresh()`: 이 기기 전체를 dirty로 만들고 전부 받기. 서버에 데이터가 있으면 예시 항목은 지움
- 동기화 시점: 앱 열 때, 변경 3초 뒤, 앱이 백그라운드로 갈 때(변경이 있으면), 다시 앞으로 올 때(20초 이상 지났으면), 온라인 복귀 때
- 화면 갱신: 입력 중이거나 문제를 푸는 중이면 배지만 갱신(`softRefresh`)
- 검증 이력: SQL은 실제 Postgres 16에서 실행 확인. 가짜 서버로 기기 3대 시나리오(추가·수정·삭제·충돌·토큰 만료·새 기기) 통과. 실제 Supabase와의 연결은 사용자가 직접 설정함

---

## 7. 발음 (speechSynthesis)
- `pickVoice(lang)`: 저장된 선택 → 이름에 premium/enhanced/natural/neural/google/향상/고품질/프리미엄 → 로컬 음성 → 첫 번째
- 해당 언어 음성이 **없으면 읽지 않고 안내**(다른 언어 엔진이 읽으면 발음이 틀림)
- 속도: 베트남어 0.8, 나머지 0.9
- 설정 → 발음 목소리: 언어별 선택·들어보기·기기별 설치 방법

---

## 8. 수정·배포 방법 (AI 작업 순서)

1. 저장소를 받습니다: `git clone https://github.com/meso0419-svg/lang-note` (claude.ai에서는 사용자가 "lang-note 저장소 연결해줘"라고 하면 연결)
2. `index.html`을 고칩니다. 새 데이터 필드는 `migrate()`에 기본값을 넣습니다.
3. 점검합니다.
   - 문법: 메인 `<script>`를 잘라 `node --check`
   - 순수 로직: `<script id="core">`를 잘라 Node에서 `require` 후 함수 호출
   - 화면: `python3 tests/days.py`(날짜를 바꿔 가며 복습 시나리오), `python3 tests/synctest.py`(가짜 Supabase로 기기 3대 동기화), `python3 tests/voice.py`(음성 선택) — Playwright + Chromium 필요
4. `sw.js`의 `VERSION`을 1 올립니다. 안 올리면 기기에 옛 버전이 남을 수 있어요.
5. 한국어 커밋 메시지로 `main`에 올립니다 → 1~2분 뒤 GitHub Pages에 반영됩니다.
6. 사용자에게 안내합니다: "각 기기에서 앱을 한두 번 완전히 껐다 켜면 새 버전이 돼요. 단어와 기록은 그대로예요."

### 주의할 점
- **localStorage 키, Supabase 테이블 구조, 항목 id 형식을 바꾸지 말 것** (기존 데이터·동기화가 깨짐)
- 미리보기(claude.ai 아티팩트)에서는 동기화·AI·파일 저장이 막혀 있음. 실제 확인은 GitHub Pages 주소에서
- 아이폰은 반드시 **홈 화면 아이콘**으로 실행해야 데이터가 안전함 (Safari 탭은 저장소가 따로이고 지워질 수 있음)
- 사용자의 Supabase URL·키, API 키, 비밀번호는 저장소나 문서에 절대 적지 않기
- 앱 이름·아이콘을 바꾸면 아이폰은 홈 화면에 다시 추가해야 함

---

## 9. 남은 아이디어 (사용자가 원하면)
- 단어 카드에 **한글 발음 표기** (예: xin chào → 씬 짜오)
- 망각곡선 그래프 / 단어별 기억 유지율(%) 표시
- 동사 활용 연습, 문법 사전 (참고한 "한글 카페" 앱에 있던 기능)
- 일본어 획순 연습
- 단어장 사진 → 텍스트 자동 추출 (AI 비용 발생, 처음엔 보류함)
- 오답 노트 내보내기, 통계 화면 확장

---

## 10. 진행 기록 (요약)
1. 기획: 영어 작문 + 베트남어·일본어 단어. 혼자 사용, 성조 판정 필수, 일본어는 한자·히라가나 모두 인정
2. 디자인 시안(캔버스) → 웹앱으로 결정(Apple 개발자 비용 회피) → 이미지 인식 대신 텍스트 붙여넣기
3. MVP: 빈칸·작문·단어 퀴즈·펜슬·SRS·백업
4. 인스타 "한글 카페" 앱 영상을 분석해 6가지 기능 추가 (Claude에게 묻기, 단어 상세, 학습 설정, 나중에·북마크, 단계 그래프, 예문 탭)
5. 노션 검토 후 Supabase 동기화 추가 (요금·용량 확인: 단어 1개 약 2.4KB 실측)
6. 망각곡선 논의 → 기억 복습 / 일반 복습 개편 (하루 새 단어 한도, 지난 학습일 기준, 약한 예전 단어 가중 추첨)
7. Netlify 대신 GitHub Pages로 배포, 저장소를 Claude와 연결해서 자동 반영
8. 베트남어 발음 문제: 원인은 기기에 베트남어 음성이 없어 영어 규칙으로 읽은 것 → 음성 선택 기능 + 안내 추가. 사용자가 언어팩을 설치한 뒤 아이폰·삼성폰 모두 정상
