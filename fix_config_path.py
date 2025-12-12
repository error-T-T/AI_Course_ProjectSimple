#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复配置文件位置问题
"""

import os
import shutil
from pathlib import Path

def find_and_fix_config():
    """查找并修复配置文件位置"""
    print("🔧 修复配置文件位置...")
    
    # 可能的配置文件位置
    possible_locations = [
        Path("config.json"),  # 当前目录
        Path("src/config.json"),  # src目录
        Path("data/config.json"),  # data目录
        Path("../config.json"),  # 上一级目录
        Path("../../config.json"),  # 上两级目录
    ]
    
    config_found = None
    for location in possible_locations:
        if location.exists():
            config_found = location
            print(f"✅ 找到配置文件: {location}")
            break
    
    if not config_found:
        print("❌ 未找到配置文件")
        print("💡 请确保 config.json 文件存在")
        return False
    
    # 检查是否在正确的位置
    target_location = Path("config.json")  # 我们希望它在当前目录
    
    if config_found != target_location:
        print(f"📄 复制配置文件到正确位置: {config_found} -> {target_location}")
        try:
            shutil.copy2(config_found, target_location)
            print(f"✅ 配置文件已复制到: {target_location}")
        except Exception as e:
            print(f"❌ 复制失败: {e}")
            return False
    else:
        print(f"✅ 配置文件已在正确位置: {target_location}")
    
    return True

def check_directory_structure():
    """检查目录结构"""
    print("\n📁 检查目录结构...")
    
    required_dirs = ["data", "src", "reports", "exports"]
    
    for dir_name in required_dirs:
        dir_path = Path(dir_name)
        if not dir_path.exists():
            print(f"📂 创建目录: {dir_name}")
            dir_path.mkdir(exist_ok=True)
        else:
            print(f"✅ 目录已存在: {dir_name}")
    
    # 检查必要的文件
    required_files = [
        "src/main.py",
        "src/query_engine.py",
        "src/llm_processor.py",
        "src/ollama_manager.py",
        "requirements.txt",
        "README.md"
    ]
    
    print("\n📋 检查必要文件...")
    for file_path in required_files:
        path = Path(file_path)
        if path.exists():
            print(f"✅ 文件存在: {file_path}")
        else:
            print(f"⚠ 文件缺失: {file_path}")

def create_minimal_config():
    """创建最小配置"""
    print("\n⚙️ 创建最小配置文件...")
    
    config_content = {
        "api_keys": {
            "deepseek": "sk-6723d976df744c76b9540dd62cd12dc9"
        },
        "ollama_settings": {
            "base_url": "http://localhost:11434",
            "default_model": "qwen2.5:7b",
            "timeout": 60
        },
        "paths": {
            "data_dir": "data",
            "reports": "reports",
            "exports": "exports"
        },
        "system": {
            "debug_mode": True
        }
    }
    
    import json
    with open("config.json", "w", encoding="utf-8") as f:
        json.dump(config_content, f, ensure_ascii=False, indent=2)
    
    print("✅ 最小配置文件已创建")
    print("💡 请根据需要修改 API 密钥和其他设置")

def main():
    """主函数"""
    print("=" * 80)
    print("🛠️ AI错题分析系统 - 环境修复工具")
    print("=" * 80)
    
    # 获取当前工作目录
    current_dir = Path.cwd()
    print(f"📂 当前工作目录: {current_dir}")
    
    # 修复配置文件位置
    if not find_and_fix_config():
        create_choice = input("\n是否创建新的配置文件？(y/n): ").strip().lower()
        if create_choice == 'y':
            create_minimal_config()
    
    # 检查目录结构
    check_directory_structure()
    
    print("\n" + "=" * 80)
    print("🔧 修复完成！")
    print("=" * 80)
    print("\n💡 建议的运行步骤:")
    print("1. 运行主程序: python src/main.py")
    print("2. 如果仍有问题，请确保 Ollama 正在运行")
    print("3. 查看 README.md 获取详细帮助")

if __name__ == "__main__":
    main()