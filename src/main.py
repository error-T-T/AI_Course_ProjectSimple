#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
《AI辅助的高等数学错题智能分析系统》- 核心版
专注于数据处理和智能分析
"""

import os
import sys
import time
import json  # 在顶部导入json模块
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
CSV_FILE = DATA_DIR / "wrong_questions_template.csv"

def display_welcome():
    """欢迎界面"""
    print("╔══════════════════════════════════════════╗")
    print("║   AI辅助的高等数学错题智能分析系统          ║")
    print("║       专注于数据处理与智能分析            ║")
    print("╚══════════════════════════════════════════╝")
    print("\n📋 使用流程：")
    print("1. 使用AI助手（ChatGPT/Claude等）识别错题图片")
    print("2. 复制生成的JSON格式数据到本系统")
    print("3. 系统自动分析、统计并生成个性化建议")
    print("4. 查看详细的可视化图表和复习计划")
    print("\n📝 提示词模板（复制给AI助手）：")
    print("─" * 50)
    print(get_ai_prompt_template())
    print("─" * 50)

def get_ai_prompt_template():
    """获取AI识别提示词模板"""
    return """请识别这张数学错题图片，并按以下JSON格式返回：

{
  "subject": "高等数学或线性代数",
  "question_text": "题目内容（数学公式用LaTeX格式，如 $\\frac{dy}{dx} = 2x$）",
  "user_answer": "我的错误答案",
  "correct_answer": "正确答案",
  "error_type": "错误类型（如计算错误、概念错误、公式错误、理解错误等）",
  "error_details": "详细的错误分析",
  "knowledge_tags": ["导数", "极限", "积分"],  // 相关的知识点
  "difficulty_level": 3,  // 难度等级1-5（1最简单，5最难）
  "last_review_date": "2024-01-01"  // 错题日期，格式YYYY-MM-DD
}

