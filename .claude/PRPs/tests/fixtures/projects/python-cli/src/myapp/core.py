import csv
import json

from myapp.utils import normalize_key


def convert_file(path: str) -> str:
    with open(path, newline="") as handle:
        rows = [{normalize_key(key): value for key, value in row.items()} for row in csv.DictReader(handle)]
    return json.dumps(rows)
