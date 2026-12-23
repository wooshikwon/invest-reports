#!/usr/bin/env python3
"""build — 판단 리포트 공개본을 `invest-reports` `invest-reports` 미니 앱(`app.html`)이 읽는 HTML 조각으로 만든다. `run-with-notify.sh`의 `publish_miniapp`이 만든 조각을 게시한다.

사용법: python3 build.py --date 2026-10-19 --index nasdaq [--vault ~/obsidian-vault] [--out .]

`r/{YYYYMMDD}-{지수}/`에 `report.html`과 그림, 이슈 과거 맥락 `history.json`, 요약 카드 값 `cards.json`, 1개월 예측 설명 `outlook.json`을 쓰고 `r/index.json`의 목록을 갱신한다. `invest-reports` 미니 앱은
`start_param`으로 받은 `{YYYYMMDD}-{지수}`를 열어 그 조각을 그리고, 키 없이 열리면 목록에서 가장 늦은 나스닥 리포트를 연다.

공개본에 남으면 안 되는 말(`PUBLIC_FORBIDDEN`)이 리포트에 있으면 공개본을 만들지 않고 멈춘다.

`이벤트 캘린더` 표는 분기·확률·전개 예상 세 열이다. 휴대폰 폭에서 분기 이름이 접히지 않게 열마다
폭과 정렬을 정하는 이름표를 단다.

`이벤트 캘린더` 절에는 앞 리포트들이 적은 이벤트 가운데 리포트 날짜 전에 발표된 이벤트를 모두 넣는다. 리포트가 같은 사안 id의 이벤트를 이미
적었으면 리포트의 표만 둔다. 발표일마다 그날 이벤트를 적은 가장 최근 리포트의 소제목과 표를 쓰고, 더 최근 리포트가 다른 날로 옮겨 적은
사안 id의 이벤트는 뺀다. 그 리포트의 사안 나무(`tree.json`)에서 이벤트의 사안 id를 찾아 뒤 사안 나무의 `resolved`가
그 id로 적은 실제 갈래 줄에 `hit` 이름표를 단다. `resolved`에서는 실제 갈래(`branch`)를 적은 항목만 결과 발표로 읽는다.
`resolved`의 갈래는 갈래 id이므로, 표를 쓴 리포트의 사안 나무에서 그 id의 갈래 이름을 찾아 표의 줄과 잇는다.
갈래 id가 없는 앞 날짜 나무는 사안마다 나무 순서대로 `b1`부터 번호를 붙여 읽고, 갈래 id가 아닌 `resolved` 갈래는 이름으로 읽는다.
실제 갈래 줄의 전개 예상 뒤에는 `resolved`의 실제 전개(`outcome`)를 화살표와 함께 붙인다.
발표일 뒤 첫 리포트에 그 이벤트의 결과를 다룬 이슈가 있으면 실제 갈래 줄에 `리포트 키/이슈 번호`를 `data-result`로 단다.
결과를 다룬 이슈는 그 리포트 바로 앞 리포트가 이벤트의 사안과 같은 사안으로 보는 노드를 `id`나 노드로 가진 이슈다(`data-event`와 같은 기준).
`invest-reports` 미니 앱은 실제 갈래 줄 아래에 "자세히 보기" 단추를 두고, 누르면 그 이슈를 이은 가장 늦은 리포트의 이슈 화면을 연다.
리포트 날짜와 그 뒤 이벤트의 표는 리포트 폴더 `system/display.json` `next`의 갈래 변화(`change`)를 확률 아래 작은 글씨로
붙인다. 표의 분기 이름이 모두 한 사안의 갈래 이름이면 그 사안의 표로 본다. 오르면 `▲`, 내리면 `▼`와 %p 차이를 쓰고,
변화가 없으면 `–`, 어제 나무에 없던 갈래는 `신규`, 오늘 다시 정의한 갈래는 `재정의`를 쓴다.
이벤트 소제목마다 발표가 주가에 닿는 뉴욕 정규장 거래일(`scenario_tree.reaction_session`)을 `data-day`로, 뉴욕 발표일을 `data-announced`로 달고
제목에서는 날짜를 지운다. `invest-reports` 미니 앱은 `data-day`로 날짜 띠를 그리고 같은 거래일 이벤트를 한 장에 모은다.
예측과 예측과 일정 카드도 같은 거래일에 일정을 두므로, 두 그림의 날짜가 같다. 제목 위에는 사안 나무의 발표 시각(`announced`)을 한국 시각(KST)으로 적는다.
발표 시각이 수집기가 채운 기본값(`PLACEHOLDER_TIMES`)이거나 사안 나무에 없으면 장전·장중·장후만 적고,
뉴욕 발표일이 거래일과 다르면 그 앞에 `12/09(수) 장후`처럼 발표일을 붙인다.
중요도는 `data-level`로 달아 `invest-reports` 미니 앱이 날짜 띠에 점으로 그린다.

`미국 거시 지표` 절의 지표 소제목에는 그날 지수 폴더의 `market-data.json`·`macro-data.json`에서 뽑은 카드 값을 `data-card`로 단다.
하이일드 스프레드는 앞 12주 지수 폴더의 같은 JSON에서 주마다 마지막 값을 함께 뽑아 막대 그림으로 그린다.
유가는 그날 `market-data.json` `market.WTI`의 지난 1년 일별 정산가(`daily_close`)를 선 그림으로 그린다.
정산가를 적지 않은 배치는 `reference.db`의 WTI 종가에서 그 배치 미국 장 날짜까지 1년을 잘라 값·1년 백분위·선 그림을 만든다.
카드 값은 탭 이름, 값과 단위, 상태 이름과 색, 기준일(미국 장이 마감한 한국 날짜), 보조 값을 적은 한 줄, 그림 종류와 그림 입력, 물음표 단추의 설명이다.
값이 없는 지표에는 카드 값을 달지 않는다.
`invest-reports` 미니 앱은 카드 값으로 지표마다 카드를 그려 한 장씩 넘기게 하고, 카드 값이 없는 소제목은 지운다.
공개본이 있는 그 지수 리포트 가운데 가장 늦은 날짜에서 `REWIND_DAYS`일 안의 리포트 날짜마다 같은 카드 값에서 탭 이름과 설명을 뺀 값을
`r/rewind-{지수}/indicators.json`에 쓴다. 미니 앱은 지표 카드의 그림과 해설 사이에 날짜 슬라이더를 두고, 슬라이더를 옮기면
그날 카드 값으로 그 카드의 기준일·값·그림을 다시 그린다. 해설은 리포트 날짜의 해설을 그대로 둔다.

`상세 이슈 해설` 절의 번호 붙은 이슈 소제목에는 리포트 폴더 `system/issues.json`에서 그 번호의 `id`를 `data-issue`로 단다.
`id`는 Main이 그 이슈로 묶은 사안 나무 노드 가운데 반영 정도가 가장 큰 노드의 이름이므로, 날짜가 다른 리포트에서 같은 사안을 다룬 이슈는 같은 값을 갖는다.
바로 앞 리포트의 `이벤트 캘린더` 절이 적은 이벤트 가운데 앞 리포트 날짜부터 리포트 날짜 전날까지 발표된 이벤트의 결과를 다룬 이슈 소제목에는
그 이벤트 이름을 `data-event`로 단다. 이벤트의 사안 id는 앞 리포트 사안 나무에서 이벤트의 사안(`item`)이고, 앞 리포트 `system/issues.json`에서
그 사안을 노드로 묶은 이슈의 노드도 같은 사안으로 본다. 오늘 이슈의 `id`나 노드가 그 사안 가운데 하나이면 그 이벤트의 결과를 다룬 이슈다.
트리거 노드(`trigger:`)는 여러 사안에 걸치므로 사안으로 보지 않는다. 한 이슈에 이벤트가 여럿이면 이름을 ` · `로 잇는다.
그 이벤트가 모두 중요도 낮음이면 `data-event-level="low"`도 단다.
`invest-reports` 미니 앱은 그 이슈 상자에 외곽선을 두르고 외곽선 위쪽 왼쪽에 "10월 CPI 결과"처럼 이벤트 이름표를 단다.
외곽선과 이름표는 날짜 띠의 별처럼 중요도 높음·보통 이벤트면 지수색, 낮음 이벤트만이면 회색으로 칠한다.
번호 붙은 이슈마다 그 `id`를 노드로 묶은 앞 날짜 이슈를 `r/{키}/history.json`에 그 `id`를 키로 적는다. 앞 날짜 이슈는 그날 `system/issues.json`의
`nodes`에 오늘 `id`가 든 이슈이고, 내용(`html`)은 그날 공개본 `report.html`의 이슈 조각을 그대로 쓴다. 값에는 오늘을 포함한 모든 날짜의
날짜(`day`)와 이슈 해설 소제목(`title`)을 날짜 순으로 적고, 오늘 항목의 내용은 비운다. 앞 날짜 이슈가 없는 이슈는 적지 않고, 적을 이슈가 없으면 파일을 쓰지 않는다.
`invest-reports` 미니 앱은 이 값으로 이슈 그림과 이슈 해설 사이에 오늘부터 앞 날짜 순으로 히스토리 상자를 그리고, 소제목을 누르면 이슈 문단을 그날의 내용으로 바꾼다.
사안을 나누거나 합쳐 만든 사안은 `from`에 원래 사안 id를 적는다. 이벤트 캘린더와 이슈 히스토리는 이 계보로 날짜를 잇는다(`issue_lineage`).
앞 리포트의 사안은 그 사안에서 `from`으로 이어진 뒤 사안과 같은 사안이고, 노드(`item`)는 그 항목 사안이 `from`으로 거슬러 오르는 앞 사안의 항목과 같은 사안이다.
뒤 사안이 `resolved`에 적은 실제 갈래는 앞 사안 갈래 가운데 같은 공통 결과(`outcome`)를 가리키는 갈래로 읽는다.
번호 붙은 이슈 소제목 뒤에는 리포트 폴더의 본문 그림 `assets/issue-{번호}-1.webp`를 그림 묶음에 넣는다. 그림 위에 `AI 생성 이미지` 표시를 얹고,
`system/issue-images.json`에 그 그림의 사진 설명(`caption`)이 있으면 그림 아래 캡션에 쓴다. 목록 그림 `assets/issue-{번호}-2.webp`가 있으면 공개본에 옮기고
그 주소를 이슈 소제목의 `data-cover`에 적는다. 그림은 `run-with-notify.sh`가 ⑨의 이슈 이미지 선정 결과로 만든다. `invest-reports` 미니 앱은
목록 그림을 상세 이슈 해설 목록에, 본문 그림을 이슈 문단에 싣고, 목록 그림이 없는 이슈는 목록에도 본문 그림을 싣는다.
이슈 소제목 바로 뒤의 `요약: {문장}` 문단은 이슈의 요약이다. 그 문장을 이슈 소제목의 `data-summary`에 적고 문단은 지운다. 미니 앱은 요약을 목록의 제목 아래, 그림 위에 쓴다.
이슈 해설 말머리 뒤 문단 사이에는 리포트 폴더 `system/issue-charts.json`의 카드 값을 `issue-chart` 그림의 `data-card`로 넣는다.
카드 값은 ⑨의 이슈 그래프 agent가 설계하고 `issue_charts.py fill`이 채우며, 카드 값이 없는 그래프는 넣지 않는다.
그래프는 설계의 `after`번째 문단 다음에 들어가고, 문단이 그보다 적으면 마지막 문단 다음에 들어간다. 본문 소제목은 문단으로 세지 않고,
그 문단 바로 뒤가 소제목이면 그래프는 바로 뒤가 소제목이 아닌 다음 문단 뒤에 들어간다.
`invest-reports` 미니 앱은 카드 값으로 `미국 거시 지표` 카드와 같은 모양의 선 그래프·막대 그래프·표 카드를 그린다.
리포트 폴더 `system/terms.json`이 있으면 마크다운을 공개본으로 바꾸기 전에 그 자리마다 용어 표기를 `term` 단추로 감싸고,
대표 표기를 `data-term`에, 단어표 설명을 `data-desc`에 단다. 자리는 ⑧의 교정 agent가 `glossary.py scan`·`check`로 문맥을 확인해 고른
(절, 묶음 제목, 표기, 묶음 안에서 몇 번째 표기인지)이고, 리포트를 맞춰 보는 방식은 invest-report `glossary.py`의 `mark`를 그대로 쓴다.
리포트가 판정 뒤에 바뀌어 찾지 못한 자리는 감싸지 않고 표준 오류로 알린다. `invest-reports` 미니 앱은 단추에 점선 밑줄을 긋고,
누르면 용어 아래에 대표 표기와 설명을 담은 말풍선을 연다.
`상세 이슈 해설` 절은 리포트의 다른 절과 따로 `issue_section`이 HTML로 바꾼다. 이 함수는 기사 문서(`report.md`나 종목 뉴스 세션 폴더의 `news.md`)와 그 폴더를 받아
용어 단추와 이슈 그래프 카드를 넣고, 공개본 금지어는 검사하지 않는다. 기사 본문의 소제목(`#####`)은 이슈 본문 안의 `h5`가 된다.
종목 뉴스 배치는 `issue_articles`로 기사마다 번호, 제목, 제목과 이슈 해설 말머리 사이 목록의 소제목 줄, 머리 줄, 머리 줄 뒤 본문 HTML을 받아 뉴스 Worker에 올린다.
`invest-reports` 미니 앱은 `h5`를 이슈 본문의 소제목으로 그리고, 이슈 목록 상자의 미리보기 글에는 쓰지 않는다.

`r/index.json`에는 리포트마다 제목, 날짜 줄(`day`), 리포트를 처음 만든 시각(`written`), 항목을 마지막으로 쓴 시각(`updated`)을 서울 시각으로 적는다.
항목에는 판단의 날짜 지점(`point`)도 적는다. 날짜 지점은 리포트 폴더 `path-bands.json`의 `price_base_date` 다음 뉴욕 정규장 세션 날짜이고(`judgment_point`),
한국 토요일 리포트와 월요일 리포트는 같은 날짜 지점을 갖는다.
앞 날짜 리포트의 이슈가 뒤 리포트 이슈의 히스토리에 들면, 앞 날짜 리포트 항목의 `later`에 그 이슈 번호를 키로 히스토리를 가진
가장 늦은 리포트의 `리포트 키/이슈 번호`를 적는다. 미니 앱의 "자세히 보기" 단추는 이 값으로 이슈의 가장 늦은 히스토리를 연다. `invest-reports` 미니 앱은 제목 위
작은 글씨로 날짜 줄을 그린다. 같은 리포트를 다시 만들어도 처음 만든 시각은 그대로 둔다.
`parts`에는 그 리포트 폴더에 쓴 `history`·`cards`·`outlook` JSON의 이름을 적는다. 미니 앱은 `parts`에 적힌 JSON만 받고, `parts`가 없는 지난 리포트에서는
`report.html` 안의 `issue-history` 템플릿과 `<script type="application/json" id="cards">` 조각에서 같은 값을 읽는다.
`invest-reports` 미니 앱의 달력은 같은 목록에서 그 지수의 리포트 날짜를 찾아 흰 글자로 쓰고, 날짜 아래에 `moves`의 `session`을 적는다.
달력 위 `나스닥 | 바이오` 단추로 지수를 바꾸면 달력은 그 지수의 리포트 날짜로 다시 그려지고, 날짜를 누르면 그 날짜의 그 지수 리포트가 열린다.
`moves`에는 리포트 날짜 전날 정규장 종가의 앞 세션 종가 대비 등락률(`session`, %)과 기준 가격의 기준 가격 날짜 종가 대비
등락률(`after`, %), 기준 가격 날짜의 환산 종가(`close`, 달러)와 기준 가격(`base`, 달러)을 적는다. 전날이 휴장일이면 `session`은 `null`이다.
두 등락률과 두 가격은 `path-bands.json`의 ^NDX·^NBI 환산 가격과 `reference.db` 환산 종가로 재므로 판단 기록과 같은 눈금이다.

`r/market.json`의 `map`에는 지수마다 비중 상위 20종목(나스닥 100, 나스닥 바이오테크놀로지)의 한글 이름, 주식 수, 날짜별 종가를 적는다(`market`, `index_map`).
종목마다 `reference.db` `stock_name`의 기사에서 부르는 이름(`call`), 별칭(`aliases`, 토스 한글 이름이 다르면 그 이름도 든다), 일반 낱말과 겹치는지(`ambiguous`)도 적는다.
표에 없는 종목은 토스 한글 이름을 부르는 이름으로 쓴다. 뉴스 상세는 이 값으로 본문의 종목 이름을 종목 상세로 잇는다.
날짜별 애프터장 마지막 체결가도 적는다. 마지막 날짜의 값은 그날 애프터장이 끝난 뒤(20:00 ET) 받고, 앞 날짜의 값은 앞서 쓴 `r/market.json`에서 옮긴다(`after_prices`).
`invest-reports` 미니 앱의 시장 페이지는 리포트 지수의 값으로 맨 위 `한 눈에 보기` 절에 시가총액을 칸 넓이로, 전 거래일 대비 등락률을 칸 색으로 쓴 지도를 그리고,
슬라이더로 지난 석 달의 리포트 날짜를 고르면 그 날짜 전날의 종가로 지도를 다시 그린다. 그 날짜 전날의 애프터장 값이 있으면 절 제목 오른쪽의
`정규장 | 애프터마켓` 단추로 칸 값과 색을 애프터장 체결가와 정규장 종가 대비 등락률로 바꾼다.
프리장·정규장 값, 애프터장 값, 판단 배치 진척률, 지수 값 네 실시간 값은 저장소에 커밋하지 않고 invest-live Worker(`worker/live.js`)의 DO에
`premarket`·`afterhours`·`progress`·`index` 이름으로 쓴다. `premarket`·`afterhours`·`index`는 live.py가 1분마다 쓰고, `progress`는 `--progress`가 쓴다(`post_live`).
미니 앱과 이 모듈은 Worker의 `GET /`로 네 값을 한 응답으로 받는다(`read_live`).
`premarket` 값에는 지수마다 뉴욕 세션 날짜를 키로 그날 프리장과 정규장의 마지막 체결가를 적는다. 값은 지수 ETF의
앞 세션 정규장 종가 대비 비율(`ratio`), 지도 종목마다의 체결가(`stocks`), 값을 받은 시각(`time`), 앞 세션 날짜(`session`)와 그 시각의 세션(`phase`),
날짜 지점(`point`, 키와 같은 뉴욕 세션 날짜)이다. 정규장 값에는 ^NDX·^NBI의 그날 정규장 1분봉 종가로 만든 시가·고가·저가·종가를
앞 세션 지수 종가 대비 비율로 적는다(`ohlc: {open, high, low, close}`). 정규장 값에는 지도 종목마다 그날 정규장의 [시가, 고가, 저가](`bars`)도 적는다.
시가는 정규장 첫 회차의 체결가이고 고가·저가는 1분 회차마다 받은 체결가의 최고·최저라, 회차 사이의 순간 고가·저가는 담지 못한다.
live.py는 프리장이 열릴 때부터 정규장이 닫힐 때까지 1분마다 값을 쓰고, 정규장이 열리면 첫 회차가 프리장 값을 정규장 값으로 덮으며,
정규장이 닫힌 뒤에는 마감 값을 한 번 받아 그대로 둔다. 덮기 전 프리장 마지막 값은 정규장 값의 `pre`에 옮긴다.
미니 앱의 머리 상자와 주가 카드는 날짜 지점마다 정규장 값, 프리장 값, 선물 시간대 값, 앞 세션의 애프터장 값 순으로 있는 값 하나를 쓴다.
머리 상자는 위 줄에 판단의 기준 가격 날짜 종가를, 아래 줄에 다음 날짜 지점의 프리마켓, 선물시장, 애프터마켓 값 가운데 하나를 쓰고, 정규장 값이 들어오면 아래 줄을 지우고 위 줄을 정규장 값으로 바꾼다.
주가 카드는 위 줄 오른쪽에 `정규장 | 애프터마켓`, `정규장 | 선물시장`, `정규장 | 프리마켓` 가운데 한 쌍의 단추를 두고, 정규장 다음 단추를 고르면 값과 등락률을 회색으로 쓰고
그림에 그 값을 점선이나 잠정 봉으로 그린다. 잠정 봉은 프리장·선물 시간대·애프터장 값이면 회색이고, 정규장 값이면 `ohlc`로 등락 색을 쓴다.
날짜 줄의 시각은 값을 받은 시각을 보이는 날짜 0시부터 센 서울 시각으로 쓰므로 `-00:30`처럼 시작할 수 있다.
지도와 종목 상세 페이지의 주가 카드도 머리 상자·주가 카드와 같은 날짜 지점 사슬을 종목 체결가로 읽는다. 확정 종가 뒤 날짜 지점마다 앞 세션의 애프터장, 주간거래, 프리장,
정규장 값을 차례로 잇고, 정규장 값이 있으면 그 값이 마지막 정규장이 된다. 정규장 다음 값이 있으면 `정규장 | 애프터마켓·주간거래·프리마켓` 단추 한 쌍을 두고 그 값과
마지막 정규장 대비 등락률을 쓰며, 없으면 단추 없이 마지막 정규장 값과 앞 종가 대비 등락률을 쓴다. 지도와 두 카드는 처음에 정규장 다음 값을 고른다.
`afterhours` 값에는 지수마다 뉴욕 세션 날짜를 키로 그날 애프터장의 마지막 체결가를 같은 모양(`ratio`, `stocks`, `time`)으로 적고,
날짜 지점(`point`)에는 XNYS 달력의 다음 세션 날짜를 적는다.
live.py가 정규장 마감 값을 고정한 회차부터 애프터장이 닫히는 20:00 ET까지 1분마다 쓰고, 지도 날짜보다 앞 날짜의 값은 지운다.
애프터장이 닫힌 20:00 ET부터 다음 세션 프리장이 열리는 04:00 ET까지는 선물 시간대다. 그동안 나스닥 선물 NQ=F가 새 1분봉을 낼 때마다
live.py가 나스닥 애프터장 값에 선물 시간대 값 `futures`를 붙인다. `futures`의 `ratio`는 애프터장 마지막 비율 × NQ=F 등락 비율이고,
`time`은 NQ=F 마지막 1분봉이 끝난 시각이다. 바이오 값에는 `futures`가 없다.
같은 시간대에 live.py가 두 지수의 애프터장 값에 지도 종목의 토스 주간거래(블루오션) 체결가 `overnight`(`time`, `stocks`)를 붙인다.
지도와 종목 상세 페이지는 이 값을 사슬의 애프터장 값 다음, 프리장 값 앞 세션으로 쓰고 "주간거래"라고 쓴다. 지수 값은 그대로 선물 값을 쓴다.
`index` 값에는 ^NDX·^NBI·CL=F마다 마지막 1분봉의 가격(`price`)과 시각(`time`), 그 값을 받은 시각(`loaded`)을 적는다. 미니 앱은 이 값을 쓰지 않는다.
미니 앱의 머리 상자와 주가 카드는 날짜 지점마다 애프터장, 선물 시간대, 프리장, 정규장 순서로 가장 늦은 값을 쓰고, 선물 시간대 값은 "선물시장"이라고 쓴다.
지도와 종목 상세 페이지는 `r/market.json`의 애프터장 체결가가 아직 없는 종목에 이 체결가를 쓴다.
지도 칸을 누르면 칸 위 말풍선에 종목 이름, 종가와 등락률, 설명 첫 문장을 적고, 말풍선의 `자세히 보기` 단추는 `?stock=심볼` 종목 상세 페이지를 연다.
종목 상세 페이지는 지도에서 고른 세션(`session`)을 받아 같은 세션으로 연다.
`r/stocks/{심볼}.json`에는 종목 상세 페이지의 값으로 한글 이름, 업종, 설명, 지도 지수와 그 지수 안 시가총액 순위, 1년 종가, 공시 카드 세 장(실적·매출 구성·최근 공시),
대표 이미지 세~다섯 장의 주소와 사진 설명을 적는다(`stock_pages`). 대표 이미지는 `STOCK_IMAGES`의 `{심볼}-{순번}.webp`를 `r/stocks/`로 복사한다.
종목 상세 페이지는 맨 위에 대표 이미지를 싣고, 이슈 상세 페이지의 틀로 주가 카드를 그리고, `기업 설명` 절에 설명을, `공시 상세` 절에 공시 카드를 탭 세 개로 그린다.
`r/candles.json`에는 지수마다 날짜를 키로 ^NDX·^NBI 야후 일봉의 [시가, 고가, 저가]를 그날 종가로 나눈 비율을, `oil`에 WTI 선물(CL=F)의 같은 비율을 적고,
`r/stocks/{심볼}.json`의 `candles`에는 같은 비율을 종가와 같은 순서로 적는다(`candle_ratios`). 주가 카드의 종가는 ETF 눈금을 지수 눈금으로 늘린 값이고
종목 종가는 토스 종가로 메운 값이라, 미니 앱은 비율을 카드의 종가에 곱해 봉을 그린다. 주가 카드와 종목 상세 페이지의 주가 카드는 그림 아래 −·+ 단추 줄 오른쪽 끝에,
미국 거시 지표의 유가 카드는 그림 아래 줄 오른쪽 끝에 선·봉 단추를 둔다. 봉 그림은 3년·2년 기간은 월봉, 1년은 주봉, 6개월·3개월은 일봉으로 그린다.
처음에는 봉 그림이고, 고른 그림 종류는 기기에 남겨 다른 리포트와 종목에도 쓴다.

`system/simulation.json`의 `quantiles`에 5% 값이 있는 리포트는 요약 절 세 그림을 그림 파일 대신 값으로 그리고, 카드 값을
`r/{키}/cards.json`에 적는다. 카드 값은 `PRICE_YEARS`년 종가와 날짜, 지난 리포트가 예측한 25거래일 뒤 가격,
그날 25·50·75% 가격, 10~90% 수익률 분위수와 사안 일정, 체류 적분 밀도를 담는다(`summary_cards`). 종가와 가격은 예측을 계산한
ETF 눈금을 지수 눈금으로 늘려 적는다(`card_scale`). 공개본이 있는 그 지수 리포트
가운데 가장 늦은 날짜에서 `REWIND_DAYS`일 안의 카드 값 리포트는 되감기 날짜가 되고, `r/rewind-{지수}/cards.json`에 날짜마다
같은 판단 값과 그날 기준 가격 뒤의 실제 종가 수익률(%)을 쓴다. 프레임마다 날짜 지점(`point`)을 적고, 같은 날짜 지점의 리포트가 둘이면
늦은 리포트의 프레임 하나만 둔다. `invest-reports` 미니 앱은 카드 값으로 그림 카드를
그리고, 슬라이더를 옮기면 그날 판단 값으로 세 카드를 다시 그린다.

`1개월 지수 방향 예측` 절에 `OUTLOOK_SECTIONS`의 세 소제목(현재 상태, 주요 분기와 예측, 종합 시나리오)이 모두 있으면
`r/{키}/outlook.json`에 날짜 지점(`point`)과 세 절의 HTML(`sections`)을 적는다(`outlook_sections`). 절마다 소제목부터 다음 소제목 앞까지의
공개본 HTML을 그대로 옮기고, 세 소제목 가운데 하나라도 없는 리포트에는 파일을 쓰지 않는다.

`--market`은 리포트를 만들지 않고 시장 페이지와 종목 상세 페이지의 값(`r/market.json`·`r/stocks/`·`r/candles.json`)만 다시 쓴다.
cron은 뉴욕 정규장이 닫힌 뒤 한 번 불러 지도와 종목 상세 페이지의 종가를 판단 배치 전에 그날 세션까지 늘린다.
그 회차는 애프터장이 끝나기 전에 돌므로 마지막 날짜의 애프터장 체결가는 리포트를 만들 때 단다.
날짜 줄 끝에는 `updated`와 리포트 날짜의 프리장 값, 리포트 날짜 앞 세션의 애프터장 값의 체결 시각 가운데 가장 늦은 시각을 적는다.
미니 앱은 `상세 이슈 해설` 절의 이슈 목록 위에 분석 완료 시각을 "11/17 11:43 KST"처럼 적고, 그 시각에는 리포트 항목의 `written`을 쓴다.
`progress` 값에는 그날 지수 폴더에 판단 배치의 입력(`input-manifest.json`)이 있고 `r/index.json`에 그날 리포트 항목이 아직 없는 지수마다 판단 배치가 닿은 단계(`step`), 그 단계에 닿은 시각(`since`), 배치를 시작한 시각(`start`)을 적는다(`progress`).
단계는 `PROGRESS_MARKS`의 파일이 그날 지수 폴더에 생긴 차례로 정하고, `plan`에는 지난 `PROGRESS_SESSIONS`개 세션의 도구 호출 요약에서 잰 단계마다 걸린 분의
중앙값을 시작부터 누적해 적는다(`progress_plan`). ⑥의 공통 사건 조정 단계(`COORDINATION_MARKS`)는 지난 세션의 그 파일이 바뀐 시각으로 잰다.
cron이 판단 배치 동안 10분마다 부르고, 값이 바뀐 회차만 쓴다.
미니 앱은 분석 중 스티커에 지금 단계의 누적 분과 그 단계에 머문 분으로 `분석 중 NN%`를 적고, 단계의 몫을 넘기지 않으며 99%에서 멈춘다.
"""
import argparse
import datetime as dt
import functools
import hashlib
import html
import json
import math
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

