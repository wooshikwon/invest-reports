"""card.py 시험. 저장소에 있는 지수마다의 가장 늦은 공개본으로 카드 그림을 찍는다."""
import sys
from pathlib import Path

import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import card  # noqa: E402


@pytest.mark.parametrize("index", ["nasdaq", "biotech"])
def test_shoots_price_card(index, tmp_path):
    key = max(path.name for path in (ROOT / "r").glob(f"????????-{index}"))
    out = tmp_path / "card.png"
    assert card.shoot(key, out) == []
    with Image.open(out) as picture:
        assert picture.width == 1050 and picture.height > 900
