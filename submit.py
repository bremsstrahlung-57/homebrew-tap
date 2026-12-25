"""Submit one validated version to microsoft/winget-pkgs using the existing fork."""

import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys


def api(endpoint, **payload):
    cmd = ["gh", "api", endpoint]
    if payload:
        cmd.extend(["--input", "-"])
        return json.loads(subprocess.check_output(cmd, input=json.dumps(payload).encode()))
    return json.loads(subprocess.check_output(cmd))


version = sys.argv[1]
if not re.fullmatch(r"\d+\.\d+\.\d+(?:-[a-zA-Z0-9.]+)?", version):
    raise ValueError(version)
if sys.argv[2:] not in ([], ["--check"]):
    raise ValueError("Usage: python submit.py VERSION [--check]")
if version == "0.3.1":
    print(f"Bob {version} is distributed through the owner repositories only.")
    sys.exit(0)
owner = "bremsstrahlung-57"
fork = f"repos/{owner}/winget-pkgs"
upstream = "repos/microsoft/winget-pkgs"
branch = f"codex/bob-{version}"
package = "Bremsstrahlung57.Bob"
location = f"manifests/b/Bremsstrahlung57/Bob/{version}"
if api(f"{upstream}/pulls/513085")["merged"] is not True:
    print("Waiting for Microsoft WinGet PR #513085 to merge.")
    sys.exit()

def check_release():
    release = api(f"repos/{owner}/bob/releases/latest")
    if release["tag_name"] != f"v{version}" or release["prerelease"] or release["draft"]:
        raise ValueError("Latest release changed. Retry with fresh manifests.")


check_release()
existing = api(f"{upstream}/pulls?state=all&head={owner}:{branch}")
if existing:
    print(existing[0]["html_url"])
    sys.exit()

versions = api(f"{upstream}/contents/{location.rsplit('/', 1)[0]}?ref=master")
if any(entry["name"] == version for entry in versions):
    print(f"Bob {version} is already in WinGet.")
    sys.exit()
if sys.argv[2:] == ["--check"]:
    print("ready")
    sys.exit()

files = sorted((Path("winget") / version).glob(f"{package}*.yaml"))
if len(files) != 3:
    raise ValueError("Expected three WinGet manifest files")
refs = api(f"{fork}/git/matching-refs/heads/{branch}")
if not any(ref["ref"] == f"refs/heads/{branch}" for ref in refs):
    parent = api(f"{upstream}/git/ref/heads/master")["object"]["sha"]
    tree = api(f"{upstream}/git/commits/{parent}")["tree"]["sha"]
    entries = [dict(path=f"{location}/{file.name}", mode="100644", type="blob",
                    content=file.read_text(encoding="utf-8")) for file in files]
    updated = api(f"{fork}/git/trees", base_tree=tree, tree=entries)
    commit = api(f"{fork}/git/commits", message=f"Add {package} version {version}",
                 tree=updated["sha"], parents=[parent])
    api(f"{fork}/git/refs", ref=f"refs/heads/{branch}", sha=commit["sha"])

# A branch prepared before moderation may already exist. Only submit the validated files.
comparison = api(f"{upstream}/compare/master...{owner}:{branch}")
expected = {}
for file in files:
    data = file.read_text(encoding="utf-8").encode()
    expected[f"{location}/{file.name}"] = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
actual = {f["filename"]: f["sha"] for f in comparison["files"]}
if actual != expected or any(f["status"] != "added" for f in comparison["files"]):
    raise ValueError("WinGet branch differs from the three validated manifests")
check_release()
pr = api(f"{upstream}/pulls", title=f"Add {package} version {version}",
         head=f"{owner}:{branch}", base="master",
         body=f"Bob is a desktop file manager. This submission contains one validated "
              f"manifest for the per-user x64 Inno Setup installer.\n\n"
              f"[Release](https://github.com/{owner}/bob/releases/tag/v{version})")
print(pr["html_url"])
