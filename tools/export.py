#!/usr/bin/env python3
"""
Scrapling 数据导出工具
将数据在 JSON 和 CSV 格式之间转换
"""

import sys
import subprocess
import os
import json
from typing import Optional, List, Dict, Any, Union

def _ensure_dependencies():
    """检查并安装必要的依赖"""
    try:
        import pandas
    except ImportError:
        print("正在安装 pandas...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pandas", "-q"])
        print("pandas 安装完成")


def scrapling_export(
    input_path: str,
    output_path: str,
    input_format: Optional[str] = None,
    output_format: Optional[str] = None,
    indent: int = 2
) -> Dict[str, Any]:
    """
    数据导出工具
    
    将数据在 JSON 和 CSV 格式之间转换
    
    Args:
        input_path: 输入文件路径
        output_path: 输出文件路径
        input_format: 输入格式 - json, csv (自动检测时可为 None)
        output_format: 输出格式 - json, csv
        indent: JSON 缩进空格数
    
    Returns:
        包含转换结果的字典
    """
    _ensure_dependencies()
    
    import pandas as pd
    
    try:
        if input_format is None:
            ext = os.path.splitext(input_path)[1].lower()
            if ext == ".json":
                input_format = "json"
            elif ext in (".csv", ".tsv"):
                input_format = "csv"
            else:
                return {"success": False, "error": f"无法识别的输入文件格式: {ext}"}
        
        if output_format is None:
            ext = os.path.splitext(output_path)[1].lower()
            if ext == ".json":
                output_format = "json"
            elif ext in (".csv", ".tsv"):
                output_format = "csv"
            else:
                return {"success": False, "error": f"无法识别的输出文件格式: {ext}"}
        
        if input_format == output_format:
            with open(input_path, "r", encoding="utf-8") as f:
                content = f.read()
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(content)
            file_size = os.path.getsize(output_path)
            return {
                "success": True,
                "input_path": input_path,
                "output_path": output_path,
                "input_format": input_format,
                "output_format": output_format,
                "file_size": file_size
            }
        
        if input_format == "json":
            with open(input_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            if isinstance(data, dict):
                df = pd.DataFrame([data])
            elif isinstance(data, list):
                df = pd.DataFrame(data)
            else:
                return {"success": False, "error": "不支持的 JSON 数据类型"}
        
        elif input_format == "csv":
            df = pd.read_csv(input_path)
        
        if output_format == "json":
            df.to_json(output_path, orient="records", force_ascii=False, indent=indent)
        elif output_format == "csv":
            df.to_csv(output_path, index=False, encoding="utf-8")
        
        file_size = os.path.getsize(output_path)
        rows = len(df)
        cols = len(df.columns)
        
        return {
            "success": True,
            "input_path": input_path,
            "output_path": output_path,
            "input_format": input_format,
            "output_format": output_format,
            "rows": rows,
            "columns": cols,
            "file_size": file_size
        }
    
    except json.JSONDecodeError as e:
        return {"success": False, "error": f"JSON 解析错误: {str(e)}"}
    except pd.errors.EmptyDataError:
        return {"success": False, "error": "输入文件为空"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def json_to_csv(
    json_path: str,
    csv_path: str,
    orient: str = "records"
) -> Dict[str, Any]:
    """
    JSON 转 CSV
    
    Args:
        json_path: JSON 文件路径
        csv_path: 输出 CSV 路径
        orient: JSON 方向 - records, index, columns, values
    
    Returns:
        转换结果
    """
    _ensure_dependencies()
    
    import pandas as pd
    
    try:
        df = pd.read_json(json_path, orient=orient)
        df.to_csv(csv_path, index=False, encoding="utf-8")
        
        return {
            "success": True,
            "input": json_path,
            "output": csv_path,
            "rows": len(df),
            "columns": list(df.columns)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def csv_to_json(
    csv_path: str,
    json_path: str,
    indent: int = 2
) -> Dict[str, Any]:
    """
    CSV 转 JSON
    
    Args:
        csv_path: CSV 文件路径
        json_path: 输出 JSON 路径
        indent: 缩进空格数
    
    Returns:
        转换结果
    """
    _ensure_dependencies()
    
    import pandas as pd
    
    try:
        df = pd.read_csv(csv_path)
        df.to_json(json_path, orient="records", force_ascii=False, indent=indent)
        
        return {
            "success": True,
            "input": csv_path,
            "output": json_path,
            "rows": len(df),
            "columns": list(df.columns)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def format_json(json_path: str, output_path: Optional[str] = None, indent: int = 2) -> Dict[str, Any]:
    """
    格式化 JSON 文件
    
    Args:
        json_path: 输入 JSON 文件路径
        output_path: 输出路径（默认覆盖原文件）
        indent: 缩进空格数
    
    Returns:
        格式化结果
    """
    if output_path is None:
        output_path = json_path
    
    try:
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=indent)
        
        file_size = os.path.getsize(output_path)
        
        return {
            "success": True,
            "input_path": json_path,
            "output_path": output_path,
            "file_size": file_size
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def main():
    """命令行入口"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Scrapling 数据导出工具")
    parser.add_argument("input", help="输入文件路径")
    parser.add_argument("output", help="输出文件路径")
    parser.add_argument("--input-format", "-i", choices=["json", "csv"], help="输入格式")
    parser.add_argument("--output-format", "-o", choices=["json", "csv"], help="输出格式")
    parser.add_argument("--indent", "-d", type=int, default=2, help="JSON 缩进")
    
    args = parser.parse_args()
    
    result = scrapling_export(
        input_path=args.input,
        output_path=args.output,
        input_format=args.input_format,
        output_format=args.output_format,
        indent=args.indent
    )
    
    if result.get("success"):
        print(f"转换成功!")
        print(f"输入: {result['input_path']} ({result['input_format']})")
        print(f"输出: {result['output_path']} ({result['output_format']})")
        if "rows" in result:
            print(f"数据: {result['rows']} 行, {result['columns']} 列")
        print(f"文件大小: {result['file_size']} bytes")
    else:
        print(f"转换失败: {result.get('error')}")


if __name__ == "__main__":
    main()
