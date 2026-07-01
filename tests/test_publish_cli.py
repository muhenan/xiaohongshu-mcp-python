"""Tests for publish.py - validate_args function."""

import argparse
from pathlib import Path
from types import SimpleNamespace

import pytest

from xiaohongshu_mcp.publish import validate_args


def _make_args(title="Test Title", content="Test content", images=None):
    """Helper to create an args namespace mimicking argparse output."""
    return SimpleNamespace(title=title, content=content, images=images or [])


class TestValidateArgsTitle:
    def test_valid_title(self, tmp_image_files):
        args = _make_args(title="Valid Title", images=tmp_image_files)
        assert validate_args(args) is True

    def test_empty_title(self, tmp_image_files):
        args = _make_args(title="   ", images=tmp_image_files)
        assert validate_args(args) is False

    def test_title_too_long(self, tmp_image_files):
        args = _make_args(title="A" * 41, images=tmp_image_files)
        assert validate_args(args) is False

    def test_title_exactly_40_chars(self, tmp_image_files):
        args = _make_args(title="A" * 40, images=tmp_image_files)
        assert validate_args(args) is True

    def test_title_with_unicode(self, tmp_image_files):
        args = _make_args(title="测试标题", images=tmp_image_files)
        assert validate_args(args) is True


class TestValidateArgsContent:
    def test_empty_content(self, tmp_image_files):
        args = _make_args(content="   ", images=tmp_image_files)
        assert validate_args(args) is False

    def test_valid_content(self, tmp_image_files):
        args = _make_args(content="Some valid content here", images=tmp_image_files)
        assert validate_args(args) is True


class TestValidateArgsImages:
    def test_no_images(self):
        args = _make_args(images=[])
        assert validate_args(args) is False

    def test_valid_images(self, tmp_image_files):
        args = _make_args(images=tmp_image_files)
        assert validate_args(args) is True

    def test_nonexistent_image(self):
        args = _make_args(images=["/nonexistent/image.jpg"])
        assert validate_args(args) is False

    def test_image_is_directory(self, tmp_path):
        d = tmp_path / "not_a_file.jpg"
        d.mkdir()
        args = _make_args(images=[str(d)])
        assert validate_args(args) is False

    def test_unsupported_format(self, tmp_path):
        f = tmp_path / "image.bmp"
        f.write_bytes(b"BM")
        args = _make_args(images=[str(f)])
        assert validate_args(args) is False

    def test_supported_formats(self, tmp_path):
        for ext in [".jpg", ".jpeg", ".png", ".gif", ".webp"]:
            f = tmp_path / f"img{ext}"
            f.write_bytes(b"\x00")
            args = _make_args(images=[str(f)])
            assert validate_args(args) is True, f"Format {ext} should be supported"

    def test_mixed_valid_and_invalid_images(self, tmp_path):
        valid = tmp_path / "good.png"
        valid.write_bytes(b"\x00")
        args = _make_args(images=[str(valid), "/nonexistent/bad.jpg"])
        assert validate_args(args) is False
