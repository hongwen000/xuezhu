#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
B站动态爬虫 - 主入口
"""

import asyncio
import sys
from pathlib import Path

# 导入爬虫类
from scraper_api_intercept import BilibiliScraper

async def main():
    """主函数"""
    # 检查是否有登录状态
    state_file = Path("auth/state.json")
    
    if not state_file.exists():
        print("⚠️  未找到登录状态文件！")
        print("📝 请先运行以下命令保存登录状态：")
        print("   python save_cookies.py")
        print()
        sys.exit(1)
    
    print("🚀 开始抓取B站动态...")
    print()
    
    # 创建爬虫实例
    scraper = BilibiliScraper()
    
    # 运行爬虫
    # max_items=None 表示抓取当前页面所有可见动态
    # 修改数字可以限制抓取数量，例如 max_items=5
    await scraper.run(max_items=None)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  用户中断，已保存当前数据")
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        sys.exit(1)
