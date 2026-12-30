#!/usr/bin/env python3
"""
Update AltStore source.json by checking upstream GitHub Releases or official AltStore JSON sources.
Regenerate myself.json from the selected apps in the resulting source.

This template is designed for an "index-style" AltStore repo:
- It links IPA downloads directly to upstream GitHub Release assets or official upstream sources.
- It does not mirror/re-upload third-party IPA files.

apps.json format:

[
  {
    "name": "Example App",
    "github": "owner/repo",
    "assetRegex": ".*\\.ipa$",
    "includePrereleases": false,
    "releaseLimit": 30
  },
  {
    "name": "Upstream Source App",
    "sourceURL": "https://example.com/apps.json",
    "bundleIdentifier": "com.example.app"
  }
]
"""

from __future__ import annotations

import io
import json
import os
import plistlib
import re
import shutil
import tempfile
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
SOURCE_PATH = ROOT / "source.json"
MYSELF_PATH = ROOT / "myself.json"
APPS_PATH = ROOT / "apps.json"
MYSELF_APP_NAMES = ("PiliPlus", "Simple Live", "VeneraNext", "Swipt", "Aidoku", "Feather", "MeloX")


def request_json(url: str, *, github_api: bool = True) -> Any:
    headers = {
        "User-Agent": "altstore-repo-updater",
    }
    if github_api:
        headers["Accept"] = "application/vnd.github+json"
        headers["X-GitHub-Api-Version"] = "2022-11-28"
        token = os.environ.get("GITHUB_TOKEN")
        if token:
            headers["Authorization"] = f"Bearer {token}"
    else:
        headers["Accept"] = "application/json"

    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=60) as response:
        return json.load(response)


def download_file(url: str, path: Path) -> None:
    headers = {"User-Agent": "altstore-repo-updater"}
    # browser_download_url for public assets usually does not need Authorization.
    # Keeping token out avoids problems with release asset redirects.
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=300) as response, path.open("wb") as out:
        shutil.copyfileobj(response, out, length=1024 * 1024)


class _RangeNotSupportedError(RuntimeError):
    pass


class _HTTPRangeReader(io.RawIOBase):
    def __init__(self, url: str) -> None:
        self._headers = {"User-Agent": "altstore-repo-updater"}
        req = urllib.request.Request(url, method="HEAD", headers=self._headers)
        with urllib.request.urlopen(req, timeout=60) as response:
            self.url = response.geturl()
            content_length = response.headers.get("Content-Length")
            if not content_length:
                raise _RangeNotSupportedError("Missing Content-Length header")
            self.size = int(content_length)
            if self.size <= 0:
                raise _RangeNotSupportedError("Non-positive Content-Length")
        self._pos = 0

    def readable(self) -> bool:
        return True

    def seekable(self) -> bool:
        return True

    def seek(self, offset: int, whence: int = io.SEEK_SET) -> int:
        if whence == io.SEEK_SET:
            new_pos = offset
        elif whence == io.SEEK_CUR:
            new_pos = self._pos + offset
        elif whence == io.SEEK_END:
            new_pos = self.size + offset
        else:
            raise ValueError(f"Unsupported whence: {whence}")
        if new_pos < 0:
            raise ValueError("Negative seek position")
        self._pos = new_pos
        return self._pos

    def tell(self) -> int:
        return self._pos

    def readinto(self, b: bytearray | memoryview) -> int:
        if self._pos >= self.size:
            return 0
        end = min(self.size - 1, self._pos + len(b) - 1)
        headers = dict(self._headers)
        headers["Range"] = f"bytes={self._pos}-{end}"
        req = urllib.request.Request(self.url, headers=headers)
        with urllib.request.urlopen(req, timeout=60) as response:
            if response.status != 206:
                raise _RangeNotSupportedError(f"Expected HTTP 206, got {response.status}")
            data = response.read()
        count = len(data)
        b[:count] = data
        self._pos += count
        return count


def find_releases(repo: str, include_prereleases: bool, release_limit: int) -> list[dict[str, Any]]:
    limit = max(1, min(release_limit, 100))
    releases = request_json(f"https://api.github.com/repos/{repo}/releases?per_page={limit}")

    if include_prereleases:
        return [r for r in releases if not r.get("draft")]

    return [r for r in releases if not r.get("draft") and not r.get("prerelease")]


