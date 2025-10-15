# B站动态爬虫使用说明

## 快速开始 🚀

### 1️⃣ 首次使用：保存登录状态

第一次使用时需要保存 B 站的登录 cookies：

```bash
python save_cookies.py
```

**操作流程：**

1. 脚本会打开浏览器并访问目标页面
2. **手动完成 B 站登录**（扫码或密码登录都可以）
3. 登录成功后，在终端按 **Enter** 键
4. 脚本会自动保存登录状态到 `auth/state.json`

✅ **只需要做一次！** 以后运行爬虫都会自动使用保存的登录状态。

---

### 2️⃣ 运行爬虫（自动登录）

保存登录状态后，直接运行爬虫即可：

```bash
python scraper_api_intercept.py
```

**特点：**

- ✅ **自动加载 cookies**，无需手动登录
- ✅ 通过 **API 拦截** 获取评论数据（最稳定）
- ✅ **边抓边保存**，避免数据丢失
- ✅ 支持 **Ctrl+C** 中断，已抓取的数据会保留
- ✅ **不滚动页面**，直接抓取当前可见动态

---

## 文件说明

| 文件 | 说明 |
|------|------|
| `save_cookies.py` | 保存登录状态（只运行一次） |
| `scraper_api_intercept.py` | **主爬虫程序**（推荐，API拦截方式） |
| `scraper_shadow_dom.py` | 备用版本（Shadow DOM 方式，不推荐） |
| `auth/state.json` | 保存的登录状态（自动生成） |
| `data/dynamics.json` | 抓取的动态数据 |
| `data/comments.json` | 抓取的评论数据 |
| `logs/scraper.log` | 运行日志 |

---

## 配置说明

### 修改抓取数量

编辑 `scraper_api_intercept.py` 的最后几行：

```python
async def main():
    scraper = BilibiliScraper()
    await scraper.run(max_items=3)  # 改这里！
```

- `max_items=3` → 只抓取前 3 条动态
- `max_items=None` → 抓取当前页面所有可见动态（约13条）
- 如需更多，可以手动滚动页面后再运行

### 重新登录

如果登录状态过期或需要切换账号：

```bash
# 删除旧的登录状态
rm auth/state.json

# 重新保存登录状态
python save_cookies.py
```

---

## 技术原理

### 为什么使用 API 拦截？

B 站的评论区使用了 **Web Components** + **异步 API 加载**：

```html
<bili-comments data-params="11,349828932">
  #shadow-root (open)
    <!-- 评论通过 API 异步加载，不在初始 DOM 中 -->
    <bili-comment-thread-renderer></bili-comment-thread-renderer>
</bili-comments>
```

**问题：**

- Web Components 的内容在 Shadow DOM 中（CSS 选择器查不到）
- 评论数据是通过 API 异步加载的（需要等待）
- 多层嵌套的 Web Components（需要递归进入）

**解决方案（API 拦截）：**

1. 监听所有网络请求：`await page.route("**/*", handler)`
2. 拦截评论 API：`api.bilibili.com/x/v2/reply/wbi/main`
3. 直接解析 JSON 数据（最稳定、最快）

### Storage State 原理

Playwright 的 `storage_state` 会保存：
- 🍪 **Cookies**（最重要）
- 📦 **localStorage**
- 🔐 **sessionStorage**（可选）

保存后的 `state.json` 示例：

```json
{
  "cookies": [
    {
      "name": "SESSDATA",
      "value": "xxx...",
      "domain": ".bilibili.com",
      "path": "/",
      ...
    }
  ],
  "origins": [
    {
      "origin": "https://bilibili.com",
      "localStorage": [...]
    }
  ]
}
```

---

## 常见问题

### Q: 如何知道登录状态是否有效？

运行爬虫时，日志会显示：

```
✓ 发现登录状态文件: auth/state.json
  正在加载 cookies，无需手动登录...
```

如果登录状态过期，B 站会显示未登录状态，此时需要重新保存登录状态。

### Q: 可以在无头模式运行吗？

可以！修改 `scraper_shadow_dom.py`：

```python
browser = await p.chromium.launch(headless=True)  # 改为 True
```

但建议第一次保存登录状态时使用有头模式（`headless=False`），方便手动登录。

### Q: 登录状态能用多久？

B 站的登录 cookie 通常有效期为 **30 天**左右，过期后需要重新保存。

---

## 数据格式

### 动态数据（`data/dynamics.json`）

```json
[
  {
    "index": 1,
    "author": "雪烛Yukisyo",
    "time": "6天前",
    "content": "晚安 好梦",
    "images": ["https://i0.hdslb.com/bfs/new_dyn/xxx.jpg"],
    "stats": {
      "forwards": "0",
      "comments": "10",
      "likes": "17"
    }
  }
]
```

### 评论数据（`data/comments.json`）

```json
{
  "1": [
    {
      "user": "未知夜Michiya",
      "content": "晚安 好梦",
      "time": 1754283965,
      "likes": 9
    }
  ]
}
```

---

## 总结

**完整工作流程：**

```bash
# 1. 首次使用：保存登录状态
python save_cookies.py
# 👉 手动登录 → 按 Enter

# 2. 运行爬虫（以后每次都这样）
python scraper_api_intercept.py
# 👉 自动登录 → 开始抓取

# 3. 如果登录过期
rm auth/state.json
python save_cookies.py
```

🎉 **现在可以愉快地抓取动态和评论了！**
