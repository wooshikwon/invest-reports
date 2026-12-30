"""미니 앱의 홈 페이지(U1·U3·U4 화면)를 시험한다. 화면 응답은 `capture.py`의 가짜 서버를 그대로 쓰고, 홈 값은 `fixtures.home()`이 지어낸 값이다.

    python3 tests/golden/home.py --ref /path/to/built --shots ~/data/invest-reports/golden/home

- 본인 화면에는 홈·투자·지수·이슈·시장이 이 순서로 있고 홈이 먼저 열린다. 본인이 아닌 화면에는 지수·이슈·시장만 있고, 홈 조각을 받지 않으며, 기기와 화면에 홈 값이 남지 않는다.
- 총자산은 은행 잔고, 증권 평가액, 대기자금, 증권 현금의 합이고, 카드 사용액 빼기는 카드 미결제액만큼 총자산을 줄이고 출금 전 카드 사용액 줄을 흐리게 하며 다시 열어도 남는다. 계좌 요약을 받지 못하면 합계 대신 은행과 카드 줄만 쓴다.
- 홈에는 지수 단추와 화면 위에 붙는 시세가 없고, 다른 페이지에는 있다.
- 은행·카드 알림과 두 지수의 투자 알림은 옆으로 넘기는 한 묶음에 있고, 누르면 월별 내역 화면과 그 지수의 거래 내역 화면을 연다. 투자 알림의 ✕는 그 카드만 걷는다.
- 월별 상세 내역 단추는 보던 달의 월별 내역 화면을 열고, 뒤로 가면 보던 달의 홈으로 돌아온다. 월별 내역 화면은 달을 넘기며 지출 예정, 항목별 지출, 사용 내역을 보인다.
- 지수 밖 종목은 나스닥 화면의 상세 보유 종목에만 있고, 지수 합계에 들어가지 않는다.
- 홈 서버가 500·503·504를 답하면 이유와 다시 시도 단추를 쓰고, 답을 되찾으면 홈을 그린다. 그린 뒤에 끊기면 그린 값 위에 그 사실과 값의 시각을 쓴다.
- 달력은 달을 넘기고, 누른 날짜의 일정을 시각 순서로 쓴다. 거래가 없는 달은 빈 안내를 쓴다.
- 정기 항목 제안은 새로 추가와 변경을 가르고, 변경은 이전 값과 새 값을 함께 쓴다. 자료가 실제 규모여도 제안과 분류할 거래는 앞의 몇 개만 보인다.
- 정기 항목의 승인과 거절, 분류 고르기는 `/act`에 정한 본문을 보내고 바뀐 홈 값으로 다시 그린다. `/act`의 답을 받지 못하면 홈 값을 다시 받는다. 두 주소 모두 추가 헤더를 붙이지 않는다.
- 폭 360px와 390px에서 가로로 넘치는 요소, 접힌 단추 글씨, 잘린 금액이 없다.
"""
import argparse
import datetime as dt
import re
import shutil
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

import capture
import fixtures

PAGES = ["홈", "투자", "지수", "이슈", "시장"]
# 폭을 넘친 요소, 두 줄로 접힌 단추·금액·절 제목·배지, 상자보다 넓은 글씨. 옆으로 넘기는 달력은 보고 있는 달만 본다.
LAYOUT = """() => { const wide = innerWidth, bad = [], page = document.querySelector(".page.home, .ledger");
  if (document.documentElement.scrollWidth > wide) bad.push("문서 폭 " + document.documentElement.scrollWidth);
  for (const node of [...page.querySelectorAll("*"), ...document.querySelectorAll("nav.jump *")]) {
    const box = node.getBoundingClientRect(); if (!box.width || node.closest("svg")) continue;
    const slide = node.closest(".slide"); if (slide && Math.abs(slide.getBoundingClientRect().left - slide.parentNode.getBoundingClientRect().left) > 2) continue;
    if (node.matches(".track, .slide")) continue;
    if (box.left < -0.5 || box.right > wide + 0.5) bad.push(node.className + " 밖으로 " + Math.round(box.right));
    if (node.matches("button:not(.kind), .asset-item > :last-child *, h2, h4, .grid small, .badge, .day, .home-sum b") && !node.children.length && node.textContent.trim()) {
      const range = document.createRange(); range.selectNodeContents(node);
      const lines = new Set([...range.getClientRects()].map((r) => Math.round(r.top)));
      if (lines.size > 1) bad.push("접힘 " + node.textContent);
      if (range.getBoundingClientRect().width > box.width + 1.5) bad.push("잘림 " + node.textContent);
    } }
  const cells = [...page.querySelectorAll(".grid small")].filter((n) => n.textContent && n.getBoundingClientRect().left >= 0 && n.getBoundingClientRect().right <= wide);
  for (const cell of cells) { const range = document.createRange(); range.selectNodeContents(cell); if (range.getBoundingClientRect().width > cell.parentNode.getBoundingClientRect().width) bad.push("칸을 넘은 금액 " + cell.textContent); }
  return [...new Set(bad)]; }"""


