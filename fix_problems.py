#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
一键修复所有问题
"""

import os
import sys
from pathlib import Path

def fix_template_min_error():
    """修复模板中的min错误"""
    template_path = Path("src/templates/questions.html")
    
    if not template_path.exists():
        print("❌ 模板文件不存在")
        return False
    
    try:
        with open(template_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 修复min错误
        old_line = '显示 {{ (page-1)*per_page+1 }}-{{ min(page*per_page, total) }} / 共 {{ total }} 题'
        new_line = '''{% set start = (page-1)*per_page+1 %}
            {% set end = page*per_page %}
            {% if end > total %}{% set end = total %}{% endif %}
            显示 {{ start }}-{{ end }} / 共 {{ total }} 题'''
        
        if old_line in content:
            content = content.replace(old_line, new_line)
            with open(template_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print("✅ 已修复模板min错误")
            return True
        else:
            print("⚠ 未找到需要修复的行")
            return False
    except Exception as e:
        print(f"❌ 修复模板失败: {e}")
        return False

def fix_ollama_truncation():
    """修复Ollama回复截断"""
    ollama_path = Path("src/ollama_manager.py")
    
    if not ollama_path.exists():
        print("❌ Ollama文件不存在")
        return False
    
    try:
        with open(ollama_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 替换所有num_predict值
        replacements = [
            ('"num_predict": 1000', '"num_predict": 4000'),
            ('"num_predict": 800', '"num_predict": 4000'),
            ('"num_predict": 1500', '"num_predict": 4000'),
        ]
        
        changed = False
        for old, new in replacements:
            if old in content:
                content = content.replace(old, new)
                changed = True
        
        if changed:
            with open(ollama_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print("✅ 已修复Ollama回复截断问题")
            return True
        else:
            print("⚠ 未找到num_predict配置")
            return False
    except Exception as e:
        print(f"❌ 修复Ollama失败: {e}")
        return False

def main():
    print("🔧 开始修复问题...")
    print("=" * 50)
    
    # 修复模板错误
    if fix_template_min_error():
        print("✅ 模板修复完成")
    else:
        print("⚠ 模板修复可能有问题")
    
    print("-" * 30)
    
    # 修复Ollama回复截断
    if fix_ollama_truncation():
        print("✅ Ollama修复完成")
    else:
        print("⚠ Ollama修复可能有问题")
    
    print("=" * 50)
    print("🎉 修复完成！")
    print("💡 请重新启动 web_app.py")

if __name__ == "__main__":
    main()