import exchange_calendars
from PIL import Image

ROOT = Path(__file__).resolve().parent
EMBED_RE = re.compile(r"!\[\[([^\]|]+)(?:\|[^\]]*)?\]\]")
TABLE_RE = re.compile(r"<table>.*?</table>", re.DOTALL)
ROW_RE = re.compile(r"<tr\b[^>]*>(.*?)</tr>", re.DOTALL)
CELL_RE = re.compile(r"<t([hd])\b[^>]*>(.*?)</t\1>", re.DOTALL)
EVENT_HEADER = ["분기", "확률", "전개 예상"]
EVENTS_TITLE = "이벤트 캘린더"
# 이벤트 소제목 앞의 발표일. `2026-10-21(수)`, `2026-10-21(수)~10-28(수)`, `10/26(월) 장전` 꼴이다.
EVENT_DAY_RE = re.compile(r"^(?:(\d{4})-)?(\d{1,2})[-/](\d{1,2})\([^)]*\)(?:~\S+)?\s*(?:(장전|장중|장후)\s+)?")
LEVEL_RE = re.compile(r"\s*`중요도 ([^`]*)`")
LEVELS = {"높음": "high", "보통": "mid", "낮음": "low"}  # 소제목 중요도 표식의 말과 `data-level` 값
LOOKBACK = 7  # 발표 시각을 찾을 때 리포트 날짜 뒤로 보는 리포트 날짜 수
# 사안 나무에 발표 시각이 없는 이벤트를 소제목의 장 구분으로 거래일에 둘 때 쓰는 뉴욕 시각. `PLACEHOLDER_TIMES`의 장 구분 시각이다.
PHASE_TIMES = {"장전": "08:00", "장중": "12:00", "장후": "16:00"}
REGULAR_OPEN, REGULAR_CLOSE = "09:30", "16:00"  # 뉴욕 정규장 시각. 발표 시각을 장전·장중·장후로 나눈다
# 발표 시각을 모를 때 채우는 뉴욕 시각. 실적의 장전(bmo)·장후(amc) 단서는 `calendar_store.py`가 08:00·16:05로,
# 장중(dmh)은 `render_inputs.py`가 12:00으로 채우고, 단서가 없는 발표는 16:00으로 적는다. 이 시각은 장 구분만 적는다.
PLACEHOLDER_TIMES = {"08:00", "12:00", "16:00", "16:05"}
NEW_YORK, SEOUL = ZoneInfo("America/New_York"), ZoneInfo("Asia/Seoul")
# 리포트 제목 끝의 날짜 줄. `나스닥 리포트 2026-10-22 (목)` 꼴이다.
TITLE_RE = re.compile(r"^(.*\S)\s+(\d{4}-\d{2}-\d{2} \([^)]*\))$")
REWIND_DAYS = 90  # 되감기 슬라이더가 거슬러 가는 날짜 범위
CARD_QUANTILES = (10, 25, 50, 75, 90)  # 예측과 예측과 일정 카드가 그리는 수익률 분위수
PRICE_YEARS = 3  # 주가 카드가 그리는 종가 기간(년)
# 시장 페이지의 지수 지도가 되감기 날짜의 첫날보다 앞서 종가를 받는 날 수다. 첫날의 앞 두 세션이 들도록 일주일을 더 받는다.
MAP_LEAD_DAYS = 7
STOCK_DAYS = 366  # 종목 상세 페이지의 주가 카드가 그리는 종가 기간(일)
OIL_TICKER = "CL=F"  # 미국 거시 지표 유가 카드의 WTI 선물 야후 심볼
AFTER_OPEN, AFTER_CLOSE = dt.time(16), dt.time(20)  # 뉴욕 애프터장이 열리고 닫히는 시각. 지도와 머리 상자의 애프터장 값은 닫히는 시각까지의 마지막 체결가다
PREMARKET_OPEN, PREMARKET_CLOSE = dt.time(4), dt.time(9, 30)  # 뉴욕 프리장이 열리고 닫히는 시각. 끝 시각이 닫히는 시각 뒤인 `premarket` 값은 정규장 값이다
# 판단 배치의 진척률 단계. [단계에 닿으면 그날 지수 폴더에 생기는 파일, 지난 세션 도구 호출 요약에서 그 단계의 첫 Main 호출]이다.
# 차례로 입력 렌더링, ④ Main 읽기의 결과 초안, ⑥ 판정, ⑥ 공통 사건 조정, ⑥ 조정을 마친 변경안, ⑧ 리포트, ⑧ 교정, ⑨ 이슈 이미지와 그래프, 세션 끝, 리포트 게시다.
PROGRESS_MARKS = [("input-manifest.json", None), ("system/form-draft.md", r"^Write\s.*/form-draft\.md"), ("scratchpad.md", r"^Write\s.*/scratchpad\.md"),
                  ("system/cards-first.json", None), ("system/confirmed-events.json", None),
                  ("report.md", r"^Write\s.*/report\.md"), ("system/report-draft.md", r"^Agent\[invest-style\]"),
                  ("system/issue-images.json", r"^Agent\[invest-(image|chart)\]"), ("system/invest-report-{index}-tools.log", None), (None, None)]