def tight(server):
    """미납·잔고 부족 알림, 아홉 자리 금액, 긴 이름을 넣은 홈 값."""
    value = server.home
    value["notices"] = [{"kind": "unpaid", "text": "카드 하나 대금 498,200원이 결제일에 다 빠져나가지 않았어요. 남은 금액은 120,000원이에요.", "date": "2026-11-16", "amount": 120000},
                        {"kind": "short", "text": "11월 25일 카드 하나 대금보다 생활비 통장 잔고가 적어요.", "date": "2026-11-25", "amount": 123456789},
                        {"kind": "stale", "text": "카드 하나의 값이 사흘 넘게 들어오지 않았어요."}]
    value["accounts"][0]["balance"], value["cards"][0]["unpaid"], value["upcoming"][0]["amount"] = 1234567890, 123456789, 123456789
    value["entries"] += [{"id": "x1", "date": "2026-11-11", "time": "11:11", "kind": "spend", "source": "c1", "name": "이름이 아주 길어서 한 줄에 다 들어가지 않는 가맹점", "category": "확인 필요", "item": "이름이 아주 길어서 한 줄에 다 들어가지 않는 산 물건 이름 외 12개", "amount": 123456789},
                         {"id": "x2", "date": "2026-11-11", "time": "11:12", "kind": "income", "source": "a1", "name": "큰 입금", "category": "기타 수입", "item": "", "amount": 987654321}]
    value["events"].append({"date": fixtures.TODAY, "time": "20:15", "title": "제목이 아주 길어서 한 줄에 다 들어가지 않는 일정", "place": "이름이 긴 모임 장소"})
    value["plans"][0] |= {"title": "제목이 아주 길어서 한 줄에 다 들어가지 않는 일정 제안의 이름", "place": "이름이 아주 길어서 한 줄에 다 들어가지 않는 모임 장소"}
    fixtures.home_sums(value)


def won(text: str) -> int:
    return int("".join(ch for ch in text if ch.isdigit()))


class Bench:
    def __init__(self, browser, code, data, shots):
        self.browser, self.code, self.data, self.shots, self.failed = browser, code, data, shots, 0

    def check(self, name: str, ok, seen="") -> None:
        self.failed += not ok
        print(f"{'통과' if ok else '실패'} {name}{'' if ok else f'  본 값: {seen}'}")

    def open(self, uid=1, width=390, setup=None, flag=True, broken=False, clock=None):
        """가짜 서버를 새로 두고 앱을 연다. `flag`가 거짓이면 투자 페이지를 연 적이 없는 기기이고, `broken`이면 계좌 요약이 500을 답한다."""
        server = capture.Server(self.code, self.data)
        if setup:
            setup(server)
        context = self.browser.new_context(viewport={"width": width, "height": 800}, device_scale_factor=2, reduced_motion="reduce", locale="ko-KR", timezone_id="Asia/Seoul")
        context.clock.install(time=clock) if clock else context.clock.set_fixed_time(fixtures.NOW)
        context.add_init_script(capture.mock(uid))
        if uid == 1 and flag:
            context.add_init_script("try { localStorage.setItem('asset', '1'); } catch {}")
        context.route("**/*", server.handler({}, fixtures.account()))
        if broken:
            context.route(f"{capture.ASSET_URL}/**", lambda route: route.fulfill(status=500, body="", headers=capture.JSON_HEAD))
        page = context.new_page()
        page.requests = []
        page.on("request", lambda request: page.requests.append(request))
        page.on("pageerror", lambda error: self.check("화면 오류 없음", False, str(error)[:300]))
        page.goto(capture.APP, wait_until="networkidle")
        if not clock:
            capture.settle(page)
        return server, context, page

    def shot(self, page, name: str, whole: bool = False) -> None:
        """`whole`이면 문서 높이만큼 창을 늘려 홈 전체를 찍는다."""
        if not self.shots:
            return
        size = page.viewport_size
        if whole:
            page.set_viewport_size({"width": size["width"], "height": page.evaluate("document.documentElement.scrollHeight")})
            capture.settle(page, 800)
        page.screenshot(path=str(self.shots / f"{name}.png"), animations="disabled", caret="hide")
        page.set_viewport_size(size)


def names(page):
    return [text.strip() for text in page.locator("nav.jump button").all_inner_texts()]


def stored(page) -> str:
    return page.evaluate("JSON.stringify([{ ...localStorage }, { ...sessionStorage }])")


def rows(page, scope: str) -> dict:
    """`scope` 안 금액 줄의 이름 → 오른쪽 값."""
    return dict(page.evaluate("(scope) => [...document.querySelectorAll(scope + ' .asset-item')].map((n) => [n.children[0].firstElementChild?.textContent ?? n.children[0].textContent, n.querySelector(':scope > :last-child strong')?.textContent ?? n.lastElementChild.textContent])", scope))


def pages(t: Bench) -> None:
    server, context, page = t.open()
    t.check("본인 화면의 탭 순서", names(page) == PAGES, names(page))
    t.check("홈이 먼저 열린다", page.locator(".page.home").is_visible() and page.locator("nav.jump button.on").inner_text().strip() == "홈", page.locator("nav.jump button.on").all_inner_texts())
    capture.turn(page, "투자")
    t.check("투자 페이지의 큰 제목", "투자" in page.locator("header").first.inner_text() and "자산" not in names(page), page.locator("header").first.inner_text())
    memory = stored(page)
    t.check("기기에 홈 값이 남지 않는다", not any(word in memory for word in ("생활비 통장", "가맹점", "저녁 모임", "2345600")), memory[:200])
    context.close()

    server, context, page = t.open(flag=False)
    t.check("투자를 연 적 없는 본인 기기도 다섯 탭", names(page) == PAGES, names(page))
    context.close()

    for width in (360, 390):
        server, context, page = t.open(uid=2, width=width)
        t.check(f"본인이 아닌 화면 {width}px은 세 탭", names(page) == PAGES[2:], names(page))
        t.check("본인이 아닌 화면은 홈 조각을 받지 않는다", not any("home-view" in request.url or "asset-view" in request.url for request in page.requests))
        t.check("본인이 아닌 화면에 홈이 없다", page.locator(".page.home, .home-sum").count() == 0 and "총자산" not in page.content())
        t.check("본인이 아닌 기기에 거절 표시만 남는다", "생활비" not in stored(page) and page.evaluate("sessionStorage.getItem('home-denied')") == "1", stored(page)[:200])
        t.shot(page, f"nonowner-{width}")
        context.close()

    # 투자 표시가 있는 기기의 홈 요청이 403이면 홈을 빼고 받아 둔 값을 지운다.
    server, context, page = t.open()
    server.home_status = 403
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page)
    t.check("뒤늦은 403은 홈만 뺀다", names(page) == PAGES[1:] and "생활비 통장" not in page.content(), names(page))
    context.close()


