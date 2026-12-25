"""Exercise the merge gate without posting to GitHub."""
import hashlib
import json
from pathlib import Path
import runpy
import sys
import unittest
from unittest.mock import patch


class Submission(unittest.TestCase):
    def run_script(self, *, merged=True, check=False, latest="0.4.1", existing=False,
                   published=False, changed=False, version="0.4.1"):
        writes = []
        branch = f"codex/bob-{version}"

        def gh(cmd, input=None):
            endpoint = cmd[2]
            if input:
                writes.append((endpoint, json.loads(input)))
                response = {"html_url": "test PR"}
            elif endpoint.endswith("/pulls/513085"):
                response = {"merged": merged, "state": "closed"}
            elif endpoint.endswith("/releases/latest"):
                response = {"tag_name": f"v{latest}", "draft": False, "prerelease": False}
            elif "/pulls?" in endpoint:
                response = [{"html_url": "existing PR"}] if existing else []
            elif "/contents/" in endpoint:
                response = [{"name": version if published else "0.2.0-beta.1"}]
            elif "/matching-refs/" in endpoint:
                response = [{"ref": f"refs/heads/{branch}"}]
            elif "/compare/" in endpoint:
                files = []
                for file in Path("winget", version).glob("*.yaml"):
                    data = file.read_text(encoding="utf-8").encode()
                    sha = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
                    files.append({"filename": f"manifests/b/Bremsstrahlung57/Bob/{version}/{file.name}",
                                  "status": "added", "sha": "bad" if changed else sha})
                response = {"files": files}
            else:
                self.fail(endpoint)
            return json.dumps(response).encode()

        args = ["submit.py", version] + (["--check"] if check else [])
        with patch.object(sys, "argv", args), patch("subprocess.check_output", gh), patch("builtins.print") as output:
            try:
                runpy.run_path("submit.py")
            except SystemExit as exit_status:
                self.assertIn(exit_status.code, (None, 0))
        return writes, output.call_args.args[0]

    def test_wait_for_merge_even_if_closed(self):
        for check in (True, False):
            writes, status = self.run_script(merged=False, check=check)
            self.assertFalse(writes)
            self.assertNotEqual(status, "ready")

    def test_unchanged_release_runs_after_merge(self):
        self.assertEqual(self.run_script(check=True), ([], "ready"))
        writes, _ = self.run_script()
        self.assertEqual(len(writes), 1)
        self.assertEqual(writes[0][0], "repos/microsoft/winget-pkgs/pulls")
        self.assertEqual(writes[0][1]["head"], "bremsstrahlung-57:codex/bob-0.4.1")

    def test_skip_duplicate_and_excluded_versions(self):
        for case in (dict(existing=True), dict(published=True), dict(version="0.3.1")):
            writes, status = self.run_script(**case)
            self.assertFalse(writes)
            self.assertNotEqual(status, "ready")

    def test_reject_stale_release_or_modified_branch(self):
        with self.assertRaisesRegex(ValueError, "release changed"):
            self.run_script(latest="0.5.0")
        with self.assertRaisesRegex(ValueError, "branch differs"):
            self.run_script(changed=True)
