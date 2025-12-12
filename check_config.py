#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置检查脚本
"""

import sys
import os
from pathlib import Path

# 添加src目录到路径
src_dir = Path(__file__).parent / "src"
sys.path.insert(0, str(src_dir))

def check_config():
    """检查配置"""
    print("🔧 检查系统配置...")
    
    try:
        from config_manager import config_manager
        
        # 检查配置文件是否存在
        if not config_manager.config_file.exists():
            print(f"❌ 配置文件不存在: {config_manager.config_file}")
            print("💡 正在创建默认配置...")
            config_manager.save_config()
        
        # 检查配置
        print(f"📄 配置文件: {config_manager.config_file}")
        print(f"📊 配置加载状态: {'✅ 成功' if config_manager.config else '❌ 失败'}")
        
        # 检查API密钥
        deepseek_key = config_manager.get_api_key("deepseek")
        zhipuai_key = config_manager.get_api_key("zhipuai")
        openai_key = config_manager.get_api_key("openai")
        
        print("\n🔑 API密钥状态:")
        print(f"  DeepSeek: {'✅ 已设置' if deepseek_key else '❌ 未设置'}")
        print(f"  智谱AI: {'✅ 已设置' if zhipuai_key else '❌ 未设置'}")
        print(f"  OpenAI: {'✅ 已设置' if openai_key else '❌ 未设置'}")
        
        # 检查Ollama配置
        ollama_url = config_manager.get("ollama_settings.base_url")
        ollama_model = config_manager.get("ollama_settings.default_model")
        print(f"\n💻 Ollama配置:")
        print(f"  地址: {ollama_url}")
        print(f"  默认模型: {ollama_model}")
        
        # 检查路径
        paths = config_manager.get("paths", {})
        print(f"\n📁 路径配置:")
        for key, path in paths.items():
            full_path = config_manager.get_path(key)
            exists = full_path.exists()
            print(f"  {key}: {path} -> {full_path} {'✅ 存在' if exists else '❌ 不存在'}")
        
        # 显示简化配置
        print("\n" + "=" * 60)
        print("系统配置概览")
        print("=" * 60)
        config_manager.show_config_simple()
        
        return True
        
    except Exception as e:
        print(f"❌ 配置检查失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    check_config()