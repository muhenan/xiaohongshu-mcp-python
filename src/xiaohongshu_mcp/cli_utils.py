"""Shared CLI utilities: common argument parsers and the browser-session helper."""

import argparse
import asyncio
import sys
from typing import Optional

from loguru import logger
from playwright.async_api import Page

from .browser.driver import BrowserManager
from .xiaohongshu.login import XiaohongshuLogin


def add_browser_args(parser: argparse.ArgumentParser) -> None:
    """Add the common --chrome-path and --headless arguments to a parser."""
    parser.add_argument(
        "--chrome-path",
        type=str,
        help="Chrome浏览器可执行文件路径",
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="使用无头模式",
    )


async def run_with_browser(
    headless: bool,
    chrome_path: Optional[str],
    callback,
) -> None:
    """Create a BrowserManager, open a page, and invoke *callback(page, browser_manager)*.

    This encapsulates the repeated pattern of:
      1. Construct BrowserManager
      2. ``async with browser_manager.get_page() as page``
      3. Run task-specific logic inside the context

    Args:
        headless: Whether to run the browser in headless mode.
        chrome_path: Optional path to a Chrome executable.
        callback: An async callable ``(page, browser_manager) -> None``.
    """
    browser_manager = BrowserManager(headless=headless, chrome_path=chrome_path)
    async with browser_manager.get_page() as page:
        await callback(page, browser_manager)


async def require_login(page: Page) -> bool:
    """Check login status and return True if logged in, False otherwise.

    Logs appropriate messages.
    """
    login_handler = XiaohongshuLogin(page)
    is_logged_in = await login_handler.check_login_status()
    if not is_logged_in:
        logger.error("❌ 未登录，请先运行: uv run xiaohongshu-login")
    return is_logged_in


def cli_main(async_main) -> None:
    """Entry-point wrapper: run an async main and handle common exceptions.

    Catches KeyboardInterrupt (exit 0) and generic Exception (log + exit 1).
    """
    try:
        asyncio.run(async_main())
    except KeyboardInterrupt:
        logger.info("用户取消操作")
        sys.exit(0)
    except Exception as e:
        logger.error(f"执行过程中发生错误: {e}")
        sys.exit(1)
