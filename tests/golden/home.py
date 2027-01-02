"""미니 앱의 홈, 목표, 라이프 페이지를 시험한다. 화면 응답은 `capture.py`의 가짜 서버를 그대로 쓰고, 홈 값은 `fixtures.home()`이 지어낸 값이다.

    python3 tests/golden/home.py --ref /path/to/built --shots ~/data/invest-reports/golden/home

- 본인 화면에는 홈·목표·라이프·자산·시장이 이 순서로 있고 홈이 먼저 열린다. 본인이 아닌 화면은 바로가기 줄 없이 시장 페이지만 열고, 홈 조각과 목표 조각, 라이프 조각을 받지 않으며, 기기와 화면에 홈 값이 남지 않는다.
- 자산 페이지의 내 자산은 총자산이다. 항목은 접혀 있고, 자세히 보기를 누르면 펼친다. 총자산은 은행 잔고, 증권 평가액, 증권 현금의 합이고, 항목마다 세부 금액의 합이 그 항목의 금액이다. 카드 사용액 빼기는 카드 미결제액만큼 총자산을 줄이고 그 항목을 흐리게 하며 다시 열어도 남는다. 계좌 요약이나 홈 값을 받지 못하면 합계 대신 그 사실을 쓰고 받은 쪽의 항목만 쓴다. 은행·카드 알림은 내 자산 아래에 있다.
- 지수 단추와 화면 위에 붙는 시세는 시장 페이지에만 있다.
- 머리 상자의 알림 단추는 알림 화면을 연다. 본인에게는 알림과 제안, 설정 세 탭이 있고, 알림 탭은 은행·카드 알림과 두 지수의 투자 알림을 한 목록에 쓴다. 누르면 거래 상세 내역 화면이나 투자 거래 내역 화면을 연다. 자산 페이지에는 투자 알림을 두지 않는다. 누른 알림은 흐려지고, 읽지 않은 알림이 있는 동안 알림 단추에 빨간 점이 있다. 본인이 아니면 알림 설정만 있다.
- 홈 화면 앱은 등록 코드와 passkey로 등록하고 하루에 한 번 Face ID로 연다. 로그인하기 전에는 본인 화면의 값을 부르지 않는다. 알림 설정에서 푸시를 켜고 시험 알림을 부탁한다.
- 본인 화면의 머리 상자는 알림 단추 왼쪽에 연결 단추를 두고, 이름과 시세, 지수 단추와 겹치지 않는다. 누르면 연결된 서버 화면을 연다. 화면은 정상인 항목의 수와 확인할 연결을 쓰고, 묶음을 누르면 항목을 펼친다. 받은 값은 기기에 남지 않는다. 받지 못하면 이유와 다시 시도 단추를 쓰고, 본인이 아니면 단추도 값도 없다.
- 머리 상자의 별 단추는 대화 화면을 연다. 음성 모드는 마이크로 듣고, 답을 문장 순서대로 재생하고, 띄운 화면을 옆으로 넘긴다. 글 모드는 지난 말과 그 말의 화면을 보이고 글로 묻는다. 오른쪽으로 밀면 대화의 목록이 있는 사이드바가 열리고, 고른 대화나 새 대화로 바뀐다. 두 모드는 같은 대화를 쓰고, 말과 화면은 기기에 남지 않는다. 연결이 끊기면 같은 번호로 다시 보내고, 화면을 떠나거나 가리면 마이크를 끈다.
- 거래 상자는 화면의 60%를 넘지 않고, 띄운 동안 뒤의 페이지는 움직이지 않는다.
- 자산 페이지의 그림은 범위 단추로 총자산(총자산 변화, 항목별 지출, 지난달 비교)과 지수(누적 수익률, 초과 수익률, 배율)를 고르고, 고른 범위는 다시 열어도 남는다. 지수색은 그 범위를 따른다.
- 거래 상세 내역 단추는 지출 그림이 쓰던 기간의 거래를 열고, 그림에서 항목을 고르면 그 항목의 거래만 연다. 뒤로 가면 자산 페이지로 돌아온다. 마지막 절의 정기 지출 항목은 어느 달에서나 같다.
- 상세 보유 종목은 나스닥, 바이오, 지수 밖 종목을 차례로 쓴다. 투자 거래 내역 화면은 두 지수의 주문 요청과 거래를 함께 쓰고, 승인과 취소는 지수마다 따로 받는다.
- 홈 서버가 500·503·504를 답하면 이유와 다시 시도 단추를 쓰고, 답을 되찾으면 홈을 그린다. 그린 뒤에 끊기면 그린 값 위에 그 사실과 값의 시각을 쓴다.
- 홈의 달력은 주를 넘긴다. 누른 날짜의 체크리스트와 일정을 시각 순서로 쓴다. 거래 절은 누른 날짜의 거래와 거래 예정만 보인다.
- 사용자가 답할 것은 모두 알림 화면의 제안 탭에 카드로 둔다. 물음, 일정 제안, 확인할 거래 순서이고, 탭 이름 옆에 답할 일의 수를 쓴다. 고를 답이 없는 물음은 글로 답한다. 적고 있던 답은 새 값을 받아도 남는다. 보지 않은 제안이 있으면 알림 단추에 빨간 점이 붙는다.
- 홈, 목표, 라이프, 자산의 맨 위에는 요약 카드를 둔다. 제목 줄을 누르면 카드가 페이지 이름 옆 점으로 줄어들고, 점을 누르면 카드가 다시 나온다. 접은 상태는 다시 열어도 남고, 접은 뒤 새 글을 받으면 점이 밝아진다. 글이 없으면 카드도 점도 없다.
- 고른 날짜의 할 일 아래에 날짜마다 하나인 메모를 둔다. 글과 사진을 보이고, 제목 오른쪽의 연필 단추로 쓰고 고친다. 아이폰에서 받은 사진 아래에는 찍은 시각과 장소를 쓴다. 사진은 칸이 화면에 보일 때 한 번만 받고 기기에 남기지 않으며, 누르면 크게 본다. 메모 상자는 사진을 방향에 맞게 긴 변 1600px 이하로 줄여 위치 정보 없이 한 장씩 보낸다. 일부만 보냈으면 남은 사진만 다시 보내고, 홈을 다시 그려도 쓰던 글이 남고, 자판이 올라와도 글 칸과 단추가 보인다.
- 홈 값에 `schedules`가 있으면 일정 제목 오른쪽의 더하기 단추와 일정의 글씨가 일정 상자를 연다. 하루, 기간, 마감, 되풀이 일정을 더하고, 바꾼 칸만 보내 고치고, 한 번 물은 뒤 지운다. 이미 시작한 규칙을 고치면 답으로 받은 새 번호를 쓴다. 적지 못하면 상자와 적던 값이 남고 이유를 쓴다. `schedules`가 없으면 더하기 단추도 고치기도 없다.
- 고른 날짜의 제목과 할 일 사이에 날씨 블록을 둔다. 오늘은 현재 날씨를, 앞날은 예보를 쓰고, 지난 날짜와 날씨 값이 없을 때는 두지 않는다. 배경은 해 뜨고 지는 시각으로 나눈 시간대 다섯과 날씨 종류 일곱을 따른다. 흰 글씨와 배경의 대비는 4.5:1을 넘는다. 새 값을 받아도 배경의 움직임은 끊기지 않고, 다른 페이지를 보거나 미니 앱을 떠나면 멈춘다.
- 거래 상세 내역 화면의 달력 단추는 거래 내역 화면과 같은 달력 상자를 연다. 하루나 기간, 한 달 전체를 고르면 합계와 거래를 그 기간으로 셈한다. 거래가 없는 달은 빈 안내를 쓴다.
- 확인할 거래를 누르면 거래 상자가 거래, 제안과 이유, 분류, 메모를 보인다. 자료가 실제 규모여도 앞의 몇 건만 보인다.
- 제안의 승인과 거절, 분류 고르기, 메모는 `/act`에 정한 본문을 보내고 바뀐 홈 값으로 다시 그린다. `/act`의 답을 받지 못하면 홈 값을 다시 받는다. 두 주소 모두 추가 헤더를 붙이지 않는다.
- 홈의 라이프 절은 어젯밤 수면, 이번 주 운동, 이번 주 술을 쓰고, 칸을 누르면 라이프 페이지를 연다. 라이프 페이지는 맨 위에 라이프 요약과 제안을 두고, 몸 상태의 갈래, 수면의 단계와 2주의 밤, 운동의 값과 기록을 보이고, 기록이 없는 밤과 날은 비운다. 몸 상태의 갈래는 단추를 누르거나 옆으로 밀어 넘긴다. 두 페이지는 홈 값을 한 번만 받는다.
- 라이프 페이지의 식사와 술 절은 이번 주 술 마신 날수와 요일, 최근 식사 다섯 개를 보인다. 식사 상자에서 적고 고치고 지운 값은 `meal`로 보낸다. 상자는 메모 상자처럼 일부만 보냈으면 남은 것만 다시 보내고, 저장하지 않고 닫을 때 묻는다. 식사와 사람, 사진은 기기에 남지 않는다.
- 라이프 페이지의 사람 절은 챙기는 사람 다섯 명의 이름, 마지막으로 만난 날, 가장 가까운 약속이나 생일을 보인다. 정한 간격보다 오래 만나지 못한 사람에는 배지를 단다. 사람 상자는 카카오톡 친구와 만난 적 있는 사람을 이름으로 찾아 고르거나 적은 이름을 그대로 쓰고, 채운 칸이나 바꾼 칸만 보낸다. 홈의 라이프 절에는 가장 가까운 생일이나 약속 한 칸을 둔다. `people`이 없는 홈 값에는 두 곳 모두 없다. 사람과 친구는 기기에 남지 않는다.
- 걸리는 시간을 아는 일정 아래에는 나갈 시각을 쓰고, 누르면 카카오맵을 연다. 일정이 시작하면 사라진다.
- 목표 페이지는 이름 탭으로 쪽을 넘긴다. 첫 쪽은 이번 주에 할 일과 목표마다의 한 줄을, 목표의 쪽은 지표의 그림과 숫자, 지난 기록, 할 일, 문서를 보인다.
- 문서 화면은 부품을 그리고, 자리의 장소를 바꾸면 그 자리를 쓰는 문서가 모두 바뀐다. 고칠 곳과 말을 고르면 대화를 열어 그 말을 한 번 보낸다. 할 일의 체크는 `schedule`로, 적은 값과 마침, 그만둠, 지우기는 `goal`로 보내고, 서버가 처리하지 못하면 누르기 전으로 돌린다. 홈의 목표 절은 진행 중인 목표를 세 개까지 쓰고, 누르면 그 목표를 펼친다. 홈 값에 `goals`가 없으면 목표 단추와 절이 없고, 빈 배열이면 단추만 있다.
- 폭 360px와 390px에서 가로로 넘치는 요소, 접힌 단추 글씨, 잘린 금액이 없다.
"""
import argparse
import base64
import datetime as dt
import io
import json
import re
import shutil
import sys
import tempfile
import wave
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

import capture
import fixtures
import runtime

PAGES = ["홈", "목표", "라이프", "자산", "시장"]
# 홈 값에 `goals`가 있는지 아직 모르는 기기의 탭.
WITHOUT_GOALS = [name for name in PAGES if name != "목표"]
# 폭을 넘친 요소, 두 줄로 접힌 단추·금액·절 제목·배지, 상자보다 넓은 글씨. 옆으로 넘기는 달력은 보고 있는 달만 보고, 옆으로 미는 막대와 사진, 상자 안에서 잘라 쓰는 날씨 배경은 보지 않는다.
LAYOUT = """() => { const wide = innerWidth, bad = [], page = document.querySelector(".page:is(.home, .goals, .life, .asset):not(.off), .ledger, .workout, .doc-page, .links-page, .chat-page, .alerts-page .offers");
  if (scroller.scrollWidth > wide) bad.push("문서 폭 " + scroller.scrollWidth);
  for (const node of [...page.querySelectorAll("*"), ...document.querySelectorAll("nav.jump *")]) {
    const box = node.getBoundingClientRect(); if (!box.width || node.closest("svg")) continue;
    const slide = node.closest(".slide"); if (slide && Math.abs(slide.getBoundingClientRect().left - slide.parentNode.getBoundingClientRect().left) > 2) continue;
    if (node.matches(".track, .slide") || node.closest(".bars > *, .photos > *, .shelf-tags > *, .sky, .name-tabs, .days-line, .map")) continue;
    if (box.left < -0.5 || box.right > wide + 0.5) bad.push(node.className + " 밖으로 " + Math.round(box.right));
    if (node.matches("button:not(.kind), .asset-item > :last-child *, h2, h4, .cycle, .badge, .day, .home-sum b") && !node.children.length && node.textContent.trim()) {
      const range = document.createRange(); range.selectNodeContents(node);
      const lines = new Set([...range.getClientRects()].map((r) => Math.round(r.top)));
      if (lines.size > 1) bad.push("접힘 " + node.textContent);
      if (range.getBoundingClientRect().width > box.width + 1.5) bad.push("잘림 " + node.textContent);
    } }
  return [...new Set(bad)]; }"""


def tight(server):
    """미납·잔고 부족 알림, 아홉 자리 금액, 긴 이름을 넣은 홈 값."""
    value = server.home
    value["notices"] = [{"id": "n-unpaid", "kind": "unpaid", "text": "카드 하나 대금 498,200원이 결제일에 다 빠져나가지 않았어요. 남은 금액은 120,000원이에요.", "date": "2026-11-16", "at": "2026-11-17T00:03:12+09:00"},
                        {"id": "n-short", "kind": "short", "text": "11월 25일 카드 하나 대금보다 생활비 통장 잔고가 적어요.", "date": "2026-11-25", "at": "2026-11-20T09:13:05+09:00"},
                        {"id": "n-stale", "kind": "stale", "text": "카드 하나의 값이 사흘 넘게 들어오지 않았어요.", "date": "2026-11-12", "at": "2026-11-20T00:03:09+09:00"}]
    value["alarms"] = [fixtures.alarm("ask:7", "ask", "식사 기록", "이 식당에서 먹었나요?", "alerts=offers", "2026-11-20T12:40:00+09:00", open=True),
                       fixtures.alarm("job:3", "job", "저녁 자리 찾기", "자리가 났어요.\n일요일 19:30, 두 명이에요.", "chat=1&talk=2", "2026-11-20T10:02:00+09:00"),
                       fixtures.alarm("news:1", "news", "나스닥 종목 뉴스 2건", "· 첫 기사\n· 둘째 기사", "tgWebAppStartParam=news-nasdaq", "2026-11-20T09:30:00+09:00"),
                       fixtures.alarm("n-short:2026-11-20", "money", "잔고 부족", "11월 25일 카드 하나 대금보다 생활비 통장 잔고가 적어요.", "ledger=2026-11", "2026-11-20T09:13:05+09:00"),
                       fixtures.alarm("move:1", "move", "나스닥 100 +3.10%", "정규장 값이 3% 넘게 움직였어요.", "tgWebAppStartParam=nasdaq", "2026-11-19T23:10:00+09:00", read=True)]
    value["accounts"][0]["balance"], value["cards"][0]["unpaid"], value["upcoming"][0]["amount"] = 1234567890, 123456789, 123456789
    value["entries"] += [{"id": "x1", "date": "2026-11-11", "time": "11:11", "kind": "spend", "source": "c1", "name": "이름이 아주 길어서 한 줄에 다 들어가지 않는 가맹점", "category": "확인 필요", "item": "이름이 아주 길어서 한 줄에 다 들어가지 않는 산 물건 이름 외 12개", "amount": 123456789, "group": "g-x1"},
                         {"id": "x2", "date": "2026-11-11", "time": "11:12", "kind": "income", "source": "a1", "name": "큰 입금", "category": "기타 수입", "item": "", "amount": 987654321, "group": "g-x2"}]
    value["events"].append({"date": fixtures.TODAY, "time": "20:15", "title": "제목이 아주 길어서 한 줄에 다 들어가지 않는 일정", "place": "이름이 긴 모임 장소", "state": "open"})
    value["plans"][0] |= {"title": "제목이 아주 길어서 한 줄에 다 들어가지 않는 일정 제안의 이름", "place": "이름이 아주 길어서 한 줄에 다 들어가지 않는 모임 장소"}
    value["notes"][1]["text"] = "띄어 쓰지 않은 긴 주소 https://example.com/" + "a" * 90 + " 뒤에도 글이 이어지고, " + "여러 줄에 걸쳐 쓴 하루의 기록. " * 8
    value["notes"][1]["photos"] = [{"id": f"p{n}", "width": 1200, "height": 900} for n in range(7)]
    value["shelves"][0]["name"] = "이름이 스무 글자를 채우는 긴 모음의 이름"
    value["shelves"][0]["items"][0] |= {"name": "서른 글자를 꽉 채워서 한 줄에 다 들어가지 않는 음식 이름", "says": "마흔 글자까지 적을 수 있어서 한 줄에 다 들어가지 않는 긴 한 줄 설명이에요", "tags": [f"열 글자짜리 꼬리{n}" for n in range(5)], "about": "이백 글자까지 적는 소개예요. " * 10,
                                        "parts": [{"name": "열 글자의 절 이름", "kind": "amounts", "serves": 2, "groups": [{"name": "스무 글자를 채우는 묶음의 이름이에요", "rows": [{"name": "서른 글자를 꽉 채워서 한 줄에 다 들어가지 않는 재료 이름", "amount": 1.75, "to": 2.5, "unit": "큰스푼씩"}, {"name": "이름이 긴 양념", "text": "열네 글자까지 적는 말"}]}]},
                                                  {"name": "순서", "kind": "steps", "groups": [{"items": ["백예순 글자까지 적는 단계예요. " * 8]}]}]}
    value["briefing"]["lead"] = "오전에 회의가 있고 저녁에는 모임이 있어 바쁜 날이에요. 서류를 미리 챙기고 겉옷도 가져가는 편이 좋아요."
    for one in value["digests"].values():
        one |= {"lead": "최근에는 조금 내렸지만 처음부터 보면 지수보다 앞서고 있는 편이에요.", "text": "연말에 시장 전체가 주식을 팔면서 투자금이 지수보다 더 내렸어요. " * 5 + "지켜봐요."}
    value["briefing"]["parts"] = [{"id": id, "name": name, "lines": ["이름이 길어서 한 줄에 다 들어가지 않는 일정이 19:00에 모임 장소에서 있어요."]} for id, name in (("plans", "일정과 할 일"), ("money", "나갈 돈"), ("weather", "날씨"))]
    long = {"place": "이름이 아주 길어서 한 줄에 다 들어가지 않는 가게", "food": "이름이 긴 음식, 그 밖의 여러 음식, 후식까지 이어 적은 음식", "people": ["이름이 긴 사람 하나", "이름이 긴 사람 둘", "이름이 긴 사람 셋", "이름이 긴 사람 넷"]}
    meals = value["life"]["meals"]
    meals["list"][0] |= long
    value["questions"] = fixtures.questions()
    value["questions"][0] |= {"text": "18:00에 이름이 아주 길어서 한 줄에 다 들어가지 않는 가게에서 여러 사람과 저녁을 먹었어요? 술도 마셨어요?", "choices": ["여러 사람과 만나서 술도 많이 마셨어요", "만났고 술은 안 마셨어요", "혼자 먹었어요", "먹지 않았어요"]}
    value["questions"].append({"id": "x3", "date": fixtures.TODAY, "time": "", "kind": "todo", "text": "09:10 알림을 보면 ‘제목이 아주 길어서 한 줄에 다 들어가지 않는 할 일’ 일을 끝낸 것 같아요. 맞나요?", "choices": ["네, 맞아요", "아니에요"]})
    meals["list"][2] |= {**long, "drinks": [{"kind": f"이름이 아주 아주 긴 술의 종류 {n}", "amount": "작은 잔으로 여러 잔"} for n in range(5)], "photos": [{"id": f"m{n}", "width": 1200, "height": 900} for n in range(7)]}
    fixtures.home_people(value)
    people = value["life"]["people"]
    people["list"][0] |= {"name": "이름이아주길어서한줄에다들어가지않는사람" * 2, "nicks": ["긴 별명 하나", "긴 별명 둘", "긴 별명 셋"], "relation": "이름이 긴 모임에서 만난 사람들", "every": 1234, "next": {"date": "2026-11-20", "time": "18:00", "title": "제목이 아주 길어서 한 줄에 다 들어가지 않는 일정의 이름(이름이 긴 사람)"}}
    people["list"][1] |= {"name": "정한 간격을 넘긴 이름이 아주 긴 사람", "birthday": "12-19"}
    people["others"][0]["name"] = people["friends"][0]["name"] = "이름이 아주 길어서 한 줄에 다 들어가지 않는 사람"
    people["friends"] += [{"id": f"g{n:011d}", "name": f"시험 친구 {n}", "birthday": f"{n % 12 + 1:02d}-{n % 28 + 1:02d}"} for n in range(130)]
    fixtures.people_sums(people)
    goals = value["goals"]
    long = "이름이 아주 길어서 한 줄에 다 들어가지 않는 장소"
    for spot in goals[0]["spots"].values():
        spot |= {"name": long, "order": "거기서 먹거나 할 것을 길게 적어 여러 줄로 이어지는 설명이에요", "cost": 123456, "map": "https://www.google.com/maps/search/?api=1&query=Long"}
    goals[0]["pages"][2]["parts"][0]["trips"][0] |= {"from": "이름이 아주 긴 국제공항 제2터미널", "to": "이름이 아주 긴 국제공항 제1터미널"}
    goals[0]["pages"][2]["parts"][2]["items"][0] |= {"name": long, "value": "입장과 셔틀을 함께 사면 십이만 원"}
    for page in goals[0]["pages"]:
        page |= {"name": "긴이름의문서열자까지", "ask": "정하지 않은 것 열둘"}
    for goal in goals:
        goal["name"] = f"이름이 아주 길어서 한 줄에 다 들어가지 않는 목표 {goal['id']}"
    goals[0]["tasks"] += [{"id": 200 + n, "title": "제목이 아주 길어서 한 줄에 다 들어가지 않는 목표의 할 일", "date": "2026-12-20", "time": "15:00", "rule": "", "state": "open"} for n in range(36)]
    goals[1]["measures"][0]["times"] = 7
    goals[1]["tasks"][0] |= {"title": "제목이 아주 길어서 한 줄에 다 들어가지 않는 되풀이하는 할 일", "rule": "매월 마지막 월요일"}
    goals[2]["measures"][0] |= {"unit": "원", "target": 300000000, "down": False, "values": [{"date": "2026-08-09", "value": 123456789}, {"date": "2026-11-15", "value": 234567890.5}]}
    goals[2]["measures"] += [{**goals[2]["measures"][1], "id": 40 + n, "label": f"이름이 아주 긴 지표 {n}"} for n in range(3)]
    goals[3]["measures"][0] |= {"unit": "원", "target": 1000000000, "values": [{"date": "2026-08-10", "value": 412345678}]}
    goals.insert(0, goals.pop(3))
    fixtures.goal_sums(goals)
    fixtures.home_sums(value)


def won(text: str) -> int:
    return int("".join(ch for ch in text if ch.isdigit()))


class Bench:
    def __init__(self, browser, code, data, shots):
        self.browser, self.code, self.data, self.shots, self.failed = browser, code, data, shots, 0

    def check(self, name: str, ok, seen="") -> None:
        self.failed += not ok
        print(f"{'통과' if ok else '실패'} {name}{'' if ok else f'  본 값: {seen}'}")

    def open(self, uid=1, width=390, setup=None, flag=True, broken=False, clock=None, script="", **more):
        """가짜 서버를 새로 두고 앱을 연다. `flag`가 거짓이면 자산 페이지를 연 적이 없는 기기이고, `broken`이면 계좌 요약이 500을 답한다. `script`는 앱보다 먼저 돌고, `more`는 브라우저 문맥의 설정을 바꾼다."""
        server = capture.Server(self.code, self.data)
        if setup:
            setup(server)
        context = self.browser.new_context(**{"viewport": {"width": width, "height": 800}, "device_scale_factor": 2 if self.shots else 1, "reduced_motion": "reduce", "locale": "ko-KR", "timezone_id": "Asia/Seoul", **more})
        context.clock.install(time=clock) if clock else context.clock.set_fixed_time(fixtures.NOW)
        context.add_init_script(capture.mock(uid))
        context.add_init_script(capture.ASKING)
        if script:
            context.add_init_script(script)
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

    def plain(self, page, box: str) -> None:
        """`box` 안의 글 칸이 모두 iOS의 단어 추천과 자동 수정을 끄는 속성을 가졌는지 본다."""
        seen = page.locator(f"{box} :is(textarea, input:not([type]), input[type=text], input[type=search])").evaluate_all(
            "(list) => list.map((one) => ['autocomplete', 'autocorrect', 'autocapitalize', 'spellcheck'].map((name) => one.getAttribute(name)).join())")
        self.check(f"{box}의 글 칸은 단어 추천을 끈다", seen and set(seen) == {"off,off,off,false"}, seen)

    def shot(self, page, name: str, whole: bool = False) -> None:
        """`whole`이면 문서 높이만큼 창을 늘려 홈 전체를 찍는다."""
        if not self.shots:
            return
        size = page.viewport_size
        if whole:
            page.set_viewport_size({"width": size["width"], "height": page.evaluate("scroller.scrollHeight")})
            capture.settle(page, 800)
        page.screenshot(path=str(self.shots / f"{name}.png"), animations="disabled", caret="hide")
        page.set_viewport_size(size)


def soon(page, ask, seconds: int = 5) -> bool:
    """`ask`가 참이 될 때까지 `seconds`초까지 기다린다. 받은 값으로 다시 그리는 화면에 쓴다."""
    for _ in range(seconds * 10):
        if ask():
            return True
        page.wait_for_timeout(100)
    return False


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
    t.check("홈에는 내 자산이 없다", page.locator(".home :is(.asset-sum, .asset-head, .asset-trades)").count() == 0)
    capture.turn(page, "자산")
    t.check("자산 페이지의 큰 제목", page.locator("#page-name").inner_text().strip() == "자산", page.locator("header").first.inner_text())
    memory = stored(page)
    t.check("기기에 홈 값이 남지 않는다", not any(word in memory for word in ("생활비 통장", "가맹점", "저녁 모임", "2345600", "새로 생긴 가게", "겉옷", "솔밭식당", "김하나", "파전", "섬 여행", "낱말", "숙소 예약")), memory[:200])
    context.close()

    server, context, page = t.open(flag=False)
    t.check("자산을 연 적 없는 본인 기기도 다섯 탭", names(page) == PAGES, names(page))
    context.close()

    for width in (360, 390):
        server, context, page = t.open(uid=2, width=width)
        t.check(f"본인이 아닌 화면 {width}px은 바로가기 줄 없이 시장 페이지다", names(page) == [] and page.locator("#page-name").inner_text() == "시장", names(page))
        t.check("본인이 아닌 화면은 홈 조각과 목표 조각, 라이프 조각을 받지 않는다", not any("home-view" in request.url or "goal" in request.url or "life-view" in request.url or "asset-view" in request.url for request in page.requests))
        found = [word for word in ("총자산", "섬 여행", "낱말 외우기", "라이프", "수면", "심박수", "식사와 술", "솔밭식당", "김하나") if word in page.content()]
        t.check("본인이 아닌 화면에 홈이 없다", page.locator(".page.home, .page.goals, .page.life, .asset-sum, .home-goals").count() == 0 and not found, found)
        t.check("본인이 아닌 기기에 거절 표시만 남는다", not any(word in stored(page) for word in ("생활비", "솔밭식당", "섬 여행", "goals")) and page.evaluate("sessionStorage.getItem('home-denied')") == "1", stored(page)[:200])
        t.shot(page, f"nonowner-{width}")
        context.close()

    # 자산 표시가 있는 기기의 홈 요청이 403이면 홈과 목표, 라이프를 빼고 받아 둔 값을 지운다.
    server, context, page = t.open()
    server.home_status = 403
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page)
    t.check("뒤늦은 403은 홈과 목표, 라이프만 뺀다", names(page) == PAGES[3:] and not any(word in page.content() for word in ("섬 여행", "낱말 외우기", "생활비 통장", "심박수", "솔밭식당", "김하나")), names(page))
    context.close()


PARTS = "[...document.querySelectorAll('.asset-part')].map((n) => [...n.children].map((line) => [line.children[0].textContent, line.children[1].textContent]))"


def assets(t: Bench) -> None:
    """자산 페이지의 총자산과 항목."""
    server, context, page = t.open()
    capture.turn(page, "자산")
    figure = lambda: won(page.locator(".asset-sum b:not(.veiled)").inner_text())
    total, parts = figure(), page.evaluate(PARTS)
    held = {head[0]: won(head[1]) for head, *_ in parts}
    folded = page.locator(".asset-parts").is_visible()
    page.locator(".asset-more").click()
    capture.settle(page)
    t.check("항목은 접혀 있다가 자세히 보기를 누르면 펼친다", not folded and page.locator(".asset-parts").is_visible() and page.locator(".asset-more").inner_text() == "접기" and "총자산" not in page.locator(".asset-sum").inner_text(), page.locator(".asset-more").inner_text())
    t.shot(page, "parts-390")
    t.check("항목 네 개", list(held) == ["은행 잔고", "출금 전 카드 사용액", "증권 평가액", "증권 현금"], held)
    t.check("총자산은 은행 잔고·증권 평가액·증권 현금의 합", abs(total - held["은행 잔고"] - held["증권 평가액"] - held["증권 현금"]) <= 2 and held["은행 잔고"] == 14845600 and held["출금 전 카드 사용액"] == 457600, (total, held))
    t.check("세부 금액의 합은 항목의 금액", all(abs(won(head[1]) - sum(won(value) for _, value in lines)) <= 2 for head, *lines in parts), parts)
    t.check("세부 이름", [[name for name, _ in lines] for _, *lines in parts] == [["생활비 통장", "저축 통장"], ["카드 하나"], ["나스닥", "바이오", "지수 밖 종목"], ["현금", "달러", "SGOV"]], parts)
    page.locator(".asset-head .check").click()
    capture.settle(page)
    lower = figure()
    t.check("카드 사용액 빼기는 미결제액만큼 줄인다", total - lower == 457600 and page.evaluate(PARTS) == parts, (total, lower))
    t.check("뺀 카드 사용액만 흐리다", page.locator(".asset-part.off strong > :first-child").all_inner_texts() == ["출금 전 카드 사용액"])
    t.shot(page, "minus-390")
    page.reload(wait_until="networkidle")
    capture.settle(page)
    capture.turn(page, "자산")
    t.check("다시 열면 항목이 접혀 있다", not page.locator(".asset-parts").is_visible())
    page.locator(".asset-more").click()
    t.check("카드 사용액 빼기는 다시 열어도 남는다", figure() == lower and "on" in page.locator(".asset-head .check").get_attribute("class"))
    page.locator('.asset-head [data-unit="USD"]').click()
    capture.settle(page)
    t.check("달러를 고르면 은행 금액도 달러로 쓴다", page.evaluate(PARTS)[0][0][1] == f"${14845600 / 1330.5:,.2f}", page.evaluate(PARTS)[0])
    high = lambda: page.evaluate("[document.querySelector('.asset-sum').getBoundingClientRect().height, document.querySelector('.page.asset').scrollHeight]")
    hidden = lambda: page.locator(".asset-sum .veiled").is_visible() and not page.locator(".asset-sum b:not(.veiled)").is_visible()
    saved = lambda: page.evaluate("JSON.parse(localStorage.getItem('asset-view')).hide")
    tall = high()
    page.locator(".asset-sum").click()
    t.check("가려도 페이지의 높이가 같다", high() == tall, (high(), tall))
    t.check("큰 값을 누르면 항목의 금액도 가린다", hidden() and page.locator(".asset-part strong > :last-child").first.evaluate("(node) => getComputedStyle(node).visibility") == "hidden" and saved() == ["home"], saved())
    t.shot(page, "veiled-390")
    page.reload(wait_until="networkidle")
    capture.settle(page)
    capture.turn(page, "자산")
    t.check("다시 열어도 가린 채다", hidden())
    page.locator(".asset-sum").click()
    page.locator('.asset-head [data-unit="KRW"]').click()
    t.check("다시 누르면 보인다", not hidden() and figure() == lower and saved() == [], saved())
    context.close()

    server, context, page = t.open(setup=lambda server: setattr(server, "home_status", 503))
    capture.turn(page, "자산")
    text = page.locator(".page.asset").inner_text()
    t.check("홈 값이 없으면 증권 항목과 종목만 쓰고 합계를 셈하지 못한 사실을 쓴다", "합계 없음" in text and "은행 값을 받지 못해" in text and "은행 값을 받지 못했어요" in text and "지수 밖 종목" in text
            and [head[0] for head, *_ in page.evaluate(PARTS)] == ["증권 평가액", "증권 현금"] and page.locator(".asset-head .check").count() == 0, text)
    scoped(page, "나스닥")
    t.check("홈 값이 없어도 지수의 그림은 그린다", page.locator(".asset-cards .slide").count() == 3, page.locator(".asset-charts").inner_text())
    t.shot(page, "no-bank-390")
    server.home_status = None
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    t.check("홈 값을 되찾으면 총자산을 쓴다", soon(page, lambda: page.locator(".asset-sum .none").count() == 0) and figure() == total, page.locator(".asset-sum").inner_text())
    context.close()

    server, context, page = t.open(broken=True)
    capture.turn(page, "자산")
    text = page.locator(".page.asset").inner_text()
    t.check("계좌 요약이 없으면 은행과 카드 항목, 지출 그림만", "합계 없음" in text and "증권 값을 받지 못해" in text and "증권 값을 받지 못했어요" in text and [head[0] for head, *_ in page.evaluate(PARTS)] == ["은행 잔고", "출금 전 카드 사용액"]
            and page.locator(".asset-head button").count() == 0 and page.locator(".money-charts .slide").count() == 3, text)
    t.shot(page, "no-stock-390")
    context.close()


def scoped(page, name: str) -> None:
    """자산 페이지의 그림 범위 단추를 누른다."""
    page.locator(".asset-charts .scope button", has_text=name).click()
    capture.settle(page)


def scopes(t: Bench) -> None:
    """자산 페이지의 그림 범위와 그 범위의 그림, 지수색."""
    server, context, page = t.open()
    capture.turn(page, "자산")
    tabs = lambda: page.locator(".asset-tabs .tabline > button").all_inner_texts()
    chosen = lambda: page.locator(".scope .on").all_inner_texts()
    tint = lambda: page.evaluate("document.documentElement.style.getPropertyValue('--index')")
    value = lambda: page.locator(".asset-cards .slide").first.locator(".val b").inner_text()
    own, rates = [["누적 수익률", "초과 수익률", "배율"], ["총자산 변화", "항목별 지출", "지난달 비교"]], fixtures.account()["performance"]["sectors"]
    t.check("처음에는 총자산의 그림 세 장", chosen() == ["총자산"] and tabs() == own[1] and tint() == "#8FBCE6", (chosen(), tabs(), tint()))
    seen = {}
    for name, color in (("나스닥", "#8FBCE6"), ("바이오", "#AE9CE6")):
        scoped(page, name)
        seen[name] = value()
        t.check(f"{name}을 고르면 그 지수의 수익률과 배율을 그린다", chosen() == [name] and tabs() == own[0] and tint() == color and page.locator(".money-charts").count() == 0, (chosen(), tabs(), tint()))
        t.shot(page, f"scope-{name}-390")
    t.check("두 지수의 그림은 값이 다르다", seen["나스닥"] != seen["바이오"] and rates["nasdaq"] != rates["biotech"], seen)
    capture.turn(page, "홈")
    t.check("바이오 그림을 봐도 홈은 나스닥 색이다", tint() == "#8FBCE6", tint())
    page.reload(wait_until="networkidle")
    capture.settle(page)
    capture.turn(page, "자산")
    t.check("다시 열어도 고른 범위와 색이 남는다", chosen() == ["바이오"] and value() == seen["바이오"] and tint() == "#AE9CE6", (chosen(), tint()))
    capture.turn(page, "시장")
    t.check("자산의 범위는 시장의 지수를 바꾸지 않는다", tint() == "#8FBCE6" and page.locator(".index-pick").inner_text().strip() == "나스닥", (tint(), page.locator(".index-pick").inner_text()))
    context.close()


def failures(t: Bench) -> None:
    for status in (500, 503, 504):
        server, context, page = t.open(setup=lambda server: setattr(server, "home_status", status))
        t.check(f"{status}이면 이유와 다시 시도 단추", names(page) == WITHOUT_GOALS and page.locator(".home [data-retry]").is_visible()
                and ("늦어요" if status == 504 else "연결하지 못했어요") in page.locator(".home .status").inner_text(), page.locator(".page.home").inner_text())
        if status == 503:
            t.shot(page, "down-390")
        server.home_status = None
        page.locator(".home [data-retry]").click()
        capture.settle(page)
        t.check(f"{status} 뒤 다시 시도하면 홈을 그린다", names(page) == PAGES and page.locator(".home-weeks").count() == 1 and page.locator("[data-retry]").count() == 0)
        capture.turn(page, "라이프")
        t.check(f"{status} 뒤 받은 값으로 라이프도 그린다", page.locator(".life .beds svg").count() == 1)
        context.close()
    server, context, page = t.open(flag=False, setup=lambda server: setattr(server, "home_status", 503))
    t.check("자산을 연 적 없는 본인 기기도 503이면 홈을 보인다", soon(page, lambda: names(page) == WITHOUT_GOALS) and page.locator(".home [data-retry]").count() == 1, names(page))
    context.close()
    server, context, page = t.open()
    page.clock.install(time=fixtures.NOW)
    button, dot = page.locator(".link-button"), lambda: "new" in (page.locator(".link-button").get_attribute("class") or "").split()
    def again(seconds):
        page.clock.run_for(seconds * 1000)
        page.wait_for_timeout(100)
    server.home_status = 503
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    page.wait_for_timeout(300)
    asked = len(server.home_asked)
    for seconds in (3, 7, 15):
        again(seconds)
    t.check("끊긴 동안 스스로 다시 받고, 다시 받는 동안에는 알리지 않는다", len(server.home_asked) >= asked + 3 and not dot(), (asked, len(server.home_asked)))
    server.home_status = None
    again(30)
    server.home_status = 503
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    page.wait_for_timeout(300)
    for seconds in (3, 7, 15):
        again(seconds)
    t.check("한 번 되찾으면 처음부터 다시 센다", not dot())
    for seconds in (30, 60, 60):
        again(seconds)
    text = page.locator(".page.home").inner_text()
    t.check("다시 받지 못하면 연결 단추에 빨간 점을 달고 홈에는 알림 상자가 없다", dot() and "끊김" in button.get_attribute("aria-label") and page.locator(".home-weeks").count() == 1 and not any(word in text for word in ("끊김", "연결하지 못했어요", "다시 시도")), text[:200])
    t.shot(page, "cut-390")
    server.home_status = None
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    page.wait_for_timeout(300)
    t.check("다시 받으면 빨간 점을 뺀다", not dot() and button.get_attribute("aria-label") == "연결된 서버")
    context.close()


def calendar(t: Bench) -> None:
    """홈의 주간 달력."""
    server, context, page = t.open()
    day = page.locator(".home-day")
    cell = lambda date: page.locator(f'.home [data-day="{date}"]')
    def turn(way, times=1):
        for _ in range(times):
            week(page, way)
            capture.settle(page, 700)
    shown = lambda: page.evaluate("(() => { const at = document.querySelector('.home-weeks').getBoundingClientRect(); return [...document.querySelectorAll('.home [data-day]')].filter((n) => { const b = n.getBoundingClientRect(); return b.left >= at.left - 1 && b.right <= at.right + 1; }).map((n) => n.dataset.day); })()")
    week_of = lambda: " ~ ".join(shown()[i][5:] for i in (0, -1))
    t.check("오늘이 든 한 주만 보이고 오늘을 고른다", week_of() == "11-15 ~ 11-21" and shown() == [f"2026-11-{n}" for n in range(15, 22)] and "11월 19일" in day.inner_text(), (week_of(), shown()))
    times = page.evaluate("[...document.querySelectorAll('.home-day .rows')][1].innerText.match(/\\d\\d:\\d\\d|시각 미정/g)")
    t.check("일정은 시각 순서이고 시각 없는 일정이 맨 뒤", times == ["10:30", "19:00", "시각 미정"], times)
    t.check("날짜 칸에는 날짜와 표시만 있다", cell("2026-11-24").locator(".plan").count() == 1 and cell("2026-11-25").locator(".due").count() == 1
            and page.locator(".home-weeks small, .page.home .home-total").count() == 0 and cell("2026-11-02").inner_text().strip() == "2" and "지출" not in cell("2026-11-02").get_attribute("aria-label"), cell("2026-11-02").inner_text())
    order = page.evaluate("[...document.querySelectorAll('.page.home > *')].slice(0, 7).map((n) => n.classList[0])")
    t.check("오늘 브리핑, 달력의 차례다. 주의 기간을 쓰는 줄은 없다", order[:5] == ["home-brief", "home-key", "week", "carousel", "home-day"] and page.locator(".home .month").count() == 0 and "일정" in page.locator(".home-key").inner_text() and "거래 예정" in page.locator(".home-key").inner_text() and "달력" not in page.locator(".page.home").inner_text(), order)
    red = page.evaluate("[...document.querySelectorAll('.home [data-day] b')].filter((b) => getComputedStyle(b).color === 'rgb(255, 92, 92)').map((b) => b.parentNode.dataset.day)")
    dates = page.evaluate("[...document.querySelectorAll('.home [data-day]')].map((node) => node.dataset.day)")
    t.check("일요일과 공휴일의 날짜만 빨간색", red == [date for date in dates if dt.date.fromisoformat(date).weekday() == 6 or date in server.home["holidays"]] and "2026-10-05" in red
            and "공휴일" in cell("2026-10-09").get_attribute("aria-label"), red)
    t.check("날짜는 빠지거나 겹치지 않는다", dates == [(dt.date(2026, 8, 23) + dt.timedelta(days=n)).isoformat() for n in range(len(dates))] and dates[-1] == "2026-12-05", (dates[0], dates[-1]))
    cell("2026-11-17").click()
    t.check("고른 날짜의 할 일 칸에는 거래가 없다", "1,550원" not in day.inner_text() and "11월 17일" in day.inner_text() and "체크리스트" in day.inner_text(), day.inner_text())
    turn("prev")
    t.check("주를 넘기면 같은 요일을 고른다", week_of() == "11-08 ~ 11-14" and "11월 10일 (화)" in day.inner_text() and page.locator(".home-key .today").is_visible(), (week_of(), day.inner_text()))
    ends = page.evaluate("[document.querySelector('.home-legend').getBoundingClientRect().left, document.querySelector('.home-key .period').getBoundingClientRect().right, document.querySelector('.home .week').getBoundingClientRect().left, document.querySelector('.home .week').getBoundingClientRect().right]")
    t.check("표시의 뜻은 왼쪽 끝에, 달력 단추는 오른쪽 끝에 있다", abs(ends[0] - ends[2]) <= 1 and abs(ends[1] - ends[3]) <= 1, ends)
    t.shot(page, "week-past-390")
    turn("next")
    t.check("이번 주로 돌아오면 오늘을 고른다", "11월 19일" in day.inner_text() and not page.locator(".home-key .today").is_visible(), day.inner_text())
    turn("next", 2)
    t.check("일정이 있는 마지막 주에서 멈춘다", week_of() == "11-29 ~ 12-05" and "건강 검진" in day.inner_text(), week_of())
    page.locator(".home-key .today").click()
    capture.settle(page, 900)
    t.check("다른 주에서 오늘 보기", week_of() == "11-15 ~ 11-21" and "11월 19일" in day.inner_text(), week_of())
    cell("2026-11-16").click()
    page.locator(".home-key .today").click()
    t.check("같은 주에서 오늘 보기", "11월 19일" in day.inner_text() and not page.locator(".home-key .today").is_visible(), day.inner_text())
    turn("prev", 2)
    cell("2026-11-05").click()
    next(e for e in server.home["entries"] if e["date"] == "2026-11-05")["amount"] += 10000
    fixtures.home_sums(server.home)
    page.evaluate("document.querySelector('.home-weeks').dataset.mark = '1'; document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page, 900)
    t.check("새 값을 받아도 보던 주와 달력 묶음을 그대로 둔다", week_of() == "11-01 ~ 11-07" and page.locator(".home-weeks").get_attribute("data-mark") == "1"
            and "11월 5일" in day.inner_text() and "−49,000원" in page.locator(".home-trades").inner_text(), (week_of(), page.locator(".home-trades").inner_text()))
    server.home["events"].append({"date": "2027-02-01", "time": "", "title": "먼 일정", "place": "", "state": "open"})
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page, 900)
    t.check("주의 범위가 늘어도 보던 주에 머문다", week_of() == "11-01 ~ 11-07" and "11월 5일" in day.inner_text() and page.locator(".home-weeks .slide").count() == 24, (week_of(), page.locator(".home-weeks .slide").count()))
    context.close()


def month(t: Bench) -> None:
    """주간 달력 위의 달력 단추가 여는 월 달력 화면."""
    def setup(server):
        planned(server)
        server.home["schedules"].append({"id": 901, "title": "가을 여행", "first": "2026-11-26", "last": "2026-11-30", "time": "", "place": "", "cycle": "", "value": "", "todo": False, "project": ""})
        server.home["events"] += [{"date": f"2026-11-{n}", "time": "", "title": "가을 여행", "place": "", "state": "", "id": 901} for n in range(26, 31)]
        server.home["events"] += [{"date": "2026-11-27", "time": f"1{n}:00", "title": f"[모임] 약속 {n}", "place": "", "state": "", "id": None} for n in range(5)]
    server, context, page = t.open(setup=setup)
    ends = page.evaluate("[document.querySelector('.home-key .period').getBoundingClientRect().right, document.querySelector('.home .week').getBoundingClientRect().right]")
    page.locator('.home [data-day="2026-11-16"]').click()
    today = page.locator(".home-key .today").bounding_box()
    t.check("달력 단추는 범례 줄의 오른쪽 끝, 오늘 보기의 오른쪽에 있다", abs(ends[0] - ends[1]) <= 1 and today["x"] + today["width"] < page.locator(".home-key .period").bounding_box()["x"], (ends, today))
    t.shot(page, "month-open-390")
    page.locator(".home-key .period").click()
    page.wait_for_selector(".month-page .month")
    capture.settle(page)
    box = lambda name: page.locator(f'.month[data-month="{name}"]')
    top = lambda name: page.evaluate("(name) => document.querySelector(`[data-month='${name}']`).getBoundingClientRect().top - document.getElementById('issue-bar').offsetHeight", name)
    t.check("보던 날짜의 달을 맨 위에 둔다", abs(top("2026-11")) <= 1 and "month=2026-11" in page.url, (top("2026-11"), page.url))
    names = page.locator(".month").evaluate_all("(list) => list.map((one) => one.dataset.month)")
    t.check("여섯 달 뒤까지 달마다 하나씩 있다", names[-1] == "2027-05" and names == sorted(set(names)) and names[0] <= "2026-09", names)
    days = box("2026-11").locator("[data-day]").evaluate_all("(list) => list.map((one) => [one.dataset.day, getComputedStyle(one).gridColumnStart])")
    t.check("날짜는 빠지지 않고 요일의 칸에 있다", days == [[f"2026-11-{n:02d}", str((dt.date(2026, 11, n).weekday() + 1) % 7 + 1)] for n in range(1, 31)], days)
    trip = box("2026-11").locator(".bar", has_text="가을 여행")
    t.check("여러 날의 일정은 주마다 한 띠로 잇는다", trip.evaluate_all("(list) => list.map((one) => one.style.gridArea.split('/').slice(1).map((n) => n.trim()).join())") == ["5,auto,8", "1,auto,3"], trip.evaluate_all("(list) => list.map((one) => one.style.gridArea)"))
    rest = box("2026-11").locator(".bar.rest").all_inner_texts()
    t.check("자리를 넘는 일정은 수로 쓴다", rest == [f"+{len([e for e in server.home['events'] if e['date'] == '2026-11-27']) - 3}"] and box("2026-11").locator(".bar", has_text="[모임]").count() == 0 and box("2026-11").locator(".bar", has_text="약속 0").count() == 1, rest)
    t.check("거래 예정도 띠로 쓴다", box("2026-11").locator(".bar.due").all_inner_texts() == [u["name"] for u in server.home["upcoming"] if u["date"][:7] == "2026-11"], box("2026-11").locator(".bar.due").all_inner_texts())
    wide = page.evaluate("[scroller.scrollWidth, innerWidth]")
    t.check("옆으로 넘치지 않는다", wide[0] <= wide[1], wide)
    t.shot(page, "month-390")
    page.evaluate("scroller.scrollBy(0, 700)")
    capture.settle(page)
    stuck = page.evaluate("[...document.querySelectorAll('.month header')].map((one) => Math.round(one.getBoundingClientRect().top - document.getElementById('issue-bar').offsetHeight)).includes(0)")
    t.check("아래로 내리면 보는 달의 머리가 위에 붙는다", stuck and top("2026-11") < -600, top("2026-11"))
    t.shot(page, "month-scrolled-390")
    was = top("2026-12")
    server.home["events"] += [{"date": "2026-11-10", "time": f"0{n}:00", "title": f"새 일정 {n}", "place": "", "state": "", "id": None} for n in range(3)]
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    t.check("새 값을 받아도 보던 자리를 지킨다", soon(page, lambda: box("2026-11").locator(".bar", has_text="새 일정").count() > 0) and abs(top("2026-12") - was) <= 1, (was, top("2026-12")))
    box("2027-01").locator(".today").click()
    t.check("오늘 보기는 이번 달로 옮긴다", soon(page, lambda: abs(top("2026-11")) <= 1), top("2026-11"))
    sheet = page.locator(".day-sheet")
    page.locator('.month-page [data-day="2026-11-25"]').click()
    t.check("날짜를 누르면 그날의 일정과 거래 예정을 보인다", "11월 25일" in sheet.inner_text() and "카드 하나 대금" in sheet.inner_text() and "372,100원" in sheet.inner_text(), sheet.inner_text())
    sheet.locator(".close").click()
    page.locator('.month-page [data-day="2026-11-27"]').click()
    t.check("날짜 상자는 넘친 일정까지 모두 보인다", sheet.locator(".task").count() == len([e for e in server.home["events"] if e["date"] == "2026-11-27"]), sheet.inner_text())
    t.shot(page, "month-day-390")
    sheet.locator("[data-add]").click()
    form = page.locator(".schedule-sheet")
    form.locator("[name=title]").fill("달력에서 적은 일")
    form.locator(".send").click()
    form.wait_for(state="detached")
    sent = [body for path, body in server.home_asked if path == "/act"][-1]
    t.check("날짜 상자에서 그 날짜의 일정을 더한다", sent["do"] == "add" and sent["first"] == "2026-11-27", sent)
    t.check("더한 일정이 상자와 달력에 나타난다", soon(page, lambda: sheet.locator(".task", has_text="달력에서 적은 일").count() == 1), sheet.inner_text())
    sheet.locator(".close").click()
    page.locator(f'.month-page [data-day="{fixtures.TODAY}"]').click()
    able = sheet.locator('[data-check][aria-checked="false"]').first
    able.click()
    t.check("날짜 상자에서 할 일을 체크한다", soon(page, lambda: [body for path, body in server.home_asked if path == "/act"][-1]["action"] == "check"), server.home_asked[-1])
    sheet.locator(".close").click()
    page.locator('.month-page [data-day="2026-11-24"]').click()
    sheet.locator(".asset-trades").click()
    page.wait_for_selector(".home .home-day .list")
    capture.settle(page)
    t.check("홈에서 이날 보기는 홈을 그 날짜로 연다", "11월 24일" in page.locator(".home-day").inner_text() and sheet.count() == 0, page.locator(".home-day").inner_text())
    page.go_back()
    page.wait_for_selector(".month-page .month")
    t.check("뒤로 가면 보던 자리의 달력으로 돌아온다", soon(page, lambda: abs(top("2026-11")) <= 1), top("2026-11"))
    page.locator(".chat-input").click()
    page.wait_for_selector(".chat-page")
    t.check("달력에서 연 대화는 월 달력의 대화다", page.evaluate("history.state.place") == {"key": "month", "label": "달력"}, page.evaluate("history.state.place"))
    page.go_back()
    page.wait_for_selector(".month-page .month")
    page.locator("button.back").click()
    page.wait_for_selector(".home .home-day .list")
    t.check("뒤로가기 단추는 홈으로 돌아간다", "month=" not in page.url, page.url)
    context.close()


BANDS, KINDS = ["dawn", "morning", "noon", "evening", "night"], ["clear", "partly", "cloudy", "fog", "rain", "snow", "storm"]
# 고른 날짜의 날씨 블록을 시간대와 날씨 종류마다 하나씩 늘어놓고, 글씨 상자마다 자리를 돌려준다. 배경은 두 이름의 클래스로만 정해진다.
SCENES = """([looks]) => { const one = document.querySelector(".home-day .weather"), all = document.createElement("div");
  all.style.cssText = `position: absolute; inset: 0 auto auto 0; width: ${one.offsetWidth}px`;
  all.append(...looks.map((look) => Object.assign(one.cloneNode(true), { className: `weather ${look}` })));
  document.body.replaceChildren(all);
  return [...all.children].map((box, i) => [looks[i], [...box.querySelectorAll(".say :is(p span, svg, b, .side > span)")].map((node) => { const at = node.getBoundingClientRect(); return [at.left, at.top, at.right, at.bottom]; })]); }"""


def contrast(page, looks: list) -> list:
    """시간대와 날씨마다, 글씨를 감춘 바탕에서 글씨 상자 안의 가장 밝은 픽셀과 흰 글씨의 대비(WCAG). 움직임의 네 시점 가운데 가장 낮은 값이다."""
    boxes, low = page.evaluate(SCENES, [looks]), {}
    page.set_viewport_size({"width": page.viewport_size["width"], "height": page.evaluate("document.body.firstChild.scrollHeight")})
    page.add_style_tag(content=".say { opacity: 0; }")
    for time in (0, 500, 12220, 30000):
        page.evaluate("(time) => document.getAnimations().forEach((one) => { one.pause(); one.currentTime = time; })", time)
        image = Image.open(io.BytesIO(page.screenshot())).convert("RGB")
        for look, spots in boxes:
            for spot in spots:
                color = np.asarray(image.crop([int(v * 2) for v in spot])) / 255
                light = np.where(color <= .04045, color / 12.92, ((color + .055) / 1.055) ** 2.4) @ [.2126, .7152, .0722]
                low[look] = min(low.get(look, 21), round(float(1.05 / (light.max() + .05)), 2))
    return sorted((value, look) for look, value in low.items())


def weather(t: Bench) -> None:
    """홈의 날씨 블록."""
    server, context, page = t.open()
    box, cell = page.locator(".home-day .weather"), lambda date: page.locator(f'.home [data-day="{date}"]')
    look, text = lambda: box.get_attribute("class"), lambda: " ".join(box.locator(".say").inner_text().split())
    def renew():
        page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
        capture.settle(page, 300)
    t.check("날짜 제목, 날씨, 할 일, 메모, 식사 순서", page.evaluate("[...document.querySelector('.home-day').children].map((n) => n.className || n.tagName)") == ["H3", "weather night clear", "list", "home-notes", "home-meals"], look())
    t.check("오늘은 장소, 기온, 습도, 최고와 최저", text() == "가람시 나래구 다온동 0° 습도 47% 최고 8° 최저 −4°", text())
    memory = stored(page)
    t.check("기기에 장소와 날씨가 남지 않는다", "다온동" not in memory and "weather" not in memory, memory[:200])
    seen = {}
    for time in ("05:30", "06:00", "07:20", "10:00", "11:00", "16:00", "16:30", "18:00", "18:20"):
        context.clock.set_fixed_time(dt.datetime.fromisoformat(f"{fixtures.TODAY}T{time}:00+09:00"))
        renew()
        seen[time] = look().split()[1]
    t.check("값이 그대로여도 시간대가 넘어가면 배경이 바뀐다", list(seen.values()) == ["night", "dawn", "morning", "morning", "noon", "noon", "evening", "evening", "night"], seen)
    context.clock.set_fixed_time(fixtures.NOW)
    seen = {}
    for kind in KINDS:
        server.home["weather"]["now"]["kind"] = kind
        renew()
        seen[kind] = (look(), box.locator("svg").get_attribute("aria-label"))
    t.check("날씨 종류마다 배경과 아이콘", list(seen.values()) == [(f"weather night {kind}", name) for kind, name in zip(KINDS, ("맑음", "구름 조금", "흐림", "안개", "비", "눈", "천둥번개"))], seen)
    cell("2026-11-20").click()
    t.check("앞날은 낮 배경에 그날의 예보", look() == "weather noon rain ahead" and text() == "가람시 나래구 다온동 예보 최고 9° 최저 2° 강수 확률 100% 습도 88%", (look(), text()))
    t.shot(page, "weather-ahead-390")
    cell("2026-11-18").click()
    t.check("지난 날짜에는 날씨가 없다", not box.is_visible() and "11월 18일" in page.locator(".home-day").inner_text())
    cell("2026-11-19").click()
    t.check("오늘로 돌아오면 다시 보인다", box.is_visible() and look() == "weather night storm", look())
    week(page, "next")
    capture.settle(page, 700)
    t.check("예보가 없는 앞날에는 날씨가 없다", "11월 26일" in page.locator(".home-day").inner_text() and not box.is_visible(), page.locator(".home-day").inner_text())
    page.locator(".home-key .today").click()
    capture.settle(page, 900)
    for name, change in (("null이면", lambda: server.home.update(weather=None)), ("없으면", lambda: server.home.pop("weather"))):
        server.home["weather"] = fixtures.weather()
        renew()
        before = box.is_visible()
        change()
        renew()
        t.check(f"날씨 값이 {name} 블록을 두지 않는다", before and not box.is_visible() and page.locator(".home-day .list .rows").count() == 2)
    context.close()


def skies(t: Bench) -> None:
    """날씨 블록의 폭과 글씨 대비."""
    for width in (360, 390):
        server, context, page = t.open(width=width, device_scale_factor=2, setup=lambda server: server.home["weather"]["now"].update(temp=-12.3))
        found = []
        for day in server.home["weather"]["days"]:
            day.update(low=-18.2, high=-10.4, chance=100, humidity=100)
        page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
        capture.settle(page, 300)
        for day in server.home["weather"]["days"]:
            if not page.locator(f'.home .slide [data-day="{day["day"]}"]').is_visible():
                continue
            page.evaluate("(day) => document.querySelector(`.home [data-day=\"${day}\"]`).click()", day["day"])
            found += page.evaluate(LAYOUT) + page.evaluate("""() => { const [big, side] = [".say b", ".say .side"].map((name) => document.querySelector(name).getBoundingClientRect()), box = document.querySelector(".weather").getBoundingClientRect();
              return side.left - big.right >= 8 && box.right - side.right >= 8 && box.height < 110 ? [] : [`날씨 글씨 ${big.right} ${side.left} ${side.right} 높이 ${box.height}`]; }""")
        t.check(f"{width}px에서 두 자리 영하 기온도 겹치거나 넘치지 않는다", not found, found)
        # 이름이 긴 장소와 예보 글씨까지 모든 배경에서 셈한다.
        server.home["weather"]["place"] = "가람특별자치시 나래다온구 별하늘제1동"
        page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
        capture.settle(page, 300)
        page.emulate_media(reduced_motion="no-preference")
        ahead = page.locator(".weather.ahead").count() == 1
        low = contrast(page, [f"noon {kind} ahead" for kind in KINDS])
        t.check(f"{width}px 예보의 글씨 대비는 4.5:1 이상", ahead and low[0][0] >= 4.5, low[:5])
        context.close()
        server, context, page = t.open(width=width, device_scale_factor=2, setup=lambda server: server.home["weather"].update(place="가람특별자치시 나래다온구 별하늘제1동"))
        page.emulate_media(reduced_motion="no-preference")
        low = contrast(page, [f"{band} {kind}" for band in BANDS for kind in KINDS])
        t.check(f"{width}px 모든 시간대와 날씨의 글씨 대비는 4.5:1 이상", low[0][0] >= 4.5, low[:5])
        context.close()


def drift(t: Bench) -> None:
    """날씨 배경의 움직임. 움직임마다 지난 시간과 상태를 읽는다."""
    server, context, page = t.open(setup=lambda server: server.home["weather"]["now"].update(kind="storm"))
    moves = lambda: page.evaluate("document.querySelector('.weather').getAnimations({ subtree: true }).map((one) => [one.animationName, one.currentTime, one.playState])")
    t.check("움직임 줄이기에서는 멈춘 그림", moves() == [], moves())
    page.emulate_media(reduced_motion="no-preference")
    page.wait_for_timeout(1200)
    first = moves()
    t.check("천둥번개는 구름, 빗줄기, 번쩍임이 움직인다", {name for name, *_ in first} == {"sky-drift", "sky-fall", "sky-flash"} and all(state == "running" for *_, state in first), first)
    server.home["weather"]["now"]["temp"] = 3.2
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page, 300)
    after = moves()
    t.check("새 값을 받아 다시 그려도 움직임이 이어진다", "3°" in page.locator(".weather b").inner_text() and len(after) == len(first) and all(b[1] > a[1] for a, b in zip(first, after)), (first, after))
    page.evaluate("Object.defineProperty(document, 'hidden', { configurable: true, value: true }); document.dispatchEvent(new Event('visibilitychange'))")
    t.check("미니 앱을 떠나면 멈춘다", all(state == "paused" for *_, state in moves()), moves())
    page.evaluate("delete document.hidden; document.dispatchEvent(new Event('visibilitychange'))")
    t.check("돌아오면 다시 움직인다", all(state == "running" for *_, state in moves()), moves())
    capture.turn(page, "시장")
    t.check("다른 페이지를 보면 멈춘다", all(state == "paused" for *_, state in moves()), moves())
    context.close()


def sheet(page, *days, place: str = ".ledger") -> None:
    """`place`의 달력 단추를 눌러 `days`의 날짜를 차례로 고르고 확인한다. 달(YYYY-MM) 하나를 주면 그 달 전체를 고른다."""
    page.locator(f"{place} .period").click()
    for day in days:
        while page.locator(".period-card .month h4").inner_text() != f"{int(day[:4])}년 {int(day[5:7])}월":
            shown = [int(n) for n in re.findall(r"\d+", page.locator(".period-card .month h4").inner_text())]
            page.locator(".period-card .prev" if shown > [int(day[:4]), int(day[5:7])] else ".period-card .next").click()
            page.wait_for_timeout(600)
        page.locator(f'.period-card [data-day="{day}"]' if len(day) == 10 else ".period-card .reset").click()
    page.locator(".period-card .ok").click()
    capture.settle(page)


def periods(t: Bench) -> None:
    """거래 상세 내역 화면의 달력 단추로 고른 기간."""
    server, context, page = t.open()
    ledger(page)
    name, box, hint = page.locator(".ledger h3"), page.locator(".period-card"), page.locator(".period-card .hint")
    cell = lambda date: box.locator(f'[data-day="{date}"]')
    entries = server.home["entries"]
    def fits(first, last):
        """화면의 합계와 거래가 `first`부터 `last`까지의 거래와 맞는지."""
        own = [e for e in entries if first <= e["date"] <= last]
        total = {kind: sum(e["amount"] for e in own if e["kind"] == kind) for kind in ("spend", "income")}
        while page.locator(".home-entries .more").count():
            page.locator(".home-entries .more").click()
        lines = sorted(text.split(" · ")[0] for text in page.locator(".home-entries .asset-item > :first-child small").all_inner_texts())
        got = (page.locator(".ledger .home-total").inner_text(), lines)
        return got == (f"지출 {total['spend']:,}원 수입 {total['income']:,}원", sorted(f"{e['date'][5:7]}/{e['date'][8:]} {e['time']}".strip() for e in own)), (got, total, len(own))
    order = page.evaluate("[...document.querySelector('.ledger').children].slice(0, 4).map((n) => n.className.split(' ')[0] || n.tagName)")
    t.check("맨 위에 기간 이름과 달력 단추가 있고 펼친 달력은 없다", order[:2] == ["H3", "home-total"] and page.locator(".ledger h3 .period svg").count() == 1 and page.locator(".ledger .grid, .ledger .month").count() == 0, order)
    t.check("처음에는 그 달 전체다", name.inner_text() == "11월 전체", name.inner_text())
    t.check("달 전체의 합계와 거래", *fits("2026-11-01", "2026-11-30"))

    page.locator(".ledger .period").click()
    marked = lambda: page.evaluate("[document.querySelector('.period-card .start')?.dataset.day, document.querySelector('.period-card .end')?.dataset.day]")
    t.check("달력 상자는 보던 기간을 고른 채 연다", marked() == ["2026-11-01", fixtures.TODAY] and hint.inner_text() == "11월 전체" and cell("2026-11-20").is_disabled(), (marked(), hint.inner_text()))
    t.shot(page, "period-sheet-390")
    cell("2026-11-12").click()
    t.check("날짜를 누르면 시작 날짜가 된다", marked() == ["2026-11-12", None] and "11월 12일 (목) · 끝 날짜를 누르면 기간" == hint.inner_text() and box.locator(".ok").is_enabled(), hint.inner_text())
    cell("2026-11-09").click()
    t.check("시작보다 앞을 누르면 시작 날짜를 다시 고른다", marked() == ["2026-11-09", None], marked())
    box.locator(".close").click()
    t.check("닫으면 보던 기간 그대로다", box.count() == 0 and name.inner_text() == "11월 전체", name.inner_text())

    sheet(page, "2026-11-02")
    t.check("날짜 하나만 고르면 그날의 합계와 거래", *fits("2026-11-02", "2026-11-02"))
    t.check("고른 날짜의 이름", name.inner_text() == "11월 2일 (월)", name.inner_text())
    sheet(page, "2026-11-13", "2026-11-13")
    t.check("같은 날짜를 두 번 눌러도 하루다", name.inner_text() == "11월 13일 (금)", name.inner_text())

    sheet(page, "2026-11-09", "2026-11-17")
    t.check("고른 기간의 이름과 날수", name.inner_text() == "11월 9일 ~ 17일 · 9일", name.inner_text())
    t.shot(page, "period-390", True)
    t.check("고른 기간의 합계와 거래", *fits("2026-11-09", "2026-11-17"))
    page.locator(".ledger .period").click()
    server.home["memos"].append({"target": "x", "text": "새 메모", "state": "done", "reply": "적었어요"})
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page, 700)
    t.check("새 값을 받아도 고른 기간과 열린 달력 상자를 그대로 둔다", name.inner_text().startswith("11월 9일 ~ 17일") and marked() == ["2026-11-09", "2026-11-17"], (name.inner_text(), marked()))
    box.locator(".close").click()
    sheet(page, "2026-10-25", "2026-11-03")
    t.check("두 달에 걸친 기간", name.inner_text() == "10월 25일 ~ 11월 3일 · 10일", name.inner_text())
    t.check("두 달에 걸친 기간의 합계와 거래", *fits("2026-10-25", "2026-11-03"))
    sheet(page, "2026-10")
    t.check("한 달 전체를 누르면 보고 있는 달 전체다", name.inner_text() == "10월 전체" and "ledger=2026-10" in page.url, (name.inner_text(), page.url))
    t.check("지난 달 전체의 합계와 거래", *fits("2026-10-01", "2026-10-31"))
    sheet(page, "2026-11")
    t.check("이번 달 전체로 돌아온다", name.inner_text() == "11월 전체", name.inner_text())
    context.close()


def spans(t: Bench) -> None:
    """자산 페이지의 기간 단추로 고른 기간의 그림."""
    server, context, page = t.open()
    capture.turn(page, "자산")
    place, name = ".asset-charts", page.locator(".asset-charts .period span")
    tabs, slide = page.locator(".asset-tabs .tabline > button"), lambda i: page.locator(".money-charts .slide").nth(i)
    entries, worth = server.home["entries"], {one["date"]: one for one in server.home["worth"]}
    t.check("처음에는 이번 달 전체다", name.inner_text() == "11월 전체", name.inner_text())
    sheet(page, "2026-11-02", place=place)
    t.check("날짜 하나를 고르면 그날의 막대다", name.inner_text() == "11월 2일 (월)" and sum(kinds(page).values()) == sum(e["amount"] for e in entries if e["kind"] == "spend" and e["date"] == "2026-11-02"), (name.inner_text(), kinds(page)))
    sheet(page, "2026-11-13", place=place)
    tabs.nth(2).click()
    capture.settle(page, 700)
    pile = lambda first, last: sum(e["amount"] for e in entries if e["kind"] == "spend" and first <= e["date"] <= last)
    now, old = pile("2026-11-01", "2026-11-13"), pile("2026-10-01", "2026-10-13")
    text = slide(2).inner_text()
    t.check("날짜를 고르면 지난달 비교는 그날까지를 견준다", tabs.nth(2).inner_text() == "지난달 비교" and "11월 1일~13일 지출" in text and f"{now:,}원" in text and f"10월보다 {now - old:,}원 더 씀" in text, text)
    tabs.nth(0).click()
    capture.settle(page, 700)
    whole = lambda date: worth[date]["invest"] + worth[date]["bank"]
    text, change = slide(0).inner_text(), whole("2026-11-13") - whole("2026-11-12")
    t.check("날짜를 고르면 총자산은 그날의 기록이다", f"{whole('2026-11-13'):,}원" in text and f"11.12보다 {abs(change):,}원 {'늘어남' if change > 0 else '줄어듦'}" in text, (text, change))
    sheet(page, "2026-11-15", place=place)
    t.check("기록이 없는 휴장일은 바로 앞 기록과 그 날짜를 쓴다", f"{whole('2026-11-13'):,}원" in slide(0).inner_text() and "11.13 ·" in slide(0).inner_text() and tabs.nth(0).get_attribute("class") == "on", slide(0).inner_text())

    sheet(page, "2026-11-09", "2026-11-17", place=place)
    t.check("고른 기간의 이름과 날수", name.inner_text() == "11월 9일 ~ 17일 · 9일", name.inner_text())
    text, change = slide(0).inner_text(), whole("2026-11-17") - whole("2026-11-09")
    t.check("기간의 총자산은 첫 기록과 견준다", f"{whole('2026-11-17'):,}원" in text and f"11.9보다 {abs(change):,}원 {'늘어남' if change > 0 else '줄어듦'}" in text, (text, change))
    tabs.nth(2).click()
    capture.settle(page, 700)
    now, old = pile("2026-11-09", "2026-11-17"), pile("2026-10-31", "2026-11-08")
    text = slide(2).inner_text()
    t.check("기간의 지출은 바로 앞의 같은 날수와 견준다", tabs.nth(2).inner_text() == "앞 기간 비교" and "11.9~11.17 지출" in text and f"{now:,}원" in text and f"앞 9일보다 {abs(now - old):,}원 {'더 씀' if now > old else '덜 씀'}" in text, (text, now, old))
    t.shot(page, "span-390")
    page.locator("[data-open=ledger]").last.click()
    capture.settle(page)
    t.check("거래 상세 내역은 그림의 기간을 거르지 않고 연다", page.locator(".ledger h3").inner_text() == "11월 9일 ~ 17일 · 9일" and page.locator(".ledger .all").count() == 0, page.locator(".ledger h3").inner_text())
    context.close()


def checks(t: Bench) -> None:
    """매일 하는 일은 체크리스트로 보이고, 누르면 그날의 체크를 보낸다."""
    server, context, page = t.open()
    day, task = page.locator(".home-day"), page.locator(".home-day .task", has_text="아침 운동")
    t.check("매일 하는 일은 일정이 아니라 체크리스트에 있다", "체크리스트 0/2" in day.inner_text() and page.locator(".home-day .rows").nth(0).locator(".task").count() == 2 and "아침 운동" not in page.locator(".home-day .rows").nth(1).inner_text(), day.inner_text())
    layout = page.evaluate("[...document.querySelectorAll('.home-day .task')].map((n) => [n.querySelector('small').textContent, [...n.children].slice(1).map((c) => c.tagName).join()])")
    t.check("시각은 모두 이름 아래에, 오른쪽에는 체크 표시만 있다", layout == [["07:30", "svg"], ["13:00", "svg"], ["10:30 · 회의실", ""], ["19:00 · 모임 장소", "svg"], ["시각 미정", "svg"]], layout)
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
    meeting = page.locator(".home-day .task", has_text="저녁 모임")
    meeting.click()
    capture.settle(page)
    t.check("일정도 체크한다", ("/act", {"action": "check", "date": fixtures.TODAY, "time": "19:00", "title": "저녁 모임", "done": True}) in server.home_asked and meeting.get_attribute("aria-checked") == "true" and "일정 1/2" in day.inner_text(), day.inner_text())
    meeting.click()
    capture.settle(page)
    acts = lambda: len([path for path, _ in server.home_asked if path == "/act"])
    asked = acts()
    page.locator(".home-day .task", has_text="정기 회의").click()
    t.check("체크할 수 없는 일정은 누를 수 없다", acts() == asked)
    # 두 일을 이어 누르고 첫 답이 늦어도 두 체크가 모두 남는다.
    held = []
    context.route(f"{capture.HOME_URL}/act", lambda route: held.append(route) if not held else route.fallback())
    task.click()
    page.locator(".home-day .task", has_text="물 마시기").click()
    page.wait_for_timeout(300)
    t.check("앞 답을 받기 전에는 뒤 체크를 보내지 않고, 누른 표시는 둘 다 보인다", len(held) == 1 and page.locator(".home-day .task.on").count() == 2, len(held))
    held[0].fallback()
    capture.settle(page)
    t.check("이어 누른 체크가 모두 남는다", "체크리스트 2/2" in day.inner_text() and [c["state"] for c in server.home["checks"] if c["date"] == fixtures.TODAY] == ["done", "done"], day.inner_text())
    context.unroute(f"{capture.HOME_URL}/act")
    task.click()
    page.locator(".home-day .task", has_text="물 마시기").click()
    capture.settle(page)
    server.home_status = 503
    task.click()
    capture.settle(page)
    t.check("적지 못했으면 누르기 전으로 돌린다", page.locator(".toast").count() == 1 and page.locator(".home-day .task.on").count() == 0)
    server.home_status = None
    page.locator('.home [data-day="2026-11-18"]').click()
    t.check("지난 날의 기록을 보인다", "안 했어요" in day.inner_text() and "체크리스트 0/2" in day.inner_text(), day.inner_text())
    page.locator('.home [data-day="2026-11-17"]').click()
    t.check("지난 날에 한 일", "체크리스트 2/2" in day.inner_text() and "했어요" not in day.inner_text(), day.inner_text())
    page.locator('.home [data-day="2026-11-20"]').click()
    t.check("오지 않은 날에는 체크리스트가 없다", "체크리스트" not in day.inner_text(), day.inner_text())
    context.close()

    server, context, page = t.open(setup=lambda server: server.home["events"].append({"date": "2026-11-20", "time": "", "title": "대금 납부", "place": "", "state": "open"}))
    day = page.locator(".home-day")
    page.locator('.home [data-day="2026-11-20"]').click()
    day.locator(".task", has_text="대금 납부").click()
    capture.settle(page)
    t.check("앞날의 할 일을 끝내면 오늘 한 일로 옮기고 알린다", "대금 납부" not in day.inner_text() and page.locator(".toast").inner_text() == "오늘 한 일로 옮겼어요", (day.inner_text(), page.locator(".toast").all_inner_texts()))
    page.locator(f'.home [data-day="{fixtures.TODAY}"]').click()
    t.check("옮긴 일은 오늘에 체크된 채로 있다", day.locator(".task", has_text="대금 납부").get_attribute("aria-checked") == "true", day.inner_text())
    context.close()


def bell(page) -> None:
    """머리 상자의 알림 단추로 알림 화면을 연다."""
    page.locator(".alert-bell").click()
    capture.settle(page)


def offers(page) -> None:
    """알림 화면의 제안 탭을 연다."""
    bell(page)
    page.locator(".alerts-page .tabline button").nth(1).click()
    capture.settle(page, 900)


def briefing(t: Bench) -> None:
    """탭마다 맨 위의 요약 카드와 접기."""
    server, context, page = t.open()
    box, head = page.locator(".home-brief"), page.locator(".home-brief h3 button")
    text = box.inner_text()
    t.check("오늘 브리핑은 요약과 갈래를 보인다", all(word in text for word in ("오늘 브리핑", "서류를 챙겨야", "일정과 할 일", "19:00 저녁 모임", "겉옷")) and text.count("서류를 챙겨야") == 1, text)
    t.check("달력 위에 있고 화면의 3분의 1을 넘지 않는다", box.bounding_box()["y"] < page.locator(".home .home-key").bounding_box()["y"] and box.bounding_box()["height"] < 290, box.bounding_box())
    t.shot(page, "briefing-390")
    dot, card = page.locator("#page-name .brief-dot"), page.locator("#report > .page:not(.off) .brief")
    folded = lambda: json.loads(page.evaluate("localStorage.getItem('briefs-folded')"))
    lit = lambda: "new" in dot.get_attribute("class").split()
    t.check("편 카드에는 점이 없다", dot.count() == 0)
    page.emulate_media(reduced_motion="no-preference")
    # 카드의 움직임을 멈추고 아홉 곳으로 옮기며 폭을 잰 뒤, 끝까지 움직이게 한다.
    trace = """async (selector) => { document.querySelector(selector.includes('leaving') ? '.home-brief h3 button' : '.brief-dot').click();
      const node = document.querySelector(selector), [move] = node.getAnimations(), { duration } = move.effect.getTiming();
      move.pause();
      const seen = [0, 1, 2, 3, 4, 5, 6, 7, 7.99].map((n) => { move.currentTime = duration * n / 8; return Math.round(node.getBoundingClientRect().width); });
      move.play();
      await move.finished;
      await new Promise(requestAnimationFrame);
      return seen; }"""
    sizes = page.evaluate(trace, "body > .brief.leaving")
    t.check("접으면 카드가 점으로 줄어들고 사라진다", sizes == sorted(sizes, reverse=True) and sizes[0] > 250 and sizes[-1] < 60 and page.locator("body > .brief").count() == 0, sizes)
    sizes = page.evaluate(trace, ".home-brief .brief")
    t.check("점을 누르면 카드가 점에서 커진다", sizes == sorted(sizes) and sizes[0] < 150 and sizes[-1] > 300, sizes)
    page.evaluate("document.querySelector('.home-brief h3 button').click()")
    page.wait_for_timeout(130)
    t.shot(page, "briefing-folding-390")
    page.emulate_media(reduced_motion="reduce")
    capture.settle(page)
    spot, name = dot.locator("i").bounding_box(), page.evaluate("() => { const range = document.createRange(); range.selectNodeContents(document.querySelector('#page-name').firstChild); const box = range.getBoundingClientRect(); return [box.right, box.top, box.bottom]; }")
    t.check("접으면 카드와 그 자리가 없어진다", box.bounding_box()["height"] == 0 and page.locator(".home .brief").count() == 0 and "서류를 챙겨야" not in page.locator("body").inner_text())
    t.check("페이지 이름 바로 오른쪽에 작은 점이 남는다", dot.count() == 1 and not lit() and 4 < spot["x"] - name[0] < 24 and spot["width"] <= 12 and name[1] < spot["y"] and spot["y"] + spot["height"] < name[2], (spot, name))
    t.check("기기에는 접은 카드의 이름과 쓴 때만 남는다", folded() == {"today": fixtures.TODAY} and not [body for path, body in server.home_asked if path == "/act"], folded())
    t.shot(page, "briefing-dot-390")
    page.reload(wait_until="networkidle")
    capture.settle(page)
    t.check("새로 열어도 접혀 있다", dot.is_visible() and page.locator(".page.home .brief").count() == 0)
    dot.click()
    capture.settle(page)
    t.check("점을 누르면 카드가 다시 나오고 점이 없어진다", "저녁 모임" in box.inner_text() and dot.count() == 0 and folded() == {}, box.inner_text())

    told = server.home["digests"]
    for tab, name, kept, title, at in (("목표", "goals", "goals", "목표 요약", "11/19 06:03"), ("라이프", "life", "life", "라이프 요약", "11/19 10:03"), ("자산", "nasdaq", "invest", "투자 요약", max(one["at"] for name, one in told.items() if name in ("nasdaq", "biotech"))[5:16].replace("-", "/").replace("T", " "))):
        capture.turn(page, tab)
        given = told.get(name, server.home["life"]["body"])
        lines = [line for line in card.inner_text().split("\n") if line]
        want = [title, at, given["lead"], given["text"]] if tab != "자산" else [title, at, given["lead"], told["biotech"]["lead"], "나스닥", given["text"], "바이오", told["biotech"]["text"]]
        t.check(f"{tab} 탭 맨 위에 요약 카드가 있다", lines[:len(want)] == want and card.evaluate("(node) => !node.previousElementSibling && (!node.nextElementSibling || getComputedStyle(node.nextElementSibling, '::before').display === 'none')"), lines)
        t.shot(page, f"brief-{name}-390")
        card.locator("h3 button").click()
        capture.settle(page)
        t.check(f"{tab} 탭의 카드도 점으로 접는다", card.count() == 0 and dot.is_visible() and dot.get_attribute("aria-label") == f"{title} 펴기" and kept in folded(), folded())
        t.shot(page, f"brief-{name}-dot-390")
    for tab, seen in (("시장", 0), ("홈", 0), ("라이프", 1)):
        capture.turn(page, tab)
        t.check(f"{tab} 탭에는 그 탭에서 접은 카드의 점만 있다", dot.count() == seen and (not seen or dot.get_attribute("aria-label") == "라이프 요약 펴기"), dot.count())
    capture.turn(page, "자산")
    told["nasdaq"] |= {"at": "2026-11-19T22:10:00+09:00", "lead": "새로 쓴 투자 요약이에요."}
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page)
    t.check("접은 뒤 새 글을 받으면 점이 밝아진다", lit() and card.count() == 0 and "새 글" in dot.get_attribute("aria-label"), dot.get_attribute("aria-label"))
    t.shot(page, "brief-new-390")
    dot.click()
    capture.settle(page)
    t.check("밝은 점을 누르면 새 글이 나온다", "새로 쓴 투자" in card.inner_text() and dot.count() == 0)
    context.close()

    server, context, page = t.open(setup=lambda server: server.home.update(digests={}, briefing=None))
    t.check("글이 없으면 카드와 자리가 없다", page.locator(".home-brief").bounding_box()["height"] == 0 and page.locator(".page:not(.life) .brief, .brief-dot").count() == 0)
    context.close()


# 일정 상자에서 화면이나 상자를 벗어난 요소와 두 줄로 접힌 글씨. 적는 칸 묶음은 위아래로 밀어 보므로 가로만 본다.
SHEET = """() => { const bad = [], card = document.querySelector(".schedule-sheet .card"), box = card.getBoundingClientRect(), facts = card.querySelector(".facts");
  if (box.left < 0 || box.right > innerWidth || box.top < 0 || box.bottom > visualViewport.height + 0.5) bad.push("상자가 화면 밖");
  if (facts.scrollWidth > facts.clientWidth) bad.push("칸 묶음 폭 " + facts.scrollWidth);
  for (const node of card.querySelectorAll("*")) {
    const at = node.getBoundingClientRect(); if (!at.width || node.closest("svg")) continue;
    if (at.left < box.left - 0.5 || at.right > box.right + 0.5) bad.push(node.className + " 밖으로 " + Math.round(at.right));
    if (!node.matches("b, span, small, button, p, h3") || !node.textContent.trim() || !node.matches("h3") && node.children.length) continue;
    const range = document.createRange(); range.selectNodeContents(node.matches("h3") ? node.firstChild : node);
    if (new Set([...range.getClientRects()].map((r) => Math.round(r.top))).size > 1) bad.push("접힘 " + node.textContent);
  }
  return [...new Set(bad)]; }"""


def planned(server) -> None:
    """일정을 고칠 수 있는 서버의 홈 값."""
    fixtures.home_plan(server.home)


def goal_tags(t: Bench) -> None:
    """목표가 같은 일정은 홈과 월 달력의 날짜 상자에서 목표 스티커 하나 아래에 묶인다."""
    plans = [("09:00", "[가족 여행] 숙소 고르기", "open"), ("10:00", "[이사] 짐 목록 쓰기", "open"), ("11:00", "[가족 여행] [마감] 환전하기", "open"), ("12:00", "점심 약속", ""), ("", "[마감] 서류 내기", "open")]
    def setup(server):
        planned(server)
        server.home["events"] = [{"date": fixtures.TODAY, "time": time, "title": title, "place": "", "state": state, "id": None} for time, title, state in plans]
    server, context, page = t.open(setup=setup)
    seen = lambda box: page.evaluate("(box) => [...document.querySelectorAll(`${box} .goal-tag, ${box} .task:not([data-kind=checks], :has([data-kind=checks]))`)].map((n) => n.matches('.goal-tag') ? `# ${n.textContent}` : n.querySelector('strong').textContent)", box)
    want = ["점심 약속", "서류 내기", "# 가족 여행", "숙소 고르기", "환전하기", "# 이사", "짐 목록 쓰기"]
    t.check("목표 없는 일정을 먼저, 목표가 같은 일정은 그 아래에 스티커 하나로 묶는다", seen(".home-day") == want, seen(".home-day"))
    t.check("일정에 꺽쇠와 마감 표시가 없다", not any(mark in page.locator(".home-day").inner_text() for mark in ("[", "마감")), page.locator(".home-day").inner_text())
    page.evaluate("scroller.scrollTo(0, document.querySelector('.home-day').getBoundingClientRect().top + scroller.scrollTop - 90)")
    t.shot(page, "goal-tags-390")
    page.locator(".home-day .task", has_text="환전하기").click()
    sent = lambda: [body for path, body in server.home_asked if path == "/act"]
    t.check("묶인 일정을 체크하면 서버가 보낸 제목으로 적는다", soon(page, lambda: len(sent()) == 1) and sent()[0]["title"] == "[가족 여행] [마감] 환전하기", sent())
    page.locator(".home-key .period").click()
    page.wait_for_selector(".month-page .month")
    capture.settle(page)
    page.locator(f'.month-page [data-day="{fixtures.TODAY}"]').click()
    t.check("월 달력의 날짜 상자도 똑같이 묶는다", seen(".day-sheet") == want, seen(".day-sheet"))
    t.shot(page, "goal-tags-month-390")
    context.close()


def schedule(t: Bench) -> None:
    """고른 날짜에 일정을 더하고 고치고 지운다."""
    server, context, page = t.open(setup=planned)
    day, sheet, ask, add = page.locator(".home-day .list"), page.locator(".schedule-sheet"), page.locator(".home-confirm"), page.locator("[data-add]")
    save, state = sheet.locator(".send"), sheet.locator("[role=status]")
    row = lambda name: page.locator(".home-day .task", has_text=name)
    cell = lambda date: page.locator(f'.home [data-day="{date}"]')
    acts = lambda: [body for path, body in server.home_asked if path == "/act" and body.get("do") != "photo"]
    sent = lambda: {name: value for name, value in acts()[-1].items() if name != "action"}
    kind = lambda name: sheet.locator(".tabs button", has_text=name).click()
    lines = lambda: page.evaluate("[...document.querySelectorAll('.schedule-sheet .line')].filter((n) => n.offsetHeight).map((n) => [...n.querySelectorAll('span, b, small')].filter((one) => one.offsetHeight && one.textContent).map((one) => one.textContent).join(' '))")
    def done():
        save.click()
        sheet.wait_for(state="detached")
        capture.settle(page)
    def fits(name):
        bad = page.evaluate(SHEET)
        t.check(f"{name} 상자에 넘침과 접힘이 없다", not bad, bad)
        t.shot(page, f"schedule-{name}-390")

    page.wait_for_selector(".home-day .task")
    layout = page.evaluate("[...document.querySelectorAll('.home-day .task')].map((n) => [n.querySelector('strong').textContent, [...n.children].map((c) => c.className || c.tagName).join()])")
    t.check("고칠 수 있는 일은 글씨와 체크 표시를 나누고, 투자 업무는 누를 수 없다", layout == [["아침 운동", "edit,tick"], ["물 마시기", "edit,tick"], ["그림 수업", "edit,tick"], ["저녁 모임", "edit,tick"], ["서류 준비", "edit,tick"], ["정기 회의", "DIV"]], layout)
    page.evaluate("scroller.scrollTo(0, document.querySelector('.home-day').getBoundingClientRect().top + scroller.scrollTop - 90)")
    t.shot(page, "schedule-day-390")
    sides = page.evaluate("['.home-day .list .write', '.home-notes .write', '.home-day .tick'].map((name) => { const at = document.querySelector(name + ' svg').getBoundingClientRect(), box = document.querySelector(name).getBoundingClientRect(); return [Math.round(at.right), at.width, box.width, box.height]; })")
    t.check("더하기 단추는 연필 단추와 같은 자리에 같은 크기로 있고, 체크 표시는 40px 넘게 눌린다", sides[0] == sides[1] and sides[2][0] == sides[0][0] and min(sides[2][2:]) >= 40, sides)
    row("서류 준비").locator(".tick").click()
    capture.settle(page)
    t.check("체크 표시를 누르면 체크만 한다", sheet.count() == 0 and acts() == [{"action": "check", "date": fixtures.TODAY, "time": "", "title": "서류 준비", "done": True}] and row("서류 준비").locator(".tick").get_attribute("aria-checked") == "true"
            and "일정 1/3" in day.inner_text(), (acts(), day.inner_text()))

    cell("2026-11-20").click()
    t.check("일정이 없는 날에는 제목과 더하기 단추만 있다", day.inner_text().strip() == "일정" and add.count() == 1, day.inner_text())
    t.shot(page, "schedule-none-390")
    add.click()
    t.check("처음에는 고른 날의 하루 일정이고, 제목을 적어야 저장한다", lines() == ["날짜 11월 20일 (금)", "시각 없음", "장소", "할 일 못 하면 다음 날로 넘어가요"] and save.is_disabled() and sheet.locator(".remove").count() == 0, lines())
    sheet.locator("[name=title]").fill("  치과 진료 ")
    fits("add")
    t.plain(page, ".schedule-sheet")
    asked = len(server.home_asked)
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page)
    t.check("홈을 다시 그려도 적던 제목이 남는다", len(server.home_asked) > asked and sheet.locator("[name=title]").input_value() == "  치과 진료 ")
    page.mouse.click(5, 5)
    t.check("저장하지 않고 닫으면 묻는다", "저장하지 않고 닫을까요?" in ask.inner_text())
    ask.locator(".no").click()
    sheet.locator("[name=time]").fill("15:00")
    sheet.locator("[name=place]").fill("시험치과")
    done()
    t.check("하루 일정은 채운 칸만 보낸다", sent() == {"do": "add", "title": "치과 진료", "first": "2026-11-20", "time": "15:00", "place": "시험치과"} and "치과 진료" in day.inner_text() and page.locator(".toast").count() == 0, sent())

    add.click()
    sheet.locator("[name=title]").fill("발표 준비")
    sheet.locator(".task").click()
    kind("기간")
    t.check("기간은 시작과 끝을 고른다", lines()[:2] == ["시작 11월 20일 (금)", "끝 11월 20일 (금)"], lines())
    sheet.locator("[name=last]").fill("2026-11-18")
    t.check("끝이 시작보다 빠르면 이유를 쓰고 저장하지 않는다", state.inner_text() == "끝나는 날이 시작하는 날보다 빨라요." and save.is_disabled(), state.inner_text())
    sheet.locator("[name=last]").fill("2027-01-04")
    t.check("다른 해의 날짜에는 해를 쓴다", lines()[1] == "끝 2027년 1월 4일 (월)" and not state.is_visible() and save.is_enabled(), lines())
    sheet.locator("[name=last]").fill("")
    t.check("비울 수 없는 날짜를 지우면 고르기 전 날짜로 돌아간다", lines()[1] == "끝 2027년 1월 4일 (월)", lines())
    fits("span")
    done()
    t.check("기간 일정이 보내는 값", sent() == {"do": "add", "title": "발표 준비", "first": "2026-11-20", "last": "2027-01-04", "todo": True}, sent())

    add.click()
    sheet.locator("[name=title]").fill("신청서 내기")
    kind("마감")
    t.check("마감은 할 일이라 묻지 않는다", lines() == ["마감 11월 20일 (금)", "시각 없음", "장소"], lines())
    sheet.locator("[name=last]").fill("2026-12-01")
    done()
    t.check("마감은 마지막 날과 할 일로 보내고, 보던 날짜에 없는 일정은 저장한 사실을 알린다", sent() == {"do": "add", "title": "신청서 내기", "last": "2026-12-01", "todo": True} and page.locator(".toast").inner_text() == "저장했어요", sent())

    add.click()
    sheet.locator("[name=title]").fill("새 수업")
    kind("되풀이")
    t.check("되풀이는 고른 날의 요일에서 시작한다", lines() == ["되풀이 매주 금요일", "시작 11월 20일 (금)", "끝 없음", "시각 없음", "장소", "할 일"], lines())
    seen = []
    for pace, picks in (("매일", {}), ("매월", {"date": "31일"}), ("매월 마지막", {"weekday": "일요일"}), ("매년", {"month": "3월", "date": "13일"})):
        sheet.locator("[name=pace]").select_option(pace)
        for name, value in picks.items():
            sheet.locator(f"[name={name}]").select_option(value)
        seen.append(lines()[0])
        fits({"매일": "daily", "매월": "monthly", "매월 마지막": "last", "매년": "yearly"}[pace])
    t.check("주기마다 고를 칸만 보인다", seen == ["되풀이 매일", "되풀이 매월 31일", "되풀이 매월 마지막 일요일", "되풀이 매년 3월 13일"], seen)
    sheet.locator("[name=month]").select_option("2월")
    sheet.locator("[name=date]").select_option("30일")
    t.check("없는 날짜는 이유를 쓰고 저장하지 않는다", state.inner_text() == "2월에는 30일이 없어요." and save.is_disabled(), state.inner_text())
    sent_rules = []
    for pace, picks in (("매일", {}), ("매주", {"weekday": "화요일"}), ("매월", {"date": "31일"}), ("매월 마지막", {"weekday": "금요일"}), ("매년", {"month": "3월", "date": "13일"})):
        if not sheet.count():
            add.click()
            sheet.locator("[name=title]").fill(f"{pace} 하는 일")
            kind("되풀이")
        sheet.locator("[name=pace]").select_option(pace)
        for name, value in picks.items():
            sheet.locator(f"[name={name}]").select_option(value)
        if pace == "매주":
            sheet.locator("[name=last]").fill("2027-06-15")
            fits("rule")
        done()
        sent_rules.append((sent()["first"], sent().get("last"), sent()["cycle"], sent().get("value")))
    t.check("되풀이 일정이 보내는 값", sent_rules == [("2026-11-20", None, "매일", None), ("2026-11-20", "2027-06-15", "매주", "화요일"), ("2026-11-20", None, "매월", "31일"), ("2026-11-20", None, "매월", "마지막 금요일"), ("2026-11-20", None, "매년", "03/13")], sent_rules)

    row("치과 진료").locator(".edit").click()
    t.check("고치는 상자는 적힌 값으로 열리고 되풀이를 고를 수 없다", sheet.locator("[name=title]").input_value() == "치과 진료" and lines()[:2] == ["날짜 11월 20일 (금)", "시각 15:00"] and sheet.locator(".tabs button").all_inner_texts() == ["하루", "기간", "마감"] and sheet.locator(".rule").count() == 0, lines())
    fits("edit")
    count = len(acts())
    done()
    t.check("바꾼 것이 없으면 보내지 않고 닫는다", len(acts()) == count)
    row("치과 진료").locator(".edit").click()
    sheet.locator("[data-wipe=time]").click()
    sheet.locator("[name=first]").fill("2026-11-21")
    done()
    t.check("바꾼 칸만 보내고, 비운 시각은 빈 글자로 보낸다", sent() == {"do": "edit", "id": 10, "first": "2026-11-21", "time": ""} and row("치과 진료").count() == 0, sent())
    cell("2026-11-21").click()
    t.check("고친 날짜에 있다", "치과 진료\n시각 미정" in day.inner_text(), day.inner_text())

    row("치과 진료").locator(".edit").click()
    sheet.locator(".remove").click()
    count = len(acts())
    t.check("지우기 전에 한 번 묻는다", "이 일정을 지울까요?" in ask.inner_text() and "지난 기록" not in ask.inner_text())
    ask.locator(".no").click()
    t.check("취소하면 보내지 않는다", len(acts()) == count and sheet.count() == 1)
    sheet.locator(".remove").click()
    ask.locator(".yes").click()
    sheet.wait_for(state="detached")
    capture.settle(page)
    t.check("지운다", sent() == {"do": "remove", "id": 10} and row("치과 진료").count() == 0, (sent(), day.inner_text()))

    # 이미 시작한 규칙을 고치면 번호가 바뀐다. 다음 요청은 새 번호로 보낸다.
    page.locator(".home-key .today").click()
    row("그림 수업").locator(".edit").click()
    t.check("시작한 규칙은 시작하는 날과 종류를 보이지 않고 오늘부터 바뀐다고 쓴다", lines()[:2] == ["되풀이 매주 목요일", "끝 2027년 2월 25일 (목)"] and sheet.locator(".tabs").count() == 0 and sheet.locator(".rule").inner_text() == "오늘부터 바뀌고 지난날은 그대로예요.", lines())
    fits("rule-edit")
    sheet.locator("[name=last]").fill("2026-11-10")
    t.check("시작한 규칙은 지난날에 끝낼 수 없다", state.inner_text() == "끝나는 날은 오늘이나 그 뒤여야 해요." and save.is_disabled(), state.inner_text())
    sheet.locator("[data-wipe=last]").click()
    sheet.locator("[name=title]").fill("그림 모임")
    done()
    first = sent()
    row("그림 모임").locator(".edit").click()
    sheet.locator("[name=time]").fill("19:30")
    done()
    t.check("규칙을 고친 뒤에는 새 번호로 보낸다", first == {"do": "edit", "id": 6, "title": "그림 모임", "last": ""} and sent()["id"] not in (6, None) and sent() == {"do": "edit", "id": sent()["id"], "time": "19:30"} and "그림 모임" in day.inner_text(), (first, sent()))
    cell("2026-11-19").click()
    week(page, "prev")
    capture.settle(page, 700)
    t.check("지난날은 앞 규칙의 이름 그대로이고 고칠 수 없다", "11월 12일" in page.locator(".home-day h3").inner_text() and row("그림 수업").count() == 1 and row("그림 수업").locator(".edit").count() == 0, day.inner_text())
    page.locator(".home-key .today").click()
    capture.settle(page, 700)
    row("물 마시기").locator(".edit").click()
    t.check("매일 하는 체크리스트도 고친다", lines()[0] == "되풀이 매일" and lines()[-1] == "할 일 체크리스트에 보여요" and sheet.locator(".task").get_attribute("aria-checked") == "true", lines())
    sheet.locator(".remove").click()
    t.check("시작한 규칙을 지울 때는 지난 기록이 남는다고 쓴다", "오늘부터 보이지 않고 지난 기록은 남아요." in ask.inner_text(), ask.inner_text())
    t.shot(page, "schedule-remove-390")
    ask.locator(".yes").click()
    sheet.wait_for(state="detached")
    capture.settle(page)
    t.check("지운 체크리스트 항목은 오늘 없다", row("물 마시기").count() == 0, day.inner_text())
    t.check("일정은 기기에 남지 않는다", "그림 모임" not in stored(page))

    for date, name, want in (("2026-11-23", "발표 자료 내기", ["마감 11월 23일 (월)", "시각 없음", "장소"]), ("2026-11-28", "짧은 여행", ["시작 11월 28일 (토)", "끝 11월 30일 (월)", "시각 없음", "장소", "할 일"]),
                             ("2026-11-26", "새 모임", ["되풀이 매년 11월 26일", "시작 11월 26일 (목)", "끝 없음", "시각 20:00", "장소", "할 일"])):
        while not cell(date).is_visible() or not page.evaluate("(date) => { const at = document.querySelector(`.home [data-day='${date}']`).getBoundingClientRect(); return at.left >= 0 && at.right <= innerWidth; }", date):
            week(page, "next")
            capture.settle(page, 700)
        cell(date).click()
        row(name).locator(".edit").click()
        t.check(f"처음 값: {name}", lines() == want and sheet.locator("[name=title]").input_value() == name and sheet.locator(".rule").count() == 0, lines())
        page.mouse.click(5, 5)
        t.check(f"바꾸지 않았으면 묻지 않고 닫는다: {name}", sheet.count() == 0 and ask.count() == 0)
    context.close()

    # 적지 못한 요청.
    server, context, page = t.open(setup=planned)
    page.wait_for_selector(".home-day .task")
    before = page.locator(".home-day .list").inner_html()
    sheet, ask, state, save = page.locator(".schedule-sheet"), page.locator(".home-confirm"), page.locator(".schedule-sheet [role=status]"), page.locator(".schedule-sheet .send")
    held = []
    context.route(f"{capture.HOME_URL}/act", lambda route: route.fallback() if route.request.post_data_json.get("do") == "photo" else held.append(route))
    page.locator(".home-day .task", has_text="저녁 모임").locator(".edit").click()
    sheet.locator("[name=title]").fill("바꾼 모임")
    for number, (status, why) in enumerate(((503, "저장하지 못했어요. 다시 눌러 주세요."), (400, "이 제목이나 날짜로는 저장할 수 없어요."))):
        save.click()
        page.wait_for_timeout(200)
        t.check(f"{status}: 기다리는 동안 단추를 잠근다", save.is_disabled() and sheet.locator(".remove").is_disabled() and state.inner_text() == "저장하고 있어요." and len(held) == number + 1, state.inner_text())
        held[number].fulfill(status=status, body="{}", headers=capture.JSON_HEAD)
        capture.settle(page)
        t.check(f"{status}: 화면은 누르기 전 그대로이고, 상자에 적던 값과 이유가 남는다", page.locator(".home-day .list").inner_html() == before and state.inner_text() == why and sheet.locator("[name=title]").input_value() == "바꾼 모임" and save.is_enabled(), state.inner_text())
    t.shot(page, "schedule-failed-390")
    asked = len(server.home_asked)
    server.home["schedules"] = [one for one in server.home["schedules"] if one["title"] != "저녁 모임"]
    fixtures.home_dates(server.home)
    save.click()
    page.wait_for_timeout(200)
    held[2].fulfill(status=404, body="{}", headers=capture.JSON_HEAD)
    capture.settle(page, 300)
    t.check("404: 상자를 닫고 이유를 알리고 홈 값을 다시 받는다", sheet.count() == 0 and page.locator(".toast").inner_text() == "이미 지웠거나 끝난 일정이에요." and len(server.home_asked) > asked and "저녁 모임" not in page.locator(".home-day .list").inner_text())
    page.locator(".home-day .task", has_text="서류 준비").locator(".edit").click()
    sheet.locator(".remove").click()
    ask.locator(".yes").click()
    page.wait_for_timeout(200)
    held[3].fulfill(status=504, body="", headers=capture.JSON_HEAD)
    capture.settle(page)
    t.check("지우지 못하면 일정이 남는다", state.inner_text() == "지우지 못했어요. 다시 눌러 주세요." and page.locator(".home-day .task", has_text="서류 준비").count() == 1, state.inner_text())
    context.close()

    # 일정을 고칠 수 없는 서버의 홈 값.
    server, context, page = t.open()
    list_ = page.locator(".home-day .list")
    page.wait_for_selector(".home-day .task")
    t.check("`schedules`가 없으면 더하기 단추와 고치기가 없다", page.locator(".page.home :is([data-add], .edit, .tick)").count() == 0 and list_.locator(":scope > .head").count() == 0 and list_.locator(".task[role=checkbox]").count() == 4)
    page.locator('.home [data-day="2026-11-20"]').click()
    t.check("`schedules`가 없고 할 일도 없는 날의 안내", list_.inner_html() == '<div class="empty">할 일이 없어요</div>', list_.inner_html())
    context.close()

    # 좁은 화면과 긴 값, 자판이 올라온 화면.
    for width in (360, 390):
        def setup(server):
            tight(server)
            planned(server)
            server.home["schedules"][3] |= {"title": "제목이 아주 길어서 한 줄에 다 들어가지 않는 일정의 이름", "place": "이름이 아주 길어서 한 줄에 다 들어가지 않는 모임 장소"}
            server.home["schedules"][5] |= {"title": "띄어쓰지않고길게이어쓴제목" * 4, "last": "2027-12-23"}
            fixtures.home_dates(server.home)
        server, context, page = t.open(width=width, setup=setup)
        sheet = page.locator(".schedule-sheet")
        page.wait_for_selector(".home-day .task")
        bad = page.evaluate(LAYOUT)
        t.check(f"{width}px 홈에 넘침·접힘·잘림이 없다", not bad, bad)
        page.evaluate("scroller.scrollTo(0, document.querySelector('.home-day').getBoundingClientRect().top + scroller.scrollTop - 90)")
        t.shot(page, f"schedule-tight-{width}")
        page.locator(".home-day .edit", has_text="띄어쓰지않고").click()
        for pace in ("매주", "매월 마지막", "매년"):
            sheet.locator("[name=pace]").select_option(pace)
            bad = page.evaluate(SHEET)
            t.check(f"{width}px {pace} 상자에 넘침과 접힘이 없다", not bad, bad)
        t.shot(page, f"schedule-tight-rule-{width}")
        sheet.locator("[name=place]").focus()
        page.evaluate("Object.defineProperty(visualViewport, 'height', { value: 330, configurable: true }); visualViewport.dispatchEvent(new Event('resize'))")
        ends = page.evaluate("['h3', '[name=place]', '.act'].map((name) => { const at = document.querySelector('.schedule-sheet ' + name).getBoundingClientRect(); return [at.top, at.bottom]; })")
        t.check(f"{width}px에서 자판이 올라와도 제목, 적던 칸, 단추가 보인다", all(top >= 0 and bottom <= 330 for top, bottom in ends) and all(a[1] <= b[0] for a, b in zip(ends, ends[1:])), ends)
        t.shot(page, f"schedule-keyboard-{width}")
        context.close()


def picture(size: tuple, turned: bool = False) -> dict:
    """기기에서 고를 사진. 보이는 모양의 왼쪽 위가 빨간색이다. `turned`면 눕혀 저장하고 방향과 촬영한 곳을 적는다."""
    image = Image.new("RGB", size, (70, 110, 140))
    ImageDraw.Draw(image).rectangle((0, 0, size[0] // 3, size[1] // 3), fill=(220, 40, 40))
    exif = Image.Exif()
    if turned:
        image = image.transpose(Image.Transpose.ROTATE_90)
        exif[0x0112] = 6
        exif.get_ifd(0x8825).update({1: "N", 2: (12.0, 34.0, 56.0)})
    out = io.BytesIO()
    image.save(out, "JPEG", exif=exif)
    return {"name": "shot.jpg", "mimeType": "image/jpeg", "buffer": out.getvalue()}


def notes(t: Bench) -> None:
    """고른 날짜의 메모와 사진 보기, 쓰기, 고치기, 지우기."""
    server, context, page = t.open()
    box, sheet, ask, pen = page.locator(".home-notes"), page.locator(".home-note"), page.locator(".home-confirm"), page.locator(".home-notes .write")
    asked = lambda what: [body for path, body in server.home_asked if path == "/act" and body.get("do") == what]
    shown = "(node) => [...node.querySelectorAll('img')].filter((img) => img.naturalWidth).length"
    t.check("메모가 화면에 보이기 전에는 사진을 받지 않는다", not asked("photo"), asked("photo"))
    page.evaluate("scroller.scrollTo(0, document.querySelector('.home-notes').getBoundingClientRect().top + scroller.scrollTop - 90)")
    capture.settle(page)
    t.check("메모는 글과 사진을 보인다", "새로 생긴 가게" in box.inner_text() and box.evaluate(shown) == 3 and page.locator(".home-weeks [data-day]").first.locator(".marks").count() == 1, box.inner_text())
    t.check("아이폰에서 받은 사진은 아래에 찍은 시각과 장소를 쓴다", box.locator(".photos > div").evaluate_all("(list) => list.map((one) => one.innerText.trim())") == ["", "12:38 시험시 가나구 하나동", "12:52"], box.inner_text())
    t.shot(page, "notes-390")
    server.home["notices"] = [{"id": "n", "kind": "stale", "text": "새 알림이에요.", "date": fixtures.TODAY, "at": "2026-11-19T23:46:00+09:00"}]
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page)
    t.check("홈을 다시 그려도 사진은 한 번만 받는다", sorted(one["photo"] for one in asked("photo")) == ["p1", "p2", "p3"] and box.evaluate(shown) == 3, asked("photo"))
    t.check("메모와 사진은 기기에 남지 않는다", "점심" not in stored(page) and "base64" not in stored(page))
    box.locator(".photo").first.click()
    t.check("사진을 누르면 크게 본다", page.locator(".viewer img").evaluate("(img) => img.naturalWidth") > 800)
    page.locator(".viewer").click()

    page.locator('.home [data-day="2026-11-17"]').click()
    t.check("글만 있는 메모는 글만 보인다", box.locator("p").inner_text() == "우산을 두고 나왔다.\n돌아오는 길에 비가 그쳤다.", box.inner_text())
    page.locator('.home [data-day="2026-11-18"]').click()
    t.check("메모가 없는 날에는 제목과 연필 단추만 있다", box.inner_text() == "메모" and pen.get_attribute("aria-label") == "메모 쓰기", box.inner_text())
    t.shot(page, "notes-none-390")

    box.locator(".write").click()
    area, save, state = sheet.locator("textarea"), sheet.locator(".send"), sheet.locator("[role=status]")
    t.check("비어 있으면 저장할 수 없다", save.is_disabled() and "11월 18일 (수) 메모" in sheet.inner_text(), sheet.inner_text())
    t.plain(page, ".home-note")
    area.fill("쓰던 글")
    server.home["notices"] = []
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page)
    t.check("홈을 다시 그려도 쓰던 글이 남는다", area.input_value() == "쓰던 글")
    page.mouse.click(5, 5)
    t.check("저장하지 않은 글이 있으면 닫기 전에 묻는다", "저장하지 않고 닫을까요?" in ask.inner_text())
    ask.locator(".no").click()
    sheet.locator("input").set_input_files([picture((1800, 2400), True), picture((800, 600)), {"name": "broken.heic", "mimeType": "image/heic", "buffer": b"none"}])
    page.wait_for_function("document.querySelectorAll('.home-note .photo').length === 2")
    t.check("열지 못한 사진을 알린다", state.inner_text() == "사진 1장은 열 수 없는 형식이에요.", state.inner_text())
    t.shot(page, "note-sheet-390")

    # 둘째 사진만 답을 받지 못한다.
    count, seen = [0], []
    def second(route):
        if (route.request.post_data_json or {}).get("do") != "attach":
            return route.fallback()
        count[0] += 1
        seen.append(state.inner_text())
        return route.fulfill(status=504, body="", headers=capture.JSON_HEAD) if count[0] == 2 else route.fallback()
    context.route(f"{capture.HOME_URL}/act", second)
    save.click()
    page.wait_for_function("document.querySelector('.home-note [role=status]').textContent.includes('보내지 못했어요')")
    t.check("보내는 동안 몇째 사진인지 보인다", seen == ["사진을 보내고 있어요. 1/2", "사진을 보내고 있어요. 2/2"], seen)
    t.check("일부만 보내면 상자를 열어 두고 남은 수를 쓴다", state.inner_text().startswith("사진 1장을 보내지 못했어요") and sheet.locator(".photo.lost").count() == 1 and area.is_enabled(), state.inner_text())
    t.shot(page, "note-lost-390")
    save.click()
    sheet.wait_for(state="detached")
    capture.settle(page)
    added, sent = asked("add"), asked("attach")
    t.check("다시 저장하면 남은 사진만 보낸다", len(added) == 1 and (added[0]["day"], added[0]["text"]) == ("2026-11-18", "쓰던 글") and len(sent) == 2 and {one["id"] for one in sent} == {added[0]["id"]} and count == [3], (added, len(sent), count))
    first = Image.open(io.BytesIO(base64.b64decode(sent[0]["data"])))
    t.check("세로 사진은 바로 세우고 긴 변을 1600px로 줄이며 위치 정보를 뺀다", first.size == (1200, 1600) and not first.getexif() and first.getpixel((60, 60))[0] > 180 and first.getpixel((60, 1500))[0] < 120, (first.size, dict(first.getexif())))
    t.check("작은 사진은 키우지 않는다", Image.open(io.BytesIO(base64.b64decode(sent[1]["data"]))).size == (800, 600))
    t.check("쓴 메모가 그 날짜에 있고, 연필 단추는 고치기가 된다", "쓰던 글" in box.inner_text() and pen.count() == 1 and pen.get_attribute("aria-label") == "메모 고치기" and box.locator(".photo").count() == 2, box.inner_text())

    pen.click()
    page.wait_for_function("[...document.querySelectorAll('.home-note img')].every((img) => img.naturalWidth)")
    page.evaluate("Object.defineProperty(visualViewport, 'height', { value: 330, configurable: true }); visualViewport.dispatchEvent(new Event('resize'))")
    ends = page.evaluate("['h3', 'textarea', '.photos', '.act'].map((name) => { const at = document.querySelector('.home-note ' + name).getBoundingClientRect(); return [at.top, at.bottom, at.height]; })")
    t.check("자판이 올라와도 제목, 글 칸, 사진, 단추가 모두 보인다", all(top >= 0 and bottom <= 330 and height >= 20 for top, bottom, height in ends) and all(a[1] <= b[0] for a, b in zip(ends, ends[1:])), ends)
    t.shot(page, "note-keyboard-390")
    area.fill("고친 글")
    sheet.locator(".drop").first.click()
    save.click()
    sheet.wait_for(state="detached")
    capture.settle(page)
    t.check("고친 글과 뺀 사진을 보낸다", [one["text"] for one in asked("edit")] == ["고친 글"] and [one["photo"] for one in asked("detach")] == [sent[0]["photo"]] and "고친 글" in box.inner_text() and box.locator(".photo").count() == 1, box.inner_text())

    pen.click()
    sheet.locator(".remove").click()
    t.check("지우기 전에 한 번 묻는다", "이 메모를 지울까요?" in ask.inner_text() and "사진 1장도" in ask.inner_text() and not asked("remove"), ask.inner_text())
    t.shot(page, "note-remove-390")
    ask.locator(".yes").click()
    sheet.wait_for(state="detached")
    capture.settle(page)
    t.check("지우면 메모가 없다", len(asked("remove")) == 1 and box.inner_text() == "메모", box.inner_text())
    box.locator(".write").click()
    page.mouse.click(5, 5)
    t.check("쓴 것이 없으면 묻지 않고 닫는다", sheet.count() == 0 and ask.count() == 0)
    context.close()

    # 사진을 받지 못한 칸은 누르면 다시 받고, 글을 저장하지 못하면 상자에 쓰던 글이 남는다.
    server, context, page = t.open(width=360, setup=tight)
    box, sheet, ask, state = page.locator(".home-notes"), page.locator(".home-note"), page.locator(".home-confirm"), page.locator(".home-note [role=status]")
    server.home_status = 503
    page.evaluate("scroller.scrollTo(0, document.querySelector('.home-notes').getBoundingClientRect().top + scroller.scrollTop - 90)")
    capture.settle(page)
    t.check("받지 못한 사진은 다시 받기로 보인다", box.locator(".photo.lost").count() == 4, box.locator(".photo.lost").count())
    box.locator(".write").click()
    out = page.evaluate("[...document.querySelectorAll('.home-note .card, .home-note :is(h3, textarea, .photos, .act, button)')].filter((n) => !n.matches('.drop')).map((n) => [n.className || n.tagName, n.getBoundingClientRect()]).filter(([, at]) => at.left < 0 || at.right > 360 || at.top < 0 || at.bottom > 800).map(([name]) => name)")
    t.check("사진과 글이 많아도 메모 상자가 360px 화면 안에 있다", not out, out)
    t.shot(page, "note-many-360")
    sheet.locator("textarea").fill("남을 글")
    sheet.locator(".send").click()
    capture.settle(page)
    t.check("저장하지 못하면 알리고 글이 남는다", state.inner_text() == "저장하지 못했어요. 다시 눌러 주세요." and sheet.locator("textarea").input_value() == "남을 글", sheet.inner_text())
    sheet.locator(".close").click()
    ask.locator(".yes").click()
    # 홈 값이 돌아와 메모를 다시 그리면 사진도 저절로 받으므로, 홈 값은 계속 막아 둔다.
    context.route(f"{capture.HOME_URL}/", lambda route: route.fulfill(status=503, body="", headers=capture.JSON_HEAD))
    server.home_status = None
    box.locator(".photo").first.click()
    capture.settle(page)
    t.check("누르면 크게 보지 않고 다시 받는다", box.locator(".photo").first.locator("img").evaluate("(img) => img.naturalWidth > 0") and page.locator(".viewer").count() == 0)
    context.close()

    # 사진은 한 줄에 세 장을 보이고, 네 장째부터는 옆으로 밀어 본다.
    server, context, page = t.open(setup=tight, has_touch=True)
    row, asked = page.locator(".home-notes .photos"), lambda: sorted(body["photo"] for path, body in server.home_asked if path == "/act" and body.get("do") == "photo")
    page.evaluate("scroller.scrollTo(0, document.querySelector('.home-notes .photos').getBoundingClientRect().top + scroller.scrollTop - 300)")
    capture.settle(page)
    seen = "(node) => { const line = document.querySelector('.home-notes mark').getBoundingClientRect().left; return [...node.children].map((one) => one.getBoundingClientRect()).map((at) => [at.left >= line - 1 && at.right <= innerWidth - line + 1, Math.round(at.top), Math.round(at.width)]); }"
    boxes = row.evaluate(seen)
    t.check("사진이 많아도 한 줄이고, 세 장이 다 보이고 네 장째는 화면 오른쪽 끝에 걸친다", [whole for whole, *_ in boxes] == [True] * 3 + [False] * 4 and len({(top, width) for _, top, width in boxes}) == 1 and row.evaluate("(node) => node.children[3].getBoundingClientRect().left < innerWidth")
            and page.evaluate("scroller.scrollWidth <= innerWidth"), boxes)
    t.check("보이지 않는 사진은 아직 받지 않는다", asked() == ["p0", "p1", "p2", "p3"], asked())
    t.shot(page, "notes-many-390")
    y = int(row.evaluate("(node) => node.getBoundingClientRect().top")) + 50
    finger(page, 330, y, -250)
    page.wait_for_timeout(600)
    capture.settle(page)
    moved, boxes = row.evaluate("(node) => node.scrollLeft"), row.evaluate(seen)
    t.check("왼쪽으로 밀면 다음 사진이 칸에 맞춰 멈추고, 그 사진을 받는다", moved > 100 and sum(whole for whole, *_ in boxes) == 3 and "p4" in asked(), (moved, boxes, asked()))
    t.shot(page, "notes-many-moved-390")
    finger(page, 60, y, 250)
    page.wait_for_timeout(600)
    t.check("오른쪽으로 밀면 홈에 남아 앞 사진을 보인다", row.evaluate("(node) => node.scrollLeft") < moved and page.locator(".page.home").is_visible(), row.evaluate("(node) => node.scrollLeft"))
    context.close()


def week(page, way: str) -> None:
    """홈의 주간 달력을 앞 주(`prev`)나 다음 주(`next`)로 민다."""
    page.locator(".home-weeks .track").evaluate("(node, step) => node.scrollBy({ left: node.clientWidth * step })", 1 if way == "next" else -1)


def ledger(page) -> None:
    """자산 페이지의 거래 상세 내역 단추로 거래 상세 내역 화면을 연다."""
    capture.turn(page, "자산")
    page.locator(".asset-trades[data-open=ledger]").click()
    capture.settle(page)


def monthly(t: Bench) -> None:
    server, context, page = t.open()
    title = page.locator(".ledger h3")
    t.check("홈에는 항목별 지출과 정기 지출 항목 절이 없다", page.locator(".page.home :is(.money-charts, .home-entries, .home-regulars)").count() == 0)
    for _ in range(3):
        week(page, "prev")
        capture.settle(page, 700)
    page.locator('.home [data-day="2026-10-27"]').click()
    lined = page.evaluate("""() => { const range = document.createRange(), head = document.querySelector('.home h2.more-head'), more = head.querySelector('button').getBoundingClientRect(), up = head.previousElementSibling.getBoundingClientRect();
        range.selectNode(head.firstChild); const name = range.getBoundingClientRect(); return [name.left - up.left, more.right - up.right, (name.top + name.bottom - more.top - more.bottom) / 2].map(Math.round); }""")
    t.check("홈의 거래 절은 제목을 왼쪽, 자세히 보기를 오른쪽 끝에 한 줄로 둔다", lined[:2] == [0, 0] and abs(lined[2]) <= 2, lined)
    page.locator(".home [data-ledger]").click()
    capture.settle(page)
    t.check("홈의 거래 제목에서 보던 달의 거래 상세 내역을 연다", title.inner_text() == "10월 전체" and page.locator(".ledger .all").count() == 0 and page.locator("#issue-bar").inner_text() == "거래 상세 내역", title.all_inner_texts())
    page.locator("button.back").click()
    capture.settle(page, 900)
    t.check("뒤로 가면 보던 날짜의 홈이다", page.locator("nav.jump button.on").inner_text().strip() == "홈" and "10월 27일" in page.locator(".home-day").inner_text(), page.locator(".home-day").inner_text())
    capture.turn(page, "자산")
    sheet(page, "2026-10", place=".asset-charts")
    asked = len(server.home_asked)
    server.home_status = 503
    page.locator(".asset-trades[data-open=ledger]").click()
    capture.settle(page)
    t.check("그림에서 보던 달의 거래 상세 내역 화면을 받아 둔 값으로 연다", title.inner_text() == "10월 전체" and page.locator("#issue-bar").inner_text() == "거래 상세 내역" and page.locator("nav.jump").count() == 0
            and "끊김" not in page.locator(".ledger").inner_text() and len(server.home_asked) > asked, title.all_inner_texts())
    server.home_status = None
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page)
    t.check("지난 달에도 거래와 정기 지출 항목만 있다", page.locator(".ledger h2:not(.tabbed)").all_inner_texts() == ["거래", "정기 지출 항목"], page.locator(".ledger h2").all_inner_texts())
    t.shot(page, "ledger-past-390", True)
    sheet(page, "2026-09")
    t.check("거래가 없는 달은 빈 안내", title.inner_text() == "9월 전체" and page.locator(".ledger .empty").all_inner_texts() == ["거래가 없어요"], page.locator(".ledger .empty").all_inner_texts())
    sheet(page, "2026-08")
    page.locator(".ledger .period").click()
    t.check("달력은 첫 거래가 있는 달에서 멈춘다", title.inner_text() == "8월 전체" and page.locator(".period-card .prev").is_disabled(), title.inner_text())
    page.locator(".period-card .close").click()
    memory = stored(page)
    t.check("기기에 홈 값이 남지 않는다", not any(word in memory for word in ("생활비 통장", "가맹점", "저녁 모임", "2345600", "새로 생긴 가게", "겉옷", "솔밭식당", "김하나", "파전", "섬 여행", "낱말", "숙소 예약")), memory[:200])
    page.reload(wait_until="networkidle")
    capture.settle(page)
    t.check("새로 고쳐도 보던 달을 연다", title.inner_text() == "8월 전체", title.all_inner_texts())
    sheet(page, "2026-11")
    cycles = page.locator(".home-regulars .cycle")
    marks = cycles.all_inner_texts()
    t.check("정기 지출 항목은 처음에 접혀 있다", page.locator(".home-regulars .asset-item").count() == 0 and [cycles.nth(i).get_attribute("aria-expanded") for i in range(2)] == ["false", "false"])
    look = lambda selector: page.locator(selector).first.evaluate("(node) => [getComputedStyle(node).fontSize, getComputedStyle(node).color]")
    t.check("주기 단추의 글씨는 소제목과 같다", look(".home-regulars .cycle") == look(".ledger h3"), look(".home-regulars .cycle"))
    t.shot(page, "regulars-390", True)
    cycles.nth(0).click()
    t.check("누른 주기만 펼친다", page.locator(".home-regulars .asset-item").count() == 2 and cycles.nth(0).get_attribute("aria-expanded") == "true")
    cycles.nth(1).click()
    dues = rows(page, ".home-regulars")
    small = page.locator(".home-regulars .asset-item").nth(1).locator("small").all_inner_texts()
    t.check("정기 지출 항목은 주기마다 건수와 합계를 쓴다", title.inner_text() == "11월 전체" and marks == ["매월 2건\n850,000원", "매년 1건"] and look(".home-regulars .cycle small") == look(".ledger .asset-item small"), marks)
    t.check("정기 지출 항목마다 결제일과 종료일, 계좌를 쓴다", dues == {"정기 상대 하나": "−700,000원", "나누어 내는 물건": "−150,000원", "해마다 내는 회비": "금액 모름"} and small == ["매월 30일 · 2027.2.1까지", "저축 통장"], (dues, small))
    t.shot(page, "regulars-open-390", True)
    cycles.nth(0).click()
    t.check("다시 누르면 접는다", page.locator(".home-regulars .asset-item").count() == 1)
    context.close()

    server, context, page = t.open()
    ledger(page)
    page.locator("button.back").click()
    capture.settle(page, 1200)
    t.check("뒤로 가면 자산 페이지의 누른 단추 자리", page.locator("nav.jump button.on").inner_text().strip() == "자산" and page.locator(".asset-trades[data-open=ledger]").bounding_box()["y"] < 800
            and names(page) == PAGES and page.evaluate("!document.documentElement.classList.contains('issue')"), page.evaluate("scroller.scrollTop"))
    context.close()

    server, context, page = t.open(uid=2)
    page.goto(f"{capture.APP}?r={fixtures.BASE_KEY}&ledger=2026-11", wait_until="networkidle")
    capture.settle(page)
    t.check("본인이 아니면 거래 상세 내역 화면에 값이 없다", "본인 계정에서만" in page.locator(".ledger").inner_text() and not any("home-view" in request.url for request in page.requests), page.locator("#report").inner_text()[:200])
    context.close()


def hiding(t: Bench) -> None:
    """투자 알림은 자산 페이지에 없고 알림 화면에만 있다."""
    server, context, page = t.open()
    capture.turn(page, "자산")
    mine = page.locator(".page.asset").inner_text()
    bell(page)
    asks = page.locator(".alert-tabs .pick", has_text=re.compile("게이트|주문 요청"))
    t.check("투자 알림은 알림 화면에만 있다", asks.count() >= 2 and not any(word in mine for word in ("게이트", "주문 요청")), (asks.all_inner_texts(), mine[:200]))
    page.locator("button.back").click()
    capture.settle(page)
    t.check("자산에서 연 알림 화면은 자산으로 돌아온다", page.locator("nav.jump button.on").inner_text().strip() == "자산", page.locator("nav.jump button.on").all_inner_texts())
    context.close()


def header(t: Bench) -> None:
    """지수 단추와 시세는 시장 페이지의 머리 상자에만 있다."""
    server, context, page = t.open()
    held = lambda: page.evaluate("[document.querySelector('.index-pick').offsetWidth > 0, document.querySelector('#masthead').classList.contains('stuck'), Math.round(document.querySelector('#masthead').getBoundingClientRect().bottom) > 0]")
    top = page.evaluate("document.querySelector('#masthead').getBoundingClientRect().top")
    page.evaluate("scroller.scrollTo(0, 400)")
    page.wait_for_timeout(300)
    t.check("홈은 지수 단추가 없고 머리 상자가 붙지 않는다", held() == [False, False, False], held())
    t.shot(page, "home-scrolled-390")
    capture.turn(page, "자산")
    t.check("자산 페이지의 머리 상자는 홈과 같은 자리에 있다", page.evaluate("document.querySelector('#masthead').getBoundingClientRect().top") == top, top)
    page.evaluate("scroller.scrollTo(0, 400)")
    page.wait_for_timeout(300)
    t.check("자산 페이지도 지수 단추가 없고 머리 상자가 붙지 않는다", held() == [False, False, False], held())
    capture.turn(page, "시장")
    page.evaluate("scroller.scrollTo(0, 400)")
    page.wait_for_timeout(300)
    t.check("시장 페이지는 지수 단추와 시세를 쓴다", held() == [True, True, True], held())
    context.close()


def index_tint(t: Bench) -> None:
    """지수색은 시장 페이지와 그 세부 화면에서만 고른 지수를 따른다. 자산 페이지는 그림의 범위를 따르고(`scopes`), 나머지 화면은 나스닥 색이다."""
    nasdaq, biotech, key = "#8FBCE6", "#AE9CE6", fixtures.BASE_KEY.replace("nasdaq", "biotech")
    server, context, page = t.open(script="try { localStorage.setItem('index', '\"biotech\"'); } catch {}")
    tint = lambda: page.evaluate("document.documentElement.style.getPropertyValue('--index')")
    seen = {"홈": tint()}
    for name in ("목표", "라이프", "자산", "시장", "홈"):
        capture.turn(page, name)
        seen[name] = tint()
    t.check("바이오를 고르면 시장 페이지만 바이오 색이다", seen == {name: biotech if name == "시장" else nasdaq for name in seen}, seen)
    capture.turn(page, "시장")
    page.locator(".alert-bell").click()
    page.wait_for_selector("html.issue")
    t.check("시장 페이지에서 연 알림 화면은 나스닥 색이다", tint() == nasdaq, tint())
    page.go_back()
    page.wait_for_selector("html:not(.issue) nav.jump")
    t.check("시장 페이지로 돌아오면 다시 바이오 색이다", soon(page, lambda: tint() == biotech), tint())
    views = {"trades=1": nasdaq, "stock=AMGN": biotech, "issue=1": biotech, "news=1": biotech, "alerts=1": nasdaq, "links=1": nasdaq, "chat=1": nasdaq, "ledger=2026-11": nasdaq, "month=2026-11": nasdaq, "workout=w0": nasdaq, "doc=11": nasdaq, "item=1": nasdaq, "file=1": nasdaq}
    seen = {}
    for view in views:
        page.goto(f"{capture.APP}?r={key}&{view}", wait_until="networkidle")
        seen[view] = tint()
    t.check("세부 화면은 시장에서 여는 것만 바이오 색이다", seen == views, seen)
    context.close()


def alerts(t: Bench) -> None:
    """알림 화면의 세 탭, 알림의 순서와 누른 알림이 여는 화면."""
    server, context, page = t.open(setup=tight)
    top = lambda selector: page.locator(selector).first.bounding_box()["y"]
    t.check("홈에는 투자 알림이 없다", "게이트" not in page.locator(".page.home").inner_text())
    capture.turn(page, "자산")
    order = [top(f".asset {selector}") for selector in (".brief", ".asset-head", ".asset-more", ".notices", ".scope", ".asset-tabs", ".money-charts", ".asset-trades[data-open=trades]", ".asset-trades[data-open=ledger]")]
    t.check("은행·카드 알림은 내 자산 아래, 그림 위에 있다", order == sorted(order) and page.locator(".asset .notices .trade.gate").count() == 3 and "남은 금액은 120,000원이에요" in page.locator(".asset .notices").inner_text(), order)
    times = ["11/17 00:03", "11/20 09:13", "11/20 00:03"]
    t.check("은행·카드 알림 카드의 오른쪽에는 알림이 나타난 날짜와 시각만 쓴다", page.locator(".asset .notices .day").all_inner_texts() == times, page.locator(".asset .notices .day").all_inner_texts())
    capture.turn(page, "홈")
    fresh = lambda: "new" in page.locator(".alert-bell").get_attribute("class").split()
    t.check("읽지 않은 알림이 있으면 알림 단추에 빨간 점", fresh() and page.locator(".alert-bell").get_attribute("aria-label") == "알림, 읽지 않은 알림 있음")
    t.shot(page, "bell-390")
    page.evaluate("window.__same = 1")
    asked = len(page.requests)
    page.locator(".alert-bell").click()
    page.wait_for_timeout(200)
    pick = page.locator(".alert-tabs .pick")
    titles = pick.locator("h3").all_inner_texts()
    t.check("종 단추는 문서를 다시 열지 않고 알림 화면을 연다", page.evaluate("window.__same") == 1 and page.locator("#issue-bar").inner_text() == "알림" and not any("app.html" in request.url for request in page.requests[asked:]))
    gates = [title for title in titles if "게이트" in title or "주문 요청" in title]
    own = [one["title"] for one in server.home["alarms"]]
    t.check("주문 요청과 게이트, 서버 알림을 최근 것부터 함께 놓는다", gates and titles == own[:2] + gates + own[2:], titles)
    ages = [age[:11] for age in pick.locator(".age").all_inner_texts()]
    t.check("알림마다 날짜와 시각을 쓴다", ages == sorted(ages, reverse=True) and [*ages[:2], *ages[2 + len(gates):]] == ["11/20 12:40", "11/20 10:02", "11/20 09:30", "11/20 09:13", "11/19 23:10"] and {*ages[2:2 + len(gates)]} <= {"11/20 09:50", "11/20 09:55"}, ages)
    t.check("투자 알림에는 지수 이름이 붙는다", pick.filter(has_text="옵티마이저 게이트").locator(".ticker").all_inner_texts() == ["나스닥"] and pick.filter(has_text="조건부 게이트").locator(".ticker").all_inner_texts() == ["바이오"])
    lamps = [pick.filter(has_text=name).locator(".lamp").evaluate_all("(list) => list.map((node) => node.className)") for name in ("식사 기록", "잔고 부족", "저녁 자리 찾기")]
    t.check("답할 물음은 주황색, 돈 알림은 빨간색이고 나머지는 색이 없다", lamps == [["lamp orange"], ["lamp red"], []], lamps)
    capture.settle(page)
    line = pick.nth(1).evaluate("(node) => [getComputedStyle(node).borderTopWidth, getComputedStyle(node).backgroundColor]")
    t.check("알림은 상자 없이 선으로 가른다", line == ["1px", "rgba(0, 0, 0, 0)"], line)
    marked = lambda: [body["ids"] for path, body in server.home_asked if path == "/act" and body.get("action") == "alarm"]
    t.check("화면을 열면 읽지 않은 알림을 한 번에 읽은 것으로 적는다", marked() == [["ask:7", "job:3", "news:1", "n-short:2026-11-20"]] and all(one["read"] for one in server.home["alarms"]), marked())
    faded = page.locator(".alert-tabs .pick.read h3")
    t.check("열기 전에 읽은 알림만 흐리다", faded.all_inner_texts() == ["나스닥 100 +3.10%"] and float(faded.locator("..").evaluate("(node) => getComputedStyle(node).opacity")) < .6, faded.all_inner_texts())
    tabs = page.locator(".alerts-page .tabline button")
    waits = sum(len(server.home[name]) for name in ("questions", "plans", "reviews"))
    t.check("알림과 제안, 설정 세 탭이고 제안에는 답할 일의 수가 있다", tabs.all_inner_texts() == ["알림", f"제안{waits}", "설정"] and tabs.nth(0).get_attribute("class") == "on", tabs.all_inner_texts())
    t.shot(page, "alerts-390", True)
    server.home["accounts"][0]["balance"] += 1000
    tabs.nth(2).click()
    capture.settle(page, 900)
    switches = page.locator(".alerts-page .switch")
    box, track = page.locator(".alert-tabs .slide").last.locator(".rows").last.bounding_box(), page.locator(".alert-tabs .track").bounding_box()
    spare = track["y"] + track["height"] - box["y"] - box["height"]
    t.check("설정 탭으로 넘긴다", tabs.nth(2).get_attribute("class") == "on" and box["x"] >= 0 and box["x"] + box["width"] <= 390, box)
    t.check("종류마다 켠 상태를 보인다", [one.get_attribute("aria-checked") for one in switches.all()] == ["true", "true", "true", "false"], switches.count())
    t.check("설정 탭의 높이가 줄에 맞는다", -1 < spare < 60, spare)
    switches.nth(3).click()
    capture.settle(page, 300)
    t.check("누른 종류만 켠다", switches.nth(3).get_attribute("aria-checked") == "true" and [one["on"] for one in server.kinds] == [True] * 4, server.kinds)
    server.home_status = 503
    switches.nth(0).click()
    capture.settle(page, 300)
    t.check("적지 못하면 되돌리고 이유를 쓴다", switches.nth(0).get_attribute("aria-checked") == "true" and "연결하지 못했어요" in page.locator(".alerts-page .note[role=alert]:visible").last.inner_text())
    server.home_status = None
    t.shot(page, "alerts-set-390")
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page)
    t.check("새 값을 받아도 보던 탭에 머문다", tabs.nth(2).get_attribute("class") == "on" and page.locator(".alert-tabs .track").evaluate("(node) => node.scrollLeft") > 700)
    tabs.nth(0).click()
    capture.settle(page, 900)
    pick.filter(has_text="잔고 부족").click()
    capture.settle(page)
    t.check("잔고 알림은 그 달의 거래 상세 내역 화면을 연다", page.locator(".ledger h3").inner_text() == "11월 전체", page.locator(".ledger h3").inner_text())
    order = [top(selector) for selector in (".ledger h3", ".ledger .home-total", ".home-entries", ".home-regulars")]
    t.check("기간 이름, 합계, 거래, 정기 지출 항목 순서", order == sorted(order), order)
    t.shot(page, "ledger-alerts-390", True)
    page.locator("button.back").click()
    capture.settle(page)
    t.check("거래 상세 내역에서 뒤로 가면 알림 화면이고 읽은 알림은 흐리다", page.locator("#issue-bar").inner_text() == "알림" and pick.count() == len(titles) == faded.count(), (pick.count(), faded.count()))
    pick.filter(has_text="조건부 게이트").click()
    page.wait_for_load_state("networkidle")
    capture.settle(page)
    t.check("투자 알림은 두 지수의 투자 거래 내역 화면을 연다", page.locator("#issue-bar").inner_text() == "투자 거래 내역" and page.locator(".trade.gate b").all_inner_texts() == ["나스닥 옵티마이저 게이트", "바이오 조건부 게이트"], page.locator("#issue-bar").inner_text())
    for want in ("알림", "홈"):
        page.locator("button.back").click()
        page.wait_for_load_state("networkidle")
        capture.settle(page)
        seen = page.locator("#issue-bar").inner_text() if want == "알림" else page.locator("nav.jump button.on").inner_text().strip()
        t.check(f"거래 내역 화면에서 뒤로 가면 {want}", seen == want, seen)
    t.check("다 읽으면 빨간 점이 없다", soon(page, lambda: not fresh()) and page.locator(".alert-bell").get_attribute("aria-label") == "알림")
    t.check("기기에는 알림의 글이 없다", not any(word in stored(page) for word in ("미납", "자리가 났어요", "첫 기사")))
    server.home["alarms"].insert(0, fixtures.alarm("n-new", "money", "잔고 부족", "새로 생긴 알림이에요.", "ledger=2026-11", "2026-11-21T08:03:00+09:00"))
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page)
    t.check("새 알림이 오면 빨간 점이 다시 붙는다", soon(page, fresh))
    context.close()


def alert_ways(t: Bench) -> None:
    """알림을 누르거나 푸시로 열 때의 화면과, 푸시로 연 알림의 읽음."""
    server, context, page = t.open(setup=tight)
    pick = page.locator(".alert-tabs .pick")
    here = lambda: page.locator("nav.jump button.on").inner_text().strip()
    bell(page)
    pick.filter(has_text="식사 기록").click()
    capture.settle(page)
    tabs = page.locator(".alerts-page .tabline button")
    t.check("물음의 알림은 제안 탭으로 넘긴다", tabs.nth(1).get_attribute("class") == "on" and page.locator("#issue-bar").inner_text() == "알림")
    tabs.nth(0).click()
    capture.settle(page, 900)
    pick.filter(has_text="저녁 자리 찾기").click()
    capture.settle(page)
    opened = lambda: [body.get("talk") for path, body in server.home_asked if path == "/chat" and body.get("kind") == "open"]
    t.check("맡긴 일의 알림은 그 작업의 대화를 연다", page.locator("#issue-bar").inner_text() == server.chat.titles.get(2, "새 대화") and opened() == [2], (opened(), page.locator("#issue-bar").inner_text()))
    page.locator("button.back").click()
    capture.settle(page)
    with page.expect_navigation():
        pick.filter(has_text="종목 뉴스 2건").click()
    capture.settle(page)
    tab = page.locator(".page:visible .tabline button.on").first
    t.check("뉴스 알림은 시장의 뉴스 탭을 연다", here() == "시장" and tab.inner_text() == "뉴스", (here(), tab.inner_text()))
    page.go_back()
    page.wait_for_load_state("networkidle")
    capture.settle(page)
    t.check("시장에서 뒤로 가면 알림 화면", page.locator("#issue-bar").inner_text() == "알림", page.locator("#issue-bar").inner_text())
    context.close()

    server, context, page = t.open(setup=tight)
    server.home_asked.clear()
    page.goto(f"{capture.APP}?chat=1&talk=2&alarm=job%3A3", wait_until="networkidle")
    capture.settle(page)
    marked = [body["ids"] for path, body in server.home_asked if path == "/act" and body.get("action") == "alarm"]
    t.check("푸시로 열면 그 알림만 읽은 것으로 적고 주소에서 번호를 뺀다", marked == [["job:3"]] and "alarm" not in page.url and opened() == [2], (marked, page.url, opened()))
    page.goto(f"{capture.APP}?alerts=offers&alarm=ask%3A7", wait_until="networkidle")
    capture.settle(page)
    t.check("물음의 푸시는 제안 탭을 연다", page.locator(".alerts-page .tabline button.on").inner_text().startswith("제안") and page.locator("[data-plan]").first.bounding_box()["x"] < 60)
    page.goto(f"{capture.APP}?tgWebAppStartParam=trades-biotech&alarm=remind%3A1", wait_until="networkidle")
    capture.settle(page)
    t.check("거래 알림의 푸시는 투자 거래 내역을 연다", page.locator("#issue-bar").inner_text() == "투자 거래 내역", page.locator("#issue-bar").inner_text())
    context.close()

    server, context, page = t.open(broken=True)
    bell(page)
    text = page.locator(".alert-tabs").inner_text()
    t.check("계좌 요약을 받지 못하면 투자 알림을 받지 못했다고 쓴다", "투자 알림을 받지 못했어요" in text and "새 알림이 없어요" not in text, text)
    context.close()

    server, context, page = t.open(flag=False)
    bell(page)
    t.check("자산을 연 적 없는 본인 기기도 세 탭", page.locator(".alerts-page .tabline button").count() == 3)
    page.reload(wait_until="networkidle")
    capture.settle(page)
    t.check("알림 화면을 새로 고쳐도 세 탭", page.locator(".alerts-page .tabline button").count() == 3 and page.locator(".alert-tabs .pick").count() > 0)
    context.close()

    server, context, page = t.open(uid=2)
    page.goto(f"{capture.APP}?alerts=1", wait_until="networkidle")
    capture.settle(page)
    t.check("본인이 아니면 알림 화면에 값도 설정도 없다", "본인 계정에서만 볼 수 있어요." in page.locator(".alerts-page").inner_text() and page.locator(".alert-tabs, .alerts-page .switch").count() == 0 and not any("home-view" in request.url for request in page.requests))
    t.shot(page, "alerts-other-390")
    context.close()


# 머리 상자에서 보이는 이름이나 시세, 지수 단추, 연결, 알림, 대화 목록 단추의 [이름, 왼쪽 끝, 오른쪽 끝, 세로 가운데]. 오른쪽 세 단추는 그림의 자리로 잰다.
BAR = """() => ["#page-name", "#ticker", ".index-pick", ".link-button svg", ".alert-bell svg", ".chat-menu svg"].map((name) => [name, document.querySelector(name)]).filter(([, node]) => node?.getClientRects().length && getComputedStyle(node).opacity !== "0")
  .map(([name, node]) => { const box = node.getBoundingClientRect(); return [name, box.left, box.right, box.top + box.height / 2]; })"""


def links(t: Bench) -> None:
    """머리 상자의 연결 단추와 연결된 서버 화면."""
    apart = lambda bar: all(a[2] <= b[1] for a, b in zip(bar, bar[1:])) and max(one[3] for one in bar) - min(one[3] for one in bar) <= 1
    ends = [".link-button svg", ".alert-bell svg", ".chat-menu svg"]
    for width in (360, 390):
        server, context, page = t.open(width=width)
        for name in PAGES:
            if name != "홈":
                capture.turn(page, name)
            bar = page.evaluate(BAR)
            want = ["#page-name", *([".index-pick"] if name == "시장" else []), *ends]
            t.check(f"{width}px {name} 페이지의 머리 상자는 연결, 알림, 대화 목록 단추를 차례로 두고 겹치지 않는다", [one[0] for one in bar] == want and apart(bar), bar)
        page.evaluate("scroller.scrollTo(0, 500)")
        page.wait_for_timeout(400)
        soon(page, lambda: page.evaluate(BAR)[0][0] == "#ticker")
        bar = page.evaluate(BAR)
        t.check(f"{width}px에서 붙은 머리 상자의 시세가 단추와 겹치지 않고 다 보인다", [one[0] for one in bar] == ["#ticker", ".index-pick", *ends] and apart(bar) and page.evaluate("(({ scrollWidth, clientWidth }) => scrollWidth <= clientWidth)(document.querySelector('#ticker'))"), bar)
        page.evaluate("scroller.scrollTo(0, 0)")
        page.wait_for_timeout(400)
        t.shot(page, f"links-bar-{width}")
        look = "(node) => { const box = node.getBoundingClientRect(), at = getComputedStyle(node); return [box.width, box.height, at.color, node.querySelector('[stroke-width]').getAttribute('stroke-width')]; }"
        seen = [page.locator(name).evaluate(look) for name in ends]
        t.check("세 단추의 그림은 크기, 색, 선 굵기가 같다", seen[0] == seen[1] == seen[2], seen)
        page.evaluate("window.__same = 1")
        page.locator(".link-button").click()
        capture.settle(page)
        t.check("연결 단추는 문서를 다시 열지 않고 연결된 서버 화면을 연다", page.evaluate("window.__same") == 1 and page.locator("#issue-bar").inner_text() == "연결된 서버" and "links=1" in page.url, page.url)
        text = page.locator(".links-page").inner_text()
        t.check("정상인 항목의 수와 확인한 시각을 쓴다", page.locator(".links-sum").inner_text() == "23개 가운데 20개가 정상이에요" and page.locator(".links-note").inner_text() == "11/19 23:45에 확인했어요. 꺼 둔 1개는 빼고 셌어요.", text[:120])
        found = page.locator(".link").evaluate_all("(list) => list.map((node) => [node.querySelector('strong').textContent, node.querySelector('.state').textContent, node.querySelector('.lamp').className.trim(), node.querySelector('.asset-item > :last-child small')?.textContent ?? '', !!node.querySelector('p')])")
        t.check("확인할 연결은 급한 순서로 이유와 함께 쓴다", found == [["기업 공시", "오류", "lamp red", "11/18 05:40", True], ["카드 결제 알림", "늦음", "lamp orange", "11/15 12:20", True], ["알림 봇", "기다리는 중", "lamp", "", True]], found)
        groups = page.locator(".links-page .cycle")
        states = groups.locator(".state").all_inner_texts()
        t.check("묶음 여섯은 접혀 있고 확인할 항목의 수를 쓴다", states == ["정상", "1개 확인", "정상", "1개 확인", "정상", "1개 확인"] and page.locator(".cycle[aria-expanded=true]").count() == 0, states)
        t.shot(page, f"links-{width}", True)
        groups.nth(1).click()
        page.wait_for_timeout(100)
        opened = page.locator(".cycle + .rows .link").evaluate_all("(list) => list.map((node) => [node.querySelector('strong').textContent, node.querySelector('small').innerText, node.querySelector('.state').textContent])")
        t.check("누른 묶음만 항목을 펼친다", [one[0] for one in opened] == ["은행 입출금 알림", "카드 결제 알림", "카카오톡 메시지", "주문 메일"] and [one[2] for one in opened] == ["정상", "늦음", "꺼 둠", "정상"] and "Gmail" in opened[3][1], opened)
        server.links["groups"][1]["items"][1] |= {"state": "ok", "last": "2026-11-19T23:44:00+09:00", "note": ""}
        page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
        capture.settle(page)
        t.check("새로 받은 상태로 바꾸고 펼친 묶음은 그대로 둔다", page.locator(".links-sum").inner_text() == "23개 가운데 21개가 정상이에요" and page.locator(".cycle[aria-expanded=true]").count() == 1 and groups.nth(1).locator(".state").inner_text() == "정상", page.locator(".links-sum").inner_text())
        for i in (0, 2, 3, 4, 5):
            groups.nth(i).click()
        bad = page.evaluate(LAYOUT)
        t.check(f"{width}px 연결된 서버 화면에 넘침·접힘·잘림이 없다", not bad and page.locator(".cycle + .rows .link").count() == 24, bad)
        text = page.locator(".links-page").inner_text()
        t.check("문장은 해요체이고 가운데점으로 잇지 않는다", "·" not in text and not re.findall(r"[가-힣]+다(?=[.\n]|$)", text), text[:200])
        inset = page.evaluate("(() => { const left = (name) => document.querySelector(name).getBoundingClientRect().left; return left('.cycle + .rows strong') - left('.links-page .cycle'); })()")
        t.check("펼친 항목은 묶음의 이름보다 안쪽에 있다", inset >= 12, inset)
        t.shot(page, f"links-open-{width}", True)
        t.check("기기에 연결 상태가 남지 않는다", not any(word in stored(page) for word in ("OwnTracks", "yfinance", "카드 결제 알림")))
        page.locator("button.back").click()
        capture.settle(page)
        t.check("뒤로 가면 떠난 페이지로 돌아오고 연결 단추가 하나 있다", page.locator("nav.jump button.on").inner_text().strip() == "시장" and page.locator(".link-button").count() == 1, page.url)
        context.close()

    server, context, page = t.open(setup=lambda server: [item.update(state="ok", note="") for group in server.links["groups"] for item in group["items"]])
    page.locator(".link-button").click()
    capture.settle(page)
    t.check("모두 정상이면 확인할 연결이 없다", page.locator(".links-sum").inner_text() == "24개가 모두 정상이에요" and "확인할 연결" not in page.locator(".links-page").inner_text(), page.locator(".links-page").inner_text()[:120])
    page.clock.install(time=fixtures.NOW)
    for status, why in ((500, "홈 서버에 연결하지 못했어요."), (504, "홈 서버의 답이 늦어요.")):
        server.home_status = None
        page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
        page.wait_for_timeout(300)
        server.home_status = status
        page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
        page.wait_for_timeout(300)
        t.check(f"한 번 {status}이면 다시 받는 동안 알리지 않는다", page.locator(".links-sum").inner_text() == "24개가 모두 정상이에요", page.locator(".links-sum").inner_text())
        for seconds in (5, 15):
            page.clock.run_for(seconds * 1000)
            page.wait_for_timeout(200)
        soon(page, lambda: why in page.locator(".links-page").inner_text())
        text, found = page.locator(".links-page").inner_text(), page.locator(".links-page > .rows .link").first.inner_text()
        t.check(f"이어서 {status}이면 확인할 연결에 홈 서버와 이유를 쓴다", "24개 가운데 23개가 정상이에요" in text and all(word in found for word in ("홈 서버", "오류", why, "다시 연결하고 있어요.")), text[:200])
    t.shot(page, "links-lost-390")
    page.reload(wait_until="networkidle")
    capture.settle(page)
    text = page.locator(".links-page").inner_text()
    t.check("한 번도 받지 못하면 이유와 다시 시도 단추만 쓴다", "홈 서버의 답이 늦어요." in text and "정상" not in text and page.locator("[data-retry]").count() == 1, text)
    t.shot(page, "links-failed-390")
    server.home_status = None
    page.locator("[data-retry]").click()
    capture.settle(page)
    t.check("다시 시도해 받으면 연결 상태를 그린다", page.locator(".links-sum").count() == 1)
    server.home_status = 403
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page)
    t.check("본인이 아니라고 답하면 그린 값을 지운다", page.locator(".links-page .link, .links-page .cycle").count() == 0 and "본인 계정에서만 볼 수 있어요." in page.locator(".links-page").inner_text())
    context.close()

    server, context, page = t.open(uid=2, width=360)
    bar = page.evaluate(BAR)
    t.check("본인이 아닌 화면에는 대화, 연결, 알림 단추가 없다", [one[0] for one in bar] == ["#page-name", ".index-pick"], bar)
    page.goto(f"{capture.APP}?r={fixtures.BASE_KEY}&links=1", wait_until="networkidle")
    capture.settle(page)
    t.check("본인이 아니면 주소로 열어도 연결 상태와 조각을 받지 않는다", "본인 계정에서만 볼 수 있어요." in page.locator(".links-page").inner_text() and not any("-view" in request.url for request in page.requests), page.locator(".links-page").inner_text())
    t.shot(page, "links-other-360")
    context.close()


# 대화 화면의 시험이 앱보다 먼저 돌리는 글. 켠 마이크(`__mics`), 재생한 소리의 길이(`__played`), 텔레그램으로 연 주소(`__opened`)를 적는다. `__deaf`가 참이면 마이크가 아무 소리도 듣지 못한다.
EARS = """(() => {
  window.__mics = []; window.__played = []; window.__opened = [];
  Telegram.WebApp.openLink = (url) => __opened.push(url);
  const start = AudioBufferSourceNode.prototype.start;
  AudioBufferSourceNode.prototype.start = function (...args) { if (this.buffer.duration > .1) __played.push(+this.buffer.duration.toFixed(2)); return start.apply(this, args); };
  const hush = () => { const quiet = new AudioContext(), out = quiet.createMediaStreamDestination(), tone = quiet.createConstantSource(); tone.offset.value = 0; tone.connect(out); tone.start(); return out.stream; };
  const devices = navigator.mediaDevices, take = devices.getUserMedia.bind(devices);
  devices.getUserMedia = async (wish) => { const stream = window.__deaf ? hush() : await take(wish); __mics.push(...stream.getTracks()); return stream; };
})();"""
MICS = "__mics.map((track) => track.readyState)"


def microphone(path: Path) -> None:
    """가짜 마이크가 되풀이해 듣는 소리. 0.5초 조용하고, 1초 말하고, 3.5초 조용하다."""
    rate = 48000
    wave_ = np.concatenate([np.zeros(rate // 2), .4 * np.sin(np.arange(rate) * 2 * np.pi * 220 / rate), np.zeros(rate * 7 // 2)])
    with wave.open(str(path), "wb") as sound:
        sound.setnchannels(1), sound.setsampwidth(2), sound.setframerate(rate)
        sound.writeframes((wave_ * 32767).astype("<i2").tobytes())


def talking(test):
    """가짜 마이크가 있는 브라우저를 따로 띄워 돌리는 시험."""
    def run(t: Bench) -> None:
        with tempfile.TemporaryDirectory() as folder:
            microphone(Path(folder) / "said.wav")
            browser = capture.launch(SimpleNamespace(chromium=t.browser.browser_type), ["--use-fake-device-for-media-stream", f"--use-file-for-fake-audio-capture={folder}/said.wav"])
            mic = Bench(browser, t.code, t.data, t.shots)
            try:
                test(mic)
            finally:
                browser.close()
                t.failed += mic.failed
    run.__name__ = test.__name__
    return run


def chat_page(t: Bench, mode: str = "voice", script=(), setup=None, mic: bool = True, before: str = "", **more):
    """대화 화면을 연다. `script`는 부탁마다의 답(`fixtures.SAYS`)이고, `before`는 대화를 열기 전에 돌리는 글이다."""
    def ready(server):
        server.chat.script = list(script)
        if setup:
            setup(server)
    server, context, page = t.open(setup=ready, script=EARS, permissions=["microphone"] if mic else [], **more)
    if before:
        page.evaluate(before)
    enter(page, mode)
    return server, context, page


def enter(page, mode: str = "text") -> None:
    """화면 아래의 입력 칸이나 마이크 단추를 눌러 대화를 연다."""
    page.locator(".chat-mic" if mode == "voice" else ".chat-input").click()
    page.wait_for_selector(".chat-page[data-mode]")


def hold(page, node) -> None:
    """마디 하나를 길게 눌렀다 뗀다."""
    node.scroll_into_view_if_needed()
    box = node.bounding_box()
    page.mouse.move(box["x"] + min(60, box["width"] / 2), box["y"] + box["height"] / 2)
    page.mouse.down()
    page.wait_for_selector(".hold-menu")
    page.mouse.up()


def phase(page, name: str, wait: int = 15000) -> None:
    page.wait_for_selector(f'.chat-orb[data-phase="{name}"]', timeout=wait)


def sent(server, *kinds) -> list:
    return [body for body in server.chat.asked if body["kind"] in kinds]


def slide(page) -> str:
    """음성 모드에서 보이는 화면의 제목."""
    return " / ".join(page.locator(".chat-slide:visible > h3").all_inner_texts())


def finger(page, x: int, y: int, dx: int, slow: int = 0) -> None:
    """손가락 하나로 (`x`, `y`)에서 가로로 `dx`만큼 민다. `slow`는 떼기 전에 머무는 밀리초다."""
    cdp = page.context.new_cdp_session(page)
    cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y}]})
    for i in range(1, 13):
        cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x + dx * i / 12, "y": y}]})
        page.wait_for_timeout(16)
    page.wait_for_timeout(slow)
    cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})


def swipe(page, dx: int, y: int = 250) -> None:
    x = 195 - dx // 2
    page.mouse.move(x, y)
    page.mouse.down()
    page.mouse.move(x + dx, y, steps=6)
    page.mouse.up()
    page.wait_for_timeout(500)


@talking
def chat(t: Bench) -> None:
    """음성 모드. 마이크, 소리, 상태, 되돌리기, 다시 보내기."""
    server, context, page = t.open(setup=lambda server: server.home.update(unread=1), script=EARS)
    t.check("읽지 않은 제안은 대화 목록 단추의 점으로 알린다", page.locator(".chat-menu.new").count() == 1)
    enter(page)
    t.check("입력 칸을 누르면 글 모드로 열고 마이크를 묻지 않는다", page.locator(".chat-input").is_visible() and page.evaluate("__mics.length") == 0 and "chat=1" in page.url, page.url)
    context.close()

    ask = lambda server: server.chat.say("agent", "오늘은 조금 일찍 쉬어 볼까요?", "server-1", "proposal")
    server, context, page = chat_page(t, script=["move"], setup=ask)
    phase(page, "speak")
    t.check("음성 모드로 열면 마이크 허용을 묻고, 읽지 않은 제안을 말한다", sent(server, "open")[0]["voice"] is True and page.locator(".chat-words .reply").inner_text() == "오늘은 조금 일찍 쉬어 볼까요?", server.chat.asked[:2])
    t.check("소리를 내는 동안 마이크는 꺼져 있다", set(page.evaluate(MICS)) == {"ended"}, page.evaluate(MICS))
    phase(page, "hear")
    page.wait_for_selector('.chat-orb[data-mic="ready"]')
    t.check("제안을 다 말한 뒤에 마이크를 켜고 말할 수 있다고 알린다", page.evaluate("__played") == [.5] and page.evaluate(MICS)[-1] == "live" and page.locator(".chat-now.on").inner_text() == "지금 말씀하세요", page.evaluate("[__played, __mics.map((one) => one.readyState)]"))
    page.evaluate("(() => { const now = document.querySelector('.chat-now'); window.__said = []; new MutationObserver(() => __said.push([now.textContent, __mics.at(-1).readyState])).observe(now, { childList: true }); })()")
    t.shot(page, "chat-hear")
    page.wait_for_selector('.chat-orb[data-mic="talk"]')
    t.shot(page, "chat-talk")
    server.chat.hold = True
    phase(page, "think")
    page.wait_for_selector(".chat-words .doing")
    heard = sent(server, "hear")[0]
    t.check("말이 끝나면 저절로 녹음을 보내고 마이크를 끈다", len(base64.b64decode(heard["data"])) > 3000 and heard["voice"] is True and heard["screen"] is None and page.evaluate(MICS)[-1] == "ended", {name: str(value)[:40] for name, value in heard.items()})
    t.check("처리하는 동안 알아들은 말과 지금 하는 일을 쓴다", page.locator(".chat-words .heard").inner_text() == "내일 치과 토요일로 미뤄 줘" and page.locator(".chat-words .doing").inner_text() == "일정을 적고 있어요", page.locator(".chat-words").inner_text())
    t.shot(page, "chat-think")
    server.chat.hold = False
    phase(page, "speak")
    page.wait_for_timeout(200)
    t.shot(page, "chat-speak")
    phase(page, "rest")
    says = [row for i, row in enumerate(page.evaluate("__said")) if not i or row != page.evaluate("__said")[i - 1]]
    t.check("듣고, 받아 적고, 작업하고, 말하는 상태를 차례로 쓰고, 마이크는 듣는 동안에만 켜져 있다", says == [["듣고 있어요", "live"], ["받아 적고 있어요", "ended"], ["작업하고 있어요. 누르면 멈춰요", "ended"], ["말하고 있어요", "ended"], ["눌러서 말하기", "ended"]], says)
    t.check("되묻지 않는 답 뒤에는 쉰다", page.evaluate("__played") == [.5, .5] and page.evaluate(MICS)[-1] == "ended", page.evaluate("__played"))
    page.wait_for_timeout(300)
    last = [body for body in sent(server, "state") if body["id"] == heard["id"]][-1]
    t.check("받은 소리의 수를 알린다", last["got"] == 1, last)
    page.locator(".chat-words .changes button").click()
    page.wait_for_selector(".chat-words .changes button", state="detached")
    undone = sent(server, "undo")[0]
    t.check("되돌리기는 그 요청의 번호를 보내고 되돌린 것을 긋는다", undone["id"] == heard["id"] and page.locator(".chat-words .changes .undone").inner_text().endswith("되돌렸어요"), (undone, page.locator(".chat-words").inner_html()[-400:]))
    t.shot(page, "chat-undone")
    t.check("기기에 대화가 남지 않는다", not any(word in stored(page) for word in ("치과", "저녁", "토요일")), stored(page)[:300])
    context.close()

    server, context, page = chat_page(t, script=["goods", "goods", "plain", "plain"])
    phase(page, "hear")
    t.check("물음이 없으면 여는 말 없이 바로 듣는다", page.evaluate("__played") == [])
    page.wait_for_timeout(400)
    page.locator(".chat-orb").click()
    phase(page, "speak")
    phase(page, "hear")
    t.check("문장마다의 소리를 순서대로 이어 재생하고, 되묻는 답 뒤에는 바로 듣는다", page.evaluate("__played") == [.6, .3, .45], page.evaluate("__played"))
    gots = [body["got"] for body in sent(server, "state") if body["id"] == sent(server, "hear")[0]["id"]]
    t.check("상태를 받을 때마다 받은 소리의 수를 적는다", gots == sorted(gots) and gots[-1] == 3 and len(set(gots)) > 2, gots)
    page.locator(".chat-orb").click()
    phase(page, "speak")
    count = page.evaluate("(() => { const count = __played.length; document.querySelector('.chat-orb').click(); return count; })()")
    phase(page, "hear")
    page.wait_for_timeout(1600)
    t.check("답하는 동안 누르면 멈추고 들으며, 뒤에 온 소리는 재생하지 않는다", page.evaluate(MICS)[-1] == "live" and page.evaluate("__played.length") == count and page.locator('.chat-orb[data-phase="hear"]').count() == 1, (page.evaluate(MICS), page.evaluate("__played")))
    page.locator("button.back").click()
    page.wait_for_timeout(600)
    t.check("화면을 떠나면 마이크가 꺼지고 홈으로 돌아온다", set(page.evaluate(MICS)) == {"ended"} and page.locator(".page.home").is_visible() and page.locator(".chat-page").count() == 0 and "chat" not in page.url, (page.evaluate(MICS), page.url))
    page.locator(".chat-mic").click()
    phase(page, "hear")
    page.evaluate("Object.defineProperty(document, 'hidden', { value: true, configurable: true }); document.dispatchEvent(new Event('visibilitychange'))")
    phase(page, "rest")
    t.check("화면이 가려지면 마이크가 꺼진다", set(page.evaluate(MICS)) == {"ended"}, page.evaluate(MICS))
    context.close()

    server, context, page = chat_page(t, script=["plain"])
    server.chat.hold = True
    phase(page, "think")
    page.wait_for_selector(".chat-words .doing")
    page.locator("button.back").click()
    page.wait_for_timeout(500)
    page.locator(".chat-mic").click()
    phase(page, "think")
    page.wait_for_timeout(500)
    t.check("앞 말의 답을 기다리는 동안 마이크는 꺼져 있다", set(page.evaluate(MICS)) == {"ended"}, page.evaluate(MICS))
    server.chat.hold = False
    phase(page, "speak")
    t.check("처리하는 동안 떠났다가 다시 열면 그 말의 답을 들려준다", len(sent(server, "hear")) == 1 and page.locator(".chat-words .reply").inner_text() == "내일은 비가 오지 않아요.", page.locator(".chat-words").inner_text())
    context.close()

    server, context, page = chat_page(t, before="window.__deaf = true")
    phase(page, "hear")
    phase(page, "rest")
    t.check("아무 말이 없으면 보내지 않고 쉰다", not sent(server, "hear") and set(page.evaluate(MICS)) == {"ended"}, server.chat.asked)
    page.evaluate("(() => { const orb = document.querySelector('.chat-orb'); orb.click(); orb.click(); })()")
    phase(page, "hear")
    page.wait_for_timeout(500)
    t.check("빠르게 두 번 눌러도 듣는다", page.evaluate(MICS)[-1] == "live" and page.locator('.chat-orb[data-phase="hear"]').count() == 1, page.evaluate(MICS))
    context.close()

    server, context, page = chat_page(t, setup=lambda server: setattr(server.chat, "down", 99))
    page.wait_for_selector(".chat-again", timeout=20000)
    t.check("대화를 열지 못하면 마이크를 끄고 다시 시도 단추를 보인다", set(page.evaluate(MICS)) == {"ended"}, page.evaluate(MICS))
    context.close()

    server, context, page = chat_page(t, "text", script=["remote"])
    page.locator(".chat-input").fill("로그인할래")
    page.locator('.chat-tool[data-does="send"]').click()
    page.get_by_role("button", name="원격 화면 열기").click()
    t.check("서버의 원격 화면은 http 주소로 연다", page.evaluate("__opened") == ["http://sample-server/vnc.html"], page.evaluate("__opened"))
    context.close()

    server, context, page = t.open(script=EARS)
    page.route("**/chat-view-*.js", lambda route: route.abort())
    page.locator(".chat-input").click()
    page.wait_for_selector(".chat-page [data-retry]")
    t.check("대화 조각을 받지 못하면 알리고 다시 시도 단추를 보인다", "불러오지 못했어요" in page.locator(".chat-page .status").inner_text(), page.locator(".chat-page").inner_html())
    page.unroute("**/chat-view-*.js")
    page.locator("[data-retry]").click()
    page.wait_for_selector(".chat-page[data-mode]")
    context.close()

    server, context, page = chat_page(t, script=["plain"], before="(() => { navigator.mediaDevices.getUserMedia = async () => { throw new DOMException('', 'NotAllowedError'); }; })()")
    page.wait_for_selector(".chat-words .trouble")
    t.check("마이크를 거절하면 켜는 방법과 다시 시도 단추를 보인다", "마이크를 켠 뒤" in page.locator(".trouble").inner_text() and page.locator(".chat-again").inner_text() == "다시 시도", page.locator(".chat-words").inner_text())
    t.shot(page, "chat-denied")
    context.close()

    server, context, page = chat_page(t, script=["plain"])
    phase(page, "hear")
    server.chat.down = 2
    phase(page, "speak", 20000)
    ids = {body["id"] for body in sent(server, "hear")}
    t.check("연결이 끊기면 같은 번호로 다시 보내고 한 번만 답한다", len(sent(server, "hear")) == 3 and len(ids) == 1 and len(server.chat.turns) == 2, [(body["kind"], body["id"][:4]) for body in server.chat.asked])
    context.close()


@talking
def chat_cards(t: Bench) -> None:
    """음성 모드에서 넘기는 화면."""
    server, context, page = chat_page(t, script=["goods", "search", "goods", "booking", "plain"], before="window.__deaf = true")
    ask = lambda: (page.locator(".chat-orb").click() if page.locator('.chat-orb[data-phase="hear"]').count() else (page.locator(".chat-orb").click(), phase(page, "hear"), page.wait_for_timeout(300), page.locator(".chat-orb").click()))
    settled = lambda: (page.wait_for_function("!document.querySelector('.chat-orb').matches('[data-phase=think], [data-phase=speak]')", timeout=15000), page.wait_for_timeout(500))
    phase(page, "hear")
    page.wait_for_timeout(300)
    ask(), phase(page, "think"), settled()
    t.check("상품 비교 화면을 그린다", slide(page) == "세탁 세제 비교" and page.locator(".a2ui .box").count() == 2 and page.locator(".a2ui .tabs button.on").inner_text() == "시험세제 3L", page.locator(".chat-slide:visible").inner_html()[:500])
    images = page.locator(".chat-slide:visible .a2ui").evaluate("(node) => [...node.querySelectorAll('img')].map((one) => [one.getAttribute('referrerpolicy'), one.getClientRects().length])")
    t.check("받지 못한 그림은 접고, 그림에는 주소를 알리지 않는다", [one for one in images if one[1]] == [["no-referrer", 1]] and all(one[0] == "no-referrer" for one in images), images)
    t.check("화면이 하나면 점이 없다", not page.locator(".chat-dots").is_visible())
    star = page.locator(".chat-orb").bounding_box()
    t.check("화면이 있으면 원은 아래 줄에 있다", star["y"] > 700 and star["width"] >= 44, star)
    page.locator(".a2ui button", has_text="상품 보기").first.click()
    page.wait_for_timeout(200)
    t.check("링크 단추는 텔레그램의 브라우저로 연다", page.evaluate("__opened") == ["https://shop.example.com/a"], page.evaluate("__opened"))
    page.locator(".a2ui .tabs button", has_text="가짜세제").click()
    t.shot(page, "chat-goods")
    ask(), phase(page, "think"), settled()
    t.check("새 화면이 앞 화면의 왼쪽에 놓인다", slide(page) == "성수 와인바" and page.locator(".chat-dots button").count() == 2 and page.evaluate("[...document.querySelectorAll('.chat-dots button')].findIndex((one) => one.matches('.on'))") == 0, slide(page))
    t.check("보던 화면을 함께 보낸다", sent(server, "hear")[1]["screen"] == {"id": 12, "data": {"pick": ["b"]}}, sent(server, "hear")[1]["screen"])
    t.check("화면에 단추가 있는 출처는 글 아래에 다시 쓰지 않는다", page.locator(".chat-words .links button").count() == 0 and page.locator(".chat-slide:visible [data-url]").count() == 1)
    t.shot(page, "chat-search")
    swipe(page, -240)
    t.check("왼쪽으로 밀면 지난 화면이 고른 값 그대로 보인다", slide(page) == "세탁 세제 비교" and page.locator(".chat-slide:visible .tabs button.on").inner_text() == "가짜세제 2L", slide(page))
    swipe(page, -240)
    page.wait_for_timeout(400)
    t.check("더 넘길 화면이 없으면 화면은 그대로이고 사이드바가 열린다", slide(page) == "세탁 세제 비교" and page.locator(".chat-side").is_visible(), slide(page))
    page.mouse.click(30, 420)
    page.locator(".chat-side").wait_for(state="hidden")
    page.locator(".chat-slide:visible button", has_text="고른 상품 담기").click()
    phase(page, "think"), settled()
    press = sent(server, "press")[0]
    t.check("화면의 단추는 누른 요소와 고른 값을 보낸다", press["screen"] == {"id": 12, "data": {"pick": ["b"]}} and {k: v for k, v in press["action"].items() if k != "timestamp"} == {"name": "ask", "surfaceId": "screen_12", "sourceComponentId": "go", "context": {}} and re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", press["action"]["timestamp"]) and press["voice"] is True, press)
    swipe(page, -240), swipe(page, -240)
    t.check("화면 셋을 끝까지 넘긴다", page.locator(".chat-dots button").count() == 3 and page.evaluate("[...document.querySelectorAll('.chat-dots button')].findIndex((one) => one.matches('.on'))") == 2, slide(page))
    ask(), phase(page, "think"), settled()
    said = sent(server, "hear")[-1]
    t.check("지난 화면을 보며 말하면 그 화면을 보낸다", said["screen"] == {"id": 12, "data": {"pick": ["b"]}}, said["screen"])
    t.check("예약 확인 화면을 그린다", slide(page) == "예약 확인" and "20,000원" in page.locator(".chat-slide:visible").inner_text(), slide(page))
    t.shot(page, "chat-booking")
    page.locator(".chat-slide:visible button", has_text="예약 요청").click()
    phase(page, "think"), settled()
    press = sent(server, "press")[-1]
    t.check("승인 단추는 받은 값을 그대로 보낸다", press["action"]["name"] == "approve" and press["action"]["context"] == {"approval": "ab12cd34", "total": 20000} and press["screen"]["id"] == 15, press)
    t.check("승인한 화면은 같은 자리에서 결제 링크로 바뀐다", slide(page) == "예약 확인" and page.locator(".chat-slide:visible .a2ui button").all_inner_texts() == ["예약금 내기"] and page.locator(".chat-dots button").count() == 4, slide(page))
    t.shot(page, "chat-booked")
    page.locator("button.back").click()
    page.wait_for_timeout(500)
    page.locator(".chat-mic").click()
    phase(page, "hear")
    t.check("다시 열면 원이 가운데 있고 지난 화면으로 넘길 수 있다", slide(page) == "" and page.locator(".chat-dots button.orb.on").count() == 1 and page.locator(".chat-dots button").count() == 5, page.locator(".chat-dots").inner_html())
    swipe(page, -240)
    t.check("원에서 왼쪽으로 밀면 마지막 화면이 보인다", slide(page) == "예약 확인", slide(page))
    swipe(page, 240)
    t.check("오른쪽으로 밀면 원으로 돌아온다", slide(page) == "" and page.locator(".chat-orb").bounding_box()["y"] < 400, slide(page))
    context.close()


@talking
def chat_text(t: Bench) -> None:
    """글 모드. 보내기, 지난 말, 끼운 화면, 제안, 모드 바꾸기, 자판."""
    def setup(server):
        server.chat.past(days=6, each=6)
        server.chat.say("agent", "시험마트가 새 연결 방식을 열었어요.\n장바구니를 바로 읽을 수 있어요. 연결할까요?\n1. 주소 확인\n- 2. 결제 확인", "server-2", "proposal", links=[{"name": "시험마트 공지", "url": "https://news.example.com/open"}])
        server.home["unread"] = 1
    server, context, page = chat_page(t, "text", ["goods", "move", "booking", "secret", "chart", "every", "plain"], setup)
    page.wait_for_selector(".turn.proposal")
    bottom = lambda: page.evaluate("(({ scrollHeight, scrollTop, clientHeight }) => Math.round(scrollHeight - scrollTop - clientHeight))(document.querySelector('.chat-text'))")
    done = lambda: (page.wait_for_function("!document.querySelector('.turn.wait') && document.querySelector('.chat-tool').disabled === false", timeout=10000), page.wait_for_timeout(300))
    def write(text):
        page.locator(".chat-input").fill(text)
        page.locator(".chat-tool").click()
    t.check("입력 칸을 누르면 마이크를 묻지 않고 글 모드로 연다", page.locator(".chat-input").is_visible() and sent(server, "open")[0]["voice"] is False and page.evaluate("__mics.length") == 0, sent(server, "open"))
    t.check("마지막 말이 보이게 연다", bottom() <= 1 and page.locator(".turn.proposal").is_visible(), bottom())
    t.shot(page, "text-open")
    numbers = page.locator(".turn.proposal ol > li")
    t.check("번호를 붙인 줄은 번호 목록으로 그리고 점을 겹쳐 쓰지 않는다", [(one.get_attribute("value"), one.inner_text()) for one in numbers.all()] == [("1", "주소 확인"), ("2", "결제 확인")] and page.locator(".turn.proposal ul").count() == 0, numbers.all_inner_texts())
    seen = page.evaluate("['.chat-input', '.chat-mic', '.talk', '.chat-text'].map((name) => { const { top, bottom } = document.querySelector(name).getBoundingClientRect(); return [top, bottom]; })")
    t.check("입력 상자는 글 아래에 단추를 두고, 아이콘 줄은 없고, 말은 상자 뒤로 지나간다", seen[0][1] <= seen[1][0] and seen[1][1] < seen[2][1] < seen[3][1] and not page.locator("nav.jump").is_visible() and not page.locator(".chat-tool").is_visible(), seen)
    count = page.locator(".turn").count()
    keep = page.locator(".turn").first
    first = keep.inner_text()
    page.evaluate("document.querySelector('.chat-text').scrollTop = 60")
    page.wait_for_function("(count) => document.querySelectorAll('.turn').length > count", arg=count)
    page.wait_for_timeout(300)
    moved = page.locator(".turn", has_text=first.split("\n")[0]).first.bounding_box()["y"]
    history = sent(server, "history")
    t.check("위로 밀면 앞의 말을 더 받고 보던 말은 제자리에 있다", history[0]["before"] == server.chat.turns[-30]["id"] and 0 < moved < 300, (history[:2], moved))
    t.shot(page, "text-past")
    page.locator(".chat-down").click()
    page.wait_for_timeout(900)
    t.check("위를 보고 있으면 내려가기 단추가 있고, 누르면 마지막 말로 내려가며 단추가 없어진다", bottom() <= 1 and not page.locator(".chat-down").is_visible(), bottom())
    page.evaluate("document.querySelector('.chat-text').scrollTop = 0")
    page.wait_for_function("(count) => document.querySelectorAll('.turn').length === count", arg=len(server.chat.turns))
    dates = page.locator(".chat-list .day").all_inner_texts()
    t.check("날이 바뀌는 곳에 날짜를 쓴다", len(dates) == 7 and dates[0] == "11월 13일 금요일" and len(set(dates)) == 7, dates)
    page.evaluate("document.querySelector('.chat-text').scrollTop = 1e6")
    sides = page.evaluate("['user', 'agent'].map((who) => { const box = [...document.querySelectorAll(`.turn.${who} .said`)].at(-1).getBoundingClientRect(); return [Math.round(box.left), Math.round(innerWidth - box.right)]; })")
    t.check("내 말은 오른쪽, 답은 왼쪽에 있다", sides[0][1] <= 24 < sides[0][0] and sides[1][0] <= 40, sides)
    server.home["unread"] = 0
    server.chat.hold = True
    write("세탁 세제\n골라 줘")
    page.wait_for_selector(".turn.wait")
    t.check("보낸 말은 바로 그리고 답 자리에 지금 하는 일을 쓴다", page.locator(".turn.user").last.inner_text() == "세탁 세제\n골라 줘" and page.locator(".chat-input").input_value() == "", page.locator(".turn.user").last.inner_text())
    page.wait_for_function("document.querySelector('.turn.wait')?.innerText.trim() === '상품을 찾고 있어요'")
    t.shot(page, "text-wait")
    server.chat.hold = False
    done()
    say = sent(server, "say")[0]
    t.check("글은 소리 없이 묻고, 같은 말을 두 번 그리지 않는다", say["voice"] is False and say["screen"] is None and say["text"] == "세탁 세제\n골라 줘" and page.locator(".turn.user", has_text="세탁 세제").count() == 1 and page.evaluate("__played.length") == 0, say)
    t.check("화면은 그 말 아래에 폭을 채워 끼운다", page.locator(".turn .a2ui").count() == 1 and page.locator(".turn .a2ui").evaluate("(node) => innerWidth - node.getBoundingClientRect().width") <= 48 and bottom() <= 1, (page.locator(".turn .a2ui").evaluate("(node) => node.getBoundingClientRect().width"), bottom()))
    page.locator(".a2ui .tabs button", has_text="가짜세제").click()
    t.shot(page, "text-goods")
    write("내일 치과 토요일로 미뤄 줘")
    page.wait_for_selector(".turn.wait"), done()
    t.check("값을 고친 화면을 다음 말에 함께 보낸다", sent(server, "say")[1]["screen"] == {"id": 12, "data": {"pick": ["b"]}}, sent(server, "say")[1]["screen"])
    server.chat.stay = True
    page.locator(".turn .changes button").click()
    page.wait_for_selector(".turn .note, .turn .trouble")
    t.check("되돌릴 수 없으면 서버가 준 이유를 그 말에 쓴다", "그 뒤에 다시 바뀌어서 되돌리지 않았어요." in page.locator(".turn.agent").last.inner_text(), page.locator(".turn.agent").last.inner_text())
    server.chat.stay = False
    page.locator(".turn .changes button").click()
    page.wait_for_selector(".turn .changes button", state="detached")
    t.shot(page, "text-undone")
    page.locator(".a2ui button", has_text="고른 상품 담기").click()
    page.wait_for_selector(".turn.wait"), done()
    press = sent(server, "press")[0]
    t.check("끼운 화면의 단추는 단추의 글자를 내 말로 그리고 답을 받는다", press["voice"] is False and press["screen"]["id"] == 12 and page.locator(".turn.user").last.inner_text() == "고른 상품 담기" and page.locator(".turn .a2ui").count() == 2, press)
    t.shot(page, "text-booking")
    write("0000-0000-0000-0000")
    page.wait_for_selector(".chat-brief:visible")
    t.check("남기지 않은 말은 이유만 잠깐 보인다", "카드 번호로 보이는 말" in page.locator(".chat-brief").inner_text() and "0000-0000" not in page.locator(".chat-list").inner_text(), page.locator(".chat-list").inner_text()[-200:])
    t.shot(page, "text-brief")
    write("외식비 석 달 비교해 줘")
    page.wait_for_selector(".turn.wait"), done()
    frame = page.locator("iframe.sheet")
    source = frame.get_attribute("srcdoc")
    t.check("즉석 그림은 스크립트를 막은 틀에 그린다", frame.get_attribute("sandbox") == "" and "default-src 'none'; style-src 'unsafe-inline'" in source and frame.bounding_box()["height"] == 200 and frame.get_attribute("title") == "석 달의 외식비 막대그래프", source[:300])
    t.shot(page, "text-chart")
    write("여행 준비 정리해 줘")
    page.wait_for_selector(".turn.wait"), done()
    every = page.locator(".a2ui").last
    every.locator("input[type=text], input:not([type])").last.fill("바꾼 이름")
    t.check("입력을 고치면 같은 값을 쓰는 글이 바뀐다", "바꾼 이름" in every.inner_text(), every.inner_text())
    t.plain(page, ".chat-page")
    t.shot(page, "text-every")
    server.chat.down = 4
    write("내일 비 와?")
    page.wait_for_selector(".turn.lost .chat-again", timeout=15000)
    t.shot(page, "text-lost")
    page.locator(".turn.lost .chat-again").click()
    page.wait_for_selector(".turn.wait"), done()
    ids = [body["id"] for body in sent(server, "say") if body["text"] == "내일 비 와?"]
    t.check("끝내 받지 못하면 다시 시도 단추를 두고 같은 번호로 보낸다", len(ids) == 5 and len(set(ids)) == 1 and page.locator(".turn.agent").last.inner_text() == "내일은 비가 오지 않아요.", ids)
    t.check("기기에는 대화에 관한 것이 남지 않는다", not any(word in stored(page) for word in ("세제", "치과", "시험식당")) and "chat" not in stored(page), stored(page)[:300])

    # 자판이 화면 아래 300px을 가린다.
    page.locator(".chat-input").focus()
    page.evaluate("(() => { const seen = visualViewport; Object.defineProperty(seen, 'height', { get: () => innerHeight - 300, configurable: true }); seen.dispatchEvent(new Event('resize')); })()")
    page.wait_for_timeout(300)
    page.locator(".chat-input").fill("여러 줄로\n늘어나는\n글을\n적어요")
    page.wait_for_timeout(300)
    seen = page.evaluate("[document.querySelector('.chat-input').getBoundingClientRect(), [...document.querySelectorAll('.turn')].at(-1).getBoundingClientRect(), document.querySelector('#issue-bar').getBoundingClientRect()].map((box) => [Math.round(box.top), Math.round(box.bottom)])")
    t.check("자판이 올라와도 마지막 말과 입력 칸이 보인다", seen[0][1] <= 500 and seen[1][1] <= seen[0][0] and seen[1][0] >= seen[2][1] and seen[0][1] - seen[0][0] > 80, seen)
    t.shot(page, "text-typing")
    page.locator(".chat-input").fill("")
    # 홈 화면에 둔 앱에서는 `innerHeight`도 함께 준다.
    page.evaluate("(() => { const full = innerHeight; window.__height = Object.getOwnPropertyDescriptor(window, 'innerHeight'); Object.defineProperty(window, 'innerHeight', { get: () => full - 300, configurable: true }); Object.defineProperty(visualViewport, 'height', { get: () => full - 300, configurable: true }); visualViewport.dispatchEvent(new Event('resize')); })()")
    page.wait_for_timeout(300)
    seen = page.evaluate("[document.querySelector('.talk').getBoundingClientRect(), { height: innerHeight, gutter: parseFloat(getComputedStyle(document.querySelector('.dock')).paddingLeft) }]")
    t.check("홈 화면 앱에서도 입력 상자가 자판의 12px 위에 있고 왼쪽 끝에서 시작한다", abs(seen[1]["height"] - seen[0]["bottom"] - 12) < 1 and abs(seen[0]["left"] - seen[1]["gutter"]) < 1, seen)
    t.shot(page, "text-typing-alone")
    page.evaluate("(() => { delete visualViewport.height; Object.defineProperty(window, 'innerHeight', window.__height); visualViewport.dispatchEvent(new Event('resize')); })()")
    page.wait_for_timeout(300)
    t.check("자판이 내려가면 입력 상자가 화면 아래로 돌아오고 아이콘 줄은 없다", not page.locator("nav.jump").is_visible() and page.evaluate("Math.round(document.querySelector('.dock').getBoundingClientRect().bottom) === innerHeight"))
    page.locator(".chat-mic").click()
    phase(page, "hear")
    t.check("마이크 단추는 음성 모드로 바꾸고 듣는다", not page.locator(".chat-input").is_visible() and page.evaluate(MICS) == ["live"] and len(sent(server, "open")) == 1, page.evaluate(MICS))
    page.locator(".chat-keys").click()
    page.wait_for_selector(".chat-input")
    page.wait_for_timeout(300)
    t.check("자판 단추는 마이크를 끄고 글 모드로 바꾼다", page.evaluate(MICS) == ["ended"] and page.evaluate("history.state.voice") is False and bottom() <= 1, (page.evaluate(MICS), bottom()))
    context.close()

    # 처리하는 동안 화면을 떠났다가 다시 열면 이어서 답을 받는다.
    server, context, page = chat_page(t, "text", ["plain"])
    page.locator(".chat-input").fill("내일 비 와?")
    page.locator(".chat-tool").click()
    page.wait_for_selector(".turn.wait")
    page.locator("button.back").click()
    page.wait_for_timeout(500)
    page.locator(".chat-input").click()
    page.wait_for_selector(".turn.agent:not(.wait)")
    t.check("다시 열면 처리하던 말의 답을 받는다", page.locator(".turn").all_inner_texts() == ["내일 비 와?", "내일은 비가 오지 않아요."] and len(sent(server, "say")) == 1, page.locator(".turn").all_inner_texts())
    context.close()


@talking
def chat_side(t: Bench) -> None:
    """대화의 사이드바. 밀어 열고 닫기, 대화 바꾸기, 새 대화, 읽지 않은 제안."""
    def setup(server):
        server.chat.say("user", "주말 등산 갈까?", "a", talk=1)
        server.chat.say("agent", "토요일 오전이 비어 있어요.", "a", "answer")
        server.chat.say("user", "세탁 세제 골라 줘", "b", talk=2)
        server.chat.say("agent", "두 가지를 찾았어요.", "b", "answer", screen=server.chat.show("goods", talk=2))
        for n in range(3, 24):
            server.chat.say("user", f"지난 대화 {n}", f"c{n}", talk=n)
            server.chat.say("agent", "네.", f"c{n}", "answer")
        server.chat.say("user", "이름이 아주 길어서 한 줄에 다 들어가지 않는 대화의 제목이에요", "d", talk=24)
        server.chat.say("agent", "마지막 대화의 답이에요.", "d", "answer")
    server, context, page = chat_page(t, "text", ["plain", "move"], setup, has_touch=True)
    page.wait_for_selector(".turn.agent")
    page.wait_for_timeout(300)
    side, rows_, texts = page.locator(".chat-side"), page.locator(".chat-side .talks button"), lambda: page.locator(".turn .said").all_inner_texts()
    opened = lambda: page.evaluate("(() => { const side = document.querySelector('.chat-side'); return side.hidden ? null : Math.round(innerWidth - side.getBoundingClientRect().right); })()")
    t.check("마지막으로 말한 대화만 보인다", texts()[1:] == ["마지막 대화의 답이에요."] and opened() is None, texts())
    waiting = lambda state="wait": rows_.filter(has=page.locator(f'[data-state="{state}"]'))
    finger(page, 320, 400, -60, 700)
    page.wait_for_timeout(500)
    t.check("조금 밀면 열리지 않는다", opened() is None, opened())
    finger(page, 320, 400, -200)
    page.wait_for_timeout(500)
    t.check("왼쪽으로 밀면 사이드바가 오른쪽에서 열린다", opened() == 0 and "chat=1" in page.url, (opened(), page.url))
    t.check("대화의 제목이 마지막 말이 새것부터 있고 지금 대화를 굵게 쓴다", rows_.count() == 24 and rows_.first.get_attribute("class") == "on" and rows_.nth(1).inner_text() == "지난 대화 23" and rows_.last.inner_text() == "주말 등산 갈까?", rows_.all_inner_texts()[:3])
    button = page.locator(".chat-side .fresh").bounding_box()
    t.check("새 대화 단추는 오른쪽 아래에 있다", page.locator(".chat-side .fresh").inner_text() == "새 대화" and button["x"] + button["width"] > 350 and button["y"] + button["height"] > 740, button)
    t.check("말이 끝난 대화의 점은 회색이다", waiting("idle").count() == 24, rows_.first.inner_html())
    t.shot(page, "side-open")
    finger(page, 120, 400, 200)
    page.wait_for_timeout(500)
    t.check("사이드바를 오른쪽으로 밀면 닫히고 홈으로 돌아가지 않는다", opened() is None and "chat=1" in page.url, (opened(), page.url))
    page.locator(".chat-menu").click()
    page.wait_for_timeout(500)
    rows_.filter(has_text="세탁 세제").click()
    page.wait_for_selector(".a2ui")
    page.wait_for_timeout(500)
    t.check("대화를 고르면 그 대화의 말과 화면만 보인다", opened() is None and texts() == ["세탁 세제 골라 줘", "두 가지를 찾았어요."] and sent(server, "open")[-1]["talk"] == 2 and sent(server, "open")[-1]["rev"] == 0, texts())
    page.locator(".chat-input").fill("내일 비 와?")
    page.locator(".chat-tool").click()
    page.wait_for_function("document.querySelectorAll('.turn.agent:not(.wait)').length === 2", timeout=10000)
    t.check("부탁은 보고 있는 대화에 이어진다", sent(server, "say")[-1]["talk"] == 2 and len(texts()) == 4, texts())
    page.locator(".chat-menu").click()
    page.wait_for_timeout(500)
    page.locator(".chat-side .fresh").click()
    page.wait_for_function("document.querySelectorAll('.turn').length === 0")
    page.wait_for_timeout(500)
    t.check("새 대화는 비어 있고, 말하기 전에는 목록에 없다", sent(server, "open")[-1]["talk"] == 0 and len(server.chat.talks()) == 24, sent(server, "open")[-1])
    t.shot(page, "side-fresh")
    page.locator(".chat-input").fill("치과 토요일로 미뤄 줘")
    page.locator(".chat-tool").click()
    page.wait_for_function("document.querySelectorAll('.turn.agent:not(.wait)').length === 1", timeout=10000)
    server.chat.say("agent", "오늘은 조금 일찍 쉬어 볼까요?", "e", "proposal", talk=30)
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    page.wait_for_selector(".chat-menu.new")
    t.check("먼저 보낸 제안은 보던 대화에 끼지 않고 목록 단추에 점을 단다", server.chat.talks()[1]["id"] == 25 and texts() == ["치과 토요일로 미뤄 줘", "시험치과를 토요일 오후 3시로 옮겼어요."], texts())
    page.locator(".chat-menu").click()
    page.wait_for_timeout(500)
    t.check("읽지 않은 제안이 있는 대화만 답변 대기다", waiting().all_inner_texts() == ["오늘은 조금 일찍 쉬어 볼까요?"], rows_.all_inner_texts()[:3])
    t.shot(page, "side-unread")
    waiting().click()
    page.wait_for_selector(".turn.proposal")
    page.wait_for_timeout(500)
    t.check("제안을 읽으면 점이 사라진다", texts() == ["오늘은 조금 일찍 쉬어 볼까요?"] and page.locator(".chat-menu.new").count() == 0, texts())
    # 열어 둔 사이드바는 다른 대화의 상태가 바뀌면 따라 바뀐다.
    page.locator(".chat-menu").click()
    page.wait_for_timeout(500)
    server.chat.runs["job"] = {"talk": 23, "stage": "think"}
    server.chat.say("agent", "몇 시로 할까요?", "c5", "ask")
    page.wait_for_function("document.querySelector('.chat-side [data-state=work]')", timeout=6000)
    t.check("열어 둔 목록에서 작업 중과 답변 대기가 보인다", waiting("work").all_inner_texts() == ["지난 대화 23"] and waiting().all_inner_texts() == ["지난 대화 5"] and waiting().get_attribute("aria-label") == "지난 대화 5, 답변 대기", rows_.all_inner_texts()[:3])
    t.shot(page, "side-states")
    del server.chat.runs["job"]
    page.wait_for_function("!document.querySelector('.chat-side [data-state=work]')", timeout=6000)
    page.mouse.click(30, 420)
    page.wait_for_timeout(500)
    asked = len(sent(server, "talks"))
    page.wait_for_timeout(3500)
    t.check("닫으면 목록을 더 받지 않는다", len(sent(server, "talks")) == asked)
    server.home_status = 503
    page.locator(".chat-menu").click()
    page.wait_for_selector(".chat-side .talks p")
    t.check("목록을 받지 못하면 알리고 받아 둔 목록을 남긴다", "받지 못했어요" in page.locator(".chat-side .talks p").inner_text() and rows_.count() == 26, page.locator(".chat-side .talks p").all_inner_texts())
    server.home_status = 0
    page.mouse.click(30, 420)
    page.wait_for_timeout(500)
    t.check("제목이 없는 곳을 누르면 닫힌다", opened() is None, opened())
    # 꾹 눌러 지우기. 지금 대화는 지난 대화 22, 23 뒤에 지운다.
    def press(name, wait=650):
        box = rows_.filter(has_text=name).bounding_box()
        page.mouse.move(box["x"] + 40, box["y"] + 20)
        page.mouse.down()
        page.wait_for_timeout(wait)
        page.mouse.up()
        page.wait_for_timeout(250)
        page.evaluate("Promise.all([...document.querySelectorAll('.chat-side .drop')].flatMap((node) => node.getAnimations()).map(({ finished }) => finished)).then(() => 0)")
    page.locator(".chat-menu").click()
    page.wait_for_timeout(500)
    cross, names = page.locator(".chat-side .drop"), lambda: page.locator(".chat-side [data-talk]").all_inner_texts()
    press("지난 대화 22")
    box, row = cross.bounding_box(), page.locator(".chat-side .held [data-talk]").bounding_box()
    t.check("대화를 꾹 누르면 그 줄 오른쪽에 ×가 나오고 대화를 열지 않는다", opened() == 0 and cross.count() == 1 and box["x"] >= row["x"] + row["width"] - 1 and box["x"] + box["width"] <= 390 and not sent(server, "drop"), (box, row))
    t.shot(page, "side-held")
    press("이름이 아주 길어서")
    long, end = cross.bounding_box(), page.locator(".chat-side .held span").bounding_box()
    t.check("제목이 길어도 ×는 같은 자리에 있고 제목이 그 앞에서 줄어든다", long["x"] == box["x"] and end["x"] + end["width"] <= long["x"] and page.evaluate("(({ x, y, width, height }) => !!document.elementFromPoint(x + width / 2, y + height / 2).closest('.drop'))(document.querySelector('.chat-side .drop').getBoundingClientRect())"), (long, end))
    t.shot(page, "side-held-long")
    page.mouse.click(30, 420)
    page.wait_for_timeout(300)
    t.check("다른 곳을 누르면 ×만 거둔다", cross.count() == 0 and opened() == 0)
    press("지난 대화 22")
    cross.click()
    page.wait_for_function("![...document.querySelectorAll('.chat-side [data-talk]')].some((row) => row.innerText === '지난 대화 22')")
    t.check("×를 누르면 그 대화만 지운다", sent(server, "drop")[-1]["talk"] == 22 and opened() == 0 and cross.count() == 0 and "지난 대화 23" in names() and len(names()) == 25, names()[:5])
    server.home_status = 503
    press("지난 대화 21")
    cross.click()
    page.wait_for_selector(".chat-side .talks p")
    t.check("지우지 못하면 알리고 대화를 남긴다", "지우지 못했어요" in page.locator(".chat-side .talks p").inner_text() and "지난 대화 21" in names(), page.locator(".chat-side .talks p").all_inner_texts())
    server.home_status = 0
    press("오늘은 조금 일찍")
    cross.click()
    page.wait_for_function("![...document.querySelectorAll('.chat-side [data-talk]')].some((row) => row.innerText.startsWith('오늘은 조금'))")
    page.mouse.click(30, 420)
    page.wait_for_function("document.querySelectorAll('.turn').length === 0")
    page.wait_for_timeout(400)
    t.check("보고 있던 대화를 지우고 닫으면 새 대화가 열린다", opened() is None and sent(server, "open")[-1]["talk"] == 0, sent(server, "open")[-1])
    memory = stored(page)
    t.check("대화의 제목은 기기에 남지 않는다", not any(word in memory for word in ("세탁 세제", "지난 대화", "등산")), memory[:200])
    finger(page, 120, 400, 50)
    page.wait_for_timeout(300)
    t.check("오른쪽으로 조금 밀면 대화에 남는다", "chat=1" in page.url and opened() is None, page.url)
    finger(page, 120, 400, 200)
    capture.settle(page)
    t.check("오른쪽으로 밀면 홈으로 돌아가고 사이드바도 없다", side.count() == 0 and page.locator(".own-icons").count() == 1 and page.locator(".page.home").is_visible())
    context.close()

    # 음성 모드에서는 왼쪽으로 넘길 화면이 없을 때 사이드바를 열고, 오른쪽으로 넘길 화면이 없을 때 뒤로 간다.
    server, context, page = chat_page(t, "voice", ["goods"], lambda server: (server.chat.say("user", "주말 등산 갈까?", "a"), server.chat.say("agent", "토요일 오전이 비어 있어요.", "a", "answer")), has_touch=True)
    phase(page, "hear")
    page.wait_for_selector(".chat-slide:visible", timeout=15000)
    page.wait_for_timeout(500)
    opened = lambda: page.locator(".chat-side").is_visible()
    finger(page, 320, 300, -200)
    page.wait_for_timeout(500)
    t.check("가장 오래된 화면에서 왼쪽으로 밀면 사이드바가 열린다", opened())
    t.shot(page, "side-voice")
    page.locator(".chat-side .fresh").click()
    page.wait_for_selector(".chat-page.wide")
    page.wait_for_timeout(600)
    t.check("음성 모드의 새 대화는 앞 대화의 화면을 비우고 듣는다", not opened() and page.locator(".chat-slide:visible").count() == 0 and page.locator(".chat-dots button").count() <= 1 and page.locator(".chat-words p").count() == 0, page.locator(".chat-words").inner_text())
    phase(page, "hear")
    finger(page, 120, 300, 200)
    capture.settle(page)
    t.check("넘길 화면이 없을 때 오른쪽으로 밀면 홈으로 돌아간다", page.locator(".page.home").is_visible() and page.locator(".chat-page").count() == 0, page.url)
    context.close()


@talking
def side_out(t: Bench) -> None:
    """대화 밖의 대화 목록 단추와, 화면마다 같은 상단 구성."""
    def setup(server):
        server.chat.say("user", "주말 등산 갈까?", "a", talk=1)
        server.chat.say("agent", "토요일 오전이 비어 있어요.", "a", "answer")
        server.chat.say("user", "세탁 세제 골라 줘", "b", talk=2)
        server.chat.say("agent", "두 가지를 찾았어요.", "b", "answer")
        server.chat.jobs = [{"id": 1, "title": "시험 스시 예약", "task": "자리가 나면 알린다", "when": "매일 09:00", "state": "on", "next": "2026-11-20T09:00:00+09:00", "until": "", "booking": [], "mark": "", "talk": None, "runs": []}]
    head = """(name) => { const box = document.querySelector(name), at = (node) => { const { left, right, top, height } = node.getBoundingClientRect(); return [innerWidth - right, left, top + height / 2]; };
      return { icons: [...box.querySelectorAll('.own-icons svg')].map((node) => [Math.round(innerWidth - node.getBoundingClientRect().right), node.getBoundingClientRect().width, node.getBoundingClientRect().top + node.getBoundingClientRect().height / 2]), names: [...box.querySelectorAll('.own-icons button')].map((node) => node.classList[0]),
        title: (() => { const text = name === '#masthead' ? box.querySelector('#page-name') : box, range = document.createRange(), node = document.createTreeWalker(text, 4).nextNode(); range.selectNodeContents(node); const { left, top, height } = range.getBoundingClientRect(); return [left, top, height, getComputedStyle(text).fontSize, getComputedStyle(text).fontWeight]; })() }; }"""
    for width in (360, 390):
        server, context, page = chat_page(t, "text", [], setup, has_touch=True, width=width)
        page.wait_for_selector(".turn.agent")
        page.wait_for_timeout(400)
        talk = page.evaluate(head, "#issue-bar")
        back, plus = (list(page.locator(name).bounding_box().values()) for name in (".talk > button.back", ".chat-plus"))
        t.shot(page, f"side-head-chat-{width}")
        name = page.locator("#issue-bar").inner_text().strip()
        page.locator("button.back").click()
        capture.settle(page)
        base = page.evaluate(head, "#masthead")
        t.shot(page, f"side-head-home-{width}")
        t.check(f"{width}px 대화 화면도 제목과 세 단추를 기본 화면과 같은 자리에 둔다", name == server.chat.titles[server.chat.latest()] and talk["names"] == base["names"] == ["link-button", "alert-bell", "chat-menu"] and talk["icons"] == base["icons"] and talk["title"] == base["title"], (talk, base))
        t.check(f"{width}px 대화의 뒤로가기는 입력 칸 안의 사진 단추 왼쪽에 있다", back[0] >= 20 and back[0] + back[2] <= plus[0] and back[1] == plus[1] and back[2:] == plus[2:] == [36, 36], (back, plus))
        if width == 360:
            context.close()
    side, rows_ = page.locator(".chat-side"), page.locator(".chat-side [data-talk]")
    shown = lambda: page.evaluate("(() => { const side = document.querySelector('.chat-side'); return !!side && !side.hidden && Math.round(innerWidth - side.getBoundingClientRect().right) === 0; })()")
    def enter():
        page.locator(".chat-menu").click()
        page.wait_for_selector(".chat-side [data-talk]")
        page.wait_for_timeout(450)
    for name in ("홈", "시장"):
        if name != "홈":
            capture.turn(page, name)
        enter()
        t.check(f"{name}에서 대화 목록 단추를 누르면 보던 화면 위에 사이드바가 열린다", shown() and "chat=1" not in page.url and rows_.all_inner_texts() == ["세탁 세제 골라 줘", "주말 등산 갈까?"], (page.url, rows_.all_inner_texts()))
        t.shot(page, f"side-out-{'home' if name == '홈' else 'market'}")
        finger(page, 150, 400, 200)
        page.wait_for_timeout(450)
        t.check(f"{name}에서 사이드바를 오른쪽으로 밀면 닫히고 보던 화면에 남는다", not shown() and page.locator("nav.jump button.on").inner_text().strip() == name, page.url)
    capture.turn(page, "라이프")
    enter()
    rows_.filter(has_text="등산").click()
    page.wait_for_function("document.querySelector('.turn.agent .said')?.innerText === '토요일 오전이 비어 있어요.'")
    page.wait_for_timeout(400)
    t.check("대화를 고르면 대화 화면에서 그 대화를 연다", "chat=1" in page.url and not shown() and side.count() == 1 and sent(server, "open")[-1]["talk"] == 1, (page.url, sent(server, "open")[-1]))
    for button, title in ((".link-button", "연결된 서버"), (".alert-bell", "알림")):
        page.locator(f"#issue-bar {button}").click()
        capture.settle(page)
        there = page.locator("#issue-bar").inner_text().strip()
        page.locator("button.back").click()
        page.wait_for_selector(".turn.agent")
        t.check(f"대화에서 {title} 화면에 갔다가 뒤로 오면 보던 대화가 있다", there == title and page.locator(".turn.agent .said").all_inner_texts() == ["토요일 오전이 비어 있어요."], (there, page.url))
    page.wait_for_timeout(300)
    page.locator("button.back").click()
    capture.settle(page)
    t.check("대화에서 뒤로 가면 단추를 누른 화면으로 돌아온다", page.locator("nav.jump button.on").inner_text().strip() == "라이프", page.url)
    enter()
    page.locator(".chat-side .fresh").click()
    page.wait_for_selector(".chat-page")
    page.wait_for_timeout(500)
    t.check("새 대화는 빈 대화로 연다", page.locator(".turn").count() == 0 and sent(server, "open")[-1]["talk"] == 0, sent(server, "open")[-1])
    page.locator("button.back").click()
    capture.settle(page)
    enter()
    page.locator(".chat-side .work").click()
    page.wait_for_selector(".chat-jobs [data-job]")
    page.wait_for_timeout(300)
    t.check("맡긴 일 화면의 뒤로가기는 제목 띠의 왼쪽 끝에 있다", page.locator("body > button.back").bounding_box()["x"] == 0 and page.locator("body > button.back").bounding_box()["y"] == 0)
    t.check("맡긴 일을 누르면 맡긴 일 화면부터 연다", page.locator("#issue-bar").inner_text().strip() == "맡긴 일" and not page.locator("#issue-bar .own-icons").is_visible())
    page.locator("button.back").click()
    capture.settle(page)
    t.check("그 화면에서 뒤로 가면 단추를 누른 화면으로 돌아온다", page.locator(".chat-jobs").count() == 0 and "chat=1" not in page.url and page.locator("nav.jump button.on").inner_text().strip() == "라이프", page.url)
    enter()
    box = rows_.filter(has_text="등산").bounding_box()
    page.mouse.move(box["x"] + 40, box["y"] + 20)
    page.mouse.down()
    page.wait_for_timeout(650)
    page.mouse.up()
    page.wait_for_timeout(250)
    page.locator(".chat-side .drop").click()
    page.wait_for_function("document.querySelectorAll('.chat-side [data-talk]').length === 1")
    t.check("대화 밖에서도 꾹 눌러 대화를 지운다", sent(server, "drop")[-1]["talk"] == 1 and "chat=1" not in page.url)
    page.mouse.click(30, 420)
    page.wait_for_timeout(450)
    server.chat.say("agent", "오늘은 조금 일찍 쉬어 볼까요?", "e", "proposal", talk=9)
    memory = stored(page)
    t.check("사이드바의 제목은 기기에 남지 않는다", not any(word in memory for word in ("세탁 세제", "등산")), memory[:200])
    context.close()


@talking
def chat_jobs(t: Bench) -> None:
    """맡긴 일 화면. 목록과 상세, 승인, 멈춤과 다시 시작, 바로 실행, 지우기, 그 작업의 대화 열기."""
    booking = [{"label": "식당", "value": "시험 스시"}, {"label": "날짜", "value": "12/04~12/19 토요일"}, {"label": "시각", "value": "18:00~20:00"}, {"label": "인원", "value": "2명"}]
    run = lambda id, day, state, text: {"id": id, "at": f"2026-11-{day}T09:00:12+09:00", "took": 64, "state": state, "text": text}
    base = {"until": "", "booking": [], "mark": "", "talk": None, "next": ""}
    def setup(server):
        server.chat.say("user", "주말 등산 갈까?", "a", talk=1)
        server.chat.say("agent", "토요일 오전이 비어 있어요.", "a", "answer")
        server.chat.say("agent", "2월 자리가 열렸어요.", "j", "answer", talk=2, unread=False)
        server.chat.jobs = [
            {**base, "id": 3, "title": "시험 스시 토요일 예약", "task": "시험 스시에 토요일 저녁 자리가 나면 두 명으로 예약한다", "when": "매일 09:00", "state": "wait", "booking": booking, "mark": "m1", "runs": []},
            {**base, "id": 2, "title": "바닷가 식당 예약 열림", "task": "바닷가 식당의 2월 25일 19:30 두 명 자리가 열렸는지 구글 예약 화면에서 확인하고, 열리면 알린다", "when": "매일 09:00", "until": "2027-02-24", "state": "on", "next": "2026-11-20T09:00:00+09:00", "talk": 2,
             "runs": [run(9, "19", "none", "2월은 아직 고를 수 없어요. 1월 31일까지 열려 있어요."), run(8, "18", "failed", "확인을 끝내지 못했어요."), run(7, "17", "told", "2월 자리가 열렸어요.")]},
            {**base, "id": 1, "title": "이름이 아주 길어서 한 줄에 다 들어가지 않는", "task": "가 " * 80, "when": "3시간마다, 7시부터 23시까지", "state": "done", "runs": []}]
    server, context, page = chat_page(t, "text", [], setup, has_touch=True)
    page.wait_for_selector(".turn.agent")
    panel, does = page.locator(".chat-jobs"), lambda: page.locator(".job-does button").all_inner_texts()
    def enter():
        page.locator(".chat-menu").click()
        page.wait_for_timeout(500)
        page.locator(".chat-side .work").click()
        page.wait_for_selector(".chat-jobs [data-job]")
        page.wait_for_timeout(400)
    page.locator(".chat-menu").click()
    page.wait_for_timeout(500)
    t.check("맡긴 일 메뉴는 대화 목록 위에 있다", page.locator(".chat-side .work").bounding_box()["y"] < page.locator(".chat-side h2").bounding_box()["y"])
    t.shot(page, "jobs-side")
    page.locator(".chat-side .work").click()
    page.wait_for_selector(".chat-jobs [data-job]")
    page.wait_for_timeout(400)
    lines = [[word for word in text.split("\n") if word] for text in page.locator(".chat-jobs [data-job]").all_inner_texts()]
    t.check("목록은 제목, 실행 규칙, 상태와 다음 실행을 쓴다", lines[:2] == [["시험 스시 토요일 예약", "매일 09:00", "승인 대기"], ["바닷가 식당 예약 열림", "매일 09:00", "켜짐", "다음 11/20 09:00"]], lines)
    t.check("제목 띠에 화면의 이름을 쓰고 목록 단추를 감춘다", page.locator("#issue-bar").inner_text().strip() == "맡긴 일" and not page.locator(".own-icons").is_visible(), page.locator("#issue-bar").inner_text())
    t.check("가로로 넘치지 않는다", panel.evaluate("(node) => node.scrollWidth <= node.clientWidth"))
    t.shot(page, "jobs-list")
    page.locator("[data-job='2']").click()
    text = page.locator(".chat-jobs").inner_text()
    t.check("상세는 상태, 할 일, 기한, 실행 기록을 쓴다", all(word in text for word in ("켜짐", "다음 11/20 09:00", "구글 예약 화면에서", "02/24까지", "11/19 09:00", "변화 없음", "실패", "알림", "1월 31일까지")), text)
    t.check("켜진 작업의 단추", does() == ["지금 실행", "멈추기", "대화 열기", "지우기"], does())
    t.shot(page, "jobs-detail")
    page.locator("[data-do=pause]").click()
    page.wait_for_selector("[data-do=resume]")
    t.check("멈추면 다시 시작할 수 있다", sent(server, "job")[-1] | {"initData": ""} == {"kind": "job", "job": 2, "do": "pause", "mark": "", "initData": ""} and "멈춤" in page.locator(".job-state").inner_text(), sent(server, "job"))
    page.locator("[data-do=resume]").click()
    page.wait_for_selector("[data-do=run]")
    page.locator("[data-do=run]").click()
    page.wait_for_function("document.querySelector('.job-state').innerText.includes('하고 있어요')")
    finger(page, 60, 300, 200)
    page.wait_for_timeout(300)
    t.check("오른쪽으로 밀면 목록으로 돌아간다", page.locator(".chat-jobs [data-job]").count() == 3 and "chat=1" in page.url)
    page.locator("[data-job='3']").click()
    t.check("승인할 예약의 조건과 단추를 보인다", all(word in panel.inner_text() for word in ("시험 스시", "12/04~12/19 토요일", "18:00~20:00", "2명", "한 번 예약하고")) and does() == ["승인하고 시작", "지우기"], does())
    t.shot(page, "jobs-wait")
    page.locator("[data-do=allow]").click()
    page.wait_for_selector("[data-do=pause]")
    t.check("화면에 보인 조건의 번호와 함께 승인을 보낸다", (sent(server, "job")[-1]["do"], sent(server, "job")[-1]["mark"]) == ("allow", "m1"), sent(server, "job")[-1])
    page.locator("[data-do=remove]").click()
    page.wait_for_selector(".home-confirm")
    t.shot(page, "jobs-remove")
    page.locator(".home-confirm .no").click()
    t.check("지우기는 확인한 뒤에만 보낸다", sent(server, "job")[-1]["do"] == "allow")
    page.locator("[data-do=remove]").click()
    page.locator(".home-confirm .yes").click()
    page.wait_for_function("document.querySelectorAll('.chat-jobs [data-job]').length === 2")
    t.check("지우면 목록으로 돌아간다", sent(server, "job")[-1]["do"] == "remove")
    page.locator("[data-job='2']").click()
    page.locator("[data-do=talk]").click()
    page.wait_for_function("document.querySelector('.turn.agent .said')?.innerText === '2월 자리가 열렸어요.'")
    t.check("대화 열기는 결과를 적은 대화를 연다", not panel.is_visible() and page.locator("#issue-bar").inner_text().strip() == server.chat.titles[2] and page.locator(".chat-menu").is_visible())
    enter()
    memory = stored(page)
    t.check("맡긴 일은 기기에 남지 않는다", not any(word in memory for word in ("스시", "바닷가")), memory[:200])
    page.locator("button.back").click()
    t.check("뒤로가기 단추로 대화에 돌아온다", not panel.is_visible() and page.locator(".turn.agent").count() == 1 and "chat=1" in page.url)
    server.home_status = 503
    page.locator(".chat-menu").click()
    page.wait_for_timeout(500)
    page.locator(".chat-side .work").click()
    page.wait_for_selector(".chat-jobs [role=status]")
    t.check("받지 못하면 까닭을 알리고 받아 둔 목록을 남긴다", page.locator(".chat-jobs [data-job]").count() == 2, panel.inner_text())
    server.home_status, server.chat.jobs = 0, []
    page.wait_for_function("document.querySelector('.chat-jobs').innerText.includes('아직 맡긴 일이 없어요')", timeout=9000)
    t.check("작업이 없으면 만드는 방법을 알린다", page.locator(".chat-jobs [role=status]").count() == 0)
    page.locator("button.back").click()
    page.locator("button.back").click()
    capture.settle(page)
    t.check("화면을 떠나면 맡긴 일 화면도 없다", panel.count() == 0 and page.locator(".page.home").is_visible())
    context.close()
    server, context, page = chat_page(t, "text", [], setup, width=360)
    page.wait_for_selector(".turn.agent")
    enter()
    bad = page.evaluate(LAYOUT)
    t.check("360px 목록에 넘침·접힘·잘림이 없다", not bad, bad)
    for job in (2, 3):
        page.locator(f"[data-job='{job}']").click()
        bad = page.evaluate(LAYOUT)
        t.check(f"360px 작업 {job}의 상세에 넘침·접힘·잘림이 없다", not bad, bad)
        t.shot(page, f"jobs-360-{job}")
        page.locator("button.back").click()


# 그릴 것이 바탕뿐인 지도. 바깥 서버 대신 답한다.
BLANK = {"version": 8, "sources": {}, "layers": [{"id": "background", "type": "background", "paint": {"background-color": "#222226"}}]}


@talking
def chat_now(t: Bench) -> None:
    """맡겨서 하고 있는 일. 대화의 끝에 진행 글을 보이고, 끝나면 그 자리에 답이 온다."""
    def setup(server):
        server.chat.say("user", "이사할 동네를 찾아 줘", "a", talk=1)
        server.chat.say("agent", "맡았어요. 끝나면 알려 드릴게요.", "a", "answer")
        server.chat.doing = [{"id": 5, "talk": 1, "title": "이사할 동네 찾기", "text": ""}]
        server.chat.jobs = [{"id": 5, "title": "이사할 동네 찾기", "task": "역에서 가까운 동네를 찾는다", "when": "맡긴 즉시", "until": "", "booking": [], "mark": "", "talk": 1, "next": "", "state": "on", "now": True,
                             "runs": [{"id": 1, "at": "2026-11-19T09:00:12+09:00", "took": 0, "state": "running", "text": "", "turn": "j"}]}]
    server, context, page = chat_page(t, "text", [], setup)
    row = page.locator(".job-now")
    row.wait_for()
    t.check("맡긴 일은 마지막 말 아래에 제목과 진행을 쓴다", row.inner_text().split("\n") == ["이사할 동네 찾기", "곧 시작해요"] and row.bounding_box()["y"] > page.locator(".turn.agent").last.bounding_box()["y"], row.inner_text())
    server.chat.doing[0]["text"] = "후보 네 곳의 통근 시간을 견주고 있어요."
    t.check("진행이 바뀌면 그 줄의 글만 바뀐다", soon(page, lambda: "통근 시간을" in row.inner_text()) and row.count() == 1, row.inner_text())
    t.shot(page, "chat-now")
    row.click()
    page.wait_for_selector(".chat-jobs h2")
    t.check("줄을 누르면 그 일을 연다", page.locator(".chat-jobs h2").inner_text() == "이사할 동네 찾기" and "하고 있어요" in page.locator(".job-state").inner_text() and page.locator(".job-does button").all_inner_texts() == ["멈추기", "대화 열기", "지우기"],
            page.locator(".chat-jobs").inner_text())
    t.shot(page, "chat-now-job")
    page.locator("button.back").click()
    if page.locator(".chat-jobs").is_visible():
        page.locator("button.back").click()
    server.chat.doing = []
    server.chat.say("agent", "세 곳으로 좁혔어요.", "j", "answer", talk=1, unread=False)
    t.check("끝나면 줄을 빼고 답을 보인다", soon(page, lambda: row.count() == 0 and "세 곳으로 좁혔어요." in page.locator(".turn.agent").last.inner_text()), page.locator(".chat-list").inner_text()[-120:])
    context.close()


def chat_go(t: Bench) -> None:
    """바꾼 것을 누르면 그것이 보이는 화면을 열고, 뒤로 가면 보던 대화로 돌아온다."""
    change = lambda id, text, view, **more: {**fixtures.MOVED, "id": id, "text": text, "view": view, **more}
    lines = [[change(1, "일정 변경: 시험치과", {"day": "2026-11-21"}), change(2, "되돌린 일정", {"day": "2026-11-21"}, undone=True), change(3, "기억 추가", None)], [change(4, "할 일 변경: 배편 확인", {"goal": 1})],
             [change(5, "섬 여행 문서 변경", {"doc": 12, "spot": 23})], [change(6, "식사 추가: 국수", {"life": "meals"})], [change(7, "거래 변경: 시험가게", {"ledger": "2026-11"})], [change(8, "맡긴 일 추가: 시험 스시", {"job": 3})]]
    def setup(server):
        server.chat.say("user", "다른 대화", "z", talk=2)
        server.chat.say("agent", "네.", "z", "answer")
        for n, made in enumerate(lines):
            server.chat.say("user", f"부탁 {n}", f"go-{n}", talk=1)
            server.chat.say("agent", "바꿨어요.", f"go-{n}", "answer", changes=made)
        server.chat.jobs = [{"id": 3, "title": "시험 스시 자리", "task": "자리를 본다", "when": "매일 09:00", "until": "", "state": "on", "next": "2026-11-20T09:00:00+09:00", "talk": None, "booking": [], "mark": "", "runs": []}]
    server, context, page = chat_page(t, "text", [], setup)
    page.wait_for_selector(".changes")
    t.check("되돌린 것과 볼 화면이 없는 것은 누를 수 없다", page.locator(".changes").first.locator(".go").all_inner_texts() == ["일정 변경: 시험치과"], page.locator(".changes").first.inner_html()[:400])
    t.shot(page, "chat-go")
    def go(text):
        page.locator(".changes .go", has_text=text).click()
        page.wait_for_timeout(900)
    def back(name):
        page.evaluate("history.back()")
        page.wait_for_selector(".chat-page .changes")
        page.wait_for_timeout(300)
        t.check(f"{name}에서 뒤로 가면 그 대화로 돌아온다", "부탁 0" in page.locator(".chat-list").inner_text(), page.url)
    go("시험치과")
    t.check("일정은 홈 달력의 그날을 연다", page.locator(".page.home:not(.off) [data-day].on").get_attribute("data-day") == "2026-11-21", page.url)
    t.shot(page, "chat-go-day")
    back("홈")
    go("배편 확인")
    t.check("목표의 할 일은 목표 탭의 그 쪽을 연다", page.locator(".page.goals:not(.off) .name-tabs .on").inner_text() == "섬 여행", page.url)
    back("목표")
    go("섬 여행 문서")
    t.check("문서는 바뀐 장소를 보인다", "doc=12" in page.url and page.locator('.doc-page [data-spot="23"]').is_visible(), page.url)
    back("문서")
    go("식사 추가")
    top = page.locator(".page.life .meal-head").bounding_box()["y"]
    t.check("식사는 라이프의 식사 절로 내려간다", page.locator(".page.life:not(.off)").count() == 1 and 0 <= top < 400, top)
    back("라이프")
    go("거래 변경")
    t.check("거래는 그달의 거래 상세 내역을 연다", "ledger=2026-11" in page.url, page.url)
    back("거래 상세 내역")
    go("맡긴 일")
    t.check("맡긴 일은 대화 위에 그 작업을 연다", page.locator(".chat-jobs h2").inner_text() == "시험 스시 자리", page.locator(".chat-jobs").inner_text()[:200])
    context.close()


def chat_back(t: Bench) -> None:
    """대화에서 뒤로 가면 앞 화면을 바로 그리고, 앞 화면을 기다리는 동안에도 아래 줄이 그대로 있다."""
    server, context, page = chat_page(t, "text", [])
    asked = []
    def late(route):
        asked.append(route.request.url)
        page.wait_for_timeout(700)
        route.continue_()
    page.wait_for_timeout(300)
    context.route("**/report.html", late)
    row = "JSON.stringify(['button.back', '.chat-input', '.chat-mic'].map((name) => { const box = document.querySelector(name)?.getBoundingClientRect(); return box && [box.x, box.y, box.width, box.height].map(Math.round); }))"
    # 누른 뒤 그리는 장면마다 아래 줄의 자리를 적는다.
    look = f"""new Promise((done) => {{
      const seen = new Set(), start = performance.now();
      const step = () => {{ if (!document.querySelector(".chat-page")) return done({{ seen: [...seen], took: performance.now() - start }}); seen.add({row}); requestAnimationFrame(step); }};
      document.querySelector("button.back").click();
      requestAnimationFrame(step);
    }})"""
    before = page.evaluate(row)
    found = page.evaluate(look)
    t.check("앞 화면을 서버에 다시 묻지 않고 바로 그린다", not asked and set(found["seen"]) <= {before}, {**found, "asked": asked})
    t.check("뒤로가기 단추를 걷는다", page.locator("button.back").count() == 0 and page.locator(".page.home:not(.off)").count() == 1, page.url)
    # 받아 둔 지 오래되면 다시 받고, 기다리는 동안 대화 화면은 그대로다.
    page.locator(".chat-input").click()
    page.wait_for_selector(".chat-page[data-mode]")
    page.wait_for_timeout(300)
    page.evaluate("{ const now = Date.now; Date.now = () => now() + 11 * 60 * 1000; } 0")
    before = page.evaluate(row)
    found = page.evaluate(look)
    t.check("기다리는 동안 입력칸과 단추가 제자리에 있다", found["took"] > 600 and len(asked) == 1 and found["seen"] == [before], {**found, "before": before, "asked": asked})
    context.close()


def chat_places(t: Bench) -> None:
    """앱 화면마다 이어지는 대화와 그 제목."""
    server, context, page = t.open(setup=lambda server: server.chat.script.extend(["plain"] * 6))
    title = lambda: page.locator("#issue-bar").inner_text().strip()
    words, place = lambda: page.locator(".turn.user .said").all_inner_texts(), lambda: sent(server, "open")[-1]["page"]
    def begin():
        opened = len(sent(server, "open"))
        enter(page)
        soon(page, lambda: len(sent(server, "open")) > opened)
        page.wait_for_timeout(500)
    def say(text):
        count = page.locator(".turn.agent:not(.wait)").count()
        page.locator(".chat-input").fill(text)
        page.locator(".chat-tool").click()
        page.wait_for_function(f"document.querySelectorAll('.turn.agent:not(.wait)').length === {count + 1}", timeout=10000)
    def back():
        page.locator("button.back").click()
        page.locator(".chat-page").wait_for(state="detached")
        capture.settle(page)
    def doc(name):
        page.locator('.goal[data-goal="1"] .goal-docs button', has_text=name).click()
        capture.settle(page)
    begin()
    t.check("홈에서 처음 열면 빈 대화다", place() == {"key": "home", "label": "홈"} and words() == [], (place(), words()))
    t.check("새 대화의 제목은 새 대화다", title() == "새 대화", title())
    say("내일 비 와?")
    t.check("제목을 짓는 동안에는 새 대화로 둔다", title() == "새 대화", title())
    page.wait_for_function("document.querySelector('#issue-bar').innerText.trim() === '내일 비 와?'", timeout=8000)
    back()
    capture.turn(page, "라이프")
    begin()
    t.check("라이프에서 열면 홈의 대화가 나오지 않는다", place() == {"key": "life", "label": "라이프"} and words() == [], (place(), words()))
    say("어제 잘 잤어?")
    back()
    capture.turn(page, "목표")
    page.locator(".goals .name-tabs button", has_text="섬 여행").click()
    capture.settle(page)
    begin()
    t.check("목표 하나의 쪽은 그 목표로 적는다", place() == {"key": "goal:1", "label": "섬 여행"} and words() == [], place())
    back()
    doc("식당")
    begin()
    first = place()
    t.check("문서는 그 문서로 적는다", first["key"].startswith("doc:") and first["label"] == "섬 여행 › 식당" and words() == [], first)
    say("하나 더 넣어 줘")
    page.locator(".chat-menu").click()
    page.wait_for_timeout(500)
    rows_ = page.locator(".chat-side .talks button")
    t.check("대화 목록에 마지막으로 말을 건 화면을 쓴다", rows_.locator("small").all_inner_texts() == ["섬 여행 › 식당", "라이프"], rows_.all_inner_texts())
    dot = rows_.first.evaluate("""(row) => { const middle = (node) => { const { top, height } = node.getBoundingClientRect(); return top + height / 2; }, range = document.createRange();
      range.selectNodeContents(row.querySelector('span').firstChild); return [middle(row.querySelector('i')), middle(range), middle(row.querySelector('small'))]; }""")
    t.check("점은 제목 줄에 있고 화면의 이름은 그 아래에 있다", abs(dot[0] - dot[1]) <= 1 and dot[2] - dot[1] > 15, dot)
    t.shot(page, "places-side")
    rows_.nth(1).click()
    page.wait_for_function("document.querySelector('.turn.user .said')?.textContent === '어제 잘 잤어?'")
    page.wait_for_timeout(300)
    back()
    begin()
    t.check("다른 대화를 보기만 했으면 문서의 대화를 다시 연다", len(words()) == 1 and words() == ["하나 더 넣어 줘"], words())
    page.reload()
    page.wait_for_selector(".turn.user")
    t.check("대화를 다시 불러와도 같은 화면의 대화다", place() == first and len(words()) == 1, (place(), words()))
    back()
    page.locator("button.back").click()
    capture.settle(page)
    capture.turn(page, "라이프")
    begin()
    t.check("라이프로 돌아가면 라이프의 대화를 이어 연다", words() == ["어제 잘 잤어?"], words())
    back()
    capture.turn(page, "홈")
    begin()
    t.check("홈으로 돌아가면 홈의 대화를 이어 연다", words() == ["내일 비 와?"], words())
    page.locator(".chat-menu").click()
    page.wait_for_timeout(500)
    page.locator(".chat-side .fresh").click()
    page.wait_for_function("document.querySelectorAll('.turn').length === 0")
    page.wait_for_timeout(400)
    say("새로 물어볼게")
    t.check("새 대화도 연 화면의 대화가 된다", sent(server, "say")[-1]["page"]["key"] == "home" and sent(server, "say")[-1]["talk"] == 0, sent(server, "say")[-1])
    back()
    begin()
    t.check("한 화면에서는 마지막으로 말한 대화를 연다", words() == ["새로 물어볼게"], words())
    for view, key in (("stock=NVDA", "stock:NVDA"), ("issue=1", "issue:"), ("item=1", "item:1"), ("workout=w0", "workout:w0"), ("ledger=2026-11", "ledger"), ("trades=1", "trades"), ("links=1", "links")):
        page.goto(f"{capture.APP}?r={fixtures.BASE_KEY}&{view}", wait_until="networkidle")
        capture.settle(page)
        title = page.locator("#issue-bar").inner_text()
        begin()
        t.check(f"{view} 화면은 {key}로 적는다", place()["key"].startswith(key) and title in place()["label"] and words() == [], (place(), title))
    context.close()


def chat_dock(t: Bench) -> None:
    """화면 아래에 늘 있는 입력 칸과 아이콘 줄, 제목 띠의 뒤로가기 단추."""
    server, context, page = t.open(setup=lambda server: server.chat.script.extend(["plain"]))
    on = lambda: page.locator("nav.jump button.on").inner_text().strip()
    page.evaluate("window.__area = document.querySelector('.chat-input')")
    same = lambda: page.evaluate("__area === document.querySelector('.chat-input') && document.querySelectorAll('.dock').length === 1")
    # 세부 화면에는 아이콘 줄 없이 입력 칸만 있다.
    alone = lambda: same() and page.locator(".talk").is_visible() and page.locator("nav.jump").count() == 0
    capture.turn(page, "라이프")
    page.evaluate("scroller.scrollTo(0, 300)")
    page.wait_for_timeout(300)
    grown = page.evaluate("history.length")
    enter(page)
    t.check("입력 칸을 누르면 그 칸에 적던 채로 대화가 열린다", alone() and page.evaluate("document.activeElement === __area") and "chat=1" in page.url, page.url)
    t.shot(page, "dock-chat-390")
    t.plain(page, ".dock")
    page.locator(".chat-input").fill("적다 만 말")
    page.locator("button.back").click()
    page.locator(".chat-page").wait_for(state="detached")
    page.wait_for_timeout(500)
    t.check("돌아오면 보던 자리이고 적던 말이 남는다", abs(page.evaluate("scroller.scrollTop") - 300) < 4 and page.locator(".chat-input").input_value() == "적다 만 말" and same() and on() == "라이프", page.evaluate("scroller.scrollTop"))
    page.evaluate("__area.value = ''")
    for view in ("links", "alerts"):
        page.locator(".link-button" if view == "links" else ".alert-bell").click()
        capture.settle(page)
        box = page.locator("button.back").bounding_box()
        t.check(f"{view} 화면의 뒤로가기는 제목 띠의 왼쪽 끝에 있고 입력 칸이 그대로 있다", box["x"] == 0 and box["y"] == 0 and box["width"] >= 44 and box["height"] >= 44 and alone(), box)
        page.locator("button.back").click()
        capture.settle(page)
    capture.turn(page, "목표")
    page.locator(".goals .name-tabs button", has_text="섬 여행").click()
    capture.settle(page)
    page.locator('.goal[data-goal="1"] .goal-docs button', has_text="식당").click()
    capture.settle(page)
    page.evaluate("scroller.scrollTo(0, 260)")
    page.wait_for_timeout(300)
    y = page.evaluate("scroller.scrollTop")
    t.shot(page, "dock-doc-390")
    t.check("문서에는 아이콘 줄이 없고 입력 칸이 화면 아래에 있다", alone() and 780 <= page.evaluate("document.querySelector('.talk').getBoundingClientRect().bottom") <= 790, page.evaluate("document.querySelector('.talk').getBoundingClientRect().bottom"))
    enter(page)
    t.check("문서에서도 입력 칸에서 대화가 열린다", alone() and not page.locator(".chip").is_visible())
    page.locator("button.back").click()
    capture.settle(page)
    t.check("문서로 돌아오면 보던 자리다", "doc=" in page.url and y > 40 and abs(page.evaluate("scroller.scrollTop") - y) < 4, page.evaluate("scroller.scrollTop"))
    enter(page)
    page.locator(".chat-input").fill("내일 비 와?")
    page.locator('.chat-tool[data-does="send"]').click()
    page.wait_for_selector(".turn.agent:not(.wait)")
    t.check("적은 말만 보낸다", [body["text"] for body in sent(server, "say")] == ["내일 비 와?"], sent(server, "say"))
    page.locator("button.back").click()
    capture.settle(page)
    page.locator("button.back").click()
    capture.settle(page)
    t.check("세부 화면을 나오면 아이콘 줄이 돌아온다", on() == "목표" and page.locator("button.back").count() == 0 and same(), page.url)
    context.close()

    # 아이폰의 브라우저에서는 아이콘마다 보이지 않는 스위치를 깔아, 손가락이 누르면 진동하게 한다.
    server, context, page = t.open(script="Object.defineProperty(HTMLInputElement.prototype, 'switch', { value: true }); delete window.Telegram.WebApp.HapticFeedback;")
    t.check("아이콘마다 스위치가 단추를 덮는다", page.evaluate("[...document.querySelectorAll('nav.jump button')].map((button) => { const box = button.getBoundingClientRect(); return document.elementFromPoint(box.x + box.width / 2, box.y + box.height / 2) === button.querySelector('input.buzz[switch]'); })") == [True] * 5)
    opened = page.evaluate("history.length")
    for name in ("라이프", "라이프", "자산"):
        box = page.locator("nav.jump button", has_text=name).bounding_box()
        page.mouse.click(box["x"] + box["width"] / 2, box["y"] + 20)
        capture.settle(page)
        t.check(f"스위치를 누르면 {name} 페이지를 연다", on() == name, on())
    from_, to = (page.locator("nav.jump button", has_text=name).bounding_box() for name in ("자산", "목표"))
    page.mouse.move(from_["x"] + 36, from_["y"] + 20)
    page.mouse.down()
    page.mouse.move(to["x"] + 36, to["y"] + 20, steps=8)
    page.mouse.up()
    capture.settle(page)
    t.check("끌어서 옮기면 놓은 페이지를 연다", on() == "목표", on())
    context.close()
    server, context, page = t.open(uid=2)
    t.check("본인이 아니면 입력 칸과 아이콘 줄이 없다", page.locator(".dock").count() == 0)
    context.close()


def chat_photos(t: Bench) -> None:
    """말에 사진을 붙여 보내기."""
    server, context, page = chat_page(t, "text", ["plain", "plain", "plain"])
    plus, shots, tool, file = page.locator(".chat-plus"), page.locator(".chat-tray .shot"), page.locator(".chat-tool"), page.locator(".talk input[type=file]")
    boxes = page.evaluate("['.talk', '.chat-input', '.chat-plus', '.chat-mic', '.dock button.back'].map((name) => { const { left, right, top, bottom } = document.querySelector(name).getBoundingClientRect(); return { left, right, top, bottom }; })")
    t.check("아랫줄 왼쪽 끝에 뒤로가기와 사진 단추가 차례로, 음성 단추와 같은 높이에 있다", boxes[4]["left"] - boxes[0]["left"] <= 10 and boxes[4]["right"] <= boxes[2]["left"] <= boxes[4]["right"] + 10 and boxes[4]["top"] == boxes[2]["top"] == boxes[3]["top"] >= boxes[1]["bottom"] and boxes[3]["left"] > 300 and not page.locator(".chat-tray").is_visible(), boxes)
    with page.expect_file_chooser() as chosen:
        plus.click()
    t.check("누르면 사진 여러 장을 고른다", chosen.value.is_multiple() and file.get_attribute("accept") == "image/*")
    chosen.value.set_files([picture((1800, 2400), True), picture((800, 600)), {"name": "broken.heic", "mimeType": "image/heic", "buffer": b"none"}])
    t.check("고른 사진을 글 위에 늘어놓고, 열 수 없는 사진은 그 자리에 쓴다", soon(page, lambda: page.locator(".shot[data-state=sent]").count() == 2) and shots.all_inner_texts()[2].startswith("열 수 없는 사진") and page.locator(".chat-tray").bounding_box()["y"] < page.locator(".chat-input").bounding_box()["y"], shots.all_inner_texts())
    t.check("보낼 수 없는 사진이 있으면 보내지 못한다", tool.get_attribute("data-does") == "send" and tool.is_disabled())
    t.shot(page, "photos-tray")
    shots.last.locator("button").click()
    asked = lambda: [body for path, body in server.home_asked if path == "/act" and body.get("do") == "send"]
    t.check("빼면 나머지를 보낼 수 있다", shots.count() == 2 and tool.is_enabled() and len(asked()) == 2, shots.count())
    with Image.open(io.BytesIO(base64.b64decode(asked()[0]["data"]))) as first:
        t.check("줄인 JPEG만 보낸다", first.size == (1200, 1600) and not first.getexif(), first.size)
    page.locator(".chat-input").fill("점심이야")
    tool.click()
    page.wait_for_selector(".turn.agent:not(.wait)")
    ids = [body["photo"] for body in asked()]
    t.check("말과 사진의 번호를 함께 보내고 줄을 비운다", [(body["text"], body["photos"]) for body in sent(server, "say")] == [("점심이야", ids)] and shots.count() == 0 and not tool.is_visible(), sent(server, "say"))
    mine = page.locator(".turn.user").last
    t.check("말풍선 위에 사진이 있고 다시 받지 않는다", soon(page, lambda: mine.locator(".shot img[src]").count() == 2) and mine.locator(".said").inner_text() == "점심이야" and not [1 for path, body in server.home_asked if body.get("do") == "photo"])
    t.shot(page, "photos-sent")
    mine.locator(".shot").first.click()
    page.wait_for_timeout(200)
    t.check("누르면 크게 보인다", page.locator(".viewer img").is_visible())
    page.locator(".viewer").click()
    page.wait_for_timeout(300)

    server.home_status = 503
    file.set_input_files(picture((640, 480)))
    t.check("서버가 받지 못하면 다시 보내기를 쓴다", soon(page, lambda: shots.first.get_attribute("data-state") == "lost") and "다시 보내기" in shots.first.inner_text() and tool.is_disabled())
    server.home_status = None
    shots.first.locator("span").click()
    t.check("누르면 다시 보낸다", soon(page, lambda: shots.first.get_attribute("data-state") == "sent") and tool.is_enabled())
    page.locator("button.back").click()
    page.locator(".chat-page").wait_for(state="detached")
    capture.settle(page)
    t.check("다른 화면의 입력 칸에는 사진과 단추가 없다", not plus.is_visible() and not page.locator(".chat-tray").is_visible() and page.locator(".talk").bounding_box()["height"] == 46)
    enter(page)
    tool.click()
    page.wait_for_function("document.querySelectorAll('.turn.agent:not(.wait)').length === 2", timeout=10000)
    last = page.locator(".turn.user").last
    t.check("글 없이 사진만 보내면 말풍선 없이 사진만 둔다", sent(server, "say")[-1]["text"] == "" and len(sent(server, "say")[-1]["photos"]) == 1 and last.locator(".shot").count() == 1 and last.locator(".said").count() == 0, sent(server, "say")[-1])
    t.check("떠났다가 돌아오면 앞의 사진을 서버에서 받는다", soon(page, lambda: page.locator(".turn.user").first.locator(".shot img[src]").count() == 2) and len([1 for path, body in server.home_asked if body.get("do") == "photo"]) == 2)
    t.shot(page, "photos-only")
    file.set_input_files([picture((60, 60))] * 9)
    t.check("여섯 장까지 붙인다", soon(page, lambda: page.locator(".shot[data-state=sent]").count() == 6) and plus.is_disabled() and page.evaluate("document.documentElement.scrollWidth <= innerWidth"), shots.count())
    memory = stored(page)
    t.check("사진은 기기에 남지 않는다", "data:image" not in memory and ids[0] not in memory, memory[:200])
    context.close()


@talking
def chat_stop(t: Bench) -> None:
    """처리하고 있는 부탁을 멈춘다."""
    server, context, page = chat_page(t, "text", ["move", "plain"])
    server.chat.hold = True
    does = lambda: page.locator(".chat-tool:visible").first.get_attribute("data-does")
    page.locator(".chat-input").fill("모임 여덟 시로 옮겨 줘")
    page.locator('.chat-tool[data-does="send"]').click()
    page.wait_for_selector('.chat-tool[data-does="stop"]:enabled')
    t.check("처리하는 동안 마이크 오른쪽에 멈춤 단추가 있다", page.locator(".chat-tool").get_attribute("aria-label") == "멈추기" and page.locator(".chat-mic").bounding_box()["x"] < page.locator(".chat-tool").bounding_box()["x"] and page.locator(".turn.wait").count() == 1)
    t.shot(page, "stop-390")
    page.locator(".chat-input").fill("다음 말")
    t.check("적는 동안에도 멈춤 단추다", does() == "stop")
    page.locator(".chat-tool").click()
    page.wait_for_selector(".turn.agent:not(.wait)")
    page.wait_for_timeout(300)
    asked = sent(server, "stop")
    t.check("누르면 그 부탁을 멈추고 멈췄다고 쓴다", len(asked) == 1 and asked[0]["id"] == sent(server, "say")[0]["id"] and page.locator(".turn.agent").last.inner_text() == "멈췄어요.", asked)
    server.chat.hold = False
    t.check("멈춘 뒤에는 적어 둔 말을 보낼 수 있다", does() == "send" and page.locator(".chat-tool").is_enabled())
    page.locator(".chat-tool").click()
    page.wait_for_function("document.querySelectorAll('.turn.agent:not(.wait)').length === 2")
    t.check("다음 부탁의 답을 받는다", page.locator(".turn.agent").last.inner_text() == "내일은 비가 오지 않아요.", page.locator(".turn.agent").all_inner_texts())
    page.wait_for_function("document.querySelector('.chat-tool').hidden")
    context.close()

    server, context, page = chat_page(t, script=["plain"])
    server.chat.hold = True
    phase(page, "think")
    page.wait_for_selector(".chat-words .doing")
    page.locator(".chat-orb").click()
    page.wait_for_function("document.querySelector('.chat-orb').dataset.phase !== 'think'")
    t.check("음성 모드에서는 작업하는 원을 누르면 멈춘다", len(sent(server, "stop")) == 1 and "멈췄어요." in page.locator(".chat-words").inner_text(), page.locator(".chat-words").inner_text())
    context.close()


def chat_maps(t: Bench) -> None:
    """대화에 뜨는 지도와 목표 문서의 부품."""
    def setup(server):
        for n in range(4):
            server.chat.say("user", f"지난 길 {n + 1}", f"way-{n}")
            server.chat.say("agent", "가는 길이에요.", f"way-{n}", "answer", screen=server.chat.show("way"))
    server, context, page = chat_page(t, "text", script=["trip"], setup=setup)
    context.route("https://tiles.openfreemap.org/**", lambda route: route.fulfill(status=200, body=json.dumps(BLANK), headers={"Access-Control-Allow-Origin": "*", "Content-Type": "application/json"}))
    page.wait_for_selector(".place-map >> nth=3")
    page.evaluate("history.back()")
    page.locator(".chat-page").wait_for(state="detached")
    page.wait_for_timeout(500)
    page.locator(".chat-input").click()
    page.wait_for_selector(".place-map >> nth=3")
    drawn = lambda: page.locator(".chat-page canvas").count()
    last = page.locator(".place-map").nth(3)
    t.check("화면에 들어온 지도를 그리고 핀에 번호를 쓴다", soon(page, lambda: last.locator(".pin").all_inner_texts() == ["1", "2"]), last.inner_text())
    t.check("보이지 않는 지도는 만들지 않는다", drawn() < 4, drawn())
    t.check("지도 아래에 번호와 이름, 짧은 글을 쓴다", [" ".join(text.split()) for text in last.locator("li").all_inner_texts()] == ["1 시험역", "2 이름이 길어서 한 줄에 다 들어가지 않는 시험미술관 별관 걸어서 18분"], last.locator("ol").inner_text())
    t.check("앱이 모르는 요소는 건너뛰고 나머지를 그린다", page.locator(".turn.agent").last.locator(".a2ui .act").inner_text() == "걷는 길 열기" and "모르는 요소" not in page.locator(".chat-list").inner_text())
    last.locator("li button").nth(1).click()
    t.check("이름을 누르면 지도의 그 핀을 고른다", last.locator(".pin.on").all_inner_texts() == ["2"] and last.locator("li.on").count() == 1, last.inner_html()[-400:])
    page.wait_for_timeout(600)
    last.locator(".pin").first.dispatch_event("click")
    t.check("핀을 누르면 그 이름을 고른다", last.locator("li.on").inner_text().split() == ["1", "시험역"], last.locator("ol").inner_text())
    page.wait_for_timeout(600)
    t.shot(page, "chat-map")
    last.locator(".grow").click()
    full = page.locator("body > .map.full")
    t.check("크게 본 지도는 대화 위에 뜬다", full.locator(".cards button").count() == 2 and page.evaluate("document.elementFromPoint(195, 300).closest('.map.full') !== null"))
    page.wait_for_timeout(600)
    t.shot(page, "chat-map-full")
    page.mouse.move(195, 400)
    for _ in range(12):
        page.mouse.wheel(0, 600)
        page.wait_for_timeout(60)
    page.wait_for_timeout(600)
    spots = [node.bounding_box() for node in full.locator(".pin").all()]
    gap = ((spots[1]["x"] + spots[1]["width"] / 2 - spots[0]["x"] - spots[0]["width"] / 2) ** 2 + (spots[1]["y"] + spots[1]["height"] / 2 - spots[0]["y"] - spots[0]["height"] / 2) ** 2) ** .5
    t.check("멀리서 보아 겹치는 핀은 번호가 보이게 비켜 놓는다", 23 <= gap <= 27, (gap, spots))
    page.keyboard.press("Escape")
    t.check("줄이면 대화의 제자리로 돌아온다", page.locator(".map.full").count() == 0 and last.locator(".map").count() == 1)
    for n in (0, 1, 2, 3, 0):
        page.locator(".place-map").nth(n).scroll_into_view_if_needed()
        t.check(f"{n + 1}번째 지도로 옮기면 그 지도가 보인다", soon(page, lambda: page.locator(".place-map").nth(n).locator(".pin").count() == 2, 15) and drawn() <= 3, drawn())
    page.locator(".chat-input").fill("첫날 일정 보여 줘")
    page.locator(".chat-tool").click()
    page.wait_for_selector(".a2ui .budget-part")
    flat = lambda name: [" ".join(text.split()) for text in page.locator(f".a2ui {name}").all_inner_texts()]
    t.check("문서의 동선과 비용을 대화에 그린다", flat(".days-part .lead") == ["들어가서 쉬어요"] and flat(".days-part .meta") == ["섬 시각"] and len(flat(".stop")) == 3 and flat(".total") == ["5.2만 원 / 20만 원"], (flat(".lead"), flat(".total")))
    t.check("대화에서는 읽기만 한다", page.locator(".a2ui .part :is(.swap, button.cost, [data-pick])").count() == 0)
    page.locator(".a2ui .stop .face").nth(2).click()
    t.check("가는 곳을 누르면 자세한 내용을 펼친다", flat(".inner a") == ["길찾기", "메뉴"], flat(".inner"))
    page.locator(".a2ui .part").first.scroll_into_view_if_needed()
    page.wait_for_timeout(600)
    t.shot(page, "chat-trip")
    page.locator(".a2ui .days-line button").nth(1).click()
    t.check("날짜를 바꿔 본다", flat(".days-part .lead") == ["전망대에 올라요"], flat(".lead"))
    page.locator(".a2ui .part .grow").click()
    page.locator(".map.full").wait_for()
    page.evaluate("history.back()")
    t.check("크게 본 채 대화를 나가면 지도를 걷는다", soon(page, lambda: page.locator(".map, .chat-page").count() == 0), page.locator(".map, .chat-page").count())
    context.close()


def chat_fit(t: Bench) -> None:
    """두 모드가 360px과 390px에서 넘치지 않는다."""
    for width in (360, 390):
        def setup(server):
            server.chat.past(days=1, each=1)
            for name in ("goods", "search", "booking", "chart", "every", "way", "trip"):
                say = fixtures.SAYS[name]
                server.chat.say("user", say["heard"], f"old-{name}")
                server.chat.say("agent", say["reply"], f"old-{name}", "answer", screen=server.chat.show(name), links=say.get("links", []), changes=[{**fixtures.MOVED, "text": "일정 변경: 이름이 아주 길어서 한 줄에 다 들어가지 않는 일정"}])
        server, context, page = chat_page(t, "text", setup=setup, before="window.__deaf = true", width=width)
        page.wait_for_selector(".a2ui >> nth=6")
        page.wait_for_timeout(500)
        bad = page.evaluate(LAYOUT)
        t.check(f"{width}px 글 모드에 넘침·접힘·잘림이 없다", not bad, bad)
        for n in range(7):
            page.locator(".a2ui").nth(n).scroll_into_view_if_needed()
            t.shot(page, f"fit-text-{n}-{width}")
        page.locator(".chat-mic").click()
        phase(page, "hear")
        t.shot(page, f"fit-voice-{width}")
        for n in range(7):
            page.locator(".chat-dots button").nth(n + 1).click()
            page.wait_for_timeout(450)
            bad = page.evaluate(LAYOUT)
            t.check(f"{width}px {slide(page)} 화면에 넘침·접힘·잘림이 없다", not bad, bad)
            t.shot(page, f"fit-voice-{n}-{width}")
        context.close()
    server, context, page = t.open(uid=2)
    page.goto(f"{capture.APP}?chat=1", wait_until="networkidle")
    page.wait_for_timeout(500)
    t.check("본인이 아니면 입력 칸도 대화도 없다", page.locator(".dock, .chat-orb, .chat-text").count() == 0 and not server.chat.asked and not any("chat-view" in request.url for request in page.requests), page.locator("body").inner_text()[:200])
    t.shot(page, "chat-nonowner")
    context.close()


def modal(t: Bench) -> None:
    """거래 상자는 화면의 60%를 넘지 않고, 상자를 밀면 상자 안만 움직인다."""
    server, context, page = t.open(setup=lambda server: setattr(server, "home", fixtures.home_busy()))
    finger = context.new_cdp_session(page)
    finger.send("Emulation.setTouchEmulationEnabled", {"enabled": True})

    def swipe(x, y, dy):
        finger.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y}]})
        for i in range(1, 11):
            finger.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x, "y": y + dy * i / 10}]})
            page.wait_for_timeout(16)
        finger.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
        page.wait_for_timeout(400)

    page.locator(".home-trades .asset-item[role=button]").first.click()
    card = page.locator(".home-detail .card")
    box, at = card.bounding_box(), page.evaluate("scroller.scrollTop")
    t.check("거래 상자의 높이는 화면의 60% 이하", box["height"] <= 480, box)
    t.shot(page, "modal-390")
    x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    swipe(x, y, -150)
    moved = card.evaluate("(node) => node.scrollTop")
    t.check("상자를 밀면 상자 안이 움직인다", moved > 50, moved)
    t.check("상자를 내려도 이름과 닫기 단추가 보인다", abs(page.locator(".home-detail h3").bounding_box()["y"] - box["y"]) < 1)
    t.shot(page, "modal-scrolled-390")
    for _ in range(4):
        swipe(x, y, -200)
    swipe(x, box["y"] - 60, -200)
    swipe(x, box["y"] - 60, 200)
    t.check("상자 끝까지 밀거나 상자 밖을 밀어도 뒤의 페이지는 그대로", page.evaluate("scroller.scrollTop") == at, (page.evaluate("scroller.scrollTop"), at))
    page.locator(".home-detail .close").click()
    swipe(195, 400, 200)
    t.check("상자를 닫으면 페이지가 다시 움직인다", page.evaluate("scroller.scrollTop") < at - 50, (page.evaluate("scroller.scrollTop"), at))
    context.close()


def holdings(t: Bench) -> None:
    """자산 페이지의 상세 보유 종목."""
    server, context, page = t.open()
    capture.turn(page, "자산")
    lines = page.locator(".page.asset > .rows .asset-item").evaluate_all("(list) => list.map((n) => [n.querySelector('strong').textContent, n.querySelector('small').textContent.split(' · ').pop()])")
    items = [one for one in fixtures.account()["items"] if one["sector"] != "sgov"]
    want = [[one["name"], {"nasdaq": "나스닥", "biotech": "바이오"}.get(one["sector"], "배율 계산 제외")] for one in items]
    place = ["나스닥", "바이오", "배율 계산 제외"]
    t.check("두 지수와 지수 밖 종목을 차례로 쓰고 대기자금은 쓰지 않는다", lines == sorted(want, key=lambda one: place.index(one[1])) and {one[1] for one in lines} == set(place), (lines, want))
    t.shot(page, "asset-390")
    context.close()


def orders(t: Bench) -> None:
    """투자 거래 내역 화면. 두 지수의 승인 카드는 함께 나오고 결정은 따로 받는다."""
    server, context, page = t.open()
    capture.turn(page, "자산")
    page.locator(".asset-trades[data-open=trades]").click()
    page.wait_for_selector(".trade .act")
    capture.settle(page)
    asks = page.locator(".trade:has(.act)")
    t.check("두 지수의 주문 요청을 한 화면에 둔다", page.locator("#issue-bar").inner_text() == "투자 거래 내역" and asks.locator(".top b").all_inner_texts() == ["나스닥 리밸런싱 주문 요청", "바이오 리밸런싱 주문 요청"], asks.locator(".top b").all_inner_texts())
    asks.nth(1).locator('[data-decision="approve"]').click()
    done = lambda: asks.evaluate_all("(list) => list.map((n) => n.querySelector('[data-decision=approve]').textContent)")
    t.check("바이오를 승인해도 나스닥은 그대로다", soon(page, lambda: done() == ["승인", "승인함"]), done())
    asks.nth(0).locator('[data-decision="cancel"]').click()
    t.check("나스닥을 취소해도 바이오의 승인은 그대로다", soon(page, lambda: "취소함" in asks.nth(0).inner_text()) and done() == ["승인", "승인함"], asks.all_inner_texts())
    past = page.locator(".trade-sum ~ .trade").evaluate_all("(list) => list.map((n) => [n.dataset.date, n.querySelector('.top b').textContent.split(' · ')[1]])")
    t.check("지난 거래는 두 지수를 섞어 최근 것부터 놓는다", {name for _, name in past} == {"나스닥", "바이오"} and [day for day, _ in past] == sorted((day for day, _ in past), reverse=True), past)
    t.shot(page, "orders-390")
    page.locator("button.back").click()
    capture.settle(page)
    t.check("뒤로 가면 자산 페이지다", page.locator("nav.jump button.on").inner_text().strip() == "자산", page.locator("nav.jump button.on").all_inner_texts())
    for address in ("trades=nasdaq", "tgWebAppStartParam=trades-nasdaq"):
        page.goto(f"{capture.APP}?{address}", wait_until="networkidle")
        capture.settle(page)
        t.check(f"{address} 주소도 두 지수의 거래 내역을 연다", page.locator("#issue-bar").inner_text() == "투자 거래 내역" and asks.count() == 2, (page.locator("#issue-bar").inner_text(), asks.count()))
    context.close()


def kinds(page) -> dict:
    """항목별 지출 막대의 항목 → 금액."""
    return dict(page.evaluate("[...document.querySelectorAll('.bars button')].map((n) => [n.dataset.kindName, +n.getAttribute('aria-label').replace(/^.* /, '').replace(/[^0-9]/g, '')])"))


def spending(t: Bench) -> None:
    """자산 페이지의 항목별 지출과, 거래 상세 내역 화면의 거래."""
    server, context, page = t.open()
    capture.turn(page, "자산")
    month, held = server.home["months"]["2026-11"], kinds(page)
    t.check("항목별 지출의 합은 그 달 지출", sum(held.values()) == month["spend"] and list(held.values()) == sorted(held.values(), reverse=True), held)
    page.locator(".asset-tabs .tabline > button").nth(1).click()
    capture.settle(page, 700)
    page.locator(".bars button", has_text="식비").click()
    opener = page.locator(".money-charts ~ .since-row [data-category], .money-charts [data-category]")
    t.check("막대를 누르면 그 항목의 금액과 거래 단추를 쓴다", "식비 5건" in page.locator(".money-charts .slide").nth(1).inner_text() and opener.all_inner_texts() == ["식비 거래 보기"], page.locator(".asset-charts").inner_text())
    page.locator(".bars button", has_text="식비").click()
    t.check("다시 누르면 합계로 돌아간다", opener.count() == 0 and f"{month['spend']:,}원" in page.locator(".money-charts .slide").nth(1).inner_text())
    page.locator(".bars button", has_text="식비").click()
    opener.click()
    capture.settle(page)
    shown = page.locator(".home-entries .asset-item").count()
    t.check("거래 단추는 그 항목의 거래만 연다", shown == 5 and "식비 5건만" in page.locator(".home-entries").inner_text(), shown)
    t.shot(page, "ledger-filter-390")
    page.locator(".ledger .all").click()
    t.check("모두 보기를 누르면 거르지 않는다", "건만" not in page.locator(".home-entries").inner_text() and page.locator(".home-entries .asset-item").count() > shown)
    page.locator(".home-entries .more").click()
    shown, count = page.locator(".home-entries .asset-item").count(), len([e for e in server.home["entries"] if e["date"].startswith("2026-11")])
    t.check("더 보기", shown == count and page.locator(".home-entries .more").count() == 0, (shown, count))
    bought = page.locator(".home-entries .asset-item", has_text="가맹점 라").inner_text()
    t.check("이름 아래에 시각과 산 물건, 금액 아래에 카드를 쓰고 분류는 쓰지 않는다", "14:05 · 무선 청소기 먼지 봉투 외 2개\n" in bought and bought.endswith("원\n카드 하나") and "쇼핑" not in bought, bought)
    page.locator(".home-entries .asset-item", has_text="저축 통장").first.click()
    text = page.locator(".home-detail").inner_text()
    t.check("본인 이체를 누르면 거래와 분류만 보인다", "거래 1건" in text and "분류\n본인 이체" in text.replace("\n\n", "\n") and "메모" not in text and page.locator(".home-detail .tabs").count() == 0, text)
    t.shot(page, "transfer-390")
    page.locator(".home-detail .close").click()
    page.locator(".home-entries .asset-item", has_text="가맹점 가").first.click()
    text = page.locator(".home-detail").inner_text()
    t.check("거래를 누르면 묶음의 거래를 모두 보인다", "거래 5건" in text and "11월 2일 (월) 12:31" in text and page.locator(".home-detail .tabs .on").inner_text() == "식비", text)
    page.locator(".home-detail .close").click()
    page.locator(".home-entries .asset-item", has_text="가맹점 다").click()
    page.locator(".home-detail .tabs button", has_text="쇼핑").click()
    page.locator(".home-confirm .yes").click()
    capture.settle(page)
    path, body = next(asked for asked in server.home_asked if asked[0] == "/act")
    t.check("분류를 보내고 다시 그린다", body == {"action": "category", "group": "g-가맹점 다", "category": "쇼핑"} and page.locator(".home-detail").count() == 0, body)
    page.locator("button.back").click()
    capture.settle(page)
    t.check("고친 분류로 막대를 그린다", kinds(page)["쇼핑"] == 158000 + 39000 and "확인 필요" not in kinds(page), kinds(page))
    context.close()


def charts(t: Bench) -> None:
    """자산 페이지의 지출과 총자산 그림 카드 세 장."""
    server, context, page = t.open(setup=lambda server: server.home["entries"].extend(
        {"id": f"k{n}", "date": "2026-11-15", "time": "10:00", "kind": "spend", "source": "c1", "name": f"상대 {n}", "category": f"항목 {n}", "item": "", "amount": 9000 + n, "group": ""} for n in range(8)) or fixtures.home_sums(server.home))
    capture.turn(page, "자산")
    total = page.locator(".asset-sum b:not(.veiled)").inner_text()
    page.locator(".asset-more").click()
    held = won(page.locator(".asset-part", has_text="증권 평가액").locator("strong > :last-child").inner_text())
    tabs, slide = page.locator(".asset-tabs .tabline > button"), lambda i: page.locator(".money-charts .slide").nth(i)
    t.check("탭 세 개", tabs.all_inner_texts() == ["총자산 변화", "항목별 지출", "지난달 비교"], tabs.all_inner_texts())
    tabs.nth(1).click()
    capture.settle(page, 700)
    bars = page.locator(".bars")
    width = bars.evaluate("(node) => [node.scrollWidth, node.clientWidth]")
    bars.evaluate("(node) => { node.scrollLeft = 200; }")
    page.wait_for_timeout(100)
    page.locator(".bars button", has_text="항목 7").click()
    capture.settle(page)
    t.check("항목이 많으면 막대를 옆으로 밀어 보고, 항목을 골라도 민 자리에 머문다", width[0] > width[1] and bars.evaluate("(node) => node.scrollLeft") == 200, width)
    t.shot(page, "bars-390")
    heights = page.evaluate("[...document.querySelectorAll('.bars i')].map((n) => n.offsetHeight)")
    amounts = list(kinds(page).values())
    t.check("막대 높이는 금액에 비례한다", all(abs(h / heights[0] - a / amounts[0]) < .03 for h, a in zip(heights, amounts)), (heights, amounts))
    tabs.nth(2).click()
    capture.settle(page, 900)
    pile = lambda month, last: sum(day["spend"] for date, day in server.home["days"].items() if date.startswith(month) and int(date[8:]) <= last)
    now, old = pile("2026-11", 19), pile("2026-10", 19)
    text = slide(2).inner_text()
    t.check("지난달 같은 날까지의 지출과 견준다", f"{now:,}원" in text and f"10월보다 {now - old:,}원 더 씀" in text and slide(2).locator("path").count() == 2, text)
    box = slide(2).locator("svg").bounding_box()
    page.mouse.click(box["x"] + box["width"] * (48 + 4 / 30 * 298) / 360, box["y"] + box["height"] / 2)
    capture.settle(page)
    now, old = pile("2026-11", 5), pile("2026-10", 5)
    text = slide(2).inner_text()
    t.check("누른 날까지의 지출을 견준다", "11월 1일~5일" in text and f"{now:,}원" in text and f"{now - old:,}원 더 씀" in text, text)
    tabs.nth(0).click()
    capture.settle(page, 900)
    text = slide(0).inner_text()
    t.check("이번 달 총자산은 내 자산과 같다", abs(won(slide(0).locator(".val b").inner_text()) - won(total)) <= 2 and "10월보다" in text, (text, total))
    t.check("이번 달 투자자산은 증권 평가액과 같다", f"투자자산 {held:,}원" in text, (text, held))
    gaps = slide(0).evaluate("(node) => [...node.querySelectorAll('text')].filter((n) => ['총자산', '투자자산(현금 제외)'].includes(n.textContent)).map((n) => n.getBBox().x - n.nextElementSibling.getBBox().x - 9)")
    t.check("범례의 점과 이름 사이는 이름의 길이와 상관없이 같다", len(gaps) == 2 and all(abs(gap - 4.5) < 1.5 for gap in gaps), gaps)
    drawn = slide(0).evaluate("(node) => [...node.querySelectorAll('path')].map((p) => (p.getAttribute('d').match(/[ML]/g) || []).length)")
    t.check("투자자산은 모든 달을, 총자산은 은행 기록이 있는 달만 잇는다", drawn == [4, 2], drawn)
    t.shot(page, "wealth-now-390")
    sheet(page, "2026-09", place=".asset-charts")
    text = slide(0).inner_text()
    t.check("달을 넘겨도 보던 그림에 머물고, 은행 기록이 없는 달은 투자자산만", tabs.nth(0).get_attribute("class") == "on" and "25,500,000원" in text and "은행 기록이 없어 투자자산만" in text, text)
    t.shot(page, "wealth-390")
    context.close()


def trades(t: Bench) -> None:
    """홈의 거래 절. 고른 날짜의 거래와 거래 예정."""
    server, context, page = t.open()
    box = page.locator(".home-trades")
    part = lambda name: page.evaluate("(name) => { const node = [...document.querySelectorAll('.home-trades mark')].find((n) => n.textContent === name).nextElementSibling; return node.matches('.empty') ? node.textContent : [...node.children].map((n) => [n.querySelector('strong').firstChild.textContent, n.lastElementChild.querySelector('strong').textContent]); }", name)
    pick = lambda day: page.locator(f'.home [data-day="{day}"]').click()
    def turn(way):
        week(page, way)
        capture.settle(page, 700)
    def wanted(day):
        own = sorted((e for e in server.home["entries"] if e["date"] == day), key=lambda e: e["time"], reverse=True)
        return [[e["name"], f"{e['amount']:,}원" if e["kind"] in ("transfer", "settlement") else f"{'+' if e['kind'] == 'income' else '−'}{e['amount']:,}원"] for e in own] or "거래가 없어요"
    heads = page.locator(".page.home h2").all_inner_texts()
    t.check("목표, 라이프, 거래 순서로 절을 나눈다", [head.split("\n")[0] for head in heads] == ["목표", "라이프", "거래"], heads)
    t.check("거래 절은 최근 거래와 거래 예정으로 나눈다", box.locator("mark").all_inner_texts() == ["최근 거래", "거래 예정"], box.inner_text())
    t.check("처음에는 오늘의 거래만 보인다", part("최근 거래") == wanted(fixtures.TODAY) and part("거래 예정") == "예정된 거래가 없어요" and "11월 19일 (목)" in box.inner_text(), box.inner_text())
    t.shot(page, "home-390", True)
    for day in ("2026-11-17", "2026-11-18"):
        pick(day)
        t.check(f"{day}을 누르면 그날의 거래만 보인다", part("최근 거래") == wanted(day), (part("최근 거래"), wanted(day)))
    turn("next")
    pick("2026-11-25")
    t.check("거래 예정이 있는 날은 그날의 거래 예정만 보인다", part("최근 거래") == "거래가 없어요" and part("거래 예정") == [["카드 하나 대금", "−372,100원"]] and "생활비 통장" in box.inner_text(), box.inner_text())
    t.shot(page, "due-390", True)
    turn("prev")
    turn("prev")
    day = "2026-11-12"
    t.check("주를 넘기면 새로 고른 날짜의 거래를 보인다", part("최근 거래") == wanted(day) and "11월 12일" in box.inner_text(), box.inner_text())
    page.locator(".home-key .today").click()
    capture.settle(page, 900)
    t.check("오늘 보기를 누르면 오늘의 거래로 돌아온다", part("최근 거래") == wanted(fixtures.TODAY), box.inner_text())
    line = box.locator(".asset-item").first
    line.click()
    t.check("거래를 누르면 거래 상자를 연다", page.locator(".home-detail h3").inner_text().startswith(line.locator("strong").first.inner_text()), page.locator(".home-detail").all_inner_texts())
    page.locator(".home-detail .close").click()
    server.home["entries"].append({"id": "new", "date": fixtures.TODAY, "time": "23:10", "kind": "spend", "source": "c1", "name": "새 상대", "category": "식비", "item": "", "amount": 7700, "group": "g-new"})
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page)
    t.check("새 거래가 오면 맨 위에 쓴다", part("최근 거래") == wanted(fixtures.TODAY) and "새 상대" in line.inner_text(), line.inner_text())
    context.close()


def plans(t: Bench) -> None:
    """메시지에서 찾은 일정은 알림 화면의 제안 탭에 있고, 승인하면 달력의 일정이 되고, 거절하면 사라진다."""
    server, context, page = t.open()
    lit = lambda: "new" in page.locator(".alert-bell").get_attribute("class").split()
    t.check("홈에는 답할 카드가 없고, 보지 않은 제안은 알림 단추의 빨간 점으로 알린다", page.locator("[data-plan], [data-review], [data-ask]").count() == 0 and "일정 제안" not in page.locator(".page.home").inner_text() and soon(page, lit))
    offers(page)
    cards = page.locator("[data-plan]")
    lines = [[line for line in text.split("\n") if line][:3] for text in cards.all_inner_texts()]
    t.check("일정 제안은 알림 카드에 날짜, 시각, 이름, 장소, 앱을 보인다", page.locator("[data-plan] .lamp").count() == 2
            and lines == [["일정 제안", "11월 27일 (금) · 시각 미정", "신청서 제출. 문자 메시지에서 찾은 일정이에요."], ["일정 제안", "11월 21일 (토) · 18:30", "저녁 약속 · 약속 장소. 메신저 메시지에서 찾은 일정이에요."]], lines)
    t.shot(page, "plans-390", True)
    cards.filter(has_text="저녁 약속").get_by_role("button", name="승인").click()
    capture.settle(page)
    t.check("승인한 카드는 사라지고 탭의 수가 준다", ("/act", {"action": "plan", "id": "m1", "decision": "approve"}) in server.home_asked and cards.count() == 1 and page.locator(".alerts-page .tabline button").nth(1).inner_text() == "제안4", server.home_asked)
    cards.get_by_role("button", name="거절").click()
    capture.settle(page)
    t.check("모두 결정하면 카드도 없다", ("/act", {"action": "plan", "id": "m2", "decision": "reject"}) in server.home_asked and cards.count() == 0 and "일정 제안" not in page.locator(".offers").inner_text()
            and page.locator("[data-review]").count() == 3, server.home_asked)
    t.check("기기에는 본 제안의 번호만 남는다", "offer:m1" in stored(page) and not any(word in stored(page) for word in ("저녁 약속", "신청서", "점심값")), stored(page))
    page.locator("button.back").click()
    capture.settle(page)
    page.locator('.home [data-day="2026-11-21"]').click()
    t.check("승인한 일정은 달력에 있다", "저녁 약속" in page.locator(".home-day").inner_text(), page.locator(".home-day").inner_text())
    for one in server.home["alarms"]:
        one["read"] = True
    fresh = lambda: page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    fresh()
    t.check("본 제안만 있으면 빨간 점이 없다", soon(page, lambda: not lit()))
    server.home["plans"] = [{"id": "m9", "date": "2026-11-28", "time": "11:00", "title": "새 약속", "place": "", "app": "메신저"}]
    fresh()
    t.check("새 제안이 오면 빨간 점이 다시 붙는다", soon(page, lit))
    context.close()


def questions(t: Bench) -> None:
    """제안 탭의 물음 카드."""
    server, context, page = t.open(setup=lambda server: server.home.update(questions=fixtures.questions()))
    offers(page)
    cards, box = page.locator("[data-ask]"), page.locator(".offers")
    acts = lambda: [body for path, body in server.home_asked if path == "/act"]
    lines = [[line for line in text.split("\n") if line][:3] for text in cards.all_inner_texts()]
    t.check("가장 최근 물음은 제안 탭의 맨 위에 있고, 물음마다 종류와 묻는 일의 때, 글을 쓴다", box.locator("> :first-child").get_attribute("data-ask") and lines == [["식사 확인", "11/19 18:05", "18:00 저녁 모임에서 하나, 두리와 만났어요? 술도 마셨어요?"], ["장소 확인", "11/18 14:20", "14:20부터 두 시간 머문 곳은 어디예요?"]], lines)
    t.check("물음과 일정 제안, 거래 확인을 최근 것부터 함께 놓는다", [one.locator("b").first.inner_text() for one in box.locator("> .trade").all()] == ["식사 확인", "일정 제안", "일정 제안", "거래 확인", "장소 확인"], box.inner_text())
    t.check("고를 답은 단추로, 없으면 글을 적는 칸으로 답한다", cards.nth(0).locator(".act button").all_inner_texts() == ["만나서 술도 마셨어요", "만났고 술은 안 마셨어요", "만나지 않았어요"] and cards.nth(1).locator("input").count() == 1)
    t.shot(page, "asks-390")
    t.plain(page, ".offers")
    context.route(f"{capture.HOME_URL}/act", lambda route: route.fulfill(status=503, body="", headers=capture.JSON_HEAD))
    cards.nth(0).locator("button").first.click()
    capture.settle(page)
    t.check("답을 적지 못하면 알리고 카드가 남는다", page.locator(".toast").count() == 1 and cards.count() == 2 and cards.nth(0).locator("button").first.is_enabled())
    context.unroute(f"{capture.HOME_URL}/act")
    field = cards.nth(1).locator("input")
    field.fill("시험 카페")
    server.home["accounts"][0]["balance"] += 1000
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page)
    t.check("새 값을 받아도 적던 답이 남는다", field.input_value() == "시험 카페")
    cards.nth(0).locator("button").first.click()
    capture.settle(page)
    t.check("고른 답을 보내면 카드가 없어지고 식사가 바뀐다", acts()[-1] == {"action": "answer", "id": "8a1d00000001", "choice": "만나서 술도 마셨어요"} and cards.count() == 1 and server.home["life"]["meals"]["drink"]["count"] == 3, acts())
    field = cards.nth(0).locator("input")
    cards.nth(0).locator("button").click()
    t.check("빈 답은 보내지 않는다", len(acts()) == 1)
    field.fill("시험 카페")
    field.press("Enter")
    capture.settle(page)
    t.check("적은 답을 보내면 카드가 없어진다", acts()[-1] == {"action": "answer", "id": "8a1d00000002", "choice": "시험 카페"} and cards.count() == 0 and box.locator("> .trade").count() == 3, acts())
    t.check("라이프에는 물음이 없다", page.locator(".life .trade").count() == 0)
    server.home |= {"questions": [], "plans": [], "reviews": []}
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page)
    t.check("답할 것이 없으면 그렇다고 쓰고 탭의 수를 뺀다", box.inner_text().strip() == "답할 제안이 없어요" and page.locator(".alerts-page .tabline button").nth(1).inner_text() == "제안", box.inner_html())
    context.close()


def reviews(t: Bench) -> None:
    """확인할 거래의 제안, 거절, 확인 모달, 메모."""
    server, context, page = t.open()
    offers(page)
    line, box = lambda name: page.locator("[data-review]", has_text=name), page.locator(".home-detail")
    names = page.locator("[data-review] strong").all_inner_texts()
    t.check("확인할 거래도 최근 것부터 놓는다", [name[:5] for name in names if name.startswith(("가맹점", "급여"))] == ["가맹점 다", "가맹점 가", "급여 입금"], names)
    t.check("줄마다 짐작한 내용이 있다", "월요일마다 먹는 점심값으로 보여요" in line("가맹점 가").inner_text() and "정기 제안" in line("가맹점 가").inner_text() and "정기 변경" in line("급여 입금처").inner_text(), page.locator(".offers").inner_text())
    line("가맹점 가").click()
    text = box.inner_text()
    t.check("상자는 거래와 이유를 보인다", "거래 3건" in text and "11월 16일 (월) 12:18" in text and "세 주 이어서" in text and "매주 월요일" in text and "→" not in text and "정기 아님" in text, text)
    t.shot(page, "review-390")
    box.get_by_role("button", name="정기 아님").click()
    asked = page.locator(".home-confirm")
    t.check("제안의 답은 확인 모달을 먼저 띄운다", "이 제안을 거절할까요?" in asked.inner_text() and "매주 월요일" in asked.inner_text() and not [path for path, _ in server.home_asked if path == "/act"], asked.inner_text())
    asked.locator(".yes").click()
    capture.settle(page)
    t.check("정기 아님", ("/act", {"action": "review", "id": "p1", "decision": "reject", "category": ""}) in server.home_asked and line("가맹점 가").count() == 0 and box.count() == 0, server.home_asked)
    line("급여 입금처").click()
    text = box.inner_text().replace("\n", " ")
    t.check("고치는 제안은 이전 값과 새 값", "매월 5일 → 매월 1일" in text and "2,950,000원 → 3,100,000원" in text and "바꾸지 않기" in text, text)
    box.get_by_role("button", name="제안대로 반영").click()
    page.locator(".home-confirm .yes").click()
    capture.settle(page)
    t.check("정기 변경을 반영", ("/act", {"action": "review", "id": "p2", "decision": "approve", "category": ""}) in server.home_asked and line("급여 입금처").count() == 0, server.home_asked)
    line("가맹점 다").click()
    asked, before = page.locator(".home-confirm"), len(server.home_asked)
    box.locator(".tabs button", has_text="쇼핑").click()
    text = asked.inner_text().replace("\n", " ")
    t.check("분류를 누르면 확인 모달이 뜬다", "이 분류로 저장할까요?" in text and "가맹점 다" in text and "쇼핑" in text, text)
    t.shot(page, "confirm-390")
    asked.locator(".no").click()
    box.locator(".tabs button", has_text="쇼핑").click()
    page.mouse.click(5, 5)
    capture.settle(page)
    t.check("취소하거나 모달 바깥을 누르면 저장하지 않는다", asked.count() == 0 and box.count() == 1 and not [path for path, _ in server.home_asked[before:] if path == "/act"], server.home_asked[before:])
    t.check("메모가 비면 보내지 못한다", box.locator(".send").is_disabled())
    t.plain(page, ".home-detail")
    box.locator("textarea").fill("청소기 먼지 봉투")
    box.locator(".send").click()
    page.wait_for_function("document.querySelector('.home-detail .answer').textContent.includes('읽고 있어요')", timeout=3000)
    t.check("메모를 보내고 읽는 중을 보인다", ("/act", {"action": "memo", "target": "g-가맹점 다", "text": "청소기 먼지 봉투"}) in server.home_asked and box.locator("textarea").input_value() == "", server.home_asked)
    box.locator("textarea").fill("적던 글")
    page.wait_for_function("document.querySelector('.home-detail .answer').textContent.includes('분류했어요')", timeout=8000)
    t.check("읽은 결과를 보이고 적던 글은 그대로다", "쇼핑으로 분류했어요" in box.inner_text() and box.locator(".tabs .on").inner_text() == "쇼핑" and box.locator("textarea").input_value() == "적던 글", box.inner_text())
    box.locator(".close").click()
    t.check("모두 확인하면 카드도 없다", "거래 확인" not in page.locator(".offers").inner_text())
    sent = [request for request in page.requests if request.url.startswith(capture.HOME_URL)]
    t.check("홈 요청은 추가 헤더 없는 POST", {request.method for request in sent} == {"POST"} and all(request.headers["content-type"].startswith("text/plain") for request in sent),
            {(request.method, request.headers.get("content-type")) for request in sent})
    context.close()

    # 서버가 결정을 처리하고 답만 늦은 경우. 이어 받은 홈 값이 실제 상태를 보인다.
    server, context, page = t.open()
    offers(page)
    answers = iter([504])
    def late(route):
        status = next(answers, None) if route.request.url.endswith("/act") else None
        if status:
            server.home = fixtures.home_act(server.home, route.request.post_data)
            return route.fulfill(status=status, body="", headers=capture.JSON_HEAD)
        return route.fallback()
    context.route(f"{capture.HOME_URL}/**", late)
    before = len(server.home_asked)
    page.locator("[data-review]", has_text="가맹점 가").click()
    page.locator(".home-detail").get_by_role("button", name="제안대로 반영").click()
    page.locator(".home-confirm .yes").click()
    capture.settle(page, 500)
    t.check("답을 못 받은 결정은 홈 값을 다시 받아 실제 상태를 그린다", {path for path, _ in server.home_asked[before:]} == {"/"} and page.locator("[data-review]").count() == 2
            and page.locator(".toast").count() == 1 and page.locator(".home-detail .offer").inner_text() == "", server.home_asked[before:])
    context.close()


def memos(t: Bench) -> None:
    """메모를 읽는 동안 새로 받기, 늦은 답과 다른 상자, 한 상자에서 이어 보낸 메모, 여닫은 상자의 정리."""
    # 시계가 흐르는 화면에서 서버가 두 번 더 읽는 중이라고 답한다. 1분 주기 요청은 정시 3초 뒤라 이 시간 안에 오지 않는다.
    server, context, page = t.open(clock=fixtures.NOW + dt.timedelta(seconds=10))
    offers(page)
    box, left = page.locator(".home-detail"), [2]
    def reading(route):
        if route.request.url.endswith("/act") or not left[0] or not server.home["memos"]:
            return route.fallback()
        left[0] -= 1
        return route.fulfill(status=200, body=json.dumps(server.home), headers=capture.JSON_HEAD)
    context.route(f"{capture.HOME_URL}/**", reading)
    page.locator("[data-review]", has_text="가맹점 다").click()
    box.locator("textarea").fill("청소기 먼지 봉투")
    box.locator(".send").click()
    page.wait_for_function("document.querySelector('.home-detail .answer').textContent.includes('분류했어요')", timeout=15000)
    t.check("읽는 동안 여러 번 새로 받아 결과를 보인다", left == [0], left)
    context.close()

    server, context, page = t.open()
    offers(page)
    box, held = page.locator(".home-detail"), []
    page.locator("[data-review]", has_text="가맹점 가").click()
    context.route(f"{capture.HOME_URL}/act", lambda route: held.append(route) if not held else route.fallback())
    box.locator(".tabs button", has_text="교통").click()
    page.locator(".home-confirm .yes").click()
    page.wait_for_timeout(200)
    box.locator(".close").click()
    page.locator("[data-review]", has_text="가맹점 다").click()
    held[0].fallback()
    capture.settle(page)
    box.locator("textarea").fill("청소기 먼지 봉투")
    box.locator(".send").click()
    page.wait_for_function("document.querySelector('.home-detail .answer')?.textContent.includes('분류했어요')", timeout=8000)
    t.check("앞 상자의 늦은 답이 와도 새 상자가 갱신된다", box.count() == 1 and "쇼핑으로 분류했어요" in box.locator(".answer").inner_text(), box.count())
    box.locator(".close").click()
    context.close()

    server, context, page = t.open()
    offers(page)
    box = page.locator(".home-detail")
    page.locator("[data-review]", has_text="가맹점 가").click()
    for text in ("정기 아니야", "점심값이야"):
        box.locator("textarea").fill(text)
        box.locator(".send").click()
        page.wait_for_function("(text) => { const node = document.querySelector('.home-detail .answer'); return node.textContent.includes(text) && node.textContent.includes('분류했어요'); }", arg=text, timeout=8000)
    sent = [body["target"] for path, body in server.home_asked if path == "/act"]
    t.check("제안을 처리한 뒤 보낸 메모의 결과도 보인다", sent == ["p1", "g-가맹점 가"] and "정기 아니야" not in box.locator(".answer").inner_text(), sent)
    box.locator(".close").click()
    page.locator("button.back").click()
    capture.settle(page)

    devtools = context.new_cdp_session(page)
    def nodes():
        devtools.send("HeapProfiler.collectGarbage")
        return devtools.send("Memory.getDOMCounters")
    def cycle(times):
        # 시험 도구의 `click()`은 누른 요소를 붙잡아 두므로 화면 안에서 누른다.
        page.evaluate("""async (times) => { for (; times; times -= 1) { document.querySelector("[data-entry]").click(); await new Promise((next) => setTimeout(next, 30)); document.querySelector(".home-detail .close").click(); } }""", times)
        return nodes()
    before, after = cycle(5), cycle(30)
    t.check("상자를 여닫아도 노드가 쌓이지 않는다", after["nodes"] - before["nodes"] < 500, (before, after))
    context.close()


def stale(t: Bench) -> None:
    """서버가 결정할 제안이 없거나(404) 고칠 줄이 바뀌었다고(409) 답하면 그 사실을 알리고 홈 값을 다시 받는다."""
    for status in (404, 409):
        server, context, page = t.open()
        offers(page)
        context.route(f"{capture.HOME_URL}/act", lambda route: route.fulfill(status=status, body="{}", headers=capture.JSON_HEAD))
        before = len(server.home_asked)
        page.locator("[data-review]", has_text="가맹점 가").click()
        page.locator(".home-detail").get_by_role("button", name="제안대로 반영").click()
        page.locator(".home-confirm .yes").click()
        capture.settle(page, 300)
        t.check(f"/act {status}은 바뀐 사실을 알리고 다시 받는다", "그사이 내용이 바뀌어" in page.locator(".toast").inner_text() and len(server.home_asked) > before
                and page.locator(".home-detail").get_by_role("button", name="제안대로 반영").is_enabled(), server.home_asked[before:])
        context.close()


def busy(t: Bench) -> None:
    """실제 자료 규모(`fixtures.home_busy()`)에서 확인할 거래는 앞의 열 건만 보이고, 묶음마다 분류를 한 번에 정한다."""
    server, context, page = t.open(setup=lambda server: setattr(server, "home", fixtures.home_busy()))
    lines = page.locator("[data-review]")
    size = len(server.home["events"]), len(server.home["reviews"]), len([e for e in server.home["entries"] if e["category"] == "확인 필요"])
    t.check("자료 규모", size == (41, 29, 80), size)
    t.check("홈 길이는 화면 다섯 개 안", page.evaluate("scroller.scrollHeight") < 800 * 5, page.evaluate("scroller.scrollHeight"))
    t.shot(page, "busy-390", True)
    offers(page)
    t.shot(page, "busy-offers-390", True)
    t.check("카드는 모두 보이고 확인할 거래는 열 건만 먼저 보인다", page.locator("[data-plan]").count() == 5 and lines.count() == 10 and "29건" in page.locator(".offers > .trade").last.inner_text(), lines.count())
    for _ in range(2):
        page.locator(".offers .more").click()
    t.check("더 보기", lines.count() == 29 and page.locator(".offers .more").count() == 0, lines.count())
    t.check("읽기 전과 모르는 거래를 가른다", "무슨 돈인지 알려 주세요" in lines.nth(14).inner_text() and "살펴보고 있어요" in lines.nth(28).inner_text(), lines.nth(28).inner_text())
    t.check("분류하지 못한 수입도 함께 보인다", "+" in page.locator("[data-review]", has_text="미분류 상대 5").inner_text())
    page.locator("[data-review]", has_text="정기 상대 3").click()
    text = page.locator(".home-detail .offer").inner_text()
    t.check("결제 수단만 바뀌는 제안", "카드 둘 → 카드 하나" in text and text.count("→") == 1, text)
    page.locator(".home-detail .close").click()
    held = len([e for e in server.home["entries"] if e["name"] == "미분류 상대 1"])
    lines.nth(14).click()
    t.check("상자가 거래를 다섯 건씩 보인다", f"거래 {held}건" in page.locator(".home-detail").inner_text() and page.locator(".home-detail .list .asset-item").count() == 5, held)
    page.locator(".home-detail .list .more").click()
    t.check("상자의 더 보기", page.locator(".home-detail .list .asset-item").count() == held)
    page.locator(".home-detail .tabs button", has_text="식비").click()
    page.locator(".home-confirm .yes").click()
    capture.settle(page)
    t.check("묶음의 거래를 한 번에 분류한다", ("/act", {"action": "category", "group": "g-미분류 상대 1", "category": "식비"}) in server.home_asked and lines.count() == 28
            and {e["category"] for e in server.home["entries"] if e["name"] == "미분류 상대 1"} == {"식비"}, lines.count())
    context.close()


def unread(t: Bench) -> None:
    """읽지 못한 알림은 눌러도 거래 상자를 열지 않는다."""
    name = "읽지 못한 알림"
    server, context, page = t.open(setup=lambda server: server.home["entries"].extend(
        {"id": f"u{i}", "date": fixtures.TODAY, "time": f"20:0{i}", "kind": "spend", "source": source, "name": name, "category": "확인 필요", "item": "", "amount": amount, "group": ""} for i, source, amount in ((1, "", 0), (2, "c1", 4300))))
    ledger(page)
    row = page.locator(".home-entries .asset-item", has_text=name)
    t.check("읽지 못한 알림은 금액을 모른다고 쓰고, 금액을 읽었으면 금액을 쓴다", row.count() == 2 and "−4,300원" in row.nth(0).inner_text() and "금액 모름" in row.nth(1).inner_text(), row.all_inner_texts())
    row.nth(1).click()
    t.check("읽지 못한 알림은 누를 수 없다", page.locator(".home .asset-item[role=button]", has_text=name).count() == 0 and page.locator(".home-detail").count() == 0)
    context.close()


def switched(t: Bench) -> None:
    """홈과 자산의 화면 조각을 불러오는 사이 다른 리포트로 넘기면, 떠난 화면은 새 화면에 손길을 걸지 않는다."""
    server, context, page = t.open()
    context.add_init_script(runtime.COUNT)
    held = []
    page.reload(wait_until="networkidle")
    capture.settle(page)
    page.evaluate(runtime.SWAP, runtime.OTHER)
    # 창(`window`)에는 시험 도구가 거는 손길이 있어 문서의 손길만 견준다.
    want = page.evaluate("__counts().document")
    context.route(re.compile(r"/assets/(home|wealth)-view-.*\.js"), lambda route: held.append(route))
    page.goto(capture.APP, wait_until="commit")
    page.wait_for_selector("nav.jump button")
    page.wait_for_timeout(500)
    page.evaluate(runtime.SWAP, runtime.OTHER)
    for route in held:
        route.fallback()
    capture.settle(page, 800)
    got = page.evaluate("__counts().document")
    t.check("떠난 화면의 손길이 남지 않는다", held and got == want, (len(held), want, got))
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
    page.locator("nav.jump button", has_text="시장").first.click()
    page.wait_for_timeout(300)
    heard = advance(180)
    t.check("다른 페이지에서는 받지 않는다", heard == [], heard)
    context.close()


# 라이프 페이지 그림의 글씨와 막대. 막대는 [x, 높이, 색, 불투명도]다.
FIGURE = """(name) => { const svg = document.querySelector(`.life .${name} svg`); return { words: [...svg.querySelectorAll("text")].map((n) => n.textContent),
  bars: [...svg.querySelectorAll("rect")].map((n) => [+n.getAttribute("x"), Math.round(n.getAttribute("height")), n.getAttribute("fill"), n.getAttribute("opacity")]) }; }"""


GOAL = """(id) => { const card = document.querySelector(`.goal[data-goal="${id}"]`), svg = card.querySelector(".goal-face > svg"), bar = card.querySelector(".goal-bar"), text = (name) => [...card.querySelectorAll(name)].map((n) => n.textContent);
  return { kind: text(".goal-kind"), side: card.querySelector(".goal-name span").textContent, value: text(".goal-value")[0], foot: text(".goal-foot"),
    cells: [card.querySelectorAll(".goal-cells i").length, card.querySelectorAll(".goal-cells .on").length], days: [card.querySelectorAll(".goal-days i").length, card.querySelectorAll(".goal-days .on").length, card.querySelectorAll(".goal-days .off").length, card.querySelectorAll(".goal-days .today").length],
    words: svg && [...svg.querySelectorAll("text")].map((n) => n.textContent), dots: svg && svg.querySelectorAll("circle").length, aim: svg && svg.querySelectorAll("line").length,
    bar: bar && [bar.querySelector("i").style.width, bar.querySelector("u")?.style.left] }; }"""


def goals(t: Bench) -> None:
    """목표 페이지와 홈의 목표 절."""
    server, context, page = t.open()
    card = lambda id: page.locator(f'.goal[data-goal="{id}"]')
    look = lambda id: page.evaluate(GOAL, id)
    lines = lambda id, name=".goal-task": [" ".join(text.split()) for text in card(id).locator(name).all_inner_texts()]
    shown = lambda: page.evaluate("document.querySelector('.goal-pages .slide:not([inert]) > section').dataset.goal ?? '전체'")
    tabs = lambda: page.locator(".goals .name-tabs button").all_inner_texts()
    board = page.locator(".goal-board")
    def side(name):
        """이름 탭을 눌러 그 쪽을 본다."""
        page.locator(".goals .name-tabs button", has_text=name).click()
        capture.settle(page)
    acts = lambda: [body for path, body in server.home_asked if path == "/act"]
    heads = [head.split("\n")[0] for head in page.locator(".page.home h2").all_inner_texts()]
    rows_ = page.evaluate("[...document.querySelectorAll('.home-goals button')].map((n) => [...n.children].map((c) => c.textContent))")
    t.check("홈의 목표 절은 일정과 라이프 사이에 있다", heads[:2] == ["목표", "라이프"] and page.locator(".home-day").bounding_box()["y"] < page.locator(".home-goals").bounding_box()["y"] < page.locator(".home-life").bounding_box()["y"], heads)
    t.check("홈에는 진행 중인 목표를 세 개까지 한 줄씩 쓴다", rows_ == [["섬 여행", "D-55", "", "1/5"], ["낱말 외우기", "이번 주", "", "1/5"], ["강변 달리기 대회", "목표 1시간 45분", "", "1:52"]], rows_)
    figures = page.evaluate("[...document.querySelectorAll('.home-goals .figure')].map((n) => [n.querySelectorAll('i').length, n.querySelectorAll('i.on').length, n.querySelectorAll('svg path').length, n.querySelectorAll('svg line').length])")
    t.check("홈의 줄마다 작은 그림이 있다", figures == [[5, 1, 0, 0], [5, 1, 0, 0], [0, 0, 1, 1]], figures)
    page.locator(".home-goals").scroll_into_view_if_needed()
    t.shot(page, "goals-home-390")
    page.locator(".home-goals button").nth(2).click()
    capture.settle(page)
    box = card(3).bounding_box()
    t.check("홈의 줄을 누르면 목표 페이지에서 그 목표의 쪽을 연다", page.locator("nav.jump button.on").inner_text().strip() == "목표" and shown() == "3" and 0 <= box["y"] < 200 and abs(box["x"] - 20) < 2, (shown(), box))
    t.check("목표 페이지에는 지수 단추가 없다", not page.locator(".index-pick").is_visible())
    t.shot(page, "goals-record-390")
    capture.turn(page, "홈")
    capture.turn(page, "목표")
    t.check("다른 탭에 다녀와도 보던 목표다", shown() == "3", shown())
    page.evaluate("scroller.scrollTo(0, 0)")
    side("전체")
    t.check("쪽은 전체와 진행 중인 목표, 모음마다 하나다", tabs() == ["전체", "섬 여행", "낱말 외우기", "강변 달리기 대회", "책 읽기", "레시피", "읽고 싶은 책"] and shown() == "전체", tabs())
    soon = [" ".join(text.split()) for text in board.locator(".goal-task").all_inner_texts()]
    t.check("이번 주에 할 일은 모든 목표에서 모아 날짜순으로 쓴다", soon == ["배편 확인 11/16 (월) 지남 · 섬 여행 식당", "낱말 스무 개 매일 21:00 · 낱말 외우기", "숙소 예약 확인 11/22 (일) 15:00 · 섬 여행 일정", "받아쓰기 시험 매주 일요일 · 낱말 외우기"], soon)
    listed = [" ".join(text.split()) for text in board.locator(".goal-row").all_inner_texts()]
    t.check("진행 중인 목표는 값과 다음 할 일을 한 줄씩 쓴다", listed[0] == "섬 여행 1 / 5개 다음: 숙소 예약 확인, 11/22 (일)" and len(listed) == 4 and board.locator(".goal-row .goal-bar").count() == 4, listed)
    t.shot(page, "goals-390", True)
    board.locator(".goal-row").nth(1).click()
    capture.settle(page)
    t.check("목표의 줄을 누르면 그 쪽으로 넘긴다", shown() == "2", shown())
    seen = look(1)
    t.check("끝내기는 할 일 수만큼 나눈 칸과 남은 날, 다음 할 일을 쓴다", (seen["kind"], seen["side"], seen["value"], seen["cells"], seen["foot"]) == (["끝내기"], "D-55", "1 / 5개", [5, 1], ["다음: 숙소 예약 확인, 11/22 (일)"]), seen)
    seen, one = look(2), server.home["goals"][1]["measures"][0]
    t.check("꾸준히는 날짜 블록과 이번 주 횟수를 쓴다", (seen["kind"], seen["side"], seen["value"], seen["days"]) == (["꾸준히"], "지난주 4일", "이번 주 1 / 5일", [140, len(one["days"]), 5, 1]) and "연속" not in page.locator(".page.goals").inner_text(), seen)
    seen = look(3)
    t.check("기록은 꺾은선과 목표선, 처음과의 차이를 쓴다", (seen["kind"], seen["side"], seen["value"], seen["dots"], seen["aim"], seen["foot"]) == ([], "처음보다 20분 단축", "1시간 52분", 5, 1, ["3/7 (일)까지 108일 남았어요"]) and set(seen["words"]) == {"2시간 12분", "목표 1시간 45분", "8/9", "11/15"}, seen)
    seen = look(4)
    t.check("쌓기는 누적 막대와 계획선을 쓴다", (seen["kind"], seen["side"], seen["value"], seen["foot"]) == (["쌓기"], "계획보다 2.8권 적음", "6.5 / 24권", ["흰 선은 오늘까지 계획한 9.3권이에요", "6/30 (수)까지 223일 남았어요"]) and [round(float(share.rstrip("%")), 1) for share in seen["bar"]] == [27.1, 38.8], seen)
    colors = page.evaluate("['.goal-cells .on', '.goal-days .on', '.goal-bar i'].map((name) => getComputedStyle(document.querySelector('.page.goals ' + name)).backgroundColor)")
    t.check("그림의 색", set(colors) == {"rgb(154, 134, 245)"}, colors)

    # 할 일의 체크.
    side("섬 여행")
    t.check("목표의 쪽은 할 일을 쓰고 끝낸 일은 접는다", lines(1) == ["배편 확인 11/16 (월) 지남 식당", "숙소 예약 확인 11/22 (일) 15:00 일정", "여권 확인 12/6 (일)", "짐 목록 쓰기 1/5 (화)"] and card(1).locator(".write").count() == 0 and card(1).locator(".fold").inner_text() == "끝낸 일 1", lines(1))
    card(1).locator(".fold").click()
    t.check("끝낸 일은 그 자리에서 펼친다", lines(1)[-1] == "동선 정하기 11/10 (화)" and card(1).locator(".goal-task.on").count() == 1, lines(1))
    docs = [text.split("\n") for text in card(1).locator(".goal-docs button").all_inner_texts()]
    t.check("문서 칸은 이름과 상태를 쓴다", docs == [["일정", "1/10~11"], ["식당", "예약 1곳 남음"], ["교통과 숙소", "숙소 미정"], ["식비", "5.2만 원"], ["준비물", "절반 챙김"], ["더하기"]], docs)
    t.shot(page, "goals-finish-390")
    card(1).locator(".goal-task", has_text="숙소 예약 확인").locator(".tick").click()
    capture.settle(page)
    seen = look(1)
    t.check("할 일을 누르면 번호로 체크하고 칸과 다음 할 일이 바뀐다", acts()[-1] == {"action": "schedule", "do": "check", "id": 102, "done": True} and seen["cells"] == [5, 2] and "여권 확인" in seen["foot"][0], (acts()[-1], seen))
    t.check("홈의 줄도 같이 바뀐다", page.locator(".home-goals b").first.text_content() == "2/5")
    card(1).locator(".goal-task", has_text="숙소 예약 확인").locator(".tick").click()
    capture.settle(page)
    t.check("다시 누르면 체크를 지운다", acts()[-1] == {"action": "schedule", "do": "check", "id": 102, "done": False} and look(1)["cells"] == [5, 1], acts()[-1])
    server.home_status = 503
    card(1).locator("[data-task]", has_text="여권 확인").click()
    capture.settle(page)
    t.check("체크를 적지 못했으면 누르기 전으로 돌린다", page.locator(".toast").count() == 1 and card(1).locator(".goal-task.on").count() == 1 and card(1).locator(".busy").count() == 0)
    server.home_status = None
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page)
    side("낱말 외우기")
    t.check("되풀이하는 할 일은 규칙을 쓰고, 오늘 할 일만 체크한다", lines(2) == ["낱말 스무 개 매일 21:00", "받아쓰기 시험 매주 일요일"] and card(2).locator("[data-task]").count() == 1, lines(2))
    t.shot(page, "goals-steady-390")
    card(2).locator("[data-task]").click()
    capture.settle(page)
    t.check("되풀이하는 할 일을 체크하면 이번 주 횟수가 는다", look(2)["value"] == "이번 주 2 / 5일" and "date" not in acts()[-1], look(2))
    lines = lambda id: [" ".join(text.split()) for text in card(id).locator(".goal-log .asset-item").all_inner_texts()]
    t.check("지난 기록은 접어 둔다", lines(2) == [] and card(2).locator(".fold").first.inner_text() == "지난 기록 19", card(2).locator(".fold").all_inner_texts())
    card(2).locator(".fold").first.click()
    t.check("지난 기록을 펼치면 주마다 한 날수를 쓴다", lines(2)[:2] == ["11/9 ~ 11/15 4일", "11/2 ~ 11/8 3일"] and len(lines(2)) == 5 and card(2).locator("[data-more]").inner_text() == "14개 더 보기", lines(2))
    card(2).locator("[data-more]").click()
    t.check("더 보기를 누르면 열 줄을 더 보인다", len(lines(2)) == 15)

    # 지표가 여럿인 목표와 기록 적기.
    side("강변 달리기 대회")
    t.check("지표가 여럿이면 탭으로 고른다", card(3).locator(".kinds button").all_inner_texts() == ["기록", "연습"] and lines(3)[0] == "11/15 (일) 1시간 52분", lines(3))
    card(3).locator(".kinds button").nth(1).click()
    seen = look(3)
    t.check("고른 지표의 값과 그림을 보인다", seen["value"].startswith("이번 주") and seen["days"][0] == 140 and card(3).locator(".write").count() == 0, seen)
    card(3).locator(".kinds button").first.click()
    card(3).locator(".write").click()
    sheet = page.locator(".goal-sheet")
    boxes = sheet.locator("[inputmode]")
    t.check("시간은 시간, 분, 초로 나눠 적고, 비어 있으면 저장하지 못한다", sheet.locator("label:not(.chip) span").all_inner_texts() == ["시간", "분", "초"] and sheet.locator(".send").is_disabled() and sheet.locator(".chip b").inner_text() == "11/19 (목)", sheet.inner_text())
    boxes.nth(0).fill("1")
    boxes.nth(1).fill("x")
    t.check("수가 아니면 저장하지 못한다", sheet.locator(".send").is_disabled())
    boxes.nth(1).fill("49")
    boxes.nth(2).fill("30")
    t.shot(page, "goals-value-390")
    sheet.locator(".close").click()
    t.check("저장하지 않고 닫을 때 묻는다", page.locator(".home-confirm h3").inner_text() == "저장하지 않고 닫을까요?")
    page.locator(".home-confirm .no").click()
    sheet.locator(".send").click()
    capture.settle(page)
    seen = look(3)
    t.check("적은 값을 보내고 그림과 차이를 다시 그린다", acts()[-1] == {"action": "goal", "do": "value", "measure": 3, "date": fixtures.TODAY, "value": 6570} and sheet.count() == 0 and (seen["value"], seen["side"], seen["dots"]) == ("1시간 49분 30초", "처음보다 22분 30초 단축", 6), (acts()[-1], seen))
    card(3).locator('[data-day="2026-11-15"]').click()
    t.check("적은 값을 누르면 그 값을 고친다", boxes.evaluate_all("(list) => list.map((n) => n.value)") == ["1", "52", ""], boxes.evaluate_all("(list) => list.map((n) => n.value)"))
    sheet.locator("[type=date]").fill("2026-11-14")
    sheet.locator(".send").click()
    capture.settle(page)
    t.check("날짜를 고치면 새 날짜에 적고 앞 날짜의 값을 지운다", acts()[-2:] == [{"action": "goal", "do": "value", "measure": 3, "date": "2026-11-14", "value": 6720}, {"action": "goal", "do": "value-remove", "measure": 3, "date": "2026-11-15"}] and lines(3)[1] == "11/14 (토) 1시간 52분", (acts()[-2:], lines(3)))
    card(3).locator('[data-day="2026-11-14"]').click()
    sheet.locator(".remove").click()
    page.locator(".home-confirm .yes").click()
    capture.settle(page)
    t.check("값을 지울 때는 한 번 확인한다", acts()[-1] == {"action": "goal", "do": "value-remove", "measure": 3, "date": "2026-11-14"} and len(lines(3)) == 5 and sheet.count() == 0, acts()[-1])
    side("책 읽기")
    card(4).locator(".write").click()
    sheet.locator("[type=date]").fill("2026-11-12")
    t.check("이미 적은 날짜를 고르면 그날의 값을 보인다", boxes.input_value() == "1" and sheet.locator("label:not(.chip) span").inner_text() == "권", boxes.input_value())
    boxes.fill("2.5")
    server.home_status = 503
    sheet.locator(".send").click()
    capture.settle(page)
    t.check("적지 못했으면 상자를 열어 둔다", "저장하지 못했어요" in sheet.inner_text() and boxes.input_value() == "2.5" and look(4)["value"] == "6.5 / 24권", sheet.inner_text())
    server.home_status = None
    sheet.locator(".send").click()
    capture.settle(page)
    t.check("쌓기의 값은 그날 한 양 전체다", acts()[-1] == {"action": "goal", "do": "value", "measure": 5, "date": "2026-11-12", "value": 2.5} and look(4)["value"] == "8 / 24권", (acts()[-1], look(4)))
    t.shot(page, "goals-pile-390")

    # 마침, 그만둠, 되돌리기, 지우기.
    ends = lambda id: [card(id).locator(".ends button").count(), card(id).locator(".ends .turn").get_attribute("aria-expanded")]
    turn = card(4).locator(".ends .turn")
    turn.click(trial=True)     # 누를 때 화면을 옮기므로 먼저 옮긴 뒤 자리를 잰다
    was = turn.bounding_box()
    t.check("마침, 그만둠, 지우기는 감춰 둔다", ends(4) == [1, "false"] and was["width"] >= 44 and was["height"] >= 42, (ends(4), was))
    turn.click()
    t.check("점 단추를 누르면 줄이 나오고 단추의 자리는 그대로다", ends(4) == [4, "true"] and turn.bounding_box() == was, (ends(4), turn.bounding_box()))
    t.shot(page, "goals-ends-390")
    turn.click()
    t.check("같은 단추를 다시 누르면 접는다", ends(4) == [1, "false"])
    turn.click()
    side("섬 여행")
    side("책 읽기")
    t.check("다른 쪽에 다녀오면 접혀 있다", ends(4) == [1, "false"])
    turn.click()
    capture.turn(page, "홈")
    capture.turn(page, "목표")
    t.check("다른 탭에 다녀와도 접혀 있다", ends(4) == [1, "false"] and shown() == "4")
    turn.click()
    context.route(f"{capture.HOME_URL}/act", lambda route: route.fulfill(status=503, body="", headers=capture.JSON_HEAD))
    card(4).locator('[data-state="quit"]').click()
    capture.settle(page)
    t.check("마치지 못했으면 그대로 둔다", card(4).locator('[data-state="quit"]').is_enabled() and len(tabs()) == 7 and page.locator(".toast").count() == 1)
    context.unroute(f"{capture.HOME_URL}/act")
    card(4).locator('[data-state="quit"]').click()
    capture.settle(page)
    t.check("그만둔 목표는 전체 쪽의 끝난 목표에서 펼쳐 보인다", acts()[-1] == {"action": "goal", "do": "edit", "id": 4, "state": "quit"} and look(4)["side"] == "11/19 (목) 그만둠" and shown() == "전체" and len(tabs()) == 6 and board.locator(".fold").first.inner_text() == "끝난 목표 3", (acts()[-1], look(4), shown()))
    t.shot(page, "goals-past-390", True)
    closed = lambda id: page.locator(f'[data-past="{id}"]')
    closed(6).click()
    t.check("끝난 목표는 하나만 펼치고, 할 일은 고치지 못한다", page.locator(".goal.past").count() == 1 and card(6).locator(".goal-task").all_inner_texts() == ["수영모 사기\n8/30 (일) 안 함"] and card(6).locator("[data-task], .write, .new").count() == 0 and look(6)["value"] == "마지막 주 0 / 3일", card(6).inner_text())
    closed(4).click()
    t.check("끝난 목표에서도 감춰 둔다", ends(4) == [1, "false"])
    turn.click()
    card(4).locator('[data-state="open"]').click()
    capture.settle(page)
    t.check("끝난 목표를 다시 하면 그 목표의 쪽을 연다", acts()[-1] == {"action": "goal", "do": "edit", "id": 4, "state": "open"} and shown() == "4" and look(4)["side"].startswith("계획보다"), (acts()[-1], shown()))
    side("섬 여행")
    card(1).locator(".ends .turn").click()
    card(1).locator('[data-state="done"]').click()
    capture.settle(page)
    t.check("마친 목표", acts()[-1] == {"action": "goal", "do": "edit", "id": 1, "state": "done"} and look(1)["side"] == "11/19 (목) 마침" and card(1).locator(".goal-docs button").count() == 5, acts()[-1])
    count = len(acts())
    side("책 읽기")
    turn.click()
    card(4).locator(".ends .remove").click()
    t.check("목표를 지우기 전에 묻는다", "문서도 함께 지우고 되돌릴 수 없어요" in page.locator(".home-confirm").inner_text() and "그만둠" in page.locator(".home-confirm").inner_text(), page.locator(".home-confirm").inner_text())
    t.shot(page, "goals-remove-390")
    page.locator(".home-confirm .no").click()
    t.check("취소하면 지우지 않는다", len(acts()) == count and card(4).count() == 1)
    card(4).locator(".ends .remove").click()
    page.locator(".home-confirm .yes").click()
    capture.settle(page)
    t.check("확인하면 지우고 전체 쪽으로 돌아간다", acts()[-1] == {"action": "goal", "do": "remove", "id": 4} and card(4).count() == 0 and shown() == "전체", (acts()[-1], shown()))
    page.reload(wait_until="networkidle")
    capture.settle(page)
    t.check("새로 고쳐도 목표 페이지다", page.locator("nav.jump button.on").inner_text().strip() == "목표" and len(tabs()) == 5)
    memory = stored(page)
    t.check("기기에 목표가 남지 않는다", not any(word in memory for word in ("섬 여행", "낱말", "강변", "숙소 예약", "국숫집")), memory[:200])
    server.home_status = 503
    page.reload(wait_until="networkidle")
    capture.settle(page)
    t.check("목표가 있던 기기는 503이어도 목표 단추가 있다", names(page) == PAGES and page.locator(".goals [data-retry]").count() == 1, names(page))
    context.close()

    # 진행 중인 목표가 하나이고 모음이 없으면 그 목표의 쪽부터 연다.
    server, context, page = t.open(setup=lambda server: server.home.update(goals=fixtures.goals()[:1], shelves=[]))
    capture.turn(page, "목표")
    t.check("진행 중인 목표가 하나면 그 쪽부터 연다", shown() == "1" and tabs() == ["전체", "섬 여행"], shown())
    context.close()

    # `goals`가 없는 홈 값, 빈 배열, 끝난 목표만 있는 홈 값.
    server, context, page = t.open(setup=lambda server: server.home.pop("goals"))
    t.check("goals가 없으면 목표 단추와 홈의 절이 없다", names(page) == WITHOUT_GOALS and page.locator(".home-goals, .page.goals").count() == 0 and not any("goals-view" in request.url for request in page.requests)
            and page.locator(".page.home h2").first.inner_text() == "라이프", names(page))
    t.shot(page, "goals-absent-390")
    server.home["goals"] = fixtures.goals()
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page)
    t.check("보던 화면에서 goals를 받으면 단추를 더하고 홈에 머문다", names(page) == PAGES and page.locator("nav.jump button.on").inner_text().strip() == "홈" and page.locator(".home-goals button").count() == 3, names(page))
    context.close()
    for name, given in (("빈 배열", []), ("끝난 목표만", fixtures.goals()[4:])):
        server, context, page = t.open(setup=lambda server: server.home.update(goals=given, shelves=[]))
        t.check(f"{name}이면 목표 단추만 있다", names(page) == PAGES and page.locator(".home-goals").count() == 0 and page.locator(".page.home h2").first.inner_text() == "라이프", names(page))
        capture.turn(page, "목표")
        text = page.locator(".goal-board > .empty").inner_text()
        t.check(f"{name}이면 대화에서 만들 수 있다고 쓴다", "대화에서" in text and page.locator(".goal-board .fold").count() == bool(given) and not page.locator(".goals .name-tabs").is_visible(), text)
        t.shot(page, f"goals-{'past-only' if given else 'empty'}-390")
        context.close()


def docs_made(t: Bench) -> None:
    """에이전트가 만든 컴포넌트와 날짜 없는 지도. 컴포넌트는 앱과 격리되고, 사용자가 누른 뒤에만 값을 적거나 말을 건네거나 주소를 연다."""
    server, context, page = t.open(setup=lambda server: (server.home["goals"][0]["pages"].append(fixtures.homes_doc()), server.chat.script.append("plain")), has_touch=True)
    acts = lambda: [body for path, body in server.home_asked if path == "/act" and body.get("do") not in ("ways", "thumbs")]
    capture.turn(page, "목표")
    page.locator(".goals .name-tabs button", has_text="섬 여행").click()
    capture.settle(page)
    page.evaluate("window.open = (url) => { (window.__opened ??= []).push(url); }; window.Telegram.WebApp.openLink = window.open; 0")
    page.locator('.goal[data-goal="1"] .goal-docs button', has_text="집").click()
    capture.settle(page)
    made, frame = page.locator(".frame iframe"), page.frame_locator(".frame iframe")
    rows = lambda: [" ".join(text.split()) for text in frame.locator(".row").all_inner_texts()]
    stops = [" ".join(text.split()) for text in page.locator(".map-part .stop .face").all_inner_texts()]
    t.check("날짜 없는 지도는 장소를 번호와 짧은 말로 쓴다", stops == ["걸어서 7분 시험 선착장 배를 타고 들어가요", "바다 국숫집 고기국수 두 그릇"] and page.locator(".map-part .stop > i").all_inner_texts() == ["1", "2"] and page.locator(".map-part .map-frame").count() == 1, stops)
    page.locator(".map-part .stop .face").nth(1).click()
    t.check("지도의 장소를 누르면 까닭을 펼친다", "숙소에서 가까워요" in page.locator(".map-part .inner").inner_text())
    t.check("컴포넌트는 적은 값을 그린다", rows() == ["강가 방 90만 원", "언덕 방 70만 원"] and frame.locator("#told").inner_text() == "한 달 100만 원까지", rows())
    seen = frame.locator("body").evaluate("(body) => ({ ...body.dataset })")
    t.check("컴포넌트는 앱과 바깥에 닿지 못한다", made.get_attribute("sandbox") == "allow-scripts" and seen == {"seen": "막힘", "net": "막힘"} and not any("other.example" in one for one in server.escaped), (seen, server.escaped))
    page.wait_for_timeout(800)
    t.check("누르지 않으면 적지도, 말을 건네지도, 주소를 열지도 않는다", acts() == [] and page.locator(".ask-sheet").count() == 0 and page.evaluate("window.__opened ?? null") is None, acts())
    high = made.bounding_box()["height"]
    t.check("높이는 내용에 맞춘다", abs(high - frame.locator("body").evaluate("(body) => body.getBoundingClientRect().height")) <= 1.5, high)
    t.shot(page, "doc-made-390", True)
    frame.locator("#most").focus()
    page.keyboard.press("ArrowLeft")
    page.keyboard.press("ArrowLeft")
    page.keyboard.press("ArrowLeft")
    t.check("고른 값으로 바로 다시 그리고 높이를 줄인다", soon(page, lambda: rows() == ["언덕 방 70만 원"] and made.bounding_box()["height"] < high), (rows(), made.bounding_box()))
    t.check("고른 값은 마지막 것만 이름과 함께 적는다", soon(page, lambda: acts() == [{"action": "page", "do": "keep", "page": 16, "part": 1, "name": "월세 견주기", "kept": {"most": 70}}]), acts())
    page.wait_for_timeout(600)
    t.check("적은 뒤에 컴포넌트를 다시 만들지 않는다", frame.locator("#most").evaluate("(node) => node === document.activeElement") and len(acts()) == 1, acts())
    frame.locator(".row").first.click()
    frame.locator("#bad").click()
    page.wait_for_timeout(300)
    t.check("적은 값에 있는 주소만 연다", page.evaluate("window.__opened") == ["https://example.com/hill"], page.evaluate("window.__opened"))
    frame.locator("#more").click()
    sheet = page.locator(".ask-sheet")
    sheet.wait_for()
    t.check("건넨 말은 보내기 전에 보이고 고칠 수 있다", sheet.locator("textarea").input_value() == "강가 방과 비슷한 곳을 더 찾아 줘" and sheet.locator(".send").is_enabled())
    t.shot(page, "doc-made-say")
    t.plain(page, ".ask-sheet")
    sheet.locator(".send").click()
    capture.settle(page)
    said = [body["text"] for path, body in server.home_asked if path == "/chat" and body["kind"] == "say"]
    t.check("보내면 대화가 어느 문서의 말인지 알고 받는다", said == ["섬 여행 집 문서에서: 강가 방과 비슷한 곳을 더 찾아 줘"], said)
    context.close()
    # 앱의 틀 안에 바깥 페이지를 넣지 못하지만, 컴포넌트는 그린다.
    server, context, page = t.open(setup=lambda server: server.home["goals"][0]["pages"].append({**fixtures.homes_doc(), "parts": [{**fixtures.homes_doc()["parts"][1], "kept": {"most": 80}}]}))
    capture.turn(page, "목표")
    page.locator(".goals .name-tabs button", has_text="섬 여행").click()
    capture.settle(page)
    page.locator('.goal[data-goal="1"] .goal-docs button', has_text="집").click()
    capture.settle(page)
    t.check("다시 열면 고른 값으로 그린다", page.frame_locator(".frame iframe").locator("#told").inner_text() == "한 달 80만 원까지")
    hold(page, page.locator(".part h2", has_text="월세 견주기"))
    page.get_by_role("menuitem", name="이 부분으로 대화하기").click()
    page.wait_for_selector(".chat-page[data-mode]")
    t.check("컴포넌트의 제목을 길게 누르면 그 컴포넌트로 대화한다", page.locator(".chip span").inner_text() == "집 › 월세 견주기", page.locator(".chip").inner_text())
    context.close()


def docs_files(t: Bench) -> None:
    """문서의 줄에서 여는 파일 화면."""
    server, context, page = t.open()
    asked = lambda: [(body["do"], body["n"]) for path, body in server.home_asked if path == "/act" and body.get("action") == "file"]
    page.evaluate("() => { navigator.canShare = () => true; navigator.share = async ({ files: [file] }) => { window.__shared = [file.name, file.type, await file.text()]; }; }")
    capture.turn(page, "목표")
    page.locator(".goals .name-tabs button", has_text="섬 여행").click()
    capture.settle(page)
    page.locator('.goal[data-goal="1"] .goal-docs button', has_text="교통과 숙소").click()
    capture.settle(page)
    page.locator(".row[data-file]").click()
    t.check("줄을 누르면 앱 안에서 모든 쪽을 차례로 보인다", soon(page, lambda: page.locator(".file-page .sheet img").count() == 2) and asked()[:2] == [("page", 1), ("page", 2)], asked())
    t.check("제목은 그 줄의 이름이고 주소에는 번호만 있다", page.locator("#issue-bar").inner_text() == "섬 안에서 움직이기 배표" and page.url.endswith(f"file={fixtures.FILE}"), page.url)
    t.check("쪽은 화면 폭을 채운다", page.evaluate("document.querySelector('.file-page .sheet img').getBoundingClientRect().width") == 390)
    t.shot(page, "doc-file-390")
    page.locator(".file-page .sheet img").first.click()
    t.check("쪽을 누르면 크게 본다", page.locator(".viewer img").count() == 1)
    page.locator(".viewer").click()
    page.locator(".file-share").click()
    t.check("원본은 조각을 이어 이름과 함께 공유 창에 건넨다", soon(page, lambda: page.evaluate("window.__shared")) and page.evaluate("window.__shared") == ["섬 안에서 움직이기 배표.pdf", "application/pdf", "%PDF-1.4 made up"], page.evaluate("window.__shared"))
    page.locator("button.back").click()
    capture.settle(page)
    t.check("돌아오면 보던 문서다", "doc=13" in page.url and page.locator(".row[data-file]").is_visible(), page.url)
    server.files_down = True
    page.locator(".row[data-file]").click()
    t.check("받지 못하면 다시 시도할 수 있다", soon(page, lambda: page.locator(".sheet.lost").count() == 1) and "1쪽을 불러오지 못했어요." in page.locator(".sheet.lost").inner_text())
    server.files_down = False
    page.locator("[data-again]").click()
    t.check("다시 시도하면 모든 쪽을 받는다", soon(page, lambda: page.locator(".file-page .sheet img").count() == 2))
    context.close()


def docs(t: Bench) -> None:
    """목표의 문서 화면. 지도 그림은 바깥 서버에서 받으므로 여기서는 받지 못한 모습만 본다."""
    server, context, page = t.open(setup=lambda server: server.chat.script.extend(["plain", "plain"]))
    acts = lambda: [body for path, body in server.home_asked if path == "/act"]
    flat = lambda name: [" ".join(text.split()) for text in page.locator(name).all_inner_texts()]
    def tab(name):
        page.locator(".doc-page .name-tabs button", has_text=name).click()
        capture.settle(page)
    capture.turn(page, "목표")
    page.locator(".goals .name-tabs button", has_text="섬 여행").click()
    capture.settle(page)
    page.locator('.goal[data-goal="1"] .goal-task', has_text="배편 확인").locator(".go").click()
    capture.settle(page)
    t.check("할 일의 글을 누르면 그 장소가 든 문서를 연다", "doc=12" in page.url and page.locator("#issue-bar").inner_text() == "섬 여행" and page.locator('.doc-page [data-spot="23"]').is_visible(), page.url)
    t.check("문서의 탭", page.locator(".doc-page .name-tabs button").all_inner_texts() == ["일정", "식당", "교통과 숙소", "식비", "준비물"] and page.locator(".doc-page .name-tabs .on").inner_text() == "식당")
    t.check("장소 문서는 남은 예약을 세고, 고른 곳과 대안을 함께 쓴다", flat(".lead") == ["예약할 곳이 1곳 남았어요"] and flat(".place strong") == ["바다 국숫집", "언덕 구이집", "시장"] and flat(".place .mark") == ["예약 전 · 11/16 (월)까지"], flat(".place"))
    t.shot(page, "doc-spots-390", True)
    pins, seen = lambda: page.locator(".map .cards button").all_text_contents(), lambda: (flat(".place.seen strong"), page.locator(".map .cards .on strong").all_text_contents())
    t.check("장소 문서의 지도에는 좌표가 있는 곳만 카드와 같은 번호로 두고, 할 일로 찾아온 곳을 고른다", flat(".place .face i") == ["1", "2"] and pins() == ["첫날1. 바다 국숫집", "첫날 · 대안2. 언덕 구이집"] and seen() == (["바다 국숫집"], ["1. 바다 국숫집"]), (pins(), seen()))
    page.locator(".place", has_text="언덕 구이집").locator("p").first.click()
    t.check("장소 카드를 누르면 지도에서도 그곳을 고른다", seen() == (["언덕 구이집"], ["2. 언덕 구이집"]), seen())
    page.locator(".place.seen .face").click()
    t.check("고른 카드를 다시 누르면 푼다", seen() == ([], []), seen())
    page.locator(".place", has_text="시장").locator("p").first.click()
    t.check("좌표가 없는 장소는 눌러도 고르지 않는다", seen() == ([], []), seen())
    pinned = """(row) => { const names = [".map", row, ".doc-page .name-tabs"], top = () => names.map((name) => document.querySelector(name).getBoundingClientRect().top);
        scroller.scrollTo(0, 0); const was = top(); scroller.scrollTo(0, 150); const now = top(); scroller.scrollTo(0, 0); return now.map((one, n) => Math.round(was[n] - one)); }"""
    t.check("장소를 내려 보는 동안 지도와 문서 이름 탭이 남는다", page.evaluate(pinned, ".place") == [0, 150, 0], page.evaluate(pinned, ".place"))
    page.locator(".map .grow").click()
    page.locator(".map.full .cards button").nth(1).click()
    page.keyboard.press("Escape")
    page.wait_for_timeout(600)
    clear = page.evaluate("document.querySelector('.place.seen').getBoundingClientRect().top - document.querySelector('.map').getBoundingClientRect().bottom")
    t.check("지도에서 고른 장소의 카드는 지도에 가리지 않는다", seen()[0] == ["언덕 구이집"] and clear >= 0, (seen(), clear))
    beside = page.evaluate("""() => [...document.querySelectorAll('.gmap')].map((one) => { const at = one.getBoundingClientRect(), name = one.closest('.place').querySelector('strong').getBoundingClientRect(), icon = one.firstChild.getBoundingClientRect();
        return [at.width >= 40 && at.height >= 40, icon.left >= name.right && icon.left - name.right < 12, Math.abs((icon.top + icon.bottom - name.top - name.bottom) / 2) < 2]; })""")
    t.check("지도 주소가 있는 장소만 이름 바로 오른쪽에 구글 지도 아이콘을 두고, 40px 넓이로 누른다", beside == [[True, True, True]], beside)
    t.check("고른 곳에는 일정에 잡힌 때를, 대안에는 대안이라고 쓴다", flat(".place.on .stand") == ["일정 · 10일 (일) 18:00", "일정 · 11일 (월) 12:00"] and flat(".place.other .stand") == ["대안"], flat(".place .stand"))
    page.locator(".doc-page .tabs button", has_text="고른 곳").click()
    t.check("고른 곳만 골라 본다", flat(".place strong") == ["바다 국숫집", "시장"], flat(".place strong"))
    page.locator(".doc-page .tabs button", has_text="대안").click()
    t.check("대안만 골라 보면 지도에도 대안만 두고 번호를 다시 매긴다", flat(".place strong") == ["언덕 구이집"] and flat(".place .face i") == ["1"] and pins() == ["첫날 · 대안1. 언덕 구이집"] and seen() == ([], []), (flat(".place strong"), pins(), seen()))
    page.locator(".place button", has_text="이곳으로 바꾸기").click()
    told = page.locator(".toast").inner_text()
    capture.settle(page)
    t.check("대안을 고르면 번호로 보내고 바뀐 곳을 알린다", acts()[-1] == {"action": "page", "do": "pick", "slot": 31, "spot": 24} and told == "바꿨어요: 언덕 구이집" and flat(".place strong") == ["바다 국숫집"], (acts()[-1], flat(".place strong")))
    page.locator(".doc-page .tabs button", has_text="고른 곳").click()
    t.check("다른 곳을 고르면 일정 표시도 그곳으로 옮겨 간다", flat(".place strong") == ["언덕 구이집", "시장"] and flat(".place .stand")[0] == "일정 · 10일 (일) 18:00", flat(".place"))
    tab("식비")
    t.check("고른 장소의 값으로 합계와 남은 돈을 다시 센다", flat(".lead") == ["한도까지 11.1만 원 남아요"] and flat(".total") == ["8.9만 원 / 20만 원"] and flat(".cost") == ["저녁 언덕 구이집 바꾸기 $61", "점심 시장 $18", "간식 귤과 차 $10"], (flat(".lead"), flat(".total"), flat(".cost")))
    page.locator("button.cost").click()
    t.check("바꾸기는 그 자리에서 후보를 펼치고 값의 차이를 쓴다", flat(".option") == ["바다 국숫집 −$37 숙소에서 가까워요", "언덕 구이집 $61 비가 오면 골라요"], flat(".option"))
    t.shot(page, "doc-budget-390", True)
    page.locator(".option", has_text="바다 국숫집").click()
    capture.settle(page)
    t.check("후보를 고르면 접고 다시 센다", page.locator(".options").count() == 0 and flat(".total") == ["5.2만 원 / 20만 원"], flat(".total"))
    tab("일정")
    t.check("문서를 옮겨도 기록을 더하지 않는다", "doc=11" in page.url)
    day = [" ".join(text.split()) for text in page.locator(".stop .face").all_inner_texts()]
    t.check("일정은 날짜와 가는 곳을 순서대로 쓴다", flat(".lead") == ["들어가서 쉬어요"] and flat(".meta") == ["섬 시각 · 11월 15일 확인"] and day == ["10:00 시험 선착장 배를 타고 들어가요", "11:30 · 택시 20분 시험 숙소 짐을 맡겨요", "18:00 · 걸어서 바다 국숫집 고기국수 두 그릇"], day)
    t.check("길은 목표의 번호만 보내 받는다", {"action": "page", "do": "ways", "goal": 1} in acts(), acts()[-3:])
    t.check("지도를 받지 못하면 그 자리에 알린다", soon(page, lambda: page.locator(".map .wait").inner_text() == "지도를 불러오지 못했어요"), page.locator(".map").inner_text())
    page.locator(".stop .face").nth(2).click()
    t.check("가는 곳을 누르면 까닭과 예약 방법, 값을 그 자리에서 펼친다", flat(".inner p") == ["숙소에서 가까워요", "예약은 전화로만 받아요", "예상 비용은 $24이에요"] and flat(".inner a") == ["길찾기", "메뉴"] and page.locator(".map .cards button.on").count() == 1, flat(".inner"))
    t.shot(page, "doc-days-390", True)
    t.check("일정을 내려 보는 동안 지도와 문서 이름 탭이 남는다", page.evaluate(pinned, ".stop") == [0, 150, 0], page.evaluate(pinned, ".stop"))
    glass = page.evaluate("['#issue-bar', '.doc-page .name-tabs'].map((name) => (({ backgroundColor, backdropFilter }) => [backgroundColor, backdropFilter])(getComputedStyle(document.querySelector(name))))")
    t.check("제목 띠와 문서 이름 탭은 같은 투명도와 흐림을 쓴다", glass[0] == glass[1] and "blur" in glass[0][1], glass)
    page.evaluate("window.open = (url) => { window.__opened = url; }; window.Telegram.WebApp.openLink = window.open")
    t.check("일정에서도 구글 지도 아이콘을 누르면 펼친 줄은 그대로 두고 그 주소를 연다", page.locator(".stop .gmap").count() == 1 and (page.locator(".stop .gmap").click() or page.evaluate("window.__opened")) == "https://www.google.com/maps/search/?api=1&query=Sea+Noodle" and page.locator(".inner").count() == 1, page.evaluate("window.__opened"))
    page.locator(".inner a", has_text="길찾기").click()
    t.check("주소는 바깥 브라우저로 연다", page.evaluate("window.__opened") == "https://www.google.com/maps/dir/?api=1&destination=33.512,126.525", page.evaluate("window.__opened"))
    page.locator(".days-line button").nth(1).click()
    t.check("날짜를 누르면 그날을 보인다", flat(".lead") == ["전망대에 올라요"] and page.locator(".stop").count() == 2 and page.locator(".map .cards button").all_text_contents() == ["16:002. 전망대"], page.locator(".map .cards button").all_text_contents())
    server.home["goals"][0]["pages"][0]["parts"][0]["days"][1]["title"] = "비가 오면 쉬어요"
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page)
    t.check("새 값을 받아도 보던 날짜를 지킨다", flat(".lead") == ["비가 오면 쉬어요"], flat(".lead"))
    tab("교통과 숙소")
    t.check("교통편과 확인할 것, 목록", flat(".doc-head .lead") == ["배편은 정했고 숙소는 아직이에요"] and flat(".trip .leg b") == ["08:00", "10:00"] and flat(".care b") == ["숙소"] and flat(".row") == ["택시 선착장에서 20분 2만 원", "버스 1천 원", "배표 두 사람 AB12"], (flat(".trip"), flat(".care"), flat(".row")))
    t.shot(page, "doc-trips-390", True)
    tab("준비물")
    page.locator(".check-row", has_text="우산").click()
    capture.settle(page)
    t.check("준비물을 누르면 이름과 함께 체크한다", acts()[-1] == {"action": "page", "do": "tick", "page": 15, "part": 0, "item": 1, "name": "우산", "done": True} and page.locator(".check-row.on").count() == 2, acts()[-1])
    frame = page.locator(".frame iframe")
    t.check("글과 그림, 견주기 부품", flat(".words li") == ["겉옷을 챙겨요", "모자는 끈이 있어야 해요"] and frame.get_attribute("sandbox") == "" and flat(".place .mark") == ["예약 전 · 11/16 (월)까지"] and flat(".place .stand") == ["일정 · 10일 (일) 18:00", "대안"], (flat(".words"), flat(".place .mark")))
    t.shot(page, "doc-checks-390", True)

    page.locator("button.back").click()
    capture.settle(page)
    t.check("문서에서 돌아오면 보던 목표의 쪽이다", page.locator("nav.jump button.on").inner_text().strip() == "목표" and page.evaluate("document.querySelector('.goal-pages .slide:not([inert]) > section').dataset.goal") == "1")
    page.locator('.goal[data-goal="1"] .goal-docs button', has_text="준비물").click()
    capture.settle(page)

    server.home["goals"][0]["pages"][4]["parts"][2]["text"] = "섬은 **비**가 잦아요."
    server.home["goals"][0]["pages"][4]["parts"][3]["html"] = "<p>낮 9도</p>"
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page)
    t.check("고친 글과 그림을 열어 둔 화면에 다시 그린다", flat(".words") == ["섬은 비가 잦아요."] and "낮 9도" in page.locator(".frame iframe").get_attribute("srcdoc"), flat(".words"))

    # 길게 누르기. 길게 누른 손을 떼도 그 줄의 단추는 움직이지 않는다.
    count, sheet = len(acts()), page.locator(".ask-sheet")
    hold(page, page.locator(".check-row", has_text="여권"))
    t.check("부분을 길게 누르면 체크하지 않고 할 일을 고르는 상자를 띄운다", len(acts()) == count and page.locator(".hold-menu button").all_inner_texts() == ["이 부분으로 대화하기", "복사"] and page.locator(".held").get_attribute("data-block") == "준비물", page.locator(".hold-menu").inner_text())
    t.shot(page, "doc-hold-390")
    page.mouse.click(5, 300)
    t.check("바깥을 누르면 닫는다", page.locator(".hold-menu, .held").count() == 0)
    hold(page, page.locator(".check-row", has_text="여권"))
    page.get_by_role("menuitem", name="이 부분으로 대화하기").click()
    page.wait_for_selector(".chat-page[data-mode]")
    t.check("고른 부분이 입력 칸의 꼬리표로 보인다", page.locator(".chip span").inner_text() == "준비물 › 준비물" and page.evaluate("document.activeElement.className") == "chat-input", page.locator(".chip").inner_text())
    t.shot(page, "doc-hold-chat-390")
    page.locator(".chat-input").fill("더 짧게")
    page.locator('.chat-tool[data-does="send"]').click()
    capture.settle(page)
    said = [body for path, body in server.home_asked if path == "/chat" and body["kind"] == "say"]
    t.check("첫 말에 그 부분의 이름을 붙여 한 번 보낸다", "chat=1" in page.url and page.locator('.chat-page[data-mode="text"]').count() == 1 and [one["text"] for one in said] == ["섬 여행 준비물 문서의 준비물: 더 짧게"], said)
    page.reload(wait_until="networkidle")
    capture.settle(page)
    t.check("대화를 새로 고쳐도 다시 보내지 않는다", len([1 for path, body in server.home_asked if path == "/chat" and body["kind"] == "say"]) == 1)
    memory = stored(page)
    t.check("기기에 문서가 남지 않는다", not any(word in memory for word in ("국숫집", "선착장", "준비물", "섬 여행")), memory[:200])
    page.go_back(wait_until="networkidle")
    capture.settle(page)
    t.check("뒤로 가면 보던 문서다", "doc=15" in page.url and page.locator(".check-row").count() == 2, page.url)
    page.locator("button.back").click()
    capture.settle(page)
    page.locator(".goals .name-tabs button", has_text="섬 여행").click()
    capture.settle(page)
    page.locator('.goal[data-goal="1"] .new').click()
    sheet.locator("textarea").fill("기념품 목록")
    sheet.locator(".send").click()
    capture.settle(page)
    said = [body["text"] for path, body in server.home_asked if path == "/chat" and body["kind"] == "say"]
    t.check("더하기는 문서를 만들어 달라는 말을 보낸다", said[-1] == "섬 여행 목표에 문서를 만들어 줘: 기념품 목록", said)
    page.goto(f"{capture.APP}?r={fixtures.BASE_KEY}&doc=11", wait_until="networkidle")
    capture.settle(page)
    server.home["goals"] = server.home["goals"][1:]
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page)
    t.check("보는 동안 목표가 지워지면 탭도 없앤다", soon(page, lambda: "지운 문서예요" in page.locator(".doc-page").inner_text()) and page.locator(".doc-page .name-tabs button").count() == 0, page.locator(".doc-page").inner_text())
    page.goto(f"{capture.APP}?r={fixtures.BASE_KEY}&doc=99", wait_until="networkidle")
    capture.settle(page)
    t.check("없는 문서", "지운 문서예요" in page.locator(".doc-page").inner_text())
    page.locator("button.back").click()
    capture.settle(page)
    t.check("주소로 연 문서의 뒤로가기는 목표 페이지를 연다", page.locator("nav.jump button.on").inner_text().strip() == "목표")
    context.close()
    server, context, page = t.open(uid=2)
    page.goto(f"{capture.APP}?r={fixtures.BASE_KEY}&doc=11", wait_until="networkidle")
    capture.settle(page)
    t.check("본인이 아니면 문서가 없고 문서 조각도 받지 않는다", "본인 계정에서만" in page.locator(".doc-page").inner_text() and not any("doc-view" in request.url or "parts-" in request.url for request in page.requests), page.locator(".doc-page").inner_text())
    context.close()


def shelves(t: Bench) -> None:
    """목표 페이지의 모음과 항목 화면."""
    server, context, page = t.open(setup=lambda server: server.chat.script.extend(["plain"] * 3))
    acts = lambda: [body for path, body in server.home_asked if path == "/act" and body["action"] == "shelf"]
    said = lambda: [body["text"] for path, body in server.home_asked if path == "/chat" and body["kind"] == "say"]
    flat = lambda name: [" ".join(text.split()) for text in page.locator(name).all_inner_texts()]
    sheet, add = page.locator(".ask-sheet"), page.locator(".shelf-add")
    def side(name):
        page.locator(".goals .name-tabs button", has_text=name).click()
        capture.settle(page)
    def back():
        page.locator("button.back").click()
        capture.settle(page)
    capture.turn(page, "목표")
    t.check("모음은 목표 뒤의 탭이고 첫 모음 앞에 선을 둔다", page.locator(".goals .name-tabs button").all_inner_texts()[-2:] == ["레시피", "읽고 싶은 책"] and page.locator(".goals .name-tabs .apart").all_inner_texts() == ["레시피"] and page.locator(".goals .name-tabs .on").inner_text() == "전체")
    t.check("전체 쪽은 모음의 개수와 최근에 넣은 것을 쓴다", flat(".goal-board .shelf-row") == ["레시피2개 최근에 넣은 것: 시험 국수", "읽고 싶은 책1개 최근에 넣은 것: 지어낸 이야기"] and page.locator(".goal-board .stack img[src]").count() == 1 and not add.is_visible(), flat(".goal-board .shelf-row"))
    t.shot(page, "shelf-board-390", True)
    page.locator(".goal-board .shelf-row").first.click()
    capture.settle(page)
    t.check("모음의 줄을 누르면 그 쪽을 연다", page.locator(".goals .name-tabs .on").inner_text() == "레시피" and add.is_visible() and flat('[data-shelf="1"] .shelf-row') == ["시험 국수 십 분이면 끝나요 한식, 면", "시험 덮밥 한식"], flat('[data-shelf="1"] .shelf-row'))
    t.check("작은 사진은 한 번만 받는다", [one["ids"] for one in acts()] == [["p1"]] and page.locator('[data-shelf="1"] img[src]').count() == 1, acts())
    t.check("넣기 단추는 입력 칸을 가리지 않는다", add.bounding_box()["y"] + add.bounding_box()["height"] < page.locator(".talk").bounding_box()["y"])
    t.shot(page, "shelf-page-390")
    page.locator('[data-shelf="1"] [data-tag="면"]').click()
    t.check("꼬리표로 거른다", flat('[data-shelf="1"] .shelf-row strong') == ["시험 국수"] and page.locator(".shelf-find").count() == 0)
    page.locator('[data-shelf="1"] [data-item="1"]').click()
    capture.settle(page)
    t.check("항목 화면", "item=1" in page.url and page.locator("#issue-bar").inner_text() == "레시피" and flat(".item-page h1") == ["시험 국수"] and flat(".item-page .from") == ["한식 면 11/18 (수)에 넣음 원본 보기"] and flat(".item-page h2") == ["재료", "순서", "팁"] and page.locator(".item-body > .photo img[src]").count() == 1, flat(".item-page .from"))
    amounts = lambda: flat(".amounts b")
    t.check("적힌 양을 그대로 쓴다", amounts() == ["210g", "1 1/2스푼", "약간", "1~2공기", "1.5L", "1/3컵"] and flat(".step") == ["국수 210g을 70℃ 물에 넣어요", "3분 삶아요", "간장 1 1/2스푼을 뿌려요"] and "원본은 1~2인분이에요" in flat(".foot"), (amounts(), flat(".step")))
    t.check("글에 든 태그는 글로 쓴다", flat(".plain li") == ["<b>찬물</b>에 헹궈요", "그릇을 데워요"])
    t.shot(page, "item-390", True)
    page.locator('[data-serve="1"]').click()
    t.check("인분을 바꾸면 재료와 순서의 양만 다시 셈한다", flat(".servings span") == ["3인분"] and amounts() == ["315g", "2 1/4스푼", "약간", "1 1/2~3공기", "2.25L", "1/2컵"] and flat(".step") == ["국수 315g을 70℃ 물에 넣어요", "3분 삶아요", "간장 2 1/4스푼을 뿌려요"] and "원본 2인분을 3인분으로" in flat(".foot")[0], (amounts(), flat(".step")))
    page.locator(".step").nth(1).click()
    t.check("마친 단계를 체크한다", flat(".item-page .headed small") == ["1 / 3"] and page.locator(".step.on").count() == 1)
    asked = len(acts())
    hold(page, page.locator(".step").first)
    t.check("길게 누르면 체크하지 않는다", page.locator(".step.on").count() == 1 and len(acts()) == asked and page.locator(".held").get_attribute("data-block") == "순서", page.locator(".held").count())
    page.get_by_role("menuitem", name="이 부분으로 대화하기").click()
    page.wait_for_selector(".chat-page[data-mode]")
    t.check("항목의 부분이 꼬리표로 보인다", page.locator(".chip span").inner_text() == "시험 국수 › 순서", page.locator(".chip").inner_text())
    page.locator(".chat-input").fill("더 담백하게")
    page.locator('.chat-tool[data-does="send"]').click()
    capture.settle(page)
    t.check("부분의 이름을 붙여 보낸다", "chat=1" in page.url and said() == ["레시피 모음의 시험 국수 가운데 순서: 더 담백하게"], said())
    server.home["shelves"][0]["items"][0] |= {"name": "바꾼 국수", "sign": "s1b"}
    page.go_back(wait_until="networkidle")
    capture.settle(page)
    t.check("돌아오면 바뀐 내용을 받고, 인분과 체크는 그대로다", soon(page, lambda: flat(".item-page h1") == ["바꾼 국수"]) and flat(".servings span") == ["3인분"] and page.locator(".step.on").count() == 1)
    memory = stored(page)
    t.check("기기에 모음의 글이 남지 않는다", not any(word in memory for word in ("국수", "레시피", "간장", "한식")), memory[:200])
    page.locator(".again").click()
    page.locator('[data-serve="-1"]').click()
    t.check("처음부터를 누르면 체크를 지운다", page.locator(".step.on").count() == 0 and flat(".servings span") == ["2인분"] and "원본은 1~2인분이에요" in flat(".foot"))
    back()
    t.check("뒤로 가면 보던 모음과 고른 꼬리표다", page.locator(".goals .name-tabs .on").inner_text() == "레시피" and page.locator('[data-tag="면"]').get_attribute("aria-pressed") == "true" and add.is_visible())

    # 형식이 다른 모음, 인분이 없는 항목.
    page.locator('[data-shelf="1"] [data-tag=""]').click()
    page.locator('[data-shelf="1"] [data-item="2"]').click()
    capture.settle(page)
    t.check("인분과 사진, 주소가 없는 항목", page.locator(".servings").count() == 0 and amounts() == ["1모"] and page.locator(".item-page .photo").count() == 0 and page.locator(".from a").count() == 0)
    back()
    side("읽고 싶은 책")
    page.locator('[data-item="3"]').click()
    capture.settle(page)
    t.check("이름과 글, 설명의 절", flat(".pairs p") == ["작가 홍길동", "쪽수 240쪽"] and flat(".prose p") == ["첫 줄이에요.", "둘째 줄이에요."], flat(".pairs p"))
    t.shot(page, "item-rows-390", True)
    server.home["shelves"][1]["items"] = []
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    t.check("보는 동안 지운 항목", soon(page, lambda: "지운 항목이에요" in page.locator(".item-page").inner_text()))
    back()
    t.check("빈 모음", "아직 넣은 것이 없어요" in page.locator('[data-shelf="2"]').inner_text() and page.locator(".goals .name-tabs .on").inner_text() == "읽고 싶은 책")

    # 넣기와 새 모음.
    add.click()
    t.check("적은 것이 없으면 보내지 못한다", sheet.locator(".send").is_disabled() and sheet.locator("h3").inner_text().startswith("읽고 싶은 책에 넣기"))
    image = base64.b64decode(fixtures.photo("p2"))
    sheet.locator("[type=file]").set_input_files([{"name": "a.jpg", "mimeType": "image/jpeg", "buffer": image}, {"name": "b.jpg", "mimeType": "image/jpeg", "buffer": image}, {"name": "c.jpg", "mimeType": "image/jpeg", "buffer": b"x"}])
    t.check("고른 사진을 보이고, 열 수 없는 사진은 알린다", soon(page, lambda: "사진 1장은 열 수 없는 형식이에요" in sheet.inner_text()) and sheet.locator(".shots img").count() == 2, sheet.inner_text())
    t.shot(page, "shelf-add-390")
    sheet.locator(".drop").first.click()
    server.home_status = 500
    sheet.locator(".send").click()
    t.check("사진을 보내지 못하면 상자를 그대로 둔다", soon(page, lambda: "사진을 보내지 못했어요" in sheet.inner_text()) and len(said()) == 1, sheet.inner_text())
    server.home_status = None
    sheet.locator("textarea").fill("https://book.example.com/1")
    sheet.locator(".send").click()
    capture.settle(page)
    sent = [one for one in acts() if one["do"] == "send"]
    t.check("사진을 먼저 보내고 말에 붙인다", soon(page, lambda: len(said()) == 2) and said()[-1] == "읽고 싶은 책 모음에 넣어 줘: https://book.example.com/1" and server.chat.asked[-1].get("photos", server.chat.turns[-2]["photos"]) == [sent[-1]["photo"]] and len({one["photo"] for one in sent}) == 1 and "," not in sent[-1]["data"] and page.locator(".turn.user .shot img[src]").count() == 1, said())
    page.go_back(wait_until="networkidle")
    capture.settle(page)
    side("전체")
    page.locator(".shelf-new").click()
    sheet.locator("[data-hint]", has_text="선물 아이디어").click()
    sheet.locator(".send").click()
    capture.settle(page)
    t.check("새 모음은 대화가 만든다", said()[-1] == "새 모음을 만들어 줘: 선물 아이디어", said())
    page.go_back(wait_until="networkidle")
    capture.settle(page)
    side("읽고 싶은 책")
    add.click()
    sheet.locator("[type=file]").set_input_files({"name": "a.jpg", "mimeType": "image/jpeg", "buffer": image})
    sheet.locator(".shots img").wait_for()
    server.home_status, before = 403, len(said())
    sheet.locator(".send").click()
    t.check("사진을 거절당하면 말도 보내지 않는다", soon(page, lambda: "사진을 보내지 못했어요" in sheet.inner_text()) and len(said()) == before, sheet.inner_text())
    context.close()

    # 많을 때의 검색, 목표 없이 모음만 있을 때, 없는 항목, 본인이 아닐 때.
    many = [{"id": 100 + n, "at": "2026-11-01", "name": f"음식 {n}", "tags": ["한식" if n % 2 else "양식"], "words": "두부 대파" if n == 7 else "감자", "sign": "x"} for n in range(40)]
    def crowd(server):
        server.home["goals"], server.home["shelves"][0]["items"] = [], many
    server, context, page = t.open(setup=crowd)
    capture.turn(page, "목표")
    t.check("목표가 없어도 모음의 탭이 있다", page.locator(".goals .name-tabs button").all_inner_texts() == ["전체", "레시피", "읽고 싶은 책"] and "아직 목표가 없어요" in page.locator(".goal-board").inner_text())
    side("레시피")
    rows_ = page.locator('[data-shelf="1"] .shelf-row')
    t.check("서른 개까지 보이고 더 보기를 둔다", rows_.count() == 30 and "10개 더 보기" in page.locator('[data-shelf="1"] [data-more]').inner_text())
    page.locator('[data-shelf="1"] [data-more]').click()
    t.check("더 보기", rows_.count() == 40 and page.locator('[data-shelf="1"] [data-more]').count() == 0)
    page.locator('[data-shelf="1"] .shelf-find').press_sequentially("대 파")
    t.check("재료로 찾고, 적는 동안 글 칸을 지킨다", flat('[data-shelf="1"] .shelf-row strong') == ["음식 7"] and page.evaluate("document.activeElement.className") == "shelf-find" and page.evaluate("document.activeElement.value") == "대 파")
    t.shot(page, "shelf-find-390")
    t.plain(page, '[data-shelf="1"]')
    page.locator('[data-shelf="1"] [data-tag="양식"]').click()
    t.check("찾는 말과 꼬리표를 함께 쓴다", "찾는 것이 없어요" in page.locator('[data-shelf="1"] .shelf-list').inner_text() and page.locator(".shelf-find").input_value() == "대 파")
    page.goto(f"{capture.APP}?r={fixtures.BASE_KEY}&item=99", wait_until="networkidle")
    capture.settle(page)
    t.check("없는 항목", "지운 항목이에요" in page.locator(".item-page").inner_text())
    back()
    t.check("주소로 연 항목의 뒤로가기는 목표 페이지를 연다", page.locator("nav.jump button.on").inner_text().strip() == "목표")
    context.close()
    server, context, page = t.open(uid=2)
    page.goto(f"{capture.APP}?r={fixtures.BASE_KEY}&item=1", wait_until="networkidle")
    capture.settle(page)
    t.check("본인이 아니면 항목이 없고 항목 조각도 받지 않는다", "본인 계정에서만" in page.locator(".item-page").inner_text() and not any("item-view" in request.url for request in page.requests))
    context.close()


def without(part: str):
    """오늘 밤이나 몸 상태, 운동의 기록이 없는 홈 값을 만드는 함수."""
    def setup(server):
        life, empty = server.home["life"], fixtures.life_empty()
        if part == "night":
            life["sleep"]["nights"][-1] = empty["sleep"]["nights"][-1]
            life["sleep"] |= {"usual": None, "before": None, "parts": empty["sleep"]["parts"]}
            life["body"] = empty["body"]
        elif part == "all":
            server.home["life"] = empty
        else:
            life[part] = empty[part]
    return setup


def frame(t: Bench) -> None:
    """문서는 스크롤하지 않고, 본문을 끝까지 내려도 화면에 붙는 줄과 단추가 제자리에 있다."""
    server, context, page = t.open()
    fixed = """(name) => { const box = document.querySelector(name).getBoundingClientRect(); return [Math.round(box.top), Math.round(innerHeight - box.bottom)]; }"""
    still = "[scrollY, document.documentElement.scrollHeight - innerHeight, document.body.scrollTop, document.body.scrollHeight - innerHeight]"
    def check(where, *names):
        before = [page.evaluate(fixed, name) for name in names]
        page.mouse.move(195, 400)
        page.mouse.wheel(0, 20000)
        page.wait_for_timeout(500)
        moved, after = page.evaluate("scroller.scrollTop"), [page.evaluate(fixed, name) for name in names]
        page.evaluate("window.scrollTo(0, 200)")
        t.check(f"{where}: 본문만 지나가고 붙은 것은 제자리", moved > 0 and after == before and page.evaluate(still) == [0, 0, 0, 0], (moved, before, after, page.evaluate(still)))
        page.evaluate("scroller.scrollTo(0, 0)")
    for name in PAGES:
        capture.turn(page, name)
        check(name, "nav.jump")
    for view, names in (("doc=12", ["button.back", ".dock", "#issue-bar"]), ("item=1", ["button.back", ".dock", "#issue-bar"]), ("ledger=2026-11", ["button.back", "#issue-bar"])):
        page.goto(f"{capture.APP}?{view}", wait_until="networkidle")
        capture.settle(page)
        check(view, *names)


def living(t: Bench) -> None:
    """홈의 라이프 절과 라이프 페이지."""
    server, context, page = t.open()
    asked = [path for path, *_ in server.home_asked]
    t.check("홈과 라이프는 홈 값을 한 번만 받는다", len(asked) == 1, asked)
    heads = page.locator(".page.home h2").all_inner_texts()
    t.check("라이프 절은 달력과 거래 사이에 있다", [head.split("\n")[0] for head in heads][:3] == ["목표", "라이프", "거래"] and page.locator(".home-day").bounding_box()["y"] < page.locator(".home-life").bounding_box()["y"], heads)
    tiles = page.locator(".home-life .tile")
    t.check("어젯밤 수면과 이번 주 운동, 이번 주 술", [text.split("\n")[:2] for text in tiles.all_inner_texts()] == [["어젯밤 수면", "7시간 12분"], ["이번 주 운동", "92분 / 150분"], ["이번 주 술", "2일"]], tiles.all_inner_texts())
    bars = page.evaluate("[...document.querySelectorAll('.home-life .nights i')].map((n) => [Math.round(n.getBoundingClientRect().height), n.className])")
    t.check("지난 7일 막대에서 기록이 없는 날은 빈 자리이고 오늘만 진하다", len(bars) == 7 and [i for i, (high, _) in enumerate(bars) if not high] == [1] and [name for _, name in bars] == [""] * 6 + ["on"], bars)
    page.evaluate("scroller.scrollTo(0, 300)")
    tiles.first.click()
    capture.settle(page)
    t.check("칸을 누르면 라이프 페이지를 맨 위부터 연다", page.locator("nav.jump button.on").inner_text().strip() == "라이프" and page.evaluate("scroller.scrollTop") == 0 and page.locator("#page-name").inner_text() == "라이프", page.locator("nav.jump button.on").all_inner_texts())
    t.check("라이프에는 지수 단추가 없다", not page.locator(".index-pick").is_visible())
    t.shot(page, "life-top-390")
    text = page.locator(".page.life").inner_text()
    t.check("어젯밤 잔 시간과 잠든 시각만 쓰고 설명 문장을 두지 않는다", all(word in text for word in ("7시간 12분", "11/19 00:06 ~ 07:26")) and not any(word in text for word in ("더 잤어요", "잠든 시각이 평균")), text[:400])
    t.check("수면 절은 단계, 잔 시간, 잠든 시각을 단추로 나눈다", page.locator(".life-sleep .tabs button").all_inner_texts() == ["수면 단계", "잔 시간", "잠든 시각"] and page.locator(".life-sleep .tabs .on").inner_text() == "수면 단계")
    rows = [[line for line in text.split("\n") if line] for text in page.locator(".stages > div").all_inner_texts()]
    t.check("단계마다 시간과 비율, 평소 시간을 쓴다", rows == [["자다 깬 시간", "2%", "8분"], ["렘수면", "평소 1시간 20분~1시간 37분", "21%", "1시간 31분"], ["코어 수면", "평소 4시간~4시간 52분", "64%", "4시간 43분"], ["깊은 잠", "평소 48분~1시간 4분", "13%", "58분"]], rows)
    stage = page.evaluate(FIGURE, "stage")
    t.check("단계가 바뀐 구간마다 막대 하나를 그린다", len(stage["bars"]) == 15 and stage["words"] == ["각성", "렘", "코어", "깊은", "2시", "4시", "6시"] and page.locator(".stage-bar").count() == 0, stage)
    page.locator(".life-sleep").scroll_into_view_if_needed()
    t.shot(page, "life-stage-390")
    page.locator(".life-sleep .tabs button", has_text="잔 시간").click()
    capture.settle(page, 600)
    t.check("잔 시간은 단계를 쌓고 목표와 평균을 쓴다", len(page.evaluate(FIGURE, "asleep")["bars"]) == 36 and "7시간" in page.evaluate(FIGURE, "asleep")["words"] and "2주 평균 6시간 46분" in page.locator(".life-part:has(.asleep)").inner_text(), page.locator(".life-part:has(.asleep)").inner_text())
    t.shot(page, "life-asleep-390")
    box = page.locator(".asleep svg").bounding_box()
    press = lambda i: page.mouse.click(box["x"] + (42 + i * 22.5) / 350 * box["width"], box["y"] + box["height"] / 2)
    press(8)
    t.check("기록이 없는 밤은 눌러도 고르지 않는다", page.locator(".life-part:has(.asleep) .life-sum span").first.inner_text() == "11/19")
    press(10)
    sums = page.locator(".life-sleep .life-sum").all_inner_texts()
    t.check("2주 그림에서 누른 밤을 세 장이 함께 보인다", ["5시간 1분" in sums[0], "11/16 01:58 ~ 07:18" in sums[0], "5시간 1분" in sums[1], "01:58 ~ 07:18" in sums[2]] == [True] * 4 and [bar[3] for bar in page.evaluate(FIGURE, "beds")["bars"]].index("1") == 8, sums)
    t.check("구간을 받지 못한 밤은 비율 막대를 그린다", page.locator(".stage-bar i").count() == 4 and page.locator(".stage svg").count() == 0)
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page, 600)
    t.check("새 값을 받아도 고른 밤과 단추가 그대로다", page.locator(".life-sleep .tabs .on").inner_text() == "잔 시간" and "11/16" in page.locator(".life-sleep .life-sum").first.inner_text(), page.locator(".life-sleep .life-sum").first.inner_text())
    press(13)
    page.locator(".life-sleep .tabs button", has_text="잠든 시각").click()
    capture.settle(page, 600)
    t.shot(page, "life-beds-390")
    beds = page.evaluate(FIGURE, "beds")
    slots = [round((x + 6 - 42) / 22.5) for x, *_ in beds["bars"]]
    t.check("기록이 없는 밤은 빈칸이고 고른 밤은 진하다", slots == [0, 1, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13] and [bar[3] for bar in beds["bars"]] == ["0.5"] * 11 + ["1"], beds)
    t.check("세로축은 자정을 넘긴 밤을 담는다", [word for word in beds["words"] if word.endswith("시")] == ["0시", "3시", "6시", "9시"], beds["words"])
    t.check("이번 주 운동과 근력", all(word in text for word in ("92분", "이번 주 목표 150분", "근력 0번 / 2번")), text)
    t.check("범례는 기록에 나온 종류", page.locator(".moves + .life-legend span").all_inner_texts() == ["러닝", "배드민턴", "근력", "그 밖의 운동"], page.locator(".moves + .life-legend").inner_text())
    lines = page.locator(".records .asset-item").all_inner_texts()
    t.check("기록은 다섯 개이고 1km를 달린 시간이나 kcal을 쓴다", len(lines) == 5 and [line for line in lines[0].split("\n") if line] == ["러닝 5.2km", "11/18 07:12 평균 심박수 148", "32분", "1km에 6분 09초"] and "412kcal" in lines[1] and "심박수" not in lines[2], lines)
    page.locator(".records .more").click()
    t.check("더 보기를 누르면 나머지 기록을 보인다", page.locator(".records .asset-item").count() == 7 and page.locator(".records .more").count() == 0 and "Outdoor Cycling 9.7km" in page.locator(".records").inner_text())
    page.locator(".alert-bell").click()
    capture.settle(page)
    page.go_back()
    capture.settle(page)
    t.check("알림 화면에서 돌아오면 라이프 페이지다", page.locator("nav.jump button.on").inner_text().strip() == "라이프" and page.locator(".life .beds svg").count() == 1, page.locator("nav.jump button.on").all_inner_texts())
    server.home_status = 503
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page)
    t.check("그린 뒤 503이어도 그린 라이프를 그대로 둔다", page.locator(".life [data-retry]").count() == 0 and page.locator(".life .beds svg").count() == 1)
    context.close()

    server, context, page = t.open(setup=without("night"))
    t.check("오늘 밤의 기록이 없으면 홈에 기록 없음", "기록 없음" in page.locator(".home-life .tile").first.inner_text() and page.locator(".home-life .nights i").count() == 7, page.locator(".home-life").inner_text())
    t.shot(page, "life-none-home-390")
    capture.turn(page, "라이프")
    text = page.locator(".page.life").inner_text()
    t.check("오늘 밤의 기록이 없으면 마지막 밤을 날짜와 함께 쓴다", "11/18 23:55 ~ 07:36" in page.locator(".life-sleep .life-sum").first.inner_text() and "평소" not in text and "앞선" not in text and len(page.evaluate(FIGURE, "beds")["bars"]) == 11, text[:300])
    t.shot(page, "life-none-390", True)
    context.close()

    # 낮에 자고 일어난 밤과 하룻밤 기록 하나뿐인 값도 모든 막대가 그림 안에 있다.
    for name, change in (("낮잠", lambda nights: nights[-3:-2]), ("하룻밤", lambda nights: nights[:-1])):
        def setup(server):
            nights = server.home["life"]["sleep"]["nights"]
            for night in change(nights):
                night |= {"start": "13:10", "end": "15:40", "minutes": 140} if name == "낮잠" else {"start": "", "end": "", "minutes": None}
        server, context, page = t.open(setup=setup)
        capture.turn(page, "라이프")
        out = page.evaluate("[...document.querySelectorAll('.life .beds rect')].filter((n) => { const y = +n.getAttribute('y'), high = +n.getAttribute('height'); return !(y >= 8 && high >= 2 && y + high <= 146.01); }).length")
        words = [word for word in page.evaluate(FIGURE, "beds")["words"] if word.endswith("시")]
        t.check(f"{name}이 있어도 막대가 축 안에 있다", out == 0 and 2 <= len(words) <= 7, (out, words))
        t.shot(page, f"life-{'nap' if name == '낮잠' else 'one'}-390")
        context.close()

    for part, name in (("move", "life-moves"), ("sleep", "life-nights")):
        server, context, page = t.open(setup=without(part))
        capture.turn(page, "라이프")
        t.check(f"{part} 기록만 없으면 그 그림 자리에 쓴다", page.locator(".life .empty").all_inner_texts() == ["아직 기록이 없어요"] and page.locator(f".life .{name} .empty").count() == 1, page.locator(".page.life").inner_text())
        context.close()

    server, context, page = t.open(setup=without("all"))
    waiting = "애플워치 기록을 기다리고 있어요."
    t.check("받은 건강 기록이 없으면 홈의 라이프 절은 한 줄과 술 칸", page.locator(".home-life > .empty").inner_text() == waiting and page.locator(".home-life .tile strong").all_inner_texts() == ["기록 없음"], page.locator(".home-life").inner_text())
    capture.turn(page, "라이프")
    t.check("받은 기록이 없으면 라이프 페이지는 기다린다는 한 줄과 빈 식사와 술 절", [line for line in page.locator(".page.life").inner_text().split("\n") if line] == [waiting, "식사와 술", "아직 기록이 없어요"], page.locator(".page.life").inner_text())
    t.shot(page, "life-waiting-390")
    context.close()


def eaten(t: Bench) -> None:
    """홈의 고른 날짜에 보이는 그날의 식사와 술."""
    def lend(server):
        meal = next(one for one in server.home["life"]["meals"]["list"] if one["food"] == "파전")
        meal["photos"][0]["lent"] = True
    server, context, page = t.open(setup=lend)
    box = page.locator(".home-meals")
    lines = lambda: [[line for line in text.split("\n") if line] for text in box.locator(".asset-item").all_inner_texts()]
    t.check("오늘의 식사를 시각 순서로 메모 아래에 쓴다", lines() == [["너른국수 비빔국수", "추정", "12:10"], ["솔밭식당", "추정", "18:05", "김하나, 이두리"]] and box.evaluate("(node) => node.previousElementSibling.className") == "home-notes", lines())
    t.shot(page, "eaten-390", True)
    page.locator('.home [data-day="2026-11-18"]').click()
    box.scroll_into_view_if_needed()
    page.wait_for_function("[...document.querySelectorAll('.home-meals .photo img')].filter((img) => img.naturalWidth).length === 1")
    t.check("술과 사진을 보이고, 메모에서 가져온 사진은 뺀다", lines() == [["파전", "박세찬"]] and box.locator(".glass").count() == 1 and box.locator(".photo").count() == 1, lines())
    t.shot(page, "eaten-drink-390", True)
    box.locator(".photo").click()
    t.check("사진을 누르면 크게 본다", page.locator(".viewer img").count() == 1 and page.locator(".meal-sheet").count() == 0)
    page.locator(".viewer").click()
    box.locator(".asset-item").click()
    t.check("줄을 누르면 식사 상자를 연다", page.locator(".meal-sheet [name=food]").input_value() == "파전")
    page.mouse.click(5, 5)
    page.locator('.home [data-day="2026-11-20"]').click()
    t.check("기록이 없는 날에는 제목도 없다", box.inner_text() == "", box.inner_text())
    context.close()


def meals(t: Bench) -> None:
    """라이프 페이지의 식사와 술 절과 식사 상자."""
    server, context, page = t.open()
    capture.turn(page, "라이프")
    part, sheet, ask = page.locator(".meals"), page.locator(".meal-sheet"), page.locator(".home-confirm")
    sent = lambda what: [body for path, body in server.home_asked if path == "/act" and body["action"] == "meal" and body["do"] == what]
    lines = lambda: [[line for line in text.split("\n") if line] for text in part.locator(".asset-item").all_inner_texts()]
    week = lambda: part.locator(".drink-week i.on").all_inner_texts()
    t.check("맨 위에 이번 주 술 마신 날수와 요일이 있다", part.locator(".life-sum").inner_text().split("\n") == ["2일", "이번 주에 술 마신 날"] and week() == ["월", "수"] and part.locator(".drink-week .today").inner_text() == "목" and part.locator(".drink-week .next").count() == 3
            and part.locator(".drink-week i.on").first.evaluate("(node) => getComputedStyle(node).backgroundColor") == "rgb(217, 130, 43)", part.locator(".life-sum").inner_text())
    t.check("최근 식사는 다섯 개이고 가게나 음식, 사람, 추정을 쓴다", lines() == [["솔밭식당", "추정", "11/19 18:05", "김하나, 이두리"], ["너른국수 비빔국수", "추정", "11/19 12:10"], ["파전", "11/18", "박세찬"], ["김치찌개, 계란말이", "11/17 12:30", "혼자"], ["달무리포차", "11/16 19:20", "김하나"]], lines())
    signs = part.locator(".asset-item").evaluate_all("(list) => list.map((n) => [...n.querySelectorAll('svg')].map((s) => s.getAttribute('aria-label')))")
    t.check("술과 사진은 그림으로 보인다", signs == [[], [], ["술", "사진"], ["사진"], ["술"]], signs)
    page.evaluate("document.querySelector('.meal-head').scrollIntoView()")
    t.shot(page, "meals-390")
    part.locator('[data-more="meals"]').click()
    t.check("더 보기를 누르면 나머지 식사를 보이고, 가게와 음식을 모르면 종류를 쓴다", len(lines()) == 7 and lines()[5] == ["외식", "11/14 13:00"] and part.locator(".more").count() == 0 and page.locator(".records .asset-item").count() == 5, lines())

    # 상자에서 사진을 보고 고친다. 바꾸지 않은 칸도 그대로 보낸다.
    field, group, save, state = (lambda name: sheet.locator(f'[name="{name}"]')), (lambda name: sheet.locator(f".{name} button.on").all_inner_texts()), sheet.locator(".send"), sheet.locator("[role=status]")
    part.locator(".asset-item").nth(2).click()
    page.wait_for_function("[...document.querySelectorAll('.meal-sheet img')].filter((img) => img.naturalWidth).length === 2")
    t.check("상자는 적어 둔 값을 보인다", group("kinds") == ["술자리"] and group("drank") == ["마심"] and group("spirits") == ["막걸리", "매실주"] and sheet.locator(".chip b").all_inner_texts() == ["11/18", "시각"] and field("food").input_value() == "파전" and field("people").input_value() == "박세찬" and sheet.locator(".pours input").first.input_value() == "한 병", sheet.inner_text())
    t.shot(page, "meal-sheet-390")
    t.plain(page, ".meal-sheet")
    sheet.locator(".photo img").first.click()
    t.check("사진을 누르면 크게 본다", page.locator(".viewer img").evaluate("(img) => img.naturalWidth") > 800)
    page.locator(".viewer").click()
    page.mouse.click(5, 5)
    t.check("바꾼 것이 없으면 묻지 않고 닫는다", sheet.count() == 0 and ask.count() == 0 and not sent("edit"))
    part.locator(".asset-item").nth(2).click()
    field("place").fill("너른포차")
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page)
    page.mouse.click(5, 5)
    t.check("저장하지 않은 값이 있으면 닫기 전에 묻고, 새 값을 받아도 적던 값이 남는다", "저장하지 않고 닫을까요?" in ask.inner_text() and field("place").input_value() == "너른포차")
    ask.locator(".no").click()
    sheet.locator(".spirits button", has_text="매실주").click()
    sheet.locator(".spirits button", has_text="소주").click()
    sheet.locator(".pours input").nth(1).fill("반병")
    sheet.locator('[type="time"]').fill("20:10")
    sheet.locator(".drop").first.click()
    save.click()
    sheet.wait_for(state="detached")
    capture.settle(page)
    wanted = {"action": "meal", "do": "edit", "id": "8a1d0000-0000-4000-8000-000000000003", "day": "2026-11-18", "time": "20:10", "kind": "drink", "place": "너른포차", "food": "파전", "people": ["박세찬"], "drank": True, "drinks": [{"kind": "막걸리", "amount": "한 병"}, {"kind": "소주", "amount": "반병"}]}
    t.check("고친 칸과 그대로 둔 칸을 모두 보내고, 뺀 사진을 보낸다", sent("edit") == [wanted] and [one["photo"] for one in sent("detach")] == ["p11"] and lines()[2] == ["너른포차 파전", "11/18 20:10", "박세찬"], (sent("edit"), lines()[2]))

    # 짐작한 식사는 바꾼 것이 없어도 저장하면 확인한 식사가 된다.
    part.locator(".asset-item").nth(1).click()
    t.check("짐작한 식사의 상자에는 추정이 있다", "추정" in sheet.locator("h3").inner_text() and group("drank") == [] and group("alone") == [])
    save.click()
    sheet.wait_for(state="detached")
    capture.settle(page)
    t.check("짐작이 맞으면 그대로 저장한다", (sent("edit")[-1]["people"], sent("edit")[-1]["drank"]) == (None, None) and lines()[1] == ["너른국수 비빔국수", "11/19 12:10"], (sent("edit")[-1], lines()[1]))

    # 새로 적는다. 둘째 사진만 답을 받지 못한다.
    page.locator(".meal-head .write").click()
    t.check("종류를 고르기 전에는 저장할 수 없고, 술의 종류는 마셨을 때만 보인다", save.is_disabled() and sheet.locator(".chip b").first.inner_text() == "11/19" and not sheet.locator(".spirits").is_visible() and sheet.locator(".remove").count() == 0)
    t.shot(page, "meal-new-390")
    sheet.locator(".kinds button", has_text="집밥").click()
    sheet.locator(".alone button").click()
    sheet.locator(".drank button", has_text="안 마심").click()
    field("food").fill("된장국")
    sheet.locator('[type="file"]').set_input_files([picture((800, 600)), picture((640, 480))])
    page.wait_for_function("document.querySelectorAll('.meal-sheet .photo').length === 2")
    count = [0]
    def second(route):
        if (route.request.post_data_json or {}).get("do") != "attach":
            return route.fallback()
        count[0] += 1
        return route.fulfill(status=504, body="", headers=capture.JSON_HEAD) if count[0] == 2 else route.fallback()
    context.route(f"{capture.HOME_URL}/act", second)
    save.click()
    page.wait_for_function("document.querySelector('.meal-sheet [role=status]').textContent.includes('보내지 못했어요')")
    save.click()
    sheet.wait_for(state="detached")
    capture.settle(page)
    added, photos = sent("add"), sent("attach")
    values = {name: value for name, value in added[0].items() if name not in ("action", "do", "id")}
    t.check("새 식사는 한 번 더하고, 다시 저장하면 남은 사진만 보낸다", len(added) == 1 and values == {"day": fixtures.TODAY, "time": "", "kind": "home", "place": "", "food": "된장국", "people": [], "drank": False, "drinks": []} and count == [3] and len(photos) == 2 and {one["id"] for one in photos} == {added[0]["id"]}, (values, count, len(photos)))
    t.check("적은 식사가 목록에 있다", lines()[0] == ["된장국", "11/19", "혼자"], lines()[0])

    part.locator(".asset-item").first.click()
    field("people").fill(", ".join(f"사람{n}" for n in range(11)))
    save.click()
    t.check("사람이 열 명을 넘으면 보내지 않고 알린다", state.inner_text() == "사람은 10명까지, 이름은 20자까지 적을 수 있어요." and len(sent("edit")) == 2 and group("alone") == [], state.inner_text())
    sheet.locator(".remove").click()
    t.check("지우기 전에 한 번 묻는다", "이 식사를 지울까요?" in ask.inner_text() and "사진 2장도" in ask.inner_text() and not sent("remove"), ask.inner_text())
    ask.locator(".yes").click()
    sheet.wait_for(state="detached")
    capture.settle(page)
    t.check("지운 식사는 목록에 없다", len(sent("remove")) == 1 and lines()[0][0] == "솔밭식당", lines()[0])
    memory = stored(page)
    t.check("식사와 사람, 사진은 기기와 주소에 남지 않는다", not any(word in memory + page.url for word in ("솔밭식당", "김하나", "된장국", "너른포차", "막걸리", "base64")), memory[:200])
    context.close()

    # 값이 길고 많아도 상자가 360px 화면 안에 있고, 자판이 올라오면 적는 칸만 줄어든다.
    server, context, page = t.open(width=360, setup=tight)
    capture.turn(page, "라이프")
    page.evaluate("document.querySelector('.meal-head').scrollIntoView()")
    t.shot(page, "meals-tight-360")
    high = page.locator(".meals time").evaluate_all("(list) => list.map((n) => Math.round(n.getBoundingClientRect().height))")
    t.check("날짜와 시각은 접히지 않는다", len(set(high)) == 1, high)
    page.locator(".meals [data-meal]").nth(2).click()
    capture.settle(page)
    sheet = page.locator(".meal-sheet")
    out = "(high) => [...document.querySelectorAll('.meal-sheet .card, .meal-sheet :is(h3, .facts, .facts > *, .pours *, .tabs button, .photos, .act)')].filter((n) => n.getClientRects().length).map((n) => [n.className || n.tagName, n.getBoundingClientRect(), !!n.closest('.facts > *')]).filter(([, at, inner]) => at.left < 0 || at.right > 360 || !inner && (at.top < 0 || at.bottom > high)).map(([name]) => name)"
    t.check("긴 값과 사진이 많아도 상자가 화면 안에 있다", not page.evaluate(out, 800), page.evaluate(out, 800))
    t.check("술이 다섯 가지면 더 고를 수 없다", sheet.locator(".spirits button:not(.on):enabled").count() == 0)
    t.shot(page, "meal-tight-360")
    page.evaluate("Object.defineProperty(visualViewport, 'height', { value: 330, configurable: true }); visualViewport.dispatchEvent(new Event('resize'))")
    ends = page.evaluate("['h3', '.facts', '.act'].map((name) => { const at = document.querySelector('.meal-sheet ' + name).getBoundingClientRect(); return [at.top, at.bottom, at.height]; })")
    t.check("자판이 올라오면 사진을 감추고 제목, 적는 칸, 단추를 보인다", all(top >= 0 and bottom <= 330 for top, bottom, _ in ends) and all(a[1] <= b[0] for a, b in zip(ends, ends[1:])) and ends[1][2] >= 120 and not sheet.locator(".photos").is_visible(), ends)
    t.shot(page, "meal-keyboard-360")
    context.close()

    server, context, page = t.open(setup=lambda server: server.home["life"].update(meals=fixtures.life_empty()["meals"]))
    t.check("식사 기록이 없으면 홈의 술 칸은 기록 없음", page.locator(".home-life .tile strong").last.inner_text() == "기록 없음")
    capture.turn(page, "라이프")
    t.check("식사 기록이 없으면 빈 상태 한 줄과 적는 단추만 있다", page.locator(".meals").inner_text().strip() == "아직 기록이 없어요" and page.locator(".meal-head .write").is_visible(), page.locator(".meals").inner_text())
    page.evaluate("document.querySelector('.meal-head').scrollIntoView()")
    t.shot(page, "meals-none-390")
    context.close()


# 사람 상자의 넘침과 접힘. 만난 날과 약속은 여러 줄로 쓸 수 있다.
PERSON = SHEET.replace(".schedule-sheet .card", ".person-sheet .card").replace("small, button, p, h3", "small, button, h3")


def people(t: Bench) -> None:
    """라이프 페이지의 사람 절과 사람 상자, 홈의 가까운 생일이나 약속, 일정의 나갈 시각."""
    has = lambda server: fixtures.home_people(server.home)
    server, context, page = t.open()
    capture.turn(page, "라이프")
    t.check("`people`이 없는 홈 값에는 사람 절과 홈의 칸, 나갈 시각이 없다", page.locator(".people, .people-head, .home-life .near, .leave").count() == 0 and page.locator(".home-life .tile").count() == 3)
    context.close()

    # 홈.
    server, context, page = t.open(setup=has)
    tile = page.locator(".home-life .tile").last
    t.check("홈에 가장 가까운 생일 한 칸", page.locator(".home-life .tile").count() == 4 and [line for line in tile.inner_text().split("\n") if line] == ["가까운 생일", "4일 뒤", "최세나", "11/23"], tile.inner_text())
    page.evaluate("document.querySelector('.home-life').scrollIntoView({ block: 'center' })")
    t.shot(page, "people-home-390")
    t.check("이미 시작한 일정의 나갈 시각은 보이지 않는다", page.locator(".leave").count() == 0 and page.locator(".home-day .task", has_text="저녁 모임").count() == 1)
    page.locator('.home [data-day="2026-11-20"]').click()
    leave = page.locator(".home-day .leave")
    t.check("나갈 시각과 걸리는 시간을 쓰고, 나갈 날이 다르면 전날을 붙인다", leave.all_inner_texts() == ["전날 23:50에 출발해요 (대중교통 20분)", "13:25에 출발해요 (대중교통 1시간 25분)"], leave.all_inner_texts())
    t.check("나갈 시각은 그 일정 바로 아래에 있다", leave.evaluate_all("(list) => list.map((n) => n.previousElementSibling.querySelector('strong').textContent)") == ["밤 기차", "진료"])
    page.evaluate("scroller.scrollTo(0, document.querySelector('.home-day').getBoundingClientRect().top + scroller.scrollTop - 90)")
    t.shot(page, "people-leave-390")
    page.evaluate("Telegram.WebApp.openLink = (url) => { window.opened = url; }")
    leave.last.click()
    t.check("누르면 텔레그램이 카카오맵 주소를 연다", page.evaluate("window.opened") == server.home["events"][-2]["leave"]["link"] and page.url.startswith(capture.APP) and page.locator(".help-card").count() == 0, page.evaluate("window.opened"))
    tile.click()
    capture.settle(page)
    t.check("칸을 누르면 라이프 페이지를 연다", page.locator("nav.jump button.on").inner_text().strip() == "라이프")

    # 사람 절.
    part, head, sheet, ask = page.locator(".people"), page.locator(".people-head .write"), page.locator(".person-sheet"), page.locator(".home-confirm")
    field, save, state = (lambda name: sheet.locator(f'[name="{name}"]')), sheet.locator(".send"), sheet.locator("[role=status]")
    lines = lambda: [[line for line in text.split("\n") if line] for text in part.locator(".asset-item").all_inner_texts()]
    row = lambda name: part.locator(".asset-item", has_text=name)
    acts = lambda: [{name: value for name, value in body.items() if name != "action"} for path, body in server.home_asked if path == "/act" and body["action"] == "person"]
    on = lambda: sheet.locator("[data-every].on").all_inner_texts()
    found = lambda: [[line for line in text.split("\n") if line] for text in sheet.locator(".found button").all_inner_texts()]
    heads = [text.split("\n")[0] for text in page.locator(".page.life h2").all_inner_texts()]
    t.check("사람 절은 식사와 술 다음이다", [head for head in heads if head][-2:] == ["식사와 술", "사람"], heads)
    first = [["박두리", "오랜만", "10/04에 만났어요 (46일 전)"], ["오가람", "오랜만", "2025/12/27에 만났어요 (327일 전)"], ["최세나", "11/19에 만났어요 (오늘)", "4일 뒤", "생일 11/23"],
             ["김하나", "11/16에 만났어요 (3일 전)", "9일 뒤", "약속 11/28 18:00"], ["정다온", "아직 만난 기록이 없어요"]]
    t.check("오래 만나지 못한 사람, 날짜가 가까운 사람의 차례로 다섯 명을 보인다", lines() == first, lines())
    page.evaluate("document.querySelector('.people-head').scrollIntoView()")
    t.shot(page, "people-390")
    part.locator(".more").click()
    t.check("더 보기를 누르면 나머지 사람을 보인다", len(lines()) == 6 and lines()[5] == ["한누리", "11/18에 만났어요 (어제)"] and part.locator(".more").count() == 0, lines()[5:])

    # 상자에서 보고 고친다.
    def fits(name):
        bad = page.evaluate(PERSON)
        t.check(f"{name} 상자에 넘침과 접힘이 없다", not bad, bad)
        t.shot(page, f"people-{name}")
    def done():
        save.click()
        sheet.wait_for(state="detached")
        capture.settle(page)
    row("김하나").click()
    chips = lambda: [text for text in sheet.locator(".chip b").evaluate_all("(list) => list.filter((n) => n.offsetHeight).map((n) => n.textContent)")]
    facts = [" ".join(text.split()) for text in sheet.locator(".line", has=page.locator("p")).all_inner_texts()]
    t.check("상자는 만난 날 세 번과 약속, 적어 둔 값을 보인다", facts == ["만난 날 11/16 (3일 전), 10/11, 08/02", "약속 11/28 18:00 저녁 하나(김하나)"] and [field(name).input_value() for name in ("name", "nicks", "relation")] == ["김하나", "하나", "대학 동기"] and chips() == ["12월", "3일"] and on() == ["두 달"], (facts, chips(), on()))
    fits("sheet-390")
    t.plain(page, ".person-sheet")
    page.mouse.click(5, 5)
    t.check("바꾼 것이 없으면 묻지 않고 닫는다", sheet.count() == 0 and ask.count() == 0 and not acts())
    row("김하나").click()
    field("relation").fill("동네 친구")
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page)
    page.mouse.click(5, 5)
    t.check("저장하지 않은 값이 있으면 닫기 전에 묻고, 새 값을 받아도 적던 값이 남는다", "저장하지 않고 닫을까요?" in ask.inner_text() and field("relation").input_value() == "동네 친구")
    ask.locator(".no").click()
    field("nicks").fill("하나, 하나둘")
    sheet.locator("[data-every]", has_text="안 정함").click()
    field("month").select_option("")
    t.check("생일을 비우면 날을 고르는 칸이 없다", chips() == ["없음"], chips())
    done()
    t.check("바꾼 칸만 보낸다", acts() == [{"do": "edit", "id": 1, "nicks": ["하나", "하나둘"], "relation": "동네 친구", "every": None, "birthday": ""}], acts())
    row("정다온").click()
    field("month").select_option("02")
    field("date").select_option("29")
    t.check("2월 29일까지 고를 수 있다", chips() == ["2월", "29일"] and field("date").locator("option").count() == 29 and "아직 기록이 없어요" in sheet.inner_text(), chips())
    field("month").select_option("04")
    field("date").select_option("30")
    field("month").select_option("02")
    t.check("그 달에 없는 날은 고를 수 없다", chips() == ["2월", "1일"], chips())
    field("nicks").fill("가 람, 하 나")
    t.check("다른 사람의 이름이나 별명이면 이유를 쓰고 저장하지 않는다", state.inner_text() == "이미 챙기는 사람의 이름이에요." and save.is_disabled(), state.inner_text())
    field("nicks").fill("다온" * 21)
    t.check("별명이 40자를 넘으면 저장하지 않는다", state.inner_text() == "별명은 40자까지 적을 수 있어요." and save.is_disabled(), state.inner_text())
    field("nicks").fill("")
    field("name").fill(" ")
    t.check("이름을 비우면 저장하지 않는다", save.is_disabled())
    field("name").fill("정다온")
    done()
    t.check("생일은 MM-DD로 보낸다", acts()[-1] == {"do": "edit", "id": 4, "birthday": "02-01"}, acts()[-1])

    # 카카오톡 친구를 찾아 더한다.
    head.click()
    everyone = [["윤마루", "11/14에 만났어요"], ["서아라"], ["정네오 시험회사", "생일 05/01"], ["강다섯", "생일 02/29"], ["하나로"]]
    t.check("만난 적 있는 사람과 카카오톡 친구에서 고른다", found() == everyone and sheet.locator("mark").all_inner_texts() == ["만난 적 있는 사람", "카카오톡 친구"] and not save.is_visible(), found())
    fits("find-390")
    field("find").fill("정네")
    t.check("이름의 일부로 찾는다", found() == [["정네", "이 이름으로 더하기"], everyone[2]], found())
    field("find").fill("정네ㅇ")
    t.check("쓰는 중인 자음이 있어도 찾던 사람이 남는다", found()[1:] == [everyone[2]], found())
    field("find").fill("하 나")
    t.check("이미 챙기는 사람은 고를 수 없다", found()[0] == ["하 나", "이미 챙기는 사람이에요"] and sheet.locator(".found button").first.is_disabled() and found()[1:] == [["하나로"]], found())
    field("find").fill("네오")
    sheet.locator("[data-friend]").click()
    t.check("고른 친구의 이름과 생일을 채운다", field("name").input_value() == "정네오 시험회사" and chips() == ["5월", "1일"] and on() == ["안 정함"] and sheet.locator(".act button").all_inner_texts() == ["저장"], chips())
    field("name").fill("정네오")
    sheet.locator("[data-every]", has_text="석 달").click()
    fits("add-390")
    done()
    t.check("친구의 번호와 이름, 채운 칸만 보낸다", acts()[-1] == {"do": "add", "friend": "f00000000000", "name": "정네오", "every": 90} and row("정네오").count() == 1, (acts()[-1], lines()))
    head.click()
    sheet.locator("[data-friend]", has_text="강다섯").click()
    field("month").select_option("")
    done()
    t.check("친구의 생일을 지우면 빈 생일을 보낸다", acts()[-1] == {"do": "add", "friend": "f00000000001", "name": "강다섯", "birthday": ""}, acts()[-1])

    # 만난 적 있는 사람과 적은 이름.
    head.click()
    sheet.locator("[data-other]", has_text="서아라").click()
    t.check("만난 적 있는 사람의 이름은 바꾸지 않는다", field("name").evaluate("(node) => node.readOnly") and field("name").input_value() == "서아라")
    sheet.locator(".wipe").click()
    t.check("다른 사람을 다시 고를 수 있다", len(found()) == 3 and not sheet.locator(".facts").is_visible(), found())
    sheet.locator("[data-other]", has_text="윤마루").click()
    done()
    t.check("만난 적 있는 사람을 챙긴다", acts()[-1] == {"do": "add", "name": "윤마루"} and row("윤마루").count() == 1, (acts()[-1], lines()))
    head.click()
    field("find").fill("  새 사람 ")
    sheet.locator("[data-typed]").click()
    field("nicks").fill("새, 사람")
    done()
    t.check("적은 이름으로 더한다", acts()[-1] == {"do": "add", "name": "새 사람", "nicks": ["새", "사람"]}, acts()[-1])

    # 챙기지 않기와 지우기.
    row("한누리").click()
    sheet.locator(".rest").click()
    sheet.wait_for(state="detached")
    capture.settle(page, 300)
    t.check("챙기지 않으면 목록에서 빠지고, 다시 고를 수 있다고 알린다", acts()[-1] == {"do": "care", "id": 6, "care": False} and row("한누리").count() == 0 and page.locator(".toast").last.inner_text() == "더하기 단추에서 다시 고를 수 있어요", acts()[-1])
    row("박두리").click()
    sheet.locator(".remove").click()
    t.check("지우기 전에 한 번 묻는다", "이 사람을 지울까요?" in ask.inner_text() and acts()[-1]["do"] == "care", ask.inner_text())
    t.shot(page, "people-remove-390")
    ask.locator(".yes").click()
    sheet.wait_for(state="detached")
    capture.settle(page)
    t.check("지운 사람은 목록에 없다", acts()[-1] == {"do": "remove", "id": 2} and row("박두리").count() == 0, acts()[-1])
    memory = stored(page)
    t.check("사람과 친구, 생일은 기기와 주소에 남지 않는다", not any(word in memory + page.url for word in ("김하나", "정네오", "윤마루", "12-03", "대학 동기", "kakao")), memory[:200])
    context.close()

    # 적지 못한 요청.
    server, context, page = t.open(setup=has)
    capture.turn(page, "라이프")
    part, sheet, ask = page.locator(".people"), page.locator(".person-sheet"), page.locator(".home-confirm")
    save, state = sheet.locator(".send"), sheet.locator("[role=status]")
    page.locator(".people-head .write").click()
    sheet.locator("[name=find]").fill("새 사람")
    sheet.locator("[data-typed]").click()
    save.click()
    sheet.wait_for(state="detached")
    capture.settle(page, 300)
    t.check("더한 사람이 더 보기 아래에 있으면 저장한 사실을 알린다", page.locator(".toast").last.inner_text() == "저장했어요" and "새 사람" not in part.inner_text(), part.inner_text())
    before, held = part.inner_html(), []
    context.route(f"{capture.HOME_URL}/act", lambda route: held.append(route))
    def answer(button, status):
        button.click()
        page.wait_for_timeout(200)
        locked = save.is_disabled()
        held[-1].fulfill(status=status, body='{"error": "name taken"}', headers=capture.JSON_HEAD)
        capture.settle(page, 300)
        return locked
    part.locator(".asset-item", has_text="김하나").click()
    sheet.locator("[name=name]").fill("김새로")
    for status, why in ((503, "저장하지 못했어요. 다시 눌러 주세요."), (400, "이 이름이나 별명으로는 저장할 수 없어요.")):
        locked = answer(save, status)
        t.check(f"{status}: 화면은 누르기 전 그대로이고, 상자에 적던 값과 이유가 남는다", locked and part.inner_html() == before and state.inner_text() == why and sheet.locator("[name=name]").input_value() == "김새로" and save.is_enabled(), state.inner_text())
    t.shot(page, "people-refused-390")
    answer(sheet.locator(".rest"), 504)
    t.check("챙기지 않기를 적지 못하면 그대로 있다", part.inner_html() == before and sheet.count() == 1 and "저장하지 못했어요" in state.inner_text())
    sheet.locator(".remove").click()
    answer(ask.locator(".yes"), 504)
    t.check("지우지 못하면 사람이 남는다", part.inner_html() == before and state.inner_text() == "지우지 못했어요. 다시 눌러 주세요.", state.inner_text())
    server.home["life"]["people"]["list"].pop(0)
    answer(save, 404)
    t.check("404: 상자를 닫고 이유를 알리고 홈 값을 다시 받는다", sheet.count() == 0 and page.locator(".toast").last.inner_text() == "이미 지운 사람이에요." and "김하나" not in part.inner_text(), part.inner_text())
    page.locator(".people-head .write").click()
    sheet.locator("[data-friend]").first.click()
    answer(save, 404)
    t.check("없어진 친구면 다시 고르게 한다", sheet.count() == 0 and page.locator(".toast").last.inner_text() == "친구 목록이 바뀌었어요. 다시 골라 주세요.")
    context.close()

    # 사람도 친구도 없으면 바로 이름을 적는다. 건강 기록이 없어도 사람 절은 있다.
    def bare(server):
        server.home["life"] = fixtures.life_empty()
        has(server)
        server.home["life"]["people"] = {"list": [], "others": [], "friends": [], "near": None}
    server, context, page = t.open(setup=bare)
    page.wait_for_selector(".home-life .tile")
    t.check("가까운 생일이나 약속이 없으면 홈에 칸이 없다", page.locator(".home-life .tile").count() == 1 and page.locator(".home-life .near").count() == 0, page.locator(".home-life").inner_html())
    capture.turn(page, "라이프")
    t.check("챙기는 사람이 없으면 한 줄과 더하기 단추만 있다", page.locator(".people").inner_text().strip() == "아직 챙기는 사람이 없어요" and page.locator(".people-head .write").is_visible(), page.locator(".people").inner_text())
    t.shot(page, "people-none-390")
    page.locator(".people-head .write").click()
    sheet = page.locator(".person-sheet")
    t.check("친구를 읽지 못했으면 바로 이름을 적는다", sheet.locator("[name=name]").is_visible() and not sheet.locator(".find").is_visible() and not sheet.locator(".wipe").is_visible() and sheet.locator(".send").is_disabled())
    t.shot(page, "people-typed-390")
    sheet.locator("[name=name]").fill("정다온")
    sheet.locator(".send").click()
    sheet.wait_for(state="detached")
    capture.settle(page)
    t.check("더한 사람이 목록에 있다", page.locator(".people .asset-item").count() == 1 and ("/act", {"action": "person", "do": "add", "name": "정다온"}) in server.home_asked, server.home_asked)
    context.close()

    # 홈을 열어 둔 동안 일정이 시작하면 나갈 시각이 사라진다.
    begins = fixtures.NOW + dt.timedelta(minutes=35)
    server, context, page = t.open(setup=has, clock=begins - dt.timedelta(minutes=2))
    page.wait_for_selector(".home-day .leave")
    page.clock.pause_at(begins - dt.timedelta(minutes=1))
    count = [page.locator(".home-day .leave").count()]
    page.clock.run_for(70000)
    count.append(page.locator(".home-day .leave").count())
    t.check("일정이 시작하면 나갈 시각이 사라진다", count == [2, 1], count)
    context.close()

    # 좁은 화면과 긴 값, 자판이 올라온 화면.
    for width in (360, 390):
        server, context, page = t.open(width=width, setup=tight)
        sheet = page.locator(".person-sheet")
        bad = page.evaluate(LAYOUT)
        t.check(f"{width}px 홈에 넘침·접힘·잘림이 없다", not bad, bad)
        page.evaluate("document.querySelector('.home-life').scrollIntoView({ block: 'center' })")
        t.shot(page, f"people-tight-home-{width}")
        page.locator('.home [data-day="2026-11-20"]').click()
        bad = page.evaluate(LAYOUT)
        t.check(f"{width}px 나갈 시각에 넘침·접힘·잘림이 없다", not bad, bad)
        page.evaluate("scroller.scrollTo(0, document.querySelector('.home-day').getBoundingClientRect().top + scroller.scrollTop - 90)")
        t.shot(page, f"people-tight-leave-{width}")
        capture.turn(page, "라이프")
        page.locator(".people .more").click()
        bad = page.evaluate(LAYOUT)
        t.check(f"{width}px 라이프에 넘침·접힘·잘림이 없다", not bad, bad)
        page.evaluate("document.querySelector('.people-head').scrollIntoView()")
        t.shot(page, f"people-tight-{width}")
        short = "Object.defineProperty(visualViewport, 'height', { value: %d, configurable: true }); visualViewport.dispatchEvent(new Event('resize'))"
        def shown(*names):
            ends = page.evaluate("(names) => names.map((name) => { const at = document.querySelector('.person-sheet ' + name).getBoundingClientRect(); return [at.top, at.bottom]; })", names)
            t.check(f"{width}px에서 자판이 올라와도 {', '.join(names)}이 보인다", all(top >= 0 and bottom <= 330 for top, bottom in ends) and all(a[1] <= b[0] for a, b in zip(ends, ends[1:])), ends)
        page.locator(".people .asset-item", has_text="이름이아주길어서").click()
        t.check(f"{width}px 목록에 없는 간격도 단추로 보인다", sheet.locator("[data-every].on").inner_text() == "1234일")
        fits(f"tight-sheet-{width}")
        sheet.locator("[name=relation]").focus()
        page.evaluate(short % 330)
        shown("h3", "[name=relation]", ".send")
        t.shot(page, f"people-keyboard-{width}")
        page.evaluate(short % 800)
        page.mouse.click(5, 5)
        page.locator(".people-head .write").click()
        t.check(f"{width}px 친구가 백 명이 넘어도 상자가 화면 안에 있다", sheet.locator(".found button").count() == 135 and sheet.locator(".card").bounding_box()["height"] <= 752, sheet.locator(".card").bounding_box())
        fits(f"tight-find-{width}")
        sheet.locator("[name=find]").fill("친구 12")
        sheet.locator("[name=find]").focus()
        page.evaluate(short % 330)
        shown("h3", "[name=find]", ".found button:nth-of-type(2)")
        t.shot(page, f"people-find-keyboard-{width}")
        context.close()


# 보이는 갈래의 단추와 그 장에서 고른 지표.
PICKED = """(() => { const box = document.querySelector('.life-body'), on = box.querySelector('.tabs .on'), i = [...on.parentNode.children].indexOf(on), part = box.querySelectorAll('.life-part')[i];
  return [on.firstChild.textContent, part.querySelector('.measures .on span')?.textContent ?? part.querySelector('mark').textContent]; })()"""


def advised(server) -> None:
    server.home["life"]["body"]["doctor"] = "여러 날 평소를 크게 벗어난 지표가 있어요: 쉴 때 심박수. 이 기록을 들고 병원에서 확인해 보세요."


def untold(server) -> None:
    """글을 쓴 지 오래돼 판정만 있는 홈 값."""
    server.home["life"]["body"] |= {"at": "", "lead": "", "text": "", "todo": []}


def moving(t: Bench) -> None:
    """라이프 페이지의 운동 절과 운동 상세 화면."""
    server, context, page = t.open()
    capture.turn(page, "라이프")
    box = page.locator(".life-moves")
    box.scroll_into_view_if_needed()
    t.check("운동 절은 활동과 운동 시간을 단추로 나눈다", box.locator(".tabs button").all_inner_texts() == ["활동", "운동 시간"] and box.locator(".tabs .on").inner_text() == "활동")
    said = lambda: [line for line in page.locator(".life-part:has(.rings)").inner_text().split("\n") if line.strip()]
    t.check("활동은 세 가지 값과 목표를 쓴다", said()[:8] == ["386kcal", "11/19", "움직이기", "386 / 500kcal", "운동하기", "35 / 30분", "일어서기", "7 / 12시간"] and page.locator(".rings circle").count() == 6, said())
    t.shot(page, "life-rings-390")
    chart = page.locator(".active svg").bounding_box()
    page.mouse.click(chart["x"] + (42 + 9 * 22.5) / 350 * chart["width"], chart["y"] + chart["height"] / 2)
    t.check("막대를 누르면 그날의 활동을 보인다", said()[:2] == ["560kcal", "11/15"] and [bar[3] for bar in page.evaluate(FIGURE, "active")["bars"]].index("1") == 8, said())
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page, 600)
    t.check("새 값을 받아도 고른 날이 그대로다", said()[:2] == ["560kcal", "11/15"], said())
    box.locator(".tabs button", has_text="운동 시간").click()
    capture.settle(page, 600)
    t.shot(page, "life-moves-390")

    page.locator(".records .asset-item").first.evaluate("(row) => scroller.scrollBy(0, row.getBoundingClientRect().top - 300)")
    y = page.evaluate("scroller.scrollTop")
    page.locator(".records .asset-item").first.click()
    capture.settle(page)
    facts = page.locator(".facts > div").all_inner_texts()
    t.check("기록을 누르면 운동 상세 화면을 연다", "workout=w0" in page.url and page.locator(".workout > h3").inner_text() == "러닝" and page.locator(".workout .when").inner_text() == "11/18 07:12 ~ 07:44", page.url)
    t.check("아는 값을 모두 쓴다", [fact.replace("\n", " ") for fact in facts] == ["운동 시간 32분", "거리 5.2km", "1km 평균 6분 09초", "움직여 쓴 열량 310kcal", "평균 심박수 148회/분", "최고 심박수 181회/분", "오른 높이 12m", "1분에 걸음 168걸음", "노력도 7 / 10", "기온 9°C", "습도 62%"], facts)
    zones = [" ".join(text.split()) for text in page.locator(".zones:not(.splits) > div").all_inner_texts()]
    t.check("심박수 영역은 높은 쪽부터 범위와 시간을 쓴다", zones == ["영역 5 175 이상 4분", "영역 4 162~174 9분", "영역 3 149~161 9분", "영역 2 136~148 5분", "영역 1 135 이하 6분"], zones)
    splits = [" ".join(text.split()) for text in page.locator(".splits > div").all_inner_texts()]
    t.check("구간은 1km에 걸린 시간과 심박수를 쓰고, 마지막 구간은 거리를 쓴다", len(splits) == 6 and splits[0] == "1km 139회/분 6분 21초" and splits[-1] == "0.2km 5분 50초", splits)
    t.check("심박수와 구간, 경로 절이 있다", page.locator(".workout h2").all_inner_texts() == ["심박수", "구간", "경로"] and page.locator(".beats path").count() == 1 and page.locator(".route polyline").count() == 1 and "31회/분" in page.locator(".drop").inner_text())
    t.shot(page, "workout-390", True)
    page.locator(".back").click()
    capture.settle(page)
    t.check("뒤로 가면 보던 자리의 라이프 페이지다", page.locator("nav.jump button.on").inner_text().strip() == "라이프" and abs(page.evaluate("scroller.scrollTop") - y) < 4 and page.locator(".life-moves .tabs .on").inner_text() == "운동 시간", (page.evaluate("scroller.scrollTop"), y))
    page.locator(".records .asset-item").nth(1).press("Enter")
    capture.settle(page)
    path = page.locator(".beats path").get_attribute("d")
    t.check("심박수를 모르는 분에서 선을 끊고, 기록이 없는 절은 두지 않는다", path.count("M") == 2 and page.locator(".workout h2").all_inner_texts() == ["심박수"] and page.locator(".drop").count() == 0, page.locator(".workout h2").all_inner_texts())
    page.locator(".back").click()
    capture.settle(page)
    page.locator(".records .asset-item").nth(3).click()
    capture.settle(page)
    t.check("값만 있는 운동은 값만 보인다", page.locator(".workout h2").count() == 0 and page.locator(".facts > div").count() == 3, page.locator(".workout").inner_text())
    memory = stored(page)
    t.check("기기에 운동 기록이 남지 않는다", not any(word in memory for word in ("러닝", "beats", "심박수")), memory[:200])
    server.home["life"]["move"]["ring"]["kcal"] = None
    page.goto(f"{capture.APP}?r={fixtures.BASE_KEY}&workout=w0", wait_until="networkidle")
    capture.settle(page)
    t.check("주소로 바로 열어도 그린다", page.locator(".splits > div").count() == 6)
    page.locator(".back").click()
    capture.settle(page)
    t.check("주소로 연 화면의 뒤로가기는 라이프 페이지를 연다", page.locator("nav.jump button.on").inner_text().strip() == "라이프", page.locator("nav.jump button.on").all_inner_texts())
    t.check("움직이기 목표를 모르면 그 링을 그리지 않는다", page.locator(".rings circle").count() == 4 and "386kcal" in page.locator(".rings").inner_text().replace("\n", ""), page.locator(".rings").inner_text())
    context.close()
    server, context, page = t.open(uid=2)
    page.goto(f"{capture.APP}?r={fixtures.BASE_KEY}&workout=w0", wait_until="networkidle")
    capture.settle(page)
    t.check("본인이 아니면 운동 상세 화면에 값이 없다", "본인 계정에서만" in page.locator(".workout").inner_text(), page.locator(".workout").inner_text())
    context.close()


def body(t: Bench) -> None:
    """라이프 페이지의 몸 상태 절."""
    server, context, page = t.open(has_touch=True)
    capture.turn(page, "라이프")
    part = lambda n: page.locator(".life-part").nth(n)
    where = lambda: page.evaluate("Math.round(document.querySelector('.life-body .track').scrollLeft / document.querySelector('.life-body .track').clientWidth)")
    heads = page.locator(".life > h2").all_inner_texts()
    t.check("몸 상태는 수면 위에 있다", heads == ["몸 상태", "수면", "운동", "식사와 술"], heads)
    text = page.locator(".page.life").inner_text().split("\n수면\n")[0]
    order = page.evaluate("[...document.querySelector('.page.life').children].slice(0, 6).map((n) => n.className || n.localName)")
    said = page.locator(".life > .brief").inner_text().split("\n")
    t.check("요약과 제안을 몸 상태 위의 카드에 한 번만 쓰고, 병원 안내와 기록이 모자란 지표는 쓰지 않는다", [line for line in said if line][:4] == ["라이프 요약", "11/19 10:03", server.home["life"]["body"]["lead"], server.home["life"]["body"]["text"]] and text.count("제안") == 1 and order == ["brief", "h2", "life-parts", "h2", "life-nights", "h2"] and page.locator(".life > .brief li").count() == 2 and "기록이 모자란" not in text and "유산소 체력" not in text, (order, text))
    bands = page.evaluate("[...document.querySelectorAll('.page.life > h2')].map((n) => getComputedStyle(n, '::before').display)")
    t.check("요약 카드와 몸 상태 사이에는 띠를 두지 않고, 나머지 절은 띠로 나눈다", bands == ["none", "block", "block", "block"], bands)
    t.check("판정한 지표가 있는 갈래를 단추로 나누고, 살펴볼 갈래에만 점을 찍는다", page.locator(".life-parts .tabs button").all_inner_texts() == ["심장", "호흡", "활동", "수면"]
            and page.locator(".life-parts .tabs button:has(i)").evaluate_all("(list) => list.map((n) => n.dataset.part)") == ["heart", "active"], page.locator(".life-parts .tabs").inner_text())
    t.check("갈래를 열면 살펴볼 지표를 골라 그림 하나로 보인다", page.evaluate(PICKED) == ["심장", "쉴 때 심박수"] and part(0).locator("svg").count() == 1, page.evaluate(PICKED))
    big = [line for line in part(0).locator(".metric").inner_text().split("\n") if line][:3]
    t.check("고른 지표의 최근 값과 평소 범위, 벗어난 방향을 쓴다", big == ["쉴 때 심박수", "64회/분", "평소 59~61회/분보다 높음"], big)
    lines = [[line for line in item.split("\n") if line] for item in part(0).locator(".measures button").all_inner_texts()]
    t.check("목록은 지표마다 최근 값을 쓰고, 평소와 다른 지표에만 상태를 쓴다", lines == [["심박 변이", "48ms"], ["걸을 때 심박수", "평소보다 낮음", "88회/분"], ["쉴 때 심박수", "평소보다 높음", "64회/분"]], lines)
    colors = part(0).locator(".measures small").evaluate_all("(list) => list.map((n) => getComputedStyle(n).color)")
    t.check("좋은 쪽으로 벗어난 지표에는 강조색을 쓰지 않는다", colors[2] == "rgb(255, 159, 10)" and colors[1] != colors[2], colors)
    drawn = page.evaluate("(() => { const svg = document.querySelector('.metric svg'); return [svg.querySelectorAll('circle').length, svg.querySelector('path').getAttribute('d').split('M').length - 1, [...svg.querySelectorAll('text')].map((n) => n.textContent)]; })()")
    t.check("그림은 기록이 없는 날에서 선을 끊고 날짜를 쓴다", drawn == [23, 4, ["10/23", "11/01", "11/10", "11/19"]], drawn)
    gap = page.evaluate("(() => { const box = document.querySelector('.life-part'); return Math.round(box.querySelector('.measures').getBoundingClientRect().top - box.querySelector('.metric svg').getBoundingClientRect().bottom); })()")
    t.check("그림과 목록 사이를 띄운다", gap >= 16, gap)
    t.shot(page, "body-390")
    page.locator('[data-metric="walking_heart_rate_average"]').click()
    t.check("목록에서 지표를 누르면 값과 그림이 그 지표로 바뀐다", page.evaluate(PICKED) == ["심장", "걸을 때 심박수"] and "88회/분" in part(0).locator(".metric").inner_text() and part(0).locator("svg").count() == 1, page.evaluate(PICKED))
    graph = part(0).locator("svg").bounding_box()
    finger(page, 330, graph["y"] + 40, -260)
    capture.settle(page, 700)
    t.check("그림을 왼쪽으로 밀면 다음 갈래로 넘어가고 탭은 그대로다", where() == 1 and page.evaluate(PICKED)[0] == "호흡" and page.locator("nav.jump button.on").inner_text().strip() == "라이프", (where(), page.evaluate(PICKED)))
    page.locator('[data-part="heart"]').click()
    capture.settle(page, 700)
    server.home["life"]["body"]["text"] = "새로 쓴 글이에요."
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    capture.settle(page)
    t.check("새 값을 받아도 고른 갈래와 지표는 그대로 있다", "새로 쓴 글이에요." in page.locator(".life > .brief").inner_text() and page.evaluate(PICKED) == ["심장", "걸을 때 심박수"], (page.locator(".life > .brief").inner_text(), page.evaluate(PICKED)))
    page.locator('[data-part="sleep"]').click()
    capture.settle(page, 700)
    t.check("다른 갈래를 열면 그 갈래의 앞선 지표를 고르고, 한 시간이 넘는 시간은 시간과 분으로 쓴다", page.evaluate(PICKED) == ["수면", "깊은 잠"] and "평소 48분~1시간 4분" in part(3).locator(".metric").inner_text()
            and "6시간 58분" in page.locator('[data-metric="minutes"]').inner_text(), part(3).inner_text())
    context.close()

    server, context, page = t.open(setup=untold)
    capture.turn(page, "라이프")
    t.check("글이 없으면 판정한 지표만 보인다", page.locator(".life > .brief").count() == 0 and page.locator(".life-parts .life-part").count() == 4, page.locator(".life-parts").inner_text())
    context.close()

    server, context, page = t.open(setup=advised)
    capture.turn(page, "라이프")
    order = page.evaluate("[...document.querySelector('.page.life').children].slice(0, 6).map((n) => n.className || n.localName)")
    t.check("병원 안내는 요약 바로 아래에 있다", order[:4] == ["brief", "trade gate", "h2", "life-parts"] and page.evaluate("getComputedStyle(document.querySelector('.page.life > h2'), '::before').display") == "none" and "병원에서 확인해 보세요." in page.locator(".life > .gate").inner_text(), order)
    context.close()

    server, context, page = t.open(setup=without("body"))
    capture.turn(page, "라이프")
    t.check("몸 상태 기록이 모두 모자라면 갈래를 두지 않는다", page.locator(".life-parts .life-part, .life-parts .tabs").count() == 0 and "기록이 모자란" not in page.locator(".page.life").inner_text(), page.locator(".life-parts").inner_text())
    context.close()


def fit(t: Bench, width: int, only: str) -> None:
    for name, setup in (("owner", None), ("tight", tight), ("busy", lambda server: setattr(server, "home", fixtures.home_busy()))):
        if name != only:
            continue
        server, context, page = t.open(width=width, setup=setup)
        for button in page.locator(".home .more").all()[::-1]:
            button.click()
        bad = page.evaluate(LAYOUT)
        polite = re.findall(r"[가-힣]+다(?=[.\n]|$)", page.evaluate("[...document.querySelector('.page.home').children].map((node) => node.innerText).join('\\n')"))
        t.check(f"{name} {width}px의 문장은 모두 해요체", not polite, polite)
        t.check(f"{name} {width}px에 넘침·접힘·잘림이 없다", not bad, bad)
        page.reload(wait_until="networkidle")
        capture.settle(page)
        t.shot(page, f"{name}-{width}", True)
        capture.turn(page, "목표")
        names_ = page.locator(".goals .name-tabs button")
        names_.first.click()
        capture.settle(page)
        for button in page.locator(".goal-board :is(.fold, .unfold)").all():
            button.click()
        page.locator("[data-past]").first.click()
        capture.settle(page)
        bad = page.evaluate(LAYOUT)
        t.check(f"{name} {width}px 목표의 전체 쪽에 넘침·접힘·잘림이 없다", not bad, bad)
        t.shot(page, f"{name}-goals-{width}", True)
        for n in range(1, names_.count()):
            names_.nth(n).click()
            capture.settle(page)
            card = page.locator(".goal-pages .slide").nth(n).locator("section")
            for key in card.locator(":is(.fold, .unfold)").evaluate_all("(list) => list.map((n) => n.dataset.open)"):
                card.locator(f'[data-open="{key}"]').click()
            for part in range(max(1, card.locator("[data-measure]").count())):
                if part:
                    card.locator("[data-measure]").nth(part).click()
                bad = page.evaluate(LAYOUT)
                t.check(f"{name} {width}px {names_.nth(n).inner_text()} 쪽의 지표 {part + 1}에 넘침·접힘·잘림이 없다", not bad, bad)
            t.shot(page, f"{name}-goal-{n}-{width}", True)
        if name != "busy":
            names_.nth(1).click()
            capture.settle(page)
            page.locator(".goal-pages .goal-docs [data-doc]").first.click()
            capture.settle(page)
        tabs = page.locator(".doc-page .name-tabs button")
        for n in range(tabs.count()):
            tabs.nth(n).click()
            capture.settle(page)
            for button in page.locator(".doc-page :is(.swap, button.cost)").all()[:1]:
                button.click()
            bad = page.evaluate(LAYOUT)
            t.check(f"{name} {width}px 문서 {n + 1}에 넘침·접힘·잘림이 없다", not bad, bad)
            t.shot(page, f"{name}-doc-{n + 1}-{width}", True)
        if name != "busy":
            page.locator("button.back").click()
            capture.settle(page)
            for id in (1, 3):
                names_.nth(names_.count() - (2 if id == 1 else 1)).click()
                capture.settle(page)
                page.locator(f'.shelf [data-item="{id}"]').click()
                capture.settle(page)
                for button in page.locator('.item-page [data-serve="1"], .item-page .step').all():
                    button.click()
                bad = page.evaluate(LAYOUT)
                t.check(f"{name} {width}px 모음의 항목 {id}에 넘침·접힘·잘림이 없다", not bad, bad)
                t.shot(page, f"{name}-item-{id}-{width}", True)
                page.locator("button.back").click()
                capture.settle(page)
        capture.turn(page, "라이프")
        bad = page.evaluate(LAYOUT)
        t.check(f"{name} {width}px 라이프 페이지에 넘침·접힘·잘림이 없다", not bad, bad)
        t.shot(page, f"{name}-life-{width}", True)
        for part in page.locator(".life-parts .tabs button").all()[1:]:
            part.click()
            bad = page.evaluate(LAYOUT)
            t.check(f"{name} {width}px 몸 상태의 {part.inner_text()} 갈래에 넘침·접힘·잘림이 없다", not bad, bad)
            t.shot(page, f"{name}-body-{part.get_attribute('data-part')}-{width}")
        capture.turn(page, "홈")
        offers(page)
        for button in page.locator(".offers .more").all():
            button.click()
        bad = page.evaluate(LAYOUT)
        t.check(f"{name} {width}px 제안 탭에 넘침·접힘·잘림이 없다", not bad, bad)
        t.shot(page, f"{name}-offers-{width}", True)
        page.locator("button.back").click()
        capture.settle(page)
        capture.turn(page, "자산")
        page.locator(".asset-more").click()
        for scope in ("나스닥", "바이오", "총자산"):
            scoped(page, scope)
            bad = page.evaluate(LAYOUT)
            t.check(f"{name} {width}px 자산의 {scope} 그림에 넘침·접힘·잘림이 없다", not bad, bad)
            t.shot(page, f"{name}-asset-{scope}-{width}", True)
        ledger(page)
        bad = page.evaluate(LAYOUT)
        t.check(f"{name} {width}px 거래 상세 내역 화면에 넘침·접힘·잘림이 없다", not bad, bad)
        t.shot(page, f"{name}-ledger-{width}", True)
        context.close()


# 텔레그램 밖에서 연 홈 화면 앱. 푸시를 받는 곳(`pushManager`)은 Chromium에 없으므로 흉내 낸다.
STANDALONE = """(() => { delete window.Telegram; Object.defineProperty(navigator, "standalone", { value: true });
  let held = null; const made = { endpoint: "https://web.push.apple.com/try", toJSON: () => ({ endpoint: made.endpoint, keys: { p256dh: "p", auth: "a" } }), unsubscribe: async () => { held = null; return true; } };
  window.pushManager = { getSubscription: async () => held, subscribe: async ({ applicationServerKey, userVisibleOnly }) => { window.__sub = [applicationServerKey.length, userVisibleOnly]; return (held = made); } };
  navigator.setAppBadge = async (count) => { window.__badge = count; };
  window.Notification = { requestPermission: async () => window.__deny ? "denied" : "granted" }; })();"""


# 받아 둔 서명을 하루가 지난 것으로 바꾼다.
YESTERDAY = "localStorage.setItem('pass', localStorage.getItem('pass').replace(/auth_date=[0-9]+/, 'auth_date=1000'))"


def passkey(context, page, **more):
    """Face ID를 대신하는 가상 인증 장치를 단다. `more`는 장치에 더할 기능이다."""
    page.set_default_timeout(10000)
    link = context.new_cdp_session(page)
    link.send("WebAuthn.enable")
    options = {"protocol": "ctap2", "transport": "internal", "hasResidentKey": True, "hasUserVerification": True, "isUserVerified": True, "automaticPresenceSimulation": True} | more
    return link, link.send("WebAuthn.addVirtualAuthenticator", {"options": options})["authenticatorId"]


def device_key(t: Bench) -> None:
    """홈 화면 앱의 Face ID가 카드 열쇠를 내는지 확인하는 단추."""
    for more, lines in (({"ctap2Version": "ctap2_1", "hasPrf": True}, ("한 번 더 눌러", "두 번 모두 같은 열쇠")), ({}, ("만들지 못했어요",))):
        server, context, page = t.open(flag=False, script=STANDALONE)
        passkey(context, page, **more)
        server.device.code = "12345678"
        page.locator(".door:visible input").fill("1234 5678")
        with page.expect_navigation():
            page.locator(".door:visible .go").click()
        capture.settle(page)
        page.locator(".link-button").click()
        capture.settle(page)
        said, asked = page.locator(".card-key p"), len(server.device.asked)
        for text in lines:
            page.locator("[data-key]").click()
            t.check(f"카드 열쇠를 확인한다: {text}", soon(page, lambda: text in said.inner_text()), said.inner_text())
        t.check("카드 열쇠는 보내지도 기기에 남기지도 않는다", len(server.device.asked) == asked and set(page.evaluate("Object.keys(localStorage)")) - {"asset", "goals", "aim"} == {"pass", "joined"}, page.evaluate("Object.keys(localStorage)"))
        said.scroll_into_view_if_needed()
        t.shot(page, f"door-key-{len(lines)}")
        context.close()


def device(t: Bench) -> None:
    """홈 화면 앱의 등록, Face ID 로그인, 푸시 알림과 텔레그램에서 만드는 등록 코드."""
    server, context, page = t.open(flag=False, script=STANDALONE)
    server.home["alarms"] = [fixtures.alarm("a", "money", "잔고 부족", "모자라요.", "", "2026-11-19T08:00:00+09:00"), fixtures.alarm("b", "news", "종목 뉴스", "기사", "", "2026-11-19T07:00:00+09:00", read=True)]
    link, key = passkey(context, page)
    door = page.locator(".door:visible")
    t.check("로그인하지 않은 홈 화면 앱은 홈과 시장만 두고 홈에 등록 상자를 보인다", names(page) == ["홈", "시장"] and door.locator("input").is_visible() and not page.locator("#masthead.own").count(), names(page))
    t.check("로그인하기 전에는 홈 값과 계좌를 부르지 않는다", not server.home_asked and server.device.asked == ["challenge"], (server.home_asked, server.device.asked))
    go, field = door.locator(".go"), door.locator("input")
    # iOS가 자판을 내린 뒤 화면 높이를 상태 표시줄만큼 짧게 재는 것을 흉내 낸다.
    field.focus()
    page.evaluate("(() => { const full = innerHeight + 62; Object.defineProperty(screen, 'height', { get: () => full, configurable: true }); window.__drawn = []; new MutationObserver((all) => all.forEach(({ oldValue }) => window.__drawn.push(oldValue))).observe(document.body, { attributes: true, attributeFilter: ['style'], attributeOldValue: true }); scroller.scrollTo(0, 30); window.__y = scroller.scrollTop; })()")
    page.wait_for_timeout(600)
    still = page.evaluate("window.__drawn.length")
    field.blur()
    page.wait_for_timeout(600)
    seen = page.evaluate("[window.__drawn, document.body.style.display, scroller.scrollTop === window.__y]")
    t.check("자판이 내려간 뒤 화면 높이가 짧으면 본문을 다시 그려 높이를 새로 잰다", still == 0 and any("none" in (old or "") for old in seen[0]) and seen[1:] == ["", True], (still, seen))
    t.shot(page, "door-join-390")
    field.fill("1234 567")
    t.check("코드를 다 적어야 등록할 수 있다", go.is_disabled())
    server.device.code = "87654321"
    field.fill("1234 5678")
    go.click()
    page.wait_for_function("document.querySelector('.door .note').textContent")
    t.check("틀린 코드면 이유를 쓰고 다시 누를 수 있다", "코드가 다르거나" in door.locator(".note").inner_text() and go.is_enabled(), door.locator(".note").inner_text())
    server.device.code = "12345678"
    with page.expect_navigation():
        go.click()
    capture.settle(page)
    t.check("등록하면 본인 화면이 모두 열린다", names(page) == PAGES and page.locator("#masthead.own .alert-bell").count() == 1, names(page))
    t.check("기기에는 서명과 등록 여부만 남는다", set(page.evaluate("Object.keys(localStorage)")) - {"asset", "goals", "aim"} == {"pass", "joined"}, page.evaluate("Object.keys(localStorage)"))
    t.shot(page, "door-home-390")
    unread = sum(not one["read"] for one in server.home["alarms"])
    t.check("앱 아이콘의 뱃지에 읽지 않은 알림의 수를 쓴다", unread > 0 and page.evaluate("window.__badge") == unread, (unread, page.evaluate("window.__badge")))
    page.locator(".alert-bell").click()
    capture.settle(page)
    t.check("알림을 읽으면 뱃지를 지운다", soon(page, lambda: page.evaluate("window.__badge") == 0), page.evaluate("window.__badge"))
    page.locator(".alerts-page .tabline button").nth(2).click()
    capture.settle(page, 900)
    flip, trial = page.locator(".device .switch").first, page.locator(".device .plain")
    pushed = lambda: [body for path, body in server.home_asked if path == "/push"]
    t.check("푸시를 켜기 전에는 시험 알림을 보낼 수 없다", flip.get_attribute("aria-checked") == "false" and trial.is_disabled())
    page.evaluate("window.__deny = 1")
    flip.click()
    capture.settle(page, 300)
    t.check("알림을 허용하지 않으면 켜지 않고 방법을 쓴다", flip.get_attribute("aria-checked") == "false" and "설정 → 알림" in page.locator(".device .note").first.inner_text(), page.locator(".device .note").first.inner_text())
    page.evaluate("window.__deny = 0")
    flip.click()
    capture.settle(page, 300)
    t.check("켜면 받을 주소와 키를 맡긴다", flip.get_attribute("aria-checked") == "true" and pushed()[-1] == {"do": "add", "endpoint": "https://web.push.apple.com/try", "key": "p", "auth": "a"} and page.evaluate("window.__sub") == [65, True], pushed())
    trial.click()
    capture.settle(page, 300)
    t.check("시험 알림을 부탁한다", pushed()[-1] == {"do": "trial"} and page.locator(".device .note").first.inner_text() == "10초 뒤에 보내요.", pushed())
    t.shot(page, "door-push-390")
    flip.click()
    capture.settle(page, 300)
    t.check("끄면 주소를 지운다", flip.get_attribute("aria-checked") == "false" and pushed()[-1] == {"do": "remove", "endpoint": "https://web.push.apple.com/try"}, pushed())

    # 알림을 눌러 연 화면에서도 Face ID를 먼저 묻는다.
    old = "localStorage.setItem('pass', localStorage.getItem('pass').replace(/auth_date=\\d+/, 'auth_date=1000'))"
    link.send("WebAuthn.setUserVerified", {"authenticatorId": key, "isUserVerified": False})
    page.evaluate(YESTERDAY)
    server.home_asked.clear()
    page.goto(f"{capture.APP}?alerts=1", wait_until="networkidle")
    capture.settle(page)
    door = page.locator(".door:visible")
    t.check("하루가 지나면 알림 화면에도 로그인 상자를 두고 값을 부르지 않는다", door.locator(".go").inner_text() == "Face ID로 열기" and page.locator("#issue-bar").inner_text() == "알림" and not server.home_asked, server.home_asked)
    t.check("스스로 띄운 Face ID가 실패하면 이유를 쓰지 않는다", "enter" not in server.device.asked and door.locator(".note").inner_text() == "" and door.locator(".go").is_enabled(), server.device.asked)
    t.shot(page, "door-enter-390")
    door.locator(".go").click()
    page.wait_for_function("document.querySelector('.door .note').textContent")
    t.check("누른 Face ID가 실패하면 이유를 쓴다", "마치지 못했어요" in door.locator(".note").inner_text(), door.locator(".note").inner_text())
    link.send("WebAuthn.setUserVerified", {"authenticatorId": key, "isUserVerified": True})
    with page.expect_navigation():
        door.locator(".go").click()
    capture.settle(page)
    t.check("Face ID로 열면 보려던 알림 화면이 열린다", page.locator(".alerts-page .tabline button").count() == 3 and "alerts=1" in page.url, page.url)
    server.device.known.clear()
    page.evaluate(YESTERDAY)
    page.reload(wait_until="networkidle")
    capture.settle(page)
    page.locator(".door .go").click()
    page.wait_for_function("document.querySelector('.door .note').textContent")
    t.check("지운 기기는 로그인하지 못한다", "등록하지 않은 기기" in page.locator(".door .note").inner_text(), page.locator(".door .note").inner_text())
    page.locator(".door .turn").click()
    t.check("다시 등록할 수 있다", page.locator(".door input").is_visible())
    context.close()


def device_again(t: Bench) -> None:
    """열어 둔 채 하루가 지난 홈 화면 앱과, 텔레그램에서 만드는 등록 코드."""
    server, context, page = t.open(flag=False, script=STANDALONE)
    passkey(context, page)
    server.device.code = "12345678"
    page.locator(".door input").fill("12345678")
    with page.expect_navigation():
        page.locator(".door .go").click()
    capture.settle(page)
    page.evaluate(YESTERDAY)
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    page.wait_for_timeout(1500)
    capture.settle(page)
    t.check("돌아온 앱은 스스로 Face ID를 묻고 다시 연다", server.device.asked.count("enter") == 1 and names(page) == PAGES, (server.device.asked, names(page)))
    context.close()

    server, context, page = t.open()
    server.device.known["a" * 20] = "2026-11-18T09:05"
    page.locator(".alert-bell").click()
    capture.settle(page)
    page.locator(".alerts-page .tabline button").nth(2).click()
    capture.settle(page, 900)
    t.check("텔레그램에서는 등록 코드와 등록한 기기를 보인다", page.locator(".device .joined span").all_inner_texts() == ["11/18 09:05"] and page.locator(".device").first.locator(".switch").count() == 0, page.locator(".device").first.inner_text())
    page.locator("[data-code]").click()
    page.locator(".device .code:visible").wait_for()
    t.check("코드는 네 자리씩 띄어 쓴다", page.locator(".device .code b").inner_text() == "1234 5678" and "10분" in page.locator(".device .code").inner_text(), page.locator(".device .code").inner_text())
    capture.settle(page, 400)
    t.shot(page, "door-code-390")
    page.locator("[data-drop]").click()
    capture.settle(page, 300)
    t.check("등록한 기기를 지운다", not page.locator(".device .joined .row").count() and not server.device.known, server.device.known)
    context.close()


TESTS = {test.__name__: test for test in (pages, header, index_tint, assets, scopes, holdings, orders, failures, alerts, alert_ways, device, device_key, device_again, links, chat, chat_cards, chat_text, chat_side, side_out, chat_jobs, chat_now, chat_go, chat_back, chat_places, chat_dock, chat_photos, chat_stop, chat_maps, chat_fit, modal, hiding, calendar, month, weather, skies, drift, periods, spans, checks, briefing, goal_tags, schedule, notes, monthly, spending, charts, trades, plans, questions, reviews, memos, stale, busy, unread, switched, beat, goals, docs, docs_files, docs_made, shelves, frame, living, moving, eaten, meals, people, body)}
# 폭과 홈 값의 짝마다의 배치 시험. `layout360_tight`처럼 부른다.
TESTS |= {f"layout{width}_{name}": lambda t, width=width, name=name: fit(t, width, name) for width in (360, 390) for name in ("owner", "tight", "busy")}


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
