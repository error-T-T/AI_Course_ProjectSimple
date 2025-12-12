#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增强版LLM处理器 - 支持Ollama离线分析和在线API
"""

import json
import time
from typing import Dict, List, Optional, Any
from display_utils import display_long_text, display_with_pagination

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False

class LLMProcessor:
    """LLM处理器 - 增强版（支持Ollama和在线API）"""
    
    def __init__(self, api_type: str = "auto"):
        """
        初始化LLM处理器
        
        Args:
            api_type: API类型，可选值：
                - "ollama": 使用本地Ollama
                - "deepseek": 使用DeepSeek API
                - "zhipuai": 使用智谱AI API
                - "openai": 使用OpenAI API
                - "auto": 自动选择（优先Ollama）
        """
        self.api_type = self._determine_api_type(api_type)
        self.api_key = self._get_api_key() if self.api_type != "ollama" else None
        self.base_url = self._get_base_url()
        
        # 如果是Ollama，检查连接
        if self.api_type == "ollama":
            from ollama_manager import check_ollama_available
            if not check_ollama_available():
                print("⚠ Ollama不可用，将尝试使用DeepSeek API")
                self.api_type = "deepseek"
                self.api_key = self._get_api_key()
                self.base_url = self._get_base_url()
    
    def _determine_api_type(self, api_type: str) -> str:
        """确定API类型"""
        if api_type == "auto":
            # 优先使用Ollama
            try:
                from ollama_manager import check_ollama_available
                if check_ollama_available():
                    return "ollama"
            except ImportError:
                pass
            
            # 检查是否有DeepSeek API密钥
            try:
                from config_manager import get
                if get("api_keys.deepseek", ""):
                    return "deepseek"
            except:
                pass
            
            return "ollama"  # 默认返回ollama，即使不可用也会有提示
        else:
            return api_type
    
    def _get_api_key(self) -> str:
        """获取API密钥"""
        try:
            from config_manager import get
            if self.api_type == "deepseek":
                return get("api_keys.deepseek", "")
            elif self.api_type == "zhipuai":
                return get("api_keys.zhipuai", "")
            elif self.api_type == "openai":
                return get("api_keys.openai", "")
            return ""
        except:
            return ""
    
    def _get_base_url(self) -> str:
        """获取API基础URL"""
        if self.api_type == "zhipuai":
            return "https://open.bigmodel.cn/api/paas/v4/chat/completions"
        elif self.api_type == "deepseek":
            return "https://api.deepseek.com/v1/chat/completions"
        elif self.api_type == "openai":
            return "https://api.openai.com/v1/chat/completions"
        elif self.api_type == "ollama":
            return "http://localhost:11434/api/generate"
        return ""
    
    def _call_ollama_api(self, prompt: str, model: str = None) -> str:
        """调用Ollama API"""
        if not HAS_REQUESTS:
            return "❌ 需要安装requests库: pip install requests"
        
        from ollama_manager import ollama_manager
        
        try:
            if model is None:
                model = ollama_manager.get_default_model()
            
            response = requests.post(
                self.base_url,
                json={
                    "model": model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.3,
                        "num_predict": 1000
                    }
                },
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get('response', '分析失败')
            else:
                return f"❌ Ollama API调用失败: {response.status_code} - {response.text}"
                
        except requests.exceptions.ConnectionError:
            return "❌ 无法连接到Ollama服务，请确保Ollama正在运行"
        except Exception as e:
            return f"❌ Ollama调用过程中出错: {str(e)}"
    
    def _call_openai_api(self, prompt: str, model: str = None) -> str:
        """调用OpenAI兼容API"""
        if not HAS_REQUESTS:
            return "❌ 需要安装requests库: pip install requests"
        
        if not self.api_key:
            return "❌ 未配置API密钥，请在系统设置中配置"
        
        if model is None:
            model = self._get_default_model()
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        data = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.3,
            "max_tokens": 1000
        }
        
        try:
            response = requests.post(
                self.base_url,
                headers=headers,
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get("choices", [{}])[0].get("message", {}).get("content", "分析失败")
            else:
                return f"❌ API调用失败: {response.status_code} - {response.text}"
                
        except Exception as e:
            return f"❌ 分析过程中出错: {str(e)}"
    
    def _get_default_model(self) -> str:
        """获取默认模型"""
        if self.api_type == "deepseek":
            return "deepseek-chat"
        elif self.api_type == "zhipuai":
            return "glm-4"
        elif self.api_type == "openai":
            return "gpt-3.5-turbo"
        else:
            return "unknown"
        
    # 在LLMProcessor类中添加以下方法
    def format_ai_response(self, response: str) -> str:
        """格式化AI响应，确保完整性和可读性"""
        if not response:
            return "AI分析结果为空，请重试。"
    
        # 移除可能的多余截断符号
        response = response.replace('...', '').strip()
    
        # 确保以完整句子结束
        if response and response[-1] not in ['.', '。', '!', '！', '?', '？']:
            response += '。'
    
        return response

    # 然后修改analyze_wrong_question方法，在返回前调用format_ai_response
    def analyze_wrong_question(self, question_data: Dict[str, Any], model: str = None) -> str:
        """分析错题"""
        # ... 原有的方法代码 ...
    
        # 在返回前调用格式化方法
        formatted_response = self.format_ai_response(response)
        return formatted_response
    
    def analyze_wrong_question(self, question_data: Dict[str, Any], model: str = None) -> str:
        """分析错题"""
        subject = question_data.get('subject', '数学')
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

请提供：
1. 错误原因分析：详细分析学生犯错的原因
2. 知识点掌握情况：评估学生对相关知识的掌握程度
3. 学习建议：提供具体的学习建议和练习方向
4. 类似题目思路：提供1-2道类似题目的解题思路

请用中文回答，语言亲切专业，适合大学生理解。"""
        
        if self.api_type == "ollama":
            return self._call_ollama_api(prompt, model)
        else:
            return self._call_openai_api(prompt, model)
    
    def generate_personalized_advice(self, analysis_data: Dict[str, Any], model: str = None) -> str:
        """生成个性化学习建议"""
        prompt = f"""根据以下学生的学习数据分析，生成个性化的学习建议：

【学习数据分析】
{json.dumps(analysis_data, ensure_ascii=False, indent=2)}

请按以下格式提供建议：
1. 总体学习情况评价
2. 重点突破方向（2-3个）
3. 具体学习策略
4. 时间安排建议
5. 鼓励与激励

请用中文回答，语言亲切鼓励，适合大学生。"""
        
        if self.api_type == "ollama":
            return self._call_ollama_api(prompt, model)
        else:
            return self._call_openai_api(prompt, model)
    
    def get_service_info(self) -> Dict[str, str]:
        """获取服务信息"""
        info = {
            "service_type": self.api_type,
            "status": "可用"
        }
        
        if self.api_type == "ollama":
            try:
                from ollama_manager import ollama_manager
                info["available_models"] = ollama_manager.list_models()
                info["default_model"] = ollama_manager.get_default_model()
            except:
                info["status"] = "不可用"
        elif self.api_type in ["deepseek", "zhipuai", "openai"]:
            info["has_api_key"] = bool(self.api_key)
            
        return info

