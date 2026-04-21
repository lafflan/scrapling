#!/usr/bin/env python3
"""
Scrapling 智能抓取工具
自动检测并提取页面中的常见数据结构
"""

import sys
import subprocess
import requests
from typing import Optional, Dict, Any, List
from bs4 import BeautifulSoup

# 设置事件循环策略以解决 Windows Python 3.13 兼容性问题
if sys.platform == 'win32':
    try:
        import asyncio
        if hasattr(asyncio, 'WindowsSelectorEventLoopPolicy'):
            asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    except Exception:
        pass

def _ensure_dependencies():
    """检查并安装必要的依赖"""
    try:
        import scrapling
    except ImportError:
        print("正在安装 scrapling...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "scrapling", "-q"])
        print("scrapling 安装完成")


def _get_page_with_requests(url: str, timeout: int = 30) -> Optional[str]:
    """使用 requests 库获取页面"""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        response = requests.get(url, timeout=timeout, headers=headers)
        response.raise_for_status()
        return response.text
    except Exception as e:
        return None


def _auto_extract_with_beautifulsoup(html: str, selectors: Dict[str, List[str]], deep: bool = False) -> Dict[str, Any]:
    """使用 BeautifulSoup 进行智能提取"""
    soup = BeautifulSoup(html, 'html.parser')
    result = {}
    
    for data_type, selector_list in selectors.items():
        found_items = []
        for selector in selector_list:
            try:
                elements = soup.select(selector)
                if elements:
                    texts = [el.get_text(strip=True) for el in elements if el.get_text(strip=True)]
                    if texts:
                        found_items = texts[:10] if not deep else texts
                        break
            except:
                continue
        result[data_type] = found_items
    
    if deep:
        meta_items = []
        for meta in soup.find_all('meta'):
            content = meta.get('content')
            if content:
                meta_items.append(content)
        result["meta"] = meta_items[:5]
        
        script_items = []
        for script in soup.find_all('script', src=True):
            script_items.append(script['src'])
        result["scripts"] = script_items[:5]
    
    return result


def scrapling_auto(
    url: str,
    mode: str = "static",
    deep: bool = False
) -> Dict[str, Any]:
    """
    智能抓取工具
    
    自动检测并提取页面中的常见数据结构
    """
    _ensure_dependencies()
    
    selectors = {
        "titles": ["h1", "h2", "h3", ".title", ".heading", "[class*='title']"],
        "links": ["a[href]", "a"],
        "images": ["img[src]", "img"],
        "lists": ["ul li", "ol li", ".list li", ".item"],
        "tables": ["table", "table td", "table th"],
        "nav": ["nav", "nav a", ".navbar", ".menu", ".nav"],
        "content": ["article", "main", ".content", "#content", ".main"]
    }
    
    # 首先尝试 scrapling（优先级最高）
    scrapling_success = False
    
    try:
        from scrapling.fetchers import Fetcher, StealthyFetcher, DynamicFetcher
        
        fetcher_map = {
            "static": Fetcher,
            "stealth": StealthyFetcher,
            "dynamic": DynamicFetcher
        }
        
        fetcher_cls = fetcher_map.get(mode, Fetcher)
        page = fetcher_cls().get(url)
        scrapling_success = True
        
        result = {"url": url, "mode": mode, "source": "scrapling"}
        
        for data_type, selector_list in selectors.items():
            found_items = []
            for selector in selector_list:
                try:
                    elements = page.css(selector)
                    if hasattr(elements, 'extract'):
                        items = elements.extract_text(many=True)
                        if items:
                            found_items = items[:10] if not deep else items
                            break
                except:
                    continue
            
            result[data_type] = found_items
        
        if deep:
            try:
                meta = page.css("meta").extract("content", many=True)
                result["meta"] = [m for m in meta if m][:5]
            except:
                pass
            
            try:
                scripts = page.css("script[src]").extract("src", many=True)
                result["scripts"] = [s for s in scripts if s][:5]
            except:
                pass
        
        return result
        
    except Exception as e:
        print(f"Scrapling 智能抓取失败: {e}")
        # 如果是 asyncio 错误，不再尝试
        if "base_events" in str(e) or "WinError" in str(e):
            pass
        else:
            # 尝试备用方案
            html = _get_page_with_requests(url)
            if html:
                result = _auto_extract_with_beautifulsoup(html, selectors, deep)
                result["url"] = url
                result["mode"] = mode
                result["source"] = "requests+bs4"
                return result
    
    # 使用 requests + BeautifulSoup 备用方案
    html = _get_page_with_requests(url)
    if html:
        result = _auto_extract_with_beautifulsoup(html, selectors, deep)
        result["url"] = url
        result["mode"] = mode
        result["source"] = "requests+bs4"
        return result
    
    return {"error": "无法获取页面", "url": url}


def scrapling_auto_simple(url: str) -> Dict[str, Any]:
    """简单智能抓取"""
    return scrapling_auto(url, mode="static", deep=False)


def main():
    """命令行入口"""
    import argparse
    import json
    
    parser = argparse.ArgumentParser(description="Scrapling 智能抓取工具")
    parser.add_argument("url", help="目标网页 URL")
    parser.add_argument("--mode", "-m", default="static",
                       choices=["static", "stealth", "dynamic"],
                       help="抓取模式")
    parser.add_argument("--deep", "-d", action="store_true", help="深度提取")
    parser.add_argument("--output", "-o", help="输出文件路径")
    parser.add_argument("--pretty", "-p", action="store_true", help="格式化输出")
    
    args = parser.parse_args()
    
    result = scrapling_auto(
        url=args.url,
        mode=args.mode,
        deep=args.deep
    )
    
    if args.output:
        indent = 2 if args.pretty else None
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=indent)
        print(f"结果已保存到: {args.output}")
    else:
        indent = 2 if args.pretty else None
        print(json.dumps(result, ensure_ascii=False, indent=indent))


if __name__ == "__main__":
    main()