def assets(t: Bench) -> None:
    server, context, page = t.open()
    total, parts = won(page.locator(".home-sum b").inner_text()), rows(page, ".home-sum + .rows")
    t.check("총자산은 은행 잔고·증권 평가액·대기자금·증권 현금의 합", total == sum(won(value) for name, value in parts.items() if name != "출금 전 카드 사용액") and won(parts["은행 잔고"]) == 14845600
            and won(parts["대기자금"]) == round(40 * 100.5 * 1330.5) and won(parts["출금 전 카드 사용액"]) == 457600, (total, parts))
    page.locator(".home-head .check").click()
    capture.settle(page)
    lower = won(page.locator(".home-sum b").inner_text())
    t.check("카드 사용액 빼기는 미결제액만큼 줄인다", total - lower == 457600 and rows(page, ".home-sum + .rows") == parts, (total, lower))
    t.check("뺀 카드 사용액 줄만 흐리다", page.locator(".home-sum + .rows .asset-item.off").all_inner_texts()[0].startswith("출금 전 카드 사용액") and page.locator(".home .asset-item.off").count() == 1)
    t.shot(page, "minus-390")
    page.reload(wait_until="networkidle")
    capture.settle(page)
    t.check("카드 사용액 빼기는 다시 열어도 남는다", won(page.locator(".home-sum b").inner_text()) == lower and "on" in page.locator(".home-head .check").get_attribute("class"))
    context.close()

    server, context, page = t.open(broken=True)
    t.check("계좌 요약이 없으면 은행 잔고만", page.locator(".home-sum b").inner_text() == "합계 없음" and list(rows(page, ".home-sum + .rows")) == ["은행 잔고", "출금 전 카드 사용액"]
            and "증권 값을 받지 못해" in page.locator(".home-sum").inner_text(), page.locator(".home-sum").inner_text())
    t.shot(page, "no-stock-390")
    context.close()


def failures(t: Bench) -> None:
    for status in (500, 503, 504):
        server, context, page = t.open(setup=lambda server: setattr(server, "home_status", status))
        t.check(f"{status}이면 이유와 다시 시도 단추", names(page) == PAGES and page.locator(".home [data-retry]").is_visible()
                and ("늦어요" if status == 504 else "연결하지 못했어요") in page.locator(".home .status").inner_text(), page.locator(".page.home").inner_text())
        if status == 503:
            t.shot(page, "down-390")
        server.home_status = None
        page.locator(".home [data-retry]").click()
        capture.settle(page)
        t.check(f"{status} 뒤 다시 시도하면 홈을 그린다", page.locator(".home-sum b").count() == 1 and page.locator("[data-retry]").count() == 0)
        context.close()
    server, context, page = t.open(flag=False, setup=lambda server: setattr(server, "home_status", 503))
    t.check("투자를 연 적 없는 본인 기기도 503이면 홈을 보인다", names(page) == PAGES and page.locator(".home [data-retry]").count() == 1, names(page))
    context.close()
    server, context, page = t.open()
    server.home_status = 503
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page)
    text = page.locator(".home .notices").inner_text()
    t.check("그린 뒤 503이면 맨 위에 끊긴 사실과 값의 시각", "연결 끊김" in text and "11.19 23:45에 받은 값이에요" in text and page.locator(".home-sum b").count() == 1, text)
    t.shot(page, "cut-390")
    server.home_status = None
    page.locator(".home [data-retry]").click()
    capture.settle(page)
    t.check("다시 받으면 끊김 카드를 뺀다", page.locator(".home .notices").count() == 0)
    context.close()


def calendar(t: Bench) -> None:
    server, context, page = t.open()
    title, day = page.locator(".home .month h4"), page.locator(".home-day")
    cell = lambda date: page.locator(f'.home [data-day="{date}"]')
    t.check("이번 달과 오늘로 연다", title.inner_text() == "2026년 11월" and "11월 19일" in day.inner_text(), title.inner_text())
    times = page.evaluate("[...document.querySelectorAll('.home-day .rows')][1].innerText.match(/\\d\\d:\\d\\d|시각 미정/g)")
    t.check("일정은 시각 순서이고 시각 없는 일정이 맨 뒤", times == ["10:30", "19:00", "시각 미정"], times)
    t.check("날짜 칸의 표시와 짧은 금액", cell("2026-11-24").locator(".plan").count() == 1 and cell("2026-11-25").locator(".due").count() == 1
            and cell("2026-11-02").locator("small").all_inner_texts() == ["−1.1만", "+310만"], cell("2026-11-02").inner_text())
    cell("2026-11-25").click()
    t.check("누른 날의 지출 예정", "지출 예정" in day.inner_text() and "372,100원" in day.inner_text(), day.inner_text())
    height = page.locator(".home-months .track").evaluate("(node) => node.offsetHeight")
    seen = []
    for _ in range(3):
        page.locator(".home .month .prev").click()
        capture.settle(page, 900)
        seen.append(title.inner_text())
    t.check("앞 달로 세 번 넘긴다", seen == ["2026년 10월", "2026년 9월", "2026년 8월"] and page.locator(".home .month .prev").is_disabled(), seen)
    t.check("여섯 줄인 달은 높이가 늘어난다", page.locator(".home-months .track").evaluate("(node) => node.offsetHeight") > height)
    page.locator(".home h2 .today").click()
    capture.settle(page, 900)
    page.locator(".home .month .prev").click()
    capture.settle(page, 900)
    server.home["accounts"][0]["balance"] += 1000
    page.evaluate("document.querySelector('.home-months').dataset.mark = '1'; document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page, 900)
    t.check("새 값을 받아도 보던 달과 달력 묶음을 그대로 둔다", title.inner_text() == "2026년 10월" and page.locator(".home-months").get_attribute("data-mark") == "1"
            and won(rows(page, ".home-sum + .rows")["은행 잔고"]) == 14846600, title.inner_text())
    server.home["events"].append({"date": "2027-02-01", "time": "", "title": "먼 일정", "place": ""})
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page, 900)
    t.check("달의 범위가 늘어도 보던 달에 머문다", title.inner_text() == "2026년 10월" and page.locator(".home-months .slide").count() == 7, title.inner_text())
    page.locator(".home h2 .today").click()
    capture.settle(page, 900)
    t.check("오늘 보기", title.inner_text() == "2026년 11월" and "11월 19일" in day.inner_text() and not page.locator(".home h2 .today").is_visible(), title.inner_text())
    context.close()


