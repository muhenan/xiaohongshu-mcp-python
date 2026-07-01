"""Tests for browser/cookies.py - CookieManager."""

import json
import os
from pathlib import Path

import pytest

from xiaohongshu_mcp.browser.cookies import CookieManager


class TestCookieManagerInit:
    def test_default_cookie_path(self):
        manager = CookieManager()
        expected = Path.home() / ".xiaohongshu_mcp" / "cookies.json"
        assert manager.cookie_file == expected

    def test_custom_cookie_path(self, tmp_path):
        custom_path = str(tmp_path / "custom_cookies.json")
        manager = CookieManager(cookie_file=custom_path)
        assert manager.cookie_file == Path(custom_path)

    def test_creates_parent_directory(self, tmp_path):
        nested = tmp_path / "a" / "b" / "cookies.json"
        CookieManager(cookie_file=str(nested))
        assert nested.parent.exists()


class TestSaveCookies:
    def test_save_cookies_creates_file(self, tmp_cookie_file, sample_cookies):
        manager = CookieManager(cookie_file=tmp_cookie_file)
        manager.save_cookies(sample_cookies)
        assert Path(tmp_cookie_file).exists()

    def test_save_cookies_content(self, tmp_cookie_file, sample_cookies):
        manager = CookieManager(cookie_file=tmp_cookie_file)
        manager.save_cookies(sample_cookies)

        with open(tmp_cookie_file, "r", encoding="utf-8") as f:
            saved = json.load(f)
        assert saved == sample_cookies

    def test_save_empty_cookies(self, tmp_cookie_file):
        manager = CookieManager(cookie_file=tmp_cookie_file)
        manager.save_cookies([])

        with open(tmp_cookie_file, "r", encoding="utf-8") as f:
            saved = json.load(f)
        assert saved == []

    def test_save_cookies_overwrites_existing(self, tmp_cookie_file, sample_cookies):
        manager = CookieManager(cookie_file=tmp_cookie_file)
        manager.save_cookies(sample_cookies)
        new_cookies = [{"name": "new", "value": "cookie"}]
        manager.save_cookies(new_cookies)

        with open(tmp_cookie_file, "r", encoding="utf-8") as f:
            saved = json.load(f)
        assert saved == new_cookies

    def test_save_cookies_unicode(self, tmp_cookie_file):
        manager = CookieManager(cookie_file=tmp_cookie_file)
        cookies = [{"name": "user", "value": "测试用户"}]
        manager.save_cookies(cookies)

        with open(tmp_cookie_file, "r", encoding="utf-8") as f:
            saved = json.load(f)
        assert saved[0]["value"] == "测试用户"

    def test_save_cookies_raises_on_write_error(self, tmp_path):
        # Point to a directory instead of a file to trigger write error
        cookie_dir = tmp_path / "cookies.json"
        cookie_dir.mkdir()
        manager = CookieManager(cookie_file=str(cookie_dir))
        with pytest.raises(Exception):
            manager.save_cookies([{"name": "a"}])


class TestLoadCookies:
    def test_load_cookies_returns_saved_data(self, tmp_cookie_file, sample_cookies):
        manager = CookieManager(cookie_file=tmp_cookie_file)
        manager.save_cookies(sample_cookies)
        loaded = manager.load_cookies()
        assert loaded == sample_cookies

    def test_load_cookies_nonexistent_file(self, tmp_path):
        manager = CookieManager(cookie_file=str(tmp_path / "nonexistent.json"))
        loaded = manager.load_cookies()
        assert loaded == []

    def test_load_cookies_invalid_json(self, tmp_cookie_file):
        with open(tmp_cookie_file, "w") as f:
            f.write("not valid json{{{")
        manager = CookieManager(cookie_file=tmp_cookie_file)
        loaded = manager.load_cookies()
        assert loaded == []

    def test_load_cookies_empty_file(self, tmp_cookie_file):
        with open(tmp_cookie_file, "w") as f:
            f.write("")
        manager = CookieManager(cookie_file=tmp_cookie_file)
        loaded = manager.load_cookies()
        assert loaded == []


class TestClearCookies:
    def test_clear_cookies_removes_file(self, tmp_cookie_file, sample_cookies):
        manager = CookieManager(cookie_file=tmp_cookie_file)
        manager.save_cookies(sample_cookies)
        assert Path(tmp_cookie_file).exists()
        manager.clear_cookies()
        assert not Path(tmp_cookie_file).exists()

    def test_clear_cookies_nonexistent_file(self, tmp_path):
        manager = CookieManager(cookie_file=str(tmp_path / "nonexistent.json"))
        # Should not raise
        manager.clear_cookies()

    def test_clear_then_load(self, tmp_cookie_file, sample_cookies):
        manager = CookieManager(cookie_file=tmp_cookie_file)
        manager.save_cookies(sample_cookies)
        manager.clear_cookies()
        loaded = manager.load_cookies()
        assert loaded == []
