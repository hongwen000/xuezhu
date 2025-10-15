<!-- Use this file to provide workspace-specific custom instructions to Copilot. For more details, visit https://code.visualstudio.com/docs/copilot/copilot-customization#_use-a-githubcopilotinstructionsmd-file -->

## 项目概述
这是一个基于 Playwright 浏览器自动化框架的B站动态爬虫项目。

## 项目要求
- 使用 Playwright 进行浏览器自动化
- 抓取 https://space.bilibili.com/2039332008/dynamic 的所有动态
- 抓取每条动态的评论
- 数据存储为 JSON 格式
- 包含错误处理和日志记录

## 技术栈
- Python 3.8+
- Playwright
- asyncio

## 项目结构
- `bilibili_scraper.py`: 主爬虫程序
- `config.py`: 配置文件
- `requirements.txt`: 依赖列表
- `data/`: 存储抓取的数据
- `logs/`: 存储日志文件