def checks(t: Bench) -> None:
    """매일 하는 일은 체크리스트로 보이고, 누르면 그날의 체크를 보낸다."""
    server, context, page = t.open()
    day, task = page.locator(".home-day"), page.locator(".home-day .task", has_text="아침 운동")
    t.check("매일 하는 일은 일정이 아니라 체크리스트에 있다", "체크리스트 0/2" in day.inner_text() and page.locator(".home-day .rows").nth(0).locator(".task").count() == 2 and page.locator(".home-day .rows").nth(1).locator(".task").count() == 0, day.inner_text())
    task.click()
    capture.settle(page)
    t.check("누르면 했음으로 적는다", ("/act", {"action": "check", "date": fixtures.TODAY, "time": "07:30", "title": "아침 운동", "done": True}) in server.home_asked
            and task.get_attribute("aria-checked") == "true" and "체크리스트 1/2" in day.inner_text(), (server.home_asked[-2:], day.inner_text()))
    paint = "(node) => [getComputedStyle(node.querySelector('circle')).fill, getComputedStyle(node.querySelector('path')).opacity]"
    t.check("한 일은 채운 원에 체크를 긋는다", task.evaluate(paint)[0].startswith("rgb") and task.evaluate(paint)[1] == "1", task.evaluate(paint))
    t.shot(page, "checks-390", True)
    task.click()
    capture.settle(page)
    t.check("다시 누르면 지운다", task.get_attribute("aria-checked") == "false" and "체크리스트 0/2" in day.inner_text(), day.inner_text())
    server.home_status = 503
    task.click()
    capture.settle(page)
    t.check("적지 못했으면 누르기 전으로 돌린다", page.locator(".toast").count() == 1 and page.locator(".home-day .task.on").count() == 0)
    server.home_status = None
    page.locator('.home [data-day="2026-11-18"]').click()
    t.check("지난 날의 기록을 보인다", "안 했어요" in day.inner_text() and "체크리스트 0/2" in day.inner_text(), day.inner_text())
    page.locator('.home [data-day="2026-11-17"]').click()
    t.check("지난 날에 한 일", "체크리스트 2/2" in day.inner_text(), day.inner_text())
    page.locator('.home [data-day="2026-11-20"]').click()
    t.check("오지 않은 날에는 체크리스트가 없다", "체크리스트" not in day.inner_text(), day.inner_text())
    context.close()


def ledger(page) -> None:
    """홈의 월별 상세 내역 단추로 월별 내역 화면을 연다."""
    page.locator(".home .asset-trades").dispatch_event("click")
    capture.settle(page)