def pick_ipa_asset(release: dict[str, Any], asset_regex: str) -> dict[str, Any] | None:
    pattern = re.compile(asset_regex, re.IGNORECASE)
    for asset in release.get("assets", []):
        name = asset.get("name", "")
        if pattern.fullmatch(name) or pattern.search(name):
            return asset
    return None


def read_ipa_info_from_zip(zf: zipfile.ZipFile, label: str) -> dict[str, str | None]:
    plist_candidates = [
        name for name in zf.namelist()
        if name.startswith("Payload/") and name.endswith(".app/Info.plist")
    ]
    if not plist_candidates:
        raise RuntimeError(f"No Payload/*.app/Info.plist found in {label}")

    # Prefer the shallowest .app Info.plist.
    plist_name = sorted(plist_candidates, key=lambda p: p.count("/"))[0]

    with zf.open(plist_name) as f:
        info = plistlib.load(f)

    return {
        "name": info.get("CFBundleDisplayName") or info.get("CFBundleName"),
        "bundleIdentifier": info.get("CFBundleIdentifier"),
        "version": info.get("CFBundleShortVersionString"),
        "buildVersion": info.get("CFBundleVersion"),
        "minOSVersion": info.get("MinimumOSVersion"),
    }


def read_ipa_info(ipa_path: Path) -> dict[str, str | None]:
    with zipfile.ZipFile(ipa_path) as zf:
        return read_ipa_info_from_zip(zf, ipa_path.name)


def read_ipa_info_from_url(ipa_url: str, filename: str, label: str) -> tuple[dict[str, str | None], int]:
    try:
        raw_reader = _HTTPRangeReader(ipa_url)
        buffered = io.BufferedReader(raw_reader, buffer_size=131072)
        with zipfile.ZipFile(buffered) as zf:
            app_info = read_ipa_info_from_zip(zf, filename)
        print(f"[inspect] {label}: {filename} (HTTP Range)")
        return app_info, raw_reader.size
    except Exception:
        with tempfile.TemporaryDirectory() as tmp:
            ipa_path = Path(tmp) / filename
            print(f"[download] {label}: {filename}")
            download_file(ipa_url, ipa_path)
            return read_ipa_info(ipa_path), ipa_path.stat().st_size


def parse_release_limit(config: dict[str, Any]) -> int:
    try:
        return int(config.get("releaseLimit", 20))
    except (TypeError, ValueError):
        return 20


def default_icon_url(config: dict[str, Any]) -> str:
    repo = config.get("github")
    if repo and "/" in repo:
        owner = repo.split("/", 1)[0]
        return f"https://github.com/{owner}.png"
    return ""


def sync_app_metadata(app: dict[str, Any], app_info: dict[str, str | None], config: dict[str, Any]) -> bool:
    name = config.get("name") or app_info.get("name") or app["bundleIdentifier"]
    app_permissions = config.get("appPermissions", app.get("appPermissions", {"entitlements": [], "privacy": {}}))
    repo = config.get("github")
    upstream_label = repo or config.get("sourceURL") or name
    default_developer = repo.split("/")[0] if repo and "/" in repo else name
    default_subtitle = "下载来自原作者 GitHub Releases" if repo else "下载来自上游官方软件源"
    default_description = (
        f"此条目为非官方精选索引。IPA 文件来自 {repo} 的 GitHub Releases。"
        if repo
        else f"此条目为非官方精选索引。IPA 文件来自上游官方源 {upstream_label}。"
    )

    fields = {
        "name": name,
        "developerName": config.get("developerName") or default_developer,
        "subtitle": config.get("subtitle") or default_subtitle,
        "localizedDescription": config.get("description") or default_description,
        "iconURL": config.get("iconURL") or app.get("iconURL") or default_icon_url(config),
        "tintColor": config.get("tintColor", app.get("tintColor", "#4185A9")),
        "category": config.get("category", app.get("category", "utilities")),
        "screenshots": config.get("screenshots", app.get("screenshots", [])),
        "appPermissions": app_permissions,
    }

    changed = False
    for key, value in fields.items():
        if app.get(key) != value:
            app[key] = value
            changed = True

    if "versions" not in app:
        app["versions"] = []
        changed = True

    return changed


