"""小红书登录命令行工具"""

import argparse
import asyncio
import sys

from loguru import logger

from .cli_utils import add_browser_args, cli_main, run_with_browser
from .logging_config import configure_cli_logger
from .xiaohongshu.login import XiaohongshuLogin


async def main_async():
    """异步主函数"""
    parser = argparse.ArgumentParser(description="小红书登录工具")
    add_browser_args(parser)
    args = parser.parse_args()

    configure_cli_logger()

    # 登录时强制使用有界面模式，便于用户扫码
    headless = args.headless
    if headless:
        logger.warning("登录过程建议使用有界面模式，将自动切换到有界面模式")
        headless = False

    async def _do_login(page, browser_manager):
        login_handler = XiaohongshuLogin(page)

        # 检查当前登录状态
        is_logged_in = await login_handler.check_login_status()
        logger.info(f"当前登录状态: {'已登录' if is_logged_in else '未登录'}")

        if is_logged_in:
            logger.success("✅ 已经处于登录状态，无需重新登录")
            return

        # 开始登录流程
        logger.info("开始登录流程...")
        success = await login_handler.login()

        if success:
            # 再次确认登录状态
            final_status = await login_handler.check_login_status()
            if final_status:
                await browser_manager.save_current_cookies(page)
                logger.success("✅ 登录成功！Cookies已保存，浏览器即将关闭...")
                await asyncio.sleep(2)
            else:
                logger.error("❌ 登录流程完成但仍未检测到登录状态")
                sys.exit(1)
        else:
            logger.error("❌ 登录失败")
            sys.exit(1)

    await run_with_browser(
        headless=headless,
        chrome_path=args.chrome_path,
        callback=_do_login,
    )


def main():
    """同步主函数入口"""
    cli_main(main_async)


if __name__ == "__main__":
    main()
