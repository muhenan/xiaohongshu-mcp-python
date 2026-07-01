"""Tests for server.py - MCP tool validation logic."""

import pytest
import pytest_asyncio

from xiaohongshu_mcp.server import xiaohongshu_publish


@pytest.mark.asyncio
class TestXiaohongshuPublishValidation:
    """Test the input validation in the xiaohongshu_publish MCP tool.

    These tests only exercise the synchronous validation at the top of
    xiaohongshu_publish, which returns error strings before any browser
    interaction.
    """

    async def test_empty_title(self):
        result = await xiaohongshu_publish(
            title="   ", content="content", image_paths=["img.jpg"]
        )
        assert "标题不能为空" in result

    async def test_title_too_long(self):
        result = await xiaohongshu_publish(
            title="A" * 41, content="content", image_paths=["img.jpg"]
        )
        assert "标题长度不能超过40个字符" in result

    async def test_empty_content(self):
        result = await xiaohongshu_publish(
            title="Title", content="   ", image_paths=["img.jpg"]
        )
        assert "正文内容不能为空" in result

    async def test_no_images(self):
        result = await xiaohongshu_publish(
            title="Title", content="content", image_paths=[]
        )
        assert "必须提供至少一个图片" in result

    async def test_title_exactly_40_chars_passes_validation(self):
        """Title of exactly 40 chars should pass title validation.
        It will fail later (browser) but not on title length check.
        """
        result = await xiaohongshu_publish(
            title="A" * 40, content="content", image_paths=["img.jpg"]
        )
        # Should NOT contain title-related error
        assert "标题不能为空" not in result
        assert "标题长度不能超过40个字符" not in result
