"""골든 캡처가 미니 앱에 돌려주는 지어낸 값.

계좌 요약(`invest-account`)과 홈 값(`invest-home`), 실시간 값(`invest-live`의 `premarket`·`afterhours`·`progress`·`index`), 종목 뉴스 기사와 급등락 사유(`invest-news`)를 모두 여기서 만든다.
`split`은 v0.8 리포트 자료를 build.py가 지금 쓰는 모양(이슈 과거 맥락과 요약 카드 값을 `history.json`·`cards.json`으로 뺀 모양)으로 바꾼다.
계좌 값과 신호등 값은 손으로 지어낸 상수와 고정 시드의 난수로 만들고, 실시간 체결가는 `r/market.json` 지도의 공개 종가에 종목마다 고정한 비율을 곱해 만든다.
실제 계좌, 토스, Worker, 소유자 ID는 읽지 않는다. 모든 시각은 `NOW` 하나에서 나온다.
"""
import base64
import datetime as dt
import html
import io
import json
import math
import random
import re
import wave
import zlib
from pathlib import Path
from urllib.parse import parse_qs, urlencode

from PIL import Image, ImageDraw

KST = dt.timezone(dt.timedelta(hours=9))
NEW_YORK = dt.timezone(dt.timedelta(hours=-5))
# 고정 시각은 리포트 날짜 2026-11-19의 뉴욕 정규장이 열린 직후다(KST 23:45, 뉴욕 09:45). 이 시각에 20261119 리포트가 가장 늦은 리포트이고,
# 그 리포트의 날짜 지점 `POINT`의 정규장 실시간 값을 그린다.
NOW = dt.datetime(2026, 11, 19, 14, 45, tzinfo=dt.timezone.utc)
TODAY = NOW.astimezone(KST).date().isoformat()
SESSION = NOW.astimezone(NEW_YORK).date().isoformat()
PREVIOUS = "2026-11-18"
BASE_KEY = "20261119-nasdaq"


def account() -> dict:
    """자산 페이지와 투자 거래 내역 화면이 받는 계좌 요약. 값은 모두 지어낸 값이다."""
    rng = random.Random(3)
    stamp = NOW.astimezone(KST)
    run_at = (stamp + dt.timedelta(hours=3)).strftime("%Y-%m-%dT%H:%M")

    def bell(n, mu, sd, scale=1):
        return [scale * math.exp(-((i - mu) / sd) ** 2 / 2) for i in range(n)]

    def walk(n, drift, vol):
        v, out = 0.0, []
        for _ in range(n):
            v += rng.gauss(drift, vol)
            out.append(round(v, 5))
        return out

    def days(n):
        d, out = dt.date(2026, 9, 21), []
        while len(out) < n:
            d += dt.timedelta(days=1)
            if d.weekday() < 5:
                out.append(d.isoformat())
        return out

    def perf(anchor, target, current, mu):
        n = 42
        base = walk(n, 0.0012, 0.009)
        aimed = [b + g for b, g in zip(base, walk(n, 0.0004, 0.003))]
        done = [t + g for t, g in zip(aimed, walk(n, -0.0001, 0.002))]
        return {"leverage": {"anchor": anchor, "target": target, "current": current, "low": -0.5, "high": 1.0,
                             "today": bell(61, mu, 7), "quiet": bell(61, 20, 9, 0.8)},
                "returns": {"days": days(n), "anchor": base, "target": aimed, "realized": done}}

    def item(symbol, quantity, price, average, sector):
        return {"symbol": symbol, "name": symbol, "currency": "USD", "quantity": quantity, "price": price, "average": average,
                "value": quantity * price, "purchase": quantity * average, "profit": quantity * (price - average), "rate": price / average - 1,
                "daily": quantity * price * .01, "dailyRate": .01, "sector": sector}

    def fill(symbol, side, quantity, price, day, time):
        return {"symbol": symbol, "side": side, "quantity": quantity, "price": price, "amount": round(quantity * price, 2), "at": f"{day}T{time}:00+09:00"}

    def order(symbol, side, usd, shares):
        return {"symbol": symbol, "side": side, "krw": usd * 1330.5, "usd": usd, "shares": shares}

    signal = {"date": TODAY, "at": "2026-11-20T09:50:00+09:00", "sectors": {
        "nasdaq": {"color": "red",
                   "optimizer": {"color": "red", "reason": "나스닥 추종 배율 격차 0.061이 문턱 0.05를 넘었지만 필요 3일 가운데 2일만 채워 오늘 발동하지 않는다."},
                   "conditional": {"color": "green", "reason": "오늘 나스닥에 걸린 조건부 일정이 없다."}},
        "biotech": {"color": "orange",
                    "optimizer": {"color": "green", "reason": "바이오 추종 배율 격차 0.031이 문턱 0.025를 5일째 넘어 발동했다."},
                    "conditional": {"color": "orange", "reason": "FDA 자문위원회 표결 결과를 23:30 집행 때 판정한다."}}}}
    return {
        "time": stamp.strftime("%Y-%m-%dT%H:%M:00+09:00"), "rate": 1330.5,
        "accounts": {"KRW": {"cash": 152300.0, "value": 0, "purchase": 0, "profit": 0, "daily": 0},
                     "USD": {"cash": 812.44, "value": 0, "purchase": 0, "profit": 0, "daily": 0}},
        "items": [item("QQQ", 12.5, 600, 640, "nasdaq"), item("QLD", 80, 70, 40, "nasdaq"), item("TQQQ", 30, 55, 66, "nasdaq"),
                  item("IBB", 15, 200, 190, "biotech"), item("BIB", 22, 61.2, 58.4, "biotech"), item("SGOV", 40, 100.5, 100.4, "sgov"),
                  {**item("OUTS", 6, 150, 140, None), "name": "지수 밖 종목"}],
        "performance": {"sectors": {"nasdaq": perf(1.5, 1.82, 1.61, 38), "biotech": perf(1.0, 0.86, 0.92, 15)}},
        "trades": {"signal": signal, "time": stamp.isoformat(), "request": {"date": TODAY, "run_at": run_at, "at": "2026-11-20T09:55:00+09:00", "sectors": {
            "nasdaq": {"status": "pending", "order_count": 2, "decided_at": None},
            "biotech": {"status": "pending", "order_count": 1, "decided_at": None}}},
            "sectors": {
                "nasdaq": [
                    {"date": TODAY, "sector": "nasdaq", "state": "pending", "current": 1.61, "target": 1.82, "anchor": 1.5, "run_at": run_at,
                     "reason": "금리 인하 기대가 커지고 반도체 실적 발표를 앞두고 상승 경로의 비중이 늘었다.",
                     "orders": [order("QLD", "BUY", 820.0, 11.7), order("QQQ", "SELL", 300.0, 0.5)], "fills": []},
                    {"date": PREVIOUS, "sector": "nasdaq", "state": "executed", "current": 1.48, "target": 1.61, "anchor": 1.5,
                     "reason": "고용 지표가 예상보다 약해 하락 쪽 경로가 줄었다.",
                     "orders": [order("QLD", "BUY", 610.0, 8.8)], "fills": [fill("QLD", "BUY", 8.8, 69.31, PREVIOUS, "23:31")]},
                    {"date": "2026-11-17", "sector": "nasdaq", "state": "not_required", "current": 1.49, "target": 1.48, "anchor": 1.5,
                     "reason": "", "orders": [], "fills": []},
                    {"date": "2026-11-14", "sector": "nasdaq", "state": "unfilled", "current": 1.55, "target": 1.49, "anchor": 1.5,
                     "reason": "물가 지표 발표를 앞두고 배율을 낮췄다.", "orders": [order("TQQQ", "SELL", 410.0, 7.4)], "fills": []},
                ],
                "biotech": [
                    {"date": TODAY, "sector": "biotech", "state": "pending", "current": 0.92, "target": 0.86, "anchor": 1.0, "run_at": run_at,
                     "reason": "대형 임상 결과 발표가 다음 주로 밀려 변동성이 커졌다.", "orders": [order("BIB", "SELL", 260.0, 4.2)], "fills": []},
                    {"date": "2026-11-12", "sector": "biotech", "state": "executed", "current": 0.98, "target": 0.92, "anchor": 1.0,
                     "reason": "약가 협상 대상 확대 보도로 하락 경로가 늘었다.",
                     "orders": [order("IBB", "SELL", 300.0, 1.5)], "fills": [fill("IBB", "SELL", 1.5, 199.8, "2026-11-12", "23:31")]},
                ]}},
        "decisions": None,
    }


def decide(kept: dict, body: str) -> dict:
    """`/decide`가 돌려주는 결정. 받은 결정을 `kept`(계좌 요약)의 `decisions`에 더한다."""
    asked = json.loads(body)
    answer = {"date": asked["date"], "sectors": {**((kept["decisions"] or {}).get("sectors", {})),
                                                 asked["sector"]: {"decision": asked["decision"], "at": NOW.astimezone(KST).isoformat()}}}
    kept["decisions"] = answer
    return answer


# 홈의 거래. (날짜, 시각, 종류, 출처, 상대, 분류, 금액)이고 값은 모두 지어낸 값이다. 9월은 거래가 없는 달이다.
HOME_CATALOG = "https://invest-home.wonwooshik.workers.dev/catalogs/home/v1.json"
HOME_ENTRIES = [
    ("2026-08-24", "12:10", "spend", "c1", "가맹점 가", "식비", 14500), ("2026-08-27", "", "spend", "c2", "카드 둘 대금", "법카 개인 사용분", 230000),
    ("2026-10-01", "09:00", "income", "a1", "급여 입금처", "급여", 3100000), ("2026-10-05", "19:22", "spend", "c1", "가맹점 나", "장보기", 87400),
    ("2026-10-25", "08:00", "settlement", "a1", "카드 하나 대금", "", 498200), ("2026-10-29", "10:00", "spend", "a1", "정기 상대 하나", "주거", 700000),
    ("2026-11-02", "09:00", "income", "a1", "급여 입금처", "급여", 3100000), ("2026-11-02", "12:31", "spend", "c1", "가맹점 가", "식비", 11000),
    ("2026-11-03", "18:40", "spend", "c1", "가맹점 나", "장보기", 64200), ("2026-11-04", "08:12", "spend", "c1", "교통 상대", "교통", 1550),
    ("2026-11-05", "20:15", "spend", "c1", "가맹점 다", "확인 필요", 39000), ("2026-11-07", "14:05", "spend", "c1", "가맹점 라", "쇼핑", 158000),
    ("2026-11-09", "12:20", "spend", "c1", "가맹점 가", "식비", 13500), ("2026-11-10", "21:00", "transfer", "a1", "저축 통장", "", 500000),
    ("2026-11-12", "19:48", "spend", "c1", "가맹점 마", "식비", 72000), ("2026-11-14", "16:30", "spend", "c1", "가맹점 바", "문화", 28000),
    ("2026-11-16", "12:18", "spend", "c1", "가맹점 가", "식비", 12000), ("2026-11-17", "08:05", "spend", "c1", "교통 상대", "교통", 1550),
    ("2026-11-18", "13:20", "income", "a1", "환급 상대", "기타 수입", 42000), ("2026-11-19", "12:24", "spend", "c1", "가맹점 가", "식비", 11500),
    ("2026-11-19", "18:52", "spend", "c1", "가맹점 나", "장보기", 45300),
]

# 날마다의 총자산. 주말에는 증권 값이 바뀌지 않아 기록이 없고, 은행 잔고는 11월 1일 전에는 모른다.
HOME_WORTH = [{"date": day.isoformat(), "invest": 35000000 + n * 40000 - n % 4 * 300000, "stocks": 26000000 + n * 30000 - n % 4 * 300000, "bank": 14000000 + n * 25000 if day.month == 11 else None}
              for n, day in enumerate(dt.date(2026, 10, 19) + dt.timedelta(days=n) for n in range(32)) if day.weekday() < 5]

# 산 물건을 아는 거래의 상대 이름과 물건.
ITEMS = {"가맹점 라": "무선 청소기 먼지 봉투 외 2개", "가맹점 다": "먼지 봉투"}


def home() -> dict:
    """`invest-home`이 `POST /`에 돌려주는 홈 값. 달·날짜·항목 합계는 `HOME_ENTRIES`에서 셈하므로 서로 맞는다."""
    entries = [{"id": f"e{i}", "date": date, "time": time, "kind": kind, "source": source, "name": name, "category": category, "item": ITEMS.get(name, ""), "amount": amount,
                "group": f"g-{name}" if kind in ("spend", "income") else ""}
               for i, (date, time, kind, source, name, category, amount) in enumerate(HOME_ENTRIES)]
    return home_sums({
        "version": 1, "time": NOW.astimezone(KST).isoformat(), "notices": [], "alarms": [],
        "accounts": [{"id": "a1", "name": "생활비 통장", "balance": 2345600, "asOf": f"{TODAY}T18:52:00+09:00"},
                     {"id": "a2", "name": "저축 통장", "balance": 12500000, "asOf": "2026-11-10T21:00:00+09:00"}],
        "cards": [{"id": "c1", "name": "카드 하나", "unpaid": 457600, "detail": True, "asOf": f"{TODAY}T18:52:00+09:00"},
                  {"id": "c2", "name": "카드 둘", "unpaid": 0, "detail": False, "asOf": "2026-08-27T00:00:00+09:00"}],
        "categories": {"spend": ["식비", "장보기", "교통", "쇼핑", "문화", "주거", "법카 개인 사용분", "본인 이체"], "income": ["급여", "기타 수입", "본인 이체"]},
        "entries": entries,
        "holidays": ["2026-08-15", "2026-08-17", "2026-09-24", "2026-09-25", "2026-09-26", "2026-10-03", "2026-10-05", "2026-10-09", "2026-12-25"],
        "regulars": [{"name": "정기 상대 하나", "cycle": "매월", "rule": "매월 29일", "until": "", "amount": 700000, "source": "a1"},
                     {"name": "나누어 내는 물건", "cycle": "매월", "rule": "매월 30일", "until": "2027-02-01", "amount": 150000, "source": "a2"},
                     {"name": "해마다 내는 회비", "cycle": "매년", "rule": "매년 3월 13일", "until": "", "amount": 0, "source": ""}],
        "upcoming": [{"date": "2026-11-25", "name": "카드 하나 대금", "amount": 372100, "source": "a1"},
                     {"date": "2026-11-29", "name": "정기 상대 하나", "amount": 700000, "source": "a1"}],
        "checks": [{"date": f"2026-11-{n:02d}", "time": time, "title": title, "state": "open" if n == 19 else ("done", "missed")[n % 3 == 0]} for n in range(1, 20) for time, title in (("07:30", "아침 운동"), ("13:00", "물 마시기"))],
        "events": [{"date": TODAY, "time": "", "title": "서류 준비", "place": "", "state": "open"},
           {"date": TODAY, "time": "19:00", "title": "저녁 모임", "place": "모임 장소", "state": "open"},
           {"date": TODAY, "time": "10:30", "title": "정기 회의", "place": "회의실", "state": ""},
           {"date": "2026-11-24", "time": "14:00", "title": "상담 예약", "place": "상담실", "state": "open"},
           {"date": "2026-12-03", "time": "09:30", "title": "건강 검진", "place": "검진 센터", "state": "open"}],
        "questions": [], "unread": 0,
        "plans": [{"id": "m1", "date": "2026-11-21", "time": "18:30", "title": "저녁 약속", "place": "약속 장소", "app": "메신저", "at": "2026-11-19T20:10:00+09:00"},
                  {"id": "m2", "date": "2026-11-27", "time": "", "title": "신청서 제출", "place": "", "app": "문자", "at": "2026-11-20T11:20:00+09:00"}],
        "reviews": [
            {"id": "p1", "group": "g-가맹점 가", "name": "가맹점 가", "kind": "spend", "at": "2026-11-16T12:18:00+09:00", "entries": ["e16", "e12", "e7"], "ready": True, "category": "", "guess": "월요일마다 먹는 점심값으로 보여요",
             "reason": "월요일 12시쯤 11,000원에서 13,500원이 세 주 이어서 나갔어요.", "regular": {"rule": "매주 월요일", "amount": 12000, "method": "카드 하나", "before": None}},
            {"id": "p2", "group": "g-급여 입금처", "name": "급여 입금처", "kind": "income", "at": "2026-11-05T09:00:00+09:00", "entries": ["e6", "e2"], "ready": True, "category": "", "guess": "월급으로 보여요",
             "reason": "적어 둔 급여와 이름이 같은데 들어온 날과 금액이 달라졌어요.", "regular": {"rule": "매월 1일", "amount": 3100000, "method": "", "before": {"rule": "매월 5일", "amount": 2950000}}},
            {"id": "g-가맹점 다", "group": "g-가맹점 다", "name": "가맹점 다", "kind": "spend", "at": "2026-11-18T19:30:00+09:00", "entries": ["e10"], "ready": True, "category": "쇼핑", "guess": "청소용품을 산 돈으로 보여요",
             "reason": "주문 알림의 상품이 먼지 봉투예요.", "regular": None}],
        "memos": [],
        "wealth": [{"month": "2026-08", "invest": 31000000, "stocks": 24000000, "bank": None}, {"month": "2026-09", "invest": 33500000, "stocks": 25500000, "bank": None},
                   {"month": "2026-10", "invest": 36200000, "stocks": 28700000, "bank": 13900000}, {"month": "2026-11", "invest": 35800000, "stocks": 26100000, "bank": 14845600}],
        "worth": HOME_WORTH,
        "life": life(),
        "goals": goals(), "shelves": shelves(),
        "weather": weather(),
        "notes": [{"id": "n1", "day": "2026-11-17", "time": "", "text": "우산을 두고 나왔다.\n돌아오는 길에 비가 그쳤다.", "photos": []},
                  {"id": "n2", "day": TODAY, "time": "12:40", "text": "새로 생긴 가게에서 점심. 국물이 진하고 자리가 넓어서 다음에 또 와야지.", "photos": [{"id": "p1", "width": 1200, "height": 900}, {"id": "p2", "width": 900, "height": 1200, "time": "12:38", "place": "시험시 가나구 하나동"}, {"id": "p3", "width": 1600, "height": 1000, "time": "12:52", "place": ""}]}],
        "briefing": {"day": TODAY, "lead": "저녁에 모임이 있고, 서류를 챙겨야 하는 날이에요.", "parts": [
            {"id": "plans", "name": "일정과 할 일", "lines": ["10:30 정기 회의, 19:00 저녁 모임이 있어요."]},
            {"id": "money", "name": "나갈 돈", "lines": ["오늘 나갈 돈은 정기 상대 둘 35,000원이에요."]},
            {"id": "weather", "name": "날씨", "lines": ["저녁에는 추우니 겉옷을 챙겨요."]}]},
        "digests": {
            "goals": {"at": f"{TODAY}T06:03:00+09:00", "lead": "밀린 일 없이 가고 있어요.", "text": "섬 여행은 할 일이 네 개 남았고, 가장 먼저 숙소를 정하면 돼요. 강변 달리기 대회는 목표 시간까지 조금 남았어요."},
            "nasdaq": {"at": f"{TODAY}T13:13:00+09:00", "lead": "최근에는 조금 내렸지만 지수보다 앞서요.", "text": "시장이 연말에 주식을 많이 팔면서 투자금이 지수보다 조금 더 내렸어요. 앞으로 한 달은 크게 움직이지 않을 것으로 봐서 배율을 평소보다 낮게 두고 있어요."},
            "biotech": {"at": f"{TODAY}T13:23:00+09:00", "lead": "바이오는 제자리에 머물러 있어요.", "text": "새 약의 승인 소식이 없어 지수가 크게 움직이지 않았어요."}},
    })


