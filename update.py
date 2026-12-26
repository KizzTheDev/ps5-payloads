"""Update payloads.json with the latest GitHub release of each payload."""
import json
import os
import re
import sys
import urllib.request

FILE = "payloads.json"

# The script does not update these payloads (use the "id" from payloads.json).
# ftpsrv-ng: 1.16.2-ng is a pre-release, but it is the first one for 14.42.
# Remove it from this list when a newer full release is available.
PINNED = {"ftpsrv-ng"}


def get_latest_release(repo):
    """Ask GitHub for the latest release of a repo ("owner/name")."""
    request = urllib.request.Request(
        f"https://api.github.com/repos/{repo}/releases/latest",
        headers={"User-Agent": "payload-updater"},
    )
    # The GitHub Action supplies a token. On your own computer it is optional.
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        request.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def update_payload(payload):
    """Update one payload. Return True if something changed."""
    # "https://github.com/owner/name/releases" -> "owner/name"
    repo = "/".join(payload["source"].split("/")[3:5])
    release = get_latest_release(repo)

    # A release can have many files. Use the one with our filename.
    asset = next(
        (a for a in release["assets"] if a["name"] == payload["filename"]), None
    )
    if asset is None:
        raise ValueError(f"{release['tag_name']} has no file {payload['filename']}")

    checksum = (asset.get("digest") or "").removeprefix("sha256:")
    if not re.fullmatch(r"[0-9a-f]{64}", checksum):
        raise ValueError(f"{release['tag_name']} has no valid SHA-256 hash")

    new_values = {
        "url": asset["browser_download_url"],
        "version": release["tag_name"],
        "last_update": release["published_at"][:10],
        "checksum": checksum,
    }
    changed = any(payload.get(key) != value for key, value in new_values.items())
    payload.update(new_values)
    return changed


def main():
    with open(FILE, encoding="utf-8") as file:
        catalog = json.load(file)

    any_changed = False
    any_failed = False
    for payload in catalog["payloads"]:
        old_version = payload.get("version")
        if payload.get("id") in PINNED:
            print(f"PINNED   {payload['name']}: {old_version}")
            continue
        try:
            changed = update_payload(payload)
        except Exception as error:
            # Keep the old entry, and continue with the other payloads.
            print(f"FAILED   {payload['name']}: {error}")
            any_failed = True
            continue
        if changed:
            print(f"UPDATED  {payload['name']}: {old_version} -> {payload['version']}")
            any_changed = True
        else:
            print(f"OK       {payload['name']}: {old_version}")

    if any_changed:
        with open(FILE, "w", encoding="utf-8", newline="\n") as file:
            json.dump(catalog, file, indent=2, ensure_ascii=False)
            file.write("\n")

    # Exit code 1 makes the GitHub Action show as failed.
    return 1 if any_failed else 0


if __name__ == "__main__":
    sys.exit(main())
