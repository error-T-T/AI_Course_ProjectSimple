#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
显示工具 - 处理长文本的完整显示
"""

import os
import sys
from typing import Optional

def display_long_text(text: str, title: Optional[str] = None, 
                     max_display: int = 2000, save_option: bool = True) -> None:
    """
    显示长文本，自动处理截断和保存
    
    Args:
        text: 要显示的文本
        title: 标题
        max_display: 控制台最大显示长度
        save_option: 是否提供保存选项
    """
    if not text:
        print("📭 没有内容可显示")
        return
    
    print("\n" + "═" * 80)
    if title:
        print(f"{title}")
        print("═" * 80)
    
    text_length = len(text)
    
    if text_length <= max_display:
        # 直接显示完整内容
        print(text)
    else:
        # 显示部分内容，提示保存完整内容
        print(text[:max_display])
        print("\n" + "─" * 40)
        print(f"📝 内容过长（共 {text_length:,} 字符），已显示前 {max_display:,} 字符")
        print("💡 建议保存到文件查看完整内容")
        print("─" * 40)
    
    print("═" * 80)
    
    # 提供保存选项
    if save_option and text_length > 500:  # 只对较长内容提供保存
        import time
        save_choice = input("\n💾 是否保存完整内容到文件？(y/n): ").strip().lower()
        if save_choice == 'y':
            # 生成文件名
            import datetime
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"output_{timestamp}.txt"
            
            # 保存文件
            with open(filename, 'w', encoding='utf-8') as f:
                if title:
                    f.write(f"{title}\n")
                    f.write("=" * 80 + "\n")
                f.write(text)
                f.write(f"\n\n{'=' * 80}\n")
                f.write(f"生成时间: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"总字符数: {text_length:,}\n")
            
            print(f"✅ 内容已保存到: {filename}")
            print(f"📄 文件大小: {text_length:,} 字符")

def display_with_pagination(text: str, title: Optional[str] = None, 
                           page_size: int = 1000) -> None:
    """
    分页显示长文本
    
    Args:
        text: 要显示的文本
        title: 标题
        page_size: 每页显示字符数
    """
    if not text:
        print("📭 没有内容可显示")
        return
    
    text_length = len(text)
    total_pages = (text_length + page_size - 1) // page_size
    
    print("\n" + "═" * 80)
    if title:
        print(f"{title}")
    print(f"📄 总长度: {text_length:,} 字符 | 📑 总页数: {total_pages}")
    print("═" * 80)
    
    current_page = 1
    start_idx = 0
    
    while start_idx < text_length:
        end_idx = min(start_idx + page_size, text_length)
        page_text = text[start_idx:end_idx]
        
        print(f"\n📖 第 {current_page}/{total_pages} 页:")
        print("-" * 40)
        print(page_text)
        print("-" * 40)
        
        # 判断是否还有下一页
        if end_idx < text_length:
            choice = input(f"\n下一页 ({current_page+1}/{total_pages})？(y/n): ").strip().lower()
            if choice != 'y':
                break
        else:
            print("\n📚 已显示全部内容")
            break
        
        start_idx = end_idx
        current_page += 1

def print_safe(text: str, encoding: str = 'utf-8') -> None:
    """
    安全打印，避免编码问题
    
    Args:
        text: 要打印的文本
        encoding: 编码格式
    """
    try:
        print(text)
    except UnicodeEncodeError:
        # 尝试重新编码
        encoded = text.encode(encoding, errors='replace').decode(encoding)
        print(encoded)

if __name__ == "__main__":
    # 测试显示工具
    long_text = "这是一个测试文本。" * 200
    
    print("🧪 测试显示工具:")
    
    print("\n1. 测试 display_long_text:")
    display_long_text(long_text, "长文本显示测试")
    
    print("\n2. 测试 display_with_pagination:")
    display_with_pagination(long_text, "分页显示测试", page_size=500)