PROGRESS_SESSIONS = 10  # 진척률 단계마다 걸리는 분을 잴 때 쓰는 지난 세션 수
# ⑥의 공통 사건 조정 단계. 첫 추정 카드를 낸 때와 확정값을 받은 때에 생기는 파일이다. 카드를 낸 배치에만 생기므로,
# 지난 세션에 그 파일이 없으면 그 단계에 걸린 분을 0으로 잰다.
COORDINATION_MARKS = ("system/cards-first.json", "system/confirmed-events.json")
STOCK_IMAGES = Path.home() / "data" / "invest-reports" / "stock-images"  # invest-stock-profile 스킬이 고르고 `profile_store.py --draw`가 그린 대표 이미지
TICK_STEP = 5  # 예측과 예측과 일정 카드 가로축 날짜의 거래일 간격
INDICATORS_TITLE = "미국 거시 지표"
ISSUES_TITLE = "상세 이슈 해설"
ISSUES_RE = re.compile(rf"^## {ISSUES_TITLE}\s*$.*?(?=^#{{1,2}} |\Z)", re.MULTILINE | re.DOTALL)  # 마크다운의 `상세 이슈 해설` 절
ISSUES_MARK = "<!-- 상세 이슈 해설 -->"  # 리포트 마크다운에서 `상세 이슈 해설` 절을 빼고 남기는 자리. pandoc이 그대로 옮긴 자리에 `issue_section`의 HTML을 넣는다
OUTLOOK_TITLE = "1개월 지수 방향 예측"
OUTLOOK_SECTIONS = ("현재 상태", "주요 분기와 예측", "종합 시나리오")  # `outlook.json`에 옮기는 설명 세 절의 말머리
PANDOC = ["pandoc", "-f", "gfm", "-t", "html5", "--wrap=none"]  # 마크다운을 HTML 조각으로 바꾸는 명령
HISTORY_RE = re.compile(r'<template class="issue-history">.*?</template>\s*', re.DOTALL)
UP, DOWN, NEUTRAL = "#ff5c5c", "#5b9bff", "#ffffff"  # 오름·내림·중립 색. 오름·내림 색은 `app.html`의 등락 색과 같다
# 지표 카드의 구간. [구간 끝값, 색, 구간 이름]이고, 지금 값이 든 구간의 이름과 색이 카드의 상태다.
FEAR_GREED_ZONES = [[25, DOWN, "극단 공포"], [45, DOWN, "공포"], [55, NEUTRAL, "중립"], [75, UP, "탐욕"], [100, UP, "극단 탐욕"]]
WEEKS = 12  # 하이일드 스프레드의 막대 그림이 거슬러 그리는 주 수
RATE_MOVE_BP = 12.5  # 다음 회의까지 누적 변화가 이 bp 이상이면 인상 예상, 음수로 이 값 이하면 인하 예상
RATE_STEP_BP = 25  # 연준이 기준금리를 한 번에 바꾸는 폭. 금리 경로 그림은 이 폭의 위아래 높이에 점선 가로선을 긋는다
RATE_RANGE_BP = 100  # 금리 경로 그림의 세로축 상한. 회의 세 번의 누적 변화는 보통 ±1%p 안에 들고, 넘는 막대는 축 끝에서 자른다
LIVE_URL = "https://invest-live.wonwooshik.workers.dev"  # 실시간 값 Worker 주소. `GET /`가 DO의 네 값을 돌려준다
PUBLIC_FORBIDDEN = ("집행", "계좌", "주문", "배율")  # 공개본에 남으면 안 되는 말. invest-report `report-template.md`가 정한다


def glossary(vault: Path):
    sys.path.insert(0, str(vault / "agent/skills/tool/invest-report/scripts"))
    import glossary as module
    return module


def predictions_chart(vault: Path):
    sys.path.insert(0, str(vault / "agent/skills/tool/invest-report/scripts"))
    import predictions_chart as module
    return module


def scenario_tree(vault: Path):
    sys.path.insert(0, str(vault / "agent/skills/tool/invest-report/scripts"))
    import scenario_tree as module
    return module


def render_inputs(vault: Path):
    sys.path.insert(0, str(vault / "agent/skills/tool/invest-report/scripts"))
    import render_inputs as module
    return module


def versioned(path: Path, out: Path) -> str:
    return f"{path.relative_to(out).as_posix()}?v={hashlib.sha256(path.read_bytes()).hexdigest()[:10]}"


def actual_returns(db: Path, ticker: str, days: list[str], base: float, scale: float, until: str) -> list[float]:
    """기준 가격 날짜 뒤 `until`까지의 거래일마다 기준 가격 대비 종가 수익률(%). 첫 값은 출발점 0이고 종가가 있는 날까지 잇는다.

    `base`는 `scale`을 곱한 눈금의 기준 가격이고, 종가에도 `scale`을 곱해 같은 눈금에서 나눈다.

    `until`은 가장 늦은 리포트의 기준 가격 날짜다. 그 리포트를 만든 뒤에 확정된 종가는 잇지 않는다.
    """
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        closes = dict(con.execute(
            f"SELECT price_date, close FROM market_price WHERE ticker=? AND price_date IN ({','.join('?' * len(days))})",
            (ticker, *days)).fetchall())
    finally:
        con.close()
    values = [0.0]
    for day in days[1:]:
        if day > until or day not in closes:
            break
        values.append(round((closes[day] * scale / base - 1) * 100, 3))
    return values


def card_scale(index: str, vault: Path) -> float:
    """주가 카드가 ETF 환산 종가에 곱해 지수 눈금으로 늘리는 배율. 마지막으로 겹치는 날의 `observation` 지수 종가 ÷ `market_price` 환산 종가다.

    `market_price`의 QQQ·IBB 행은 지수 수익률을 ETF 눈금으로 환산한 값이라, 이 배율은 날짜와 관계없이 일정하다.
    """
    bands = predictions_chart(vault).path_bands
    con = sqlite3.connect(f"file:{bands.REFERENCE_DB_PATH}?mode=ro", uri=True)
    try:
        return con.execute(
            "SELECT o.value / p.close FROM observation o JOIN market_price p ON p.price_date = o.period "
            "WHERE p.ticker = ? AND o.series_id = ? AND o.value IS NOT NULL ORDER BY o.period DESC, o.retrieved_at DESC LIMIT 1",
            (bands.SECTOR_DB_TICKERS[index], f"close:{bands.SECTOR_INDEX_TICKERS[index]}")).fetchone()[0]
    finally:
        con.close()


def moves(vault: Path, index: str, date: str) -> dict | None:
    """리포트 날짜 `date` 전날의 정규장 등락률과 장 마감 뒤 등락률(%), 기준 가격 날짜의 환산 종가와 기준 가격. `path-bands.json`이나 앞 세션 종가가 없으면 `None`."""
    bands_path = vault / f"routine/invest/{date[:7]}/{date}/{index}/path-bands.json"
    if not bands_path.is_file():
        return None
    bands = json.loads(bands_path.read_text(encoding="utf-8"))
    chart = predictions_chart(vault)
    con = sqlite3.connect(f"file:{chart.path_bands.REFERENCE_DB_PATH}?mode=ro", uri=True)
    try:
        closes = [close for (close,) in con.execute(
            "SELECT close FROM market_price WHERE ticker=? AND price_date<=? ORDER BY price_date DESC LIMIT 2",
            (chart.path_bands.SECTOR_DB_TICKERS[index], bands["price_base_date"])).fetchall()]
    finally:
        con.close()
    if len(closes) < 2:
        return None
    close = float(bands["price_base_session_close"])
    previous = (dt.date.fromisoformat(date) - dt.timedelta(days=1)).isoformat()
    return {"session": round((close / closes[1] - 1) * 100, 2) + 0.0 if bands["price_base_date"] == previous else None,
            "after": round((float(bands["price_base"]) / close - 1) * 100, 2) + 0.0,
            "close": round(close, 2), "base": round(float(bands["price_base"]), 2)}


def judgment_point(folder: Path) -> str:
    """리포트 폴더 `folder` 판단의 날짜 지점(뉴욕 세션 날짜). `path-bands.json`의 `price_base_date` 다음 XNYS 세션이고, 경로 밴드의 1일째(`days[1]`)와 같다.

    한국 토요일 판단과 월요일 판단은 둘 다 금요일 세션 뒤에 출발하므로 같은 날짜 지점(뉴욕 월요일)을 갖는다.
    """
    bands = json.loads((folder / "path-bands.json").read_text(encoding="utf-8"))
    return exchange_calendars.get_calendar("XNYS").next_session(bands["price_base_date"]).date().isoformat()


def card_frame(date: str, folder: Path, scale: float) -> dict | None:
    """그날 판단의 그림 카드 값. `system/simulation.json`의 `quantiles`에 5% 값이 없는 리포트는 `None`이다.

    `base`는 기준 가격에 `scale`(`card_scale`)을 곱한 값이다.
    `days`는 기준 가격 날짜에서 시작하는 거래일, `predict`는 그 거래일마다 25·50·75% 가격, `tree`는 수익률 분위수(%)와 발표일이 같은 사안의 묶음·가로축 날짜,
    `chart`는 체류 적분 밀도와 그날의 배율 민감도(`sensitivity`)다. 민감도를 적지 않은 리포트의 `chart`에는 `sensitivity`가 없다. 가로축의 첫 날짜는 기준 가격 날짜가 아니라 리포트 날짜로 적는다.
    """
    path = folder / "system" / "simulation.json"
    simulation = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    quantiles = simulation.get("quantiles") or {}
    if "q5" not in quantiles:
        return None
    base = float(json.loads((folder / "path-bands.json").read_text(encoding="utf-8"))["price_base"]) * scale
    days = quantiles["days"]
    horizon = len(days) - 1
    same = {}
    for issue in simulation["issues"]:
        if 0 < issue.get("day", 0) <= horizon:
            same.setdefault(issue["day"], []).append(issue["name"])
    density = simulation["density"]
    return {"day": date, "base_date": days[0], "base": base, "days": days,
            "predict": {f"q{q}": [round(base * (1 + v), 2) for v in quantiles[f"q{q}"]] for q in (25, 50, 75)},
            "tree": {"pct": {str(q): [round(v * 100, 2) for v in quantiles[f"q{q}"]] for q in CARD_QUANTILES},
                     "events": [[day, names, month_day(days[day])] for day, names in sorted(same.items())],
                     "ticks": [[t, month_day(days[t] if t else date)] for t in range(0, horizon + 1, TICK_STEP)]},
            "chart": {**{k: density[k] for k in ("low", "high", "points", "mean")},
                      **{k: density[k] for k in ("sensitivity",) if k in density},
                      **{k: [round(v, 4) for v in density[k]] for k in ("today", "quiet")}}}


def past_cards(index: str, date: str, dates: list[str], reach: int, scale: float, vault: Path, skip: str | None = None) -> list[list[float]]:
    """리포트 날짜 `date` 앞 리포트들이 예측한 25거래일 뒤 가격을 `[가로 위치, 25·50·75% 가격]` 줄로 가로 위치 순서에 둔다.

    가로 위치는 종가 날짜 `dates`의 번호로 센다. 줄은 판단 기록(`predictions_chart.past_judgments`)이 고른 줄이고, 가격에는 `card_scale`의 `scale`을 곱한다.
    기준 가격 날짜가 `dates`에 없거나 `skip`인 줄과 가로 위치가 `reach`보다 오른쪽인 줄은 뺀다.
    """
    chart = predictions_chart(vault)
    past = {}
    for base_date, (base, ahead, values) in chart.past_judgments(
            chart.read_ledger(chart.LEDGER_DIR / f"predictions-{index}.jsonl"), date).items():
        if base_date in dates and base_date != skip and dates.index(base_date) + ahead <= reach:
            past[dates.index(base_date) + ahead] = [round(base * scale * (1 + v), 2) for v in values]
    return [[x, *values] for x, values in sorted(past.items())]


def summary_cards(index: str, date: str, folder: Path, vault: Path) -> dict | None:
    """요약 절 그림 카드 값. `card_frame`이 `None`인 리포트는 `None`이다.

    카드 값은 그날 판단(`card_frame`)에 기준 가격 날짜까지 `PRICE_YEARS`년 종가와 날짜, 기준 가격의 가로 거리,
    지난 리포트가 예측한 25거래일 뒤 가격(`past`, `past_cards`)을 더한다. 종가에는 `card_scale`을 곱한다. 지난 예측에서는 오늘 판단과 같은
    기준 가격 날짜의 줄과 오늘 판단의 끝보다 오른쪽 줄을 뺀다.
    """
    scale = card_scale(index, vault)
    frame = card_frame(date, folder, scale)
    if not frame:
        return None
    chart = predictions_chart(vault)
    base_date = dt.date.fromisoformat(frame["base_date"])
    con = sqlite3.connect(f"file:{chart.path_bands.REFERENCE_DB_PATH}?mode=ro", uri=True)
    try:
        history = con.execute(
            "SELECT price_date, close FROM market_price WHERE ticker=? AND price_date BETWEEN ? AND ? ORDER BY price_date",
            (chart.path_bands.SECTOR_DB_TICKERS[index], (base_date - dt.timedelta(days=round(365.25 * PRICE_YEARS))).isoformat(),
             frame["base_date"])).fetchall()
    finally:
        con.close()
    dates = [day for day, _ in history]
    past = past_cards(index, date, dates, len(dates) - 1 + len(frame["predict"]["q50"]) - 1, scale, vault, frame["base_date"])
    return {"dates": dates, "history": [round(c * scale, 2) for _, c in history], "past": past, **frame}


