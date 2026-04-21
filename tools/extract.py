#!/usr/bin/env python3
"""
Scrapling 内容提取工具
从页面中提取单个或多个元素，支持属性提取
"""

import sys
import subprocess
import requests
from typing import Optional, Union, List, Dict, Any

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
        print(f"Requests 获取失败: {e}")
        return None


def _extract_with_beautifulsoup(html: str, selector: str, attribute: Optional[str] = None, many: bool = False) -> Union[str, List[str], None]:
    """使用 BeautifulSoup 提取内容"""
    try:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(html, 'html.parser')
        
        if selector.startswith('//'):
            return None
        
        elements = soup.select(selector)
        if not elements:
            return None
        
        results = []
        for el in elements:
            if attribute == "text":
                results.append(el.get_text(strip=True))
            elif attribute:
                val = el.get(attribute)
                if val:
                    results.append(val)
            else:
                results.append(el.get_text(strip=True))
        
        if not results:
            return None
        
        if many:
            return results
        return results[0] if results else None
    
    except Exception as e:
        return None


def scrapling_extract(
    content: str,
    selector: str,
    attribute: Optional[str] = None,
    many: bool = False,
    default: Any = None
) -> Union[str, List[str], Any]:
    """
    内容提取工具
    
    Args:
        content: 页面内容或 URL
        selector: CSS 或 XPath 选择器
        attribute: 要提取的属性（如 "href", "src", "text"）
        many: 是否提取多个元素
        default: 提取失败时的默认值
    
    Returns:
        提取结果，单个值或列表
    """
    _ensure_dependencies()
    
    # 首先尝试 scrapling（优先级最高）
    scrapling_tried = False
    scrapling_failed = False
    
    if content.startswith(("http://", "https://")):
        # 首先尝试 scrapling
        try:
            scrapling_tried = True
            from scrapling.fetchers import Fetcher
            page = Fetcher().get(content)
            
            if attribute == "text":
                result = page.css(selector).extract_text(many=many)
            elif attribute:
                result = page.css(selector).extract(attribute, many=many)
            else:
                result = page.css(selector).extract_text(many=many) if many else page.css(selector).text
            
            if result:
                return result
        except Exception as e:
            print(f"Scrapling 提取失败: {e}")
            scrapling_failed = True
            # 如果是 asyncio 相关错误，不再重试 scrapling
            if "base_events" in str(e) or "WinError" in str(e):
                scrapling_tried = True  # 标记为已尝试，避免重复
        
        # 只有在 scrapling 没有严重错误时才重试
        if not scrapling_tried or (scrapling_tried and not scrapling_failed):
            try:
                from scrapling.fetchers import Fetcher
                page = Fetcher().get(content)
                
                if attribute == "text":
                    result = page.css(selector).extract_text(many=many)
                elif attribute:
                    result = page.css(selector).extract(attribute, many=many)
                else:
                    result = page.css(selector).extract_text(many=many) if many else page.css(selector).text
                
                if result:
                    return result
            except Exception as e:
                if "base_events" in str(e) or "WinError" in str(e):
                    pass  # asyncio 错误，使用备用方案
                else:
                    print(f"Scrapling 重试失败: {e}")
        
        # 使用 requests + BeautifulSoup 备用
        html = _get_page_with_requests(content)
        if html:
            result = _extract_with_beautifulsoup(html, selector, attribute, many)
            if result:
                return result
        
        return default if default is not None else ("无匹配内容" if not many else [])
    
    # 本地 HTML 内容
    try:
        from scrapling import Parsers
        page = Parsers(content)
        
        if attribute == "text":
            result = page.css(selector).extract_text(many=many)
        elif attribute:
            result = page.css(selector).extract(attribute, many=many)
        else:
            result = page.css(selector).extract_text(many=many) if many else page.css(selector).text
        
        if result:
            return result
        
        return default if default is not None else ("无匹配内容" if not many else [])
    
    except Exception as e:
        # 尝试使用 BeautifulSoup
        try:
            result = _extract_with_beautifulsoup(content, selector, attribute, many)
            if result:
                return result
        except:
            pass
        return default if default is not None else ("提取失败: " + str(e))


def scrapling_extract_from_html(
    html: str,
    selector: str,
    attribute: Optional[str] = None,
    many: bool = False,
    default: Any = None
) -> Union[str, List[str], Any]:
    """
    从 HTML 字符串中提取内容
    """
    _ensure_dependencies()
    
    # 首先尝试 scrapling
    try:
        from scrapling import Parsers
        page = Parsers(html)
        
        if attribute == "text":
            result = page.css(selector).extract_text(many=many)
        elif attribute:
            result = page.css(selector).extract(attribute, many=many)
        else:
            result = page.css(selector).extract_text(many=many) if many else page.css(selector).text
        
        if result:
            return result
    except Exception as e:
        print(f"Scrapling Parsers 失败，使用 BeautifulSoup: {e}")
    
    # 使用 BeautifulSoup 备用
    result = _extract_with_beautifulsoup(html, selector, attribute, many)
    if result:
        return result
    
    return default if default is not None else ("无匹配内容" if not many else [])


def main():
    """命令行入口"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Scrapling 内容提取工具")
    parser.add_argument("content", help="URL 或 HTML 内容")
    parser.add_argument("selector", help="CSS 或 XPath 选择器")
    parser.add_argument("--attribute", "-a", help="要提取的属性 (href, src, text)")
    parser.add_argument("--many", "-m", action="store_true", help="提取多个元素")
    parser.add_argument("--default", "-d", default="无匹配内容", help="默认值")
    parser.add_argument("--output", "-o", help="输出文件路径")
    
    args = parser.parse_args()
    
    import json
    
    result = scrapling_extract(
        content=args.content,
        selector=args.selector,
        attribute=args.attribute,
        many=args.many,
        default=args.default
    )
    
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            if isinstance(result, (list, dict)):
                json.dump(result, f, ensure_ascii=False, indent=2)
            else:
                f.write(str(result))
        print(f"结果已保存到: {args.output}")
    else:
        print(result)


if __name__ == "__main__":
    main()
