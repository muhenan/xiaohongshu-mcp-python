"""Tests for xiaohongshu/publish.py - XiaohongshuPublish._validate_images."""

from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

from xiaohongshu_mcp.xiaohongshu.publish import XiaohongshuPublish


@pytest.fixture
def publisher():
    """Create a XiaohongshuPublish instance with a mock page."""
    mock_page = MagicMock()
    return XiaohongshuPublish(mock_page)


class TestValidateImages:
    def test_empty_list(self, publisher):
        assert publisher._validate_images([]) is False

    def test_valid_images(self, publisher, tmp_image_files):
        assert publisher._validate_images(tmp_image_files) is True

    def test_nonexistent_file(self, publisher):
        assert publisher._validate_images(["/nonexistent/img.jpg"]) is False

    def test_path_is_directory(self, publisher, tmp_path):
        d = tmp_path / "somedir"
        d.mkdir()
        assert publisher._validate_images([str(d)]) is False

    def test_mixed_valid_and_nonexistent(self, publisher, tmp_image_files):
        paths = tmp_image_files + ["/nonexistent/missing.png"]
        assert publisher._validate_images(paths) is False

    def test_single_valid_image(self, publisher, tmp_path):
        f = tmp_path / "single.png"
        f.write_bytes(b"\x00")
        assert publisher._validate_images([str(f)]) is True


class TestPublishInit:
    def test_publish_url(self, publisher):
        assert publisher.publish_url == "https://creator.xiaohongshu.com/publish/publish?source=official"

    def test_page_stored(self):
        mock_page = MagicMock()
        p = XiaohongshuPublish(mock_page)
        assert p.page is mock_page
