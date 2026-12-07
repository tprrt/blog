#!/usr/bin/env python3
"""Refresh the contribution counts in content/pages/contributions.rst.

Only contributions that landed are counted: commits on the main branch
(GitHub, GitLab, cgit), accepted patches (Patchwork) and edits (MediaWiki).
A commit is matched by author, by Signed-off-by or Co-authored-by trailer,
or, on GitHub and GitLab, by coming from a merged pull or merge request,
since some projects rewrite the author or drop trailers on merge. Run it
from anywhere:

    python3 scripts/update_contributions.py
    python3 scripts/update_contributions.py --check

Set GITHUB_TOKEN to raise the GitHub API rate limit; when it is unset the
script falls back to `gh auth token` if the GitHub CLI is installed.
"""

import argparse
import datetime
import functools
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

UA = "curl/8.5.0"
GITHUB_USER = os.environ.get("GITHUB_USER", "tprrt")
AUTHOR_NAME = os.environ.get("CONTRIBUTION_AUTHOR", "Thomas Perrot")
AUTHOR_QUERY = "thomas.perrot"
TRAILERS = ("Signed-off-by", "Co-authored-by")
ROW_RE = re.compile(r"^(\s*)\* - (.*)$")
ITEM_RE = re.compile(r"^(\s*)- (.*)$")
URL_RE = re.compile(r"<((?:https?://)[^>]+)>")
COUNT_RE = re.compile(r"^(-{1,2}|\d+)$")
CGIT_ID_RE = re.compile(r"commit/\?id=([0-9a-f]{7,40})")
REPO_RE = re.compile(r"repo:([^\s/]+/[^\s]+)")
# Landed commits the forge queries miss, by host/project, then branch.
# Each SHA is checked to be on its branch before it is counted.
MANUAL_COMMITS = {
    "gitlab.com/recalbox/recalbox": {
        # !3766, merged on the release branch while the MR stayed open.
        "branch/10.1.2": [
            "50af1d85cc4c650b04fdaafffd107490858e4d0a",
            "9be4c95b17cf0234a4954469761a5b17a9cd6688",
            "3715710116e7bb561f91e6b77cb7056b5cd17e76",
        ],
    },
}


def curl(url, headers=None):
    command = ["curl", "-sSL", "--max-time", "60"]
    for key, value in (headers or {}).items():
        command += ["-H", f"{key}: {value}"]
    command.append(url)
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=90)
    except subprocess.TimeoutExpired as error:
        raise urllib.error.URLError(f"curl timed out: {url}") from error
    if result.returncode != 0:
        raise urllib.error.URLError(result.stderr.strip() or "curl failed")
    return result.stdout


def fetch(url, headers=None):
    headers = {"User-Agent": UA, **(headers or {})}
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=60) as response:
        body = response.read().decode("utf-8", "replace")
        response_headers = response.headers
    if "you're not a bot" in body or "you&#39;re not a bot" in body:
        if not shutil.which("curl"):
            raise urllib.error.URLError("anti-bot challenge, curl not available")
        return curl(url, headers), response_headers
    return body, response_headers


def retry_delay(error):
    """Seconds to wait before retrying a rate-limited request."""
    headers = error.headers
    try:
        return float(headers.get("Retry-After"))
    except (TypeError, ValueError):
        pass
    if headers.get("X-RateLimit-Remaining") == "0":
        try:
            return float(headers.get("X-RateLimit-Reset")) - time.time() + 1
        except (TypeError, ValueError):
            pass
    return 15


def fetch_retry(url, headers=None, attempts=5):
    for attempt in range(attempts):
        try:
            return fetch(url, headers)
        except urllib.error.HTTPError as error:
            if error.code not in (403, 429) or attempt + 1 == attempts:
                raise
            time.sleep(min(max(retry_delay(error), 1), 70))


def with_param(url, name, value):
    parts = urllib.parse.urlsplit(url)
    query = urllib.parse.parse_qsl(parts.query, keep_blank_values=True)
    query = [(key, val) for key, val in query if key != name]
    query.append((name, str(value)))
    return urllib.parse.urlunsplit(parts._replace(query=urllib.parse.urlencode(query)))


