import json
import urllib.request

API = "https://minecraft.curseforge.com/api/game"


def _get(path, token):
    request = urllib.request.Request(
        f"{API}/{path}",
        headers={"X-Api-Token": token, "User-Agent": "LaryIsland/ScreenFX publish workflow"},
    )
    with urllib.request.urlopen(request) as response:
        return json.load(response)


# Same lookup as mod-publish-plugin: any version type whose slug starts with "minecraft", names compared case-insensitively.
def known_minecraft_versions(token):
    types = {t["id"] for t in _get("version-types", token) if t["slug"].startswith("minecraft")}
    return {v["name"].lower() for v in _get("versions", token) if v["gameVersionTypeID"] in types}


def missing(versions, known):
    return [v for v in versions if v.lower() not in known]
