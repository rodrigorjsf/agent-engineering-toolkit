import re

PLANTED_ROW = re.compile(r"^\| (V\d+) \|", re.M)
ARTIFACT_SECTION = re.compile(r"^### (skill|hook|rule|subagent) ", re.M)
RUBRIC_ROW = re.compile(r"^\| (skill|hook|rule|subagent) \| ([V0-9 ]+) \|$", re.M)


def planted_violations(text):
    found = {}
    sections = list(ARTIFACT_SECTION.finditer(text))
    for index, section in enumerate(sections):
        end = sections[index + 1].start() if index + 1 < len(sections) else len(text)
        found[section.group(1)] = PLANTED_ROW.findall(text[section.end():end])
    return found


def rubric_planted_ids(rubric_text, scenario_id):
    block = re.search(rf"Planted violations of scenario {re.escape(scenario_id)}, .*?\n\n(\|.*?)\n\n", rubric_text, re.S)
    return {kind: ids.split() for kind, ids in RUBRIC_ROW.findall(block.group(1))}