def next_link(headers):
    link = headers.get("Link") or ""
    for part in link.split(","):
        if 'rel="next"' in part:
            return part.split("<", 1)[1].split(">", 1)[0]
    return None


def fetch_json(url, headers=None):
    body, _ = fetch_retry(url, headers)
    return json.loads(body)


def json_items(url, headers=None):
    """Yield the items of a paginated list or search API."""
    while url:
        body, response_headers = fetch_retry(url, headers)
        data = json.loads(body)
        if isinstance(data, dict):
            if "items" not in data:
                raise ValueError(f"unexpected API response from {url}")
            if data.get("incomplete_results"):
                raise ValueError(f"incomplete search results from {url}")
            data = data["items"]
        elif not isinstance(data, list):
            raise ValueError(f"unexpected API response from {url}")
        yield from data
        url = next_link(response_headers)


def subject(message):
    """First line of a commit message, without GitHub's " (#123)" suffix."""
    line = (message or "").strip().split("\n", 1)[0].strip()
    return re.sub(r"\s*\(#\d+\)$", "", line)


def merge_count(direct, landed):
    """Commits matched by SHA, plus merged-request commits matched by subject.

    Rebasing or squashing on merge changes SHAs, so subjects are compared.
    """
    return len(direct) + len(landed - set(direct.values()))


@functools.lru_cache(maxsize=None)
def github_headers():
    token = os.environ.get("GITHUB_TOKEN")
    if not token and shutil.which("gh"):
        result = subprocess.run(
            ["gh", "auth", "token"], capture_output=True, text=True, timeout=10
        )
        token = result.stdout.strip() if result.returncode == 0 else None
    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def github_search(endpoint, query):
    url = f"https://api.github.com/search/{endpoint}?" + urllib.parse.urlencode(
        {"q": query, "per_page": 100}
    )
    return json_items(url, github_headers())


def github_pr_subjects(repo, number):
    """Subjects of this author's commits a merged pull request landed.

    A pull request can carry other people's commits, so those are dropped.
    """
    api = f"https://api.github.com/repos/{repo}"
    headers = github_headers()
    pull = fetch_json(f"{api}/pulls/{number}", headers)
    merged = fetch_json(f"{api}/commits/{pull['merge_commit_sha']}", headers)
    commits = list(json_items(f"{api}/pulls/{number}/commits?per_page=100", headers))
    subjects = {subject(c["commit"]["message"]) for c in commits}
    own = {
        subject(c["commit"]["message"])
        for c in commits
        if (c.get("author") or {}).get("login") == GITHUB_USER
        or c["commit"]["author"]["name"] == AUTHOR_NAME
    }
    if len(merged["parents"]) == 1 and (
        pull["commits"] == 1 or subject(merged["commit"]["message"]) not in subjects
    ):
        # Squash merge: one commit landed, titled after the pull request.
        return {subject(merged["commit"]["message"])}
    return own


def github_manual(repo):
    """MANUAL_COMMITS for this repository, as SHA to subject."""
    api = f"https://api.github.com/repos/{repo}"
    found = {}
    for ref, shas in MANUAL_COMMITS.get(f"github.com/{repo}", {}).items():
        for sha in shas:
            compare = fetch_json(
                f"{api}/compare/{urllib.parse.quote(ref, safe='')}...{sha}",
                github_headers(),
            )
            if compare.get("status") not in ("behind", "identical"):
                raise ValueError(f"{sha[:12]} is not on {ref}")
            commit = fetch_json(f"{api}/commits/{sha}", github_headers())
            found[sha] = subject(commit["commit"]["message"])
    return found


def github_count(url):
    """Default-branch commits by author, by trailer, or from a merged PR.

    The merged-PR source catches projects that rewrite the author and drop
    the trailers when they merge.
    """
    repo = github_repo(url)
    if not repo:
        return None
    commits = json_items(
        f"https://api.github.com/repos/{repo}/commits"
        f"?author={urllib.parse.quote(GITHUB_USER)}&per_page=100",
        github_headers(),
    )
    direct = {c["sha"]: subject(c["commit"]["message"]) for c in commits}
    for trailer in TRAILERS:
        found = github_search("commits", f'repo:{repo} "{trailer}: {AUTHOR_NAME}"')
        direct.update((c["sha"], subject(c["commit"]["message"])) for c in found)
    direct.update(github_manual(repo))
    landed = set()
    pulls = github_search("issues", f"repo:{repo} is:pr is:merged author:{GITHUB_USER}")
    for pull in pulls:
        landed |= github_pr_subjects(repo, pull["number"])
    return merge_count(direct, landed)


