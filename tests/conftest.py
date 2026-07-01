"""Shared fixtures for tests."""

import pytest


@pytest.fixture
def tmp_cookie_file(tmp_path):
    """Provide a temporary cookie file path."""
    return str(tmp_path / "cookies.json")


@pytest.fixture
def sample_cookies():
    """Sample cookie data for testing."""
    return [
        {"name": "session_id", "value": "abc123", "domain": ".xiaohongshu.com", "path": "/"},
        {"name": "user_token", "value": "xyz789", "domain": ".xiaohongshu.com", "path": "/"},
    ]


@pytest.fixture
def tmp_image_files(tmp_path):
    """Create temporary image files for testing."""
    files = []
    for ext in [".jpg", ".png", ".jpeg"]:
        f = tmp_path / f"test_image{ext}"
        f.write_bytes(b"\x89PNG\r\n\x1a\n")  # minimal PNG header bytes
        files.append(str(f))
    return files
