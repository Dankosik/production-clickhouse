"""Check the package contract with Python and mikefarah/yq v4."""
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
LINK = re.compile(r"\[[^\]\n]+\]\(([^)\n]+)\)")
entries = sorted(SKILLS.glob("*/SKILL.md"))


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def links(path, boundary):
    for target in LINK.findall(path.read_text()):
        require(not Path(target).is_absolute() and ":" not in target, (path, target))
        resolved = (path.parent / target).resolve(strict=True)
        require(resolved.is_relative_to(boundary), (path, target))
        yield resolved


def read_yaml(source):
    parsed = subprocess.run(["yq", "eval", "-o=json", ".", "-"], input=source,
                            check=True, capture_output=True, text=True)
    return json.loads(parsed.stdout)


def run():
    folders = {p for p in SKILLS.iterdir() if p.is_dir()}
    require(folders and folders == {p.parent for p in entries}, "missing SKILL.md")
    require(not any(p.is_symlink() for p in SKILLS.rglob("*")), "nonportable symlink")
    interfaces = []
    for path in entries:
        header, body = path.read_text().split("\n---\n", 1)
        require(header.startswith("---\n") and body.strip(), path)
        meta = read_yaml(header)
        name = path.parent.name
        require(set(meta) == {"name", "description"}, path)
        require(meta["name"] == name and len(name) <= 64
                and re.fullmatch(r"clickhouse-[a-z0-9]+(?:-[a-z0-9]+)*", name), path)
        desc = meta["description"]
        require(isinstance(desc, str) and 0 < len(desc.strip()) <= 1024, path)
        ui = path.parent / "agents/openai.yaml"
        config = read_yaml(ui.read_text())
        interface = config["interface"]
        for key in ("display_name", "short_description", "default_prompt"):
            require(isinstance(interface[key], str) and interface[key].strip(), (ui, key))
        require("$" + name in interface["default_prompt"].split(), ui)
        require(config["policy"]["allow_implicit_invocation"] is True, ui)
        interfaces.append(ui)
        print(name, len(body.split()), "body words")

    queue = entries + interfaces
    seen = set()
    edges = 0
    while queue:
        path = queue.pop()
        if path in seen:
            continue
        seen.add(path)
        if path.suffix == ".md":
            for target in links(path, SKILLS):
                require(target.is_file(), target)
                edges += 1
                queue.append(target)
    unused = {p for p in SKILLS.rglob("*") if p.is_file()} - seen
    require(not unused, unused)
    index = set(links(ROOT / "README.md", ROOT))
    require(set(entries) <= index, "missing entry in README")
    for page in (ROOT / "evals").rglob("*.md"):
        list(links(page, ROOT))
    tasks = ROOT / "evals/tasks"
    criteria = ROOT / "evals/criteria"
    names = {p.name for p in tasks.glob("*.md")}
    require(names and names == {p.name for p in criteria.glob("*.md")}, "task/criteria mismatch")
    print(len(entries), "skills,", len(seen), "reachable files,", edges,
          "portable skill links,", len(names), "evaluation pairs")


if __name__ == "__main__":
    run()
