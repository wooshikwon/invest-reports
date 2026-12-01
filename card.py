#!/usr/bin/env python3
"""card — `invest-reports` 미니 앱(`app.html`)의 주가 카드를 예측을 켠 1년 범위로 찍는다. `run-with-notify.sh`가 이 그림을 공개 채널로 보낸다.

사용법: python3 card.py --key 20261112-nasdaq --out ~/obsidian-vault/routine/invest/.../assets/card-nasdaq.png

`build.py`가 `r/{key}/`에 공개본을 만든 뒤 실행한다. 이 저장소를 임시 포트의 로컬 서버로 열어 그 리포트를 휴대폰 폭(390px)으로 그리고,
지수와 예측 절 카드 묶음의 "주가" 카드에서 예측 단추(`.aim`)를 켜고, 처음 열린 3개월 기간에서 − 단추를 두 번 눌러 1년 범위로 늘린 뒤,
그 카드(`.gauge.summary`)를 카드 위 끝부터 기간 단추(`.zoom`) 위까지 잘라 3배 해상도로 저장한다. 새 브라우저로 열므로 그림 종류는 처음 값인 봉 그림이다.
GitHub Pages 배포를 기다리지 않으므로 게시가 늦거나 실패한 날에도 그림을 만든다. 페이지 오류가 나거나 카드가 그려지지 않으면 0이 아닌 값으로 끝난다.
"""

import argparse
import functools
import glob
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
CHROME = "/home/ubuntu/.cache/ms-playwright/chromium-*/chrome-linux*/chrome"


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def shoot(key: str, out: Path) -> list[str]:
    server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(QuietHandler, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    errors: list[str] = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=sorted(glob.glob(CHROME))[-1])
            page = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=3)
            page.on("pageerror", lambda e: errors.append(str(e)))

            def failed(response):
                if response.status >= 400:
                    errors.append(f"{response.status} {response.url}")

            page.on("response", failed)
            page.goto(f"http://127.0.0.1:{server.server_port}/app.html?r={key}")
            cards = page.locator(".carousel.cards")
            cards.locator(".gauge.summary .zoom").first.wait_for(timeout=20000)
            # 카드 이름 탭은 지수와 예측 절 제목 자리의 탭 줄(`tabLine`)에 있다.
            names = page.locator("#report h2.tabbed").first.locator(".tabline button").all_text_contents()
            assert "주가" in names, f"주가 탭이 없다: {names}"
            cards.scroll_into_view_if_needed()
            gauge = cards.locator(".slide").nth(names.index("주가")).locator(".gauge.summary")
            gauge.locator(".aim").dispatch_event("click")
            # 기간은 3년, 2년, 1년, 6개월, 3개월 다섯 단계다. 화면을 옮기지 않도록 누르는 이벤트만 보낸다.
            for _ in range(2):
                gauge.locator('.zoom button[aria-label="기간 늘리기"]').dispatch_event("click")
            # 가로축이 예측 25거래일만큼 늘어나고 기간이 1년으로 넓어지는 움직임이 끝난 뒤 찍는다.
            page.wait_for_timeout(2000)
            card = gauge.bounding_box()
            zoom = gauge.locator(".zoom").bounding_box()
            assert card and zoom
            out.parent.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(out), clip={"x": card["x"], "y": card["y"],
                                                 "width": card["width"], "height": zoom["y"] - card["y"]})
            browser.close()
    finally:
        server.shutdown()
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="`invest-reports` 미니 앱의 주가 카드를 1년 범위로 찍는다")
    parser.add_argument("--key", required=True, help="리포트 키 YYYYMMDD-지수")
    parser.add_argument("--out", required=True, help="저장할 PNG 경로")
    args = parser.parse_args()
    out = Path(args.out).expanduser()
    errors = shoot(args.key, out)
    if errors:
        out.unlink(missing_ok=True)
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
