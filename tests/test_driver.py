"""Tests for browser/driver.py - BrowserManager."""

from unittest.mock import patch, MagicMock

import pytest

from xiaohongshu_mcp.browser.driver import BrowserManager


class TestBrowserManagerInit:
    def test_default_init(self):
        manager = BrowserManager()
        assert manager.headless is False
        assert manager.chrome_path is None
        assert manager.cookie_manager is not None

    def test_headless_mode(self):
        manager = BrowserManager(headless=True)
        assert manager.headless is True

    def test_custom_chrome_path(self):
        manager = BrowserManager(chrome_path="/usr/bin/chromium")
        assert manager.chrome_path == "/usr/bin/chromium"

    def test_headless_and_chrome_path(self):
        manager = BrowserManager(headless=True, chrome_path="/opt/chrome")
        assert manager.headless is True
        assert manager.chrome_path == "/opt/chrome"

    def test_cookie_manager_type(self):
        from xiaohongshu_mcp.browser.cookies import CookieManager
        manager = BrowserManager()
        assert isinstance(manager.cookie_manager, CookieManager)
