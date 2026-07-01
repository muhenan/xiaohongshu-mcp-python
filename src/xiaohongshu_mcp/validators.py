"""Shared validation utilities for publish parameters and images."""

from pathlib import Path
from typing import List, Optional

from loguru import logger


SUPPORTED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}
MAX_TITLE_LENGTH = 40


def validate_title(title: str) -> Optional[str]:
    """Validate a publish title.

    Returns:
        An error message string if invalid, or None if valid.
    """
    if not title.strip():
        return "标题不能为空"
    if len(title) > MAX_TITLE_LENGTH:
        return f"标题长度不能超过{MAX_TITLE_LENGTH}个字符"
    return None


def validate_content(content: str) -> Optional[str]:
    """Validate publish content body.

    Returns:
        An error message string if invalid, or None if valid.
    """
    if not content.strip():
        return "正文内容不能为空"
    return None


def validate_image_paths(image_paths: List[str], check_existence: bool = True) -> Optional[str]:
    """Validate a list of image paths.

    Args:
        image_paths: List of file paths to validate.
        check_existence: Whether to check that files exist on disk.

    Returns:
        An error message string if invalid, or None if valid.
    """
    if not image_paths:
        return "必须提供至少一个图片"

    if not check_existence:
        return None

    for image_path in image_paths:
        path = Path(image_path)
        if not path.exists():
            return f"图片文件不存在: {image_path}"
        if not path.is_file():
            return f"路径不是文件: {image_path}"
        if path.suffix.lower() not in SUPPORTED_IMAGE_EXTENSIONS:
            return f"不支持的图片格式: {image_path}"

    return None


def validate_publish_params(
    title: str,
    content: str,
    image_paths: List[str],
    check_existence: bool = True,
) -> Optional[str]:
    """Validate all publish parameters at once.

    Args:
        title: The post title.
        content: The post body content.
        image_paths: List of image file paths.
        check_existence: Whether to verify image files exist on disk.

    Returns:
        An error message string for the first validation failure, or None if all valid.
    """
    error = validate_title(title)
    if error:
        return error

    error = validate_content(content)
    if error:
        return error

    error = validate_image_paths(image_paths, check_existence=check_existence)
    if error:
        return error

    return None
