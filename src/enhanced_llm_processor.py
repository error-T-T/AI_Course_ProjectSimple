#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增强版LLM处理器 - 生成个性化学习建议和练习题
"""

import json
import time
from typing import Dict, List, Optional, Any

class EnhancedLLMProcessor:
    """增强版LLM处理器"""
    
    def __init__(self, api_type: str = "deepseek"):
        self.api_type = api_type
        # 基础LLM功能保持原样
    
    def generate_personalized_advice(self, analysis_data: Dict, student_profile: Dict = None) -> str:
        """生成个性化学习建议"""
        
        prompt = f"""你是一个经验丰富的数学老师，请根据以下学生的错题分析数据，生成个性化的学习建议：

【学生错题分析】
{json.dumps(analysis_data, ensure_ascii=False, indent=2)}

【学生特点】
{json.dumps(student_profile if student_profile else {"level": "大学生", "goal": "提高数学计算能力"}, ensure_ascii=False, indent=2)}

请按以下格式提供建议：
1. 📊 总体评价（基于数据分析）
2. 🎯 重点突破（指出最需要改进的2-3个方面）
3. 📚 学习策略（具体的学习方法和时间安排建议）
4. ✅ 行动计划（可执行的3-5个具体行动）
5. 💪 鼓励话语（给予积极的鼓励）

请用中文回答，语气亲切专业。"""

        return self._call_llm_api(prompt)
    
    def generate_custom_questions(self, weak_knowledge: List[str], difficulty: str = "medium", count: int = 3) -> str:
        """生成定制练习题"""
        
        prompt = f"""请生成{count}道关于以下知识点的{difficulty}难度数学练习题：

知识点：{', '.join(weak_knowledge)}

要求：
1. 每道题都要针对特定的知识点
2. 题目难度为{difficulty}（1-简单，2-中等，3-困难）
3. 包含完整的题目、解题思路和答案
4. 数学公式使用LaTeX格式
5. 按以下格式输出：

【题目1】
题目：[题目内容]
知识点：[具体知识点]
难度：[1-3]
解题思路：[详细思路]
答案：[最终答案]

【题目2】
..."""

        return self._call_llm_api(prompt)
    
    def analyze_learning_pattern(self, wrong_questions: List[Dict]) -> str:
        """分析学习模式"""
        
        # 提取关键信息
        error_types = [q.get('error_type', '未知') for q in wrong_questions]
        knowledge_tags = []
        for q in wrong_questions:
            tags = q.get('knowledge_tags', [])
            if isinstance(tags, list):
                knowledge_tags.extend(tags)
        
        from collections import Counter
        common_errors = Counter(error_types).most_common(3)
        common_knowledge = Counter(knowledge_tags).most_common(5)
        
        prompt = f"""分析以下学生的学习模式：

【常见错误类型】
{common_errors}

【薄弱知识点】
{common_knowledge}

【学习特点分析】
请分析：
1. 这位学生的典型错误模式是什么？
2. 知识结构上存在哪些问题？
3. 可能的学习习惯问题？
4. 针对性的改进策略？

请用中文回答，分析要具体有针对性。"""

        return self._call_llm_api(prompt)
    
    def generate_review_plan(self, weak_points: List, days: int = 7) -> str:
        """生成详细的复习计划"""
        
        prompt = f"""请制定一个为期{days}天的数学复习计划：

【需要复习的内容】
{json.dumps(weak_points, ensure_ascii=False, indent=2)}

要求：
1. 制定每天的具体学习任务
2. 每天安排2-3个知识点
3. 包含练习题数量和类型建议
4. 有阶段性的自我检测安排
5. 时间安排要合理可行

请按以下格式输出：
📅 第1天：[日期]
  • 上午：[任务1]
  • 下午：[任务2]
  • 晚上：[复习和总结]

