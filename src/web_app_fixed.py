#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数学错题分析系统 - 完整修复版
修复模板错误和AI回复截断问题
"""

import sys
import os
from pathlib import Path

# ============ Windows控制台编码修复 ============
if sys.platform.startswith('win'):
    try:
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

# 添加min过滤器到Jinja2环境
@app.template_filter('min')
def min_filter(value, other):
    """自定义min过滤器"""
    try:
        return min(value, other)
    except:
        return value

@app.template_filter('max')
def max_filter(value, other):
    """自定义max过滤器"""
    try:
        return max(value, other)
    except:
        return value

# 初始化引擎
if HAS_BACKEND:
    engine = QueryEngine()
    analyzer = DataAnalyzer(engine)
    llm_processor = LLMProcessor("auto")

@app.route('/')
def index():
    """主页面"""
    stats = {}
    recent_questions = []
    
    if HAS_BACKEND:
        try:
            stats = analyzer.get_basic_statistics()
            all_data = engine.get_all_records()
            recent_questions = all_data[-10:]  # 最近10题
            recent_questions.reverse()
        except Exception as e:
            print(f"获取数据失败: {e}")
            return render_template('error.html', 
                                 message="数据加载失败",
                                 error_detail=str(e))
    
    return render_template('index.html', 
                         stats=stats,
                         recent_questions=recent_questions,
                         total=len(recent_questions))

@app.route('/questions')
def list_questions():
    """题目列表 - 修复版"""
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    if HAS_BACKEND:
        all_questions = engine.get_all_records()
        total = len(all_questions)
        start = (page - 1) * per_page
        end = start + per_page
        questions = all_questions[start:end]
    else:
        questions = []
        total = 0
        return render_template('error.html', message="后端服务不可用")
    
    return render_template('questions_fixed.html',
                         questions=questions,
                         page=page,
                         per_page=per_page,
                         total=total)

# 创建修复版的 questions_fixed.html
def create_fixed_templates():
    """创建修复版的模板文件"""
    templates_dir = Path(__file__).parent / 'templates'
    
    # 创建修复版的 questions_fixed.html
    questions_fixed = templates_dir / 'questions_fixed.html'
    if not questions_fixed.exists():
        questions_fixed.write_text("""{% extends "base.html" %}

{% block title %}题目列表 - 数学错题分析系统{% endblock %}

{% block breadcrumb %}
<li class="breadcrumb-item active" aria-current="page">题目列表</li>
{% endblock %}

{% block page_title %}
<i class="fas fa-list-alt text-primary"></i> 错题列表
{% endblock %}

{% block page_subtitle %}
<p class="text-muted">查看所有错题记录</p>
{% endblock %}

