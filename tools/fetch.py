#!/usr/bin/env python3
"""
Scrapling 网页抓取工具
支持静态请求、隐身模式、动态渲染等多种抓取方式
"""

import sys
import os
import subprocess
import json
import requests
from typing import Optional, Dict, Any, Union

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


def _get_page_with_requests(url: str, timeout: int = 30, headers: Optional[Dict] = None, cookies: Optional[Dict] = None) -> Optional[str]:
    """使用 requests 库获取页面"""
    try:
        default_headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        if headers:
            default_headers.update(headers)
        
        response = requests.get(url, timeout=timeout, headers=default_headers, cookies=cookies, allow_redirects=True)
        response.raise_for_status()
        return response.text
    except Exception as e:
        print(f"Requests 获取失败: {e}")
        return None


def scrapling_fetch(
    url: str,
    selector: Optional[str] = None,
    mode: str = "static",
    impersonate: Optional[str] = None,
    cookies: Optional[Dict[str, str]] = None,
    headers: Optional[Dict[str, str]] = None,
    timeout: int = 30,
    retry: int = 3
) -> Union[Dict[str, Any], str, None]:
    """
    网页抓取工具
    
    Args:
        url: 目标网页 URL
        selector: CSS 或 XPath 选择器
        mode: 抓取模式 - static(默认), stealth, dynamic
        impersonate: 浏览器指纹 - chrome, firefox, safari, edge
        cookies: Dict 格式的 cookies
        headers: Dict 格式的自定义请求头
        timeout: 超时时间（秒）
        retry: 重试次数
    
    Returns:
        抓取结果，dict 或 str，或 None
    """
    # 首先尝试使用 scrapling
    scrapling_success = False
    
    for attempt in range(retry):
        try:
            _ensure_dependencies()
            
            if mode == "dynamic":
                try:
                    from scrapling.fetchers import DynamicFetcher
                    page = DynamicFetcher(timeout=timeout).get(url)
                    scrapling_success = True
                    if selector:
                        result = page.css(selector)
                        if hasattr(result, 'extract'):
                            extracted = result.extract()
                            if len(extracted) == 1:
                                return extracted[0]
                            return extracted
                        return str(result)
                    return page.html
                except Exception as e:
                    print(f"DynamicFetcher 失败: {e}")
            
            # static 或 stealth 模式
            try:
                if mode == "static":
                    from scrapling.fetchers import Fetcher
                    fetcher_cls = Fetcher
                else:
                    from scrapling.fetchers import StealthyFetcher
                    fetcher_cls = StealthyFetcher
                
                fetch_kwargs = {"timeout": timeout}
                if impersonate:
                    fetch_kwargs["impersonate"] = impersonate
                
                page = fetcher_cls(**fetch_kwargs).get(url)
                scrapling_success = True
                
                if selector:
                    result = page.css(selector)
                    if hasattr(result, 'extract'):
                        extracted = result.extract()
                        if len(extracted) == 1:
                            return extracted[0]
                        return extracted
                    return str(result)
                else:
                    return page.html
                    
            except Exception as e:
                print(f"Scrapling {mode} 模式失败: {e}")
                # 如果是 asyncio 错误，不再尝试备用方案
                if "base_events" in str(e) or "WinError" in str(e):
                    return {"error": f"Scrapling 在当前环境不可用: {e}", "url": url}
        
        except Exception as e:
            if attempt < retry - 1:
                print(f"抓取失败，{retry - attempt - 1} 秒后重试...")
                import time
                time.sleep(1)
            else:
                return {"error": str(e), "url": url}
    
    # 如果 scrapling 成功但没有返回，说明需要使用备用方案
    if not scrapling_success:
        # 使用 requests + BeautifulSoup 备用
        print("尝试使用 requests 备用方案...")
        html = _get_page_with_requests(url, timeout=timeout, headers=headers, cookies=cookies)
        if html:
            if selector:
                return _extract_with_beautifulsoup(html, selector)
            return html
        return None
    
    return None


def _extract_with_beautifulsoup(html: str, selector: str) -> Union[str, list, None]:
    """使用 BeautifulSoup 提取内容"""
    try:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(html, 'html.parser')
        
        if selector.startswith('//'):
            return None
        
        elements = soup.select(selector)
        if not elements:
            return None
        
        if len(elements) == 1:
            return elements[0].get_text(strip=True)
        
        return [el.get_text(strip=True) for el in elements]
    
    except Exception as e:
        return None


def main():
    """命令行入口"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Scrapling 网页抓取工具")
    parser.add_argument("url", help="目标网页 URL")
    parser.add_argument("--selector", "-s", help="CSS 或 XPath 选择器")
    parser.add_argument("--mode", "-m", default="static", 
                       choices=["static", "stealth", "dynamic"],
                       help="抓取模式")
    parser.add_argument("--impersonate", "-i", 
                       choices=["chrome", "firefox", "safari", "edge"],
                       help="浏览器指纹")
    parser.add_argument("--cookies", "-c", help="JSON 格式的 cookies")
    parser.add_argument("--headers", help="JSON 格式的请求头")
    parser.add_argument("--timeout", "-t", type=int, default=30, help="超时时间")
    parser.add_argument("--retry", "-r", type=int, default=3, help="重试次数")
    parser.add_argument("--output", "-o", help="输出文件路径")
    
    args = parser.parse_args()
    
    cookies = json.loads(args.cookies) if args.cookies else None
    headers = json.loads(args.headers) if args.headers else None
    
    result = scrapling_fetch(
        url=args.url,
        selector=args.selector,
        mode=args.mode,
        impersonate=args.impersonate,
        cookies=cookies,
        headers=headers,
        timeout=args.timeout,
        retry=args.retry
    )
    
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(str(result))
        print(f"结果已保存到: {args.output}")
    else:
        print(result)


if __name__ == "__main__":
    main()
