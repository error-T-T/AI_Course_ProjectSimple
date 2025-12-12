#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数学错题分析系统 - Web界面版
修复Windows控制台编码问题
"""

import sys
import os
import json
import hashlib
import pickle
from datetime import datetime, timedelta
from functools import lru_cache
from pathlib import Path

# ============ Windows控制台编码修复 ============
if sys.platform.startswith('win'):
    # Windows系统控制台编码修复
    try:
        # 尝试设置控制台编码为UTF-8
        import codecs
        sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'replace')
        sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'replace')
    except:
        pass

# ============ 继续原有代码 ============

from flask import Flask, render_template, request, jsonify, send_file
import json
import os
from pathlib import Path
import sys

# 添加当前目录到Python路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

# 导入现有模块
try:
    from analyzer import DataAnalyzer
    from query_engine import QueryEngine
    from llm_processor import LLMProcessor
    HAS_BACKEND = True
except ImportError as e:
    print(f"⚠ 后端模块导入失败: {e}")
    HAS_BACKEND = False

app = Flask(__name__, 
           static_folder='static',
           template_folder='templates')

class DataCache:
    """简单的数据缓存类"""
    def __init__(self, cache_dir='.cache'):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        self.cache_duration = 300  # 5分钟缓存
    
    def get_key(self, func_name, *args):
        """生成缓存键"""
        key_str = f"{func_name}_{args}"
        return hashlib.md5(key_str.encode()).hexdigest()
    
    def get(self, func_name, *args):
        """获取缓存"""
        key = self.get_key(func_name, *args)
        cache_file = self.cache_dir / f"{key}.pkl"
        
        if cache_file.exists():
            try:
                with open(cache_file, 'rb') as f:
                    cached_data = pickle.load(f)
                    cache_time = cached_data['time']
                    data = cached_data['data']
                    
                    # 检查是否过期
                    if (datetime.now() - cache_time).seconds < self.cache_duration:
                        print(f"📦 使用缓存数据: {func_name}")
                        return data
            except:
                pass
        
        return None
    
    def set(self, func_name, data, *args):
        """设置缓存"""
        key = self.get_key(func_name, *args)
        cache_file = self.cache_dir / f"{key}.pkl"
        
        cache_data = {
            'time': datetime.now(),
            'data': data
        }
        
        try:
            with open(cache_file, 'wb') as f:
                pickle.dump(cache_data, f)
        except:
            pass

# 创建缓存实例
data_cache = DataCache()

# 初始化引擎
if HAS_BACKEND:
    engine = QueryEngine()
    analyzer = DataAnalyzer(engine)
    llm_processor = LLMProcessor("auto")

# 替换原有的index()函数
@app.route('/')
def index():
    """主页面 - 完整版"""
    stats = {}
    recent_questions = []
    
    if HAS_BACKEND:
        try:
            stats = analyzer.get_basic_statistics()
            all_data = engine.data
            recent_questions = all_data[-10:]  # 最近10题
            recent_questions.reverse()
        except Exception as e:
            print(f"获取数据失败: {e}")
            stats = {'total_count': 0, 'message': '数据加载中...'}
    
    return render_template('index.html', 
                         stats=stats,
                         recent_questions=recent_questions,
                         total=len(recent_questions))

@app.route('/questions')
def list_questions():
    """题目列表"""
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    if HAS_BACKEND:
        try:
            all_questions = engine.get_all_records()
            total = len(all_questions)
            start = (page - 1) * per_page
            end = start + per_page
            questions = all_questions[start:end]
        except Exception as e:
            print(f"获取题目列表失败: {e}")
            questions = []
            total = 0
    else:
        questions = []
        total = 0
    
    return render_template('questions.html',
                         questions=questions,
                         page=page,
                         per_page=per_page,
                         total=total)

@app.route('/question/<int:question_id>')
def question_detail(question_id):
    """题目详情"""
    if not HAS_BACKEND:
        return render_template('error.html', message="后端服务不可用")
    
    question = None
    ai_analysis = None
    
    question = engine.query_by_id(question_id)
    
    if not question:
        return render_template('error.html', 
                             message=f"未找到题目ID: {question_id}")
    
    # 生成AI分析（可选）
    if request.args.get('analyze') == 'true' and question:
        try:
            ai_analysis = llm_processor.analyze_wrong_question(question)
        except Exception as e:
            ai_analysis = f"AI分析服务暂时不可用: {str(e)}"
    
    return render_template('question.html',
                         question=question,
                         ai_analysis=ai_analysis)

@app.route('/analysis')
def analysis_dashboard():
    """分析面板"""
    if not HAS_BACKEND:
        return render_template('error.html', message="后端服务不可用")
    
    try:
        # 获取各种统计数据
        basic_stats = analyzer.get_basic_statistics()
        weak_points = analyzer.identify_weak_points()
        
        # 生成图表数据
        chart_data = {
            'subjects': list(basic_stats.get('subject_distribution', {}).keys()),
            'subject_counts': list(basic_stats.get('subject_distribution', {}).values()),
            'error_types': list(basic_stats.get('error_type_distribution', {}).keys())[:10],
            'error_counts': list(basic_stats.get('error_type_distribution', {}).values())[:10]
        }
        
        return render_template('analysis.html',
                             stats=basic_stats,
                             weak_points=weak_points,
                             chart_data=chart_data)
    except Exception as e:
        return render_template('error.html', 
                             message="数据分析失败",
                             error_detail=str(e))

# ============ API路由 ============

@app.route('/api/questions', methods=['GET'])
def api_get_questions():
    """API: 获取题目列表"""
    if not HAS_BACKEND:
        return jsonify({'error': 'Backend not available'}), 500
    
    # 获取筛选参数
    subject = request.args.get('subject', '')
    difficulty = request.args.get('difficulty', '')
    mastery = request.args.get('mastery', '')
    search = request.args.get('search', '')
    
    # 获取所有题目
    all_questions = engine.get_all_records()
    
    # 应用筛选
    filtered_questions = []
    for q in all_questions:
        # 科目筛选
        if subject and q.get('subject', '').lower() != subject.lower():
            continue
        
        # 难度筛选
        if difficulty:
            diff_level = str(q.get('difficulty_level', 3))
            if diff_level != difficulty:
                continue
        
        # 掌握度筛选
        if mastery:
            mastery_level = q.get('mastery_level', 0)
            if mastery == '0-3' and not (0 <= mastery_level <= 3):
                continue
            elif mastery == '4-6' and not (4 <= mastery_level <= 6):
                continue
            elif mastery == '7-10' and not (7 <= mastery_level <= 10):
                continue
        
        # 关键词搜索
        if search:
            search_lower = search.lower()
            found = False
            # 搜索题目文本
            if search_lower in q.get('question_text', '').lower():
                found = True
            # 搜索错误类型
            elif search_lower in q.get('error_type', '').lower():
                found = True
            # 搜索知识点
            elif any(search_lower in tag.lower() for tag in q.get('knowledge_tags', [])):
                found = True
            
            if not found:
                continue
        
        filtered_questions.append(q)
    
    # 简化为API格式
    simplified = []
    for q in filtered_questions:
        simplified.append({
            'id': q.get('question_id'),
            'subject': q.get('subject', '未知'),
            'question': q.get('question_text', '')[:100] + ('...' if len(q.get('question_text', '')) > 100 else ''),
            'error_type': q.get('error_type', '未知'),
            'mastery': q.get('mastery_level', 0),
            'difficulty': q.get('difficulty_level', 3)
        })
    
    return jsonify({
        'questions': simplified,
        'total': len(simplified)
    })

@app.route('/api/analyze/<int:question_id>', methods=['POST'])
def api_analyze_question(question_id):
    """API: AI分析题目"""
    if not HAS_BACKEND:
        return jsonify({'error': 'Backend not available'}), 500
    
    question = engine.query_by_id(question_id)
    if not question:
        return jsonify({'error': 'Question not found'}), 404
    
    try:
        analysis = llm_processor.analyze_wrong_question(question)
        return jsonify({'analysis': analysis})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    
# 在web_app.py中添加新的API路由
@app.route('/api/ai-advice', methods=['POST'])
def api_ai_advice():
    """API: 生成AI学习建议"""
    if not HAS_BACKEND:
        return jsonify({'error': 'Backend not available'}), 500
    
    try:
        data = request.json
        stats = data.get('stats', {})
        
        # 构建分析数据
        analysis_data = {
            "total_questions": stats.get('total_count', 0),
            "avg_mastery": stats.get('avg_mastery', 0),
            "avg_difficulty": stats.get('avg_difficulty', 0),
            "subject_distribution": stats.get('subject_distribution', {}),
            "error_type_distribution": stats.get('error_type_distribution', {}),
            "weak_knowledge_points": stats.get('weak_knowledge_points', []),
            "analysis_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        # 使用LLM生成建议
        advice = llm_processor.generate_personalized_advice(analysis_data)
        
        return jsonify({
            'advice': advice,
            'generated_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'status': 'success'
        })
        
    except Exception as e:
        return jsonify({
            'error': str(e),
            'status': 'error'
        }), 500

@app.route('/api/stats')
def api_get_stats():
    """API: 获取统计数据"""
    if not HAS_BACKEND:
        return jsonify({'error': 'Backend not available'}), 500
    
    try:
        stats = analyzer.get_basic_statistics()
        weak_points = analyzer.identify_weak_points()
        
        # 添加薄弱知识点
        weak_points_list = []
        if 'weak_knowledge_points' in weak_points:
            for point in weak_points['weak_knowledge_points'][:5]:
                weak_points_list.append(point)
        
        stats['weak_knowledge_points'] = weak_points_list
        return jsonify(stats)
    except Exception as e:
        # 打印详细错误信息到控制台
        import traceback
        print("=" * 80)
        print("❌ /api/stats 错误详情:")
        traceback.print_exc()
        print("=" * 80)
        
        # 返回简化数据
        return jsonify({
            'total_count': 0,
            'avg_mastery': 0,
            'avg_difficulty': 0,
            'subject_distribution': {},
            'error_type_distribution': {},
            'error': str(e),
            'status': 'error'
        })

@app.route('/api/export', methods=['POST'])
def api_export_data():
    """API: 导出数据"""
    if not HAS_BACKEND:
        return jsonify({'error': 'Backend not available'}), 500
    
    format_type = request.json.get('format', 'csv')
    
    if format_type == 'csv':
        # 导出CSV
        import csv
        from datetime import datetime
        
        # 创建exports目录
        exports_dir = current_dir / 'exports'
        exports_dir.mkdir(exist_ok=True)
        
        filename = f"export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        filepath = exports_dir / filename
        
        questions = engine.get_all_records()
        
        if questions:
            # 提取所有字段
            fieldnames = list(questions[0].keys())
            
            with open(filepath, 'w', encoding='utf-8', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                for q in questions:
                    # 处理列表/字典字段
                    row = {}
                    for key in fieldnames:
                        value = q.get(key)
                        if isinstance(value, (list, dict)):
                            row[key] = json.dumps(value, ensure_ascii=False)
                        else:
                            row[key] = value
                    writer.writerow(row)
        
        return jsonify({
            'success': True,
            'filename': filename,
            'count': len(questions),
            'path': str(filepath)
        })
    
    return jsonify({'error': 'Unsupported format'}), 400

def ensure_directories():
    """确保必要的目录存在"""
    dirs = ['static/css', 'static/js', 'templates', 'exports']
    for dir_name in dirs:
        (current_dir / dir_name).mkdir(parents=True, exist_ok=True)

# ============ 错误处理 ============

@app.errorhandler(404)
def page_not_found(e):
    return render_template('error.html', 
                         message="页面未找到",
                         error_detail=str(e)), 404

@app.errorhandler(500)
def internal_server_error(e):
    return render_template('error.html', 
                         message="服务器内部错误",
                         error_detail=str(e)), 500

if __name__ == '__main__':
    # 确保目录存在
    ensure_directories()
    
    import sys
    
    # 判断是否启用调试模式
    DEBUG_MODE = False
    if len(sys.argv) > 1 and sys.argv[1] == '--debug':
        DEBUG_MODE = True
    
    if DEBUG_MODE:
        print("🚀 数学错题分析系统 - Web版（调试模式）")
        app.run(
            debug=True,
            host='0.0.0.0',
            port=5000
        )
    else:
        print("🚀 数学错题分析系统 - Web版（优化模式）")
        app.run(
            debug=False,
            threaded=True,
            host='0.0.0.0',
            port=5000,
            use_reloader=False
        )