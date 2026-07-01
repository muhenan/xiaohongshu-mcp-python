"""小红书发布命令行工具"""

import argparse
import sys

from loguru import logger

from .cli_utils import add_browser_args, cli_main, require_login, run_with_browser
from .logging_config import configure_cli_logger
from .validators import validate_publish_params
from .xiaohongshu.publish import XiaohongshuPublish


async def main_async():
    """异步主函数"""
    parser = argparse.ArgumentParser(description="小红书内容发布工具")
    parser.add_argument(
        "--title", "-t",
        type=str,
        required=True,
        help="标题（必填）",
    )
    parser.add_argument(
        "--content", "-c",
        type=str,
        required=True,
        help="正文内容（必填）",
    )
    parser.add_argument(
        "--images", "-i",
        type=str,
        nargs="+",
        required=True,
        help="图片路径列表（必填，支持多个）",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="预检模式，只验证参数不实际发布",
    )
    add_browser_args(parser)
    args = parser.parse_args()

    configure_cli_logger()

    # Validate parameters using shared validator
    error = validate_publish_params(args.title, args.content, args.images)
    if error:
        logger.error(error)
        sys.exit(1)

    if args.dry_run:
        logger.info("✅ 参数验证通过（预检模式）")
        return

    headless = args.headless
    if not headless:
        logger.info("使用有界面模式，便于观察发布过程")

    async def _do_publish(page, browser_manager):
        if not await require_login(page):
            sys.exit(1)

        logger.success("✅ 登录状态正常")

        publish_handler = XiaohongshuPublish(page)

        logger.info("开始发布内容...")
        logger.info(f"标题: {args.title}")
        logger.info(f"内容: {args.content[:50]}..." if len(args.content) > 50 else f"内容: {args.content}")
        logger.info(f"图片: {args.images}")

        success = await publish_handler.publish_content(
            title=args.title,
            content=args.content,
            image_paths=args.images,
        )

        if success:
            logger.success("🎉 发布成功！")
        else:
            logger.error("❌ 发布失败")
            sys.exit(1)

    await run_with_browser(
        headless=headless,
        chrome_path=args.chrome_path,
        callback=_do_publish,
    )


def main():
    """同步主函数入口"""
    cli_main(main_async)


if __name__ == "__main__":
    main()
