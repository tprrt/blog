#!/usr/bin/env python3
"""Offline tests for update_contributions.py.

    python3 -m unittest scripts/test_update_contributions.py
"""

import contextlib
import importlib.util
import io
import json
import subprocess
import tempfile
import unittest
import unittest.mock
import urllib.error
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "update_contributions.py"


def load():
    spec = importlib.util.spec_from_file_location("update_contributions", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.github_headers = lambda: {}
    return module


PAGE = """:modified: 2020-01-01 00:00

   * - `A <https://github.com/o/a/commits?author=tprrt>`_
     - patches
     - 2
   * - `B <https://patchwork.ozlabs.org/project/x/list/?submitter=1&state=3>`_
     - patches
     - 9
"""


def counts(github, patchwork):
    def count_for(url):
        if "patchwork" in url:
            if isinstance(patchwork, Exception):
                raise patchwork
            return patchwork
        return github

    return count_for


class MainTest(unittest.TestCase):
    def run_main(self, count_for, *args, page=PAGE):
        module = load()
        module.count_for = count_for
        path = Path(tempfile.mkdtemp()) / "contributions.rst"
        path.write_text(page)
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            with unittest.mock.patch("sys.argv", ["x", "--file", str(path), *args]):
                status = module.main()
        return status, out.getvalue(), path.read_text()

    def test_up_to_date(self):
        status, out, page = self.run_main(counts(2, 9))
        self.assertEqual(status, 0)
        self.assertIn("up to date", out)
        self.assertEqual(page, PAGE)

    def test_increase_is_written_and_modified_bumped(self):
        status, out, page = self.run_main(counts(3, 9))
        self.assertEqual(status, 0)
        self.assertIn("     - 3\n", page)
        self.assertNotIn("2020-01-01", page)

    def test_check_does_not_write(self):
        status, out, page = self.run_main(counts(3, 9), "--check")
        self.assertEqual(status, 1)
        self.assertIn("A: 2 -> 3", out)
        self.assertEqual(page, PAGE)

    def test_decrease_is_kept_by_default(self):
        status, out, page = self.run_main(counts(1, 9))
        self.assertEqual(status, 0)
        self.assertIn("not written", out)
        self.assertEqual(page, PAGE)

    def test_decrease_fails_check(self):
        status, _, _ = self.run_main(counts(1, 9), "--check")
        self.assertEqual(status, 1)

    def test_decrease_written_when_allowed(self):
        _, _, page = self.run_main(counts(1, 9), "--allow-decrease")
        self.assertIn("     - 1\n", page)

    def test_skipped_row_is_reported_and_fails_check(self):
        failure = urllib.error.URLError("HTTP Error 502")
        status, out, _ = self.run_main(counts(2, failure), "--check")
        self.assertEqual(status, 1)
        self.assertIn("Not checked (1): B", out)
        self.assertNotIn("up to date", out)

    def test_placeholder_count_is_replaced(self):
        page = PAGE.replace("     - 2\n", "     - -\n")
        status, _, written = self.run_main(counts(4, 9), page=page)
        self.assertEqual(status, 0)
        self.assertIn("     - 4\n", written)


class HelpersTest(unittest.TestCase):
    def test_subject_drops_pull_request_number(self):
        self.assertEqual(load().subject("Fix foo (#12)\n\nbody"), "Fix foo")

    def test_repeated_subjects_stay_distinct(self):
        self.assertEqual(load().merge_count({"a": "bump", "b": "bump"}, {"bump", "new"}), 3)

    def test_incomplete_search_raises(self):
        module = load()
        reply = {"incomplete_results": True, "items": [{"sha": "a"}]}
        module.fetch_retry = lambda url, headers=None: (json.dumps(reply), {})
        with self.assertRaises(ValueError):
            list(module.json_items("u"))

    def test_error_payload_raises(self):
        module = load()
        reply = {"message": "API rate limit exceeded"}
        module.fetch_retry = lambda url, headers=None: (json.dumps(reply), {})
        with self.assertRaises(ValueError):
            list(module.json_items("u"))

    def test_curl_timeout_is_url_error(self):
        module = load()

        def timeout(*args, **kwargs):
            raise subprocess.TimeoutExpired("curl", 90)

        module.subprocess.run = timeout
        try:
            with self.assertRaises(urllib.error.URLError):
                module.curl("http://x")
        finally:
            module.subprocess.run = subprocess.run


class GitHubTest(unittest.TestCase):
    def pr_subjects(self, parents, merged_message, commits):
        module = load()
        pull = {"merge_commit_sha": "m", "commits": len(commits)}
        merged = {"parents": [{}] * parents, "commit": {"message": merged_message}}
        module.fetch_json = lambda url, headers=None: pull if "/pulls/" in url else merged
        module.json_items = lambda url, headers=None: iter(
            {"author": {"login": login}, "commit": {"message": message, "author": {"name": "n"}}}
            for message, login in commits
        )
        return module.github_pr_subjects("o/r", 1)

    def test_merge_commit_keeps_own_commits(self):
        subjects = self.pr_subjects(2, "Merge pull request #1", [("A", "tprrt"), ("B", "tprrt")])
        self.assertEqual(subjects, {"A", "B"})

    def test_merge_commit_drops_other_authors(self):
        subjects = self.pr_subjects(2, "Merge pull request #1", [("A", "tprrt"), ("B", "other")])
        self.assertEqual(subjects, {"A"})

    def test_squash_counts_once(self):
        subjects = self.pr_subjects(1, "PR title (#1)", [("A", "tprrt"), ("B", "tprrt")])
        self.assertEqual(subjects, {"PR title"})

    def test_rebase_keeps_each_commit(self):
        subjects = self.pr_subjects(1, "B", [("A", "tprrt"), ("B", "tprrt")])
        self.assertEqual(subjects, {"A", "B"})

    def test_count_dedupes_pull_request_commits(self):
        module = load()
        module.json_items = lambda url, headers=None: iter(
            [{"sha": "1", "commit": {"message": "A"}}] if "/commits?author" in url else []
        )
        module.github_search = lambda endpoint, query: iter(
            [{"number": 1}, {"number": 2}] if endpoint == "issues" else []
        )
        module.github_pr_subjects = lambda repo, number: {"A"} if number == 1 else {"C", "D"}
        self.assertEqual(module.github_count("https://github.com/o/r/commits?author=tprrt"), 3)

    def test_manual_commit_on_branch_is_counted(self):
        module = load()
        module.MANUAL_COMMITS = {"github.com/o/r": {"main": ["s"]}}
        module.fetch_json = lambda url, headers=None: (
            {"status": "behind"} if "/compare/" in url else {"commit": {"message": "M"}}
        )
        self.assertEqual(module.github_manual("o/r"), {"s": "M"})

    def test_manual_commit_off_branch_is_rejected(self):
        module = load()
        module.MANUAL_COMMITS = {"github.com/o/r": {"main": ["s"]}}
        module.fetch_json = lambda url, headers=None: {"status": "diverged"}
        with self.assertRaises(ValueError):
            module.github_manual("o/r")


class GitLabTest(unittest.TestCase):
    URL = "https://gitlab.com/g/p/-/merge_requests?scope=all&state=all&author_username=u"

    def items(self, url, headers=None):
        if "repository/commits?author" in url:
            return iter([{"id": "1", "title": "X"}])
        if "state=merged" in url:
            return iter([{"iid": 5, "squash_commit_sha": "s"}, {"iid": 6, "squash_commit_sha": None}])
        if "/merge_requests/6/commits" in url:
            return iter(
                [
                    {"title": "X", "author_name": "Thomas Perrot"},
                    {"title": "Y", "author_name": "Thomas Perrot"},
                    {"title": "Z", "author_name": "Someone"},
                ]
            )
        if "/refs?" in url:
            return iter([{"name": "release"}])
        raise AssertionError(url)

    def test_merged_requests_only_own_commits(self):
        module = load()
        module.MANUAL_COMMITS = {}
        module.json_items = self.items
        module.fetch_json = lambda url, headers=None: {"title": "Squashed"}
        self.assertEqual(module.gitlab_count(self.URL), 3)

    def test_manual_commit_on_branch_is_counted(self):
        module = load()
        module.MANUAL_COMMITS = {"gitlab.com/g/p": {"release": ["m"]}}
        module.json_items = self.items
        module.fetch_json = lambda url, headers=None: {"title": "Manual" if url.endswith("/m") else "Squashed"}
        self.assertEqual(module.gitlab_count(self.URL), 4)

    def test_manual_commit_off_branch_is_rejected(self):
        module = load()
        module.MANUAL_COMMITS = {"gitlab.com/g/p": {"other": ["m"]}}
        module.json_items = self.items
        module.fetch_json = lambda url, headers=None: {"title": "Squashed"}
        with self.assertRaises(ValueError):
            module.gitlab_count(self.URL)


class PatchworkTest(unittest.TestCase):
    def test_counts_accepted_patches_only(self):
        module = load()
        urls = []

        def items(url, headers=None):
            urls.append(url)
            return iter([{}, {}])

        module.json_items = items
        url = "https://patchwork.ozlabs.org/project/buildroot/list/?submitter=82054&state=3"
        self.assertEqual(module.patchwork_count(url), 2)
        self.assertIn("state=accepted", urls[0])


if __name__ == "__main__":
    unittest.main()