def rewind(index: str, vault: Path, out: Path) -> Path | None:
    """`r/rewind-{지수}/`에 되감기 날짜마다 요약 절 카드 값(`cards.json`)과 지표 카드 값(`indicators.json`)을 쓴다.

    `cards.json`의 프레임에는 판단의 날짜 지점(`point`, `judgment_point`)을 적고, 같은 날짜 지점의 판단이 둘이면 늦은 리포트 날짜의 프레임 하나만 남긴다.
    한쪽 값이 하나도 없으면 그 파일을 지우고, 두 파일이 모두 없으면 폴더를 지운다.
    """
    target = out / "r" / f"rewind-{index}"
    published = sorted(dt.date.fromisoformat(f"{p.name[:4]}-{p.name[4:6]}-{p.name[6:8]}")
                       for p in (out / "r").glob(f"*-{index}") if p.name[:8].isdigit())
    days = [day for day in published if published[-1] - day < dt.timedelta(days=REWIND_DAYS)]
    scale = card_scale(index, vault)
    points = {}
    for day in days:
        folder = vault / f"routine/invest/{day:%Y-%m}/{day}/{index}"
        if (frame := card_frame(day.isoformat(), folder, scale)):
            point = judgment_point(folder)
            points[point] = {"point": point, **frame}
    frames = list(points.values())
    if frames:
        chart = predictions_chart(vault)
        until = frames[-1]["base_date"]
        for frame in frames:
            frame["tree"]["actual"] = actual_returns(chart.path_bands.REFERENCE_DB_PATH, chart.path_bands.SECTOR_DB_TICKERS[index],
                                                     frame["days"], frame["base"], scale, until)
    gauges = [{"day": day.isoformat(), "cards": {name: {k: v for k, v in card.items() if k not in ("tab", "help")}
                                                 for name, card in cards.items()}}
              for day in days if (cards := indicator_cards(vault, index, day))]
    target.mkdir(parents=True, exist_ok=True)
    for name, items in (("cards.json", frames), ("indicators.json", gauges)):
        if items:
            (target / name).write_text(json.dumps({"frames": items}, ensure_ascii=False) + "\n", encoding="utf-8")
        else:
            (target / name).unlink(missing_ok=True)
    if not frames and not gauges:
        shutil.rmtree(target)
        return None
    return target


def observed(con: sqlite3.Connection, series_id: str, column: str, since: str = "") -> dict:
    """`reference.db` 계열의 기간 → 가장 늦게 받은 값. `since`보다 앞 기간은 뺀다."""
    return dict(con.execute(
        f"SELECT period, {column} FROM observation o WHERE series_id = ? AND {column} IS NOT NULL AND period >= ? AND retrieved_at = "
        "(SELECT MAX(retrieved_at) FROM observation WHERE series_id = o.series_id AND period = o.period)",
        (series_id, since)).fetchall())


def index_map(con: sqlite3.Connection, cm, index: str, start: str) -> dict:
    """`index` 지수 지도의 날짜와 종목마다 심볼, 한글 이름, 업종, 설명, 주식 수, 날짜별 정규장 종가.

    종목은 그 지수의 이익 추정 종목(`collect_market.eps_symbols`)이고, 같은 회사의 두 종류주는 GOOGL 하나로 센다. 이름은 토스 한글 종목명에서
    종류주 글자와 `(ADR)`을 뗀다. 주식 수는 마지막 이익 추정 스냅샷의 시가총액 ÷ 주가이고, GOOGL의 시가총액은 두 종류주를 합친 회사 전체다.
    종가는 야후 원 종가이고, 야후에 없는 날은 토스 종가로 메운다. 날짜는 `start`부터 어느 종목이든 종가가 있는 날이고, 그 종목의 종가가 없는 날은 null이다.
    업종과 설명은 invest-stock-profile 스킬이 쓴 `stock_profile` 표에서 읽고, 설명이 아직 없는 종목은 두 값을 빈 글자로 둔다.
    이름이나 주식 수가 없는 종목은 뺀다.
    """
    roster = cm.anchor_store.connect()
    try:
        symbols = cm.eps_symbols(roster, index)
    finally:
        roster.close()
    profiles = {}
    if con.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'stock_profile'").fetchone():
        profiles = {symbol: (sector, about) for symbol, sector, about in con.execute("SELECT symbol, sector, about FROM stock_profile")}
    names = {symbol: re.sub(r"\s*\(ADR\)$| [A-Z]$", "", name) for symbol, name in observed(con, cm.TOSS_NAMES, "value_text").items()}
    calls = {}
    if con.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'stock_name'").fetchone():
        calls = {symbol: (call, json.loads(aliases), bool(ambiguous)) for symbol, call, aliases, ambiguous
                 in con.execute("SELECT symbol, call, aliases, ambiguous FROM stock_name")}
    stocks = []
    for symbol in symbols:
        snapshot = {key: value for key, value in observed(con, cm.eps_id(symbol), "value").items() if key in ("marketCap", "price")}
        if symbol not in names or len(snapshot) < 2:
            continue
        closes = {**observed(con, cm.toss_id(symbol), "value", start), **observed(con, cm.breadth_id(symbol), "value", start)}
        sector, about = profiles.get(symbol, ("", ""))
        call, aliases, ambiguous = calls.get(symbol, (names[symbol], [], False))
        stocks.append({"symbol": symbol, "name": names[symbol], "call": call,
                       "aliases": list(dict.fromkeys(alias for alias in (*aliases, names[symbol]) if alias != call)), "ambiguous": ambiguous,
                       "sector": sector, "about": about, "shares": round(snapshot["marketCap"] / snapshot["price"]), "closes": closes})
    dates = sorted({day for stock in stocks for day in stock["closes"]})
    for stock in stocks:
        stock["closes"] = [round(stock["closes"][day], 2) if day in stock["closes"] else None for day in dates]
    return {"dates": dates, "stocks": stocks}


def after_prices(board: dict, previous: dict, price_source) -> None:
    """지도(`board`)의 종목마다 날짜별 애프터장 마지막 체결가 `after`를 `closes`와 같은 순서로 단다.

    날짜별 값은 앞서 쓴 `r/market.json`의 지도(`previous`)에서 옮기고, 적힌 값이 없는 날짜는 null이다. 지도의 마지막 날짜에 적힌 값이 없고
    그날 애프터장이 끝났으면(`AFTER_CLOSE`) 그 시각까지의 마지막 체결가를 토스 1분봉에서, 답하지 않으면 야후 1분봉에서 받는다
    (`price_source.batch_time_price`). 애프터장 체결이 없거나 두 출처가 모두 답하지 않은 종목은 null로 두고 다음 빌드에서 다시 받는다.
    """
    kept = {stock["symbol"]: dict(zip(found["dates"], stock.get("after", [])))
            for found in previous.values() for stock in found["stocks"]}
    for found in board.values():
        last = found["dates"][-1]
        end = dt.datetime.combine(dt.date.fromisoformat(last), AFTER_CLOSE, NEW_YORK)
        for stock in found["stocks"]:
            own = kept.setdefault(stock["symbol"], {})
            if own.get(last) is None and dt.datetime.now(NEW_YORK) >= end:
                try:
                    own[last] = round(price_source.batch_time_price(stock["symbol"], last, end.isoformat())["price"], 2)
                except RuntimeError as error:
                    print(f"애프터장 체결가를 받지 못함: {error}", file=sys.stderr)
            stock["after"] = [own.get(day) for day in found["dates"]]


def candle_ratios(tickers: list[str], start: str, previous: dict[str, dict]) -> dict[str, dict[str, list[float]]]:
    """야후 일봉에서 `start`부터 심볼마다 날짜별 [시가, 고가, 저가]를 그날 종가로 나눈 비율을 받는다.

    비율이라 미니 앱이 카드의 종가에 곱해 지수 눈금이나 토스 종가 눈금의 봉으로 바꾼다. 앞서 쓴 비율(`previous`)에 새로 받은 날짜를 덮고,
    `start` 앞 날짜는 지운다. 야후가 답하지 않은 심볼은 앞서 쓴 비율만 남는다. 선물 일봉은 시가가 고가보다 높거나 저가보다 낮게 오기도 해서,
    고가와 저가는 시가와 종가까지 넓힌다.
    """
    import yfinance as yf

    frame = yf.download(tickers, start=start, auto_adjust=False, group_by="ticker", progress=False, threads=True)
    found = {}
    for ticker in tickers:
        own = dict(previous.get(ticker, {}))
        if frame is not None and ticker in frame.columns.get_level_values(0):
            rows = frame[ticker].dropna(subset=["Open", "High", "Low", "Close"])
            own.update({day.date().isoformat(): [round(value / row["Close"], 5) for value in (
                row["Open"], max(row["Open"], row["High"], row["Close"]), min(row["Open"], row["Low"], row["Close"]))]
                for day, row in rows.iterrows() if row["Close"] > 0})
        found[ticker] = {day: own[day] for day in sorted(own) if day >= start}
    return found