def github_repo(url):
    parsed = urllib.parse.urlsplit(url)
    if parsed.path.startswith("/search"):
        query = urllib.parse.parse_qs(parsed.query).get("q", [""])[0]
        match = REPO_RE.search(query)
        return match.group(1) if match else None
    parts = parsed.path.strip("/").split("/")
    return "/".join(parts[:2]) if len(parts) >= 2 else None


def gitlab_manual(project, api, headers):
    """MANUAL_COMMITS for this project, as SHA to subject."""
    found = {}
    for ref, shas in MANUAL_COMMITS.get(f"gitlab.com/{project}", {}).items():
        for sha in shas:
            refs = json_items(
                f"{api}/repository/commits/{sha}/refs?type=branch&per_page=100",
                headers,
            )
            if ref not in {r["name"] for r in refs}:
                raise ValueError(f"{sha[:12]} is not on {ref}")
            commit = fetch_json(f"{api}/repository/commits/{sha}", headers)
            found[sha] = subject(commit["title"])
    return found


def gitlab_count(url):
    """Default-branch commits by author or from a merged merge request."""
    parsed = urllib.parse.urlsplit(url)
    project = parsed.path.split("/-/", 1)[0].strip("/")
    query = urllib.parse.parse_qs(parsed.query)
    author = query.get("author_username", [None])[0]
    if not project or not author:
        return None
    api = f"https://gitlab.com/api/v4/projects/{urllib.parse.quote(project, safe='')}"
    headers = {}
    token = os.environ.get("GITLAB_TOKEN")
    if token:
        headers["PRIVATE-TOKEN"] = token
    commits = json_items(
        f"{api}/repository/commits?author={urllib.parse.quote(AUTHOR_NAME)}"
        "&per_page=100",
        headers,
    )
    direct = {c["id"]: subject(c["title"]) for c in commits}
    direct.update(gitlab_manual(project, api, headers))
    landed = set()
    merged = json_items(
        f"{api}/merge_requests?author_username={urllib.parse.quote(author)}"
        "&scope=all&state=merged&per_page=100",
        headers,
    )
    for request in merged:
        if request.get("squash_commit_sha"):
            squash = fetch_json(
                f"{api}/repository/commits/{request['squash_commit_sha']}", headers
            )
            landed.add(subject(squash["title"]))
            continue
        mr_commits = json_items(
            f"{api}/merge_requests/{request['iid']}/commits?per_page=100", headers
        )
        landed |= {
            subject(c["title"]) for c in mr_commits if c["author_name"] == AUTHOR_NAME
        }
    return merge_count(direct, landed)


def patchwork_count(url):
    """Patches the maintainers marked as accepted, not every submission."""
    parsed = urllib.parse.urlsplit(url)
    match = re.search(r"/project/([^/]+)/", parsed.path)
    query = urllib.parse.parse_qs(parsed.query)
    submitter = query.get("submitter", [None])[0]
    if not match or not submitter:
        return None
    api = (
        "https://patchwork.ozlabs.org/api/1.2/patches/"
        f"?project={urllib.parse.quote(match.group(1))}"
        f"&submitter={urllib.parse.quote(submitter)}&state=accepted&per_page=100"
    )
    return sum(1 for _ in json_items(api))


def cgit_log(url):
    parsed = urllib.parse.urlsplit(url)
    base = parsed.path.split("/log/", 1)[0].rstrip("/")
    return f"{parsed.scheme}://{parsed.netloc}{base}/log/"


