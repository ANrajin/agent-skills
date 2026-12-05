import argparse
import pathlib
import re
import sys

KEY_ROW = re.compile(r"^\|\s*\**`([A-Z][A-Z0-9]{1,5})`\**\s*\|(.*)$", re.M)
PATH = re.compile(r"`([^`]+\.[A-Za-z0-9]{1,8})`")
CITE = re.compile(r"`([A-Z][A-Z0-9]{1,5}):([^`]+)`")
RULE_ROW = re.compile(r"^\|\s*(BR-\d+)\s*\|", re.M)
RULE_REF = re.compile(r"BR-\d+")
FENCE = re.compile(r"^```.*?^```", re.M | re.S)
BLOCK_CITE = re.compile(r"\(([A-Z][A-Z0-9]{1,5}):(.+?)(?:[,;]\s*BR-\d+.*)?\)\s*$", re.M)


def key_table(text):
    keys = {}
    for key, rest in KEY_ROW.findall(text):
        match = PATH.search(rest)
        if match:
            keys[key] = match.group(1)
    return keys


def citations(text):
    found = CITE.findall(text)
    for block in FENCE.findall(text):
        found.extend(BLOCK_CITE.findall(block))
    return found


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("doc")
    parser.add_argument("--code-root", required=True)
    parser.add_argument("--rules")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args()

    root = pathlib.Path(args.code_root)
    text = pathlib.Path(args.doc).read_text(encoding="utf-8")
    keys = key_table(text)
    problems = []
    used = set()
    cache = {}

    cites = citations(text)
    for key, anchor in cites:
        used.add(key)
        if key not in keys:
            problems.append(f"undefined key {key} (cited as {key}:{anchor})")
            continue
        path = root / keys[key]
        if path not in cache:
            cache[path] = path.read_text(encoding="utf-8-sig").splitlines() if path.is_file() else None
        lines = cache[path]
        if lines is None:
            problems.append(f"{key}: file not found {keys[key]}")
            continue
        hits = [i for i, line in enumerate(lines, 1) if anchor in line]
        if not hits:
            problems.append(f"{key}:{anchor} not found in {keys[key]}")
            continue
        if not args.quiet:
            note = "" if len(hits) == 1 else f"  ({len(hits)} matches: lines {', '.join(map(str, hits[:6]))})"
            print(f"{key}:{anchor:<40} line {hits[0]}: {lines[hits[0] - 1].strip()[:90]}{note}")

    for key in sorted(set(keys) - used):
        problems.append(f"key {key} defined but never cited")

    ids = RULE_ROW.findall(text)
    for rule_id in sorted({i for i in ids if ids.count(i) > 1}):
        problems.append(f"duplicate rule ID {rule_id}")

    if args.rules:
        rules_text = pathlib.Path(args.rules).read_text(encoding="utf-8")
        defined = set(RULE_ROW.findall(rules_text))
        for rule_id in sorted(set(RULE_REF.findall(text)) - defined):
            problems.append(f"{rule_id} cited but not in {args.rules}")
        rule_keys = key_table(rules_text)
        for key in sorted(set(keys) & set(rule_keys)):
            if keys[key] != rule_keys[key]:
                problems.append(f"key {key} maps to different files in the two documents")
    elif ids:
        stripped = RULE_ROW.sub("|", text)
        for rule_id in sorted(set(RULE_REF.findall(stripped)) - set(ids)):
            problems.append(f"reference to missing rule {rule_id}")

    print(f"\n{len(cites)} citations, {len(keys)} keys, {len(ids)} rules, {len(problems)} problems")
    for problem in problems:
        print(f"  !! {problem}")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
