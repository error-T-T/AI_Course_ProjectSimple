#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ollama本地模型管理器
提供离线AI功能
"""

import json
import requests
import time
from typing import Dict, List, Optional, Any
from pathlib import Path

class OllamaManager:
    """Ollama管理器"""
    
    def __init__(self, base_url: str = "http://localhost:11434"):
        """
        初始化Ollama管理器
        
        Args:
            base_url: Ollama API地址，默认http://localhost:11434
        """
        self.base_url = base_url
        self.available_models = []
        self._check_connection()
    
    def _check_connection(self) -> bool:
        """检查Ollama连接"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if response.status_code == 200:
                data = response.json()
                self.available_models = [model['name'] for model in data.get('models', [])]
                print(f"✅ Ollama连接成功，可用模型: {', '.join(self.available_models[:3])}")
                return True
            else:
                print(f"⚠ Ollama连接失败: {response.status_code}")
                return False
        except requests.exceptions.ConnectionError:
            print("❌ 无法连接到Ollama，请确保已安装并运行Ollama")
            print("💡 安装方法: https://ollama.com/")
            return False
        except Exception as e:
            print(f"❌ Ollama连接错误: {e}")
            return False
    
    def list_models(self) -> List[str]:
        """列出可用模型"""
        return self.available_models
    
    def get_default_model(self) -> str:
        """获取默认模型"""
        # 优先选择数学相关的模型
        preferred_models = [
            'qwen2.5:7b', 'qwen2.5:14b', 'qwen2:7b', 'llama3.2:3b',
            'llama3.1:8b', 'mistral:7b', 'deepseek-coder:6.7b'
        ]
        
        for model in preferred_models:
            if model in self.available_models:
                return model
        
        # 如果有任何模型，返回第一个
        if self.available_models:
            return self.available_models[0]
        
        return 'qwen2.5:7b'  # 默认推荐
    
    def analyze_wrong_question(self, question_data: Dict[str, Any], model: str = None) -> str:
        """
        使用Ollama分析错题
        
        Args:
            question_data: 错题数据
            model: 模型名称，None则使用默认模型
            
        Returns:
            分析结果
        """
        if not model:
            model = self.get_default_model()
        
        # 构建提示词
        subject = question_data.get('subject', '高等数学')
        question_text = question_data.get('question_text', '')
        user_answer = question_data.get('user_answer', '')
        correct_answer = question_data.get('correct_answer', '')
        error_type = question_data.get('error_type', '未知错误')
        knowledge_tags = question_data.get('knowledge_tags', [])
        
        prompt = f"""你是一个资深的{subject}教师，请分析以下学生的错题：

【题目】
{question_text}

【学生答案】
{user_answer}

【正确答案】
{correct_answer}

【错误类型】
{error_type}

【涉及知识点】
{', '.join(knowledge_tags) if isinstance(knowledge_tags, list) else knowledge_tags}

请按以下格式提供分析：
1. 📊 错误原因分析：详细分析学生犯错的原因
2. 🎯 知识点掌握情况：评估学生对相关知识的掌握程度
3. 💡 学习建议：提供具体的学习建议和练习方向
4. 📝 类似题目思路：提供1-2道类似题目的解题思路

请用中文回答，语言亲切专业，适合大学生理解。"""
        
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.3,
                        "num_predict": 4000
                    }
                },
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get('response', '分析失败')
            else:
                return f"❌ Ollama分析失败: {response.status_code} - {response.text}"
                
        except requests.exceptions.ConnectionError:
            return "❌ 无法连接到Ollama服务，请确保Ollama正在运行"
        except Exception as e:
            return f"❌ 分析过程中出错: {str(e)}"
    
    def generate_personalized_advice(self, analysis_data: Dict[str, Any], model: str = None) -> str:
        """生成个性化学习建议"""
        if not model:
            model = self.get_default_model()
    
        # 添加：转换集合为列表的辅助函数
        def convert_sets(obj):
            if isinstance(obj, dict):
                return {k: convert_sets(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_sets(i) for i in obj]
            elif isinstance(obj, set):
                return list(obj)
            else:
                return obj
    
        # 转换数据
        safe_data = convert_sets(analysis_data)
    
        # 继续使用safe_data而不是analysis_data
        prompt = f"""根据以下学生的学习数据分析，生成个性化的学习建议：

    【学习数据分析】
    {json.dumps(safe_data, ensure_ascii=False, indent=2)}

请按以下格式提供建议：
1. 总体学习情况评价
2. 重点突破方向（2-3个）
3. 具体学习策略
4. 时间安排建议
5. 鼓励与激励

请用中文回答，语言亲切鼓励，适合大学生。"""
        
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.4,
                        "num_predict": 4000
                    }
                },
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get('response', '生成失败')
            else:
                return f"❌ 生成建议失败: {response.status_code}"
                
        except Exception as e:
            return f"❌ 生成建议失败: {str(e)}"
    
    def generate_practice_questions(self, knowledge_points: List[str], difficulty: str = "中等", count: int = 3, model: str = None) -> str:
        """生成练习题"""
        if not model:
            model = self.get_default_model()
        
        prompt = f"""请生成{count}道关于以下知识点的{difficulty}难度数学练习题：

知识点：{', '.join(knowledge_points)}

要求：
1. 每道题都要针对特定的知识点
2. 题目难度为{difficulty}
3. 包含完整的题目、解题思路和答案
4. 数学公式使用LaTeX格式
5. 按以下格式输出：

【题目1】
题目：[题目内容]
知识点：[具体知识点]
难度：[简单/中等/困难]
解题思路：[详细思路]
答案：[最终答案]

【题目2】
..."""
        
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.5,
                        "num_predict": 4000
                    }
                },
                timeout=90
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get('response', '生成失败')
            else:
                return f"❌ 生成练习题失败: {response.status_code}"
                
        except Exception as e:
            return f"❌ 生成练习题失败: {str(e)}"
    
    def test_connection(self) -> bool:
        """测试连接"""
        return self._check_connection()

# 单例模式
ollama_manager = OllamaManager()

def check_ollama_available() -> bool:
    """检查Ollama是否可用"""
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=3)
        return response.status_code == 200
    except:
        return False

if __name__ == "__main__":
    # 测试Ollama管理器
    print("🧪 测试Ollama管理器...")
    
    manager = OllamaManager()
    
    if manager.test_connection():
        print(f"✅ Ollama可用，模型列表: {manager.list_models()}")
        print(f"✅ 默认模型: {manager.get_default_model()}")
        
        # 测试分析功能
        test_question = {
            "subject": "高等数学",
            "question_text": "求函数 $f(x) = x^2$ 的导数",
            "user_answer": "$f'(x) = 2x$",
            "correct_answer": "$f'(x) = 2x$",
            "error_type": "计算错误",
            "knowledge_tags": ["导数", "微分"]
        }
        
        print("\n🔍 测试错题分析...")
        result = manager.analyze_wrong_question(test_question)
        print(f"分析结果: {result[:200]}...")
    else:
        print("❌ Ollama不可用")