重要要求：
1. 数学公式必须使用LaTeX格式
2. 知识点标签要具体、准确
3. 难度评估要合理：简单题1-2，中等题3，难题4-5
4. 错误分析要详细，帮助学生理解错误原因
5. 日期使用错题发生的日期
"""

def clean_file_path(file_path: str) -> str:
    """清理文件路径，去除可能的引号和空格"""
    return file_path.strip().strip('"').strip("'").strip()

def show_menu():
    """主菜单"""
    print("\n" + "═" * 55)
    print("📚 AI辅助错题分析系统")
    print("═" * 55)
    print("1. 📋 查看AI识别提示词模板")
    print("2. 📥 导入AI识别的数据（JSON格式）")
    print("3. 🔍 查询错题记录")
    print("4. 📊 查看统计分析")
    print("5. 🤖 AI智能分析（生成个性化建议）")
    print("6. 📈 生成可视化图表")
    print("7. 📄 导出学习报告")
    print("8. ⚙️  系统配置")
    print("0. 🚪 退出系统")
    print("═" * 55)
    return input("请选择 (0-8): ").strip()

def handle_import_data():
    """导入AI识别的数据"""
    print("\n[📥 导入AI识别的数据]")
    print("请选择导入方式：")
    print("1. 粘贴JSON格式数据")
    print("2. 从JSON文件导入")
    print("3. 手动输入错题")
    
    choice = input("请选择 (1-3): ").strip()
    
    try:
        from query_engine import QueryEngine
        engine = QueryEngine()
        
        if choice == "1":
            # 粘贴JSON数据
            print("\n请粘贴AI生成的JSON数据（可以多组，用逗号分隔）：")
            json_data = input().strip()
            
            # 尝试解析JSON
            try:
                if json_data.startswith('['):
                    records = json.loads(json_data)
                elif json_data.startswith('{'):
                    records = [json.loads(json_data)]
                else:
                    # 尝试处理可能的多条记录
                    json_data = json_data.replace('}{', '},{')
                    if json_data.startswith('{') and json_data.endswith('}'):
                        records = json.loads(f'[{json_data}]')
                    else:
                        print("❌ JSON格式不正确")
                        return
                
                success_count = 0
                for record in records:
                    # 添加到数据库
                    if engine.add_record(record):
                        success_count += 1
                        print(f"✅ 已添加题目: {record.get('question_text', '')[:50]}...")
                    else:
                        print(f"❌ 添加题目失败")
                
                print(f"\n📊 导入完成: 成功 {success_count}/{len(records)} 条")
                
            except json.JSONDecodeError as e:
                print(f"❌ JSON解析失败: {e}")
                print(f"💡 请确保JSON格式正确")
            except Exception as e:
                print(f"❌ 导入失败: {e}")
            
        elif choice == "2":
            # 从文件导入
            file_path = input("请输入JSON文件路径: ").strip()
            file_path = clean_file_path(file_path)
            
            if not os.path.exists(file_path):
                print(f"❌ 文件不存在: {file_path}")
                return
            
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    file_content = f.read()
                    
                # 尝试解析JSON
                if file_content.strip().startswith('['):
                    records = json.loads(file_content)
                else:
                    records = [json.loads(file_content)]
                
                success_count = 0
                for record in records:
                    if engine.add_record(record):
                        success_count += 1
                
                print(f"✅ 从文件导入成功: {success_count}/{len(records)} 条记录")
                
            except json.JSONDecodeError as e:
                print(f"❌ JSON文件格式错误: {e}")
                print(f"💡 请检查JSON文件格式是否正确")
            except Exception as e:
                print(f"❌ 文件读取失败: {e}")
            
        elif choice == "3":
            # 手动输入
            print("\n[📝 手动输入错题]")
            record = {}
            record['subject'] = input("科目 (高等数学/线性代数): ").strip() or "高等数学"
            record['question_text'] = input("题目内容: ").strip()
            record['user_answer'] = input("你的错误答案: ").strip()
            record['correct_answer'] = input("正确答案: ").strip()
            record['error_type'] = input("错误类型 (计算错误/概念错误/公式错误等): ").strip() or "计算错误"
            record['error_details'] = input("错误分析: ").strip()
            
            tags = input("知识点标签 (用逗号分隔): ").strip()
            record['knowledge_tags'] = [tag.strip() for tag in tags.split(',')] if tags else []
            
            # 自动评估难度
            question_length = len(record['question_text'])
            if question_length > 150:
                difficulty = 4
            elif question_length > 80:
                difficulty = 3
            else:
                difficulty = 2
            
            difficulty_input = input(f"题目难度 (1-5, 回车使用自动评估 {difficulty}): ").strip()
            if difficulty_input:
                try:
                    difficulty = max(1, min(5, int(difficulty_input)))
                except:
                    pass
            
            # 日期输入
            import datetime
            today = datetime.datetime.now().strftime("%Y-%m-%d")
            date_input = input(f"错题日期 (YYYY-MM-DD, 回车使用今天 {today}): ").strip()
            if date_input:
                try:
                    datetime.datetime.strptime(date_input, "%Y-%m-%d")
                    record_date = date_input
                except:
                    record_date = today
            else:
                record_date = today
            
            # 设置其他字段
            record['is_understood'] = False
            record['difficulty_level'] = difficulty
            record['mastery_level'] = 0  # 初始掌握度为0
            record['review_count'] = 0
            record['confidence_score'] = 0.0
            record['tags'] = ['手动输入']
            record['correct_steps'] = []
            record['user_steps'] = []
            record['last_review_date'] = record_date  # 使用用户输入的日期
            record['source_type'] = '手动输入'
            record['priority_score'] = 5
            record['review_interval'] = 7
            record['learning_objective'] = f'掌握{record["subject"]}相关知识'
            record['related_questions'] = []
            record['teacher_comment'] = '手动输入记录'
            
            if engine.add_record(record):
                print("✅ 手动输入成功")
                print(f"📅 记录日期: {record_date}")
                print(f"📊 自动评估难度: {difficulty}/5")
            else:
                print("❌ 手动输入失败")
        
        else:
            print("⚠ 无效选择")
            
    except ImportError as e:
        print(f"❌ 模块导入失败: {e}")
        print("💡 请确保query_engine.py模块已创建")
    except Exception as e:
        print(f"❌ 导入失败: {e}")
        import traceback
        traceback.print_exc()

def handle_query():
    """查询错题"""
    try:
        from query_engine import QueryEngine
        engine = QueryEngine()
        
        print(f"\n📊 当前共有 {engine.get_record_count()} 条错题记录")
        
        print("\n查询选项：")
        print("1. 按知识点查询")
        print("2. 按科目查询")
        print("3. 按错误类型查询")
        print("4. 查看所有记录")
        
        choice = input("请选择 (1-4): ").strip()
        
        if choice == "1":
            knowledge = input("请输入知识点: ").strip()
            results = engine.query_by_knowledge(knowledge)
        elif choice == "2":
            subject = input("请输入科目: ").strip()
            results = engine.query_by_subject(subject)
        elif choice == "3":
            error_type = input("请输入错误类型: ").strip()
            results = engine.query_by_error_type(error_type)
        else:
            results = engine.get_all_records()
        
        if results:
            print(f"\n🔍 找到 {len(results)} 条记录：")
            for i, record in enumerate(results[:10], 1):
                print(f"\n{i}. [{record.get('subject')}] {record.get('question_text', '')[:60]}...")
                print(f"   错误: {record.get('error_type')} | 知识点: {', '.join(record.get('knowledge_tags', []))}")
        else:
            print("⚠ 未找到相关记录")
            
    except Exception as e:
        print(f"❌ 查询失败: {e}")

def main():
    """主程序"""
    display_welcome()
    
    # 检查数据目录
    DATA_DIR.mkdir(exist_ok=True)
    if not CSV_FILE.exists():
        print(f"\n⚠ 数据文件不存在，正在创建...")
        from file_importer import FileImporter
        importer = FileImporter(str(CSV_FILE))
    
    input("\n按Enter键继续...")
    
    while True:
        try:
            choice = show_menu()
            
            if choice == "1":
                print("\n📝 AI识别提示词模板：")
                print("─" * 60)
                print(get_ai_prompt_template())
                print("─" * 60)
                
            elif choice == "2":
                handle_import_data()
            elif choice == "3":
                handle_query()
            elif choice == "4":
                from analyzer import analyze_data
                analyze_data()
            elif choice == "5":
                from llm_processor import analyze_with_llm
                analyze_with_llm()
            elif choice == "6":
                handle_visualization()
            elif choice == "7":
                handle_export_report()
            elif choice == "8":
                handle_config()
            elif choice == "0":
                print("\n感谢使用！祝学习进步！")
                break
            else:
                print("⚠ 无效选项")
            
            if choice != "0":
                input("\n按Enter键返回主菜单...")
                
        except KeyboardInterrupt:
            print("\n\n程序退出")
            break
        except Exception as e:
            print(f"\n❌ 错误: {e}")
            import traceback
            traceback.print_exc()
            input("\n按Enter键继续...")

def handle_analysis():
    """处理数据分析"""
    try:
        # 从analyzer模块导入analyze_data函数
        from analyzer import analyze_data
        print("\n[📊 数据分析功能]")
        analyze_data()
    except ImportError as e:
        print(f"⚠ 分析模块导入失败: {e}")
        print("💡 请确保analyzer.py文件已创建")

def handle_llm_analysis():
    """处理LLM智能分析"""
    try:
        # 使用增强版LLM分析
        from llm_processor import analyze_with_llm_enhanced
        print("\n[🤖 AI智能分析功能（增强版）]")
        analyze_with_llm_enhanced()
    except ImportError as e:
        print(f"⚠ LLM分析模块导入失败: {e}")
        print("💡 请确保llm_processor.py文件已创建")
        
def handle_visualization():
    """生成可视化图表"""
    print("\n[📈 生成可视化图表]")
    
    try:
        from analyzer import DataAnalyzer
        from query_engine import QueryEngine
        
        engine = QueryEngine()
        analyzer = DataAnalyzer(engine)
        
        print("请选择图表类型：")
        print("1. 📊 知识点掌握度热力图")
        print("2. 📊 错误类型分布图")
        print("3. 📈 学习进度趋势图")
        print("4. 📊 难度分布雷达图")
        print("5. 📊 科目对比图")
        print("6. 📊 综合报告（所有图表）")
        
        choice = input("请选择 (1-6): ").strip()
        
        if choice == "1":
            analyzer.create_knowledge_heatmap()
        elif choice == "2":
            analyzer.create_error_distribution_chart()
        elif choice == "3":
            analyzer.create_learning_progress_chart()
        elif choice == "4":
            analyzer.create_difficulty_radar()
        elif choice == "5":
            analyzer.create_subject_comparison_chart()
        elif choice == "6":
            print("\n🔄 正在生成综合报告...")
            analyzer.create_knowledge_heatmap("report_knowledge_heatmap.png")
            analyzer.create_error_distribution_chart("report_error_distribution.png")
            analyzer.create_learning_progress_chart("report_learning_progress.png")
            analyzer.create_subject_comparison_chart("report_subject_comparison.png")
            print("✅ 综合报告已生成，请查看当前目录的PNG文件")
        else:
            print("⚠ 无效选择")
            
    except Exception as e:
        print(f"❌ 生成图表失败: {e}")
        import traceback
        traceback.print_exc()

def handle_export_report():
    """导出学习报告"""
    print("\n[📄 导出学习报告]")
    
    try:
        from analyzer import DataAnalyzer
        from query_engine import QueryEngine
        import json
        from datetime import datetime
        
        engine = QueryEngine()
        analyzer = DataAnalyzer(engine)
        
        # 生成分析结果
        print("正在生成学习报告...")
        basic_stats = analyzer.get_basic_statistics()
        weak_points = analyzer.identify_weak_points()
        
        # 构建报告
        report = {
            "生成时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "错题总数": engine.get_record_count(),
            "基础统计": basic_stats.data,
            "薄弱知识点": weak_points.data.get('weak_knowledge_points', [])[:5],
            "学习建议": weak_points.recommendations,
            "复习计划": generate_review_plan(engine, weak_points)
        }
        
        # 保存报告
        report_file = DATA_DIR / f"学习报告_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        print(f"✅ 学习报告已保存: {report_file}")
        
        # 询问是否生成文本版本
        if input("\n是否生成文本版本？(y/n): ").strip().lower() == 'y':
            generate_text_report(report, report_file.with_suffix('.txt'))
            
    except Exception as e:
        print(f"❌ 导出失败: {e}")

def generate_review_plan(engine, weak_points):
    """生成复习计划"""
    plan = []
    weak_knowledge = weak_points.data.get('weak_knowledge_points', [])
    
    for i, (knowledge, stats) in enumerate(weak_knowledge[:5], 1):
        plan.append({
            "优先级": i,
            "知识点": knowledge,
            "掌握程度": f"{stats.get('avg_mastery', 0):.1f}/10",
            "相关题目数": stats.get('count', 0),
            "建议复习时间": f"{max(30, stats.get('count', 0) * 10)} 分钟",
            "复习重点": f"重点练习{knowledge}相关的{stats.get('count', 0)}道错题"
        })
    
    return plan

def generate_text_report(report, filepath):
    """生成文本格式的报告"""
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(f"学习分析报告\n")
        f.write(f"生成时间: {report['生成时间']}\n")
        f.write("=" * 60 + "\n\n")
        
        f.write(f"📊 错题统计\n")
        f.write(f"错题总数: {report['错题总数']}\n")
        
        stats = report['基础统计']
        f.write(f"平均掌握程度: {stats.get('avg_mastery', 0):.1f}/10\n")
        f.write(f"平均难度: {stats.get('avg_difficulty', 0):.1f}/5\n\n")
        
        f.write(f"⚠ 薄弱知识点\n")
        for item in report['薄弱知识点'][:3]:
            f.write(f"  • {item[0]}: 掌握程度 {item[1].get('avg_mastery', 0):.1f}/10\n")
        
        f.write(f"\n💡 学习建议\n")
        for i, suggestion in enumerate(report['学习建议'][:3], 1):
            f.write(f"{i}. {suggestion}\n")
        
        f.write(f"\n📅 复习计划\n")
        for item in report['复习计划']:
            f.write(f"  {item['优先级']}. {item['知识点']}: {item['建议复习时间']}\n")
    
    print(f"📄 文本报告已生成: {filepath}")

def handle_config():
    """系统配置"""
    print("\n[⚙️ 系统配置]")
    
    try:
        from config_manager import config_manager
        
        print("配置选项：")
        print("1. 查看当前配置")
        print("2. 设置API密钥（用于AI智能分析）")
        print("3. 设置数据保存路径")
        print("4. 返回主菜单")
        
        choice = input("请选择 (1-4): ").strip()
        
        if choice == "1":
            config_manager.show_config()
            
            print("\n是否查看简化配置？(y/n): ", end="")
            simple_choice = input().strip().lower()
            if simple_choice == 'y':
                config_manager.show_config_simple()
        
        elif choice == "2":
            print("\n请选择AI服务：")
            print("1. 智谱AI")
            print("2. DeepSeek")
            print("3. OpenAI")
            print("4. 检查Ollama状态")
            
            api_choice = input("请选择 (1-4): ").strip()
            
            if api_choice == "1":
                key = input("请输入智谱AI API Key: ").strip()
                config_manager.set("api_keys.zhipuai", key)
                print("✅ 智谱AI API Key已设置")
            elif api_choice == "2":
                key = input("请输入DeepSeek API Key: ").strip()
                config_manager.set("api_keys.deepseek", key)
                print("✅ DeepSeek API Key已设置")
            elif api_choice == "3":
                key = input("请输入OpenAI API Key: ").strip()
                config_manager.set("api_keys.openai", key)
                print("✅ OpenAI API Key已设置")
            elif api_choice == "4":
                # 检查Ollama状态
                try:
                    from ollama_manager import check_ollama_available
                    if check_ollama_available():
                        print("✅ Ollama服务运行正常")
                        from ollama_manager import ollama_manager
                        models = ollama_manager.list_models()
                        print(f"📦 可用模型: {', '.join(models)}")
                        print(f"🎯 默认模型: {ollama_manager.get_default_model()}")
                    else:
                        print("❌ Ollama服务未运行")
                except Exception as e:
                    print(f"❌ 检查Ollama状态失败: {e}")
        
        elif choice == "3":
            path = input("请输入数据保存路径: ").strip()
            config_manager.set("paths.data_dir", path)
            print("✅ 数据路径已更新")
            
        elif choice == "4":
            return
        
        else:
            print("⚠ 无效选择")
            
    except Exception as e:
        print(f"❌ 配置失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()