def stock_pages(con: sqlite3.Connection, cm, board: dict, start: str, folder: Path, out: Path, candles: dict[str, dict]) -> dict:
    """지도 종목 → 종목 상세 페이지의 값. 심볼, 한글 이름, 업종, 설명, 지도 지수와 그 지수 안 시가총액 순위, `start`부터의 [날짜, 정규장 종가],
    종가와 같은 순서의 봉 비율, 공시 카드 세 장, 대표 이미지다.

    시가총액은 지도의 주식 수 × 마지막 종가다. 종가는 지도와 같이 야후 원 종가에 토스 종가를 메운다. 봉 비율은 그날 [시가, 고가, 저가]를 종가로 나눈
    값(`candle_ratios`)이고, 야후 일봉이 없는 날은 null이다. 공시 카드는 invest-stock-profile 스킬이
    `stock_detail` 표에 쓴 값이고, 카드가 아직 없는 종목은 빈 목록으로 둔다. 대표 이미지는 `stock_image` 표의 그린 묶음(`images`)에서
    그림 파일이 있는 그림마다 `folder`로 복사한 파일의 `app.html` 기준 주소, 폭과 높이, 사진 설명이고, 그린 묶음이 없는 종목은 빈 목록으로 둔다.
    """
    tables = {name for (name,) in con.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    cards = {symbol: json.loads(text) for symbol, text in con.execute("SELECT symbol, cards FROM stock_detail")} if "stock_detail" in tables else {}
    drawn = ({symbol: json.loads(text) for symbol, text in con.execute("SELECT symbol, images FROM stock_image WHERE images IS NOT NULL")}
             if "stock_image" in tables else {})

    def pictures(symbol: str) -> list[dict]:
        found = []
        for k, image in enumerate(drawn.get(symbol, []), 1):
            source = STOCK_IMAGES / f"{symbol}-{k}.webp"
            if not source.is_file():
                continue
            shutil.copy2(source, folder / source.name)
            with Image.open(source) as picture:
                width, height = picture.size
            found.append({"src": versioned(folder / source.name, out), "width": width, "height": height, "caption": image["caption"]})
        return found

    pages = {}
    for index, found in board.items():
        cap = lambda stock: stock["shares"] * next((close for close in reversed(stock["closes"]) if close is not None), 0)
        for rank, stock in enumerate(sorted(found["stocks"], key=cap, reverse=True), 1):
            if stock["symbol"] in pages:
                continue
            closes = {**observed(con, cm.toss_id(stock["symbol"]), "value", start), **observed(con, cm.breadth_id(stock["symbol"]), "value", start)}
            pages[stock["symbol"]] = {key: stock[key] for key in ("symbol", "name", "sector", "about")} | {
                "index": index, "rank": rank, "closes": [[day, round(closes[day], 2)] for day in sorted(closes)],
                "candles": [candles.get(stock["symbol"], {}).get(day) for day in sorted(closes)], "cards": cards.get(stock["symbol"], []),
                "images": pictures(stock["symbol"])}
    return pages


def market(vault: Path, out: Path) -> Path:
    """`r/market.json`의 `map`에 지수마다 지도의 값(`index_map`)과 애프터장 값(`after_prices`)을 쓰고, `r/stocks/{심볼}.json`에 지도 종목마다
    종목 상세 페이지의 값(`stock_pages`)을, `r/stocks/{심볼}-{순번}.webp`에 대표 이미지를, `r/candles.json`에 지수와 유가(`oil`)마다 날짜별 봉 비율을 쓴다.

    지도 날짜는 공개본이 있는 가장 늦은 리포트 날짜에서 `REWIND_DAYS`일과 `MAP_LEAD_DAYS`일을 거슬러 간 날부터다.
    종목 상세 페이지의 종가는 그 날짜에서 `STOCK_DAYS`일을 거슬러 간 날부터다. 지도에서 내려간 종목의 파일과 페이지가 싣지 않는 그림 파일은 지운다.
    봉 비율(`candle_ratios`)은 지수(`SECTOR_INDEX_TICKERS`)와 WTI 선물(`OIL_TICKER`)과 지도 종목마다 공개본이 있는 가장 이른 리포트 날짜에서 `PRICE_YEARS`년과
    `MAP_LEAD_DAYS`일을 거슬러 간 날부터 받고, 앞서 쓴 `r/candles.json`과 종목 상세 페이지의 비율에 덮는다.
    """
    published = sorted(p.name[:8] for p in (out / "r").glob("*-*") if p.name[:8].isdigit())
    latest = dt.date.fromisoformat(f"{published[-1][:4]}-{published[-1][4:6]}-{published[-1][6:]}")
    con = sqlite3.connect(f"file:{predictions_chart(vault).path_bands.REFERENCE_DB_PATH}?mode=ro", uri=True)
    try:
        cm = render_inputs(vault).cm
        start = (latest - dt.timedelta(days=REWIND_DAYS + MAP_LEAD_DAYS)).isoformat()
        board = {index: index_map(con, cm, index, start) for index in cm.ROSTER_INDEX}
        target = out / "r" / "market.json"
        after_prices(board, json.loads(target.read_text(encoding="utf-8"))["map"] if target.exists() else {}, render_inputs(vault).price_source)
        folder = out / "r" / "stocks"
        folder.mkdir(exist_ok=True)
        index_tickers = predictions_chart(vault).path_bands.SECTOR_INDEX_TICKERS
        tickers = {**{index: index_tickers[index] for index in board}, "oil": OIL_TICKER}
        candles = out / "r" / "candles.json"
        previous = ({tickers[name]: days for name, days in json.loads(candles.read_text(encoding="utf-8")).items() if name in tickers}
                    if candles.exists() else {})
        for page in folder.glob("*.json"):
            kept = json.loads(page.read_text(encoding="utf-8"))
            previous[page.stem] = {day: ratio for (day, _), ratio in zip(kept["closes"], kept.get("candles", [])) if ratio}
        first = dt.date.fromisoformat(f"{published[0][:4]}-{published[0][4:6]}-{published[0][6:]}")
        symbols = sorted({stock["symbol"] for found in board.values() for stock in found["stocks"]})
        ratios = candle_ratios(list(tickers.values()) + symbols,
                               (first - dt.timedelta(days=round(365.25 * PRICE_YEARS) + MAP_LEAD_DAYS)).isoformat(), previous)
        pages = stock_pages(con, cm, board, (latest - dt.timedelta(days=STOCK_DAYS)).isoformat(), folder, out, ratios)
    finally:
        con.close()
    target.write_text(json.dumps({"map": board}, ensure_ascii=False) + "\n", encoding="utf-8")
    candles.write_text(json.dumps({name: ratios[ticker] for name, ticker in tickers.items()}, separators=(",", ":")) + "\n", encoding="utf-8")
    shown = {f"{symbol}.json" for symbol in pages} | {image["src"].split("?")[0].rsplit("/", 1)[1] for page in pages.values() for image in page["images"]}
    for page in folder.iterdir():
        if page.name not in shown:
            page.unlink()
    for symbol, page in pages.items():
        (folder / f"{symbol}.json").write_text(json.dumps(page, ensure_ascii=False) + "\n", encoding="utf-8")
    return target


def read_live() -> dict:
    """invest-live Worker의 `GET /`가 돌려주는 네 실시간 값 `{premarket, afterhours, progress, index}`. Worker에 값이 없는 이름은 빠진다."""
    request = urllib.request.Request(f"{LIVE_URL}/", headers={"User-Agent": "invest-reports"})
    with urllib.request.urlopen(request, timeout=30) as answer:
        return json.loads(answer.read())


def post_live(name: str, value: dict) -> None:
    """invest-live Worker의 DO에 `name` 값을 `POST /write/{name}`으로 덮어쓴다. 비밀 값은 ~/.cloudflare_env의 `LIVE_SECRET`으로만 받는다.

    Worker가 204를 답하지 않으면 RuntimeError를 낸다.
    """
    if not os.environ.get("LIVE_SECRET"):
        raise EnvironmentError("환경변수 없음: LIVE_SECRET")
    request = urllib.request.Request(f"{LIVE_URL}/write/{name}", method="POST",
                                     data=json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode(),
                                     headers={"X-Live-Secret": os.environ["LIVE_SECRET"], "Content-Type": "application/json", "User-Agent": "invest-reports"})
    try:
        with urllib.request.urlopen(request, timeout=30) as answer:
            status = answer.status
    except urllib.error.HTTPError as error:
        status = error.code
    if status != 204:
        raise RuntimeError(f"DO 쓰기 실패: {name} {status}")


def progress_plan(vault: Path, entries: dict, today: dt.date) -> list[int]:
    """판단 배치가 시작한 뒤 `PROGRESS_MARKS`의 단계마다 그 단계에 닿기까지 걸리는 분을 지난 세션 기록으로 잰다.

    세션마다 도구 호출 요약(`system/invest-report-{지수}-tools.log`)의 첫 줄 시각부터 `pattern`에 맞는 첫 Main 호출까지, 세션 끝 시각까지,
    `r/index.json`의 리포트를 처음 만든 시각(`written`)까지를 잰다. `COORDINATION_MARKS`의 단계는 그 세션 동안 파일이 바뀐 시각까지 재고,
    그 세션 동안 바뀐 파일이 없으면 앞 단계와 같은 시각으로 둔다. 모든 단계를 지난 세션 가운데 오늘 전 `PROGRESS_SESSIONS`개에서
    앞 단계부터 다음 단계까지 걸린 분의 중앙값을 차례로 더한다. 첫 값은 0이고 마지막 값은 리포트 게시까지 걸린 분이다.
    """
    gaps = []
    for entry in sorted((entry for entry in entries.values() if entry.get("written") and entry["date"] < today.isoformat()),
                        key=lambda entry: entry["date"], reverse=True):
        log = vault / f"routine/invest/{entry['date'][:7]}/{entry['date']}/{entry['index']}/system/invest-report-{entry['index']}-tools.log"
        lines = log.read_text(encoding="utf-8", errors="replace").splitlines() if log.exists() else []
        span = re.search(r"(\d\d:\d\d:\d\d) ~ (\d\d:\d\d:\d\d)", lines[2] if len(lines) > 2 else "")
        if not span:
            continue
        clock = lambda moment: dt.datetime.fromisoformat(f"{entry['date']}T{moment}")
        calls = [(clock(found[1]), found[2]) for line in lines if (found := re.match(r"(\d\d:\d\d:\d\d)\s+main\s+(.*)", line))]
        marks = [clock(span[1])]
        for name, pattern in PROGRESS_MARKS[1:-2]:
            if name in COORDINATION_MARKS:
                path = log.parents[1] / name
                moment = dt.datetime.fromtimestamp(path.stat().st_mtime, SEOUL).replace(tzinfo=None) if path.exists() else None
                marks.append(moment if moment and marks[0] <= moment <= clock(span[2]) else marks[-1])
            else:
                marks.append(next((moment for moment, call in calls if re.search(pattern, call)), None))
        marks += [clock(span[2]), dt.datetime.fromisoformat(entry["written"].replace(" ", "T"))]
        if None in marks or marks != sorted(marks):
            continue
        gaps.append([(after - before).total_seconds() / 60 for before, after in zip(marks, marks[1:])])
        if len(gaps) == PROGRESS_SESSIONS:
            break
    plan = [0]
    for column in zip(*gaps):
        plan.append(plan[-1] + sorted(column)[len(column) // 2])
    return [round(minutes) for minutes in plan]


def progress(vault: Path, out: Path) -> dict | None:
    """실시간 값 `progress`에 오늘 분석 중인 지수마다 판단 배치가 닿은 단계(`step`)와 그 단계에 닿은 시각(`since`)을 쓴다.

    분석 중인 지수는 그날 지수 폴더에 판단 배치의 입력(`input-manifest.json`)이 있고 `r/index.json`에 그날 리포트 항목이 아직 없는 지수다.
    단계는 `PROGRESS_MARKS`에서 그날 지수 폴더에 있는 가장 늦은 단계 파일로 정한다. 단계 파일은 판단 배치의 입력(`input-manifest.json`)보다
    늦게 바뀐 파일만 세고, 세션 끝에 쓰는 도구 호출 요약은 다른 단계 파일보다 늦게 바뀌었을 때만 센다. 같은 날 세션을 다시 돌리면
    앞 세션의 파일이 남기 때문이다. 단계에 닿은 시각은 단계가 바뀐 회차에 그 단계 파일이 바뀐 시각을 적고, 단계가 그대로면 앞 회차 값을 둔다.
    판단 배치의 시작 시각(`start`)은 입력이 바뀐 시각이다. 단계마다 그 단계에 닿기까지 걸리는 분(`plan`)을 함께 적는다(`progress_plan`).
    앞 회차 값은 invest-live Worker에서 읽는다(`read_live`). 분석 중인 지수가 없거나 값이 앞 회차와 같으면 `None`이다. 새 값을 돌려주고, DO에는 `main`이 쓴다(`post_live`).
    """
    today = dt.datetime.now(SEOUL).date()
    entries = published_entries(out)
    running = sorted(path.parent.name for path in (vault / f"routine/invest/{today:%Y-%m}/{today}").glob(f"*/{PROGRESS_MARKS[0][0]}")
                     if f"{today:%Y%m%d}-{path.parent.name}" not in entries)
    if not running:
        return None
    written = read_live().get("progress", {})
    kept = written.get("indexes", {}) if written.get("date") == today.isoformat() else {}
    stamp = lambda path: dt.datetime.fromtimestamp(path.stat().st_mtime, SEOUL).replace(microsecond=0)
    found = {}
    for index in running:
        folder = vault / f"routine/invest/{today:%Y-%m}/{today}/{index}"
        start = stamp(folder / PROGRESS_MARKS[0][0])
        times = [stamp(folder / name.format(index=index)) if (folder / name.format(index=index)).exists() else None for name, _ in PROGRESS_MARKS[:-1]]
        times = [moment if moment and moment >= start else None for moment in times]
        if times[-1] and times[-1] < max(moment for moment in times[:-1] if moment):
            times[-1] = None
        step = max(position for position, moment in enumerate(times) if moment)
        since = kept[index]["since"] if kept.get(index, {}).get("step") == step else times[step].isoformat()
        found[index] = {"step": step, "since": since, "start": start.isoformat()}
    value = {"date": today.isoformat(), "plan": progress_plan(vault, entries, today), "indexes": found}
    return None if value == written else value


def plain_markdown(text: str) -> str:
    """머리 정보(frontmatter), 헤딩 밑 `---`, 헤딩 사이 띄움(`<div style="height:…">`)을 지운 마크다운."""
    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.DOTALL)
    text = re.sub(r"^(#{1,6} .*)\n---\s*$", r"\1", text, flags=re.MULTILINE)
    return re.sub(r'^<div style="height:[^"]*"></div>\s*$', "", text, flags=re.MULTILINE)


def public_markdown(text: str, vault: Path, out_dir: Path, base: str) -> str:
    """공개본 마크다운. 그림은 `out_dir`로 복사하고 `app.html` 기준 상대 경로로 바꾼다.

    경로 뒤에 그림 내용의 해시를 붙인다. 같은 이름으로 다시 그린 그림을 텔레그램이 캐시에서 꺼내지 않게 하기 위해서다.
    """
    text = plain_markdown(text)
    hits = [word for word in PUBLIC_FORBIDDEN if word in text]
    if hits:
        raise SystemExit(f"공개본에 실을 수 없는 말이 남아 있다: {', '.join(hits)}")

    def embed(match: re.Match) -> str:
        source = vault / match.group(1).strip()
        shutil.copy2(source, out_dir / source.name)
        version = hashlib.sha256(source.read_bytes()).hexdigest()[:10]
        return f"![]({base}/{source.name}?v={version})"

    return EMBED_RE.sub(embed, text)


def mark_terms(text: str, terms: Path, vault: Path) -> str:
    """`system/terms.json`의 자리마다 리포트 마크다운의 용어 표기를 `term` 단추로 감싼다. 표 칸을 가르지 않게 속성 값의 `|`도 문자 참조로 바꾼다."""
    if not terms.is_file():
        return text

    def attr(value: str) -> str:
        return html.escape(value).replace("|", "&#124;")

    def wrap(form: str, term: dict) -> str:
        return (f'<button class="term" type="button" data-term="{attr(term["term"])}" '
                f'data-desc="{attr(term["desc"])}">{form}</button>')

    text, missing = glossary(vault).mark(text, json.loads(terms.read_text(encoding="utf-8"))["terms"], wrap)
    for term in missing:
        print(f"용어 자리를 찾지 못했다: {term['section']} · {term['block']} · {term['form']} {term['nth']}", file=sys.stderr)
    return text


def cells(row: str) -> list[str]:
    return [body.strip() for _, body in CELL_RE.findall(row)]


def mark_events(table: str) -> str:
    """이벤트 표의 열에 이름표를 단다. 다른 표는 그대로 둔다."""
    rows = [cells(r) for r in ROW_RE.findall(table)]
    if not rows or rows[0] != EVENT_HEADER:
        return table
    out = ['<table class="events">', "<thead><tr><th>분기</th><th>확률</th><th>전개 예상</th></tr></thead>", "<tbody>"]
    for branch, chance, outlook in rows[1:]:
        out.append(f'<tr><td class="branch">{branch}</td><td class="chance">{chance}</td><td>{outlook}</td></tr>')
    out += ["</tbody>", "</table>"]
    return "\n".join(out)


def event_day(text: str, date: dt.date) -> tuple[dt.date, str, str] | None:
    """소제목 글에서 발표일, 발표 시간대(장전·장중·장후), 날짜를 뺀 제목을 읽는다. 연도가 없으면 리포트 날짜에 가까운 해로 본다."""
    match = EVENT_DAY_RE.match(text)
    if not match:
        return None
    month, day = int(match.group(2)), int(match.group(3))
    if match.group(1):
        year = int(match.group(1))
    else:
        year = date.year + (1 if date.month - month > 6 else -1 if month - date.month > 6 else 0)
    return dt.date(year, month, day), match.group(4) or "", text[match.end():]


def events_block(markdown: str) -> str:
    """리포트 마크다운의 `이벤트 캘린더` 절 본문."""
    match = re.search(rf"^## {EVENTS_TITLE}\s*\n(.*?)(?=^## |\Z)", markdown, flags=re.MULTILINE | re.DOTALL)
    return match.group(1) if match else ""


def event_items(markdown: str, date: dt.date) -> list[tuple[dt.date, str, str]]:
    """절 안의 이벤트마다 (발표일, 이름, 소제목부터 다음 소제목 앞까지의 마크다운)."""
    items = []
    for chunk in re.split(r"^(?=### )", events_block(markdown), flags=re.MULTILINE):
        if not chunk.startswith("### "):
            continue
        heading, _, rest = chunk.partition("\n")
        parsed = event_day(heading[4:].strip(), date)
        if parsed:
            items.append((parsed[0], LEVEL_RE.sub("", parsed[2]).strip(), chunk))
    return items


def report_path(vault: Path, day: dt.date, index: str) -> Path:
    return vault / f"routine/invest/{day:%Y-%m}/{day}/{index}/report.md"


def tree_issues(report: Path) -> dict[str, dict]:
    """리포트 폴더 사안 나무에서 id가 있는 사안을 이름마다 하나씩."""
    tree = report.with_name("tree.json")
    issues = json.loads(tree.read_text(encoding="utf-8")).get("issues", []) if tree.is_file() else []
    return {issue["name"]: issue for issue in issues if issue.get("id")}


def issue_lineage(vault: Path, index: str, date: dt.date) -> dict[str, dict]:
    """`date`까지 그 지수 사안 나무에 나온 사안을 사안 id마다. 사안 id는 날짜가 바뀌어도 같은 사안을 가리키므로 가장 늦은 나무의 사안을 둔다."""
    found: dict[str, dict] = {}
    for tree in sorted(vault.glob(f"routine/invest/*/*/{index}/tree.json")):
        name = tree.parent.parent.name
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", name) and name <= f"{date}":
            found.update({issue["id"]: issue for issue in json.loads(tree.read_text(encoding="utf-8")).get("issues", []) if issue.get("id")})
    return found


def origins(lineage: dict[str, dict], ids: set[str]) -> set[str]:
    """사안 id들과, 그 사안이 `from`으로 거슬러 오르는 앞 사안 id."""
    found, stack = set(), list(ids)
    while stack:
        current = stack.pop()
        if current not in found:
            found.add(current)
            stack += lineage.get(current, {}).get("from", [])
    return found


def lineage_items(lineage: dict[str, dict], item: str) -> set[str]:
    """노드(`item`)와, 그 항목 사안이 `from`으로 거슬러 오르는 앞 사안의 항목."""
    ids = origins(lineage, {key for key, issue in lineage.items() if issue.get("item") == item})
    return {item} | {lineage[key]["item"] for key in ids if lineage.get(key, {}).get("item")}


def realized(vault: Path, index: str, source: Path, name: str, day: dt.date, date: dt.date) -> dict | None:
    """`source` 리포트의 사안 나무에서 이벤트의 사안을 찾고, 발표일 다음 날부터 리포트 날짜까지의
    사안 나무 `resolved`에서 그 사안이나 그 사안에서 `from`으로 이어진 뒤 사안으로 실제 갈래(`branch`)를 적은 항목을 찾는다.
    항목의 `branch`는 `source` 나무의 갈래 이름으로 바꿔 돌려준다. 뒤 사안의 갈래는 같은 공통 결과(`outcome`)를 가리키는 `source` 갈래의 이름이다.
    아직 적히지 않았거나 뒤 사안의 갈래와 같은 공통 결과를 가리키는 `source` 갈래가 없으면 None이다."""
    issue = tree_issues(source).get(name)
    if issue is None:
        return None

    def outcomes(branch: dict) -> frozenset:
        target = branch.get("outcome")
        return frozenset([target] if isinstance(target, str) else target or [])

    names = {branch["id"]: branch["name"] for branch in issue.get("branches", [])}
    shared = {outcomes(branch): branch["name"] for branch in issue.get("branches", []) if branch.get("outcome")}
    lineage = issue_lineage(vault, index, date)
    for offset in range(1, (date - day).days + 1):
        tree = report_path(vault, day + dt.timedelta(days=offset), index).with_name("tree.json")
        if not tree.is_file():
            continue
        for entry in json.loads(tree.read_text(encoding="utf-8")).get("resolved", []):
            if not entry.get("branch"):
                continue
            if entry.get("id") == issue["id"]:
                return {**entry, "branch": names.get(entry["branch"], entry["branch"])}
            if issue["id"] in origins(lineage, {entry.get("id")}):
                later = {branch["id"]: branch for branch in lineage.get(entry["id"], {}).get("branches", [])}
                found = shared.get(outcomes(later.get(entry["branch"], {})))
                if found:
                    return {**entry, "branch": found}
    return None


def reports(vault: Path, index: str, until: dt.date) -> list[Path]:
    """`until` 이전(그날 포함)의 지수 리포트 경로를 늦은 날짜부터."""
    found = (path for path in vault.glob(f"routine/invest/*/*/{index}/report.md") if path.parent.parent.name <= f"{until}")
    return sorted(found, key=lambda path: path.parent.parent.name, reverse=True)


def past_events(vault: Path, index: str, date: dt.date) -> tuple[str, dict[str, dict]]:
    """앞 리포트들이 적은 이벤트 가운데 리포트 날짜 전에 발표된 이벤트의 마크다운과, 이벤트 이름마다 `resolved` 항목.
    `resolved` 항목의 `result`에는 그 이벤트의 결과를 다룬 이슈(`result_issue`)를 적는다.

    발표일마다 그날 이벤트를 적은 가장 최근 리포트의 소제목과 표를 그 리포트의 순서대로 쓴다. 리포트 날짜의 리포트나
    더 최근 리포트가 이미 적은 사안 id의 이벤트는 뺀다.
    """
    current = report_path(vault, date, index)
    issues = tree_issues(current)
    lineage = issue_lineage(vault, index, date)
    seen = origins(lineage, {issues[name]["id"] for _, name, _ in event_items(current.read_text(encoding="utf-8"), date)
                             if name in issues})
    found: dict[dt.date, list[tuple[Path, str, str]]] = {}
    for source in reports(vault, index, date - dt.timedelta(days=1)):
        ids = {name: issue["id"] for name, issue in tree_issues(source).items()}
        latest: dict[dt.date, list[tuple[Path, str, str]]] = {}
        for day, name, chunk in event_items(source.read_text(encoding="utf-8"), date):
            if day < date and day not in found and ids.get(name) not in seen:
                latest.setdefault(day, []).append((source, name, chunk))
        found.update(latest)
        seen |= origins(lineage, set(ids.values()))
    blocks, branches = [], {}
    for day, source, name, chunk in ((day, *item) for day in sorted(found) for item in found[day]):
        entry = realized(vault, index, source, name, day, date)
        blocks.append(chunk.rstrip() + "\n")
        if entry:
            branches[name] = {**entry, "result": result_issue(vault, index, source, name, day, date)}
    return "\n".join(blocks), branches


def phase(announced: str) -> str:
    """뉴욕 시각 `YYYY-MM-DD HH:MM`의 발표가 정규장 앞·안·뒤 가운데 어디인가."""
    moment = announced[11:16]
    return "장전" if moment < REGULAR_OPEN else "장중" if moment < REGULAR_CLOSE else "장후"


def when_label(announced: str) -> str:
    """제목 위에 적는 발표 시각. 기본값 시각이면 장 구분만, 아니면 `10/29(목) 03:00 KST` 꼴이다."""
    if announced[11:16] in PLACEHOLDER_TIMES:
        return phase(announced)
    moment = dt.datetime.fromisoformat(announced).replace(tzinfo=NEW_YORK).astimezone(SEOUL)
    return f"{moment:%m/%d}({'월화수목금토일'[moment.weekday()]}) {moment:%H:%M} KST"


def announcements(vault: Path, index: str, date: dt.date) -> dict[tuple[str, str], str]:
    """(뉴욕 발표일, 이벤트 이름)마다 사안 나무의 발표 시각(`announced`). 이름이 빈 키에는 그날 발표가 모두 같은 장 구분일 때만
    그 장 구분의 시각(`PHASE_TIMES`)을 둔다.

    리포트 날짜 뒤 `LOOKBACK`일까지의 모든 사안 나무에서 발표 시각을 읽고, 같은 사안은 가장 늦은 나무의 시각을 쓴다.
    """
    announced_at: dict[tuple[str, str], str] = {}
    for source in reports(vault, index, date + dt.timedelta(days=LOOKBACK)):
        tree = source.with_name("tree.json")
        if not tree.is_file():
            continue
        for issue in json.loads(tree.read_text(encoding="utf-8")).get("issues", []):
            announced = issue.get("announced")
            if announced:
                announced_at.setdefault((announced[:10], issue["name"]), announced)
    days: dict[str, set[str]] = {}
    for (day, _), announced in announced_at.items():
        days.setdefault(day, set()).add(phase(announced))
    return announced_at | {(day, ""): f"{day} {PHASE_TIMES[values.pop()]}" for day, values in days.items() if len(values) == 1}


def change_mark(change: int | str) -> str:
    """갈래 변화(`change`)를 확률 칸 아래에 붙일 작은 글씨로 바꾼다."""
    if change == "new":
        return '<small class="delta flat">신규</small>'
    if change == "redefined":
        return '<small class="delta flat">재정의</small>'
    if change > 0:
        return f'<small class="delta up">▲{change}%p</small>'
    if change < 0:
        return f'<small class="delta down">▼{-change}%p</small>'
    return '<small class="delta flat">–</small>'


def mark_changes(table: str, upcoming: list[dict]) -> str:
    """분기 이름이 모두 한 사안의 갈래 이름인 표에서 갈래마다 확률 칸 아래에 어제 대비 변화를 붙인다."""
    names = {html.unescape(name) for name in re.findall(r'<td class="branch">(.*?)</td>', table, flags=re.DOTALL)}
    issue = next((issue for issue in upcoming
                  if names and names <= {branch["name"] for branch in issue.get("branches", [])}), None)
    if issue is None:
        return table
    for branch in issue["branches"]:
        cell = f'<td class="branch">{html.escape(branch["name"], quote=False)}</td><td class="chance">'
        start = table.find(cell)
        if start >= 0:
            stop = table.index("</td>", start + len(cell))
            table = table[:stop] + "<br>" + change_mark(branch["change"]) + table[stop:]
    return table


def mark_days(body: str, date: dt.date, branches: dict[str, dict], moments: dict[tuple[str, str], str],
              upcoming: list[dict], reaction) -> str:
    """`이벤트 캘린더` 절의 소제목에 발표가 주가에 닿는 거래일(`data-day`)과 뉴욕 발표일(`data-announced`)을 달고 제목에서 날짜를 지운다.

    발표 시각은 `moments`(`announcements`)의 그 이벤트 시각, 소제목의 장 구분 시각(`PHASE_TIMES`), 그날의 장 구분 시각 순으로 찾는다.
    거래일은 발표 시각을 `reaction`(`scenario_tree.reaction_session`)에 넣어 얻고, 발표 시각이 없으면 발표일 0시로 넣는다.
    발표 시각은 제목 앞 `when` 이름표(`when_label`)로 단다. 이름표가 한국 시각이 아니고 발표일이 거래일과 다르면 앞에 발표일을 붙인다.
    소제목의 중요도 표식은 `data-level`로도 단다.
    리포트 날짜 전에 발표한 이벤트의 표에는 `judged`를, 실제 갈래 줄에는 `hit`을 달고 그 줄의 전개 예상 뒤에 실제 전개를 붙인다.
    결과를 다룬 이슈가 있으면 실제 갈래 줄에 `data-result`로 단다.
    리포트 날짜와 그 뒤에 발표하는 이벤트의 표에는 `upcoming`(`display.json`의 `next`)의 갈래 변화를 붙인다.
    """
    head = re.search(rf'<h2 id="[^"]*">{EVENTS_TITLE}</h2>', body)
    if not head:
        return body
    end = body.find("<h2", head.end())
    end = len(body) if end < 0 else end
    section = body[head.end():end]

    def heading(match: re.Match) -> str:
        attrs, inner = match.group(1), match.group(2)
        parsed = event_day(inner, date)
        if not parsed:
            raise SystemExit(f"발표일이 없는 이벤트 소제목: {inner}")
        day, when, rest = parsed
        name = html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<code>.*?</code>", "", rest))).strip()
        announced = (moments.get((f"{day}", name)) or (f"{day} {PHASE_TIMES[when]}" if when else None)
                     or moments.get((f"{day}", "")))
        session = reaction(announced or f"{day} 00:00")
        when = when_label(announced) if announced else ""
        if not when.endswith("KST") and session != f"{day}":
            when = f"{day:%m/%d}({'월화수목금토일'[day.weekday()]}) {when}".strip()
        label = f'<span class="when">{when}</span>' if when else ""
        tag = re.search(r"<code>중요도 ([^<]*)</code>", rest)
        level = LEVELS.get(tag.group(1)) if tag else None
        mark = f' data-level="{level}"' if level else ""
        return f'<h3{attrs} data-day="{session}" data-announced="{day}"{mark}>{label}{rest}</h3>'

    section = re.sub(r"<h3([^>]*)>(.*?)</h3>", heading, section, flags=re.DOTALL)

    def judge(match: re.Match) -> str:
        day, title, table = match.group(1), match.group(2), match.group(3)
        if dt.date.fromisoformat(day) >= date:
            return match.group(0)[:match.start(3) - match.start(0)] + mark_changes(table, upcoming)
        name = re.sub(r"<[^>]+>", "", re.sub(r"<code>.*?</code>", "", title)).strip()
        entry = branches.get(html.unescape(name), {})
        table = table.replace('<table class="events">', '<table class="events judged">', 1)
        if entry.get("branch"):
            cell = f'<tr><td class="branch">{html.escape(entry["branch"], quote=False)}</td>'
            start = table.find(cell)
            if start >= 0:
                stop = table.index("</td></tr>", start)
                outcome = entry.get("outcome")
                tail = f' <span class="outcome">→ {html.escape(outcome, quote=False)}</span>' if outcome else ""
                result = f' data-result="{entry["result"]}"' if entry.get("result") else ""
                table = (table[:start] + f'<tr class="hit"{result}>' + table[start + 4:stop] + tail + table[stop:])
        return match.group(0)[:match.start(3) - match.start(0)] + table

    section = re.sub(r'<h3[^>]* data-announced="([^"]+)"(?: data-level="[^"]*")?>(?:<span class="when">[^<]*</span>)?(.*?)</h3>\s*(<table class="events">.*?</table>)',
                     judge, section, flags=re.DOTALL)
    return body[:head.end()] + section + body[end:]


@functools.cache
def oil_closes(vault: Path) -> list[tuple[str, float]]:
    """`reference.db`에 쌓인 WTI 종가를 날짜 순으로. 수집기는 같은 날짜의 종가를 받을 때마다 새로 쌓으므로 날짜마다 마지막으로 받은 값을 정산가로 본다."""
    con = sqlite3.connect(f"file:{predictions_chart(vault).path_bands.REFERENCE_DB_PATH}?mode=ro", uri=True)
    try:
        return con.execute(
            "SELECT period, value FROM observation o WHERE series_id = 'close:CL=F' AND value IS NOT NULL AND retrieved_at = "
            "(SELECT MAX(retrieved_at) FROM observation WHERE series_id = o.series_id AND period = o.period) ORDER BY period").fetchall()
    finally:
        con.close()


def settled_oil(vault: Path, as_of: str) -> dict:
    """미국 장 날짜 `as_of`까지의 WTI 정산가로 만든 `market.WTI` 원값. 값·날짜·1년 백분위·지난 1년 일별 정산가를 수집기와 같은 방식으로 적는다."""
    closes = [(day, value) for day, value in oil_closes(vault) if day <= as_of]
    if not closes:
        return {}
    last, price = closes[-1]
    end = dt.date.fromisoformat(last)
    window = [value for day, value in closes if day >= (end - dt.timedelta(days=365)).isoformat()]
    return {"value": round(price, 2), "date": last, "pct_1y": round(sum(value <= price for value in window) / len(window) * 100),
            "daily_close": [[day, round(value, 2)] for day, value in closes if day > end.replace(year=end.year - 1).isoformat()]}


def batch_data(vault: Path, index: str, day: dt.date) -> tuple[dict, dict] | None:
    """그날 지수 폴더의 (`market-data.json`, `macro-data.json`). `market-data.json`이 없으면 None.

    WTI 일별 정산가(`daily_close`)를 적지 않은 배치는 `market.WTI`를 그 배치 미국 장 날짜(`as_of`)까지의 `reference.db` 정산가로 바꾼다.
    수집기는 2026-11-10 배치부터 정산가를 적었고, 그 전 배치의 WTI 값은 거래 중 시세이기 때문이다.
    """
    folder = report_path(vault, day, index).parent
    market = folder / "market-data.json"
    if not market.is_file():
        return None
    macro = folder / "macro-data.json"
    found = json.loads(market.read_text(encoding="utf-8"))
    prices = found.setdefault("market", {})
    if found.get("as_of") and not (prices.get("WTI") or {}).get("daily_close"):
        prices["WTI"] = settled_oil(vault, found["as_of"])
    return found, json.loads(macro.read_text(encoding="utf-8")) if macro.is_file() else {}


def readings(market: dict, macro: dict) -> dict[str, tuple[str, dict]]:
    """`report-template.md` `미국 거시 지표` 표의 지표 이름마다 (기준일, 원값). 값을 수집하지 못한 지표는 뺀다.

    수집기는 미국 장의 날짜를 적는다. 미국 장은 한국 시각으로 다음 날 아침에 마감하므로 기준일은 그 날짜에 하루를 더한 한국 날짜다.
    """
    as_of = market.get("as_of")
    oil = (market.get("market") or {}).get("WTI") or {}
    high_yield = (macro.get("fred") or {}).get("하이일드 스프레드") or {}
    path = (macro.get("policy") or {}).get("연방기금 선물 내재 경로") or {}
    found = {
        "공포·탐욕 지수": (as_of, macro.get("fear_greed"), "score"),
        "WTI 유가": (oil.get("date"), oil, "daily_close"),
        "연준 금리 경로": (path.get("date"), path, "meetings"),
        "하이일드 스프레드": (high_yield.get("date"), high_yield, "pct_1y"),
    }
    return {name: ((dt.date.fromisoformat(date) + dt.timedelta(days=1)).isoformat(), value)
            for name, (date, value, key) in found.items()
            if date and isinstance(value, dict) and value.get(key) is not None}


def signed(value: float, digits: int = 1) -> str:
    """부호를 붙인 숫자. 빼기는 `−`로 쓰고, 반올림해 0이 되면 부호를 붙이지 않는다."""
    text = f"{value:+.{digits}f}"
    return text[1:] if float(text) == 0 else text.replace("-", "−")


def zone(zones: list[list], value: float) -> list:
    """`value`가 든 구간의 [이름, 색]."""
    found = next((item for item in zones if value <= item[0]), zones[-1])
    return [found[2], found[1]]


def year_rank(rank: float) -> list:
    """1년 백분위 `rank`를 `1년 상위 N%`·`1년 하위 N%`로 적은 상태. 값이 클수록 하락 쪽인 지표에 쓰므로 상위 20% 안은 파랑, 하위 20% 안은 빨강이다."""
    name = ("1년 최고" if rank >= 100 else "1년 최저" if rank <= 0 else
            f"1년 상위 {100 - rank:g}%" if rank >= 50 else f"1년 하위 {rank:g}%")
    return [name, DOWN if rank >= 80 else UP if rank <= 20 else NEUTRAL]


def month_day(day: str) -> str:
    """`2026-11-06`을 `11/6`으로 적는다."""
    return f"{int(day[5:7])}/{int(day[8:10])}"


def indicator_card(name: str, date: str, value: dict, weeks: list[tuple[str, dict]]) -> dict:
    """지표 하나의 카드 값. `weeks`는 앞 `WEEKS`주 동안 주마다 마지막 (기준일, 원값)이고 마지막 항목이 오늘 값이다.
    반원 속도계는 작은 값을 왼쪽에, 큰 값을 오른쪽에 둔다.
    주별 막대 그림(`columns`)은 가로축이 시간이므로 지난주를 왼쪽에, 오늘을 오른쪽에 둔다. 연준 금리 경로(`diverge`)도 가로축이 시간이므로 가까운 회의를 왼쪽에 두고, 0 가로선 위에 인상을, 아래에 인하를 둔다.
    금리 경로의 세로축 상한(`max`)은 날마다 같은 `RATE_RANGE_BP`이고, 그림은 금리 한 번 변경 폭(`step`)의 위아래 높이에 점선 가로선을 긋는다.
    유가의 일별 선 그림(`daily`)은 원값의 일별 정산가를 앞 날짜부터 오늘까지 왼쪽에서 오른쪽으로 잇는다. 정산가 날짜도 미국 장의 날짜이므로 하루를 더해 적는다.
    `help`는 카드 이름 뒤의 물음표 단추가 띄우는 설명 상자의 문단 목록이고, 지표를 무엇으로 계산하는지와 값을 읽는 법을 쓴다.
    `asof`는 출처와 기준일이고, 기준일은 한국 날짜이므로 날짜 뒤에 KST를 붙인다."""
    when = f"{month_day(date)} KST"
    if name == "공포·탐욕 지수":
        score = value["score"]
        guide = ["CNN이 지표 7개를 합쳐 미국 주식시장의 투자 심리를 0점에서 100점 사이로 매긴 점수예요.",
                 "25 이하면 극단 공포, 75를 넘으면 극단 탐욕이에요. 점수가 낮을수록 투자자는 주식을 팔고 안전자산을 사요."]
        return {"tab": "공포·탐욕", "help": guide, "asof": f"CNN · {when}", "value": f"{score:g}", "state": zone(FEAR_GREED_ZONES, score),
                "figure": {"type": "semi", "min": 0, "max": 100, "zones": FEAR_GREED_ZONES, "value": score, "ends": ["공포", "탐욕"]}}
    if name == "하이일드 스프레드":
        level = value["value"]
        guide = ["신용등급이 낮은 미국 회사채의 금리에서 미국 국채의 금리를 뺀 값이에요. 투자자가 경기를 나쁘게 볼수록 스프레드가 커져요.",
                 "1년 상위 3%면 지난 1년 가운데 오늘보다 스프레드가 높았던 날이 3%뿐이에요."]
        top = math.ceil(max(item["value"] for _, item in weeks) + 0.3)
        return {"tab": "신용", "help": guide, "asof": f"FRED · {when}", "value": f"{level:.2f}", "unit": "%",
                "state": year_rank(value["pct_1y"]),
                "figure": {"type": "columns", "bars": [[month_day(day), item["value"], f"{item['value']:.2f}%"] for day, item in weeks],
                           "max": top, "lines": [[step, f"{step}%"] for step in range(1, top + 1)]}}
    if name == "WTI 유가":
        level = value["value"]
        guide = ["미국 텍사스산 원유(WTI) 1배럴의 선물 정산가를 달러로 적은 값이에요.",
                 "유가가 오르면 물가가 올라요. 물가가 오르면 연준이 기준금리를 내리기 어려워져요. 1년 상위 %는 지난 1년 가운데 오늘보다 유가가 높았던 날의 비율이에요."]
        points = [[(dt.date.fromisoformat(day) + dt.timedelta(days=1)).isoformat(), price, f"${price:.2f}"]
                  for day, price in value["daily_close"]]
        return {"tab": "유가", "help": guide, "asof": f"WTI 정산가 · {when}", "value": f"{level:.2f}", "unit": "달러",
                "state": year_rank(value["pct_1y"]),
                "figure": {"type": "daily", "points": points}}
    meetings = value["meetings"][:3]
    first = meetings[0]
    month = f"{int(first['meeting'][5:7])}월"
    move = first["cumulative_bp"]
    state = ([f"{month} 인상 예상", DOWN] if move >= RATE_MOVE_BP else [f"{month} 인하 예상", UP] if move <= -RATE_MOVE_BP
             else [f"{month} 동결 예상", NEUTRAL])
    rows = [[f"{int(item['meeting'][5:7])}월", item["cumulative_bp"], f"{signed(item['cumulative_bp'] / 100, 2)}%p"]
            for item in meetings]
    guide = ["앞으로 열리는 연준 회의 세 번마다 시장이 예상하는 기준금리의 누적 변화예요. 예상치는 연방기금 금리 선물에서 계산해요.",
             f"다음 회의까지 +{RATE_MOVE_BP / 100:g}%p 이상이면 인상 예상, −{RATE_MOVE_BP / 100:g}%p 이하면 인하 예상, 그 사이면 동결 예상이에요. "
             "인상 예상은 기업의 차입 비용을 키우므로 주가에 부정적이에요."]
    return {"tab": "금리 경로", "help": guide, "asof": f"연방기금 선물 · {when}", "value": signed(move / 100, 2), "unit": "%p", "state": state,
            "figure": {"type": "diverge", "rows": rows, "max": RATE_RANGE_BP, "step": RATE_STEP_BP}}


def indicator_cards(vault: Path, index: str, date: dt.date) -> dict[str, dict]:
    """그날 리포트의 지표 이름마다 카드 값. 앞 `WEEKS`주 리포트의 값을 기준일마다 모아 주마다 마지막 값을 함께 넘긴다."""
    current = batch_data(vault, index, date)
    if not current:
        return {}
    found: dict[str, dict[str, dict]] = {}
    for back in range(WEEKS * 7 + 7, 0, -1):
        past = batch_data(vault, index, date - dt.timedelta(days=back))
        for name, (day, value) in (readings(*past) if past else {}).items():
            found.setdefault(name, {})[day] = value
    cards = {}
    for name, (day, value) in readings(*current).items():
        seen_values = sorted({**found.get(name, {}), day: value}.items())
        weekly = {dt.date.fromisoformat(seen).isocalendar()[:2]: (seen, item) for seen, item in seen_values}
        cards[name] = indicator_card(name, day, value, list(weekly.values())[-WEEKS:])
    return cards


def mark_indicators(body: str, cards: dict[str, dict]) -> str:
    """`미국 거시 지표` 절의 소제목 가운데 `cards`에 있는 지표에 카드 값(`data-card`)을 단다. 소제목에 이미 있던 카드 값은 지운다."""
    head = re.search(rf'<h2 id="[^"]*">{INDICATORS_TITLE}</h2>', body)
    if not head:
        return body
    end = body.find("<h2", head.end())
    end = len(body) if end < 0 else end

    def heading(match: re.Match) -> str:
        name = html.unescape(re.sub(r"<[^>]+>", "", match.group(2))).strip()
        attrs = re.sub(r'\s+data-card="[^"]*"', "", match.group(1))
        if name not in cards:
            return f'<h3{attrs}>{match.group(2)}</h3>'
        card = html.escape(json.dumps(cards[name], ensure_ascii=False))
        return f'<h3{attrs} data-card="{card}">{match.group(2)}</h3>'

    section = re.sub(r"<h3([^>]*)>(.*?)</h3>", heading, body[head.end():end], flags=re.DOTALL)
    return body[:head.end()] + section + body[end:]



def mark_issue_ids(body: str, bundles: Path, events: dict[int, list[tuple[str, str | None]]], day: dt.date) -> str:
    """`상세 이슈 해설` 절의 번호 붙은 이슈 소제목에 `system/issues.json`의 그 번호 `id`를 `data-issue`로 단다.
    이슈 해설을 쓴 날짜를 `data-written`으로 함께 달고, 그 이슈를 새로 썼으면(`rewrite`) `data-new`를,
    앞 리포트에서 옮겨 왔으면(`carry`) 처음 쓴 날짜부터 리포트 날짜까지의 날 수를 `data-age`로 단다.
    `events`에 그 번호가 있으면 결과를 다룬 이벤트 이름을 `data-event`로 함께 달고, 그 이벤트가 모두 중요도 낮음이면 `data-event-level="low"`도 단다."""
    head = re.search(rf'<h2 id="[^"]*">{ISSUES_TITLE}</h2>', body)
    if not head or not bundles.is_file():
        return body
    marked = {bundle["issue"]: bundle for bundle in json.loads(bundles.read_text(encoding="utf-8"))["issues"]}
    end = body.find("<h2", head.end())
    end = len(body) if end < 0 else end

    def heading(match: re.Match) -> str:
        number = re.match(r"(\d+)\.\s", html.unescape(re.sub(r"<[^>]+>", "", match.group(2))).strip())
        bundle = marked.get(int(number.group(1))) if number else None
        if not bundle:
            return match.group(0)
        written = dt.date.fromisoformat(bundle["carry"]["date"]) if "carry" in bundle else day
        state = f' data-written="{written}"' + (" data-new" if "rewrite" in bundle else "")
        if "carry" in bundle:
            state += f' data-age="{(day - written).days}"'
        found = events.get(int(number.group(1)), [])
        event = f' data-event="{html.escape(" · ".join(name for name, _ in found))}"' if found else ""
        if found and all(level == "low" for _, level in found):
            event += ' data-event-level="low"'
        return f'<h3{match.group(1)} data-issue="{html.escape(bundle["id"])}"{state}{event}>{match.group(2)}</h3>'

    section = re.sub(r"<h3([^>]*)>(.*?)</h3>", heading, body[head.end():end], flags=re.DOTALL)
    return body[:head.end()] + section + body[end:]


def mark_issue_images(body: str, assets: Path, plan: Path, target: Path, out: Path) -> str:
    """`상세 이슈 해설` 절의 번호 붙은 이슈 소제목 뒤에 본문 그림 `assets/issue-{번호}-1.webp`와 `system/issue-images.json`의 그 그림 사진 설명을 넣고,
    목록 그림 `assets/issue-{번호}-2.webp`가 있으면 그 주소를 소제목의 `data-cover`에 적는다. 그림이 없는 이슈는 그대로 둔다."""
    head = re.search(rf'<h2 id="[^"]*">{ISSUES_TITLE}</h2>', body)
    if not head:
        return body
    plans = {str(issue["issue"]): issue["images"] for issue in json.loads(plan.read_text(encoding="utf-8"))["issues"]} if plan.is_file() else {}
    end = body.find("<h2", head.end())
    end = len(body) if end < 0 else end

    def heading(match: re.Match) -> str:
        number = re.match(r"(\d+)\.\s", html.unescape(re.sub(r"<[^>]+>", "", match.group(1))).strip())
        if not number:
            return match.group(0)
        heading_html = match.group(0)
        cover = assets / f"issue-{number.group(1)}-2.webp"
        if cover.is_file():
            shutil.copy2(cover, target / cover.name)
            heading_html = heading_html.replace("<h3", f'<h3 data-cover="{versioned(target / cover.name, out)}"', 1)
        source = assets / f"issue-{number.group(1)}-1.webp"
        if not source.is_file():
            return heading_html
        shutil.copy2(source, target / source.name)
        with Image.open(source) as picture:
            width, height = picture.size
        caption = (plans.get(number.group(1)) or [{}])[0].get("caption", "").strip()
        note = f"<figcaption>{html.escape(caption)}</figcaption>" if caption else ""
        photo = (f'<figure class="photo"><div class="frame"><img src="{versioned(target / source.name, out)}" width="{width}" height="{height}" alt="">'
                 f'<span class="ai">AI 생성 이미지</span></div>{note}</figure>')
        return f'{heading_html}\n<figure class="issue-image">{photo}</figure>'

    section = re.sub(r"<h3[^>]*>(.*?)</h3>", heading, body[head.end():end], flags=re.DOTALL)
    return body[:head.end()] + section + body[end:]


def mark_issue_charts(body: str, plan: Path) -> str:
    """`상세 이슈 해설` 절의 번호 붙은 이슈마다 `system/issue-charts.json`의 카드 값을 이슈 해설 말머리 뒤 `after`번째 문단 다음에 넣는다.
    본문 소제목(`h5`)은 문단으로 세지 않는다. 카드는 문단 사이에만 넣으므로, 그 문단 바로 뒤가 소제목이면 바로 뒤가 소제목이 아닌 다음 문단 뒤에 넣는다."""
    head = re.search(rf'<h2 id="[^"]*">{ISSUES_TITLE}</h2>', body)
    if not head or not plan.is_file():
        return body
    cards = {chart["card"]["issue"]: chart["card"] for chart in json.loads(plan.read_text(encoding="utf-8")).get("charts", [])
             if "card" in chart}
    end = body.find("<h2", head.end())
    end = len(body) if end < 0 else end
    section = body[head.end():end]
    starts = [match.start() for match in re.finditer(r"<h3[^>]*>", section)] + [len(section)]
    parts = [section[:starts[0]]]
    for start, stop in zip(starts, starts[1:]):
        issue = section[start:stop]
        number = re.match(r"(\d+)\.\s", html.unescape(re.sub(r"<[^>]+>", "", issue[:issue.find("</h3>")])).strip())
        lead = issue.find("</h4>")
        card = cards.get(int(number.group(1))) if number else None
        if card and lead >= 0:
            closes = [match.end() for match in re.finditer(r"</p>", issue[lead:])]
            gaps = [k for k, close in enumerate(closes, 1) if not re.match(r"\s*<h5\b", issue[lead + close:])]
            if gaps:
                at = lead + closes[next((k for k in gaps if k >= card["after"]), gaps[-1]) - 1]
                figure = f'\n<figure class="issue-chart" data-card="{html.escape(json.dumps(card, ensure_ascii=False))}"></figure>'
                issue = issue[:at] + figure + issue[at:]
        parts.append(issue)
    return body[:head.end()] + "".join(parts) + body[end:]


def mark_issue_carry(body: str, bundles: Path, index: str, out: Path) -> str:
    """앞 리포트에서 옮겨 온 이슈(`system/issues.json`의 `carry`)는 소제목 뒤 내용을 처음 쓴 리포트 공개본의 그 번호 이슈 조각으로 바꿔,
    그날의 그림과 그래프를 그대로 보인다. 오늘 소제목에 목록 그림(`data-cover`)이 없으면 처음 쓴 리포트의 소제목에 적힌 목록 그림을 옮겨 단다.
    처음 쓴 리포트의 공개본이 없으면 그대로 둔다."""
    if not bundles.is_file():
        return body
    origins = {bundle["id"]: bundle["carry"] for bundle in json.loads(bundles.read_text(encoding="utf-8"))["issues"] if "carry" in bundle}
    parts, last = [], 0
    for start, stop in issue_segments(body):
        segment = body[start:stop]
        issue = re.match(r'<h3[^>]*data-issue="([^"]*)"', segment)
        origin = origins.get(html.unescape(issue.group(1))) if issue else None
        page = out / "r" / f"{origin['date'].replace('-', '')}-{index}" / "report.html" if origin else None
        if not page or not page.is_file():
            continue
        earlier = HISTORY_RE.sub("", page.read_text(encoding="utf-8"))
        found = next((earlier[at:end] for at, end in issue_segments(earlier)
                      if re.match(rf"{origin['issue']}\.\s", html.unescape(re.sub(r"<[^>]+>", "", earlier[at:earlier.find("</h3>", at)])).strip())), None)
        if found is None:
            continue
        cut = segment.find("</h3>") + len("</h3>")
        heading_html = segment[:cut]
        cover = re.match(r'<h3[^>]*\sdata-cover="([^"]*)"', found)
        if cover and "data-cover=" not in heading_html[:heading_html.find(">")]:
            heading_html = heading_html.replace("<h3", f'<h3 data-cover="{cover.group(1)}"', 1)
        parts += [body[last:start], heading_html, re.sub(r'\sid="[^"]*"', "", found[found.find("</h3>") + len("</h3>"):])]
        last = stop
    return "".join(parts) + body[last:]


def issue_segments(body: str) -> list[tuple[int, int]]:
    """`상세 이슈 해설` 절에서 이슈 소제목마다 소제목부터 다음 소제목 앞까지의 위치."""
    head = re.search(rf'<h2 id="[^"]*">{ISSUES_TITLE}</h2>', body)
    if not head:
        return []
    end = body.find("<h2", head.end())
    end = len(body) if end < 0 else end
    starts = [match.start() for match in re.compile(r"<h3[^>]*>").finditer(body, head.end(), end)] + [end]
    return list(zip(starts, starts[1:]))


def explainer_title(segment: str) -> str:
    """이슈 조각의 이슈 해설 말머리 뒤 소제목."""
    title = re.search(r"<h4[^>]*><mark>이슈 해설</mark>(.*?)</h4>", segment, re.DOTALL)
    return html.unescape(re.sub(r"<[^>]+>", "", title.group(1))).strip() if title else ""


def issue_section(document: Path, folder: Path, vault: Path) -> str:
    """기사 문서 `document`(`report.md`나 `news.md`)의 `상세 이슈 해설` 절 HTML. 기사 폴더 `folder`의 `system/terms.json` 자리마다 용어 단추를 넣고,
    `system/issue-charts.json`의 이슈 그래프 카드를 문단 사이에 넣는다. 공개본 금지어는 검사하지 않는다. 절이 없으면 빈 글이다."""
    text = plain_markdown(mark_terms(document.read_text(encoding="utf-8"), folder / "system" / "terms.json", vault))
    section = ISSUES_RE.search(text)
    if not section:
        return ""
    body = subprocess.run(PANDOC, input=section.group(0), capture_output=True, text=True, check=True).stdout
    return mark_issue_charts(mark_issue_summaries(body), folder / "system" / "issue-charts.json")


SUMMARY_RE = re.compile(r"(<h3[^>]*)(>.*?</h3>)\s*<p>요약:\s*(.*?)</p>\s*", re.DOTALL)


def mark_issue_summaries(body: str) -> str:
    """이슈 소제목 바로 뒤의 `요약: {문장}` 문단을 지우고 그 문장을 소제목의 `data-summary`에 적는다."""
    def summary(match: re.Match) -> str:
        text = html.unescape(re.sub(r"<[^>]+>", "", match.group(3))).strip()
        return f'{match.group(1)} data-summary="{html.escape(text)}"{match.group(2)}\n'
    return SUMMARY_RE.sub(summary, body)


def issue_articles(document: Path, folder: Path, vault: Path) -> list[dict]:
    """기사 문서의 `상세 이슈 해설` 절에서 번호 붙은 기사마다 번호(`issue`), 제목(`title`), 요약(`summary`, 없으면 빈 글), 소제목 줄(`subheads`), 머리 줄(`headline`), 머리 줄 뒤 본문 HTML(`html`).
    제목은 `###` 줄에서 번호와 끝의 표식을 뺀 글이다. 소제목 줄은 제목과 이슈 해설 말머리 사이 목록의 항목 글이고, 목록이 없으면 빈 목록이다.
    본문의 `id` 속성은 지운다. 미니 앱이 여러 기사를 한 화면에 그릴 때 겹치기 때문이다."""
    body = issue_section(document, folder, vault)
    found = []
    for start, stop in issue_segments(body):
        segment = body[start:stop]
        heading = re.match(r"<h3[^>]*>(.*?)</h3>", segment, re.DOTALL)
        title = html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"(?:\s*<code[^>]*>.*?</code>)+\s*$", "", heading.group(1)))).strip()
        number = re.match(r"(\d+)\.\s+", title)
        if not number:
            continue
        lead = segment.find("<h4")
        items = re.search(r"<ul>(.*?)</ul>", segment[heading.end():lead], re.DOTALL) if lead >= 0 else None
        subheads = [html.unescape(re.sub(r"<[^>]+>", "", item)).strip()
                    for item in re.findall(r"<li>(.*?)</li>", items.group(1), re.DOTALL)] if items else []
        cut = segment.find("</h4>", lead) + len("</h4>") if lead >= 0 else heading.end()
        summary = re.match(r'<h3[^>]*\sdata-summary="([^"]*)"', segment)
        found.append({"issue": int(number.group(1)), "title": title[number.end():], "summary": html.unescape(summary.group(1)) if summary else "",
                      "subheads": subheads, "headline": explainer_title(segment),
                      "html": re.sub(r'\sid="[^"]*"', "", segment[cut:]).strip()})
    return found


