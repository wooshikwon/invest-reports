"""종목 상세 급등락 분석 블록과 한 눈에 보기 지도 테두리의 동작 시험. 종목 상세와 지도를 `fixtures.moves`의 SAMPLE 사유와 직접 만든 실시간 값으로 연다.

    python3 tests/golden/moves.py --data ~/repos/invest-reports-news --code /tmp/u7-app --shots /tmp/u7-shots --scale 2

`--data`는 2026-11-19 나스닥·바이오 리포트와 `r/market.json` 지도, `r/stocks/{NVDA,META,AMGN,AMD}.json`이 있는 리포트 자료이고, 종목 종가는 11/19가 마지막이다.
`--code`는 `app.html`과 `assets/`, `maps/`가 있는 폴더이고 없으면 저장소 맨 위다. `--scale`은 스크린숏의 배율이다.
뉴스 Worker 응답은 `capture.Server`가 `fixtures.news_answer`로 지어내고, 사유는 `Server.moves`를 바꿔 고른다. 무응답은 `Server.news_down`으로 요청을 abort해 만든다.
실시간 값은 `Server.live`를 11/20 정규장 값 하나로 바꿔 만든다. 앱은 화면이 다시 보일 때(`visibilitychange`) 실시간 값을 바로 받으므로, 값을 바꾼 뒤 그 이벤트를 보내 다시 받게 한다.
화면 시각은 `fixtures.NOW`(11/19 23:45 KST)다.
"""
import argparse
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

import capture
import fixtures

NASDAQ = "20261119-nasdaq"
# 지도 시험은 가장 늦은 리포트(11/20)를 연다. 지난 리포트의 지도는 실시간 값과 사유를 받지 않는다.
LATEST_BIOTECH = "20261120-biotech"
FAILS = []
# 첫 상자 안 노드 차례(보이는 주가 카드, 급등락 분석 블록)와 블록이 보이는지, 블록의 글. 사유를 받지 못한 블록은 비어 있다(`empty`).
# 첫 줄은 [요소 이름, 글]이고, 사유 줄은 점 목록의 항목마다 [글, 점, 항목 왼쪽 안쪽 여백]이다.
BLOCK = """() => { const page = document.querySelector('#report .issue-page.on'), box = page.querySelector(':scope > .move-box');
  const order = [...page.children].map((n) => n.matches('.gauge') ? 'card' : n.matches('.move-box') ? 'move' : n.tagName).filter((n) => n !== 'SPAN');
  if (!box || !box.firstChild) return { order, shown: !!box?.offsetParent, empty: true };
  return { order, shown: !!box.offsetParent, top: [...box.querySelector('.move-top').childNodes].map((n) => n.matches?.('button.help') ? '?' : [n.tagName, n.textContent]),
    values: [...box.querySelectorAll('.move-values > span')].map((n) => [n.textContent, n.querySelector('b').className, getComputedStyle(n.querySelector('b')).color]),
    lines: [...box.querySelectorAll(':scope > ul.move-lines > li')].map((li) => [li.textContent, getComputedStyle(li, '::before').content, getComputedStyle(li).paddingLeft]),
    outline: getComputedStyle(box).boxShadow }; }"""
# 종목 상세의 절 제목 차례와 기업 설명 절의 글.
SECTIONS = """() => ({ heads: [...document.querySelectorAll('#report > h2')].map((h) => [h.textContent, h.className]),
  about: document.querySelector('#report > h2 + div.about')?.textContent ?? null, inside: !!document.querySelector('#report .issue-page h4') })"""
# 첫 상자 h4 말머리였던 `mark`의 글자 크기·굵기·칠과, 블록 첫 줄 `mark`의 같은 값.
MARK = """() => { const take = (n) => { const c = getComputedStyle(n); return [c.fontSize, c.fontWeight, c.backgroundImage, c.color]; };
  const probe = document.querySelector('#report .issue-page.on').appendChild(document.createElement('h4')).appendChild(document.createElement('mark'));
  const want = take(probe); probe.parentNode.remove(); return [want, take(document.querySelector('.move-box .move-top mark'))]; }"""
# 지도의 보이는 칸마다 [티커, 테두리 표식, 테두리 방향, 테두리 칠, 테두리 안쪽 여백, 그림자]. 테두리는 칸의 `::after`가 그린다.
TILES = """() => [...document.querySelectorAll('.indexmap .board > button')].filter((t) => t.offsetParent).map((t) => {
  const ring = getComputedStyle(t, '::after');
  return [t.stock.symbol, t.classList.contains('move'), t.classList.contains('up') ? 'up' : t.classList.contains('down') ? 'down' : null,
          ring.content === 'none' ? null : ring.backgroundImage, ring.content === 'none' ? null : ring.top, getComputedStyle(t).boxShadow]; })"""