def photo(id: str) -> str:
    """메모 사진의 내용(JPEG base64). 번호마다 색이 다른 바탕에 도형을 그린다."""
    seed = zlib.crc32(id.encode())
    image = Image.new("RGB", (900, 900) if seed % 2 else (1200, 800), (60 + seed % 120, 70 + seed // 7 % 120, 90 + seed // 49 % 120))
    pen = ImageDraw.Draw(image)
    pen.ellipse((180, 160, 620, 600), fill=(235, 205, 140))
    pen.polygon([(520, 760), (700, 330), (880, 760)], fill=(70, 120, 95))
    out = io.BytesIO()
    image.save(out, "JPEG")
    return base64.b64encode(out.getvalue()).decode()


def weather() -> dict:
    """홈 값의 `weather`. 장소 이름과 날씨는 지어낸 값이다. 예보는 오늘부터 이레이고, 날씨 종류 일곱 가지를 하루에 하나씩 쓴다."""
    today = dt.date.fromisoformat(TODAY)
    days = [("clear", -3.6, 8.4, 41, 0), ("rain", 2.2, 9.1, 88, 100), ("partly", -1.4, 10.2, 52, 10), ("snow", -7.9, 0.7, 79, 70), ("fog", 0.2, 11.6, 93, 20), ("storm", 4.1, 12.3, 90, 90), ("cloudy", -12.3, -4.8, 64, 30)]
    return {"place": "가람시 나래구 다온동", "time": NOW.astimezone(KST).isoformat(), "now": {"kind": "clear", "temp": -0.4, "feels": -2.3, "humidity": 47},
            "days": [{"day": (today + dt.timedelta(days=n)).isoformat(), "kind": kind, "low": low, "high": high, "humidity": humidity, "chance": chance, "sunrise": "07:13", "sunset": "17:17"}
                     for n, (kind, low, high, humidity, chance) in enumerate(days)]}


def night_parts(minutes: int | None) -> dict:
    """잔 시간이 `minutes`분인 밤의 단계마다의 시간. 기록이 없는 밤은 모두 비어 있다."""
    return {"deep": 58, "core": minutes - 149, "rem": 91, "awake": 8} if minutes else dict.fromkeys(("deep", "core", "rem", "awake"))


def stage_spans() -> list:
    """오늘 깬 밤(00:06~07:26)에 단계가 바뀐 구간. 단계마다의 합은 `night_parts(432)`와 같다."""
    kinds = [("core", 22), ("deep", 34), ("core", 41), ("rem", 12), ("awake", 3), ("core", 48), ("deep", 24), ("core", 38), ("rem", 25), ("core", 52), ("awake", 5), ("core", 46), ("rem", 30), ("core", 36), ("rem", 24)]
    spans, at = [], 0
    for kind, length in kinds:
        spans.append([at, at + length, kind])
        at += length
    return spans


def workout_more(n: int) -> dict:
    """운동 상세 화면의 값. 첫 운동은 모든 기록이 있고, 둘째는 심박수만, 나머지는 기록이 없는 운동이다."""
    none = {"end": "20:30", "high": None, "up": None, "cadence": None, "effort": None, "temp": None, "humidity": None, "beats": [], "spent": [], "drop": None, "splits": [], "route": []}
    beats = [min(178, 112 + minute * 6 - minute * minute // 6 + (minute * 7) % 9) if minute < 18 else 158 + (minute * 5) % 21 for minute in range(33)]
    if n > 1:
        return none
    none |= {"high": 181, "effort": 7, "beats": beats if n == 0 else [*beats[:12], None, None, *beats[14:]], "spent": [6, 5, 9, 9, 4]}
    if n:
        return none
    return none | {"end": "07:44", "up": 12, "cadence": 168, "temp": 9, "humidity": 62, "drop": 31, "splits": [{"km": 1, "seconds": 381, "pulse": 139}, {"km": 1, "seconds": 372, "pulse": 148}, {"km": 1, "seconds": 366, "pulse": 155}, {"km": 1, "seconds": 358, "pulse": 161}, {"km": 1, "seconds": 363, "pulse": 163}, {"km": .2, "seconds": 70, "pulse": None}],
                   "route": [[120, 690], [60, 520], [0, 300], [90, 120], [300, 0], [560, 40], [760, 160], [940, 130], [1000, 300], [900, 480], [700, 520], [520, 640], [300, 700], [150, 680]]}


def life() -> dict:
    """홈 값의 `life`. 잠든 시각과 깬 시각, 운동, 몸 상태는 모두 지어낸 값이다. 값이 `None`인 밤은 기록이 없는 날이고, 마지막 값은 오늘이다."""
    today = dt.date.fromisoformat(TODAY)
    back = lambda count: [(today - dt.timedelta(days=n)).isoformat() for n in reversed(range(count))]
    beds = [("00:24", "07:02"), ("23:51", "07:10"), None, ("01:35", "07:20"), ("23:46", "07:01"), ("00:48", "08:25"), ("00:03", "09:04"), ("00:20", "07:12"),
            None, ("23:40", "06:55"), ("01:58", "07:18"), ("00:31", "07:12"), ("23:55", "07:36"), ("00:06", "07:26")]
    asleep = [381, 420, None, 330, 418, 440, 512, 395, None, 415, 301, 388, 441, 432]
    monday = today - dt.timedelta(days=today.weekday())
    weeks = [(60, 0, 40, 0), (90, 60, 0, 0), (30, 60, 40, 0), (120, 60, 30, 0), (0, 0, 0, 0), (70, 60, 40, 25), (95, 60, 20, 0), (32, 60, 0, 0)]
    kinds = ["러닝", "배드민턴", "근력", "그 밖의 운동"]
    listed = [("2026-11-18", "07:12", "러닝", "", 32, 5.2, 369, 148, 310), ("2026-11-16", "19:05", "배드민턴", "", 60, None, None, 136, 412),
              ("2026-11-14", "10:20", "러닝", "", 55, 8.41, 392, None, None), ("2026-11-12", "20:15", "근력", "", 20, None, None, 118, 95),
              ("2026-11-10", "19:00", "배드민턴", "", 60, None, None, 139, 1204), ("2026-11-09", "07:05", "러닝", "", 40, 6, 400, 151, 402),
              ("2026-11-07", "15:30", "그 밖의 운동", "Outdoor Cycling", 25, 9.7, None, 121, 180)]
    return {"heard": f"{TODAY}T22:10:00+09:00", "goal": {"move": 150, "strength": 2, "sleep": 420},
            "sleep": {"nights": [{"date": date, "start": bed[0] if bed else "", "end": bed[1] if bed else "", "minutes": minutes, **night_parts(bed and minutes), "stages": stage_spans() if date == TODAY else []} for date, bed, minutes in zip(back(14), beds, asleep)],
                      "parts": {"deep": [48, 64], "core": [240, 292], "rem": [80, 97], "awake": None},
                      "usual": 397, "steady": 41, "before": 53},
            "move": {"kinds": kinds, "zones": [136, 149, 162, 175], "ring": {"kcal": 500, "minutes": 30, "stand": 12},
                     "days": [{"date": date, "kcal": kcal, "minutes": kcal and kcal // 11, "stand": kcal and 6 + kcal % 7} for date, kcal in zip(back(14), [310, 420, None, 275, 512, 388, 640, 295, 330, 560, 402, 288, 471, 386])], "weeks": [{"date": (monday - dt.timedelta(weeks=7 - n)).isoformat(), "minutes": {kind: v for kind, v in zip(kinds, week) if v}, "strength": int(week[2] > 0)} for n, week in enumerate(weeks)],
                     "list": [{"id": f"w{n}", "date": date, "time": time, "kind": kind, "name": name or kind, "minutes": minutes, "km": km, "pace": pace, "pulse": pulse, "kcal": kcal, **workout_more(n)}
                              for n, (date, time, kind, name, minutes, km, pace, pulse, kcal) in enumerate(listed)]},
            "body": life_body(back(28)), "meals": meals()}


# 몸 상태의 갈래마다 (이름, 풀이, 지표). 지표는 (번호, 이름, 단위, 최근 값, 평소 범위, 상태, 4주의 변화, 앞 4주의 값, 최근 4주의 값)이고, 기록이 모자란 지표는 (번호, 이름, 단위)만 쓴다. 살펴볼 쪽으로 벗어난 지표는 `BODY_CARE`에 있다.
BODY = {
    "heart": ("심장", "쉴 때 심박수가 최근 7일 가운데 5일 평소보다 높았어요. 걸을 때 심박수는 평소보다 낮아요.",
              [("heart_rate_variability", "심박 변이", "ms", 48, [44, 55], "same", "same", 49, 48), ("walking_heart_rate_average", "걸을 때 심박수", "회/분", 88, [91, 96], "low", "same", 93, 92),
               ("resting_heart_rate", "쉴 때 심박수", "회/분", 64, [59, 61], "high", "same", 60, 60), ("vo2_max", "유산소 체력", "ml/kg/분"), ("cardio_recovery", "운동 뒤 심박수 회복", "회/분")]),
    "breath": ("호흡", "호흡은 평소와 비슷해요.",
               [("respiratory_rate", "잘 때 호흡수", "회/분", 14.2, [13.8, 14.6], "same", "same", 14.1, 14.2), ("blood_oxygen_saturation", "혈중 산소", "%", 97, [96.4, 97.5], "same", None, None, None),
                ("breathing_disturbances", "잘 때 호흡 방해", "회")]),
    "active": ("활동", "걸음 수가 평소보다 적고, 운동한 시간도 4주 전보다 줄었어요.",
               [("step_count", "걸음 수", "걸음", 5210, [7100, 8900], "low", "down", 8040, 6290), ("apple_exercise_time", "운동한 시간", "분", 24, [22, 38], "same", "down", 34, 26),
                ("active_energy", "움직여 쓴 열량", "kcal", 1204, [1080, 1310], "same", "same", 1220, 1204), ("apple_stand_time", "서 있던 시간", "분", 92, [84, 99], "same", "same", 90, 92), ("flights_climbed", "오른 층수", "층")]),
    "walk": ("걷기", "", [("walking_speed", "걷는 속도", "km/h"), ("walking_step_length", "보폭", "cm"), ("walking_double_support_percentage", "두 발이 함께 닿은 시간", "%"),
                        ("walking_asymmetry_percentage", "좌우 걸음 차이", "%"), ("stair_speed_up", "계단 오르는 속도", "m/s"), ("six_minute_walking_test_distance", "6분 동안 걷는 거리", "m")]),
    "sleep": ("수면", "깊은 잠이 4주 전보다 늘었어요.",
              [("minutes", "잔 시간", "분", 418, [390, 441], "same", "same", 402, 415), ("deep", "깊은 잠", "분", 62, [48, 64], "same", "up", 50, 58), ("rem", "렘수면", "분", 88, [80, 97], "same", "same", 90, 88), ("awake", "자다 깬 시간", "분", 12, [12, 12], "same", None, None, None)])}
BODY_CARE = ("resting_heart_rate", "step_count")


def life_body(dates: list) -> dict:
    """`life`의 `body`. 지표마다 날짜 `dates`의 값을 평소 범위 안에서 되풀이하고, 최근 7일은 최근 값 둘레에 둔다. 어제까지의 값만 있는 지표는 마지막 날이 비어 있다."""
    def item(part, id, name, unit, value=None, usual=None, state="few", change=None, before=None, after=None):
        low, high = usual or (0, 0)
        days = [None if usual is None or n in (4, 13, 14, 22) or n == 27 and part != "sleep" else round((value if n > 20 else (low + high) / 2) + (high - low) * (n * 7 % 5 - 2) / 5, 1) for n in range(28)]
        return {"id": id, "name": name, "unit": unit, "value": value, "usual": usual, "state": state, "care": id in BODY_CARE, "out": 5 if state in ("high", "low") else 0,
                "change": change, "before": before, "after": after, "last": max((date for date, day in zip(dates, days) if day is not None), default=""), "days": days}
    return {"at": f"{TODAY}T10:03:00+09:00", "lead": "요즘 몸 상태는 평소와 비슷해요.", "text": "어제는 배드민턴을 치며 숨이 차게 움직였고, 어젯밤에는 7시간 넘게 잤어요. 오늘과 내일은 저녁 약속이 이어지니 너무 늦게 잠들지 않도록 신경 써 주세요.", "todo": ["오늘은 조금 일찍 누워 보세요.", "점심을 먹고 가볍게 걸어 보세요."], "doctor": "", "dates": dates,
            "parts": [{"id": id, "name": name, "text": text, "items": [item(id, *row) for row in items]} for id, (name, text, items) in BODY.items()]}


def meals() -> dict:
    """`life`의 `meals`. 가게와 사람, 음식은 모두 지어낸 값이다. 앞의 두 식사는 서버가 짐작한 식사다. 오늘은 목요일이다."""
    fields = ("id", "day", "time", "kind", "place", "food", "people", "drank", "drinks", "photos", "guess")
    rows = [("8a1d0000-0000-4000-8000-000000000001", TODAY, "18:05", "out", "솔밭식당", "", ["김하나", "이두리"], None, [], [], True),
            ("8a1d0000-0000-4000-8000-000000000002", TODAY, "12:10", "delivery", "너른국수", "비빔국수", None, None, [], [], True),
            ("8a1d0000-0000-4000-8000-000000000003", "2026-11-18", "", "drink", "", "파전", ["박세찬"], True, [{"kind": "막걸리", "amount": "한 병"}, {"kind": "매실주", "amount": ""}], [{"id": "p11", "width": 1600, "height": 1200}, {"id": "p12", "width": 900, "height": 900}], False),
            ("8a1d0000-0000-4000-8000-000000000004", "2026-11-17", "12:30", "home", "", "김치찌개, 계란말이", [], False, [], [{"id": "p13", "width": 900, "height": 900}], False),
            ("8a1d0000-0000-4000-8000-000000000005", "2026-11-16", "19:20", "drink", "달무리포차", "", ["김하나"], True, [], [], False),
            ("8a1d0000-0000-4000-8000-000000000006", "2026-11-14", "13:00", "out", "", "", None, None, [], [], False),
            ("8a1d0000-0000-4000-8000-000000000007", "2026-11-13", "18:40", "out", "솔밭식당", "전골", ["이두리"], True, [{"kind": "맥주", "amount": ""}], [], False)]
    return meal_sums({"list": [dict(zip(fields, row)) for row in rows]})


def questions() -> list:
    """홈 값의 `questions`. 첫 물음은 첫 식사를, 둘째 물음은 고를 답 없이 머문 곳의 이름을 묻는다."""
    return [{"id": "8a1d00000001", "date": TODAY, "time": "18:05", "at": "2026-11-20T12:40:00+09:00", "kind": "meal", "text": "18:00 저녁 모임에서 하나, 두리와 만났어요? 술도 마셨어요?", "choices": ["만나서 술도 마셨어요", "만났고 술은 안 마셨어요", "만나지 않았어요"]},
            {"id": "8a1d00000002", "date": "2026-11-18", "time": "14:20", "at": "2026-11-18T16:40:00+09:00", "kind": "stay", "text": "14:20부터 두 시간 머문 곳은 어디예요?", "choices": []}]


def meal_sums(value: dict) -> dict:
    """식사의 목록을 최신순으로 놓고 이번 주에 술을 마신 날을 다시 셈한다. 시각을 모르는 식사는 그날의 맨 앞에 둔다."""
    today = dt.date.fromisoformat(TODAY)
    monday = (today - dt.timedelta(days=today.weekday())).isoformat()
    value["list"].sort(key=lambda one: (one["day"], one["time"] or "99:99"), reverse=True)
    days = sorted({one["day"] for one in value["list"] if one["drank"] and one["day"] >= monday})
    value["drink"] = {"count": len(days), "days": days}
    return value


# 챙기는 사람. 한 줄은 (번호, 이름, 별명, 관계, 간격, 생일, 만난 날, 약속)이고 값은 모두 지어낸 값이다. 둘째 사람은 정한 간격을 넘겼다.
PEOPLE = [(1, "김하나", ["하나"], "대학 동기", 60, "12-03", ["2026-11-16", "2026-10-11", "2026-08-02", "2025-12-20"], {"date": "2026-11-28", "time": "18:00", "title": "저녁 하나(김하나)"}),
          (2, "박두리", [], "", 30, "", ["2026-10-04"], None), (3, "최세나", ["세나", "나나"], "옆자리 동료", 45, "11-23", ["2026-11-19"], None),
          (4, "정다온", [], "", None, "", [], None), (5, "오가람", [], "사촌", 180, "07-14", ["2025-12-27"], None), (6, "한누리", [], "", None, "", ["2026-11-18"], None)]


def home_people(value: dict) -> dict:
    """`value`에 사람을 적는 서버의 `people`과, 오늘과 내일 일정의 나갈 시각(`leave`)을 넣는다. 첫 일정은 오늘 이미 시작했고, 둘째 일정은 전날 나간다."""
    fields = ("id", "name", "nicks", "relation", "every", "birthday", "met", "next")
    link = "https://m.map.kakao.com/scheme/route?sp=0,0&ep=0,0&by=publictransit"
    value["life"]["people"] = people_sums({"list": [dict(zip(fields, row)) for row in PEOPLE], "others": [{"id": 7, "name": "윤마루", "last": "2026-11-14"}, {"id": 8, "name": "서아라", "last": ""}],
                                           "friends": [{"id": f"f{n:011d}", "name": name, "birthday": birthday} for n, (name, birthday) in enumerate([("정네오 시험회사", "05-01"), ("강다섯", "02-29"), ("하나로", "")])]})
    leave = lambda date, time, minutes: {"date": date, "time": time, "minutes": minutes, "from": "시험역", "to": "시험 도착지", "link": link}
    value["events"][1]["leave"] = leave(TODAY, "18:15", 35)
    value["events"] += [{"date": "2026-11-20", "time": "00:20", "title": "밤 기차", "place": "시험역 승강장", "state": "open", "leave": leave(TODAY, "23:50", 20)},
                        {"date": "2026-11-20", "time": "15:00", "title": "진료", "place": "시험의원", "state": "open", "leave": leave("2026-11-20", "13:25", 85)},
                        {"date": "2026-11-20", "time": "18:00", "title": "산책", "place": "", "state": "open"}]
    return value


def people_sums(people: dict) -> dict:
    """사람마다 마지막으로 만난 날과 다음 생일, 정한 간격을 넘겼는지를, 그리고 가장 가까운 생일이나 약속(`near`)을 다시 셈한다."""
    today = dt.date.fromisoformat(TODAY)
    near = []
    for one in people["list"]:
        one["turn"] = one["birthday"] and next(day for day in (f"{year}-{one['birthday']}" for year in (2026, 2027)) if day >= TODAY)
        one["last"] = one["met"][0] if one["met"] else ""
        one["due"] = bool(one["every"] and one["met"] and not one["next"]) and (today - dt.date.fromisoformat(one["last"])).days > one["every"]
        near += [{"kind": "birthday", "id": one["id"], "name": one["name"], "date": one["turn"], "time": "", "title": ""}] * bool(one["turn"])
        near += [{"kind": "plan", "id": one["id"], "name": one["name"], **(one["next"] or {})}] * bool(one["next"])
    first = min(near, key=lambda one: (one["date"], one["time"] or "99"), default=None)
    people["near"] = first and first | {"days": (dt.date.fromisoformat(first["date"]) - today).days}
    return people


def life_empty() -> dict:
    """기록을 한 번도 받지 않은 홈 값의 `life`."""
    value = life()
    value["heard"] = ""
    for night in value["sleep"]["nights"]:
        night |= {"start": "", "end": "", "minutes": None, **night_parts(None), "stages": []}
    for week in value["move"]["weeks"]:
        week |= {"minutes": {}, "strength": 0}
    value["sleep"] |= {"usual": None, "steady": None, "before": None, "parts": dict.fromkeys(("deep", "core", "rem", "awake"))}
    value["body"] |= {"at": "", "lead": "", "text": "", "todo": []}
    for part in value["body"]["parts"]:
        part["text"] = ""
        for item in part["items"]:
            item |= {"value": None, "usual": None, "state": "few", "care": False, "out": 0, "change": None, "before": None, "after": None, "last": "", "days": [None] * 28}
    value["move"]["list"] = []
    for day in value["move"]["days"]:
        day |= {"kcal": None, "minutes": None, "stand": None}
    value["meals"] = meal_sums({"list": []})
    return value


# 연결 상태의 묶음마다 (이름, 항목). 항목은 (번호, 이름, 주는 쪽, 쓰임, 주기, 상태, 마지막으로 받은 시각, 이유)이고, 상태를 적지 않은 항목은 정상이다.
LINKS = {
    "phone": ("휴대폰과 애플워치", [
        ("owntracks", "위치", "OwnTracks 앱", "머문 곳과 이동", "500m 넘게 움직일 때", "ok", "2026-11-19T21:10"),
        ("health", "걸음과 심박수", "Health Auto Export 앱", "라이프의 몸 상태", "1시간마다", "ok", "2026-11-19T23:02"),
        ("sleep", "수면", "애플워치", "라이프의 수면", "하루 한 번", "ok", "2026-11-19T07:30"),
        ("workout", "운동 기록", "애플워치", "라이프의 운동", "운동을 마칠 때", "ok", "2026-11-18T07:46")]),
    "money": ("은행과 카드 알림, 메일", [
        ("bank", "은행 입출금 알림", "단축어 앱", "홈의 거래와 은행 잔고", "알림이 올 때", "ok", "2026-11-19T19:32"),
        ("card", "카드 결제 알림", "단축어 앱", "홈의 거래와 카드 사용액", "알림이 올 때", "late", "2026-11-15T12:20", "나흘 동안 알림을 받지 못했어요. 휴대폰의 단축어 앱에서 자동화가 켜져 있는지 확인해 주세요."),
        ("chat", "카카오톡 메시지", "단축어 앱", "일정 제안", "메시지가 올 때", "off", ""),
        ("mail", "주문 메일", "Gmail", "산 물건 이름", "10분마다", "ok", "2026-11-19T23:40")]),
    "invest": ("증권과 시장 데이터", [
        ("toss", "계좌와 주문", "토스증권 API", "자산 페이지와 주문 집행", "1분마다", "ok", "2026-11-19T23:44"),
        ("yfinance", "주가와 지수", "yfinance", "시장 페이지의 지수와 한눈에 보기", "1분마다", "ok", "2026-11-19T23:44"),
        ("cnbc", "선물과 시간 외 시세", "CNBC", "머리 줄 시세와 주가 카드", "1분마다", "ok", "2026-11-19T23:44"),
        ("fred", "미국 거시 지표", "FRED", "시장 페이지의 거시 지표", "하루 한 번", "ok", "2026-11-19T06:10"),
        ("calendar", "경제 지표 일정", "Trading Economics", "이벤트 캘린더", "하루 한 번", "ok", "2026-11-19T05:20")]),
    "news": ("뉴스와 공시", [
        ("gnews", "기사", "Google 뉴스", "시장 페이지의 뉴스", "하루 네 번", "ok", "2026-11-19T20:00"),
        ("edgar", "기업 공시", "SEC EDGAR", "종목 상세의 공시", "하루 한 번", "error", "2026-11-18T05:40", "오늘 새벽에 공시를 받지 못했어요. 내일 새벽에 다시 받아요."),
        ("search", "웹 검색", "Claude 웹 검색", "이슈 해설의 근거", "리포트를 쓸 때", "ok", "2026-11-19T06:02")]),
    "ai": ("Claude와 이미지 생성", [
        ("claude", "글과 판단", "Claude", "리포트와 뉴스, 메모 답", "리포트와 뉴스를 쓸 때", "ok", "2026-11-19T20:41"),
        ("image", "이슈 그림", "OpenAI 이미지 생성", "이슈와 뉴스의 그림", "리포트와 뉴스를 쓸 때", "ok", "2026-11-19T20:36")]),
    "server": ("서버와 텔레그램 봇", [
        ("svr", "집 서버", "claude-svr", "값 모으기와 정기 작업", "1분마다", "ok", "2026-11-19T23:44"),
        ("account", "계좌 창구", "Cloudflare Worker", "자산 페이지", "화면을 열 때", "ok", "2026-11-19T23:44"),
        ("live", "실시간 값 창구", "Cloudflare Worker", "시장 페이지", "1분마다", "ok", "2026-11-19T23:44"),
        ("pages", "앱 화면", "GitHub Pages", "미니 앱 전체", "새 리포트를 올릴 때", "ok", "2026-11-19T07:12"),
        ("bot", "알림 봇", "텔레그램 봇", "대화창 알림", "알림을 보낼 때", "wait", "", "봇이 아직 알림을 보내지 않았어요. 알림 화면의 설정에서 받을 알림을 켜 주세요.")]),
}


def links() -> dict:
    """invest-home Worker의 `/links`가 주는 연결 상태. 시각과 이유는 모두 지어낸 값이다."""
    fields = ("id", "name", "via", "use", "every", "state", "last", "note")
    return {"time": NOW.astimezone(KST).isoformat(),
            "groups": [{"id": one, "name": name, "items": [dict(zip(fields, (*item, "")[:8])) | {"last": item[6] and f"{item[6]}:00+09:00"} for item in items]} for one, (name, items) in LINKS.items()]}


def _tone(seconds: float) -> dict:
    """문장 하나의 소리. 시험은 길이로 어느 문장인지 가린다."""
    rate, out = 16000, io.BytesIO()
    with wave.open(out, "wb") as sound:
        sound.setnchannels(1), sound.setsampwidth(2), sound.setframerate(rate)
        sound.writeframes(b"".join(int(9000 * math.sin(n * .17) * math.sin(math.pi * n / rate / seconds)).to_bytes(2, "little", signed=True) for n in range(int(rate * seconds))))
    return {"type": "audio/wav", "data": base64.b64encode(out.getvalue()).decode()}


def _text(id: str, text: str, **more) -> dict:
    return {"id": id, "component": "Text", "text": text, **more}


def _goods(name: str, line: str, id: str) -> list:
    return [{"id": id, "component": "Card", "child": f"{id}_row"},
            {"id": f"{id}_row", "component": "Row", "align": "center", "children": [f"{id}_image", f"{id}_text"]},
            {"id": f"{id}_image", "component": "Image", "url": f"https://image.example.com/{id}.png", "description": name, "fit": "contain", "variant": "smallFeature"},
            {"id": f"{id}_text", "component": "Column", "weight": 1, "children": [f"{id}_name", f"{id}_price", f"{id}_open"]},
            _text(f"{id}_name", f"**{name}**"), _text(f"{id}_price", line),
            {"id": f"{id}_open", "component": "Button", "variant": "borderless", "child": f"{id}_open_text", "action": {"functionCall": {"@call": "openUrl", "args": {"url": f"https://shop.example.com/{id}"}}}},
            _text(f"{id}_open_text", "상품 보기")]


def _pairs(pairs: list) -> list:
    out = [{"id": "card", "component": "Card", "child": "rows"}, {"id": "rows", "component": "Column", "children": [f"row_{n}" for n in range(len(pairs))]}]
    for n, (name, value) in enumerate(pairs):
        out += [{"id": f"row_{n}", "component": "Row", "justify": "spaceBetween", "children": [f"name_{n}", f"value_{n}"]}, _text(f"name_{n}", name, variant="caption"), _text(f"value_{n}", value)]
    return out


BOOKING = [("식당", "시험식당"), ("때", "1월 9일 토요일 저녁 7시"), ("예약금", "20,000원"), ("요청 사항", "창가 자리가 있으면 창가로, 없으면 조용한 안쪽 자리로 부탁드려요")]
# 대화에서 띄우는 화면. 이름 → (제목, 요소, 데이터 모델). 상품과 식당, 주소는 모두 지어낸 것이다.
SCREENS = {
    "goods": ("세탁 세제 비교", [{"id": "root", "component": "Column", "children": ["a", "b", "ask"]}, *_goods("시험세제 3L", "12,900원, 100mL당 430원\n내일 도착", "a"), *_goods("가짜세제 2L", "10,900원, 100mL당 545원\n모레 도착", "b"),
        {"id": "ask", "component": "Column", "children": ["pick", "go"]},
        {"id": "pick", "component": "ChoicePicker", "label": "담을 상품", "variant": "mutuallyExclusive", "displayStyle": "chips", "value": {"@path": "/pick"}, "options": [{"label": "시험세제 3L", "value": "a"}, {"label": "가짜세제 2L", "value": "b"}]},
        {"id": "go", "component": "Button", "variant": "primary", "child": "go_text", "action": {"event": {"name": "ask"}}}, _text("go_text", "고른 상품 담기")], {"pick": ["a"]}),
    "search": ("성수 와인바", [{"id": "root", "component": "List", "children": ["a", "line", "b", "source"]}, _text("a", "**시험와인바**\n18:00~01:00, 월요일 휴무"), {"id": "line", "component": "Divider"}, _text("b", "**가짜와인집**\n17:00~24:00"),
        {"id": "source", "component": "Button", "variant": "borderless", "child": "source_text", "action": {"functionCall": {"@call": "openUrl", "args": {"url": "https://guide.example.com/wine"}}}}, _text("source_text", "성수 와인바 안내")], {}),
    "remote": ("원격 화면", [{"id": "root", "component": "Column", "children": ["text", "remote"]}, _text("text", "원격 화면에서 직접 로그인해 주세요."), _text("remote_text", "원격 화면 열기"),
                {"id": "remote", "component": "Button", "variant": "primary", "child": "remote_text", "action": {"functionCall": {"@call": "openUrl", "args": {"url": "http://sample-server/vnc.html"}}}}], {}),
    "booking": ("예약 확인", [{"id": "root", "component": "Column", "children": ["card", "note", "approve"]}, *_pairs(BOOKING), _text("note", "단추를 누르면 예약을 요청해요. 결제는 직접 해요.", variant="caption"),
        {"id": "approve", "component": "Button", "variant": "primary", "child": "approve_text", "action": {"event": {"name": "approve", "context": {"approval": "ab12cd34", "total": 20000}}}}, _text("approve_text", "예약 요청")], {}),
    "booked": ("예약 확인", [{"id": "root", "component": "Column", "children": ["card", "note", "pay"]}, *_pairs(BOOKING), _text("note", "예약을 요청했어요. 예약금은 링크에서 내 주세요.", variant="caption"),
        {"id": "pay", "component": "Button", "variant": "primary", "child": "pay_text", "action": {"functionCall": {"@call": "openUrl", "args": {"url": "https://book.example.com/pay"}}}}, _text("pay_text", "예약금 내기")], {}),
    "chart": ("석 달의 외식비", [{"id": "root", "component": "Column", "children": ["chart", "note"]},
        {"id": "chart", "component": "Sheet", "height": 200, "description": "석 달의 외식비 막대그래프", "html": '<style>text{fill:var(--hint);font-size:12px}</style><svg viewBox="0 0 320 200" width="100%"><rect x="30" y="40" width="60" height="130" fill="var(--dim)"/><rect x="130" y="70" width="60" height="100" fill="var(--dim)"/>'
         '<rect x="230" y="95" width="60" height="75" fill="var(--accent)"/><text x="60" y="190" text-anchor="middle">10월</text><text x="160" y="190" text-anchor="middle">11월</text><text x="260" y="190" text-anchor="middle">12월</text></svg>'},
        _text("note", "10월 402,000원, 11월 310,000원, 12월 230,000원", variant="caption")], {}),
    "every": ("요소 모음", [{"id": "root", "component": "Column", "children": ["head", "tabs", "tick", "many", "slide", "name", "long", "date", "echo"]},
        _text("head", "# 여행 준비\n**이틀** 동안 챙길 것이에요.\n- 여권과 충전기\n- 띄어 쓰지 않은 긴 주소 https://example.com/" + "a" * 60),
        {"id": "tabs", "component": "Tabs", "tabs": [{"title": "첫날", "child": "one"}, {"title": "둘째 날", "child": "two"}]},
        {"id": "one", "component": "Row", "align": "center", "children": ["place", "rule", "one_text"]}, {"id": "place", "component": "Icon", "name": "locationOn"}, {"id": "rule", "component": "Divider", "axis": "vertical"}, _text("one_text", "오전에 도착해서 짐을 맡기고 시장을 걸어요", weight=1),
        _text("two", "둘째 날은 비어 있어요"),
        {"id": "tick", "component": "CheckBox", "label": "숙소까지 데려다주는 차를 불러 주세요", "value": {"@path": "/car"}},
        {"id": "many", "component": "ChoicePicker", "label": "가고 싶은 곳", "variant": "multipleSelection", "displayStyle": "checkbox", "filterable": True, "value": {"@path": "/places"}, "options": [{"label": "시험시장", "value": "market"}, {"label": "가짜미술관", "value": "art"}, {"label": "지어낸공원", "value": "park"}]},
        {"id": "slide", "component": "Slider", "label": "하루 예산(만 원)", "min": 0, "max": 50, "steps": 10, "value": {"@path": "/budget"}},
        {"id": "name", "component": "TextField", "label": "여행 이름", "value": {"@path": "/trip/name"}, "placeholder": "이름"}, {"id": "long", "component": "TextField", "label": "메모", "variant": "longText", "value": {"@path": "/trip/memo"}},
        {"id": "date", "component": "DateTimeInput", "label": "떠나는 때", "enableDate": True, "enableTime": True, "value": {"@path": "/at"}}, _text("echo", {"@path": "/trip/name"}, variant="caption")],
        {"car": False, "places": ["market"], "budget": 20, "trip": {"name": "시험 여행", "memo": ""}, "at": "2026-12-24T09:30"}),
}
SCREENS["way"] = ("시험미술관 가는 길", [{"id": "root", "component": "Column", "children": ["map", "later", "how", "go"]},
    {"id": "map", "component": "Map", "pins": [{"name": "시험역", "at": [33.5, 126.5]}, {"name": "이름이 길어서 한 줄에 다 들어가지 않는 시험미술관 별관", "at": [33.508, 126.512], "note": "걸어서 18분"}],
     "lines": [{"line": [[126.5, 33.5], [126.506, 33.502], [126.512, 33.508]], "kind": "walk"}, {"line": [[126.5, 33.5], [126.512, 33.508]], "kind": "line"}]},
    {"id": "later", "component": "NotYet", "text": "앱이 모르는 요소"}, _text("how", "걸으면 18분, 버스로 11분이에요."),
    {"id": "go", "component": "Button", "child": "go_text", "action": {"functionCall": {"@call": "openUrl", "args": {"url": "https://map.example.com/route"}}}}, _text("go_text", "걷는 길 열기")], {})
MOVED = {"id": 7, "text": "일정 변경: 시험치과", "was": "11월 20일 금요일 오후 3시", "now": "11월 21일 토요일 오후 3시", "undone": False}
WINE = [{"name": "성수 와인바 안내", "url": "https://guide.example.com/wine"}]
# 지어낸 부탁마다의 답. `heard`는 음성으로 한 말, `tones`는 문장마다의 소리 길이, `screen`은 `SCREENS`의 이름이다.
SAYS = {
    "move": {"heard": "내일 치과 토요일로 미뤄 줘", "doing": "일정을 적고 있어요", "reply": "시험치과를 토요일 오후 3시로 옮겼어요.", "changes": [MOVED], "tones": [.5]},
    "goods": {"heard": "세탁 세제 골라 줘", "doing": "상품을 찾고 있어요", "reply": "두 가지를 찾았어요. 용량당 값은 시험세제가 더 싸요. 어느 것으로 담을까요?", "screen": "goods", "asks": True, "tones": [.6, .3, .45]},
    "search": {"heard": "지금 여는 와인바 있어?", "doing": "웹에서 찾고 있어요", "reply": "시험와인바는 새벽 한 시까지 해요. 다른 곳도 화면에 적어 뒀어요.", "screen": "search", "links": WINE, "tones": [.4]},
    "remote": {"heard": "로그인할래", "doing": "", "reply": "원격 화면에서 로그인해 주세요.", "screen": "remote", "tones": [.3]},
    "booking": {"heard": "시험식당 토요일 저녁 일곱 시로 잡아 줘", "doing": "빈자리를 확인하고 있어요", "reply": "화면의 내용을 확인하고 단추를 눌러 주세요.", "screen": "booking", "tones": [.3]},
    "chart": {"heard": "외식비 석 달 비교해 줘", "doing": "거래를 더하고 있어요", "reply": "지난달 외식비는 이십삼만 원이고, 석 달 가운데 가장 적어요.", "screen": "chart", "tones": [.3]},
    "every": {"heard": "여행 준비 정리해 줘", "doing": "화면을 만들고 있어요", "reply": "챙길 것을 정리했어요.", "screen": "every", "tones": [.3]},
    "way": {"heard": "시험미술관 어떻게 가?", "doing": "가는 길을 보고 있어요", "reply": "걸어가는 편이 나아요. 십팔 분 걸려요.", "screen": "way", "tones": [.3]},
    "trip": {"heard": "첫날 일정 보여 줘", "doing": "문서를 쓰고 있어요", "reply": "첫날은 들어가서 쉬는 날이에요.", "screen": "trip", "tones": [.3]},
    "plain": {"heard": "내일 비 와?", "doing": "날씨를 보고 있어요", "reply": "내일은 비가 오지 않아요.", "tones": [.3]},
    "secret": {"heard": "", "doing": "", "reply": "카드 번호로 보이는 말이라 적지 않았어요. 번호를 빼고 다시 말해 주세요.", "failed": True, "hidden": True, "tones": [.3]},
}


class Talk:
    """`/chat`의 서버. 부탁이 올 때마다 `script`의 다음 답(`SAYS`의 이름)을 쓰고, 상태를 받을 때마다 한 단계씩 나아간다. 받은 본문은 `asked`에, 끊을 요청(`state` 빼고)의 수는 `down`에 둔다. `hold`가 참이면 처리하는 중에 머물고, `stay`가 참이면 되돌리지 않는다.
    말은 대화(`talk`)마다 따로 있고, `say`에 대화를 적지 않으면 그 요청의 대화나 첫 대화에 더한다."""

    def __init__(self):
        self.titles, self.pages, self.unnamed, self.jobs, self.doing = {}, {}, set(), [], []
        self.rev, self.turns, self.screens, self.deck, self.runs, self.asked, self.script, self.down, self.hold, self.stay = 0, [], {}, [], {}, [], [], 0, False, False

    def say(self, who: str, text: str, request: str, kind: str = "", at: str = "", **more) -> dict:
        self.rev += 1
        talk = more.pop("talk", None) or next((turn["talk"] for turn in self.turns if turn["request"] == request), 1)
        self.titles.setdefault(talk, text[:24])
        turn = {"id": 100 + len(self.turns), "rev": self.rev, "at": at or NOW.astimezone(KST).isoformat(), "who": who, "kind": kind, "text": text, "request": request, "changes": [], "links": [], "photos": [], "screen": None, "talk": talk, "unread": kind == "proposal", **more}
        self.turns.append(turn)
        return turn

    def past(self, days: int = 1, each: int = 4) -> None:
        """`days`일 전부터 날마다 `each`번 주고받은 말."""
        for back in range(days, 0, -1):
            day = (NOW.astimezone(KST) - dt.timedelta(days=back)).replace(hour=20)
            for n in range(each):
                at = (day + dt.timedelta(minutes=n)).isoformat()
                self.say("user", f"{day.day}일에 물어본 말 {n + 1}", f"old-{back}-{n}", at=at)
                self.say("agent", f"{day.day}일의 답 {n + 1}이에요.\n- 첫째 줄\n- **둘째** 줄", f"old-{back}-{n}", "answer", at=at)

    def latest(self, page: dict | None = None) -> int | None:
        """`page`에서 연 대화. 화면을 적지 않은 대화는 모두 홈의 대화다."""
        own = [turn for turn in self.turns if page is None or self.pages.get(turn["talk"], {"key": "home"})["key"] == page["key"]]
        return next((turn["talk"] for turn in sorted(own, key=lambda turn: (not turn["unread"], -turn["id"]))), None)

    def talks(self) -> list:
        last = {turn["talk"]: turn for turn in self.turns}
        return [{"id": id, "title": self.titles[id], "page": self.pages.get(id, {"label": ""})["label"], "at": turn["at"], "state": self.standing(id, turn)} for id, turn in sorted(last.items(), key=lambda item: -item[1]["id"])]

    def standing(self, talk: int, last: dict) -> str:
        if any(run["talk"] == talk and run["stage"] in ("hear", "think") for run in self.runs.values()):
            return "work"
        return "wait" if last["kind"] == "ask" or any(turn["unread"] for turn in self.turns if turn["talk"] == talk) else "idle"

    def show(self, name: str, id: int = 0, talk: int = 1) -> int:
        self.rev += 1
        id = id or 12 + len(self.screens)
        title, components, model = SCREENS[name]
        self.screens[id] = {"id": id, "rev": self.rev, "at": NOW.astimezone(KST).isoformat(), "title": title, "name": name, "talk": talk,
                            "messages": [{"version": "1.0", "createSurface": {"surfaceId": f"screen_{id}", "catalogId": f"{HOME_CATALOG}", "sendDataModel": True, "components": components, "dataModel": model}}]}
        if id not in self.deck:
            self.deck = [id, *self.deck][:10]
        return id

    def answer(self, body: dict) -> tuple[int, dict] | None:
        """본문 하나의 (상태, 답). 연결이 끊기면 `None`이다."""
        self.asked.append(json.loads(json.dumps(body)))
        if self.down and body["kind"] != "state":
            self.down -= 1
            return None
        if body["kind"] == "jobs":
            return 200, {"jobs": self.jobs}
        if body["kind"] == "job":
            job = next(one for one in self.jobs if one["id"] == body["job"])
            if body["do"] == "remove":
                self.jobs.remove(job)
            else:
                job |= {"state": "off" if body["do"] == "pause" else "on", "next": "" if body["do"] == "pause" else NOW.astimezone(KST).isoformat() if body["do"] == "run" else "2026-11-20T09:00:00+09:00"}
            return 200, {"jobs": self.jobs}
        if body["kind"] == "talks":
            return 200, {"talks": self.talks()}
        if body["kind"] == "drop":
            if any(run["talk"] == body["talk"] and run["stage"] == "think" for run in self.runs.values()):
                return 409, {"error": "아직 답하고 있는 대화예요. 답이 끝난 뒤에 지워 주세요."}
            self.turns = [turn for turn in self.turns if turn["talk"] != body["talk"]]
            return 200, {"talks": self.talks()}
        if body["kind"] == "history":
            talk = next(turn["talk"] for turn in self.turns if turn["id"] == body["before"])
            before = [turn for turn in self.turns if turn["id"] < body["before"] and turn["talk"] == talk]
            return 200, {"turns": before[-30:], "screens": [self.card(turn["screen"], 0) for turn in before[-30:] if turn["screen"]], "more": len(before) > 30}
        if body["kind"] == "undo":
            found = [turn for turn in self.turns if turn["request"] == body["id"] and turn["changes"]]
            if not found:
                return 404, {"error": "바꾼 것이 없어요."}
            if self.stay:
                return 409, {"error": "그 뒤에 다시 바뀌어서 되돌리지 않았어요."}
            self.undo(found[0])
            return 200, self.state(body["id"], body["rev"], 0)
        if body["kind"] == "stop":
            run = self.runs[body["id"]]
            if run["stage"] in ("hear", "think"):
                run |= {"stage": "done", "say": {"heard": run["text"], "doing": "", "reply": "멈췄어요.", "tones": []}}
                self.say("agent", "멈췄어요.", run["id"], "answer")
            return 200, self.state(body["id"], body["rev"], body.get("got", 0))
        if body["kind"] != "state" and body["id"] not in self.runs:
            self.begin(body)
        elif body["kind"] == "state":
            if self.runs[body["id"]]["stage"] == "done":
                self.unnamed.discard(self.runs[body["id"]]["talk"])
            self.advance(self.runs[body["id"]])
        return 200, self.state(body["id"], body["rev"], body.get("got", 0))

    def undo(self, turn: dict) -> None:
        self.rev += 1
        turn |= {"rev": self.rev, "changes": [change | {"undone": True} for change in turn["changes"]]}

    def begin(self, body: dict) -> None:
        run = self.runs[body["id"]] = {"id": body["id"], "stage": "hear" if body["kind"] == "hear" else "think", "left": 0, "say": {"heard": "", "doing": "", "reply": "", "tones": []}, "voice": body["voice"], "page": body.get("page"), "talk": self.latest(body.get("page")) if body.get("talk") is None else body["talk"] or None, "show": None, "text": "", "sounds": []}
        if body["kind"] == "open":
            asks = [turn for turn in self.turns if turn["unread"] and turn["talk"] == run["talk"]]
            for turn in asks:
                turn["unread"] = False
            if body["voice"] and asks:
                run |= {"stage": "speak", "say": {"heard": "", "doing": "", "reply": asks[-1]["text"], "asks": True, "tones": [.5]}}
            else:
                run["stage"] = "done"
            return
        run["say"] = SAYS[self.script.pop(0)]
        run["text"] = body.get("text") or ("" if body["kind"] == "say" else run["say"]["heard"])
        run["photos"] = body.get("photos", [])
        if body["kind"] == "press":
            screen = self.screens[body["screen"]["id"]]["messages"][0]["createSurface"]["components"]
            pressed = next(part for part in screen if part["id"] == body["action"]["sourceComponentId"])
            run["text"] = next(part["text"] for part in screen if part["id"] == pressed["child"])
        if run["stage"] == "think" and not run["say"].get("hidden"):
            self.hear(run)
        run["pressed"] = body["screen"]["id"] if body["kind"] == "press" and body["action"]["name"] == "approve" else 0

    def hear(self, run: dict) -> None:
        """사용자의 말을 적는다. 새 대화면 여기에서 만들고, 답한 뒤 상태를 한 번 더 받을 때 제목을 준다."""
        fresh = not run["talk"]
        run["talk"] = self.say("user", run["text"], run["id"], photos=run["photos"], talk=run["talk"] or max(self.titles, default=0) + 1)["talk"]
        if fresh:
            self.unnamed.add(run["talk"])
        if run["page"] and run["page"]["key"] != "home":
            self.pages[run["talk"]] = run["page"]

    def advance(self, run: dict) -> None:
        say = run["say"]
        if run["stage"] == "hear":
            run["stage"] = "think"
            if not say.get("hidden"):
                self.hear(run)
        elif run["stage"] == "think" and not self.hold:
            run["stage"] = "speak" if run["voice"] else "done"
            if say.get("screen") or run["pressed"]:
                run["show"] = self.show("booked", run["pressed"], run["talk"]) if run["pressed"] else self.show(say["screen"], talk=run["talk"])
            if not say.get("hidden"):
                self.say("agent", say["reply"], run["id"], "answer", changes=[dict(change) for change in say.get("changes", [])], links=say.get("links", []), screen=run["show"])
        elif run["stage"] == "speak":
            run["left"] += 1
            if run["left"] >= len(say["tones"]):
                run["stage"] = "done"

    def card(self, id: int, rev: int) -> dict:
        return {name: value for name, value in self.screens[id].items() if name not in ("name", "talk", *(() if self.screens[id]["rev"] > rev else ("messages",)))}

    def state(self, id: str, rev: int, got: int) -> dict:
        run = self.runs[id]
        say, told = run["say"], run["stage"] in ("speak", "done")
        mine = next((turn for turn in self.turns if turn["request"] == id and turn["who"] == "agent"), None)
        own, deck = [turn for turn in self.turns if turn["talk"] == run["talk"]], [one for one in self.deck if self.screens[one]["talk"] == run["talk"]]
        turns = own[-30:] if not rev else [turn for turn in own if turn["rev"] > rev]
        ready = min(len(say["tones"]), run["left"] + 1) if told and run["voice"] else 0
        return {"version": 1, "id": id, "talk": run["talk"], "title": "" if run["talk"] in self.unnamed else self.titles.get(run["talk"], ""), "jobs": [one for one in self.doing if one["talk"] == run["talk"]], "unread": any(turn["unread"] and turn["talk"] != run["talk"] for turn in self.turns), "rev": self.rev, "stage": run["stage"], "heard": "" if run["stage"] == "hear" else run["text"], "doing": say["doing"] if run["stage"] == "think" else "", "reply": say["reply"] if told else "",
                "failed": told and say.get("failed", False), "asks": told and say.get("asks", False), "changes": mine["changes"] if mine else [], "changed": told and bool(say.get("changes")), "links": say.get("links", []) if told else [],
                "sounds": [{"n": n, **_tone(say["tones"][n])} for n in range(got, ready)], "show": run["show"], "turns": turns, "more": None if rev else len(own) > 30,
                "screens": [self.card(one, rev) for one in sorted({*deck, *(turn["screen"] for turn in turns if turn["screen"])}, reverse=True)], "deck": deck}


# 푸시로 받을 알림의 종류(`POST /push`의 `kinds`).
KINDS = [{"kind": "ask", "title": "확인할 일", "text": "답이 필요한 것을 물어요.", "on": True}, {"kind": "money", "title": "미납과 잔고 부족", "text": "통장 잔고가 모자라면 알려요.", "on": True},
         {"kind": "job", "title": "맡긴 일", "text": "맡긴 일의 결과를 알려요.", "on": True}, {"kind": "news", "title": "종목 뉴스 업데이트", "text": "기사 제목을 모아 알려요.", "on": False}]


def alarm(id: str, kind: str, title: str, text: str, view: str, at: str, read: bool = False, open: bool = False) -> dict:
    """홈 값 `alarms`의 알림 하나."""
    return {"id": id, "kind": kind, "title": title, "text": text, "view": view, "at": at, "read": read, "open": open}


PUSH_KEY = "BCVxsr7N_eNgVRqvHtD0zTZsEc6-VV-JvLexhqUzORcxaOzi6-AYWXvTBHm4bjyPjs7Vd8pZGH6SRpkNtoIAiw4"


class Device:
    """홈 화면 앱의 등록과 로그인(`POST /device`)을 흉내 낸다. 코드와 확인 값은 한 번 쓰면 버리고, passkey의 서명은 확인하지 않는다."""

    def __init__(self):
        self.code, self.open, self.known, self.asked = "", set(), {}, []

    def answer(self, body: dict) -> tuple[int, dict]:
        self.asked.append(body["do"])
        if body["do"] in ("code", "list", "drop"):
            if json.loads(parse_qs(body["initData"])["user"][0])["id"] != 1:
                return 403, {}
            if body["do"] == "code":
                self.code = "12345678"
                return 200, {"code": self.code, "minutes": 10}
            self.known.pop(body.get("id"), None)
            return 200, {"devices": [{"id": id, "at": at} for id, at in self.known.items()]}
        if body["do"] == "challenge":
            made = base64.urlsafe_b64encode(f"확인 {len(self.asked)}".encode()).rstrip(b"=").decode()
            self.open.add(made)
            return 200, {"challenge": made}
        said = json.loads(base64.urlsafe_b64decode(body["client"] + "=="))
        if said["challenge"] not in self.open or said["type"] != {"join": "webauthn.create", "enter": "webauthn.get"}[body["do"]]:
            return 403, {"error": "확인 시간이 지났어요. 다시 눌러 주세요."}
        self.open.remove(said["challenge"])
        if body["do"] == "join":
            if not self.code or body["code"] != self.code:
                return 403, {"error": "코드가 다르거나 시간이 지났어요. 텔레그램에서 연 미니 앱에서 새 코드를 만들어 주세요."}
            self.code, self.known[body["id"]] = "", "2026-11-19T23:45"
        elif body["id"] not in self.known:
            return 403, {"error": "등록하지 않은 기기예요."}
        return 200, {"initData": urlencode({"user": json.dumps({"id": 1}), "auth_date": int(NOW.timestamp()), "hash": "00"})}


def goals() -> list:
    """홈 값의 `goals`. 이름과 값은 모두 지어낸 값이다. 지표 네 가지의 목표가 하나씩 있고, 달리기 목표는 지표가 둘이다. 끝난 목표는 마친 것과 그만둔 것이 하나씩이다."""
    def back(n):
        return (dt.date.fromisoformat(TODAY) - dt.timedelta(days=n)).isoformat()
    def goal(id, name, first, last, measures, tasks, state="open", closed="", **docs):
        return {"id": id, "name": name, "first": first, "last": last, "state": state, "closed": closed, "measures": measures, "tasks": tasks, "pages": [], "spots": {}, "slots": {}, **docs}
    def task(id, title, date, state, time="", rule=""):
        return {"id": id, "title": title, "date": date, "time": time, "rule": rule, "state": state}
    def measure(id, kind, label="", **more):
        return {"id": id, "kind": kind, "label": label, **more}
    def values(*pairs):
        return [{"date": date, "value": value} for date, value in pairs]
    return goal_sums([
        goal(1, "섬 여행", "2026-11-01", "2027-01-13", [measure(1, "finish")],
             [task(103, "배편 확인", "2026-11-16", "missed"), task(102, "숙소 예약 확인", "2026-11-22", "open", "15:00"), task(104, "여권 확인", "2026-12-06", "open"), task(105, "짐 목록 쓰기", "2027-01-05", "open"), task(101, "동선 정하기", "2026-11-10", "done")], **goal_docs()),
        goal(2, "낱말 외우기", "2026-07-08", "", [measure(2, "steady", times=5, tasks=[], days=[back(n) for n in range(134, 0, -1) if n * 7 % 11 < 6])],
             [task(110, "낱말 스무 개", TODAY, "open", "21:00", "매일"), task(111, "받아쓰기 시험", "2026-11-22", "", "", "매주 일요일")]),
        goal(3, "강변 달리기 대회", "2026-08-01", "2027-03-07", [measure(3, "record", unit="초", target=6300, down=True, values=values(("2026-08-09", 7920), ("2026-09-06", 7620), ("2026-09-27", 7680), ("2026-10-18", 7080), ("2026-11-15", 6720))),
                                                          measure(4, "steady", "연습", times=3, tasks=[], days=[back(n) for n in range(100, 0, -1) if n % 7 in (1, 4)])], []),
        goal(4, "책 읽기", "2026-07-01", "2027-06-30", [measure(5, "pile", unit="권", target=24, values=values(("2026-08-10", 3), ("2026-09-02", 1), ("2026-10-02", 1.5), ("2026-11-12", 1)))], []),
        goal(5, "사진 정리", "2026-09-01", "2026-10-31", [measure(6, "finish")], [task(121, "앨범 만들기", "2026-10-20", "done"), task(120, "사진 고르기", "2026-10-03", "done")], "done", "2026-10-20"),
        goal(6, "새벽 수영", "2026-08-03", "", [measure(7, "steady", times=3, tasks=[], days=["2026-08-03", "2026-08-05", "2026-08-10", "2026-08-12", "2026-08-14", "2026-08-19"])], [task(130, "수영모 사기", "2026-08-30", "missed")], "quit", "2026-08-25")])


KEPT = {
    1: {"name": "시험 국수", "says": "십 분이면 끝나요", "about": "지어낸 국수예요. 국물까지 먹어요.", "tags": ["한식", "면"], "url": "https://cook.example.com/noodle", "photo": "p1", "at": "2026-11-18", "parts": [
        {"name": "재료", "kind": "amounts", "serves": 2, "note": "원본은 1~2인분이에요", "groups": [{"rows": [{"name": "국수", "amount": 210, "unit": "g"}, {"name": "간장", "amount": 1.5, "unit": "스푼"}, {"name": "소금", "text": "약간"}]}, {"name": "볶음밥", "rows": [{"name": "밥", "amount": 1, "to": 2, "unit": "공기"}, {"name": "물", "amount": 1.5, "unit": "L"}, {"name": "설탕", "amount": 0.33, "unit": "컵"}]}]},
        {"name": "순서", "kind": "steps", "groups": [{"name": "삶기", "items": ["국수 {210|g}을 70℃ 물에 넣어요", "3분 삶아요"]}, {"name": "담기", "items": ["간장 {1.5|스푼}을 뿌려요"]}]},
        {"name": "팁", "kind": "list", "items": ["<b>찬물</b>에 헹궈요", "그릇을 데워요"]}]},
    2: {"name": "시험 덮밥", "at": "2026-10-02", "tags": ["한식"], "parts": [{"name": "재료", "kind": "amounts", "groups": [{"rows": [{"name": "두부", "amount": 1, "unit": "모"}]}]}]},
    3: {"name": "지어낸 이야기", "says": "섬을 떠난 사람의 이야기", "at": "2026-11-01", "parts": [{"name": "정보", "kind": "rows", "items": [{"name": "작가", "text": "홍길동"}, {"name": "쪽수", "text": "240쪽"}]}, {"name": "메모", "kind": "text", "text": "첫 줄이에요.\n둘째 줄이에요."}]}}


def shelves() -> list:
    """홈 값의 `shelves`. 이름과 내용은 모두 지어낸 값이다."""
    def listed(id):
        item = KEPT[id]
        return {"id": id, **{name: item[name] for name in ("at", "name", "says", "tags", "photo") if name in item}, "words": " ".join(row["name"] for part in item["parts"] for group in part.get("groups", []) for row in group.get("rows", [])), "sign": f"s{id}"}
    return [{"id": 1, "name": "레시피", "form": [{"name": "재료", "kind": "amounts"}, {"name": "순서", "kind": "steps"}, {"name": "팁", "kind": "list"}], "items": [listed(1), listed(2)]},
            {"id": 2, "name": "읽고 싶은 책", "form": [{"name": "정보", "kind": "rows"}, {"name": "메모", "kind": "text"}], "items": [listed(3)]}]


def shelf_act(kept: dict, asked: dict) -> dict:
    """모음 요청 하나의 답. 항목의 이름은 지금 홈 값에서 읽는다."""
    if asked["do"] == "read":
        held = next(item for shelf in kept["shelves"] for item in shelf["items"] if item["id"] == asked["id"])
        return {"item": {**KEPT[asked["id"]], **held}}
    return {"photos": {id: photo(id) for id in asked["ids"]}} if asked["do"] == "thumbs" else {"photo": asked["photo"]}


# 문서에 붙인 두 쪽짜리 파일. 원본은 두 조각으로 나누어 받는다.
FILE, ORIGINAL = "00000000-0000-4000-8000-0000000000f1", [b"%PDF-1.4 ", b"made up"]


def file_act(asked: dict) -> dict:
    """파일 요청 하나의 답."""
    if asked["do"] == "original":
        return {"data": base64.b64encode(ORIGINAL[asked["n"] - 1]).decode(), "parts": len(ORIGINAL), "type": "application/pdf"}
    out = io.BytesIO()
    Image.new("RGB", (210, 297), ("white", "lightblue")[asked["n"] - 1]).save(out, "WEBP")
    return {"data": base64.b64encode(out.getvalue()).decode(), "pages": 2}


def goal_docs() -> dict:
    """여행 목표의 문서와 장소, 고를 자리. 이름과 값, 좌표는 모두 지어낸 값이다. 문서마다 부품 열 가지가 한 번 이상 있다."""
    def spot(name, at=None, **more):
        return {"name": name, **({"at": at} if at else {}), **more}
    link = [{"label": "메뉴", "url": "https://example.com/menu"}]
    spots = {"21": spot("시험 선착장", [33.5, 126.5], order="배를 타고 들어가요"), "22": spot("시험 숙소", [33.51, 126.52], order="짐을 맡겨요", ask="숙소 미정", task=102),
             "23": spot("바다 국숫집", [33.512, 126.525], kind="저녁", order="고기국수 두 그릇", why="숙소에서 가까워요", book="예약은 전화로만 받아요", cost=24, unit="USD", task=103, links=link, map="https://www.google.com/maps/search/?api=1&query=Sea+Noodle"),
             "24": spot("언덕 구이집", [33.515, 126.53], kind="저녁", order="모둠 구이", why="비가 오면 골라요", cost=61, unit="USD", links=link),
             "25": spot("전망대", [33.52, 126.54], order="해가 지기 전에 올라요"), "26": spot("시장", kind="점심", order="따뜻한 음식과 과일", cost=18, unit="USD")}
    slots = {"31": {"name": "첫날 저녁", "spots": [23, 24], "pick": 23}}
    days = [{"date": "2027-01-10", "title": "들어가서 쉬어요", "stops": [{"time": "10:00", "spot": 21}, {"time": "11:30", "spot": 22, "go": "택시 20분"}, {"time": "18:00", "slot": 31, "go": "걸어서"}]},
            {"date": "2027-01-11", "title": "전망대에 올라요", "stops": [{"time": "12:00", "spot": 26}, {"time": "16:00", "spot": 25, "from": 22, "go": "버스 30분"}]}]
    return {"spots": spots, "slots": slots, "pages": [
        {"id": 11, "name": "일정", "icon": "map", "about": "섬 시각", "checked": "2026-11-15", "parts": [{"kind": "days", "days": days}]},
        {"id": 12, "name": "식당", "icon": "food", "about": "두 사람 기준", "parts": [{"kind": "spots", "groups": [{"name": "첫날", "items": [{"slot": 31}]}, {"name": "둘째 날", "items": [{"spot": 26}]}]}]},
        {"id": 13, "name": "교통과 숙소", "icon": "plane", "lead": "배편은 정했고 숙소는 아직이에요", "ask": "숙소 미정", "parts": [
            {"kind": "trips", "trips": [{"no": "1편", "date": "2027-01-10", "from": "시험항", "leave": "08:00", "to": "섬 선착장", "arrive": "10:00", "note": "같은 날 오전에 닿아요", "seat": "일반석", "state": "예약함"}]},
            {"kind": "notes", "title": "확인할 것", "items": [{"name": "숙소", "text": "예약한 기록을 찾지 못했어요."}]},
            {"kind": "rows", "title": "섬 안에서 움직이기", "foot": "값은 바뀔 수 있어요", "items": [{"name": "택시", "text": "선착장에서 20분", "value": "2만 원", "url": "https://example.com/taxi"}, {"name": "버스", "value": "1천 원"}, {"name": "배표", "text": "두 사람", "value": "AB12", "file": FILE}]}]},
        {"id": 14, "name": "식비", "icon": "coin", "parts": [{"kind": "budget", "limit": 200000, "unit": "USD", "rate": 1000, "days": [{"date": "2027-01-10", "rows": [{"when": "저녁", "slot": 31}]}, {"date": "2027-01-11", "rows": [{"when": "점심", "spot": 26}, {"when": "간식", "name": "귤과 차", "cost": 10}]}]}]},
        {"id": 15, "name": "준비물", "icon": "bag", "lead": "전날 밤에 챙겨요", "state": "절반 챙김", "parts": [{"kind": "checks", "items": [{"name": "여권", "done": True}, {"name": "우산"}]}, {"kind": "choice", "slot": 31, "title": "저녁 견주기"},
            {"kind": "text", "title": "섬 이야기", "text": "섬은 **바람**이 세요.\n- 겉옷을 챙겨요\n- 모자는 끈이 있어야 해요"}, {"kind": "sheet", "title": "기온", "html": "<p>낮 12도</p>", "height": 120, "description": "낮 기온"}]}]}


def homes_doc() -> dict:
    """에이전트가 만든 컴포넌트와 날짜 없는 지도가 있는 문서. 이름과 값은 지어낸 값이다."""
    rooms = [{"name": "강가 방", "rent": 90, "walk": 7, "url": "https://example.com/river"}, {"name": "언덕 방", "rent": 70, "walk": 16, "url": "https://example.com/hill"}]
    script = """
        const list = document.querySelector("#list"), range = document.querySelector("#most");
        let most = kept?.most ?? 100;
        const draw = () => {
          document.querySelector("#told").textContent = `한 달 ${most}만 원까지`;
          list.replaceChildren(...data.rooms.filter(({ rent }) => rent <= most).map((room) => {
            const row = document.createElement("button"), name = document.createElement("span"), rent = document.createElement("span");
            [row.className, name.textContent, rent.textContent] = ["row", room.name, `${room.rent}만 원`];
            row.append(name, rent);
            row.onclick = () => openUrl(room.url);
            return row;
          }));
        };
        range.value = most;
        range.oninput = () => { most = +range.value; draw(); keep({ most }); };
        document.querySelector("#more").onclick = () => say("강가 방과 비슷한 곳을 더 찾아 줘");
        document.querySelector("#bad").onclick = () => openUrl("https://other.example.com/");
        draw();
        openUrl(data.rooms[0].url); say("누르지 않은 말"); keep({ most: 1 });
        try { document.body.dataset.seen = String(parent.document.title); } catch { document.body.dataset.seen = "막힘"; }
        fetch("https://other.example.com/leak").catch(() => { document.body.dataset.net = "막힘"; });"""
    return {"id": 16, "name": "집", "icon": "home", "lead": "강가 방이 역에서 가장 가까워요", "parts": [
        {"kind": "map", "title": "후보의 자리", "items": [{"spot": 21, "note": "걸어서 7분"}, {"slot": 31}]},
        {"kind": "sheet", "title": "월세 견주기", "description": "월세 견주기", "height": 200, "data": {"rooms": rooms, "mark": "</script><b>글</b>"}, "script": script,
         "html": '<p class="lead" id="told"></p><input id="most" type="range" min="60" max="100" step="10"><div class="box" id="list"></div><div class="chips"><button class="chip" id="more">더 찾기</button><button class="chip" id="bad">틀린 단추</button></div>'}]}


def _trip() -> tuple:
    """대화에서 띄우는 목표 문서의 부품 두 가지."""
    docs = goal_docs()
    parts = [{"id": id, "component": "Part", "part": docs["pages"][n]["parts"][0], "spots": docs["spots"], "slots": docs["slots"], "tasks": [{"id": 103, "date": "2026-11-16", "state": "missed"}], "meta": about,
              "ways": {"21-22": [[126.5, 33.5], [126.515, 33.502], [126.52, 33.51]]}} for id, n, about in (("days", 0, "섬 시각"), ("cost", 3, ""))]
    return "섬 일정", [{"id": "root", "component": "Column", "children": ["days", "cost"]}, *parts], {}


SCREENS["trip"] = _trip()


def home_page(kept: dict, asked: dict) -> None:
    """문서 요청 하나를 홈 값에 적는다. 자리에서 장소를 고르거나 준비물을 체크한다."""
    if asked["do"] == "keep":
        part = next(page for goal in kept["goals"] for page in goal["pages"] if page["id"] == asked["page"])["parts"][asked["part"]]
        assert part["description"] == asked["name"]
        part["kept"] = asked["kept"]
    elif asked["do"] == "pick":
        next(goal for goal in kept["goals"] if str(asked["slot"]) in goal["slots"])["slots"][str(asked["slot"])]["pick"] = asked["spot"]
    else:
        item = next(page for goal in kept["goals"] for page in goal["pages"] if page["id"] == asked["page"])["parts"][asked["part"]]["items"][asked["item"]]
        assert item["name"] == asked["name"]
        item["done"] = asked["done"]


def goal_sums(listed: list) -> list:
    """목표의 남은 날과 지표의 합계를 할 일과 적은 값에서 다시 셈한다. 진행 중인 목표를 앞에, 끝난 목표를 늦게 끝난 것부터 뒤에 둔다."""
    for goal in listed:
        open_, until = goal["state"] == "open", dt.date.fromisoformat(goal["closed"] or TODAY)
        first, last = dt.date.fromisoformat(goal["first"]), goal["last"] and dt.date.fromisoformat(goal["last"])
        goal["left"] = (last - until).days if open_ and last else None
        for one in goal["measures"]:
            if one["kind"] == "finish":
                once = [task for task in goal["tasks"] if not task["rule"]]
                done = sum(task["state"] == "done" for task in once)
                one |= {"total": len(once), "done": done, "next": next((task for task in once if task["state"] == "open"), None), "reached": bool(once) and done == len(once)}
            elif one["kind"] == "steady":
                now = until - dt.timedelta(days=until.weekday())
                start = max(first - dt.timedelta(days=first.weekday()), now - dt.timedelta(weeks=19))
                weeks = [start + dt.timedelta(weeks=n) for n in range((now - start).days // 7 + 1)]
                one["days"] = [day for day in one["days"] if max(first, start).isoformat() <= day <= until.isoformat()]
                one["weeks"] = [{"date": week.isoformat(), "count": sum(week.isoformat() <= day < (week + dt.timedelta(weeks=1)).isoformat() for day in one["days"])} for week in weeks]
                one["reached"] = one["weeks"][-1]["count"] >= one["times"]
            else:
                held = [item["value"] for item in one["values"]]
                if one["kind"] == "record":
                    one["change"] = held[-1] - held[0] if len(held) > 1 else None
                    one["reached"] = bool(held) and one["target"] is not None and (held[-1] <= one["target"] if one["down"] else held[-1] >= one["target"])
                else:
                    one["plan"] = round(one["target"] * min(1, (until - first).days / (last - first).days), 1) if last else None
                    one |= {"total": sum(held), "reached": sum(held) >= one["target"]}
    listed.sort(key=lambda goal: goal["closed"], reverse=True)
    listed.sort(key=lambda goal: goal["state"] != "open")
    return listed


def home_goal(kept: dict, asked: dict) -> None:
    """목표 요청 하나를 홈 값에 적는다. 체크는 할 일의 번호로 적고, 되풀이하는 할 일을 체크하면 오늘이 한 날이 된다."""
    listed = kept["goals"]
    if asked["do"] == "check":
        goal, task = next((goal, task) for goal in listed for task in goal["tasks"] if task["id"] == asked["id"])
        task["state"] = "done" if asked["done"] else "open"
        for one in goal["measures"]:
            if task["rule"] and one["kind"] == "steady":
                one["days"] = [day for day in one["days"] if day != TODAY] + [TODAY] * asked["done"]
    elif asked["do"] in ("value", "value-remove"):
        one = next(one for goal in listed for one in goal["measures"] if one["id"] == asked["measure"])
        one["values"] = sorted([item for item in one["values"] if item["date"] != asked["date"]] + ([{"date": asked["date"], "value": asked["value"]}] if asked["do"] == "value" else []), key=lambda item: item["date"])
    else:
        goal = next(goal for goal in listed if goal["id"] == asked["id"])
        if asked["do"] == "remove":
            listed.remove(goal)
        else:
            goal |= {"state": asked["state"], "closed": "" if asked["state"] == "open" else TODAY}
            for task in goal["tasks"]:
                if task["state"] in ("open", "missed"):
                    task["state"] = "open" if asked["state"] == "open" else "missed"
    goal_sums(listed)


def home_busy() -> dict:
    """실제 자료만큼 큰 홈 값. 일정 제안 5건, 정기 항목 제안 14건, 분류하지 못한 거래 15묶음의 거래 80건, 매일 하는 일 250건, 일정 41건이다."""
    value = home()
    first = dt.date(2026, 10, 1)
    days = [(first + dt.timedelta(days=n)).isoformat() for n in range(123)]
    value["checks"] = [{"date": day, "time": f"{7 + 3 * n:02d}:30", "title": f"매일 하는 일 {n + 1}", "state": "open" if day == TODAY else "done"} for day in days if day <= TODAY for n in range(5)]
    value["events"] = [{"date": day, "time": "19:00", "title": "이따금 일정", "place": "모임 장소", "state": "open"} for day in days[::3]]
    value["entries"] = [e for e in value["entries"] if e["category"] != "확인 필요"] + [
        {"id": f"u{n}", "date": days[n % 50], "time": f"{8 + n % 12:02d}:{n % 60:02d}", "kind": "income" if n % 15 == 4 else "spend", "source": "c1", "name": f"미분류 상대 {n % 15 + 1}", "category": "확인 필요", "item": "", "amount": 3700 * (n % 9 + 1), "group": f"g-미분류 상대 {n % 15 + 1}"}
        for n in range(80)]
    value["plans"] = [{**value["plans"][n % 2], "id": f"m{n + 1}", "title": f"메시지 일정 {n + 1}"} for n in range(5)]
    value["reviews"] = [{**value["reviews"][n % 2], "id": f"p{n + 1}", "name": f"정기 상대 {n + 1}"} for n in range(14)]
    value["reviews"][2]["regular"] = {**value["reviews"][2]["regular"], "before": {"method": "카드 둘"}}
    for n in range(15):
        name = f"미분류 상대 {n + 1}"
        found = [e for e in value["entries"] if e["name"] == name]
        value["reviews"].append({"id": f"g-{name}", "group": f"g-{name}", "name": name, "kind": found[0]["kind"], "entries": [e["id"] for e in found], "ready": n < 12, "category": "", "guess": "",
                                 "reason": "이름만으로는 무엇을 샀는지 알 수 없어요. 산 물건을 적어 주세요." if n < 12 else "", "regular": None})
    return home_sums(value)


# 일정의 줄. 한 줄은 (번호, 제목, 첫날, 마지막 날, 시각, 장소, 주기, 날, 할 일, 프로젝트)이고 값은 모두 지어낸 값이다.
SCHEDULES = [(1, "아침 운동", "2026-11-01", "", "07:30", "", "매일", "", True, ""), (2, "물 마시기", "2026-11-01", "", "13:00", "", "매일", "", True, ""),
             (3, "서류 준비", TODAY, "", "", "", "", "", True, ""), (4, "저녁 모임", TODAY, "", "19:00", "모임 장소", "", "", False, ""),
             (5, "발표 자료 내기", "", "2026-11-23", "", "", "", "", True, "sample"), (6, "그림 수업", "2026-10-01", "2027-02-25", "18:50", "시험 강의실", "매주", "목요일", False, ""),
             (7, "분리수거", "", "", "", "", "매월", "마지막 금요일", True, ""), (8, "짧은 여행", "2026-11-28", "2026-11-30", "", "바닷가", "", "", False, ""),
             (9, "새 모임", "2026-11-26", "", "20:00", "", "매년", "11/26", False, "")]
WEEK = "월화수목금토일"


def home_plan(value: dict) -> dict:
    """`value`에 일정을 고칠 수 있는 서버의 `schedules`를 넣고, 그 줄로 `events`와 `checks`를 다시 만든다. 투자 업무 하나는 번호가 없다."""
    value["schedules"] = [dict(zip(("id", "title", "first", "last", "time", "place", "cycle", "value", "todo", "project"), row)) for row in SCHEDULES]
    value["done"], value["ended"] = [["2026-11-18", 1]], []
    return home_dates(value)


def home_dates(value: dict) -> dict:
    """일정의 줄마다 날짜를 셈해 `events`와 `checks`를 만든다. 한 일(`done`)은 날짜와 번호로 적고, 어제로 끝난 규칙(`ended`)의 지난날은 번호를 `None`으로 쓴다."""
    value["events"], value["checks"] = [{"date": TODAY, "time": "10:30", "title": "[investment] 정기 회의", "place": "회의실", "state": "", "id": None}], []
    for row in value["schedules"] + value["ended"]:
        for day in (dt.date(2026, 11, 1) + dt.timedelta(days=n) for n in range(75)):
            at, week = day.isoformat(), f"{WEEK[day.weekday()]}요일"
            hit = {"": at == (row["last"] if not row["first"] else row["first"]) or bool(row["first"]) and row["first"] <= at <= row["last"], "매일": True, "매주": row["value"] == week,
                   "매월": row["value"] in (f"{day.day}일", f"마지막 {week}" if (day + dt.timedelta(days=7)).month != day.month else ""), "매년": row["value"] == f"{day:%m/%d}"}[row["cycle"]]
            daily = row["cycle"] == "매일" and row["todo"]
            if not hit or row["cycle"] and not row["first"] <= at <= (row["last"] or "9") or daily and at > TODAY:
                continue
            state = "done" if [at, row["id"]] in value["done"] else "missed" if row["todo"] and at < TODAY else "open" if at <= TODAY or row["todo"] and not row["cycle"] else ""
            name = f"[{row['project']}] " * bool(row["project"]) + "[마감] " * (not row["first"] and not row["cycle"]) + row["title"]
            item = {"date": at, "time": row["time"], "title": name, "state": state, "id": None if row in value["ended"] else row["id"]}
            value["checks" if daily else "events"].append(item if daily else item | {"place": row["place"]})
    return value


def home_schedule(kept: dict, asked: dict) -> None:
    """일정 요청 하나를 홈 값에 적는다. 이미 시작한 규칙을 고치거나 지우면 어제로 끝내고, 고친 규칙은 새 번호로 더한다."""
    names = ("title", "first", "last", "time", "place", "cycle", "value", "todo")
    given = {name: asked[name] for name in names if name in asked}
    if set(asked) - {"action", "do", "id", "initData"} - set(given):
        raise ValueError(f"모르는 칸이다: {asked}")
    rows, yesterday = kept["schedules"], (dt.date.fromisoformat(TODAY) - dt.timedelta(days=1)).isoformat()
    fresh = max(row["id"] for row in rows + kept["ended"]) + 1
    old = next((row for row in rows if row["id"] == asked.get("id")), None)
    begun = old and old["cycle"] and old["first"] < TODAY
    row = {"id": fresh, **dict.fromkeys(names, ""), "todo": False, "project": ""} | (old or {}) | given
    if asked["do"] == "add":
        rows.append(row | {"first": row["first"] or TODAY if row["cycle"] else row["first"]})
    elif asked["do"] == "edit" and not (begun and given.keys() - {"last"}):
        old |= given
    else:
        rows.remove(old)
        if begun:
            kept["ended"].append(old | {"last": yesterday})
        if asked["do"] == "edit":
            rows.append(row | {"id": fresh, "first": TODAY})
            kept["done"] = [[day, fresh if id == old["id"] and day >= TODAY else id] for day, id in kept["done"]]
    home_dates(kept)


def home_sums(value: dict) -> dict:
    """거래 목록에서 달과 날짜의 합계(`months`, `days`)를 다시 셈해 `value`에 넣는다. 본인 이체와 카드 대금은 세지 않는다."""
    months, days = {}, {}
    for e in value["entries"]:
        month = months.setdefault(e["date"][:7], {"spend": 0, "income": 0, "kinds": {}})
        if e["kind"] not in ("spend", "income"):
            continue
        month[e["kind"]] += e["amount"]
        days.setdefault(e["date"], {"spend": 0, "income": 0})[e["kind"]] += e["amount"]
        if e["kind"] == "spend":
            kind = month["kinds"].setdefault(e["category"], {"name": e["category"], "amount": 0, "count": 0})
            kind["amount"] += e["amount"]
            kind["count"] += 1
    value["months"] = {name: {"spend": m["spend"], "income": m["income"], "categories": list(m["kinds"].values())} for name, m in months.items()}
    value["days"] = days
    return value


def home_act(kept: dict, body: str) -> dict:
    """`/act`가 돌려주는 홈 값. 결정하거나 분류한 묶음은 `reviews`에서 빼고, 승인한 일정은 일정에 더하고, 체크는 그날 그 일의 상태에, 고른 분류는 묶음의 거래에 모두 적는다. 메모는 읽는 중으로 적는다. 날짜의 메모와 사진, 지운 브리핑, 일정, 식사, 사람, 물음의 답도 서버처럼 적는다."""
    asked = json.loads(body)
    def sort(group, category):
        for e in kept["entries"]:
            if e["group"] == group:
                e["category"] = category
        kept["reviews"] = [one for one in kept["reviews"] if one["group"] != group or one["regular"]]
    if asked["action"] == "alarm":
        for one in kept["alarms"]:
            one["read"] = one["read"] or one["id"] in asked["ids"]
    elif asked["action"] == "review":
        one = next(one for one in kept["reviews"] if one["id"] == asked["id"])
        kept["reviews"].remove(one)
        if asked["decision"] == "approve" and asked["category"]:
            sort(one["group"], asked["category"])
    elif asked["action"] == "plan":
        plan = next(p for p in kept["plans"] if p["id"] == asked["id"])
        kept["plans"].remove(plan)
        if asked["decision"] == "approve":
            kept["events"].append({**{name: plan[name] for name in ("date", "time", "title", "place")}, "state": "open"})
    elif asked["action"] == "check":
        found = next(c for c in kept["checks"] + kept["events"] if (c["date"], c["time"], c["title"]) == (asked["date"], asked["time"], asked["title"]))
        found["state"] = "done" if asked["done"] else "open" if asked["date"] == TODAY else "missed"
        if asked["done"]:
            found["date"] = min(asked["date"], TODAY)     # 앞날의 할 일은 오늘 한 일이 된다
        if "schedules" in kept:
            kept["done"] = [one for one in kept["done"] if one != [asked["date"], found["id"]]] + [[asked["date"], found["id"]]] * asked["done"]
    elif asked["action"] == "memo":
        kept["memos"] = [m for m in kept["memos"] if m["target"] != asked["target"]] + [{"target": asked["target"], "text": asked["text"], "state": "reading", "reply": ""}]
    elif asked["action"] == "note":
        home_note(kept, asked)
    elif asked["action"] == "schedule" and asked["do"] != "check":
        home_schedule(kept, asked)
    elif asked["action"] == "meal":
        home_meal(kept["life"]["meals"], asked)
    elif asked["action"] in ("goal", "schedule"):
        home_goal(kept, asked)
    elif asked["action"] == "page":
        home_page(kept, asked)
    elif asked["action"] == "answer":
        home_answer(kept, asked)
    elif asked["action"] == "person":
        home_person(kept["life"]["people"], asked)
    else:
        sort(asked["group"], asked["category"])
    return home_sums(kept)


def home_note(kept: dict, asked: dict) -> None:
    """날짜의 메모 요청 하나를 홈 값에 적는다. 메모는 날짜마다 하나이고, 시각은 오늘 쓴 메모에만 적는다."""
    note = next((one for one in kept["notes"] if one["id"] == asked["id"]), None)
    if asked["do"] == "add" and not note:
        kept["notes"].append({"id": asked["id"], "day": asked["day"], "time": f"{NOW.astimezone(KST):%H:%M}" if asked["day"] == TODAY else "", "text": asked["text"], "photos": []})
    elif asked["do"] == "edit":
        note["text"] = asked["text"]
    elif asked["do"] == "remove":
        kept["notes"].remove(note)
    elif asked["do"] == "detach":
        note["photos"] = [one for one in note["photos"] if one["id"] != asked["photo"]]
    elif asked["do"] == "attach" and asked["photo"] not in [one["id"] for one in note["photos"]]:
        width, height = Image.open(io.BytesIO(base64.b64decode(asked["data"]))).size
        note["photos"].append({"id": asked["photo"], "width": width, "height": height})


def home_meal(meals: dict, asked: dict) -> None:
    """식사 요청 하나를 홈 값에 적는다. 서버처럼 아홉 칸이 모두 있어야 하고, 술이 있으면 마신 것으로 적으며, 고친 식사는 짐작이 없어진다."""
    meal = next((one for one in meals["list"] if one["id"] == asked["id"]), None)
    if asked["do"] in ("add", "edit"):
        values = {name: asked[name] for name in ("day", "time", "kind", "place", "food", "people", "drank", "drinks")}
        if values["kind"] not in ("out", "delivery", "drink", "home") or values["day"] > TODAY or values["drinks"] and values["drank"] is False or not all(one["kind"] for one in values["drinks"]):
            raise ValueError(f"식사의 값이 틀렸다: {values}")
        values["drank"] = bool(values["drinks"]) or values["drank"]
        if asked["do"] == "edit":
            meal |= values | {"guess": False}
        elif not meal:
            meals["list"].append({"id": asked["id"], **values, "photos": [], "guess": False})
    elif asked["do"] == "remove":
        meals["list"].remove(meal)
    elif asked["do"] == "detach":
        meal["photos"] = [one for one in meal["photos"] if one["id"] != asked["photo"]]
    elif asked["do"] == "attach" and asked["photo"] not in [one["id"] for one in meal["photos"]]:
        width, height = Image.open(io.BytesIO(base64.b64decode(asked["data"]))).size
        meal["photos"].append({"id": asked["photo"], "width": width, "height": height})
    meal_sums(meals)


def home_person(people: dict, asked: dict) -> None:
    """사람 요청 하나를 홈 값에 적는다. 더하는 이름이 만난 적 있는 사람이면 그 사람을 챙기고, 고른 친구의 이름과 생일은 보내지 않은 때만 쓴다. 고칠 때는 보낸 칸만 고친다."""
    names = ("name", "nicks", "relation", "every", "birthday")
    given = {name: asked[name] for name in names if name in asked}
    if set(asked) - {"action", "do", "initData"} - set(given) != {"add": {"friend"} & set(asked), "edit": {"id"}, "care": {"id", "care"}, "remove": {"id"}}[asked["do"]]:
        raise ValueError(f"모르는 칸이다: {asked}")
    held, others = people["list"], people["others"]
    if asked["do"] == "add":
        friend = next(one for one in people["friends"] if one["id"] == asked["friend"]) if "friend" in asked else None
        name = given.get("name") or friend["name"]
        old = next((one for one in others if one["name"] == name), None)
        if old:
            others.remove(old)
        if friend:
            people["friends"].remove(friend)
        held.append({"id": old["id"] if old else 100 + len(held), "name": name, "nicks": [], "relation": "", "every": None, "birthday": friend["birthday"] if friend else "", "met": [old["last"]] if old and old["last"] else [], "next": None} | given)
    else:
        one = next(one for one in held + others if one["id"] == asked["id"])
        if asked["do"] == "edit":
            one |= given
        else:
            held.remove(one)
            if asked["do"] == "care":
                others.append({name: one[name] for name in ("id", "name", "last")})
    people_sums(people)


def home_answer(kept: dict, asked: dict) -> None:
    """물음의 답을 적고 물음을 지운다. 식사 물음에 만나지 않았다고 답하면 첫 식사를 지우고, 술을 말한 답이면 마셨는지도 적는다."""
    one = next(one for one in kept["questions"] if one["id"] == asked["id"])
    if asked["choice"] not in one["choices"] if one["choices"] else not 0 < len(asked["choice"]) <= 20:
        raise ValueError(f"고를 수 없는 답이다: {asked['choice']}")
    kept["questions"].remove(one)
    if one["kind"] != "meal":
        return
    meals = kept["life"]["meals"]
    meal = meals["list"][0]
    meal["guess"] = False
    if "않았어요" in asked["choice"]:
        meals["list"].remove(meal)
    elif "술" in asked["choice"]:
        meal["drank"] = "안 마셨" not in asked["choice"]
    meal_sums(meals)


def home_read(kept: dict) -> dict:
    """읽는 중인 메모를 읽은 홈 값. 메모를 적은 묶음은 `쇼핑`으로 분류한다."""
    for memo in kept["memos"]:
        if memo["state"] == "reading":
            memo |= {"state": "done", "reply": "거래를 쇼핑으로 분류했어요."}
            for e in kept["entries"]:
                if e["group"] == memo["target"]:
                    e["category"] = "쇼핑"
            kept["reviews"] = [one for one in kept["reviews"] if one["id"] != memo["target"]]
    return home_sums(kept)


def _tilt(symbol: str, salt: str) -> float:
    """종목과 세션마다 고정한 등락 비율. -2.5%에서 +2.5% 사이다."""
    return (zlib.crc32(f"{salt}:{symbol}".encode()) % 501 - 250) / 10000


def _prices(stocks: list, n: int, salt: str) -> dict:
    out = {}
    for stock in stocks:
        close = stock["closes"][n] if n < len(stock["closes"]) else None
        out[stock["symbol"]] = None if close is None else round(close * (1 + _tilt(stock["symbol"], salt)), 2)
    return out


POINT = "2026-11-19"
# 시점 이름 → (고정 시각 UTC, 그 시각의 실시간 값). 값은 모두 지어낸 값이다.
MOMENTS = {
    "after": dt.datetime(2026, 11, 19, 1, 0, tzinfo=dt.timezone.utc),
    "futures": dt.datetime(2026, 11, 19, 9, 0, tzinfo=dt.timezone.utc),
    "pre": dt.datetime(2026, 11, 19, 13, 30, tzinfo=dt.timezone.utc),
    "regular": NOW,
    "closed": dt.datetime(2026, 11, 19, 22, 0, tzinfo=dt.timezone.utc),
}


def live(data_root: Path, moment: str = "regular") -> dict:
    """`invest-live`의 값. 지도의 마지막 날짜(`PREVIOUS`) 종가에 고정 비율을 곱한 체결가로 `moment` 시점까지 쌓인 날짜 지점 `POINT`의 값을 만든다.

    `after`는 애프터마켓만, `futures`는 선물 창(나스닥만 `basis: futures`), `pre`는 프리마켓, `regular`는 정규장 진행 중(`phase: regular`, 진행 봉 `ohlc`),
    `closed`는 장 마감 뒤(마지막 봉)다. 지수 값 `index`는 지어낸 값이고 `loaded`는 그 시각 직전이다."""
    board = json.loads((data_root / "r" / "market.json").read_text(encoding="utf-8"))["map"]
    at = MOMENTS[moment]
    ny = lambda t: t.astimezone(NEW_YORK).strftime("%Y-%m-%dT%H:%M:00-05:00")
    premarket, afterhours = {}, {}
    for index, found in board.items():
        n = found["dates"].index(PREVIOUS)
        after = {"time": f"{PREVIOUS}T19:50:00-05:00", "ratio": round(1 + _tilt(index, "after"), 6), "stocks": _prices(found["stocks"], n, "after"), "point": POINT}
        if moment == "futures" and index == "nasdaq":
            after.update(basis="futures", futures_time=ny(at))
        pre = {"time": f"{POINT}T09:20:00-05:00", "ratio": round(1 + _tilt(index, "pre"), 6), "stocks": _prices(found["stocks"], n, "pre"), "session": PREVIOUS, "phase": "pre", "point": POINT}
        r = round(1 + _tilt(index, "regular"), 6)
        regular = {"time": ny(at if moment == "regular" else dt.datetime(2026, 11, 19, 21, 0, tzinfo=dt.timezone.utc)), "ratio": r,
                   "stocks": _prices(found["stocks"], n, "regular"), "session": PREVIOUS, "phase": "regular", "point": POINT,
                   "ohlc": {"open": round(r - .004, 6), "high": round(r + .006, 6), "low": round(r - .009, 6), "close": r}, "pre": pre}
        if moment in ("after", "futures"):
            afterhours[index] = {PREVIOUS: after}
        elif moment == "pre":
            premarket[index] = {POINT: pre}
        else:
            premarket[index] = {POINT: regular}
    ndx = {"^NDX": 21000.0, "^NBI": 4500.0, "CL=F": 61.25}
    loaded = (at - dt.timedelta(minutes=2)).astimezone(KST).strftime("%Y-%m-%dT%H:%M:00+09:00")
    index_values = {sym: {"price": price, "time": loaded, "loaded": loaded} for sym, price in ndx.items()}
    progress = {"date": POINT, "indexes": {index: {"step": 1, "since": f"{TODAY}T23:40:00+09:00"} for index in board}, "plan": [0, 20, 60, 120]}
    return {"premarket": premarket, "afterhours": afterhours, "progress": progress, "index": index_values}


NEWS_URL = "https://invest-news.wonwooshik.workers.dev"
# 종목 뉴스 SAMPLE 기사. (회차, 지수, 종목, 제목, 머리 줄)이고 값은 모두 지어낸 값이다. 회차 시작 시각은 `NOW`(11/19 23:45 KST) 앞이다.
# 최신 회차(11/19 18:00)에는 나스닥 기사가 일곱 편이고 바이오 기사는 없다. NVDA를 단 기사는 서른한 편이다.
NEWS = [
    ("2026-11-19-18", "nasdaq", ["NVDA"], "엔비디아, 차세대 AI 칩 출하를 한 분기 앞당겨", "공급망 점검에서 첫 물량이 12월에 나간다고 확인…데이터센터 주문 늘어"),
    ("2026-11-19-18", "nasdaq", ["AAPL", "MSFT"], "애플과 마이크로소프트, 기업용 AI 비서 제휴 넓혀", "두 회사가 업무용 서비스에서 같은 모델을 쓴다"),
    ("2026-11-19-06", "nasdaq", ["NVDA"], "엔비디아 주가, 실적 발표 다음 날 3% 내려", "매출은 예상을 넘었지만 다음 분기 이익률 전망이 낮았다"),
    ("2026-11-18-18", "nasdaq", ["TSLA"], "테슬라, 유럽 판매가 석 달 만에 늘어", "보급형 모델이 나온 뒤 10월 등록 대수가 앞 달보다 많았다"),
    ("2026-11-18-06", "nasdaq", ["NVDA"], "엔비디아, 3분기 매출이 시장 예상을 웃돌아", "데이터센터 매출이 한 해 전보다 크게 늘었다"),
    ("2026-11-17-06", "nasdaq", ["AMD"], "AMD, 데이터센터 칩 새 고객 확보", "클라우드 기업 한 곳이 내년 물량을 주문했다"),
    ("2026-11-16-18", "nasdaq", ["NVDA"], "엔비디아 실적 발표를 앞두고 옵션 거래 늘어", "실적 발표 주간의 주가 변동 기대가 커졌다"),
    ("2026-11-15-06", "nasdaq", ["META"], "메타, 내년 데이터센터 투자 계획 늘려", "AI 연산 설비에 쓰는 돈이 올해보다 많아진다"),
    ("2026-11-13-06", "nasdaq", ["NVDA"], "엔비디아, 중동 데이터센터에 칩 공급 계약", "두 해에 걸쳐 칩을 나눠 공급한다"),
    ("2026-11-12-06", "nasdaq", ["NVDA"], "엔비디아, 새 네트워크 장비 공개", "데이터센터 서버 사이 연결 속도를 두 배로 높였다"),
    ("2026-11-10-18", "nasdaq", ["NVDA"], "엔비디아 공급사 주가가 함께 올라", "메모리와 기판 업체의 주문이 늘었다"),
    ("2026-11-09-06", "nasdaq", ["NVDA"], "엔비디아, 자율주행 플랫폼 협력사 늘려", "완성차 업체 두 곳이 새로 합류했다"),
    ("2026-11-06-18", "nasdaq", ["NVDA"], "엔비디아, 연례 개발자 행사 일정 공개", "행사는 내년 3월에 열린다"),
    ("2026-11-05-06", "nasdaq", ["NVDA"], "엔비디아, 소프트웨어 구독 가격 올려", "기업용 AI 도구 구독료가 내년부터 오른다"),
    ("2026-11-03-18", "nasdaq", ["NVDA"], "엔비디아, 유럽 연구소 세워", "현지 대학과 AI 연구를 함께 한다"),
    ("2026-11-19-06", "biotech", ["AMGN"], "암젠, 비만 치료제 3상 결과 발표일 확정", "다음 달 학회에서 결과를 낸다"),
    ("2026-11-18-18", "biotech", ["GILD", "VRTX"], "길리어드와 버텍스, 약가 협상 대상에 올라", "두 회사의 대표 약이 내년 협상 목록에 들었다"),
    ("2026-11-17-18", "biotech", ["REGN"], "리제네론, 안과 치료제 처방 줄어", "경쟁 약이 나온 뒤 석 달째 처방이 줄었다"),
    ("2026-11-19-18", "nasdaq", ["TSLA"], "테슬라, 자율주행 택시 운행 지역을 두 도시 늘려", "새 지역은 다음 달부터 유료로 운행한다"),
    ("2026-11-19-18", "nasdaq", ["AMD"], "AMD, 새 AI 가속기 출하 시작", "첫 물량은 클라우드 기업 두 곳에 간다"),
    ("2026-11-19-18", "nasdaq", ["AMD"], "AMD, 서버 칩 가격을 올려", "내년 1분기 주문부터 새 가격을 쓴다"),
    ("2026-11-19-18", "nasdaq", ["META"], "메타, 스마트 안경 새 모델 공개", "카메라와 화면을 넣은 모델이 내년에 나온다"),
    ("2026-11-19-18", "nasdaq", ["INTC"], "인텔, 파운드리 고객 한 곳 더 확보", "2나노급 공정으로 칩을 만든다"),
]
# 종목 상세 주요 뉴스 절의 장 넘기기와 번호 줄을 시험하는 NVDA의 10월 기사 스무 편.
NEWS += [(f"2026-10-{day:02d}-06", "nasdaq", ["NVDA"], f"엔비디아 10월 {day}일 SAMPLE 기사", f"10월 {day}일 SAMPLE 요약이다") for day in range(20, 0, -1)]
# 최신 회차의 종목별 회차 구간 변동률(%). INTC는 값을 받지 못한 종목이다.
NEWS_MOVES = {"NVDA": 4.1, "AAPL": 1.2, "MSFT": 0.9, "TSLA": 6.5, "AMD": 3.0, "META": 0.8}
# 뉴스 Worker 지수 목록 한 장의 기사 수.
NEWS_PAGE = 10
# 뉴스 Worker에 등록한 최신 회차. SAMPLE 기사의 가장 늦은 회차다.
NEWS_ROUND = max(name for name, *_ in NEWS)
NEWS_CARD = {"issue": 1, "after": 2, "name": "차세대 칩 분기 출하 물량", "asof": "SAMPLE · 11/19", "value": "55", "unit": "만 개",
             "figure": {"type": "bars", "items": [], "groups": [["2분기", [[30, "30만 개"]]], ["3분기", [[42, "42만 개"]]], ["4분기 예상", [[55, "55만 개"]]]],
                        "min": 0, "max": 55},
             "state": ["앞 분기보다 31% 많다", "#ffffff"], "caption": "4분기 예상 출하 물량은 회사가 밝힌 공급 계획에서 셈했다."}

NEWS_TERM = {"id": "guidance", "term": "가이던스", "desc": "기업이 직접 내놓은 다음 분기나 한 해의 실적 전망치다."}
# 첫 기사의 소제목 세 줄. 첫 줄은 그 기사의 머리 줄과 같다. 나머지 기사는 소제목 줄 없이 올린 기사처럼 빈 목록이다.
NEWS_SUBHEADS = [NEWS[0][4], "공급사의 기판 수율이 목표를 넘어 출하를 앞당겼다", "주가는 발표 뒤 시간외 거래에서 2% 올랐다"]


def _news_body(title: str, rich: bool) -> str:
    """SAMPLE 기사 본문 HTML. `rich`면 build.py `issue_articles`가 만드는 조각처럼 소제목 두 개, 이슈 그래프 카드 하나, 단어표 용어 하나를 둔다."""
    lead = f"<p>{html.escape(title)}. 이 문단은 리드다. 회사가 밝힌 내용과 시장의 반응을 두 문장으로 쓴다.</p>"
    if not rich:
        return lead + "\n<p>둘째 문단은 사실의 배경을 쓴다. 숫자는 모두 지어낸 값이다.</p>"
    card = html.escape(json.dumps(NEWS_CARD, ensure_ascii=False))
    term = f'<button class="term" type="button" data-term="{NEWS_TERM["term"]}" data-desc="{NEWS_TERM["desc"]}">가이던스</button>'
    return "\n".join([
        lead,
        "<p>회사는 4분기 출하 물량이 55만 개라고 밝혔다. 3분기 42만 개보다 31% 많다.</p>",
        f'<figure class="issue-chart" data-card="{card}"></figure>',
        "<p>출하를 앞당긴 이유는 공급사의 생산 수율이 오른 데 있다.</p>",
        "<p>경쟁사 AMD와 인텔도 주문을 늘렸다. 인텔리전스 사업과 애플리케이션 시장은 영향을 받지 않았고, 엔비디아는 같은 날 다른 계약도 밝혔다.</p>",
        "<h5>공급사 수율이 오른 덕분</h5>",
        "<p>기판 공급사는 지난달 새 공정의 수율이 목표를 넘었다고 밝혔다.</p>",
        f"<p>회사는 다음 분기 매출 {term}를 바꾸지 않았다.</p>",
        "<h5>주가는 장 마감 뒤 올라</h5>",
        "<p>발표 뒤 시간외 거래에서 주가가 2% 올랐다.</p>",
        "<p>시장은 다음 달 고객 행사에서 나올 주문 규모를 기다린다.</p>",
    ])


def news() -> list[dict]:
    """SAMPLE 기사마다 뉴스 Worker `GET /articles/{ID}`가 돌려주는 값과 회차 시작 시각(`start`). ID는 `{회차}-{지수}-1-{회차 안 순번}`이다.
    첫 기사만 소제목 세 줄(`NEWS_SUBHEADS`)이 있다.
    그림 이름은 `sample-{첫 종목}-{순번}.webp`이고, `news_answer`가 리포트 자료의 `r/stocks/{종목}-{순번}.webp`로 답한다.
    기사마다 그림이 한 장이다."""
    out, seen = [], {}
    for n, (name, index, tickers, title, headline) in enumerate(NEWS):
        seen[(name, index)] = seen.get((name, index), 0) + 1
        time = f"{name[:10]}T{name[11:]}:00:00+09:00"
        images = [{"url": f"{NEWS_URL}/images/sample-{tickers[0]}-1.webp", "caption": f"{title} 관련 SAMPLE 그림"}]
        moves = {ticker: NEWS_MOVES[ticker] for ticker in tickers if ticker in NEWS_MOVES} if name == NEWS_ROUND else {}
        out.append({"id": f"{name}-{index}-1-{seen[(name, index)]}", "round": name, "time": time, "start": dt.datetime.fromisoformat(time), "moves": moves,
                    "indices": [index], "tickers": tickers, "title": title, "subheads": NEWS_SUBHEADS if n == 0 else [], "headline": headline,
                    "html": _news_body(title, n == 0),
                    "images": images, "charts": [NEWS_CARD] if n == 0 else [], "terms": [NEWS_TERM] if n == 0 else [], "sources": [{"url": f"https://example.com/news/{n}", "time": time}],
                    "previous": None})
    return out


# 급등락 사유 SAMPLE. 회차 이름과 (종목, 등락, 초과 등락, 구간 첫 체결가, 방향, 기준, 지수)로 `GET /moves` 응답을 만든다. 값은 모두 지어낸 값이다.
# NVDA는 최신 회차(11/19 18:00)에 오른 종목이고 구간 첫 체결가 140.00 대비 등락이 +6.00%이므로, 지금 체결가가 143.20(+2.29%)이면 절반(+3%) 아래, 146.00(+4.29%)이면 절반 위다.
# META는 장중에만 크게 내렸다가 돌아온 종목(`peak`)이고, AMGN은 바이오 종목이다. AMD는 사유가 없는 종목이다.
# MSFT는 지도 시험이 더하는 사유이고, 구간 첫 체결가 485.00 대비 +6.00% 오른 사유라 지도의 애프터장 체결가 495.00(+2.06%)이면 절반 아래다.
MOVE_LINES = {
    "NVDA": ["엔비디아 주가가 회차 동안 6.00% 올라 나스닥 20종목 중앙값보다 4.10% 더 올랐다.", "차세대 AI 칩 출하를 한 분기 앞당긴다는 보도가 나온 뒤 매수가 몰렸다.",
             "같은 날 메모리와 기판 공급사 주가도 함께 올랐다."],
    "META": ["메타 주가가 장중 한때 나스닥 20종목 중앙값보다 5.40% 더 내렸다.", "보도로 확인된 사유가 없다."],
    "MSFT": ["마이크로소프트 주가가 회차 동안 6.00% 올라 나스닥 20종목 중앙값보다 4.20% 더 올랐다.", "클라우드 계약 두 건을 새로 맺었다는 보도가 나왔다."],
    "AMGN": ["암젠 주가가 회차 동안 4.20% 올라 바이오 20종목 중앙값보다 3.60% 더 올랐다.", "비만 치료제 3상 결과 발표일을 확정했다는 보도가 나왔다."],
}


def move(round_name: str, ticker: str, change: float, excess: float, first: float, direction: str, basis: str, index: str) -> dict:
    """뉴스 Worker `GET /moves?ticker=`가 돌려주는 사유 한 묶음."""
    return {"id": f"{round_name}-{ticker}-m", "round": round_name, "time": f"{round_name[:10]}T{round_name[11:]}:00:00+09:00", "tickers": [ticker],
            "lines": MOVE_LINES[ticker], "sources": [f"https://example.com/move/{ticker}"],
            "values": {ticker: {"index": index, "change": change, "excess": excess, "high": max(change, 0.0), "low": min(change, 0.0), "first": first,
                                "direction": direction, "basis": basis}}}


def moves() -> dict:
    """종목마다 가장 늦은 급등락 사유. 사유가 없는 종목은 키가 없다."""
    return {"NVDA": move(NEWS_ROUND, "NVDA", 6.0, 4.1, 140.0, "up", "close", "nasdaq"),
            "META": move(NEWS_ROUND, "META", -1.2, -2.3, 600.0, "down", "peak", "nasdaq"),
            "AMGN": move(NEWS_ROUND, "AMGN", 4.2, 3.6, 420.0, "up", "close", "biotech")}


def news_answer(data_root: Path, path: str, params: dict, reasons: dict | None = None) -> tuple[int, bytes, str]:
    """뉴스 Worker 공개 읽기의 (응답 코드, 본문, 형식). 급등락 사유는 `reasons`(없으면 `moves()`)에서 그 종목의 사유를, 없으면 null을 준다.
    지수 단위 사유는 `reasons`의 가장 늦은 회차를 최신 회차로 보고, 종목마다 사유의 값 가운데 지수가 그 지수인 종목의 값을 그 사유의 회차 시작 시각과 함께 준다. 지수 목록은 `worker/news.js`처럼 모든 회차의 지수 기사를 늦은 회차부터, 같은 회차 안에서는
    첫 종목의 변동률이 큰 기사부터, 같으면 ID 순으로, 변동률이 없는 기사는 그 회차의 맨 뒤에 놓고 `page`번째 장의 `NEWS_PAGE`편을 준다. 종목 목록은 그 종목을 단 최신 기사 `limit`편을
    회차 시작 시각이 늦은 기사부터, 같으면 ID 순으로 준다."""
    articles = sorted(news(), key=lambda a: (-a["start"].timestamp(), a["id"]))
    reply = lambda value: (200, json.dumps(value, ensure_ascii=False).encode(), "application/json")
    entry = lambda a: {"id": a["id"], "round": a["round"], "time": a["time"], "tickers": a["tickers"], "title": a["title"],
                       "headline": a["headline"], "image": a["images"][0]["url"] if a["images"] else None, "move": a["moves"].get(a["tickers"][0])}
    if path == "list" and "index" in params:
        page = int(params.get("page", ["1"])[0])
        found = sorted((a for a in articles if params["index"][0] in a["indices"]),
                       key=lambda a: (-a["start"].timestamp(), -a["moves"].get(a["tickers"][0], -1), a["id"]))
        return reply({"round": NEWS_ROUND, "time": f"{NEWS_ROUND[:10]}T{NEWS_ROUND[11:]}:00:00+09:00", "total": len(found), "page": page, "size": NEWS_PAGE,
                      "articles": [entry(a) for a in found[(page - 1) * NEWS_PAGE:page * NEWS_PAGE]]})
    if path == "list" and "ticker" in params:
        return reply({"articles": [entry(a) for a in articles if params["ticker"][0] in a["tickers"]][:int(params["limit"][0])]})
    if path == "moves" and "index" in params:
        found = list((moves() if reasons is None else reasons).values())
        latest = max((reason["round"] for reason in found), default=NEWS_ROUND)
        tickers = {ticker: {key: value[key] for key in ("change", "excess", "first", "direction", "basis")} | {"id": reason["id"], "time": reason["time"]}
                   for reason in found for ticker, value in reason["values"].items() if value["index"] == params["index"][0]}
        return reply({"round": latest, "time": f"{latest[:10]}T{latest[11:]}:00:00+09:00", "tickers": tickers})
    if path == "moves":
        return reply((moves() if reasons is None else reasons).get(params["ticker"][0]))
    if path.startswith("articles/"):
        found = next((a for a in articles if a["id"] == path[len("articles/"):]), None)
        return reply({k: v for k, v in found.items() if k not in ("start", "moves")}) if found else (404, b"", "application/json")
    image = re.fullmatch(r"images/sample-([A-Z.]+)-(\d+)\.webp", path)
    source = data_root / "r" / "stocks" / f"{image.group(1)}-{image.group(2)}.webp" if image else None
    if source and source.is_file():
        return 200, source.read_bytes(), "image/webp"
    return 404, b"", "application/json"


HISTORY_RE = re.compile(r'\s*<template class="issue-history">(.*?)</template>\s*', re.DOTALL)
SECTION_RE = re.compile(r'<section data-day="([^"]*)" data-title="([^"]*)">(.*?)</section>(?=<section data-day=|$)', re.DOTALL)
CARDS_RE = re.compile(r'<script type="application/json" id="cards">(.*?)</script>\n?', re.DOTALL)


def split(data_root: Path, overlay: dict) -> dict:
    """`r/*/report.html`(`overlay`에 있으면 그 바이트)의 `issue-history` 템플릿과 `#cards` 조각을 build.py처럼 `r/{키}/history.json`·`cards.json`으로 빼고,
    `r/index.json`의 목록 항목에 쓴 JSON의 이름을 `parts`로 적은 `{경로: 바이트}`를 돌려준다. 템플릿의 이슈 `id`는 그 앞 마지막 이슈 제목의 `data-issue`다."""
    out = dict(overlay)
    entries = json.loads(out.get("r/index.json") or (data_root / "r" / "index.json").read_bytes())
    for key in entries:
        path = f"r/{key}/report.html"
        found = data_root / path
        if path not in out and not found.is_file():
            continue
        body = (out.get(path) or found.read_bytes()).decode("utf-8")
        history = {}
        for match in HISTORY_RE.finditer(body):
            issue = re.findall(r'<h3[^>]*data-issue="([^"]*)"', body[:match.start()])[-1]
            history[html.unescape(issue)] = [{"day": day, "title": html.unescape(title), "html": chunk}
                                             for day, title, chunk in SECTION_RE.findall(match.group(1))]
        cards = CARDS_RE.search(body)
        values = {"history": history, "cards": json.loads(cards.group(1)) if cards else None}
        parts = [name for name, value in values.items() if value]
        if not parts:
            continue
        out[path] = CARDS_RE.sub("", HISTORY_RE.sub("\n", body)).encode()
        for name in parts:
            out[f"r/{key}/{name}.json"] = (json.dumps(values[name], ensure_ascii=False) + "\n").encode()
        entries[key]["parts"] = parts
    # 다시 만든 자료의 `updated`는 다시 만든 시각이라 `NOW`보다 늦을 수 있다. 머리 상자 시각이 리포트 날짜 0시보다 하루 넘게 늦은 값으로 나오지 않도록 `written`으로 되돌린다.
    cap = NOW.astimezone(KST).strftime("%Y-%m-%d %H:%M")
    for entry in entries.values():
        if entry.get("updated", "") > cap:
            entry["updated"] = entry["written"]
    out["r/index.json"] = (json.dumps(entries, ensure_ascii=False, indent=1) + "\n").encode()
    return out
