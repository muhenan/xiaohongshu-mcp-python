"""Tests for xiaohongshu/login.py - XiaohongshuLogin."""

from unittest.mock import AsyncMock, MagicMock, PropertyMock, patch

import pytest

from xiaohongshu_mcp.xiaohongshu.login import XiaohongshuLogin


@pytest.fixture
def mock_page():
    """Create a mock Playwright Page object."""
    page = AsyncMock()
    page.url = "https://www.xiaohongshu.com/explore"
    page.goto = AsyncMock()
    page.wait_for_load_state = AsyncMock()
    page.query_selector = AsyncMock(return_value=None)
    page.query_selector_all = AsyncMock(return_value=[])
    page.content = AsyncMock(return_value="<html></html>")
    page.wait_for_selector = AsyncMock()
    page.title = AsyncMock(return_value="xiaohongshu")
    return page


@pytest.fixture
def login_handler(mock_page):
    return XiaohongshuLogin(mock_page)


class TestXiaohongshuLoginInit:
    def test_base_url(self, login_handler):
        assert login_handler.base_url == "https://www.xiaohongshu.com/explore"

    def test_login_indicator(self, login_handler):
        assert login_handler.login_indicator == ".main-container .user .link-wrapper .channel"

    def test_page_stored(self, mock_page):
        handler = XiaohongshuLogin(mock_page)
        assert handler.page is mock_page


class TestCheckLoginWithMultipleMethods:
    @pytest.mark.asyncio
    async def test_logged_in_via_primary_indicator(self, login_handler, mock_page):
        mock_element = MagicMock()
        mock_page.query_selector = AsyncMock(return_value=mock_element)
        result = await login_handler._check_login_with_multiple_methods()
        assert result is True

    @pytest.mark.asyncio
    async def test_logged_in_via_user_avatar(self, login_handler, mock_page):
        call_count = 0

        async def side_effect(selector):
            nonlocal call_count
            call_count += 1
            # First call is the primary indicator - return None
            if call_count == 1:
                return None
            # Second call is ".user-avatar" - return a mock element
            if call_count == 2:
                return MagicMock()
            return None

        mock_page.query_selector = AsyncMock(side_effect=side_effect)
        result = await login_handler._check_login_with_multiple_methods()
        assert result is True

    @pytest.mark.asyncio
    async def test_logged_in_via_page_content(self, login_handler, mock_page):
        mock_page.query_selector = AsyncMock(return_value=None)
        mock_page.content = AsyncMock(return_value="<html>个人主页</html>")
        result = await login_handler._check_login_with_multiple_methods()
        assert result is True

    @pytest.mark.asyncio
    async def test_logged_in_via_content_keyword_publish(self, login_handler, mock_page):
        mock_page.query_selector = AsyncMock(return_value=None)
        mock_page.content = AsyncMock(return_value="<html>发布</html>")
        result = await login_handler._check_login_with_multiple_methods()
        assert result is True

    @pytest.mark.asyncio
    async def test_not_logged_in_login_redirect(self, login_handler, mock_page):
        mock_page.query_selector = AsyncMock(return_value=None)
        mock_page.content = AsyncMock(return_value="<html></html>")
        mock_page.url = "https://www.xiaohongshu.com/login"
        result = await login_handler._check_login_with_multiple_methods()
        assert result is False

    @pytest.mark.asyncio
    async def test_not_logged_in_no_indicators(self, login_handler, mock_page):
        mock_page.query_selector = AsyncMock(return_value=None)
        mock_page.content = AsyncMock(return_value="<html>Nothing special</html>")
        mock_page.url = "https://www.xiaohongshu.com/explore"
        result = await login_handler._check_login_with_multiple_methods()
        assert result is False


class TestCheckLoginStatus:
    @pytest.mark.asyncio
    async def test_check_login_calls_goto(self, login_handler, mock_page):
        mock_page.query_selector = AsyncMock(return_value=MagicMock())
        await login_handler.check_login_status()
        mock_page.goto.assert_called_once_with(
            "https://www.xiaohongshu.com/explore", timeout=15000
        )

    @pytest.mark.asyncio
    async def test_check_login_exception_returns_false(self, login_handler, mock_page):
        mock_page.goto = AsyncMock(side_effect=Exception("Network error"))
        result = await login_handler.check_login_status()
        assert result is False


class TestLogout:
    @pytest.mark.asyncio
    async def test_logout_returns_true(self, login_handler):
        result = await login_handler.logout()
        assert result is True
