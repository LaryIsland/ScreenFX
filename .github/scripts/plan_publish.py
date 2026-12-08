import json
import os
import subprocess
import tomllib
import urllib.request

import curseforge_api

with open("stonecutter.properties.toml", "rb") as f:
    props = tomllib.load(f)

mod = props["mod"]
targets = [key for key, value in props.items() if isinstance(value, dict) and key != "mod"]
mc_versions = {t: props[t]["mod"]["mc_targets"].split() for t in targets}
tag = f"v{mod['version']}"


def jar_name(target):
    return f"{mod['id']}-{mod['version']}+{target}.jar"


# Modrinth reuses the same version number for every Minecraft target, so match on jar filename instead.
request = urllib.request.Request(
    f"https://api.modrinth.com/v2/project/{mod['modrinth_id']}/version",
    headers={"User-Agent": "LaryIsland/ScreenFX publish workflow"},
)
with urllib.request.urlopen(request) as response:
    on_modrinth = {file["filename"] for version in json.load(response) for file in version["files"]}

release = subprocess.run(
    ["gh", "release", "view", tag, "--json", "assets", "--jq", ".assets[].name"],
    capture_output=True,
    text=True,
)
if release.returncode == 0:
    on_github = set(release.stdout.split())
elif "release not found" in release.stderr:
    on_github = set()
else:
    raise SystemExit(f"Could not read GitHub release {tag}: {release.stderr}")

# CurseForge has no public lookup, so it is published alongside Modrinth and shares its check.
modrinth = [t for t in targets if jar_name(t) not in on_modrinth]
# A Minecraft version CurseForge doesn't list yet fails the whole upload, so those targets wait for the CurseForge retry workflow.
token = os.environ.get("CURSEFORGE_TOKEN", "")
known = curseforge_api.known_minecraft_versions(token) if token and modrinth else None
waiting = {t: curseforge_api.missing(mc_versions[t], known) for t in modrinth} if known is not None else {}
curseforge = [t for t in modrinth if not waiting.get(t)]
curseforge_pending = [t for t in modrinth if waiting.get(t)]
github = [t for t in targets if jar_name(t) not in on_github]
github_files = [f"versions/{t}/build/libs/{jar_name(t)}" for t in github]

with open(os.environ["GITHUB_OUTPUT"], "a") as out:
    out.write(f"tag={tag}\n")
    out.write(f"title={mod['name']} {tag}\n")
    out.write(f"modrinth={' '.join(modrinth)}\n")
    out.write(f"curseforge={' '.join(curseforge)}\n")
    out.write(f"curseforge_pending={' '.join(curseforge_pending)}\n")
    out.write(f"github={' '.join(github)}\n")
    out.write(f"github_files={' '.join(github_files)}\n")

summary = [
    f"## Publish plan for {mod['name']} {tag}",
    "| Target | Modrinth | CurseForge | GitHub release |",
    "|---|---|---|---|",
]
for t in targets:
    cf = f"waiting for {', '.join(waiting[t])}" if waiting.get(t) else "publish" if t in modrinth else "done"
    summary.append(f"| {t} | {'publish' if t in modrinth else 'done'} | {cf} | {'publish' if t in github else 'done'} |")
with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as out:
    out.write("\n".join(summary) + "\n")
print("\n".join(summary))
