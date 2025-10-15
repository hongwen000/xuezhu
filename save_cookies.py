#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
保存B站登录状态
只需要运行一次，手动登录后会保存 cookies 到 auth/state.json
"""

import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

TARGET_URL = "https://space.bilibili.com/2039332008/dynamic"
AUTH_DIR = Path("auth")
AUTH_DIR.mkdir(exist_ok=True)
STATE_FILE = AUTH_DIR / "state.json"

async def save_login_state():
    """保存登录状态"""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(
            viewport={'width': 1920, 'height': 1080}
        )
        page = await context.new_page()
        
        try:
            print(f"正在访问: {TARGET_URL}")
            await page.goto(TARGET_URL, wait_until='networkidle')
            
            print("\n" + "="*60)
            print("请在浏览器中完成登录操作")
            print("登录完成后，按 Enter 键保存登录状态...")
            print("="*60)
            input()
            
            # 保存 storage state (cookies + localStorage)
            await context.storage_state(path=str(STATE_FILE))
            
            print(f"\n✓ 登录状态已保存到: {STATE_FILE}")
            print("  下次运行爬虫时会自动使用此登录状态，无需再次登录")
            
            # 验证是否已登录
            await page.reload()
            await asyncio.sleep(2)
            
            # 检查是否有登录用户信息
            user_info = await page.locator('.header-entry-mini').count()
            if user_info > 0:
                print("✓ 验证通过：检测到登录状态")
            else:
                print("⚠ 警告：未检测到明确的登录状态，但 cookies 已保存")
            
        finally:
            await browser.close()

if __name__ == "__main__":
    asyncio.run(save_login_state())
