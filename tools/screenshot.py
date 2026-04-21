#!/usr/bin/env python3
"""
Scrapling 网页截图工具
使用 Playwright 浏览器对网页进行截图
"""

import sys
import subprocess
import os
from typing import Optional, Dict, Any

def _ensure_dependencies():
    """检查并安装必要的依赖"""
    try:
        import playwright
    except ImportError:
        print("正在安装 playwright...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "playwright", "-q"])
        subprocess.check_call([sys.executable, "-m", "playwright", "install", "chromium"])
        print("playwright 安装完成")


def _install_playwright_browsers():
    """安装 Playwright 浏览器"""
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            p.chromium.launch()
    except:
        pass


def scrapling_screenshot(
    url: str,
    path: str = "screenshot.png",
    full_page: bool = False,
    wait_for: Optional[str] = None,
    delay: int = 0,
    viewport: Optional[Dict[str, int]] = None,
    format: str = "png"
) -> Dict[str, Any]:
    """
    网页截图工具
    
    Args:
        url: 目标网页 URL
        path: 保存路径
        full_page: 是否截取整页
        wait_for: 等待元素加载的选择器
        delay: 截图前延迟（秒）
        viewport: 视口尺寸 {"width": 1920, "height": 1080}
        format: 图片格式 - png, jpeg
    
    Returns:
        包含截图结果的字典
    """
    _ensure_dependencies()
    
    try:
        from playwright.sync_api import sync_playwright
        
        default_viewport = {"width": 1920, "height": 1080}
        if viewport:
            default_viewport.update(viewport)
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(viewport=default_viewport)
            page = context.new_page()
            
            try:
                page.goto(url, wait_until="networkidle", timeout=30000)
                
                if wait_for:
                    page.wait_for_selector(wait_for, timeout=10000)
                
                import time
                
                if delay > 0:
                    time.sleep(delay)
                
                if full_page:
                    page.screenshot(path=path, full_page=True)
                else:
                    page.screenshot(path=path)
                
                browser.close()
                
                file_size = os.path.getsize(path) if os.path.exists(path) else 0
                
                return {
                    "success": True,
                    "url": url,
                    "path": path,
                    "full_page": full_page,
                    "file_size": file_size,
                    "viewport": default_viewport
                }
                
            except Exception as e:
                browser.close()
                return {"success": False, "error": str(e), "url": url}
    
    except Exception as e:
        return {"success": False, "error": str(e), "url": url}


def scrapling_screenshot_full_page(url: str, path: str = "screenshot.png") -> Dict[str, Any]:
    """
    整页截图
    
    Args:
        url: 目标网页 URL
        path: 保存路径
    
    Returns:
        截图结果
    """
    return scrapling_screenshot(url, path, full_page=True)


def scrapling_screenshot_element(
    url: str,
    selector: str,
    path: str = "element.png"
) -> Dict[str, Any]:
    """
    元素截图
    
    截取特定元素的截图
    
    Args:
        url: 目标网页 URL
        selector: 元素选择器
        path: 保存路径
    
    Returns:
        截图结果
    """
    _ensure_dependencies()
    
    try:
        from playwright.sync_api import sync_playwright
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            
            try:
                page.goto(url, wait_until="networkidle", timeout=30000)
                
                element = page.wait_for_selector(selector, timeout=10000)
                element.screenshot(path=path)
                
                browser.close()
                
                file_size = os.path.getsize(path) if os.path.exists(path) else 0
                
                return {
                    "success": True,
                    "url": url,
                    "path": path,
                    "element": selector,
                    "file_size": file_size
                }
                
            except Exception as e:
                browser.close()
                return {"success": False, "error": str(e), "url": url}
    
    except Exception as e:
        return {"success": False, "error": str(e), "url": url}


def main():
    """命令行入口"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Scrapling 网页截图工具")
    parser.add_argument("url", help="目标网页 URL")
    parser.add_argument("--path", "-p", default="screenshot.png", help="保存路径")
    parser.add_argument("--full", "-f", action="store_true", help="截取整页")
    parser.add_argument("--wait", "-w", help="等待元素加载的选择器")
    parser.add_argument("--delay", "-d", type=int, default=0, help="截图前延迟（秒）")
    parser.add_argument("--width", type=int, default=1920, help="视口宽度")
    parser.add_argument("--height", type=int, default=1080, help="视口高度")
    parser.add_argument("--format", "-o", default="png", choices=["png", "jpeg"], help="图片格式")
    
    args = parser.parse_args()
    
    viewport = {"width": args.width, "height": args.height}
    
    result = scrapling_screenshot(
        url=args.url,
        path=args.path,
        full_page=args.full,
        wait_for=args.wait,
        delay=args.delay,
        viewport=viewport,
        format=args.format
    )
    
    if result.get("success"):
        print(f"截图成功: {result['path']}")
        print(f"文件大小: {result['file_size']} bytes")
    else:
        print(f"截图失败: {result.get('error')}")


if __name__ == "__main__":
    main()