# 실제 회차(2026-11-25 06:00)에 AMD가 받은 사유 줄. 종목 상세 블록 스크린숏에 쓴다.
AMD_LINES = ["AMD 주가가 6.8% 내려 지수보다 5.39%포인트 더 내렸다.",
             "AMD는 23일(현지 시각) 재매도용 주식 3억 3,693만 주를 증권거래위원회에 등록했고, 이 가운데 3억 2,000만 주는 오픈AI와 메타의 워런트 주식이다.",
             "AMD 주가는 24일 장중 이 등록 소식이 전해진 뒤 9.08% 내려 412.29달러가 됐다.",
             "같은 24일에 엔비디아가 전날 31% 오른 뒤 5%가량 내려 상승분을 되돌리면서 반도체주가 함께 내렸다.",
             "AMD·마이크론·브로드컴도 이날 7%가량 내렸다."]
NASDAQ_INK, BIOTECH_INK = "rgb(143, 188, 230)", "rgb(174, 156, 230)"
# 지도 칸의 급등락 테두리. 오름 분석은 장미색에서 살구색, 내림 분석은 하늘색에서 보라 기운 파랑이다.
RING = {"up": "linear-gradient(135deg, rgb(245, 154, 156), rgb(245, 192, 142))", "down": "linear-gradient(135deg, rgb(143, 208, 240), rgb(163, 160, 242))"}


def check(name: str, ok: bool, detail=""):
    print(("PASS" if ok else "FAIL"), name, detail)
    if not ok:
        FAILS.append(name)


def regular(server, prices: dict):
    """11/19 종가 뒤 11/20 정규장 값 하나만 있는 실시간 값. `prices`는 지수마다 {종목: 체결가}다."""
    server.live = {"premarket": {index: {"2026-11-20": {"time": "2026-11-20T10:30:00-05:00", "ratio": 1.0, "stocks": stocks, "session": "2026-11-19",
                                                         "phase": "regular", "point": "2026-11-20"}} for index, stocks in prices.items()},
                   "afterhours": {}, "progress": {}, "index": {}}