def analyze_with_llm():
    """增强版LLM分析主函数"""
    print("\n[🤖 AI智能分析功能（增强版）]")
    
    if not HAS_REQUESTS:
        print("❌ 需要安装requests库: pip install requests")
        return
    
    try:
        from query_engine import QueryEngine
        from analyzer import DataAnalyzer
        
        engine = QueryEngine()
        analyzer = DataAnalyzer(engine)
        
        if len(engine.data) == 0:
            print("⚠ 没有错题数据，请先导入数据")
            return
        
        print("请选择AI服务：")
        print("1. 💻 本地Ollama（离线，推荐）")
        print("2. 🌐 DeepSeek API（在线，需要API密钥）")
        print("3. 🌐 智谱AI API（在线，需要API密钥）")
        print("4. 🌐 OpenAI API（在线，需要API密钥）")
        
        service_choice = input("请选择AI服务 (1-4): ").strip()
        
        service_map = {
            "1": "ollama",
            "2": "deepseek",
            "3": "zhipuai",
            "4": "openai"
        }
        
        if service_choice not in service_map:
            print("⚠ 无效选择，默认使用Ollama")
            service_type = "ollama"
        else:
            service_type = service_map[service_choice]
        
        processor = LLMProcessor(service_type)
        
        # 显示服务信息
        info = processor.get_service_info()
        print(f"\n🔧 服务信息:")
        print(f"  类型: {info['service_type']}")
        if info['service_type'] == 'ollama' and 'available_models' in info:
            print(f"  可用模型: {', '.join(info['available_models'][:3])}")
        
        print("\n请选择AI分析功能:")
        print("1. 🔍 分析特定错题")
        print("2. 📊 生成个性化学习建议")
        print("3. 📝 生成练习题")
        
        choice = input("请选择功能 (1-3): ").strip()
        
        if choice == "1":
            print(f"\n📊 当前有 {len(engine.data)} 条错题记录")
            
            # 显示最近几条记录
            recent = engine.data[-min(5, len(engine.data)):]
            for i, record in enumerate(recent, 1):
                print(f"{i}. ID:{record.get('question_id')} - {record.get('question_text', '')[:50]}...")
            
            try:
                question_id = input("\n请输入题目ID（或输入0返回）: ").strip()
                if question_id == "0":
                    return
                
                question_id = int(question_id)
                question = engine.query_by_id(question_id)
                
                # 对于分析结果
                if choice == "1":
                    
                    if question:
                        print(f"\n🔍 正在分析题目 ID: {question_id}...")
                        result = processor.analyze_wrong_question(question)
        
                        # 使用新的显示工具
                        display_long_text(
                            result, 
                            f"🤖 AI分析结果 - 题目ID: {question_id}",
                            max_display=1500,
                            save_option=True
                        )

                # 对于学习建议
                elif choice == "2":
                    
                    # 完整显示，不截断
                    if len(result) > 2000:
                        print("📝 结果过长，显示前2000字符，完整内容已保存到文件")
                        print(result[:2000])
                        print("...\n[完整内容请在保存的文件中查看]")
                    else:
                        print(result)

                    print("═" * 80)

                    # 询问是否保存
                    save_choice = input("\n是否保存完整分析结果到文件？(y/n): ").strip().lower()
                    if save_choice == 'y':
                        filename = f"ai_analysis_{question_id}_{time.strftime('%Y%m%d_%H%M%S')}.txt"
                        with open(filename, 'w', encoding='utf-8') as f:
                            f.write(result)
                        print(f"✅ 完整分析结果已保存: {filename}")
                        print(f"📄 文件大小: {len(result)} 字符")
                    else:
                        print(f"❌ 未找到ID为 {question_id} 的题目")
                    
            except ValueError:
                print("❌ 请输入有效的数字ID")
        
        elif choice == "2":
            print("\n🔍 正在分析学习数据...")
            
            stats = analyzer.get_basic_statistics()
            weak_points = analyzer.identify_weak_points()
            
            analysis_data = {
                "basic_statistics": stats,
                "weak_points": weak_points,
                "total_questions": len(engine.data),
                "analysis_time": time.strftime("%Y-%m-%d %H:%M:%S")
            }
            
            print("🤖 AI正在生成个性化学习建议...")
            advice = processor.generate_personalized_advice(analysis_data)
    
            # 使用新的显示工具
            display_long_text(
                advice,
                "🎯 个性化学习建议",
                max_display=1500,
                save_option=True
            )
            
            save_choice = input("\n是否保存学习建议？ (y/n): ").strip().lower()
            if save_choice == 'y':
                filename = f"learning_advice_{time.strftime('%Y%m%d_%H%M%S')}.txt"
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(advice)
                print(f"✅ 学习建议已保存: {filename}")
        
        elif choice == "3":
            weak_result = analyzer.identify_weak_points()
            weak_knowledge = [item[0] for item in weak_result.get('weak_knowledge_points', [])[:3]]
            
            if weak_knowledge:
                print(f"\n发现薄弱知识点: {', '.join(weak_knowledge)}")
                
                count = input("生成几道练习题？ (1-5): ").strip()
                try:
                    count = min(max(1, int(count)), 5)
                except:
                    count = 3
                
                print(f"\n🤖 正在生成练习题...")
                
                # 使用Ollama的专用方法或通用方法
                if service_type == "ollama":
                    try:
                        from ollama_manager import ollama_manager
                        questions = ollama_manager.generate_practice_questions(weak_knowledge, "中等", count)
                    except:
                        prompt = f"请生成{count}道关于{', '.join(weak_knowledge)}的数学练习题，包含题目和答案"
                        questions = processor.analyze_wrong_question({"question_text": prompt})
                else:
                    prompt = f"请生成{count}道关于{', '.join(weak_knowledge)}的数学练习题，包含题目和答案"
                    questions = processor.analyze_wrong_question({"question_text": prompt})
                
                print("\n" + "═" * 60)
                print("📝 练习题")
                print("═" * 60)
                print(questions)
                print("═" * 60)
                
                save_choice = input("\n是否保存练习题？(y/n): ").strip().lower()
                if save_choice == 'y':
                    filename = f"practice_questions_{time.strftime('%Y%m%d_%H%M%S')}.txt"
                    with open(filename, 'w', encoding='utf-8') as f:
                        f.write(questions)
                    print(f"✅ 练习题已保存: {filename}")
            else:
                print("🎉 没有发现明显的薄弱知识点！")
        
        else:
            print("⚠ 无效选择")
            
    except ImportError as e:
        print(f"❌ 模块导入失败: {e}")
    except Exception as e:
        print(f"❌ AI分析失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    analyze_with_llm_enhanced()