def linked_nodes(source: Path, item: str) -> set[str]:
    """`source` 리포트에서 사안 `item`과 같은 사안으로 보는 노드. 그 리포트 `system/issues.json`에서 `item`을 노드로 묶은 이슈의 노드를 더하고, 트리거 노드는 뺀다."""
    linked = source.parent / "system" / "issues.json"
    earlier = json.loads(linked.read_text(encoding="utf-8"))["issues"] if linked.is_file() else []
    same = {item}.union(*(bundle["nodes"] for bundle in earlier if item in bundle["nodes"]))
    return {node for node in same if not node.startswith("trigger:")}


def result_issue(vault: Path, index: str, source: Path, name: str, day: dt.date, date: dt.date) -> str | None:
    """`source` 리포트가 적은 이벤트의 결과를 다룬 이슈를 `리포트 키/이슈 번호`로. 발표일 뒤 리포트 날짜까지의 첫 리포트에서,
    그 리포트 바로 앞 리포트가 이벤트의 사안과 같은 사안으로 보는 노드를 `id`나 노드로 가진 이슈다. 그런 리포트나 이슈가 없으면 None이다."""
    item = tree_issues(source).get(name, {}).get("item")
    after = [path for path in reports(vault, index, date) if path.parent.parent.name > f"{day}"]
    if not item or not after:
        return None
    target = after[-1]
    bundles = target.parent / "system" / "issues.json"
    previous = reports(vault, index, dt.date.fromisoformat(target.parent.parent.name) - dt.timedelta(days=1))
    if not bundles.is_file() or not previous:
        return None
    same = linked_nodes(previous[0], item)
    lineage = issue_lineage(vault, index, dt.date.fromisoformat(target.parent.parent.name))
    for bundle in json.loads(bundles.read_text(encoding="utf-8"))["issues"]:
        if same & set().union(*(lineage_items(lineage, node) for node in {bundle["id"], *bundle["nodes"]})):
            return f"{target.parent.parent.name.replace('-', '')}-{index}/{bundle['issue']}"
    return None


