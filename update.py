"""Build package descriptions from the current public Bob release."""

import json
from pathlib import Path
import re
import subprocess

repo = "bremsstrahlung-57/bob"
home = f"https://github.com/{repo}"
release = json.loads(subprocess.check_output(["gh", "api", f"repos/{repo}/releases/latest"]))
tag = release["tag_name"]
if not re.fullmatch(r"v\d+\.\d+\.\d+(?:-[a-zA-Z0-9.]+)?", tag):
    raise ValueError(f"Unexpected Bob tag {tag}")
version = tag[1:]
base = f"{home}/releases/download/{tag}/bob-{tag}"
hashes = {item["name"]: item["digest"] for item in release["assets"]}


def digest(suffix):
    value = hashes[f"bob-{tag}-{suffix}"]
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", value):
        raise ValueError(f"Missing SHA-256 for {suffix}")
    return value[7:]


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.strip() + "\n", encoding="utf-8", newline="\n")


write(Path("Casks/b/bob-fm.rb"), f"""
cask "bob-fm" do
  arch arm: "arm64", intel: "x86_64"

  version "{version}"
  sha256 arm:   "{digest('macos-arm64.zip')}",
         intel: "{digest('macos-x86_64.zip')}"

  url "{home}/releases/download/v#{{version}}/bob-v#{{version}}-macos-#{{arch}}.zip"
  name "Bob"
  desc "Desktop file manager with natural sorting and background file transfers"
  homepage "{home}"

  app "Bob.app"
end
""")

write(Path("bucket/bob-fm.json"), json.dumps({
    "version": version,
    "description": "Bob desktop file manager",
    "homepage": home,
    "license": "Apache-2.0",
    "architecture": {"64bit": {
        "url": f"{base}-windows-x86_64.exe#/Bob.exe",
        "hash": digest("windows-x86_64.exe"),
    }},
    "bin": [["Bob.exe", "bob-fm"]],
    "shortcuts": [["Bob.exe", "Bob"]],
}, indent=4))

package = "Bremsstrahlung57.Bob"
folder = Path("winget") / version


def manifest(kind, suffix, fields):
    write(folder / f"{package}{suffix}.yaml", f"""
# yaml-language-server: $schema=https://aka.ms/winget-manifest.{kind}.1.28.0.schema.json

PackageIdentifier: {package}
PackageVersion: {version}
{fields.strip()}
ManifestType: {kind}
ManifestVersion: 1.28.0
""")


manifest("version", "", "DefaultLocale: en-US")
manifest("defaultLocale", ".locale.en-US", f"""
PackageLocale: en-US
Publisher: bremsstrahlung-57
PublisherUrl: https://github.com/bremsstrahlung-57
PublisherSupportUrl: {home}/issues
PackageName: Bob
PackageUrl: {home}
License: Apache-2.0
LicenseUrl: {home}/blob/master/LICENSE
ShortDescription: Desktop file manager with natural sorting and background file transfers.
Moniker: bob-fm
Tags:
- file-manager
- files
ReleaseNotesUrl: {home}/releases/tag/{tag}
""")
manifest("installer", ".installer", f"""
InstallerType: inno
Scope: user
UpgradeBehavior: install
ProductCode: io.github.bremsstrahlung-57.bob_is1
AppsAndFeaturesEntries:
- DisplayName: Bob version {version}
  Publisher: bremsstrahlung-57
  DisplayVersion: {version}
  ProductCode: io.github.bremsstrahlung-57.bob_is1
Installers:
- Architecture: x64
  InstallerUrl: {base}-windows-x86_64-setup.exe
  InstallerSha256: {digest("windows-x86_64-setup.exe").upper()}
""")
print(version)
