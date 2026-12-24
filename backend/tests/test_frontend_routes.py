"""Regression tests for SPA deep-link serving and fallback HTML."""

import os
import re
from pathlib import Path

from fastapi.testclient import TestClient

from app import main as app_main

REPO_ROOT = Path(__file__).resolve().parents[2]
PUBLIC_DIR = REPO_ROOT / "public"
JS_ASSET_RE = re.compile(r'(/assets/[^"\'\s>]+\.js)')


def _assert_js_assets_exist(html: str) -> None:
    refs = JS_ASSET_RE.findall(html)
    for ref in refs:
        asset_path = PUBLIC_DIR / ref.lstrip("/")
        assert asset_path.is_file(), f"Referenced JS bundle missing on disk: {ref} ({asset_path})"


def test_dashboard_serves_valid_bundle():
    client = TestClient(app_main.app)
    resp = client.get("/dashboard")
    assert resp.status_code == 200
    _assert_js_assets_exist(resp.text)


def test_dashboard_fallback_without_frontend_dist_has_no_missing_bundles(monkeypatch):
    monkeypatch.setattr(app_main, "frontend_dist", os.path.join(str(REPO_ROOT), "__missing_dist__"))
    client = TestClient(app_main.app)
    resp = client.get("/dashboard")
    assert resp.status_code == 200
    _assert_js_assets_exist(resp.text)