def issue_events(vault: Path, index: str, day: dt.date) -> dict[int, list[tuple[str, str | None]]]:
    """오늘 이슈 번호마다, 바로 앞 리포트가 적은 이벤트 가운데 두 리포트 사이에 발표되어 그 이슈가 결과를 다룬 이벤트의 이름과 `data-level` 값."""
    bundles = report_path(vault, day, index).parent / "system" / "issues.json"
    previous = reports(vault, index, day - dt.timedelta(days=1))
    if not bundles.is_file() or not previous:
        return {}
    source = previous[0]
    since = dt.date.fromisoformat(source.parent.parent.name)
    items = tree_issues(source)
    lineage = issue_lineage(vault, index, day)
    found: dict[int, list[tuple[str, str | None]]] = {}
    for when, name, chunk in event_items(source.read_text(encoding="utf-8"), since):
        item = items.get(name, {}).get("item")
        if not item or not since <= when < day:
            continue
        tag = LEVEL_RE.search(chunk.partition("\n")[0])
        level = LEVELS.get(tag.group(1)) if tag else None
        same = linked_nodes(source, item)
        for bundle in json.loads(bundles.read_text(encoding="utf-8"))["issues"]:
            if same & set().union(*(lineage_items(lineage, node) for node in {bundle["id"], *bundle["nodes"]})):
                found.setdefault(bundle["issue"], []).append((name, level))
    return found


