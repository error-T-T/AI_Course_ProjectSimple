#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ollama功能测试脚本 - 修复版
"""

import sys
import os
import time
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

try:
    from ollama_manager import OllamaManager
    from llm_processor import LLMProcessor
except ImportError as e:
    print(f"❌ 导入失败: {e}")
    print("💡 请确保在项目根目录运行: python test_ollama.py")
    sys.exit(1)

def test_ollama_connection():
    """测试Ollama连接"""
    print("🧪 测试Ollama连接...")
    
    try:
        manager = OllamaManager()
        
        if manager.test_connection():
            print("✅ Ollama连接成功")
            models = manager.list_models()
            print(f"📦 可用模型: {', '.join(models[:3])}")
            if len(models) > 3:
                print(f"   共 {len(models)} 个模型")
            print(f"🎯 默认模型: {manager.get_default_model()}")
            return True
        else:
            print("❌ Ollama连接失败")
            return False
    except Exception as e:
        print(f"❌ 连接测试异常: {e}")
        return False

def test_question_analysis():
    """测试错题分析"""
    print("\n🧪 测试错题分析...")
    
    test_question = {
        "subject": "高等数学",
        "question_text": "求函数 $f(x) = x^2$ 的导数",
        "user_answer": "$f'(x) = 2x$",
        "correct_answer": "$f'(x) = 2x$",
        "error_type": "计算错误",
        "knowledge_tags": ["导数", "微分"]
    }
    
    try:
        processor = LLMProcessor("ollama")
        print("🤖 正在调用Ollama分析...")
        
        start_time = time.time()
        result = processor.analyze_wrong_question(test_question)
        elapsed_time = time.time() - start_time
        
        if result and len(result) > 50:
            print(f"⏱️ 分析耗时: {elapsed_time:.1f}秒")
            print(f"📝 分析结果长度: {len(result)} 字符")
            
            # 完整显示结果
            print("\n" + "═" * 80)
            print("🤖 AI分析结果")
            print("═" * 80)
            print(result)
            print("═" * 80)
            
            return True
        else:
            print(f"❌ 分析结果过短或为空: {result[:100] if result else '无结果'}")
            return False
    except Exception as e:
        print(f"❌ 错题分析测试异常: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_personalized_advice():
    """测试个性化建议"""
    print("\n🧪 测试个性化建议...")
    
    analysis_data = {
        "total_questions": 15,
        "avg_mastery": 6.2,
        "weak_points": [("导数", {"avg_mastery": 4.5, "count": 5})],
        "strong_points": [("极限", {"avg_mastery": 8.2, "count": 3})]
    }
    
    try:
        processor = LLMProcessor("ollama")
        print("🤖 正在生成个性化建议...")
        
        start_time = time.time()
        result = processor.generate_personalized_advice(analysis_data)
        elapsed_time = time.time() - start_time
        
        if result and len(result) > 50:
            print(f"⏱️ 生成耗时: {elapsed_time:.1f}秒")
            print(f"📝 建议长度: {len(result)} 字符")
            
            # 完整显示结果
            print("\n" + "═" * 80)
            print("💡 个性化学习建议")
            print("═" * 80)
            print(result)
            print("═" * 80)
            
            return True
        else:
            print(f"❌ 建议结果过短或为空: {result[:100] if result else '无结果'}")
            return False
    except Exception as e:
        print(f"❌ 个性化建议测试异常: {e}")
        return False

def test_ollama_with_fallback():
    """测试Ollama备选方案 - 修复版"""
    print("\n🧪 测试服务备选方案...")
    
    try:
        # 测试1：自动选择服务
        print("1. 测试自动选择服务:")
        print("   ℹ️ 正在检查Ollama可用性...")
        
        # 直接测试Ollama连接
        manager = OllamaManager()
        if manager.test_connection():
            print("   ✅ Ollama可用，自动选择为ollama")
            service_type = "ollama"
        else:
            print("   ⚠ Ollama不可用，自动选择为deepseek")
            service_type = "deepseek"
        
        # 测试2：服务信息
        print("\n2. 测试服务信息:")
        
        if service_type == "ollama":
            from ollama_manager import ollama_manager
            models = ollama_manager.list_models()
            default_model = ollama_manager.get_default_model()
            
            print(f"   🔧 服务类型: ollama")
            print(f"   📦 可用模型: {', '.join(models[:3])}")
            print(f"   🎯 默认模型: {default_model}")
            print(f"   🟢 状态: 可用")
            
            return True
        else:
            print(f"   🔧 服务类型: {service_type}")
            print(f"   ⚠ 状态: 需要API密钥配置")
            return False
            
    except Exception as e:
        print(f"   ❌ 测试异常: {e}")
        return False

def run_test(test_name, test_func):
    """运行单个测试"""
    try:
        print(f"\n▶ 开始测试: {test_name}")
        success = test_func()
        status = "✅ 通过" if success else "❌ 失败"
        print(f"   结果: {status}")
        return success
    except Exception as e:
        print(f"   ❌ 异常: {e}")
        return False

def main():
    """主测试函数"""
    print("=" * 80)
    print("🧪 Ollama功能测试 - 修复版")
    print("=" * 80)
    
    # 检查是否在正确的目录
    config_file = Path("config.json")
    if not config_file.exists():
        print("⚠ 注意: config.json 不在当前目录")
        print("💡 请确保在项目根目录运行测试")
    
    tests = [
        ("连接测试", test_ollama_connection),
        ("错题分析测试", test_question_analysis),
        ("个性化建议测试", test_personalized_advice),
        ("备选方案测试", test_ollama_with_fallback)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        success = run_test(test_name, test_func)
        results.append((test_name, success))
    
    # 总结
    print("\n" + "=" * 80)
    print("📊 测试总结")
    print("=" * 80)
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for test_name, success in results:
        status = "✅" if success else "❌"
        print(f"{status} {test_name}")
    
    print(f"\n🎯 通过率: {passed}/{total} ({passed/total*100:.0f}%)")
    
    if passed == total:
        print("\n🎉 所有测试通过！可以开始使用Ollama功能。")
    else:
        print("\n⚠ 部分测试失败，请检查Ollama安装和配置。")
        print("💡 参考 OLLAMA_GUIDE.md 进行配置。")
    
    # 显示一些使用提示
    if passed >= 2:
        print("\n📋 使用提示:")
        print("1. 运行主程序: python src/main.py")
        print("2. 选择AI分析功能")
        print("3. 选择'本地Ollama（离线，推荐）'")
        print("4. 享受离线AI分析功能！")

if __name__ == "__main__":
    main()