📅 第2天：[日期]
..."""

        return self._call_llm_api(prompt)

def interactive_ai_analysis():
    """交互式AI分析"""
    print("\n[🤖 AI智能分析增强版]")
    
    try:
        from query_engine import QueryEngine
        from enhanced_analyzer import EnhancedAnalyzer
        
        engine = QueryEngine()
        analyzer = EnhancedAnalyzer(engine)
        
        print("请选择AI分析功能：")
        print("1. 🎯 生成个性化学习建议")
        print("2. 📝 生成定制练习题")
        print("3. 🔍 分析学习模式")
        print("4. 📅 制定复习计划")
        print("5. 🧠 综合AI分析报告")
        
        choice = input("请选择 (1-5): ").strip()
        
        processor = EnhancedLLMProcessor("deepseek")
        
        if choice == "1":
            # 获取分析数据
            basic_stats = analyzer.get_basic_statistics()
            weak_points = analyzer.identify_weak_points()
            
            analysis_data = {
                "basic_statistics": basic_stats.data,
                "weak_points": weak_points.data.get('weak_knowledge_points', [])[:5]
            }
            
            # 获取学生信息
            print("\n请提供一些个人信息（可选）：")
            grade = input("年级（如：大一）: ").strip()
            goal = input("学习目标（如：期末考试90分）: ").strip()
            
            student_profile = {
                "grade": grade if grade else "大学生",
                "goal": goal if goal else "提高数学成绩"
            }
            
            print("\n🤖 AI正在生成个性化建议...")
            advice = processor.generate_personalized_advice(analysis_data, student_profile)
            
            print("\n" + "═" * 60)
            print("🎯 个性化学习建议")
            print("═" * 60)
            print(advice)
            print("═" * 60)
            
        elif choice == "2":
            # 获取薄弱知识点
            weak_result = analyzer.identify_weak_points()
            weak_knowledge = [item[0] for item in weak_result.data.get('weak_knowledge_points', [])[:3]]
            
            if weak_knowledge:
                print(f"\n发现薄弱知识点: {', '.join(weak_knowledge)}")
                
                print("\n请选择题型难度：")
                print("1. 简单（基础巩固）")
                print("2. 中等（能力提升）")
                print("3. 困难（挑战自我）")
                
                diff_choice = input("请选择 (1-3): ").strip()
                difficulty_map = {"1": "简单", "2": "中等", "3": "困难"}
                difficulty = difficulty_map.get(diff_choice, "中等")
                
                count = input("生成几道题？ (1-5): ").strip()
                try:
                    count = min(max(1, int(count)), 5)
                except:
                    count = 3
                
                print(f"\n🤖 正在生成{difficulty}难度的练习题...")
                questions = processor.generate_custom_questions(weak_knowledge, difficulty, count)
                
                print("\n" + "═" * 60)
                print("📝 定制练习题")
                print("═" * 60)
                print(questions)
                print("═" * 60)
                
                # 保存练习题
                if input("\n是否保存练习题？(y/n): ").strip().lower() == 'y':
                    filename = f"定制练习题_{time.strftime('%Y%m%d_%H%M%S')}.txt"
                    with open(filename, 'w', encoding='utf-8') as f:
                        f.write(questions)
                    print(f"✅ 已保存到: {filename}")
            else:
                print("🎉 没有发现明显的薄弱知识点！")
                
        elif choice == "3":
            print("\n🤖 正在分析学习模式...")
            pattern = processor.analyze_learning_pattern(engine.data)
            
            print("\n" + "═" * 60)
            print("🔍 学习模式分析")
            print("═" * 60)
            print(pattern)
            print("═" * 60)
            
        elif choice == "4":
            weak_result = analyzer.identify_weak_points()
            weak_points = weak_result.data.get('weak_knowledge_points', [])[:5]
            
            if weak_points:
                days = input("制定几天的复习计划？ (3-14): ").strip()
                try:
                    days = min(max(3, int(days)), 14)
                except:
                    days = 7
                
                print(f"\n🤖 正在制定{days}天复习计划...")
                plan = processor.generate_review_plan(weak_points, days)
                
                print("\n" + "═" * 60)
                print("📅 详细复习计划")
                print("═" * 60)
                print(plan)
                print("═" * 60)
                
                # 保存计划
                if input("\n是否保存复习计划？(y/n): ").strip().lower() == 'y':
                    filename = f"复习计划_{time.strftime('%Y%m%d_%H%M%S')}.txt"
                    with open(filename, 'w', encoding='utf-8') as f:
                        f.write(plan)
                    print(f"✅ 已保存到: {filename}")
            else:
                print("🎉 没有需要特别复习的内容！")
                
        elif choice == "5":
            print("\n🤖 正在生成综合AI分析报告...")
            print("这可能需要一些时间，请稍候...")
            
            # 执行多项分析
            basic_stats = analyzer.get_basic_statistics()
            weak_points = analyzer.identify_weak_points()
            
            analysis_data = {
                "basic_stats": basic_stats.data,
                "weak_points": weak_points.data.get('weak_knowledge_points', [])[:5],
                "total_questions": len(engine.data)
            }
            
            # 生成综合报告
            prompt = f"""请根据以下错题分析数据，生成一份完整的学习分析报告：

【分析数据】
{json.dumps(analysis_data, ensure_ascii=False, indent=2)}

报告应包括：
1. 📊 学习现状总览
2. 🎯 优势与不足分析
3. 📚 具体改进建议
4. ⏰ 时间规划建议
5. 💪 激励与展望

请用正式的报告格式，语言专业但不失亲切。"""

            report = processor._call_llm_api(prompt)
            
            print("\n" + "═" * 60)
            print("📋 综合AI分析报告")
            print("═" * 60)
            print(report)
            print("═" * 60)
            
            # 保存报告
            if input("\n是否保存完整报告？(y/n): ").strip().lower() == 'y':
                filename = f"AI分析报告_{time.strftime('%Y%m%d_%H%M%S')}.txt"
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(report)
                print(f"✅ 已保存到: {filename}")
                
    except Exception as e:
        print(f"❌ AI分析失败: {e}")
        import traceback
        traceback.print_exc()