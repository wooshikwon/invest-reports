"""게시하기 전에 돌리는 시험 전체. 시험마다 따로 띄워 `--jobs`개씩 함께 돌리고, 실패한 시험은 끝에 하나씩 다시 돌린다.

    python3 tests/golden/all.py --news-data ~/repos/invest-reports-news --out ~/data/invest-reports/golden/all

시험마다의 출력은 `--out` 아래 `{시험}.txt`에 둔다. 걸린 시간은 `took.json`에 적어 두고, 다음에는 오래 걸린 시험부터 띄운다.
화면은 찍지 않는다. 다시 돌려도 실패한 시험만 `shots/`에 찍는다. 모두 통과하면 마지막 줄에 "모두 통과"를 쓴다.
`--news-data`는 `news.py`의 `--data`와 같다. 시험 이름을 주면 그 시험만 돌린다.
"""
import argparse
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import home
import runtime

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
# 시험 하나가 이 시간(초)을 넘기면 멈춘 것으로 보고 끝낸다.
LONGEST = 600


def command(name: str, out: Path, news_data: str, shots: bool) -> list:
    kind, _, screen = name.partition(":")
    if kind == "leak":
        return ["runtime.py", "leak", "--ref", str(ROOT), "--screen", screen]
    if kind == "news":
        return ["news.py", "--data", news_data, "--shots", str(out / "shots")]
    if kind == "roll":
        return ["roll.py", "--ref", str(ROOT)]
    if kind == "asset_tab":
        return ["asset_tab.py", "--shots", str(out / "shots")]
    return ["home.py", "--ref", str(ROOT), "--only", name, *(["--shots", str(out / "shots")] if shots else [])]


def run(name: str, out: Path, news_data: str, shots: bool = False) -> tuple:
    start, path = time.time(), out / f"{name.replace(':', '_')}.txt"
    with path.open("w") as file:
        try:
            code = subprocess.run([sys.executable, "-u", *command(name, out, news_data, shots)], cwd=HERE, stdout=file, stderr=subprocess.STDOUT, timeout=LONGEST).returncode
        except subprocess.TimeoutExpired:
            code = -1
    took = round(time.time() - start)
    print(f"{'통과' if code == 0 else '실패'} {name} {took}초", flush=True)
    return name, code == 0, took


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("names", nargs="*", help="돌릴 시험. 없으면 모두")
    parser.add_argument("--news-data", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    out, start = args.out.expanduser().resolve(), time.time()
    (out / "shots").mkdir(parents=True, exist_ok=True)
    record = out / "took.json"
    took = json.loads(record.read_text()) if record.exists() else {}
    names = args.names or ["news", "roll", "asset_tab", *(f"leak:{name}" for name in runtime.SCREENS), *home.TESTS]
    data = str(Path(args.news_data).expanduser().resolve())
    with ThreadPoolExecutor(args.jobs) as pool:
        done = list(pool.map(lambda name: run(name, out, data), sorted(names, key=lambda name: -took.get(name, 1000))))
    took.update({name: spent for name, _, spent in done})
    record.write_text(json.dumps(took, ensure_ascii=False, indent=0))
    again = [name for name, good, _ in done if not good]
    lost = [name for name in again if not run(name, out, data, shots=True)[1]]
    print(f"시험 {len(names)}개 {round(time.time() - start)}초. 다시 돌린 시험: {', '.join(again) or '없음'}")
    print(f"실패: {', '.join(lost)}" if lost else "모두 통과")
    return 1 if lost else 0


if __name__ == "__main__":
    sys.exit(main())
