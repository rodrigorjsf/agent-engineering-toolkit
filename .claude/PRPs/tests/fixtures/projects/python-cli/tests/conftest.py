import pytest


@pytest.fixture
def sample_csv(tmp_path):
    path = tmp_path / "sample.csv"
    path.write_text("First Name,Age\nAda,36\n")
    return str(path)