def monthly(t: Bench) -> None:
    server, context, page = t.open()
    title = page.locator(".ledger .month h4")
    t.check("홈에는 항목별 지출과 사용 내역, 은행과 카드 절이 없다", page.locator(".home-spend, .home-entries").count() == 0 and "은행과 카드" not in page.locator(".page.home").inner_text())
    page.locator(".home .month .prev").click()
    capture.settle(page, 900)
    page.locator('.home [data-day="2026-10-05"]').click()
    asked = len(server.home_asked)
    server.home_status = 503
    ledger(page)
    t.check("보던 달의 월별 내역 화면을 받아 둔 값으로 연다", title.inner_text() == "2026년 10월" and page.locator("#issue-bar").inner_text() == "월별 내역" and page.locator("nav.jump").count() == 0
            and "연결 끊김" in page.locator(".ledger .notices").inner_text() and len(server.home_asked) > asked, title.all_inner_texts())
    server.home_status = None
    page.locator(".ledger [data-retry]").click()
    capture.settle(page)
    t.check("지난 달에는 지출 예정 절이 없다", page.locator(".ledger h2").all_inner_texts() == ["항목별 지출", "사용 내역"] and page.locator(".ledger .notices").count() == 0, page.locator(".ledger h2").all_inner_texts())
    t.shot(page, "ledger-past-390", True)
    page.locator(".ledger .month .prev").click()
    t.check("거래가 없는 달은 빈 안내", title.inner_text() == "2026년 9월" and page.locator(".ledger .empty").all_inner_texts() == ["지출이 없어요", "거래가 없어요"], page.locator(".ledger .empty").all_inner_texts())
    page.locator(".ledger .month .prev").click()
    t.check("첫 거래가 있는 달에서 멈춘다", title.inner_text() == "2026년 8월" and page.locator(".ledger .month .prev").is_disabled(), title.inner_text())
    memory = stored(page)
    t.check("기기에 홈 값이 남지 않는다", not any(word in memory for word in ("생활비 통장", "가맹점", "저녁 모임", "2345600")), memory[:200])
    page.reload(wait_until="networkidle")
    capture.settle(page)
    t.check("새로 고쳐도 보던 달을 연다", title.inner_text() == "2026년 8월", title.all_inner_texts())
    for _ in range(3):
        page.locator(".ledger .month .next").click()
    dues = rows(page, ".home-dues")
    t.check("이번 달은 지출 예정을 함께 보인다", title.inner_text() == "2026년 11월" and dues == {"카드 하나 대금": "372,100원", "정기 상대 하나": "700,000원"} and "2건 · 1,072,100원" in page.locator(".home-dues").inner_text(), dues)
    context.close()

    server, context, page = t.open()
    page.locator(".home .month .prev").click()
    capture.settle(page, 900)
    page.locator('.home [data-day="2026-10-05"]').click()
    page.evaluate("scrollTo(0, 300)")
    ledger(page)
    page.locator("button.back").click()
    capture.settle(page, 1200)
    t.check("뒤로 가면 보던 달과 날짜, 화면 위치의 홈", page.locator(".page.home .month h4").inner_text() == "2026년 10월" and "10월 5일" in page.locator(".home-day").inner_text()
            and page.evaluate("scrollY") == 300 and names(page) == PAGES and page.evaluate("!document.documentElement.classList.contains('issue')"), (page.locator(".month h4").all_inner_texts(), page.evaluate("scrollY")))
    context.close()

    server, context, page = t.open(uid=2)
    page.goto(f"{capture.APP}?r={fixtures.BASE_KEY}&ledger=2026-11", wait_until="networkidle")
    capture.settle(page)
    t.check("본인이 아니면 월별 내역 화면에 값이 없다", "본인 계정에서만" in page.locator(".ledger").inner_text() and not any("home-view" in request.url for request in page.requests), page.locator("#report").inner_text()[:200])
    context.close()


def hiding(t: Bench) -> None:
    """투자 페이지에서 끈 알림은 홈에도 없다."""
    server, context, page = t.open()
    gate = page.locator(".page.home .asks .signal", has_text="나스닥 옵티마이저 게이트")
    before = gate.count()
    capture.turn(page, "투자")
    page.locator("#report > .page:not(.home) .asks .signal", has_text="옵티마이저 게이트").locator(".hide").click()
    capture.turn(page, "홈")
    t.check("투자 페이지에서 끈 알림은 홈에도 없다", before == 1 and gate.count() == 0, (before, gate.count()))
    context.close()

    server, context, page = t.open()
    page.locator(".home .month .next").click()
    capture.settle(page, 900)
    ledger(page)
    t.check("일정만 있는 달도 월별 내역 화면으로 연다", page.locator(".ledger .month h4").inner_text() == "2026년 12월" and "예정된 지출이 없어요" in page.locator(".home-dues").inner_text(), page.locator(".ledger .month h4").inner_text())
    context.close()


def header(t: Bench) -> None:
    """홈의 머리 상자에는 지수 단추와 시세가 없다."""
    server, context, page = t.open()
    held = lambda: page.evaluate("[document.querySelector('.index-pick').offsetWidth > 0, document.querySelector('#masthead').classList.contains('stuck'), Math.round(document.querySelector('#masthead').getBoundingClientRect().bottom) > 0]")
    top = page.evaluate("document.querySelector('#masthead').getBoundingClientRect().top")
    page.evaluate("scrollTo(0, 400)")
    page.wait_for_timeout(300)
    t.check("홈은 지수 단추가 없고 머리 상자가 붙지 않는다", held() == [False, False, False], held())
    t.shot(page, "home-scrolled-390")
    capture.turn(page, "투자")
    t.check("투자 페이지의 머리 상자 높이는 홈과 같다", page.evaluate("document.querySelector('#masthead').getBoundingClientRect().top") == top, top)
    page.evaluate("scrollTo(0, 400)")
    page.wait_for_timeout(300)
    t.check("투자 페이지는 지수 단추와 시세를 그대로 쓴다", held() == [True, True, True], held())
    context.close()


def alerts(t: Bench) -> None:
    """알림 묶음의 순서와 누른 카드가 여는 화면."""
    server, context, page = t.open(setup=tight)
    card = page.locator(".page.home .asks .signal")
    titles = card.locator("strong").all_inner_texts()
    t.check("은행·카드 알림과 두 지수의 투자 알림이 한 묶음", titles[:2] == ["카드 대금 미납", "잔고 부족"] and titles[-1] == "오래된 값" and "나스닥 옵티마이저 게이트" in titles and "바이오 조건부 게이트" in titles, titles)
    heights = {round(box["height"]) for box in (card.nth(i).bounding_box() for i in range(card.count()))}
    t.check("알림 묶음은 한 줄이고 카드 높이가 같다", len(heights) == 1 and page.locator(".page.home .asks").count() == 1, heights)
    t.shot(page, "alerts-390")
    page.locator(".page.home .asks .track").evaluate("(node) => { node.style.scrollSnapType = 'none'; node.scrollLeft = 700; }")
    server.home["accounts"][0]["balance"] += 1000
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page)
    t.check("새 값을 받아도 보던 카드에 머문다", page.locator(".page.home .asks .track").evaluate("(node) => node.scrollLeft") > 300)
    gate = card.filter(has_text="나스닥 옵티마이저 게이트")
    gate.locator(".hide").click()
    t.check("투자 알림의 ✕는 그 카드만 걷는다", card.count() == len(titles) - 1 and gate.count() == 0, card.count())
    mine = page.locator("#report > .page:not(.home) .asks .signal", has_text="옵티마이저 게이트")
    t.check("홈에서 끈 투자 알림은 투자 페이지에도 없다", mine.count() == 0, mine.count())
    card.filter(has_text="카드 대금 미납").click()
    capture.settle(page)
    text = page.locator(".ledger .notices").inner_text()
    t.check("미납 알림은 그 달의 월별 내역 화면을 연다", page.locator(".ledger .month h4").inner_text() == "2026년 11월" and "남은 금액은 120,000원이에요" in text, text)
    t.shot(page, "ledger-alerts-390", True)
    page.locator("button.back").click()
    capture.settle(page)
    page.locator(".page.home .asks .signal", has_text="바이오 조건부 게이트").click()
    page.wait_for_load_state("networkidle")
    capture.settle(page)
    t.check("투자 알림은 그 지수의 거래 내역 화면을 연다", page.locator("#issue-bar").inner_text() == "바이오 거래 내역" and page.locator(".trade.gate").count() == 1, page.locator("#issue-bar").inner_text())
    page.locator("button.back").click()
    page.wait_for_load_state("networkidle")
    capture.settle(page)
    t.check("거래 내역 화면에서 뒤로 가면 홈", page.locator(".page.home").is_visible() and page.locator("nav.jump button.on").inner_text().strip() == "홈")
    context.close()