def cgit_ids(log_url, query_type, query):
    ids = set()
    offset = 0
    while True:
        url = with_param(log_url, "qt", query_type)
        url = with_param(url, "q", query)
        url = with_param(url, "ofs", offset)
        body, _ = fetch(url)
        found = CGIT_ID_RE.findall(body)
        if not found:
            break
        before = len(ids)
        ids.update(found)
        offset += len(set(found))
        if len(ids) == before:
            break
    return ids


def cgit_count(url):
    log_url = cgit_log(url)
    ids = cgit_ids(log_url, "author", AUTHOR_QUERY)
    for trailer in TRAILERS:
        ids |= cgit_ids(log_url, "grep", f"{trailer}: {AUTHOR_NAME}")
    return len(ids)


def wiki_count(url):
    body, _ = fetch(with_param(url, "limit", 500))
    count = len(re.findall(r"data-mw-revid", body))
    if count == 500:
        print(f"warning: {url} may be paginated ({count} edits)", file=sys.stderr)
    return count


def count_for(url):
    host = urllib.parse.urlsplit(url).netloc.lower()
    if host in {"github.com", "www.github.com"}:
        return github_count(url)
    if host == "gitlab.com":
        return gitlab_count(url)
    if host == "patchwork.ozlabs.org":
        return patchwork_count(url)
    if host in {"git.kernel.org", "git.openembedded.org", "git.yoctoproject.org"}:
        return cgit_count(url)
    if "Special:Contributions" in url:
        return wiki_count(url)
    return None


def rows(lines):
    index = 0
    while index < len(lines):
        match = ROW_RE.match(lines[index])
        if not match:
            index += 1
            continue
        indent = len(match.group(1)) + 2
        items = [(index, match.group(2))]
        cursor = index + 1
        while cursor < len(lines):
            item = ITEM_RE.match(lines[cursor])
            if not item or len(item.group(1)) != indent:
                break
            items.append((cursor, item.group(2)))
            cursor += 1
        yield items
        index = cursor


def label(value):
    text = URL_RE.sub("", value)
    return text.strip().strip("`_").strip()


def main():
    parser = argparse.ArgumentParser(description="Refresh contribution counts")
    parser.add_argument(
        "--file",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "content/pages/contributions.rst",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="report outdated counts without writing; exit non-zero if any"
        " count is outdated, lower or could not be checked",
    )
    parser.add_argument(
        "--allow-decrease",
        action="store_true",
        help="write counts that went down; by default they are reported and"
        " kept, since a drop is more often an API failure than a real loss",
    )
    args = parser.parse_args()

    lines = args.file.read_text(encoding="utf-8").split("\n")
    changes = []
    skipped = []
    lowered = []

    for items in rows(lines):
        if len(items) < 3:
            continue
        _, first_value = items[0]
        count_line, count_value = items[-1]
        if not COUNT_RE.match(count_value.strip()):
            continue
        found = URL_RE.search(first_value)
        if not found:
            continue
        name = label(first_value)
        try:
            count = count_for(found.group(1))
        except (urllib.error.URLError, ValueError, TimeoutError) as error:
            print(f"warning: {name}: {error}", file=sys.stderr)
            skipped.append(name)
            continue
        if count is None:
            print(f"warning: {name}: unsupported link", file=sys.stderr)
            skipped.append(name)
            continue
        old = int(count_value) if count_value.strip().isdigit() else None
        if old == count:
            continue
        if old is not None and count < old and not args.allow_decrease:
            lowered.append((name, old, count))
            continue
        indent = ITEM_RE.match(lines[count_line]).group(1)
        changes.append((name, count_value, count))
        lines[count_line] = f"{indent}- {count}"

    for name, old, new in changes:
        print(f"{name}: {old} -> {new}")
    for name, old, new in lowered:
        print(f"{name}: {old} -> {new} not written, use --allow-decrease")
    if skipped:
        print(f"Not checked ({len(skipped)}): {', '.join(skipped)}")
    elif not changes and not lowered:
        print("Counts are up to date.")
    if args.check:
        return 1 if changes or skipped or lowered else 0
    if changes:
        stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        lines = [f":modified: {stamp}" if l.startswith(":modified:") else l for l in lines]
        args.file.write_text("\n".join(lines), encoding="utf-8")
        print(f"Updated {args.file}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
