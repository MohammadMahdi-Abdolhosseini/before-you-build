import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/before-you-build/scripts"))

import research
import sources
from fetch import FetchError, Page, PublicFetcher, public_url


def json_page(url, payload):
    return Page(url, "2026-12-14T00:00:00Z", "application/json", json.dumps(payload).encode())


class ResearchTests(unittest.TestCase):
    def test_detects_versions_and_keeps_malformed_manifest_as_warning(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "ProjectSettings").mkdir()
            (root / "Packages").mkdir()
            (root / "ProjectSettings/ProjectVersion.txt").write_text("m_EditorVersion: 6000.4.11f1\n")
            (root / "Packages/manifest.json").write_text('{"dependencies":{"com.unity.multiplayer.center":"1.0.1"}}')
            (root / "package.json").write_text('{"dependencies":{"react":"^19"},"devDependencies":{"vite":"^7"}}')
            (root / "pyproject.toml").write_text('[project]\ndependencies = ["requests>=2", "uvicorn[standard]"]\n')
            report = research.inspect_project(root)
            values = {row["candidate_id"]: row["value"] for row in report["results"]}
            self.assertEqual(values["unity"], "6000.4.11f1")
            self.assertEqual(values["com.unity.multiplayer.center"], "1.0.1")
            self.assertEqual(values["react"], "^19")
            self.assertEqual(values["vite"], "^7")
            self.assertEqual(values["requests"], "requests>=2")
            self.assertEqual(values["uvicorn"], "uvicorn[standard]")
            (root / "package.json").write_text("{")
            partial = research.inspect_project(root)
            self.assertTrue(partial["results"])
            self.assertIn("package.json", partial["warnings"][0])
            (root / "pyproject.toml").write_text('project = "invalid"\n')
            partial = research.inspect_project(root)
            self.assertTrue(partial["results"])
            self.assertIn("pyproject.toml", partial["warnings"][-1])

    def test_reports_empty_project_and_truncation(self):
        with tempfile.TemporaryDirectory() as tmp:
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                self.assertEqual(research.main(["inspect", "--project", tmp]), 0)
            payload = json.loads(stdout.getvalue())
            self.assertEqual(payload["results"], [])
            self.assertTrue(payload["warnings"])
        payload = research.report([{"value": "a" * 1000}] * 20)
        encoded = research.bounded_json(payload, max_bytes=1024)
        self.assertLessEqual(len(encoded.encode()), 1024)
        self.assertTrue(json.loads(encoded)["truncated"])

    def test_inspection_redacts_direct_dependencies(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "pyproject.toml").write_text(
                '[project]\ndependencies = ["private-py @ https://example.com/archive?token=example-secret"]\n'
            )
            (root / "package.json").write_text(json.dumps({"dependencies": {
                "npm-private": "git+https://user:example-secret@example.com/repo.git",
                "ordinary": "^2.1",
            }}))
            encoded = research.bounded_json(research.inspect_project(root))
            self.assertNotIn("example-secret", encoded)
            self.assertIn('"value":"^2.1"', encoded)
            self.assertEqual(encoded.count("[direct dependency]"), 2)

    def test_github_dedupes_case_and_separates_same_name_and_archived(self):
        def fake(url):
            self.assertIn("q=unity+multiplayer", url)
            return json_page(url, {"items": [
                {"full_name": "A/Game", "archived": True},
                {"full_name": "B/Game", "archived": False, "license": {"spdx_id": "MIT"}},
                {"full_name": "b/game"},
            ]})

        results, warnings = sources.collect_github("unity multiplayer", 8, fake)
        self.assertEqual([row["candidate_id"] for row in results], ["github:b/game", "github:a/game"])
        self.assertEqual(results[0]["value"]["license"], "MIT")
        self.assertTrue(results[1]["value"]["archived"])
        self.assertFalse(warnings)

    def test_invalid_fetches_remain_partial(self):
        def fake(url):
            if url.endswith("/blocked"):
                raise FetchError("HTTP 429: rate limited")
            return Page(url, "2026-12-14T00:00:00Z", "text/html",
                        b"<html><script>Unity 5 scripts</script><p>Supports Unity 6.4 and newer.</p></html>")

        results, warnings = sources.verify_sources(
            ["https://example.com/blocked", "https://example.com/docs"],
            ["compatibility", "rating"], fake,
        )
        self.assertIn("rate limited", warnings[0])
        self.assertEqual(results[0]["status"], "unknown")
        self.assertIn("Unity 6.4", results[2]["excerpt"])
        self.assertEqual(results[2]["status"], "observed")
        self.assertEqual(results[3]["status"], "unknown")
        self.assertNotIn("Unity 5", json.dumps(results))

    def test_feedback_prefers_targeted_excerpt_and_keeps_two_excerpts(self):
        def fake(url):
            return Page(url, "2026-12-14T00:00:00Z", "text/plain", (
                "Unity compatibility on Android is supported.\n"
                "Unity 6000.4 supports local testing and network simulation.\n"
                "The license is MIT.\nLicense applies to sample code.\n"
                "Reviewers report easy setup.\n"
            ).encode())

        rows, _ = sources.verify_sources(
            ["https://example.com/docs"], ["compatibility", "license", "feedback"],
            fake, match=["6000.4"],
        )
        self.assertIn("6000.4", rows[0]["excerpt"])
        self.assertEqual(sum("excerpt" in row for row in rows), 2)
        self.assertEqual(rows[2]["status"], "unknown")

    def test_heading_alone_is_not_used_as_evidence(self):
        def fake(url):
            return Page(url, "2026-12-14T00:00:00Z", "text/html",
                        b"<h2>License</h2><p>Released under the MIT license.</p><h2>Rating</h2>")

        rows, _ = sources.verify_sources(["https://example.com/docs"], ["license", "rating"], fake)
        self.assertIn("MIT license", rows[0]["excerpt"])
        self.assertEqual(rows[1]["status"], "unknown")

    def test_optional_extractor_failure_falls_back_to_builtin(self):
        def malformed(*args, **kwargs):
            raise RuntimeError("Optional extractor failed")

        def fake(url):
            return Page(url, "2026-12-14T00:00:00Z", "text/html",
                        b"<html><p>Supports Unity 6.4 and newer.</p></html>")

        with patch.dict(sys.modules, {"trafilatura": SimpleNamespace(extract=malformed)}):
            rows, warnings = sources.verify_sources(["https://example.com/docs"], ["compatibility"], fake)
        self.assertIn("Unity 6.4", rows[0]["excerpt"])
        self.assertFalse(warnings)

    def test_registry_evidence_keeps_version_scope_and_conflicting_licenses(self):
        def fake(url):
            if "npmjs" in url:
                self.assertTrue(url.endswith("/@team%2Ftool/2.0"))
                return json_page(url, {"name": "@team/tool", "version": "2.0", "license": "MIT"})
            return json_page(url, {"info": {"name": "tool", "version": "2.0", "license_expression": "BSD-3-Clause"}})

        npm = sources.registry_url("npm", "@team/tool", "2.0")
        pypi = sources.registry_url("pypi", "tool", "2.0")
        rows, warnings = sources.verify_sources(
            [npm, pypi], ["release", "license", "price"], fake, candidate_id="tool",
        )
        self.assertFalse(warnings)
        self.assertEqual(rows[0]["value"], "2.0")
        self.assertEqual([rows[1]["status"], rows[4]["status"]], ["conflict", "conflict"])
        self.assertEqual([rows[1]["value"], rows[4]["value"]], ["MIT", "BSD-3-Clause"])
        self.assertIsNone(rows[2]["value"])

    def test_transport_rejects_private_dns_and_redirects(self):
        fetcher = PublicFetcher()
        for url in ("file:///etc/hosts", "http://127.0.0.1/", "http://[::1]/",
                    "https://private:secret@example.com/", "https://assetstore.unity.com/packages",
                    "https://example.com:8080/"):
            with self.subTest(url=url), self.assertRaises(FetchError):
                fetcher(url)
        with self.assertRaisesRegex(FetchError, "credentials"):
            public_url("https://example.com/?token=example-secret")
        with patch("fetch.socket.getaddrinfo", return_value=[(2, 1, 6, "", ("127.0.0.1", 443))]):
            with self.assertRaisesRegex(FetchError, "public"):
                fetcher("https://example.com/")
        with patch.object(fetcher, "_request", return_value=(302, "/next", "", b"")) as request:
            with self.assertRaisesRegex(FetchError, "redirect"):
                fetcher("https://example.com/")
            self.assertEqual(request.call_count, 4)
        with patch.object(fetcher, "_request", return_value=(302, "http://127.0.0.1/", "", b"")) as request:
            with self.assertRaisesRegex(FetchError, "public"):
                fetcher("https://example.com/")
            self.assertEqual(request.call_count, 1)

    def test_cache_survives_repeat_fetches_and_refresh_preserves_date(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache = Path(tmp)
            first = PublicFetcher(cache)
            with patch.object(first, "_request", return_value=(200, None, "text/plain", b"first")) as request:
                original = first("https://example.com/")
                self.assertEqual(first("https://example.com/"), original)
                self.assertEqual(request.call_count, 1)
            second = PublicFetcher(cache)
            with patch.object(second, "_request") as request:
                self.assertEqual(second("https://example.com/"), original)
                request.assert_not_called()
            refreshed = PublicFetcher(cache, refresh=True)
            with patch.object(refreshed, "_request", return_value=(200, None, "text/plain", b"second")) as request:
                self.assertEqual(refreshed("https://example.com/").body, b"second")
                request.assert_called_once()

    def test_http_size_limit_before_reading_body(self):
        from fetch import _read_body
        import time
        from unittest.mock import Mock

        response = Mock()
        response.getheader.return_value = "2000"
        with self.assertRaisesRegex(FetchError, "byte limit"):
            _read_body(response, Mock(), 1000, time.monotonic() + 1)
        response.read1.assert_not_called()


if __name__ == "__main__":
    unittest.main()
