# One open curseforge-pending issue per release tag. The marker comment in its body holds the targets still waiting.
import json
import os
import re
import subprocess
import sys
import tomllib

import curseforge_api

LABEL = "curseforge-pending"
MARKER = re.compile(r"<!-- curseforge-pending tag=(\S+) targets=([^>]*?) -->")


def gh(*args):
    return subprocess.run(["gh", *args], check=True, capture_output=True, text=True).stdout


def open_issues():
    for issue in json.loads(gh("issue", "list", "--label", LABEL, "--state", "open", "--json", "number,body")):
        match = MARKER.search(issue["body"])
        if match:
            yield issue["number"], match.group(1), match.group(2).split()


def body(tag, targets):
    return (
        f"CurseForge didn't list the Minecraft versions for {', '.join(targets)}, so the {tag} upload was skipped. "
        f"Once it does, run the CurseForge retry workflow with tag `{tag}` and targets `{' '.join(targets)}`. It closes this issue.\n\n"
        f"<!-- curseforge-pending tag={tag} targets={' '.join(targets)} -->\n"
    )


def record(tag, targets):
    gh("label", "create", LABEL, "--color", "FBCA04", "--description", "CurseForge upload waiting for a game version", "--force")
    for number, issue_tag, issue_targets in open_issues():
        if issue_tag == tag:
            merged = issue_targets + [t for t in targets if t not in issue_targets]
            gh("issue", "edit", str(number), "--body", body(tag, merged))
            return
    gh("issue", "create", "--title", f"CurseForge upload waiting: {tag}", "--label", LABEL, "--body", body(tag, targets))


def check(targets):
    with open("stonecutter.properties.toml", "rb") as f:
        props = tomllib.load(f)
    known = curseforge_api.known_minecraft_versions(os.environ["CURSEFORGE_TOKEN"])
    ready = [t for t in targets if not curseforge_api.missing(props[t]["mod"]["mc_targets"].split(), known)]
    waiting = [t for t in targets if t not in ready]
    print(f"ready: {ready or 'none'}, waiting: {waiting or 'none'}")
    with open(os.environ["GITHUB_OUTPUT"], "a") as out:
        out.write(f"ready={' '.join(ready)}\n")
        out.write(f"waiting={' '.join(waiting)}\n")


def done(tag, uploaded):
    for number, issue_tag, targets in open_issues():
        if issue_tag == tag:
            left = [t for t in targets if t not in uploaded]
            note = f"Uploaded {' '.join(uploaded)} to CurseForge."
            if left:
                gh("issue", "edit", str(number), "--body", body(tag, left))
                gh("issue", "comment", str(number), "--body", note)
            else:
                gh("issue", "close", str(number), "--comment", note)


if __name__ == "__main__":
    command, args = sys.argv[1], sys.argv[2:]
    if command == "record":
        record(args[0], args[1:])
    elif command == "check":
        check(args)
    elif command == "done":
        done(args[0], args[1:])
    else:
        raise SystemExit(f"Unknown command: {command}")
