#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
独立的数据分析模块，用于调试
"""

import sys
import os
from pathlib import Path

# 添加当前目录到Python路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

def test_analyzer():
    """测试分析模块"""
    print("🧪 测试数据分析模块...")
    
    try:
        # 导入模块
        from query_engine import QueryEngine
        from analyzer import DataAnalyzer
        
        print("1. 加载数据...")
        engine = QueryEngine()
        print(f"   数据量: {len(engine.data)} 条记录")
        
        print("\n2. 创建分析器...")
        analyzer = DataAnalyzer(engine)
        
        print("\n3. 测试基础统计...")
        try:
            stats = analyzer.get_basic_statistics()
            print(f"   成功获取统计: {stats.keys()}")
            if stats:
                print(f"   总题数: {stats.get('total_count', 0)}")
        except Exception as e:
            print(f"   ❌ 基础统计失败: {e}")
            import traceback
            traceback.print_exc()
        
        print("\n4. 测试薄弱点识别...")
        try:
            weak_points = analyzer.identify_weak_points()
            print(f"   薄弱点数量: {weak_points.get('weak_knowledge_count', 0)}")
        except Exception as e:
            print(f"   ❌ 薄弱点识别失败: {e}")
            import traceback
            traceback.print_exc()
        
        print("\n✅ 测试完成")
        
    except ImportError as e:
        print(f"❌ 模块导入失败: {e}")
        print("请确保 query_engine.py 和 analyzer.py 存在")
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_analyzer()