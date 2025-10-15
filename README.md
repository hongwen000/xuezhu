# B站动态爬虫

基于 Playwright 的 B 站动态和评论爬虫，支持自动登录、API 拦截、实时保存。

## ✨ 特性

- 🔐 **自动登录** - 保存 cookies，无需每次手动登录
- 🎯 **API 拦截** - 直接从网络请求获取评论数据（稳定可靠）
- 💾 **实时保存** - 边抓边存，避免数据丢失
- 📝 **完整数据** - 动态内容、图片、评论、点赞数等
- ⚡ **快速高效** - 不滚动页面，直接抓取可见内容

## 📦 安装

### 1. 克隆项目

```bash
git clone <repository-url>
cd xuezhu
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 安装 Playwright 浏览器

```bash
playwright install chromium
```

## 🚀 快速开始

### 第一步：保存登录状态（只需一次）

```bash
python save_cookies.py
```

- 浏览器会自动打开 B 站
- 手动完成登录（扫码或密码）
- 按 Enter 保存登录状态

### 第二步：运行爬虫

```bash
python main.py
```

或直接运行核心脚本：

```bash
python scraper_api_intercept.py
```

## 📁 项目结构

```
xuezhu/
├── main.py                      # 主入口文件
├── save_cookies.py              # 保存登录状态
├── scraper_api_intercept.py     # 核心爬虫（API拦截）
├── requirements.txt             # Python依赖
├── USAGE.md                     # 详细使用文档
├── auth/                        # 登录状态（自动生成）
│   └── state.json
├── data/                        # 抓取数据（自动生成）
│   ├── dynamics.json            # 动态数据
│   └── comments.json            # 评论数据
└── logs/                        # 日志文件（自动生成）
    └── scraper.log
```

## 📊 数据格式

### 动态数据示例

```json
{
  "index": 1,
  "author": "雪烛Yukisyo",
  "time": "6天前",
  "content": "晚安 好梦",
  "images": ["https://i0.hdslb.com/bfs/..."],
  "stats": {
    "forwards": "0",
    "comments": "10",
    "likes": "17"
  }
}
```

### 评论数据示例

```json
{
  "user": "未知夜Michiya",
  "content": "晚安 好梦",
  "time": 1754283965,
  "likes": 9
}
```

## ⚙️ 配置

编辑 `scraper_api_intercept.py` 的 `main()` 函数：

```python
# 抓取前 5 条动态
await scraper.run(max_items=5)

# 抓取所有可见动态
await scraper.run(max_items=None)
```

## 🔧 技术栈

- **Python 3.8+**
- **Playwright** - 浏览器自动化
- **asyncio** - 异步编程
- **网络拦截** - 捕获 API 请求

## 📖 技术细节

B 站评论区使用了多层嵌套的 Web Components + Shadow DOM + 异步 API 加载。

**解决方案：**
- 使用 Playwright 的 `route` 功能拦截网络请求
- 直接解析评论 API 返回的 JSON 数据
- 避免复杂的 Shadow DOM 遍历

详见 [USAGE.md](USAGE.md)

## 📝 常见问题

### Q: 登录状态过期怎么办？

```bash
rm auth/state.json
python save_cookies.py
```

### Q: 如何抓取更多动态？

修改 `max_items` 参数，或手动滚动页面后再运行。

### Q: 可以无头模式运行吗？

编辑 `scraper_api_intercept.py`，修改：

```python
browser = await p.chromium.launch(headless=True)
```

## 📄 License

MIT

## 🙏 致谢

感谢 [Playwright](https://playwright.dev/) 提供强大的浏览器自动化能力。