{% block content %}
<div class="card">
    <div class="card-body">
        <!-- 搜索和筛选 -->
        <div class="row mb-4">
            <div class="col-md-6">
                <div class="input-group">
                    <input type="text" id="searchInput" class="form-control" placeholder="搜索题目或知识点...">
                    <button class="btn btn-primary" onclick="searchQuestions()">
                        <i class="fas fa-search"></i> 搜索
                    </button>
                </div>
            </div>
            <div class="col-md-6">
                <select id="subjectFilter" class="form-select" onchange="filterQuestions()">
                    <option value="">所有科目</option>
                    <option value="高等数学">高等数学</option>
                    <option value="线性代数">线性代数</option>
                    <option value="概率论">概率论</option>
                </select>
            </div>
        </div>

        <!-- 题目表格 -->
        <div class="table-responsive">
            <table class="table table-hover">
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>科目</th>
                        <th>题目</th>
                        <th>错误类型</th>
                        <th>难度</th>
                        <th>掌握度</th>
                        <th>操作</th>
                    </tr>
                </thead>
                <tbody id="questionsTable">
                    {% for question in questions %}
                    <tr>
                        <td>{{ question.question_id }}</td>
                        <td>
                            <span class="badge bg-primary">{{ question.subject }}</span>
                        </td>
                        <td>
                            <div style="max-width: 300px; overflow: hidden; text-overflow: ellipsis;">
                                {{ question.question_text[:80] }}
                                {% if question.question_text|length > 80 %}...{% endif %}
                            </div>
                        </td>
                        <td>
                            <span class="badge bg-warning">{{ question.error_type }}</span>
                        </td>
                        <td>
                            {% set difficulty = question.difficulty_level or 3 %}
                            <div class="progress" style="height: 10px; width: 60px;">
                                <div class="progress-bar 
                                    {% if difficulty >= 4 %}bg-danger
                                    {% elif difficulty >= 3 %}bg-warning
                                    {% else %}bg-info{% endif %}" 
                                    style="width: {{ difficulty * 20 }}%">
                                </div>
                            </div>
                            <small class="text-muted">{{ difficulty }}/5</small>
                        </td>
                        <td>
                            {% set mastery = question.mastery_level or 0 %}
                            <div class="progress" style="height: 10px; width: 60px;">
                                <div class="progress-bar 
                                    {% if mastery >= 7 %}bg-success
                                    {% elif mastery >= 4 %}bg-warning
                                    {% else %}bg-danger{% endif %}" 
                                    style="width: {{ mastery * 10 }}%">
                                </div>
                            </div>
                            <small class="text-muted">{{ mastery }}/10</small>
                        </td>
                        <td>
                            <a href="/question/{{ question.question_id }}" class="btn btn-sm btn-outline-primary">
                                <i class="fas fa-eye"></i> 查看
                            </a>
                        </td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>

        <!-- 分页 - 修复版 -->
        {% if total > per_page %}
        <nav aria-label="分页导航">
            <ul class="pagination justify-content-center">
                {% if page > 1 %}
                <li class="page-item">
                    <a class="page-link" href="/questions?page={{ page-1 }}">上一页</a>
                </li>
                {% endif %}
                
                {% set total_pages = (total + per_page - 1) // per_page %}
                {% for p in range(1, total_pages+1) %}
                    {% if p == page %}
                    <li class="page-item active">
                        <span class="page-link">{{ p }}</span>
                    </li>
                    {% elif (p >= page-2 and p <= page+2) or p == 1 or p == total_pages %}
                    <li class="page-item">
                        <a class="page-link" href="/questions?page={{ p }}">{{ p }}</a>
                    </li>
                    {% elif (p == page-3 and page > 3) or (p == page+3 and page < total_pages-2) %}
                    <li class="page-item disabled">
                        <span class="page-link">...</span>
                    </li>
                    {% endif %}
                {% endfor %}
                
                {% if page < total_pages %}
                <li class="page-item">
                    <a class="page-link" href="/questions?page={{ page+1 }}">下一页</a>
                </li>
                {% endif %}
            </ul>
        </nav>
        {% endif %}

        <div class="text-center text-muted mt-3">
            {% set start = (page-1)*per_page + 1 %}
            {% set end = page*per_page %}
            {% if end > total %}
                {% set end = total %}
            {% endif %}
            显示 {{ start }}-{{ end }} / 共 {{ total }} 题
        </div>
    </div>
</div>
{% endblock %}

{% block scripts %}
<script>
function searchQuestions() {
    const searchText = document.getElementById('searchInput').value;
    const subject = document.getElementById('subjectFilter').value;
    
    // 构建查询URL
    let url = '/api/questions';
    const params = [];
    if (searchText) params.push(`search=${encodeURIComponent(searchText)}`);
    if (subject) params.push(`subject=${encodeURIComponent(subject)}`);
    
    if (params.length > 0) {
        url += '?' + params.join('&');
    }
    
    // 获取数据并更新表格
    fetch(url)
        .then(response => response.json())
        .then(data => {
            updateQuestionsTable(data.questions);
        })
        .catch(error => {
            console.error('搜索失败:', error);
            alert('搜索失败，请重试');
        });
}

function filterQuestions() {
    searchQuestions();
}

function updateQuestionsTable(questions) {
    const tbody = document.getElementById('questionsTable');
    tbody.innerHTML = '';
    
    if (questions.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="7" class="text-center py-4">
                    <i class="fas fa-search fa-2x text-muted mb-3"></i>
                    <p class="text-muted">未找到相关题目</p>
                </td>
            </tr>
        `;
        return;
    }
    
    questions.forEach(question => {
        const row = document.createElement('tr');
        
        // 难度颜色
        let difficultyColor = 'bg-info';
        let difficultyText = '简单';
        if (question.difficulty >= 4) {
            difficultyColor = 'bg-danger';
            difficultyText = '困难';
        } else if (question.difficulty >= 3) {
            difficultyColor = 'bg-warning';
            difficultyText = '中等';
        }
        
        // 掌握度颜色
        let masteryColor = 'bg-danger';
        let masteryText = '低';
        if (question.mastery >= 7) {
            masteryColor = 'bg-success';
            masteryText = '高';
        } else if (question.mastery >= 4) {
            masteryColor = 'bg-warning';
            masteryText = '中';
        }
        
        row.innerHTML = `
            <td>${question.id}</td>
            <td><span class="badge bg-primary">${question.subject}</span></td>
            <td>
                <div style="max-width: 300px; overflow: hidden; text-overflow: ellipsis;">
                    ${question.question}
                </div>
            </td>
            <td><span class="badge bg-warning">${question.error_type}</span></td>
            <td>
                <div class="progress" style="height: 10px; width: 60px;">
                    <div class="progress-bar ${difficultyColor}" style="width: ${question.difficulty * 20}%"></div>
                </div>
                <small class="text-muted">${question.difficulty}/5</small>
            </td>
            <td>
                <div class="progress" style="height: 10px; width: 60px;">
                    <div class="progress-bar ${masteryColor}" style="width: ${question.mastery * 10}%"></div>
                </div>
                <small class="text-muted">${question.mastery}/10</small>
            </td>
            <td>
                <a href="/question/${question.id}" class="btn btn-sm btn-outline-primary">
                    <i class="fas fa-eye"></i> 查看
                </a>
            </td>
        `;
        
        tbody.appendChild(row);
    });
}

// 页面加载时绑定事件
document.addEventListener('DOMContentLoaded', function() {
    // 输入框回车搜索
    document.getElementById('searchInput').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            searchQuestions();
        }
    });
    
    // 如果URL中有搜索参数，自动搜索
    const urlParams = new URLSearchParams(window.location.search);
    const search = urlParams.get('search');
    if (search) {
        document.getElementById('searchInput').value = search;
        searchQuestions();
    }
});
</script>
{% endblock %}
""", encoding='utf-8')

# 修复 Ollama 回复截断问题
def fix_ollama_response():
    """修复Ollama回复截断问题"""
    try:
        # 检查ollama_manager.py文件
        ollama_file = Path(__file__).parent / 'ollama_manager.py'
        if ollama_file.exists():
            content = ollama_file.read_text(encoding='utf-8')
            
            # 增加num_predict参数
            if '"num_predict": 1000' in content:
                content = content.replace('"num_predict": 1000', '"num_predict": 4000')
                ollama_file.write_text(content, encoding='utf-8')
                print("✅ 已修复Ollama回复截断问题，增加num_predict到4000")
            elif '"num_predict": 800' in content:
                content = content.replace('"num_predict": 800', '"num_predict": 4000')
                ollama_file.write_text(content, encoding='utf-8')
                print("✅ 已修复Ollama回复截断问题，增加num_predict到4000")
    except Exception as e:
        print(f"⚠ 修复Ollama文件时出错: {e}")

# 其余路由保持不变（保持原web_app.py的其他路由）
# 这里只添加修复的关键部分，其他路由参考原web_app.py

def ensure_directories():
    """确保必要的目录存在"""
    dirs = ['static/css', 'static/js', 'templates']
    for dir_name in dirs:
        (current_dir / dir_name).mkdir(parents=True, exist_ok=True)

if __name__ == '__main__':
    # 确保目录存在
    ensure_directories()
    
    # 创建修复模板
    create_fixed_templates()
    
    # 修复Ollama回复截断
    fix_ollama_response()
    
    # 打印启动信息
    print("🚀 数学错题分析系统 - 修复版")
    print("📊 访问地址: http://localhost:5000")
    print("💡 按 Ctrl+C 停止服务器")
    print()
    
    # 启动Flask应用
    app.run(debug=False, host='0.0.0.0', port=5000, use_reloader=False)