def holdings(t: Bench) -> None:
    """투자 페이지의 상세 보유 종목."""
    server, context, page = t.open()
    capture.turn(page, "투자")
    shown = page.locator(".page:not(.off):not(.home)")
    text, share = shown.inner_text(), won(shown.locator(".asset-sum b:not(.veiled)").inner_text())
    t.check("나스닥 화면은 지수 밖 종목을 보인다", "지수 밖 종목" in text and "6주 · 배율 계산 제외" in text and "내 계좌" not in text and "대기자금" not in text, text[:600])
    t.check("지수 밖 종목은 지수 합계에 넣지 않는다", share == round((12.5 * 600 + 80 * 70 + 30 * 55) * 1330.5), share)
    t.shot(page, "invest-390", True)
    context.close()


def spending(t: Bench) -> None:
    server, context, page = t.open()
    ledger(page)
    month = server.home["months"]["2026-11"]
    kinds = {name: won(value) for name, value in rows(page, ".home-spend").items()}
    t.check("항목별 지출의 합은 그 달 지출", sum(kinds.values()) == month["spend"] and list(kinds.values()) == sorted(kinds.values(), reverse=True), kinds)
    page.locator(".kind", has_text="식비").click()
    shown = page.locator(".home-entries .asset-item").count()
    t.check("항목을 누르면 사용 내역을 거른다", shown == 5 and "식비 5건만" in page.locator(".home-entries").inner_text(), shown)
    page.locator(".kind", has_text="식비").click()
    page.locator(".home-entries .more").click()
    shown, held = page.locator(".home-entries .asset-item").count(), len([e for e in server.home["entries"] if e["date"].startswith("2026-11")])
    t.check("더 보기", shown == held and page.locator(".home-entries .more").count() == 0, (shown, held))
    bought = page.locator(".home-entries .asset-item", has_text="가맹점 라").inner_text()
    t.check("산 물건을 아는 거래는 물건 이름을 분류 앞에 쓴다", "14:05 · 무선 청소기 먼지 봉투 외 2개 · 쇼핑 · 카드 하나" in bought, bought)
    page.locator(".home-entries .asset-item", has_text="가맹점 다").click()
    capture.settle(page, 400)
    t.shot(page, "sort-390")
    page.locator(".home-sort .tabs button", has_text="쇼핑").click()
    capture.settle(page)
    path, body = next(asked for asked in server.home_asked if asked[0] == "/act")
    t.check("분류를 보내고 다시 그린다", body == {"action": "category", "name": "가맹점 다", "category": "쇼핑"} and page.locator(".home-sort").count() == 0
            and won(rows(page, ".home-spend")["쇼핑"]) == 158000 + 39000 and "확인 필요" not in rows(page, ".home-spend"), (body, rows(page, ".home-spend")))
    context.close()


def plans(t: Bench) -> None:
    """메시지에서 찾은 일정은 승인하면 달력의 일정이 되고, 거절하면 사라진다."""
    server, context, page = t.open()
    cards = page.locator("[data-plan]")
    t.check("일정 제안은 날짜, 시각, 장소, 앱을 보인다", [[line for line in text.split("\n") if line][:3] for text in cards.all_inner_texts()] == [["저녁 약속", "메신저", "11월 21일 (토) · 18:30 · 약속 장소"], ["신청서 제출", "문자", "11월 27일 (금) · 시각 미정"]], cards.all_inner_texts())
    t.shot(page, "plans-390", True)
    cards.filter(has_text="저녁 약속").get_by_role("button", name="승인").click()
    capture.settle(page)
    page.locator('.home [data-day="2026-11-21"]').click()
    t.check("승인한 일정은 달력에 있다", ("/act", {"action": "plan", "id": "m1", "decision": "approve"}) in server.home_asked and cards.count() == 1 and "저녁 약속" in page.locator(".home-day").inner_text(), server.home_asked)
    cards.get_by_role("button", name="거절").click()
    capture.settle(page)
    t.check("모두 결정하면 절도 없다", ("/act", {"action": "plan", "id": "m2", "decision": "reject"}) in server.home_asked and "일정 제안" not in page.locator(".page.home").inner_text()
            and page.locator("[data-proposal]").count() == 2, server.home_asked)
    context.close()


