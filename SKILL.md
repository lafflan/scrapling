---
name: "scrapling"
description: "自适应Web爬虫框架，支持CSS/XPath选择器、自动重试、浏览器渲染。用于网页抓取、内容提取、智能数据采集和截图。"
---

# Scrapling 网页抓取技能

基于 D4Vinci/Scrapling 自适应爬虫框架的技能，提供网页抓取、内容提取、智能采集、截图和数据导出功能。

## 核心特性

- **🚀 超快速度**: 比 BeautifulSoup 快 1000 倍
- **🧠 自适应**: 解析器能"学习"网站结构变化，自动重新适配
- **🎭 多种模式**: 静态请求、隐身模式、动态渲染（Playwright）
- **🔄 自动重试**: 内置错误处理和重试机制
- **📝 编码处理**: 自动处理各种编码问题

## 可用工具

### 1. scrapling_fetch - 网页抓取

用于抓取网页内容，支持多种抓取模式。

**参数:**
- `url` (必填): 目标网页 URL
- `selector` (可选): CSS 或 XPath 选择器
- `mode` (可选): 抓取模式 - `static`(默认), `stealth`, `dynamic`
- `impersonate` (可选): 浏览器指纹 - `chrome`, `firefox`, `safari`, `edge`
- `cookies` (可选): Dict 格式的 cookies
- `headers` (可选): Dict 格式的自定义请求头
- `timeout` (可选): 超时时间（秒），默认 30
- `retry` (可选): 重试次数，默认 3

**使用示例:**

```python
# 简单抓取静态页面
result = scrapling_fetch("https://example.com")

# 使用 CSS 选择器提取内容
result = scrapling_fetch("https://example.com", selector="h1")

# 隐身模式抓取（反检测）
result = scrapling_fetch("https://example.com", mode="stealth", impersonate="chrome")

# 动态页面渲染（JavaScript）
result = scrapling_fetch("https://example.com", mode="dynamic")

# 带 Cookie 和自定义头
result = scrapling_fetch(
    "https://example.com",
    cookies={"session": "abc123"},
    headers={"User-Agent": "Mozilla/5.0"}
)
```

### 2. scrapling_extract - 内容提取

从已获取的页面或 URL 中提取数据。

**参数:**
- `content` (必填): 页面内容或 URL
- `selector` (必填): CSS 或 XPath 选择器
- `attribute` (可选): 要提取的属性（如 "href", "src", "text"）
- `many` (可选): 是否提取多个元素，默认 False
- `default` (可选): 提取失败时的默认值

**使用示例:**

```python
# 提取单个元素文本
title = scrapling_extract("https://example.com", selector="h1", attribute="text")

# 提取多个链接
links = scrapling_extract(
    "https://news.ycombinator.com",
    selector=".titleline a",
    attribute="href",
    many=True
)

# 提取所有图片
images = scrapling_extract(
    "https://example.com",
    selector="img",
    attribute="src",
    many=True
)

# 提取元素属性
emails = scrapling_extract(
    "https://example.com/about",
    selector="a[href^='mailto']",
    attribute="href",
    many=True
)
```

### 3. scrapling_auto - 智能抓取

自动检测并提取页面中的常见数据结构。

**参数:**
- `url` (必填): 目标网页 URL
- `mode` (可选): 抓取模式 - `static`, `stealth`, `dynamic`
- `deep` (可选): 是否深度提取，默认 False

**自动检测的数据类型:**
- 标题 (titles)
- 链接 (links)
- 列表项 (lists)
- 表格 (tables)
- 图片 (images)
- 导航菜单 (nav)
- 页面内容 (content)

**使用示例:**

```python
# 智能抓取首页结构化数据
data = scrapling_auto("https://github.com")

# 深度智能抓取
data = scrapling_auto("https://example.com", deep=True)

# 使用动态模式抓取
data = scrapling_auto("https://example.com", mode="dynamic")
```

### 4. scrapling_screenshot - 网页截图

使用 Playwright 浏览器对网页进行截图。

**参数:**
- `url` (必填): 目标网页 URL
- `path` (可选): 保存路径，默认 "screenshot.png"
- `full_page` (可选): 是否截取整页，默认 False
- `wait_for` (可选): 等待元素加载的选择器
- `delay` (可选): 截图前延迟（秒）
- `viewport` (可选): 视口尺寸，格式 {"width": 1920, "height": 1080}

**使用示例:**

```python
# 简单截图
scrapling_screenshot("https://example.com")

# 整页截图
scrapling_screenshot("https://example.com", full_page=True)

# 等待元素加载后截图
scrapling_screenshot(
    "https://example.com",
    path="result.png",
    wait_for="#content",
    delay=2
)

# 自定义视口尺寸
scrapling_screenshot(
    "https://example.com",
    viewport={"width": 1280, "height": 720}
)
```

### 5. scrapling_export - 数据导出

将数据在 JSON 和 CSV 格式之间转换。

**参数:**
- `input_path` (必填): 输入文件路径
- `output_path` (必填): 输出文件路径
- `input_format` (可选): 输入格式 - `json`, `csv`
- `output_format` (可选): 输出格式 - `json`, `csv`
- `indent` (可选): JSON 缩进空格数，默认 2

**使用示例:**

```python
# JSON 转 CSV
scrapling_export("data.json", "data.csv", input_format="json", output_format="csv")

# CSV 转 JSON
scrapling_export("data.csv", "data.json", input_format="csv", output_format="json")

# 格式化 JSON
scrapling_export("data.json", "formatted.json", indent=4)
```

## 技术细节

### Fetcher 类型

| 类型 | 描述 | 适用场景 |
|------|------|----------|
| Fetcher | 静态页面抓取 | 简单 HTML 页面 |
| StealthyFetcher | 隐身模式，反反爬 | 需要规避检测的网站 |
| DynamicFetcher | 动态渲染，支持 JS | React/Vue/Angular 等 SPA |

### 浏览器指纹选项

- `chrome` - Google Chrome
- `firefox` - Mozilla Firefox
- `safari` - Apple Safari
- `edge` - Microsoft Edge

### 选择器支持

- **CSS 选择器**: `h1`, `.class`, `#id`, `div p`
- **XPath**: `//div[@class="title"]`, `//h1/text()`

## 错误处理

所有工具都包含完善的错误处理：
- 网络超时自动重试
- 页面解析失败返回空值
- 浏览器异常自动降级
- 文件不存在提示用户

## 依赖管理

首次运行时自动检查并安装：
- `scrapling` - 核心框架
- `playwright` - 浏览器自动化
- `pandas` - 数据处理（用于 CSV 转换）

如未安装，会提示用户确认后自动安装。
