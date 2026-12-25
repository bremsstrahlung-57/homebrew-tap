# Bob packages

Install the [Bob file manager](https://github.com/bremsstrahlung-57/bob) from its published GitHub releases.

## Homebrew on macOS

```sh
brew install --cask bremsstrahlung-57/tap/bob-fm
```

The app is ad hoc signed. macOS may block it because it has not been notarized. The cask installs Bob.app, which may conflict with another app of the same name.

## Scoop on Windows

```powershell
scoop bucket add bob https://github.com/bremsstrahlung-57/homebrew-tap
scoop install bob/bob-fm
```

Run `bob-fm` or use the Bob shortcut in Scoop Apps.

## Updates

[GitHub Actions](https://github.com/bremsstrahlung-57/homebrew-tap/actions/workflows/packages.yml) checks the latest public release hourly. Run it manually to retry or check an unchanged release. It uses the SHA-256 digests from the GitHub release API, checks the packages on Windows and macOS, and pushes changes here. Pre-releases are skipped.

WinGet reviews submissions separately. The workflow waits for [the first Bob submission](https://github.com/microsoft/winget-pkgs/pull/513085) to merge. Closing it without merging keeps submissions paused. On the next hourly check after the merge, the workflow validates the latest public release again and opens a Microsoft WinGet pull request if needed. It skips versions already in WinGet and branches with an existing or closed pull request. Bob 0.3.1 stays excluded.

To automate pull requests, configure the Actions secret `WINGET_TOKEN` in this repository with permission to write to the owner's winget-pkgs fork and open pull requests against microsoft/winget-pkgs. Without it, maintainers can validate the version directory with `winget validate --manifest` and run `python submit.py VERSION` using an authenticated GitHub CLI.

Bob and the packaging scripts are licensed under Apache-2.0.