def proposals(t: Bench) -> None:
    server, context, page = t.open()
    for name, label, decision, key in (("구독 상대", "승인", "approve", "p1"), ("급여 입금처", "거절", "reject", "p2")):
        page.locator("[data-proposal]", has_text=name).get_by_role("button", name=label).click()
        capture.settle(page)
        t.check(f"제안 {label}", ("/act", {"action": "proposal", "id": key, "decision": decision}) in server.home_asked and page.locator("[data-proposal]", has_text=name).count() == 0, server.home_asked)
    t.check("제안이 없으면 절도 없다", "정기 항목 제안" not in page.locator(".page.home").inner_text())
    sent = [request for request in page.requests if request.url.startswith(capture.HOME_URL)]
    t.check("홈 요청은 추가 헤더 없는 POST", {request.method for request in sent} == {"POST"} and all(request.headers["content-type"].startswith("text/plain") for request in sent),
            {(request.method, request.headers.get("content-type")) for request in sent})
    context.close()

    server, context, page = t.open()
    fresh, edit = (page.locator("[data-proposal]", has_text=name).inner_text().replace("\n", " ") for name in ("구독 상대", "급여 입금처"))
    t.check("새로 추가하는 제안", "새로 추가" in fresh and "매월 7일" in fresh and "13,900원" in fresh and "→" not in fresh, fresh)
    t.check("고치는 제안은 이전 값과 새 값", "변경" in edit and "매월 5일 → 매월 1일" in edit and "2,950,000원 → 3,100,000원" in edit, edit)
    context.close()

    # 서버가 결정을 처리하고 답만 늦은 경우. 이어 받은 홈 값이 실제 상태를 보인다.
    server, context, page = t.open()
    answers = iter([504])
    def late(route):
        status = next(answers, None) if route.request.url.endswith("/act") else None
        if status:
            server.home = fixtures.home_act(server.home, route.request.post_data)
            return route.fulfill(status=status, body="", headers=capture.JSON_HEAD)
        return route.fallback()
    context.route(f"{capture.HOME_URL}/**", late)
    before = len(server.home_asked)
    page.locator("[data-proposal]", has_text="구독 상대").get_by_role("button", name="승인").click()
    capture.settle(page, 500)
    t.check("답을 못 받은 결정은 홈 값을 다시 받아 실제 상태를 그린다", {path for path, _ in server.home_asked[before:]} == {"/"} and page.locator("[data-proposal]").count() == 1
            and page.locator(".toast").count() == 1, server.home_asked[before:])
    context.close()


def stale(t: Bench) -> None:
    """서버가 결정할 제안이 없거나(404) 고칠 줄이 바뀌었다고(409) 답하면 그 사실을 알리고 홈 값을 다시 받는다."""
    for status in (404, 409):
        server, context, page = t.open()
        context.route(f"{capture.HOME_URL}/act", lambda route: route.fulfill(status=status, body="{}", headers=capture.JSON_HEAD))
        before = len(server.home_asked)
        page.locator("[data-proposal]", has_text="구독 상대").get_by_role("button", name="승인").click()
        capture.settle(page, 300)
        t.check(f"/act {status}은 바뀐 사실을 알리고 다시 받는다", "그사이 내용이 바뀌어" in page.locator(".toast").inner_text() and len(server.home_asked) > before
                and page.locator("[data-proposal]", has_text="구독 상대").get_by_role("button", name="승인").is_enabled(), server.home_asked[before:])
        context.close()


def busy(t: Bench) -> None:
    """실제 자료 규모(`fixtures.home_busy()`)에서 제안과 분류할 거래는 앞의 몇 개만 보이고, 이름마다 분류를 한 번에 정한다."""
    server, context, page = t.open(setup=lambda server: setattr(server, "home", fixtures.home_busy()))
    offers, names_ = page.locator("[data-proposal]"), page.locator(".unsorted .asset-item")
    size = len(server.home["events"]), len(server.home["proposals"]), len([e for e in server.home["entries"] if e["category"] == "확인 필요"])
    t.check("자료 규모", size == (41, 14, 80), size)
    t.check("제안 두 건과 분류할 이름 다섯 개만 먼저 보인다", offers.count() == 2 and names_.count() == 5 and "14건 ·" in page.locator(".proposals").inner_text()
            and "15곳의 거래 80건" in page.locator(".unsorted").inner_text(), (offers.count(), names_.count()))
    t.check("홈 길이는 화면 일곱 개 안", page.evaluate("document.documentElement.scrollHeight") < 800 * 7, page.evaluate("document.documentElement.scrollHeight"))
    t.shot(page, "busy-390", True)
    t.check("일정 제안도 두 건만 먼저 보인다", page.locator("[data-plan]").count() == 2 and "5건 ·" in page.locator(".plans").inner_text(), page.locator("[data-plan]").count())
    page.locator(".plans .more").click()
    t.check("일정 제안 더 보기", page.locator("[data-plan]").count() == 5 and offers.count() == 2, page.locator("[data-plan]").count())
    page.locator(".proposals .more").click()
    page.locator(".unsorted .more").click()
    t.check("더 보기", offers.count() == 12 and names_.count() == 15 and page.locator(".unsorted .more").count() == 0, (offers.count(), names_.count()))
    t.check("분류하지 못한 수입도 함께 보인다", "+" in page.locator(".unsorted .asset-item", has_text="미분류 상대 5").inner_text() and page.locator(".unsorted .up").count() == 1)
    methods = page.locator("[data-proposal]", has_text="결제 수단")
    t.check("결제 수단만 바뀌는 제안", methods.count() == 1 and "카드 둘 → 카드 하나" in methods.inner_text() and methods.inner_text().count("→") == 1, methods.all_inner_texts())
    name = names_.first.locator("strong").first.inner_text()
    held = len([e for e in server.home["entries"] if e["name"] == name])
    names_.first.click()
    text = page.locator(".home-sort").inner_text()
    t.check("분류 상자가 거래 수를 알린다", name in text and f"거래 {held}건에 모두" in text, text)
    page.locator(".home-sort .tabs button", has_text="식비").click()
    capture.settle(page)
    t.check("이름이 같은 거래를 한 번에 분류한다", ("/act", {"action": "category", "name": name, "category": "식비"}) in server.home_asked and names_.count() == 14
            and f"거래 {80 - held}건" in page.locator(".unsorted").inner_text() and {e["category"] for e in server.home["entries"] if e["name"] == name} == {"식비"}, names_.count())
    context.close()


