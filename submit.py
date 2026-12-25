"""Submit one validated version to microsoft/winget-pkgs using the existing fork."""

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


version = sys.argv[1]
if not re.fullmatch(r"\d+\.\d+\.\d+(?:-[a-zA-Z0-9.]+)?", version):
    raise ValueError(version)
if version in ("0.3.1", "0.4.1"):
    print(f"Bob {version} is distributed through the owner repositories only.")
    sys.exit(0)
owner = "bremsstrahlung-57"
fork = f"repos/{owner}/winget-pkgs"
upstream = "repos/microsoft/winget-pkgs"
branch = f"codex/bob-{version}"
package = "Bremsstrahlung57.Bob"
location = f"manifests/b/Bremsstrahlung57/Bob/{version}"
existing = api(f"{upstream}/pulls?state=all&head={owner}:{branch}")
if existing:
    print(existing[0]["html_url"])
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

pr = api(f"{upstream}/pulls", title=f"Add {package} version {version}",
         head=f"{owner}:{branch}", base="master",
         body=f"Bob is a desktop file manager. This submission contains one validated "
              f"manifest for the per-user x64 Inno Setup installer.\n\n"
              f"[Release](https://github.com/{owner}/bob/releases/tag/v{version})")
print(pr["html_url"])