def ensure_app_entry(source: dict[str, Any], app_info: dict[str, str | None], config: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    bundle_id = app_info["bundleIdentifier"]
    if not bundle_id:
        label = config.get("github") or config.get("sourceURL") or config.get("name")
        raise RuntimeError(f"Cannot find CFBundleIdentifier for {label}")

    for app in source.setdefault("apps", []):
        if app.get("bundleIdentifier") == bundle_id:
            changed = sync_app_metadata(app, app_info, config)
            if bundle_id not in source.setdefault("featuredApps", []):
                source["featuredApps"].append(bundle_id)
                changed = True
            return app, changed

    app = {
        "bundleIdentifier": bundle_id,
        "versions": [],
    }
    sync_app_metadata(app, app_info, config)
    source["apps"].append(app)

    if bundle_id not in source.setdefault("featuredApps", []):
        source["featuredApps"].append(bundle_id)

    return app, True


def version_exists(app: dict[str, Any], version: str, build_version: str) -> bool:
    for item in app.get("versions", []):
        if item.get("version") == version and item.get("buildVersion") == build_version:
            return True
    return False


def update_from_altstore_source(source: dict[str, Any], config: dict[str, Any]) -> bool:
    source_url = config["sourceURL"]
    target_bundle_id = config.get("bundleIdentifier")
    target_name = config.get("name")
    asset_regex = config.get("assetRegex")
    pattern = re.compile(asset_regex, re.IGNORECASE) if asset_regex else None

    upstream = request_json(source_url, github_api=False)
    upstream_apps = upstream.get("apps", []) if isinstance(upstream, dict) else []
    upstream_app = None
    for candidate in upstream_apps:
        if target_bundle_id and candidate.get("bundleIdentifier") == target_bundle_id:
            upstream_app = candidate
            break
        if not target_bundle_id and target_name and candidate.get("name") == target_name:
            upstream_app = candidate
            break

    if not upstream_app:
        print(f"[skip] {source_url}: app not found ({target_bundle_id or target_name})")
        return False

    upstream_versions = list(upstream_app.get("versions") or [])
    if not upstream_versions and upstream_app.get("downloadURL"):
        upstream_versions = [
            {
                "version": upstream_app.get("version"),
                "date": upstream_app.get("versionDate"),
                "localizedDescription": upstream_app.get("versionDescription"),
                "downloadURL": upstream_app.get("downloadURL"),
                "size": upstream_app.get("size"),
            }
        ]

    for item in upstream_versions:
        ipa_url = item.get("downloadURL")
        if not ipa_url:
            continue
        filename = Path(urllib.parse.urlparse(ipa_url).path).name or "app.ipa"
        if pattern and not (pattern.fullmatch(filename) or pattern.search(filename)):
            continue

        app_info, ipa_size = read_ipa_info_from_url(
            ipa_url,
            filename,
            target_bundle_id or target_name or source_url,
        )

        version = app_info.get("version")
        build_version = app_info.get("buildVersion")
        if not version or not build_version:
            raise RuntimeError(f"Cannot find version/buildVersion in IPA for {source_url}")

        app, metadata_changed = ensure_app_entry(source, app_info, config)
        if version_exists(app, version, build_version):
            print(f"[ok] {target_bundle_id or target_name}: already has {version} ({build_version})")
            return metadata_changed

        description = (item.get("localizedDescription") or f"Updated from {source_url}").strip()
        description = f"{description}\n\nUpstream source: {source_url}"
        if len(description) > 4000:
            description = description[:3900] + "\n\n…"

        version_entry: dict[str, Any] = {
            "version": version,
            "buildVersion": build_version,
            "date": (item.get("date") or "")[:10],
            "localizedDescription": description,
            "downloadURL": ipa_url,
            "size": int(ipa_size or item.get("size") or 0),
        }

        if app_info.get("minOSVersion"):
            version_entry["minOSVersion"] = app_info["minOSVersion"]

        versions = [
            existing for existing in app.get("versions", [])
            if existing.get("downloadURL") != ipa_url
        ]
        versions.insert(0, version_entry)
        app["versions"] = versions
        print(f"[update] {target_bundle_id or target_name}: added {version} ({build_version})")
        return True

    print(f"[skip] {source_url}: no matching IPA downloadURL for {target_bundle_id or target_name}")
    return False


def update_one(source: dict[str, Any], config: dict[str, Any]) -> bool:
    if config.get("sourceURL") and not config.get("github"):
        return update_from_altstore_source(source, config)

    repo = config["github"]
    asset_regex = config.get("assetRegex", r".*\.ipa$")
    include_prereleases = bool(config.get("includePrereleases", False))
    release_limit = parse_release_limit(config)

    releases = find_releases(repo, include_prereleases, release_limit)
    if not releases:
        print(f"[skip] {repo}: no releases")
        return False

    for release in releases:
        asset = pick_ipa_asset(release, asset_regex)
        if not asset:
            continue

        ipa_url = asset["browser_download_url"]
        app_info, _ = read_ipa_info_from_url(ipa_url, asset["name"], repo)

        version = app_info.get("version")
        build_version = app_info.get("buildVersion")
        if not version or not build_version:
            raise RuntimeError(f"Cannot find version/buildVersion in IPA for {repo}")

        app, metadata_changed = ensure_app_entry(source, app_info, config)
        if version_exists(app, version, build_version):
            print(f"[ok] {repo}: already has {version} ({build_version})")
            return metadata_changed

        description = release.get("body") or f"Updated from {repo} {release.get('tag_name', '')}".strip()
        if release.get("html_url"):
            description = f"{description}\n\nUpstream release: {release['html_url']}"

        # AltStore descriptions should stay reasonably short. Keep release notes but cap very long bodies.
        if len(description) > 4000:
            description = description[:3900] + "\n\n…"

        version_entry: dict[str, Any] = {
            "version": version,
            "buildVersion": build_version,
            "date": (release.get("published_at") or release.get("created_at") or "")[:10],
            "localizedDescription": description,
            "downloadURL": ipa_url,
            "size": int(asset.get("size") or 0),
        }

        if app_info.get("minOSVersion"):
            version_entry["minOSVersion"] = app_info["minOSVersion"]

        versions = [
            item for item in app.get("versions", [])
            if item.get("downloadURL") != ipa_url
        ]
        versions.insert(0, version_entry)
        app["versions"] = versions
        print(f"[update] {repo}: added {version} ({build_version})")
        return True

    print(f"[skip] {repo}: no IPA asset matched {asset_regex}")
    return False


def build_myself_source(source: dict[str, Any]) -> dict[str, Any]:
    apps_by_name = {app["name"]: app for app in source["apps"]}
    missing = [name for name in MYSELF_APP_NAMES if name not in apps_by_name]
    if missing:
        raise RuntimeError(f"Cannot generate myself.json; missing apps: {', '.join(missing)}")

    apps = [apps_by_name[name] for name in MYSELF_APP_NAMES]
    return {
        "name": f"{source['name']} Myself",
        "identifier": f"{source['identifier']}.myself",
        "iconURL": source["iconURL"],
        "tintColor": source["tintColor"],
        "featuredApps": [app["bundleIdentifier"] for app in apps],
        "apps": apps,
        "news": [],
    }


def main() -> None:
    source = json.loads(SOURCE_PATH.read_text(encoding="utf-8"))
    apps = json.loads(APPS_PATH.read_text(encoding="utf-8"))

    changed = False
    for config in apps:
        # Ignore placeholder entry.
        if config.get("github") == "owner/repo":
            print("[skip] placeholder owner/repo")
            continue

        try:
            changed = update_one(source, config) or changed
        except Exception as exc:
            label = config.get("github") or config.get("sourceURL") or config.get("name")
            print(f"[error] {label}: {exc}")
            # Continue with other apps instead of failing the whole source.
            # Change this to `raise` if you prefer strict failures.

    myself_json = json.dumps(build_myself_source(source), ensure_ascii=False, indent=2) + "\n"
    try:
        previous_myself_json = MYSELF_PATH.read_text(encoding="utf-8")
    except FileNotFoundError:
        previous_myself_json = None

    if changed:
        SOURCE_PATH.write_text(
            json.dumps(source, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print("[done] source.json updated")

    if myself_json != previous_myself_json:
        MYSELF_PATH.write_text(myself_json, encoding="utf-8")
        print("[done] myself.json updated")
    elif not changed:
        print("[done] no changes")


if __name__ == "__main__":
    main()
