"""종목 상세 급등락 분석 블록의 동작 시험. 종목 상세를 `fixtures.moves`의 SAMPLE 사유와 직접 만든 실시간 값으로 연다.

    python3 tests/golden/moves.py --data ~/repos/invest-reports-news --code /tmp/moves-u6/app --shots /tmp/moves-u6/shots

`--data`는 2026-11-19 나스닥·바이오 리포트와 `r/market.json` 지도, `r/stocks/{NVDA,META,AMGN,AMD}.json`이 있는 리포트 자료이고, 종목 종가는 11/19가 마지막이다.
`--code`는 `app.html`과 `assets/`, `maps/`가 있는 폴더이고 없으면 저장소 맨 위다.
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
FAILS = []
# 첫 상자 안 노드 차례(보이는 주가 카드, 급등락 분석 블록, 기업 설명)와 블록이 보이는지, 블록의 글. 사유를 받지 못한 블록은 비어 있다(`empty`).
BLOCK = """() => { const page = document.querySelector('#report .issue-page.on'), box = page.querySelector(':scope > .move-box');
  const order = [...page.children].map((n) => n.matches('.gauge') ? 'card' : n.matches('.move-box') ? 'move' : n.matches('h4') ? n.textContent : null).filter(Boolean);
  if (!box || !box.firstChild) return { order, shown: !!box?.offsetParent, empty: true };
  return { order, shown: !!box.offsetParent, top: [...box.querySelector('.move-top').childNodes].map((n) => n.matches?.('button.help') ? '?' : n.textContent),
    values: [...box.querySelectorAll('.move-values > span')].map((n) => [n.textContent, n.querySelector('b').className, getComputedStyle(n.querySelector('b')).color]),
    lines: [...box.querySelectorAll(':scope > p')].map((p) => p.textContent), outline: getComputedStyle(box).boxShadow }; }"""
NASDAQ_INK, BIOTECH_INK = "rgb(143, 188, 230)", "rgb(174, 156, 230)"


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
    args = parser.parse_args()
    shots = Path(args.shots)
    shots.mkdir(parents=True, exist_ok=True)
    server = capture.Server(Path(args.code), Path(args.data))
    with sync_playwright() as p:
        browser = capture.launch(p)
        run = capture.Run(browser, server)

        # 실시간 값이 없으면 마지막 종가(145.98, 구간 첫 체결가 140.00 대비 +4.27%)로 잰다.
        regular(server, {})
        page = run.open(f"?r={NASDAQ}&stock=NVDA")
        block = page.evaluate(BLOCK)
        check("블록은 첫 상자 안 주가 카드 아래, 기업 설명 위에 있다", block and block["order"] == ["card", "move", "기업 설명"], str(block and block["order"]))
        check("실시간 값이 없고 마지막 종가가 사유 등락의 절반 위면 블록이 보인다", block and block["shown"], str(block))
        check("첫 줄은 급등락 분석, 회차 시각, 물음표 단추다", block and block["top"] == ["급등락 분석", "5시간 전", "?"], str(block and block["top"]))
        check("둘째 줄은 등락과 지수 대비 초과 등락을 오름 색으로 쓴다",
              block and block["values"] == [["등락 +6.00%", "up", "rgb(255, 92, 92)"], ["지수 대비 +4.10%", "up", "rgb(255, 92, 92)"]], str(block and block["values"]))
        check("그 아래에 사유 줄을 쓴다", block and block["lines"] == fixtures.MOVE_LINES["NVDA"], str(block and block["lines"]))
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
        check("실시간 체결가가 다시 절반 위면 블록이 보인다", block and block["shown"] and block["order"] == ["card", "move", "기업 설명"], str(block))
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
        check("회차 시작 뒤 24시간이 지나지 않은 사유는 보인다", block and block["shown"] and block["top"][1] == "23시간 전", str(block and block["top"]))
        run.close()
        server.moves = fixtures.moves()

        # 종목별 뉴스 탭에는 사유가 없다.
        page = run.open(f"?r={NASDAQ}")
        capture.turn(page, "이슈")
        page.locator("h2.tabbed .tabline > button", has_text="종목별 뉴스").click()
        capture.settle(page, 800)
        check("종목별 뉴스 탭에는 급등락 분석 블록이 없다", page.locator(".move-box").count() == 0, str(page.locator(".move-box").count()))
        run.close()

        check("페이지 오류와 바깥 요청이 없다", not server.errors and not server.escaped, f"{server.errors[:3]} {server.escaped[:3]}")

        # Worker 무응답. 요청을 abort하므로 브라우저가 적는 요청 실패 로그는 오류로 세지 않는다.
        server.news_down = True
        page = run.open(f"?r={NASDAQ}&stock=NVDA")
        block = page.evaluate(BLOCK)
        check("Worker가 답하지 않으면 블록을 그리지 않는다", not block["shown"] and block.get("empty"), str(block))
        run.close()
        browser.close()
    print(f"{len(FAILS)} FAIL" if FAILS else "ALL PASS", f"· 스크린숏 {shots}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
