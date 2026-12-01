import json

from myapp.core import convert_file


def test_convert_file_normalizes_headers(sample_csv):
    assert json.loads(convert_file(sample_csv)) == [{"first_name": "Ada", "age": "36"}]