def unread(t: Bench) -> None:
    """읽지 못한 알림은 사용 내역에만 있고, 분류할 거래에 나오지 않으며, 눌러도 분류를 고르지 않는다."""
    name = "읽지 못한 알림"
    server, context, page = t.open(setup=lambda server: server.home["entries"].extend(
        {"id": f"u{i}", "date": fixtures.TODAY, "time": f"20:0{i}", "kind": "spend", "source": source, "name": name, "category": "확인 필요", "item": "", "amount": amount} for i, source, amount in ((1, "", 0), (2, "c1", 4300))))
    t.check("분류할 거래에 읽지 못한 알림이 없다", name not in page.locator(".unsorted").inner_text())
    ledger(page)
    row = page.locator(".home-entries .asset-item", has_text=name)
    t.check("읽지 못한 알림은 금액을 모른다고 쓰고, 금액을 읽었으면 금액을 쓴다", row.count() == 2 and "−4,300원" in row.nth(0).inner_text() and "금액 모름" in row.nth(1).inner_text(), row.all_inner_texts())
    row.nth(1).click()
    t.check("읽지 못한 알림은 누를 수 없다", page.locator(".home .asset-item[role=button]", has_text=name).count() == 0 and page.locator(".home-sort").count() == 0)
    context.close()


def beat(t: Bench) -> None:
    """홈이 보이는 동안 1분마다 정시 3초 뒤에 홈 값을 받고, 다른 페이지로 넘기면 받지 않는다."""
    server, context, page = t.open(clock=fixtures.NOW + dt.timedelta(seconds=30))
    page.wait_for_timeout(500)
    # 시계를 멈추고 `run_for`로만 움직인다. 멈추지 않으면 시험에 걸린 실제 시간만큼 더 흐른다.
    page.clock.pause_at(fixtures.NOW + dt.timedelta(seconds=50))
    def advance(seconds):
        heard = []
        for _ in range(seconds):
            begun = len(server.home_asked)
            page.clock.run_for(1000)
            page.wait_for_timeout(15)
            heard += [page.evaluate("new Date().getSeconds()")] * (len(server.home_asked) - begun)
        return heard
    heard = advance(180)
    t.check("홈이 보이는 3분 동안 세 번, 정시 3초 뒤에 받는다", len(heard) == 3 and all(3 <= second <= 4 for second in heard), heard)
    page.locator("nav.jump button", has_text="지수").first.click()
    page.wait_for_timeout(300)
    heard = advance(180)
    t.check("다른 페이지에서는 받지 않는다", heard == [], heard)
    context.close()


def fit(t: Bench, width: int) -> None:
    for name, setup in (("owner", None), ("tight", tight), ("busy", lambda server: setattr(server, "home", fixtures.home_busy()))):
        server, context, page = t.open(width=width, setup=setup)
        for button in page.locator(".home .more").all()[::-1]:
            button.click()
        bad = page.evaluate(LAYOUT)
        polite = re.findall(r"[가-힣]+다(?=[.\n]|$)", page.evaluate("[...document.querySelector('.page.home').children].filter((node) => !node.matches('.asks')).map((node) => node.innerText).join('\\n')"))
        t.check(f"{name} {width}px의 문장은 모두 해요체", not polite, polite)
        t.check(f"{name} {width}px에 넘침·접힘·잘림이 없다", not bad, bad)
        page.reload(wait_until="networkidle")
        capture.settle(page)
        t.shot(page, f"{name}-{width}", True)
        ledger(page)
        bad = page.evaluate(LAYOUT)
        t.check(f"{name} {width}px 월별 내역 화면에 넘침·접힘·잘림이 없다", not bad, bad)
        t.shot(page, f"{name}-ledger-{width}", True)
        context.close()


def layout360(t: Bench) -> None:
    fit(t, 360)


def layout390(t: Bench) -> None:
    fit(t, 390)


TESTS = {test.__name__: test for test in (pages, header, assets, holdings, failures, alerts, hiding, calendar, checks, monthly, spending, plans, proposals, stale, busy, unread, beat, layout360, layout390)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--ref", required=True, help="앱 코드의 git 시점이나 폴더")
    parser.add_argument("--data", default="v0.8", help="리포트 자료 r/의 git 시점이나 폴더")
    parser.add_argument("--shots", type=Path, help="화면을 찍어 둘 폴더")
    parser.add_argument("--only", default="", help="쉼표로 가른 시험 이름")
    args = parser.parse_args()
    shots = args.shots and args.shots.expanduser()
    if shots:
        shots.mkdir(parents=True, exist_ok=True)
    temps = []
    try:
        code = capture.checkout(args.ref, temps)
        data = code if args.data == args.ref else capture.checkout(args.data, temps)
        with sync_playwright() as p:
            browser = capture.launch(p)
            bench = Bench(browser, code, data, shots)
            for name in [name for name in args.only.split(",") if name] or TESTS:
                print(f"[{name}]")
                TESTS[name](bench)
            browser.close()
    finally:
        for temp in temps:
            shutil.rmtree(temp, ignore_errors=True)
    print(f"실패 {bench.failed}건")
    return 1 if bench.failed else 0


if __name__ == "__main__":
    sys.exit(main())