def refetch(page):
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page, 800)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True)
    parser.add_argument("--code", default=str(capture.REPO))
    parser.add_argument("--shots", required=True)
    parser.add_argument("--scale", type=float, default=1)
    args = parser.parse_args()
    shots = Path(args.shots)
    shots.mkdir(parents=True, exist_ok=True)
    server = capture.Server(Path(args.code), Path(args.data))
    with sync_playwright() as p:
        browser = capture.launch(p)
        made = browser.new_context
        browser.new_context = lambda **options: made(**{**options, "device_scale_factor": args.scale})
        run = capture.Run(browser, server)

        # 실시간 값이 없으면 마지막 종가(145.98, 구간 첫 체결가 140.00 대비 +4.27%)로 잰다.
        regular(server, {})
        page = run.open(f"?r={NASDAQ}&stock=NVDA")
        block = page.evaluate(BLOCK)
        check("블록은 첫 상자 안 주가 카드 아래에 있고 첫 상자에는 둘만 있다", block and block["order"] == ["card", "move"], str(block and block["order"]))
        check("실시간 값이 없고 마지막 종가가 사유 등락의 절반 위면 블록이 보인다", block and block["shown"], str(block))
        check("첫 줄은 말머리 급등락 분석, 회차 시각, 물음표 단추다", block and block["top"] == [["MARK", "급등락 분석"], ["SPAN", "5시간 전"], "?"], str(block and block["top"]))
        marks = page.evaluate(MARK)
        check("급등락 분석 말머리는 h4 말머리와 글자 크기·굵기·칠이 같다", marks[0] == marks[1] and marks[0][0] == "13px", str(marks))
        check("둘째 줄은 등락과 지수 대비 초과 등락을 오름 색으로 쓴다",
              block and block["values"] == [["등락 +6.00%", "up", "rgb(255, 92, 92)"], ["지수 대비 +4.10%", "up", "rgb(255, 92, 92)"]], str(block and block["values"]))
        check("그 아래에 사유 줄을 문장마다 점을 둔 목록으로 쓴다",
              block and block["lines"] == [[line, '"•"', "14px"] for line in fixtures.MOVE_LINES["NVDA"]], str(block and block["lines"]))
        sections = page.evaluate(SECTIONS)
        check("절은 주요 뉴스, 공시 상세, 기업 설명 차례이고 같은 절 제목 모양이다",
              [h[0] for h in sections["heads"]][1:] == ["주요 뉴스", "공시 상세", "기업 설명"] and len({h[1] for h in sections["heads"][1:]}) == 1, str(sections["heads"]))
        check("기업 설명은 절 블록 안에 있고 첫 상자에는 말머리가 없다", bool(sections["about"]) and not sections["inside"], str(sections))
        # 주요 뉴스부터 공시 상세 절 머리까지 한 장에 담도록 화면을 잠시 늘린다.
        page.set_viewport_size({"width": 390, "height": 1300})
        capture.top(page, page.locator("#report > h2", has_text="주요 뉴스"), 90)
        page.screenshot(path=str(shots / "stock-sections.png"))
        page.set_viewport_size({"width": 390, "height": 1000})
        check("외곽선은 나스닥 지수색이다", block and NASDAQ_INK in block["outline"], str(block and block["outline"]))
        capture.top(page, page.locator("#report .gauge").first, 120)
        page.screenshot(path=str(shots / "move-shown.png"))
        page.locator("#report .move-box button.help").click()
        capture.settle(page, 400)
        helped = page.evaluate("() => [document.querySelector('.help-card h3').firstChild.textContent, [...document.querySelectorAll('.help-card li b')].map((b) => b.textContent)]")
        check("물음표 단추는 급등락 기준과 블록이 사라지는 때를 설명한다", helped == ["급등락 분석", ["급등락 기준", "등락", "블록이 사라지는 때"]], str(helped))
        page.screenshot(path=str(shots / "move-help.png"))
        page.locator(".help-card").click(position={"x": 5, "y": 5})

        # 실시간 체결가를 절반 아래(143.20, +2.29%)로 주면 가리고, 절반 위(146.00, +4.29%)로 다시 주면 보인다.
        regular(server, {"nasdaq": {"NVDA": 143.2}})
        refetch(page)
        block = page.evaluate(BLOCK)
        check("실시간 체결가가 사유 등락의 절반 아래면 블록이 없다", block and not block["shown"], str(block and block["shown"]))
        capture.top(page, page.locator("#report .gauge").first, 120)
        page.screenshot(path=str(shots / "move-hidden.png"))
        regular(server, {"nasdaq": {"NVDA": 146.0}})
        refetch(page)
        block = page.evaluate(BLOCK)
        check("실시간 체결가가 다시 절반 위면 블록이 보인다", block and block["shown"] and block["order"] == ["card", "move"], str(block))
        run.close()

        # 실시간 값이 처음부터 절반 아래면 블록이 없다.
        regular(server, {"nasdaq": {"NVDA": 143.2}})
        page = run.open(f"?r={NASDAQ}&stock=NVDA")
        block = page.evaluate(BLOCK)
        check("처음 받은 실시간 체결가가 절반 아래면 블록이 없다", block and not block["shown"], str(block and block["shown"]))
        run.close()

        # 기준이 peak인 사유는 되돌림으로 가리지 않는다. META 사유는 600.00 대비 내린 사유이고 실시간 체결가 630.00은 +5% 되돌린 값이다.
        regular(server, {"nasdaq": {"META": 630.0}})
        page = run.open(f"?r={NASDAQ}&stock=META")
        block = page.evaluate(BLOCK)
        check("기준이 peak인 사유는 반대로 움직여도 블록이 보이고 내림 색을 쓴다",
              block and block["shown"] and [v[1] for v in block["values"]] == ["down", "down"] and block["values"][0][2] == "rgb(91, 155, 255)", str(block))
        run.close()

        # 바이오 종목의 사유는 바이오 지수색이다.
        regular(server, {})
        page = run.open(f"?r=20261119-biotech&stock=AMGN")
        block = page.evaluate(BLOCK)
        check("바이오 종목의 블록 외곽선은 바이오 지수색이다", block and block["shown"] and BIOTECH_INK in block["outline"], str(block and block["outline"]))
        run.close()

        # 사유가 없는 종목
        page = run.open(f"?r={NASDAQ}&stock=AMD")
        block = page.evaluate(BLOCK)
        check("사유가 없는 종목에는 블록이 없다", not block["shown"] and block.get("empty"), str(block))
        run.close()

        # 회차 시작 뒤 24시간이 지난 사유. 회차가 멈춰 최신 회차가 11/18 18:00(29시간 45분 전)에 머문 경우다. 23시간 45분 전 회차의 사유는 보인다.
        server.moves = {"NVDA": fixtures.move("2026-11-18-18", "NVDA", 6.0, 4.1, 140.0, "up", "close", "nasdaq")}
        page = run.open(f"?r={NASDAQ}&stock=NVDA")
        block = page.evaluate(BLOCK)
        check("회차 시작 뒤 24시간이 지난 사유의 종목에는 블록이 없다", block and not block["shown"], str(block and block["shown"]))
        run.close()
        server.moves = {"NVDA": fixtures.move("2026-11-19-00", "NVDA", 6.0, 4.1, 140.0, "up", "close", "nasdaq") | {"time": "2026-11-19T00:00:00+09:00"}}
        page = run.open(f"?r={NASDAQ}&stock=NVDA")
        block = page.evaluate(BLOCK)
        check("회차 시작 뒤 24시간이 지나지 않은 사유는 보인다", block and block["shown"] and block["top"][1][1] == "23시간 전", str(block and block["top"]))
        run.close()
        server.moves = fixtures.moves()

        # 종목별 뉴스 탭에는 사유가 없다.
        page = run.open(f"?r={NASDAQ}")
        capture.turn(page, "이슈")
        page.locator("h2[data-title^=상세] .tabline > button", has_text="종목별 뉴스").click()
        capture.settle(page, 800)
        check("종목별 뉴스 탭에는 급등락 분석 블록이 없다", page.locator(".move-box").count() == 0, str(page.locator(".move-box").count()))
        run.close()

        # 실제 사유 줄의 블록 모양. AMD가 구간 첫 체결가 524.88에서 6.8% 내린 사유다.
        server.moves = {"AMD": fixtures.move(fixtures.NEWS_ROUND, "MSFT", -6.8, -5.39, 524.88, "down", "close", "nasdaq")
                        | {"id": f"{fixtures.NEWS_ROUND}-AMD-m", "tickers": ["AMD"], "lines": AMD_LINES}}
        server.moves["AMD"]["values"] = {"AMD": server.moves["AMD"]["values"]["MSFT"]}
        page = run.open(f"?r={NASDAQ}&stock=AMD")
        block = page.evaluate(BLOCK)
        check("다섯 줄 사유는 점 다섯 개의 목록이다", block and block["shown"] and [line[1] for line in block["lines"]] == ['"•"'] * 5, str(block and block["lines"]))
        wrapped = page.evaluate("""() => { const li = document.querySelectorAll('.move-box .move-lines li')[1], range = document.createRange();
          range.selectNodeContents(li); const rects = [...range.getClientRects()]; return [rects.length > 1, Math.round(rects[0].left), Math.round(rects.at(-1).left)]; }""")
        check("꺾인 사유 줄의 둘째 줄은 점 뒤 글자에 맞춰 들여 쓴다", wrapped[0] and wrapped[1] == wrapped[2], str(wrapped))
        capture.top(page, page.locator("#report .move-box"), 120)
        page.locator("#report .move-box").screenshot(path=str(shots / "stock.png"))
        run.close()

        # 한 눈에 보기 지도. NVDA(close, 지도 애프터장 체결가 기준 절반 위)와 META(peak)는 테두리가 있고, MSFT(close, 절반 아래)와 사유 없는 종목은 없다. AMGN은 바이오 사유다.
        server.moves = fixtures.moves() | {"MSFT": fixtures.move(fixtures.NEWS_ROUND, "MSFT", 6.0, 4.2, 485.0, "up", "close", "nasdaq")}
        regular(server, {})
        server.news_asked.clear()
        page = run.open()
        capture.turn(page, "시장")
        tiles = page.evaluate(TILES)
        marked = sorted(t[0] for t in tiles if t[1])
        check("나스닥 지도는 블록이 보이는 종목의 칸만 테두리를 두른다", marked == ["META", "NVDA"], str(marked))
        rings = {t[0]: t[2:] for t in tiles if t[1]}
        check("오름 사유(NVDA)는 빨강 계열, 내림 사유(META)는 파랑 계열 그라데이션 테두리다",
              rings == {"NVDA": ["up", RING["up"], "0px", "none"], "META": ["down", RING["down"], "0px", "none"]}, str(rings))
        check("테두리가 없는 칸은 방향 표식, 테두리, 그림자가 없다", all(t[2:] == [None, None, None, "none"] for t in tiles if not t[1]), str({tuple(t[2:]) for t in tiles if not t[1]}))
        capture.top(page, page.locator("main h2", has_text="한 눈에 보기"))
        page.locator(".indexmap").filter(visible=True).first.screenshot(path=str(shots / "map.png"))
        page.locator("main h2", has_text="한 눈에 보기").filter(visible=True).first.locator("button.help").click()
        capture.settle(page, 400)
        helped = page.evaluate("() => [...document.querySelectorAll('.help-card li b')].map((b) => b.textContent)")
        check("한 눈에 보기 물음표 설명에 칸 테두리 항목이 있다", "칸 테두리" in helped, str(helped))
        page.locator(".help-card").click(position={"x": 5, "y": 5})
        capture.settle(page, 400)
        page.locator(".indexmap .board > button.move").filter(visible=True).first.click()
        capture.settle(page, 400)
        picked = page.evaluate("() => { const t = document.querySelector('.indexmap .board > button.on'), ring = getComputedStyle(t, '::after'); return [t.classList.contains('move'), getComputedStyle(t).boxShadow, ring.top, ring.paddingTop]; }")
        check("테두리 칸을 누르면 흰 3px 선택 표시 안쪽에 급등락 테두리 2px가 이어진다",
              picked == [True, "rgba(255, 255, 255, 0.85) 0px 0px 0px 3px inset", "3px", "2px"], str(picked))
        page.mouse.click(5, 5)
        plain = page.evaluate("() => { const t = [...document.querySelectorAll('.indexmap .board > button')].find((t) => t.offsetParent && !t.classList.contains('move')); t.click(); return getComputedStyle(t).boxShadow; }")
        check("테두리 없는 칸의 선택 표시는 흰 3px다", plain == "rgba(255, 255, 255, 0.85) 0px 0px 0px 3px inset", plain)
        page.mouse.click(5, 5)

        # 실시간 NVDA 체결가를 절반 아래(143.20)로 주면 테두리가 사라지고, 절반 위(146.00)로 다시 주면 돌아온다.
        regular(server, {"nasdaq": {"NVDA": 143.2}})
        refetch(page)
        marked = sorted(t[0] for t in page.evaluate(TILES) if t[1])
        check("실시간 체결가가 절반 아래면 그 칸의 테두리가 사라진다", marked == ["META"], str(marked))
        regular(server, {"nasdaq": {"NVDA": 146.0}})
        refetch(page)
        marked = sorted(t[0] for t in page.evaluate(TILES) if t[1])
        check("실시간 체결가가 다시 절반 위면 테두리가 돌아온다", marked == ["META", "NVDA"], str(marked))
        asked = [path for path in server.news_asked if path.startswith("/moves")]
        check("지도를 열고 실시간 값을 두 번 받는 동안 /moves 요청은 지수 단위 한 번이다", asked == ["/moves?index=nasdaq"], str(asked))
        run.close()

        # 바이오 지도
        regular(server, {})
        server.news_asked.clear()
        page = run.open(f"?r={LATEST_BIOTECH}")
        capture.turn(page, "시장")
        tiles = page.evaluate(TILES)
        check("바이오 지도는 AMGN 칸만 오름 테두리를 두른다", [t for t in tiles if t[1]] == [["AMGN", True, "up", RING["up"], "0px", "none"]], str([t for t in tiles if t[1]]))
        asked = [path for path in server.news_asked if path.startswith("/moves")]
        check("바이오 지도의 /moves 요청은 한 번이다", asked == ["/moves?index=biotech"], str(asked))
        run.close()

        # 회차 시작 뒤 24시간이 지난 사유는 지도에도 테두리가 없다.
        server.moves = {"NVDA": fixtures.move("2026-11-18-18", "NVDA", 6.0, 4.1, 140.0, "up", "close", "nasdaq")}
        page = run.open()
        capture.turn(page, "시장")
        marked = [t[0] for t in page.evaluate(TILES) if t[1]]
        check("회차 시작 뒤 24시간이 지난 사유의 칸에는 테두리가 없다", marked == [], str(marked))
        run.close()
        server.moves = fixtures.moves()

        check("페이지 오류와 바깥 요청이 없다", not server.errors and not server.escaped, f"{server.errors[:3]} {server.escaped[:3]}")

        # Worker 무응답. 요청을 abort하므로 브라우저가 적는 요청 실패 로그는 오류로 세지 않는다.
        server.news_down = True
        page = run.open(f"?r={NASDAQ}&stock=NVDA")
        block = page.evaluate(BLOCK)
        check("Worker가 답하지 않으면 블록을 그리지 않는다", not block["shown"] and block.get("empty"), str(block))
        run.close()
        page = run.open()
        capture.turn(page, "시장")
        marked = [t[0] for t in page.evaluate(TILES) if t[1]]
        check("Worker가 답하지 않으면 지도에 테두리를 두르지 않는다", marked == [] and len(page.evaluate(TILES)) == 20, str(marked))
        run.close()
        browser.close()
    print(f"{len(FAILS)} FAIL" if FAILS else "ALL PASS", f"· 스크린숏 {shots}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
