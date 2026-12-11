import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_sec_sources import find, text_of  # noqa: E402


def test_text_drops_markup_and_scripts():
    page = "<p>Revenue&nbsp;was <b>$1,306</b> million</p><script>x=9</script>"
    assert text_of(page).split() == ["Revenue", "was", "$1,306", "million"]


def test_find_matches_whole_numbers_in_common_spellings():
    text = "Revenue of $1,306 million, up 70% from $768 million; margin 43.0%"
    assert "1,306" in find(text, "1306")
    assert "70%" in find(text, "70")
    assert "43.0%" in find(text, "43")
    assert find(text, "30") is None      # not inside 1,306
    assert find(text, "NA") is None
    assert "$1.3 billion" in find("orders of $1.3 billion", "1300")