def issue_history(vault: Path, index: str, day: dt.date, out: Path) -> dict[str, list[tuple[dt.date, int, str]]]:
    """오늘 이슈 `id`마다, 그 `id`나 그 항목의 계보(`lineage_items`)에 든 항목을 노드로 묶은 앞 날짜 이슈의 날짜와 이슈 번호와 공개본 이슈 조각을 날짜 순으로.
    앞 리포트에서 옮겨 온 앞 날짜 이슈는 처음 쓴 날짜의 이슈와 같은 조각이므로 넣지 않고, 오늘 옮겨 온 이슈는 처음 쓴 날짜의 이슈를 넣지 않는다."""
    bundles = report_path(vault, day, index).parent / "system" / "issues.json"
    if not bundles.is_file():
        return {}
    today = json.loads(bundles.read_text(encoding="utf-8"))["issues"]
    history = {bundle["id"]: [] for bundle in today}
    lineage = issue_lineage(vault, index, day)
    family = {issue: lineage_items(lineage, issue) for issue in history}
    carried = {bundle["id"]: bundle["carry"]["date"] for bundle in today if "carry" in bundle}
    for source in sorted(vault.glob(f"routine/invest/*/*/{index}/system/issues.json")):
        name = source.parent.parent.parent.name
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", name) or (past := dt.date.fromisoformat(name)) >= day:
            continue
        page = out / "r" / f"{past:%Y%m%d}-{index}" / "report.html"
        if not page.is_file():
            continue
        body = HISTORY_RE.sub("", page.read_text(encoding="utf-8"))
        segments = {}
        for start, stop in issue_segments(body):
            issue = re.match(r'<h3[^>]*data-issue="([^"]*)"', body[start:stop])
            if issue:
                segments[html.unescape(issue.group(1))] = body[start:stop]
        for bundle in json.loads(source.read_text(encoding="utf-8"))["issues"]:
            if "carry" in bundle:
                continue
            for issue in history:
                if family[issue] & set(bundle["nodes"]) and bundle["id"] in segments and carried.get(issue) != name:
                    history[issue].append((past, bundle["issue"], segments[bundle["id"]]))
    return history


def history_sections(body: str, history: dict[str, list[tuple[dt.date, int, str]]], day: dt.date) -> dict[str, list[dict]]:
    """번호 붙은 이슈마다 앞 날짜 이슈 조각(`html`)과 날짜(`day`), 이슈 해설 소제목(`title`)을 날짜 순으로 담은 `history.json` 값. 키는 이슈의 `data-issue`다.
    마지막 항목은 오늘 이슈이고, 그 항목의 날짜는 이슈 해설을 쓴 날짜(`data-written`)이며 조각은 비운다."""
    sections = {}
    for start, stop in issue_segments(body):
        segment = body[start:stop]
        issue = re.match(r'<h3[^>]*data-issue="([^"]*)"', segment)
        past = history.get(html.unescape(issue.group(1)), []) if issue else []
        if not past:
            continue
        days = [(when, explainer_title(chunk), re.sub(r'\sid="[^"]*"', "", chunk)) for when, _, chunk in past]
        written = re.match(r'<h3[^>]*data-written="([^"]*)"', segment)
        days.append((dt.date.fromisoformat(written.group(1)) if written else day, explainer_title(segment), ""))
        sections[html.unescape(issue.group(1))] = [{"day": str(when), "title": title, "html": chunk} for when, title, chunk in days]
    return sections


def outlook_sections(body: str, point: str) -> dict | None:
    """`outlook.json` 값. `1개월 지수 방향 예측` 절에서 말머리가 `OUTLOOK_SECTIONS`인 소제목마다 소제목부터 다음 소제목 앞까지의 HTML을 그대로 담는다.

    세 절 가운데 하나라도 없는 리포트는 `None`이다.
    """
    head = re.search(rf'<h2 id="[^"]*">{OUTLOOK_TITLE}</h2>', body)
    if not head:
        return None
    end = body.find("<h2", head.end())
    section = body[head.end():len(body) if end < 0 else end]
    starts = [found.start() for found in re.finditer(r"<h3\b", section)] + [len(section)]
    sections = {}
    for start, stop in zip(starts, starts[1:]):
        title = re.match(r"<h3[^>]*><mark>([^<]*)</mark>", section[start:])
        if title and title[1] in OUTLOOK_SECTIONS:
            sections[title[1]] = section[start:stop].strip()
    if len(sections) < len(OUTLOOK_SECTIONS):
        return None
    return {"point": point, "sections": {name: sections[name] for name in OUTLOOK_SECTIONS}}


def link_later(entries: dict, key: str, history: dict[str, list[tuple[dt.date, int, str]]], bundles: Path) -> None:
    """`key` 리포트 이슈의 히스토리에 든 앞 날짜 이슈마다, 그 리포트 목록 항목의 `later`에 이슈 번호를 키로 `key/이슈 번호`를 적는다.
    이미 더 늦은 리포트를 적은 번호는 그대로 둔다."""
    if not bundles.is_file():
        return
    index = key.split("-")[1]
    numbers = {bundle["id"]: bundle["issue"] for bundle in json.loads(bundles.read_text(encoding="utf-8"))["issues"]}
    for issue, past in history.items():
        for when, number, _ in past:
            earlier = entries.get(f"{when:%Y%m%d}-{index}")
            if earlier is None or issue not in numbers:
                continue
            later = earlier.setdefault("later", {})
            if later.get(str(number), "")[:8] <= key[:8]:
                later[str(number)] = f"{key}/{numbers[issue]}"


def build(date: str, index: str, vault: Path, out: Path) -> str:
    source = vault / f"routine/invest/{date[:7]}/{date}/{index}/report.md"
    if not source.is_file():
        raise SystemExit(f"리포트가 없다: {source}")
    key = f"{date.replace('-', '')}-{index}"
    target = out / "r" / key
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True)

    text = source.read_text(encoding="utf-8")
    card = summary_cards(index, date, source.parent, vault)
    text = mark_terms(text, source.parent / "system" / "terms.json", vault)
    markdown = public_markdown(text, vault, target, f"r/{key}")
    day = dt.date.fromisoformat(date)
    past, branches = past_events(vault, index, day)
    if past:
        markdown = re.sub(rf"^## {EVENTS_TITLE}\s*\n", lambda m: m.group(0) + "\n" + past + "\n", markdown,
                          count=1, flags=re.MULTILINE)
    title = next((line[2:].strip() for line in markdown.splitlines() if line.startswith("# ")), key)
    markdown = re.sub(r"^# .*\n", "", markdown, count=1, flags=re.MULTILINE)
    markdown = ISSUES_RE.sub(f"{ISSUES_MARK}\n\n", markdown, count=1)
    body = subprocess.run(PANDOC, input=markdown, capture_output=True, text=True, check=True).stdout
    head, mark, tail = body.partition(ISSUES_MARK)
    if mark:
        body = head + issue_section(source, source.parent, vault) + tail.lstrip("\n")
    body = TABLE_RE.sub(lambda m: mark_events(m.group(0)), body)
    display = source.parent / "system" / "display.json"
    # 10/21까지의 `display.json`은 `next`에 이슈 이름만 적어 갈래 값이 없으므로, 갈래를 적은 항목만 갈래 변화 표시에 쓴다.
    upcoming = [issue for issue in json.loads(display.read_text(encoding="utf-8"))["next"] if isinstance(issue, dict)] if display.is_file() else []
    body = mark_days(body, day, branches, announcements(vault, index, day), upcoming,
                     functools.cache(scenario_tree(vault).reaction_session))
    body = mark_indicators(body, indicator_cards(vault, index, day))
    body = mark_issue_ids(body, source.parent / "system" / "issues.json", issue_events(vault, index, day), day)
    body = mark_issue_images(body, source.parent / "assets", source.parent / "system" / "issue-images.json", target, out)
    body = mark_issue_carry(body, source.parent / "system" / "issues.json", index, out)
    history = issue_history(vault, index, day, out)
    point = judgment_point(source.parent)
    parts = write_parts(target, {"history": history_sections(body, history, day), "cards": card, "outlook": outlook_sections(body, point)})
    (target / "report.html").write_text(body, encoding="utf-8")

    entries = published_entries(out)
    heading = TITLE_RE.match(html.unescape(title))
    if not heading:
        raise SystemExit(f"제목 끝에 날짜가 없다: {title}")
    now = dt.datetime.now(SEOUL).strftime("%Y-%m-%d %H:%M")
    written = entries.get(key, {}).get("written") or now
    later = entries.get(key, {}).get("later")
    entries[key] = {"title": heading.group(1), "day": heading.group(2), "written": written, "updated": now, "date": date, "index": index,
                    "point": point}
    if parts:
        entries[key]["parts"] = parts
    if later:
        entries[key]["later"] = later
    if (move := moves(vault, index, date)):
        entries[key]["moves"] = move
    link_later(entries, key, history, source.parent / "system" / "issues.json")
    write_entries(out, entries)
    rewind(index, vault, out)
    market(vault, out)
    return key


def write_parts(target: Path, values: dict) -> list[str]:
    """값이 있는 이름마다 리포트 폴더 `target`에 `{이름}.json`을 쓰고, 쓴 이름을 돌려준다."""
    names = [name for name, value in values.items() if value]
    for name in names:
        (target / f"{name}.json").write_text(json.dumps(values[name], ensure_ascii=False) + "\n", encoding="utf-8")
    return names


def published_entries(out: Path) -> dict:
    listing = out / "r" / "index.json"
    return json.loads(listing.read_text(encoding="utf-8")) if listing.exists() else {}


def write_entries(out: Path, entries: dict) -> None:
    (out / "r" / "index.json").write_text(json.dumps(dict(sorted(entries.items(), reverse=True)), ensure_ascii=False, indent=1) + "\n",
                                         encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="판단 리포트 공개본을 `invest-reports` 미니 앱 조각으로 만든다")
    parser.add_argument("--date", help="리포트 날짜 YYYY-MM-DD")
    parser.add_argument("--index", help="지수 폴더 이름 (nasdaq, biotech)")
    parser.add_argument("--vault", default=str(Path.home() / "obsidian-vault"))
    parser.add_argument("--out", default=str(ROOT))
    parser.add_argument("--market", action="store_true", help="리포트 대신 시장 페이지의 지도와 종목 상세 페이지의 값(`r/market.json`·`r/stocks/`·`r/candles.json`)만 다시 쓴다")
    parser.add_argument("--progress", action="store_true", help="리포트 대신 오늘 판단 배치의 진척 단계(invest-live DO `progress`)만 쓴다")
    args = parser.parse_args()
    vault, out = Path(args.vault).expanduser(), Path(args.out)
    if args.market:
        print(market(vault, out))
        return 0
    # `--progress`는 새 값을 DO에 쓴 회차에 `progress`를, 쓰지 않은 회차에 빈 줄을 찍는다.
    if args.progress:
        value = progress(vault, out)
        if value is not None:
            post_live("progress", value)
        print("progress" if value is not None else "")
        return 0
    if not (args.date and args.index):
        parser.error("--market이나 --progress가 아니면 --date와 --index가 필요하다")
    print(build(args.date, args.index, vault, out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
