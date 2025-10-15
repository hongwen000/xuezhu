#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
B站动态爬虫 - API 拦截版本
通过监听网络请求获取评论数据
"""

import asyncio
import json
import logging
import re
from pathlib import Path
from playwright.async_api import async_playwright, Page, Route

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/scraper.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# 配置
TARGET_URL = "https://space.bilibili.com/2039332008/dynamic"
DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)
AUTH_DIR = Path("auth")
STATE_FILE = AUTH_DIR / "state.json"

class BilibiliScraper:
    def __init__(self):
        self.dynamics = []
        self.comments = {}
        self.dynamics_file = DATA_DIR / "dynamics.json"
        self.comments_file = DATA_DIR / "comments.json"
        self.comment_api_responses = {}  # 存储拦截到的评论API响应
        
    async def handle_route(self, route: Route):
        """拦截网络请求"""
        url = route.request.url
        
        # 拦截评论 API 请求
        if 'api.bilibili.com/x/v2/reply' in url or 'comment' in url.lower():
            logger.info(f"🎯 拦截到评论 API: {url[:100]}...")
            response = await route.fetch()
            
            try:
                body = await response.json()
                # 提取动态ID（从URL参数中）
                oid_match = re.search(r'oid=(\d+)', url)
                if oid_match:
                    oid = oid_match.group(1)
                    self.comment_api_responses[oid] = body
                    logger.info(f"✓ 保存了 oid={oid} 的评论数据")
            except Exception as e:
                logger.debug(f"解析评论API失败: {e}")
            
            await route.fulfill(response=response)
        else:
            await route.continue_()
    
    async def extract_comments_from_api(self, dynamic_id: str) -> list[dict]:
        """从API响应中提取评论"""
        comments: list[dict] = []
        
        if dynamic_id not in self.comment_api_responses:
            logger.warning(f"未找到动态 {dynamic_id} 的评论数据")
            return comments
        
        data = self.comment_api_responses[dynamic_id]
        
        try:
            replies = data.get('data', {}).get('replies', [])
            for reply in replies[:10]:  # 只取前10条
                comment = {
                    'user': reply.get('member', {}).get('uname', ''),
                    'content': reply.get('content', {}).get('message', ''),
                    'time': reply.get('ctime', 0),
                    'likes': reply.get('like', 0)
                }
                if comment['content']:
                    comments.append(comment)
            
            logger.info(f"✓ 从 API 提取到 {len(comments)} 条评论")
        except Exception as e:
            logger.error(f"解析评论数据失败: {e}")
        
        return comments

    async def extract_dynamics(self, page: Page, max_items: int | None = None):
        """提取动态内容"""
        items = await page.locator('.bili-dyn-list__item').all()
        total = len(items) if not max_items else min(len(items), max_items)
        
        logger.info(f"找到 {len(items)} 条动态，开始抓取{f'前{total}条' if max_items else '所有'}")
        
        for idx, item in enumerate(items[:total], 1):
            try:
                logger.info(f"\n{'='*50}")
                logger.info(f"处理动态 {idx}/{total}")
                
                # 提取动态数据
                dynamic_data = await self._parse_dynamic_item(item, idx)
                
                # 点击评论按钮触发API请求
                logger.info(f"触发评论加载...")
                comments: list[dict] = []
                comment_btn = item.locator('[data-type="comment"]')
                if await comment_btn.count() > 0:
                    await comment_btn.click()
                    await asyncio.sleep(3)  # 等待API响应
                    
                    # 从 dynamic_data 中提取 oid 或用 idx 作为key
                    # 这里简化处理，直接遍历所有API响应
                    if self.comment_api_responses:
                        # 取最后一个响应（应该是刚刚点击触发的）
                        last_oid = list(self.comment_api_responses.keys())[-1]
                        comments = await self.extract_comments_from_api(last_oid)
                
                # 保存数据
                self.dynamics.append(dynamic_data)
                self.comments[str(idx)] = comments
                
                await self.save_data()
                logger.info(f"✓ 已保存: {len(self.dynamics)} 条动态, {sum(len(c) for c in self.comments.values())} 条评论")
                
                await asyncio.sleep(1)
                
            except KeyboardInterrupt:
                logger.info("\n用户中断，保存当前数据...")
                await self.save_data()
                raise
            except Exception as e:
                logger.error(f"处理动态 {idx} 失败: {e}")
                continue

    async def _parse_dynamic_item(self, item, idx: int) -> dict:
        """解析单条动态"""
        try:
            author = await item.locator('.bili-dyn-title__text').text_content() or ''
            author = author.strip()
            logger.info(f"✓ 作者: {author}")
            
            time_text = await item.locator('.bili-dyn-time').text_content() or ''
            time_text = time_text.strip()
            
            # 修复：只取第一个 content（避免 strict mode violation）
            content_el = item.locator('.bili-rich-text__content').first
            content = await content_el.text_content() if await content_el.count() > 0 else ''
            content = content.strip()
            
            # 图片
            images = []
            img_elements = await item.locator('.bili-album__preview__picture img').all()
            for img in img_elements:
                src = await img.get_attribute('src') or ''
                if src:
                    src = src.split('@')[0]
                    images.append(src)
            
            # 统计数据
            action_items = await item.locator('.bili-dyn-action__item').all()
            stats = {}
            for action_item in action_items:
                icon = action_item.locator('.bili-dyn-action__icon use')
                text = action_item.locator('.bili-dyn-action__text')
                
                if await icon.count() > 0 and await text.count() > 0:
                    href = await icon.get_attribute('xlink:href') or ''
                    value = await text.text_content() or '0'
                    value = value.strip()
                    
                    if 'forward' in href:
                        stats['forwards'] = value
                    elif 'comment' in href:
                        stats['comments'] = value
                    elif 'like' in href:
                        stats['likes'] = value
            
            return {
                'index': idx,
                'author': author,
                'time': time_text,
                'content': content,
                'images': images,
                'stats': stats
            }
            
        except Exception as e:
            logger.error(f"解析动态 {idx} 失败: {e}")
            return {'index': idx, 'error': str(e)}

    async def save_data(self):
        """保存数据到文件"""
        with open(self.dynamics_file, 'w', encoding='utf-8') as f:
            json.dump(self.dynamics, f, ensure_ascii=False, indent=2)
        
        with open(self.comments_file, 'w', encoding='utf-8') as f:
            json.dump(self.comments, f, ensure_ascii=False, indent=2)

    async def run(self, max_items: int | None = None):
        """运行爬虫"""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=False)
            
            # 加载登录状态
            if STATE_FILE.exists():
                logger.info(f"✓ 发现登录状态文件: {STATE_FILE}")
                logger.info("  正在加载 cookies，无需手动登录...")
                context = await browser.new_context(
                    viewport={'width': 1920, 'height': 1080},
                    storage_state=str(STATE_FILE)
                )
            else:
                logger.warning(f"⚠ 未找到登录状态文件: {STATE_FILE}")
                logger.info("  请先运行 save_cookies.py 保存登录状态")
                context = await browser.new_context(
                    viewport={'width': 1920, 'height': 1080}
                )
            
            page = await context.new_page()
            
            # **设置路由拦截**
            await page.route("**/*", self.handle_route)
            logger.info("✓ 已启用网络请求拦截")
            
            try:
                logger.info(f"正在访问: {TARGET_URL}")
                await page.goto(TARGET_URL, wait_until='networkidle')
                
                if not STATE_FILE.exists():
                    logger.info("=" * 60)
                    logger.info("请在浏览器中手动登录（如果需要）")
                    logger.info("完成后按 Enter 继续...")
                    logger.info("=" * 60)
                    input()
                
                await asyncio.sleep(2)
                
                total_count = await page.locator('.bili-dyn-list__item').count()
                logger.info(f"当前页面有 {total_count} 条动态（不滚动加载）")
                
                # 提取动态和评论
                await self.extract_dynamics(page, max_items)
                
                logger.info("\n" + "="*60)
                logger.info(f"✓ 爬取完成!")
                logger.info(f"  - 动态: {len(self.dynamics)} 条")
                logger.info(f"  - 评论: {sum(len(c) for c in self.comments.values())} 条")
                logger.info(f"  - 数据文件: {self.dynamics_file}, {self.comments_file}")
                
            finally:
                await browser.close()

async def main():
    scraper = BilibiliScraper()
    await scraper.run(max_items=3)  # 测试3条

if __name__ == "__main__":
    asyncio.run(main())
