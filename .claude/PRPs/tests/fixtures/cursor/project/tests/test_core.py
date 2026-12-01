from pathlib import Path

from myapp.core import count_words


def test_count_words(tmp_path: Path) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("one two three")
    assert count_words(sample) == 3
