#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
终端UI美化模块 - 优化数学符号显示
"""

import sys
import os
from typing import List, Dict, Any

class TerminalUI:
    """终端UI美化"""
    
    @staticmethod
    def display_header(title: str):
        """显示标题"""
        print("\n" + "═" * 60)
        print(f"🎯 {title}")
        print("═" * 60)
    
    @staticmethod
    def display_success(message: str):
        """显示成功消息"""
        print(f"✅ {message}")
    
    @staticmethod
    def display_error(message: str):
        """显示错误消息"""
        print(f"❌ {message}")
    
    @staticmethod
    def display_warning(message: str):
        """显示警告消息"""
        print(f"⚠ {message}")
    
    @staticmethod
    def display_info(message: str):
        """显示信息消息"""
        print(f"ℹ {message}")
    
    @staticmethod
    def display_progress_bar(iteration: int, total: int, length: int = 50):
        """显示进度条"""
        percent = ("{0:.1f}").format(100 * (iteration / float(total)))
        filled_length = int(length * iteration // total)
        bar = '█' * filled_length + '░' * (length - filled_length)
        sys.stdout.write(f'\r|{bar}| {percent}%')
        sys.stdout.flush()
    
    @staticmethod
    def display_math_question(question: Dict):
        """美化显示数学题目"""
        print("\n" + "─" * 60)
        print(f"📝 题目ID: {question.get('question_id')}")
        print(f"📚 科目: {question.get('subject')}")
        
        # 处理LaTeX公式显示
        question_text = question.get('question_text', '')
        if '$' in question_text:
            print("📋 题目（包含LaTeX公式）:")
            # 简单处理LaTeX显示
            lines = question_text.split('\n')
            for line in lines:
                if '$' in line:
                    print(f"   {line}")
                else:
                    print(f"   {line}")
        else:
            print(f"📋 题目: {question_text[:80]}...")
        
        print(f"🔍 错误类型: {question.get('error_type')}")
        print(f"🎯 掌握程度: {question.get('mastery_level')}/10")
        print("─" * 60)
    
    @staticmethod
    def display_knowledge_card(knowledge: str, mastery: float, count: int):
        """显示知识点卡片"""
        # 根据掌握程度选择颜色
        if mastery >= 7:
            color = "🟢"
        elif mastery >= 5:
            color = "🟡"
        else:
            color = "🔴"
        
        print(f"{color} {knowledge}")
        print(f"   掌握度: {mastery:.1f}/10 | 相关题目: {count}题")
        print(f"   {'█' * int(mastery)}{'░' * (10 - int(mastery))}")
    
    @staticmethod
    def display_statistics(stats: Dict):
        """显示统计信息"""
        print("\n📊 学习统计")
        print("─" * 40)
        
        if 'total_count' in stats:
            print(f"📚 总错题数: {stats['total_count']}")
        
        if 'avg_mastery' in stats:
            mastery = stats['avg_mastery']
            color = "🟢" if mastery >= 7 else "🟡" if mastery >= 5 else "🔴"
            print(f"{color} 平均掌握度: {mastery:.1f}/10")
        
        if 'understood_count' in stats and 'total_count' in stats:
            total = stats['total_count']
            understood = stats['understood_count']
            percentage = (understood / total * 100) if total > 0 else 0
            print(f"✅ 已理解题目: {understood}/{total} ({percentage:.1f}%)")
        
        print("─" * 40)
    
    @staticmethod
    def display_menu(options: List[Dict[str, str]]):
        """显示菜单"""
        print("\n请选择操作：")
        for option in options:
            print(f"{option['key']}. {option['emoji']} {option['text']}")
        print("─" * 40)
        return input("请输入选项: ").strip()
    
    @staticmethod
    def display_loading(message: str = "处理中"):
        """显示加载动画"""
        import time
        animation = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
        
        for i in range(20):
            sys.stdout.write(f"\r{animation[i % len(animation)]} {message}")
            sys.stdout.flush()
            time.sleep(0.1)
        
        sys.stdout.write("\r✅ 完成！\n")
    
    @staticmethod
    def display_latex_hint():
        """显示LaTeX公式输入提示"""
        print("\n💡 LaTeX公式输入提示：")
        print("─" * 50)
        print("常用数学符号：")
        print("  • 分数: \\frac{分子}{分母} 或 $\\frac{a}{b}$")
        print("  • 积分: \\int_{a}^{b} f(x) dx 或 $\\int_{0}^{1} x^2 dx$")
        print("  • 求和: \\sum_{i=1}^{n} i 或 $\\sum_{i=1}^{n} i$")
        print("  • 极限: \\lim_{x \\to 0} \\frac{\\sin x}{x}")
        print("  • 矩阵: \\begin{matrix} a & b \\\\ c & d \\end{matrix}")
        print("─" * 50)
        print("提示：AI助手可以很好地处理LaTeX公式，直接复制即可！")

# ============ 使用示例 ============

def demo_terminal_ui():
    """演示终端UI"""
    ui = TerminalUI()
    
    ui.display_header("终端UI演示")
    
    # 显示进度条
    print("进度条演示：")
    for i in range(101):
        ui.display_progress_bar(i, 100, 40)
        import time
        time.sleep(0.01)
    print("\n")
    
    # 显示知识点卡片
    print("知识点卡片演示：")
    ui.display_knowledge_card("导数与微分", 8.5, 12)
    ui.display_knowledge_card("多重积分", 4.2, 8)
    ui.display_knowledge_card("矩阵运算", 6.8, 15)
    
    # 显示统计信息
    stats = {
        'total_count': 35,
        'avg_mastery': 6.5,
        'understood_count': 22
    }
    ui.display_statistics(stats)
    
    # 显示菜单
    options = [
        {'key': '1', 'emoji': '📥', 'text': '导入数据'},
        {'key': '2', 'emoji': '📊', 'text': '查看分析'},
        {'key': '3', 'emoji': '🤖', 'text': 'AI建议'}
    ]
    ui.display_menu(options)
    
    # 显示LaTeX提示
    ui.display_latex_hint()
    
    # 显示加载动画
    ui.display_loading("正在分析数据")

if __name__ == "__main__":
    demo_terminal_ui()