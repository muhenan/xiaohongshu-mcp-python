"""小红书登录状态检查工具"""

import argparse
import sys

from loguru import logger

from .cli_utils import add_browser_args, cli_main, run_with_browser
from .logging_config import configure_cli_logger
from .xiaohongshu.login import XiaohongshuLogin


async def main_async():
    """异步主函数"""
    parser = argparse.ArgumentParser(description="小红书登录状态检查工具")
    add_browser_args(parser)
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="显示详细信息",
    )
    # Override default for headless (status check defaults to headless=True)
    parser.set_defaults(headless=True)
    args = parser.parse_args()

    log_level = "DEBUG" if args.verbose else "INFO"
    configure_cli_logger(level=log_level, include_location=False)

    async def _do_check(page, browser_manager):
        login_handler = XiaohongshuLogin(page)

        logger.info("正在检查小红书登录状态...")
        is_logged_in = await login_handler.check_login_status()

        if is_logged_in:
            logger.success("✅ 当前状态: 已登录")
            if args.verbose:
                logger.info("Cookie文件位置: ~/.xiaohongshu_mcp/cookies.json")
                logger.info("可以直接使用发布等功能")
            print("LOGGED_IN")
            sys.exit(0)
        else:
            logger.warning("❌ 当前状态: 未登录")
            if args.verbose:
                logger.info("需要先运行登录命令: uv run xiaohongshu-login")
            print("NOT_LOGGED_IN")
            sys.exit(1)

    try:
        await run_with_browser(
            headless=args.headless,
            chrome_path=args.chrome_path,
            callback=_do_check,
        )
    except Exception as e:
        logger.error(f"检查登录状态时发生错误: {e}")
        if args.verbose:
            import traceback
            logger.debug(f"详细错误信息:\n{traceback.format_exc()}")
        print("ERROR")
        sys.exit(2)


def main():
    """同步主函数入口"""
    cli_main(main_async)


if __name__ == "__main__":
    main()
