#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据分析模块 - 增强版
修复数据统计问题，添加新功能
"""

import json
import statistics
import math
import os
import sys
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from collections import Counter, defaultdict

try:
    # ============ 在导入matplotlib之前设置环境变量 ============
    # 设置matplotlib使用Agg后端（不显示窗口）以避免GUI问题
    import matplotlib
    matplotlib.use('Agg')  # 使用非交互式后端
    
    import matplotlib.pyplot as plt
    import numpy as np
    from matplotlib.patches import Circle, Wedge, Polygon
    from matplotlib.collections import PatchCollection
    
    # ============ 中文字体完整解决方案 ============
    def setup_chinese_font():
        """设置中文字体 - 完整方案"""
        # 获取当前操作系统
        system = sys.platform.lower()
        
        # 常见中文字体在不同系统的路径
        font_paths = []
        
        if system.startswith('win'):  # Windows
            # Windows字体目录
            windir = os.environ.get('WINDIR', 'C:\\Windows')
            font_paths = [
                f'{windir}\\Fonts\\msyh.ttc',      # 微软雅黑
                f'{windir}\\Fonts\\simhei.ttf',    # 黑体
                f'{windir}\\Fonts\\simsun.ttc',    # 宋体
                f'{windir}\\Fonts\\msjh.ttc',      # 微软正黑
                f'{windir}\\Fonts\\Deng.ttf',      # 等线
            ]
        elif system.startswith('darwin'):  # macOS
            font_paths = [
                '/System/Library/Fonts/PingFang.ttc',      # 苹方
                '/System/Library/Fonts/STHeiti Light.ttc', # 华文黑体
                '/System/Library/Fonts/STHeiti Medium.ttc',
                '/Library/Fonts/Arial Unicode.ttf',        # Arial Unicode
            ]
        else:  # Linux
            font_paths = [
                '/usr/share/fonts/truetype/wqy/wqy-microhei.ttc',  # 文泉驿微米黑
                '/usr/share/fonts/truetype/arphic/uming.ttc',      # AR PL UMing
                '/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc',  # Noto Sans
                '/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf',
            ]
        
        # 尝试添加项目内的字体（如果存在）
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        project_fonts = [
            os.path.join(project_root, 'fonts', 'simhei.ttf'),
            os.path.join(project_root, 'fonts', 'msyh.ttc'),
        ]
        font_paths.extend(project_fonts)
        
        # 尝试设置字体
        success = False
        
        for font_path in font_paths:
            if os.path.exists(font_path):
                try:
                    # 添加到字体管理器
                    matplotlib.font_manager.fontManager.addfont(font_path)
                    
                    # 获取字体属性
                    font_prop = matplotlib.font_manager.FontProperties(fname=font_path)
                    font_name = font_prop.get_name()
                    
                    # 设置默认字体
                    plt.rcParams['font.sans-serif'] = [font_name]
                    plt.rcParams['axes.unicode_minus'] = False
                    
                    print(f"✅ 成功设置中文字体: {font_name} ({font_path})")
                    success = True
                    break
                    
                except Exception as e:
                    print(f"⚠ 加载字体失败 {font_path}: {e}")
                    continue
        
        if not success:
            # 如果以上都失败，尝试使用系统字体别名
            print("⚠ 未找到字体文件，尝试使用系统字体别名...")
            try:
                # Windows
                if system.startswith('win'):
                    plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'DejaVu Sans']
                # macOS
                elif system.startswith('darwin'):
                    plt.rcParams['font.sans-serif'] = ['PingFang SC', 'Hiragino Sans GB', 'AppleGothic']
                # Linux
                else:
                    plt.rcParams['font.sans-serif'] = ['WenQuanYi Micro Hei', 'DejaVu Sans', 'Arial Unicode MS']
                
                plt.rcParams['axes.unicode_minus'] = False
                print("✅ 使用系统字体别名")
                success = True
                
            except Exception as e:
                print(f"❌ 设置字体别名失败: {e}")
        
        if not success:
            print("❌ 无法设置中文字体，图表将无法显示中文")
            print("💡 请安装中文字体或下载字体文件到项目fonts目录")
        
        return success
    
    # 执行字体设置
    setup_chinese_font()
    
    HAS_MATPLOTLIB = True
    
except ImportError:
    HAS_MATPLOTLIB = False
    print("⚠ 需要安装matplotlib: pip install matplotlib")
    print("⚠ 需要安装numpy: pip install numpy")

class DataAnalyzer:
    """数据分析器 - 增强版"""
    # ... 后续代码保持不变 ...
    
    def __init__(self, query_engine=None):
        self.query_engine = query_engine
        if query_engine:
            self.data = query_engine.data
        else:
            self.data = []
    
    def _extract_knowledge_stats(self) -> Dict[str, Dict[str, Any]]:
        """提取知识点统计信息 - 修复版"""
        knowledge_stats = {}
    
        for record in self.data:
            tags = record.get('knowledge_tags', [])
            mastery = record.get('mastery_level', 5)
        
            if isinstance(tags, list):
                for tag in tags:
                    if tag not in knowledge_stats:
                        knowledge_stats[tag] = {
                            'total_mastery': 0, 
                            'count': 0,
                            'difficulties': [],
                            'error_types': [],
                            'subjects': []  # 改为列表而不是set
                        }
                    knowledge_stats[tag]['total_mastery'] += mastery
                    knowledge_stats[tag]['count'] += 1
                    knowledge_stats[tag]['difficulties'].append(record.get('difficulty_level', 3))
                    knowledge_stats[tag]['error_types'].append(record.get('error_type', '未知'))
                    if 'subject' in record:
                        # 添加到列表，如果不在列表中
                        if record['subject'] not in knowledge_stats[tag]['subjects']:
                            knowledge_stats[tag]['subjects'].append(record['subject'])
    
        # 计算平均值和其他统计
        for tag, stats in knowledge_stats.items():
            stats['avg_mastery'] = stats['total_mastery'] / stats['count'] if stats['count'] > 0 else 0
            stats['avg_difficulty'] = statistics.mean(stats['difficulties']) if stats['difficulties'] else 0
            stats['error_dist'] = Counter(stats['error_types'])
    
        return knowledge_stats
    
    def get_basic_statistics(self) -> Dict[str, Any]:
        """获取基础统计数据"""
        if not self.data:
            return {"total_count": 0, "message": "暂无数据"}
        
        total_count = len(self.data)
        
        # 科目分布
        subjects = [r.get('subject', '未知') for r in self.data]
        subject_dist = Counter(subjects)
        
        # 难度统计
        difficulties = [r.get('difficulty_level', 0) for r in self.data]
        valid_difficulties = [d for d in difficulties if d > 0]
        avg_difficulty = statistics.mean(valid_difficulties) if valid_difficulties else 0
        
        # 掌握程度统计
        masteries = [r.get('mastery_level', 0) for r in self.data]
        valid_masteries = [m for m in masteries if m > 0]
        avg_mastery = statistics.mean(valid_masteries) if valid_masteries else 0
        
        # 错误类型统计
        error_types = [r.get('error_type', '未知') for r in self.data]
        error_dist = Counter(error_types)
        
        # 知识点统计
        all_tags = []
        for r in self.data:
            tags = r.get('knowledge_tags', [])
            if isinstance(tags, list):
                all_tags.extend(tags)
        tag_dist = Counter(all_tags)
        
        # 日期统计
        date_records = {}
        for record in self.data:
            date_str = record.get('last_review_date', '')
            if date_str:
                date_records[date_str] = date_records.get(date_str, 0) + 1
        
        return {
            'total_count': total_count,
            'subject_distribution': dict(subject_dist),
            'avg_difficulty': round(avg_difficulty, 1),
            'avg_mastery': round(avg_mastery, 1),
            'error_type_distribution': dict(error_dist),
            'knowledge_distribution': dict(tag_dist.most_common(10)),
            'understood_count': sum(1 for r in self.data if r.get('is_understood', False)),
            'date_distribution': dict(sorted(date_records.items())),
            'total_knowledge_points': len(tag_dist)
        }
    
    def identify_weak_points(self, threshold: float = 5.0) -> Dict[str, Any]:
        """识别薄弱点 - 修复版"""
        if not self.data:
            return {"weak_knowledge_points": [], "message": "暂无数据"}
        
        knowledge_stats = self._extract_knowledge_stats()
        
        weak_points = []
        for tag, stats in knowledge_stats.items():
            avg_mastery = stats['avg_mastery']
            
            # 确保所有知识点都被考虑，即使掌握度较高
            # 但只标记低于阈值为薄弱点
            if avg_mastery < threshold:
                weak_points.append((tag, stats))
        
        # 按掌握度排序（从低到高）
        weak_points.sort(key=lambda x: x[1]['avg_mastery'])
        
        # 如果没有薄弱点，至少返回掌握度最低的几个知识点
        if not weak_points and knowledge_stats:
            # 返回所有知识点，按掌握度排序
            all_points = [(tag, stats) for tag, stats in knowledge_stats.items()]
            all_points.sort(key=lambda x: x[1]['avg_mastery'])
            weak_points = all_points[:5]  # 返回掌握度最低的5个知识点
        
        return {
            'threshold': threshold,
            'weak_knowledge_count': len(weak_points),
            'weak_knowledge_points': weak_points,
            'total_knowledge_points': len(knowledge_stats),
            'all_knowledge_stats': knowledge_stats  # 添加所有知识点统计
        }
    
    def create_knowledge_heatmap(self, output_path: str = "knowledge_heatmap.png") -> bool:
        """创建知识点掌握度热力图 - 修复版"""
        if not HAS_MATPLOTLIB:
            print("⚠ 需要安装matplotlib: pip install matplotlib")
            return False
        
        weak_result = self.identify_weak_points()
        weak_points = weak_result.get('weak_knowledge_points', [])
        
        if not weak_points:
            print("⚠ 没有发现薄弱知识点，将显示所有知识点")
            # 获取所有知识点
            knowledge_stats = self._extract_knowledge_stats()
            all_points = [(tag, stats) for tag, stats in knowledge_stats.items()]
            all_points.sort(key=lambda x: x[1]['avg_mastery'])
            weak_points = all_points[:10]  # 显示前10个知识点
        
        # 准备数据
        knowledge_names = [point[0] for point in weak_points]
        mastery_scores = [point[1]['avg_mastery'] for point in weak_points]
        question_counts = [point[1]['count'] for point in weak_points]
        
        # 创建图表
        fig, ax = plt.subplots(figsize=(14, 8))
        
        # 创建颜色映射（红色到绿色）
        colors = []
        for score in mastery_scores:
            if score < 3:
                colors.append('#FF6B6B')  # 红色
            elif score < 7:
                colors.append('#FFD93D')  # 黄色
            else:
                colors.append('#6BCF7F')  # 绿色
        
        bars = ax.barh(knowledge_names, mastery_scores, color=colors, height=0.6)
        
        # 设置标题和标签
        ax.set_xlabel('掌握程度 (0-10分)', fontsize=12, fontweight='bold')
        ax.set_title('知识点掌握度热力图', fontsize=16, fontweight='bold', pad=20)
        ax.set_xlim(0, 10)
        
        # 添加网格线
        ax.grid(True, axis='x', alpha=0.3, linestyle='--')
        
        # 添加数据标签
        for i, (bar, score, count) in enumerate(zip(bars, mastery_scores, question_counts)):
            width = bar.get_width()
            ax.text(width + 0.1, bar.get_y() + bar.get_height()/2,
                   f'{score:.1f}分 ({count}题)', 
                   va='center', fontsize=10, fontweight='bold')
            
            # 在条形图内部添加分数
            if width > 1.5:  # 有足够空间显示内部文本
                ax.text(width/2, bar.get_y() + bar.get_height()/2,
                       f'{score:.1f}', 
                       va='center', ha='center', fontsize=9, 
                       color='white', fontweight='bold')
        
        # 添加图例
        from matplotlib.patches import Patch
        legend_elements = [
            Patch(facecolor='#FF6B6B', label='薄弱 (0-3分)'),
            Patch(facecolor='#FFD93D', label='一般 (4-6分)'),
            Patch(facecolor='#6BCF7F', label='掌握 (7-10分)')
        ]
        ax.legend(handles=legend_elements, loc='upper right', fontsize=10)
        
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"✅ 热力图已生成: {output_path}")
        return True
    
    def create_error_distribution_chart(self, output_path: str = "error_distribution.png") -> bool:
        """创建错误类型分布图"""
        if not HAS_MATPLOTLIB:
            print("⚠ 需要安装matplotlib")
            return False
        
        stats = self.get_basic_statistics()
        error_dist = stats.get('error_type_distribution', {})
        
        if not error_dist:
            print("⚠ 没有错误类型数据")
            return False
        
        # 准备数据
        error_types = list(error_dist.keys())
        counts = list(error_dist.values())
        
        # 排序
        sorted_indices = np.argsort(counts)[::-1]
        error_types = [error_types[i] for i in sorted_indices]
        counts = [counts[i] for i in sorted_indices]
        
        # 创建图表
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 7))
        
        # 1. 条形图
        colors = plt.cm.Set3(np.linspace(0, 1, len(error_types)))
        bars = ax1.bar(error_types, counts, color=colors)
        ax1.set_title('错误类型分布（条形图）', fontsize=14, fontweight='bold')
        ax1.set_xlabel('错误类型', fontsize=12)
        ax1.set_ylabel('出现次数', fontsize=12)
        ax1.tick_params(axis='x', rotation=45)
        
        # 添加数据标签
        for bar, count in zip(bars, counts):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2, height + 0.1,
                    str(count), ha='center', va='bottom', fontsize=10)
        
        # 2. 饼图
        total = sum(counts)
        if total > 0:
            percentages = [count/total*100 for count in counts]
            wedges, texts, autotexts = ax2.pie(counts, labels=error_types, autopct='%1.1f%%',
                                             startangle=90, colors=colors)
            ax2.set_title('错误类型分布（饼图）', fontsize=14, fontweight='bold')
            
            # 美化饼图文本
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontsize(10)
                autotext.set_fontweight('bold')
        
        plt.suptitle('错误类型分布分析', fontsize=16, fontweight='bold')
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"✅ 错误类型分布图已生成: {output_path}")
        return True
    
    def create_learning_progress_chart(self, output_path: str = "learning_progress.png") -> bool:
        """创建学习进度趋势图"""
        if not HAS_MATPLOTLIB:
            print("⚠ 需要安装matplotlib")
            return False
        
        if len(self.data) < 3:
            print("⚠ 需要至少3条记录才能生成趋势图")
            return False
        
        # 按日期分组
        date_stats = defaultdict(lambda: {'mastery_sum': 0, 'count': 0})
        
        for record in self.data:
            date_str = record.get('last_review_date', '')
            mastery = record.get('mastery_level', 5)
            
            if date_str:
                date_stats[date_str]['mastery_sum'] += mastery
                date_stats[date_str]['count'] += 1
        
        if len(date_stats) < 2:
            print("⚠ 需要至少2个不同日期的记录")
            # 使用默认日期
            today = datetime.now().strftime("%Y-%m-%d")
            date_stats = {today: {'mastery_sum': 6, 'count': 1}}
        
        # 按日期排序
        sorted_dates = sorted(date_stats.items())
        dates = [d[0] for d in sorted_dates]
        avg_masteries = [d[1]['mastery_sum'] / d[1]['count'] for d in sorted_dates]
        total_counts = [d[1]['count'] for d in sorted_dates]
        
        # 创建图表
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))
        
        # 1. 掌握度趋势图
        line1, = ax1.plot(dates, avg_masteries, 'o-', linewidth=3, markersize=8, 
                         color='#4ECDC4', markerfacecolor='white', markeredgewidth=2)
        
        # 填充区域
        ax1.fill_between(dates, avg_masteries, alpha=0.2, color='#4ECDC4')
        
        ax1.set_xlabel('日期', fontsize=12, fontweight='bold')
        ax1.set_ylabel('平均掌握程度', fontsize=12, fontweight='bold')
        ax1.set_title('学习进度趋势图', fontsize=14, fontweight='bold')
        ax1.set_ylim(0, 10)
        ax1.grid(True, alpha=0.3)
        ax1.tick_params(axis='x', rotation=45)
        
        # 2. 错题数量趋势图
        ax2.bar(dates, total_counts, color='#FF6B6B', alpha=0.7)
        ax2.set_xlabel('日期', fontsize=12, fontweight='bold')
        ax2.set_ylabel('错题数量', fontsize=12, fontweight='bold')
        ax2.set_title('每日错题数量', fontsize=14, fontweight='bold')
        ax2.grid(True, axis='y', alpha=0.3)
        ax2.tick_params(axis='x', rotation=45)
        
        plt.suptitle('学习进度综合分析', fontsize=16, fontweight='bold')
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"✅ 学习进度图已生成: {output_path}")
        return True
    
    def create_difficulty_radar(self, output_path: str = "difficulty_radar.png") -> bool:
        """创建难度分布雷达图"""
        if not HAS_MATPLOTLIB:
            print("⚠ 需要安装matplotlib")
            return False
        
        # 统计难度分布
        difficulties = [r.get('difficulty_level', 3) for r in self.data]
        diff_counts = Counter(difficulties)
        
        # 确保有1-5级难度
        for level in range(1, 6):
            if level not in diff_counts:
                diff_counts[level] = 0
        
        # 准备雷达图数据
        difficulty_levels = ['难度1', '难度2', '难度3', '难度4', '难度5']
        values = [diff_counts[level] for level in range(1, 6)]
        
        # 计算角度
        angles = np.linspace(0, 2 * np.pi, len(difficulty_levels), endpoint=False).tolist()
        values += values[:1]  # 闭合图形
        angles += angles[:1]
        
        # 创建雷达图
        fig, ax = plt.subplots(figsize=(10, 10), subplot_kw=dict(projection='polar'))
        
        # 绘制填充区域
        ax.fill(angles, values, color='#4ECDC4', alpha=0.25)
        ax.plot(angles, values, 'o-', linewidth=2, color='#4ECDC4')
        
        # 设置标签
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(difficulty_levels, fontsize=12, fontweight='bold')
        
        # 设置y轴标签
        y_ticks = np.arange(0, max(values) + 2, 2)
        ax.set_yticks(y_ticks)
        ax.set_yticklabels([str(int(tick)) for tick in y_ticks], fontsize=10)
        
        ax.set_title('错题难度分布雷达图', fontsize=16, fontweight='bold', pad=20)
        
        # 添加数据标签
        for i, (angle, value) in enumerate(zip(angles[:-1], values[:-1])):
            ax.text(angle, value + 0.5, str(value), ha='center', va='center', 
                   fontsize=11, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"✅ 难度雷达图已生成: {output_path}")
        return True
    
    def create_subject_comparison_chart(self, output_path: str = "subject_comparison.png") -> bool:
        """创建科目对比图"""
        if not HAS_MATPLOTLIB:
            print("⚠ 需要安装matplotlib")
            return False
        
        stats = self.get_basic_statistics()
        subject_dist = stats.get('subject_distribution', {})
        
        if not subject_dist:
            print("⚠ 没有科目数据")
            return False
        
        # 计算每个科目的平均掌握度
        subject_mastery = defaultdict(lambda: {'sum': 0, 'count': 0})
        
        for record in self.data:
            subject = record.get('subject', '未知')
            mastery = record.get('mastery_level', 0)
            subject_mastery[subject]['sum'] += mastery
            subject_mastery[subject]['count'] += 1
        
        subjects = list(subject_dist.keys())
        counts = [subject_dist[subject] for subject in subjects]
        avg_masteries = [subject_mastery[subject]['sum'] / subject_mastery[subject]['count'] 
                        if subject_mastery[subject]['count'] > 0 else 0 
                        for subject in subjects]
        
        # 创建双柱状图
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        # 1. 题目数量对比
        bars1 = ax1.bar(subjects, counts, color='#6BCF7F')
        ax1.set_title('各科目错题数量', fontsize=14, fontweight='bold')
        ax1.set_xlabel('科目', fontsize=12)
        ax1.set_ylabel('题目数量', fontsize=12)
        ax1.tick_params(axis='x', rotation=45)
        
        # 添加数量标签
        for bar, count in zip(bars1, counts):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2, height + 0.1,
                    str(count), ha='center', va='bottom', fontsize=10)
        
        # 2. 平均掌握度对比
        bars2 = ax2.bar(subjects, avg_masteries, color='#4ECDC4')
        ax2.set_title('各科目平均掌握度', fontsize=14, fontweight='bold')
        ax2.set_xlabel('科目', fontsize=12)
        ax2.set_ylabel('平均掌握度', fontsize=12)
        ax2.set_ylim(0, 10)
        ax2.tick_params(axis='x', rotation=45)
        
        # 添加掌握度标签
        for bar, mastery in zip(bars2, avg_masteries):
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2, height + 0.1,
                    f'{mastery:.1f}', ha='center', va='bottom', fontsize=10)
        
        plt.suptitle('科目对比分析', fontsize=16, fontweight='bold')
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        print(f"✅ 科目对比图已生成: {output_path}")
        return True

def analyze_data():
    """数据分析主函数（供main.py调用）"""
    print("\n[📊 数据分析功能]")
    
    try:
        from query_engine import QueryEngine
        engine = QueryEngine()
        analyzer = DataAnalyzer(engine)
        
        print("请选择分析类型:")
        print("1. 📈 基础统计分析")
        print("2. 🔍 薄弱点识别")
        print("3. 📊 生成知识点热力图")
        print("4. 📈 生成学习进度图")
        print("5. 📊 生成错误类型分布图")
        print("6. 📊 生成难度雷达图")
        print("7. 📊 生成科目对比图")
        
        choice = input("请选择 (1-7): ").strip()
        
        if choice == "1":
            stats = analyzer.get_basic_statistics()
            print("\n" + "═" * 60)
            print("📊 基础统计分析")
            print("═" * 60)
            
            print(f"📚 总错题数: {stats['total_count']}")
            print(f"📈 平均难度: {stats['avg_difficulty']:.1f}/5")
            print(f"🎯 平均掌握度: {stats['avg_mastery']:.1f}/10")
            print(f"✅ 已理解题目: {stats['understood_count']}/{stats['total_count']}")
            print(f"🧠 总知识点数: {stats.get('total_knowledge_points', 0)}")
            
            if stats['subject_distribution']:
                print(f"\n📚 科目分布:")
                for subject, count in stats['subject_distribution'].items():
                    print(f"  {subject}: {count}题")
            
            if stats['error_type_distribution']:
                print(f"\n🔍 错误类型分布:")
                for error_type, count in list(stats['error_type_distribution'].items())[:5]:
                    print(f"  {error_type}: {count}次")
            
            if stats['date_distribution']:
                print(f"\n📅 日期分布:")
                for date, count in list(stats['date_distribution'].items())[:5]:
                    print(f"  {date}: {count}题")
            
            print("═" * 60)
            
        elif choice == "2":
            threshold_input = input("请输入掌握程度阈值 (0-10，默认5): ").strip()
            threshold = float(threshold_input) if threshold_input else 5.0
            
            weak_result = analyzer.identify_weak_points(threshold)
            weak_points = weak_result.get('weak_knowledge_points', [])
            
            print("\n" + "═" * 60)
            print(f"🔍 薄弱点识别 (阈值: {threshold}/10)")
            print("═" * 60)
            
            if weak_points:
                print(f"发现 {len(weak_points)} 个知识点:")
                for i, (knowledge, stats) in enumerate(weak_points[:10], 1):
                    print(f"\n{i}. {knowledge}")
                    print(f"   掌握程度: {stats['avg_mastery']:.1f}/10")
                    print(f"   相关题目: {stats['count']}道")
                    print(f"   平均难度: {stats.get('avg_difficulty', 0):.1f}/5")
                    
                    if 'error_dist' in stats:
                        top_error = max(stats['error_dist'].items(), key=lambda x: x[1], default=(None, 0))
                        if top_error[0]:
                            print(f"   主要错误: {top_error[0]} ({top_error[1]}次)")
            else:
                print("⚠ 未找到知识点数据")
            
            print("═" * 60)
            
        elif choice == "3":
            print("\n🔄 正在生成知识点热力图...")
            analyzer.create_knowledge_heatmap()
            
        elif choice == "4":
            print("\n🔄 正在生成学习进度图...")
            analyzer.create_learning_progress_chart()
            
        elif choice == "5":
            print("\n🔄 正在生成错误类型分布图...")
            analyzer.create_error_distribution_chart()
            
        elif choice == "6":
            print("\n🔄 正在生成难度雷达图...")
            analyzer.create_difficulty_radar()
            
        elif choice == "7":
            print("\n🔄 正在生成科目对比图...")
            analyzer.create_subject_comparison_chart()
            
        else:
            print("⚠ 无效选择")
            
    except ImportError as e:
        print(f"❌ 模块导入失败: {e}")
    except Exception as e:
        print(f"❌ 分析失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    analyze_data()