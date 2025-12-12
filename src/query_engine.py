#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
错题查询引擎模块 - PC端适配版
优化路径处理，支持真实数据
"""

import os
import csv
import json
from typing import List, Dict, Any, Optional
from pathlib import Path

class QueryEngine:
    """错题查询引擎"""
    
    def __init__(self, data_path: str = None):
        """
        初始化查询引擎
        
        Args:
            data_path: CSV数据文件路径，默认为项目数据文件
        """
        if data_path is None:
            # 使用默认数据文件路径
            project_root = Path(__file__).parent.parent
            self.data_path = project_root / "data" / "wrong_questions_template.csv"
        else:
            self.data_path = Path(data_path)
            
        self.data = []  # 存储加载的数据
        self.load_data()
        
    def load_data(self) -> None:
        """加载CSV数据"""
        if not self.data_path.exists():
            raise FileNotFoundError(f"数据文件不存在: {self.data_path}")
            
        try:
            with open(self.data_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    # 处理特殊字段（JSON格式的字段）
                    processed_row = self._process_row(row)
                    self.data.append(processed_row)
                    
            print(f"✅ 数据加载成功: {len(self.data)} 条记录")
            
        except Exception as e:
            raise RuntimeError(f"数据加载失败: {e}")
    
    def _process_row(self, row: Dict[str, str]) -> Dict[str, Any]:
        """处理CSV行数据，转换特殊格式"""
        processed = {}
        
        for key, value in row.items():
            # 处理JSON数组字段
            if key in ['knowledge_tags', 'tags', 'correct_steps', 'user_steps', 'related_questions']:
                try:
                    # 处理CSV中的JSON字符串
                    if value and value != '[]':
                        # 移除可能的额外引号
                        value = value.strip('"').strip("'")
                        processed[key] = json.loads(value)
                    else:
                        processed[key] = []
                except json.JSONDecodeError:
                    # 如果解析失败，保持原字符串
                    processed[key] = value
            # 处理布尔值字段
            elif key == 'is_understood':
                processed[key] = value.upper() == 'TRUE' if value else False
            # 处理数值字段
            elif key in ['question_id', 'difficulty_level', 'time_spent', 
                        'review_count', 'mastery_level', 'priority_score', 'review_interval']:
                try:
                    processed[key] = int(value) if value else 0
                except ValueError:
                    processed[key] = 0
            # 处理浮点数字段
            elif key == 'confidence_score':
                try:
                    processed[key] = float(value) if value else 0.0
                except ValueError:
                    processed[key] = 0.0
            # 其他字段保持原样
            else:
                processed[key] = value
                
        return processed
    
    def get_record_count(self) -> int:
        """获取记录总数"""
        return len(self.data)
    
    def get_all_records(self) -> List[Dict[str, Any]]:
        """获取所有记录"""
        return self.data.copy()
    
    def query_by_knowledge(self, knowledge: str) -> List[Dict[str, Any]]:
        """
        按知识点查询
        
        Args:
            knowledge: 知识点关键词（如"导数"、"行列式"）
            
        Returns:
            匹配的记录列表
        """
        if not knowledge:
            return []
            
        results = []
        knowledge = knowledge.lower()
        
        for record in self.data:
            # 检查knowledge_tags字段
            tags = record.get('knowledge_tags', [])
            if isinstance(tags, list):
                # 检查每个标签是否包含关键词
                for tag in tags:
                    if isinstance(tag, str) and knowledge in tag.lower():
                        results.append(record)
                        break
                        
        return results
    
    def query_by_subject(self, subject: str) -> List[Dict[str, Any]]:
        """
        按科目查询
        
        Args:
            subject: 科目名称（如"高等数学"、"线性代数"）
            
        Returns:
            匹配的记录列表
        """
        if not subject:
            return []
            
        results = []
        subject = subject.lower()
        
        for record in self.data:
            record_subject = str(record.get('subject', '')).lower()
            if subject in record_subject:
                results.append(record)
                
        return results
    
    def query_by_error_type(self, error_type: str) -> List[Dict[str, Any]]:
        """
        按错误类型查询
        
        Args:
            error_type: 错误类型（如"概念错误"、"计算错误"）
            
        Returns:
            匹配的记录列表
        """
        if not error_type:
            return []
            
        results = []
        error_type = error_type.lower()
        
        for record in self.data:
            # 检查error_type和error_subtype字段
            record_error_type = str(record.get('error_type', '')).lower()
            record_subtype = str(record.get('error_subtype', '')).lower()
            
            if error_type in record_error_type or error_type in record_subtype:
                results.append(record)
                
        return results
    
    def query_by_id(self, question_id: int) -> Optional[Dict[str, Any]]:
        """
        按题目ID查询
        
        Args:
            question_id: 题目ID
            
        Returns:
            匹配的记录，未找到返回None
        """
        for record in self.data:
            if record.get('question_id') == question_id:
                return record
        return None
    
    def query_by_date_range(self, start_date: str, end_date: str) -> List[Dict[str, Any]]:
        """
        按日期范围查询
        
        Args:
            start_date: 开始日期 (YYYY-MM-DD)
            end_date: 结束日期 (YYYY-MM-DD)
            
        Returns:
            匹配的记录列表
        """
        results = []
        
        for record in self.data:
            record_date = record.get('last_review_date', '')
            if start_date <= record_date <= end_date:
                results.append(record)
                
        return results
    
    def get_subject_statistics(self) -> Dict[str, int]:
        """获取科目统计"""
        stats = {}
        for record in self.data:
            subject = record.get('subject', '未知')
            stats[subject] = stats.get(subject, 0) + 1
        return stats
    
    def get_error_type_statistics(self) -> Dict[str, int]:
        """获取错误类型统计"""
        stats = {}
        for record in self.data:
            error_type = record.get('error_type', '未知')
            stats[error_type] = stats.get(error_type, 0) + 1
        return stats
    
    def get_difficulty_distribution(self) -> Dict[int, int]:
        """获取难度分布"""
        distribution = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
        for record in self.data:
            level = record.get('difficulty_level', 0)
            if 1 <= level <= 5:
                distribution[level] = distribution.get(level, 0) + 1
        return distribution
    
    def get_knowledge_statistics(self) -> Dict[str, int]:
        """获取知识点统计"""
        stats = {}
        for record in self.data:
            tags = record.get('knowledge_tags', [])
            if isinstance(tags, list):
                for tag in tags:
                    if isinstance(tag, str):
                        stats[tag] = stats.get(tag, 0) + 1
        return stats
    
    def search_keywords(self, keywords: str) -> List[Dict[str, Any]]:
        """
        关键词搜索
        
        Args:
            keywords: 搜索关键词（空格分隔）
            
        Returns:
            匹配的记录列表
        """
        if not keywords:
            return []
            
        results = []
        keyword_list = keywords.lower().split()
        
        for record in self.data:
            match_score = 0
            
            # 检查题目文本
            question_text = str(record.get('question_text', '')).lower()
            for keyword in keyword_list:
                if keyword in question_text:
                    match_score += 3
            
            # 检查错误详情
            error_details = str(record.get('error_details', '')).lower()
            for keyword in keyword_list:
                if keyword in error_details:
                    match_score += 2
            
            # 检查订正笔记
            correction_notes = str(record.get('correction_notes', '')).lower()
            for keyword in keyword_list:
                if keyword in correction_notes:
                    match_score += 1
            
            if match_score > 0:
                record['_match_score'] = match_score
                results.append(record)
        
        # 按匹配分数排序
        results.sort(key=lambda x: x.get('_match_score', 0), reverse=True)
        
        # 移除临时分数字段
        for result in results:
            result.pop('_match_score', None)
            
        return results
    
    def add_record(self, record: Dict[str, Any]) -> bool:
        """
        添加新记录
        
        Args:
            record: 新记录
            
        Returns:
            是否添加成功
        """
        try:
            # 生成新ID
            max_id = max([r.get('question_id', 0) for r in self.data], default=0)
            record['question_id'] = max_id + 1
            
            # 添加到内存数据
            self.data.append(record)
            
            # 保存到文件
            self._save_to_csv()
            
            print(f"✅ 记录添加成功，ID: {record['question_id']}")
            return True
            
        except Exception as e:
            print(f"❌ 添加记录失败: {e}")
            return False
    
    def update_record(self, question_id: int, updates: Dict[str, Any]) -> bool:
        """
        更新记录
        
        Args:
            question_id: 题目ID
            updates: 更新字段
            
        Returns:
            是否更新成功
        """
        try:
            for i, record in enumerate(self.data):
                if record.get('question_id') == question_id:
                    # 更新记录
                    self.data[i].update(updates)
                    
                    # 保存到文件
                    self._save_to_csv()
                    
                    print(f"✅ 记录更新成功，ID: {question_id}")
                    return True
            
            print(f"⚠ 未找到ID为 {question_id} 的记录")
            return False
            
        except Exception as e:
            print(f"❌ 更新记录失败: {e}")
            return False
    
    def delete_record(self, question_id: int) -> bool:
        """
        删除记录
        
        Args:
            question_id: 题目ID
            
        Returns:
            是否删除成功
        """
        try:
            initial_count = len(self.data)
            self.data = [r for r in self.data if r.get('question_id') != question_id]
            
            if len(self.data) < initial_count:
                # 保存到文件
                self._save_to_csv()
                print(f"✅ 记录删除成功，ID: {question_id}")
                return True
            else:
                print(f"⚠ 未找到ID为 {question_id} 的记录")
                return False
                
        except Exception as e:
            print(f"❌ 删除记录失败: {e}")
            return False
    
    def _save_to_csv(self):
        """保存数据到CSV文件"""
        if not self.data:
            return
        
        # 提取所有字段
        fieldnames = list(self.data[0].keys())
        
        with open(self.data_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            
            for record in self.data:
                # 创建可写入的副本
                row = {}
                for key in fieldnames:
                    value = record.get(key)
                    # 处理列表/字典字段
                    if isinstance(value, (list, dict)):
                        row[key] = json.dumps(value, ensure_ascii=False)
                    else:
                        row[key] = value
                writer.writerow(row)

# ============ 辅助函数 ============

def display_record(record: Dict[str, Any], show_full: bool = False) -> None:
    """
    显示记录信息
    
    Args:
        record: 记录字典
        show_full: 是否显示完整信息
    """
    if not record:
        print("记录为空")
        return
    
    print(f"\n📝 题目ID: {record.get('question_id')}")
    print(f"📚 科目: {record.get('subject')}")
    print(f"📋 题目: {record.get('question_text', '')[:80]}...")
    print(f"🔍 错误类型: {record.get('error_type')} → {record.get('error_subtype')}")
    print(f"📈 难度: {record.get('difficulty_level')}/5")
    print(f"🎯 掌握程度: {record.get('mastery_level')}/10")
    
    if show_full:
        print(f"\n🔧 详细信息:")
        print(f"   知识点: {record.get('knowledge_tags', [])}")
        print(f"   用户答案: {record.get('user_answer')}")
        print(f"   正确答案: {record.get('correct_answer')}")
        print(f"   错误详情: {record.get('error_details')}")
        print(f"   订正笔记: {record.get('correction_notes')}")
        print(f"   复习次数: {record.get('review_count')}")
        print(f"   上次复习: {record.get('last_review_date')}")
        print(f"   是否已理解: {'✅ 是' if record.get('is_understood') else '❌ 否'}")

def export_to_csv(records: List[Dict[str, Any]], output_path: str) -> bool:
    """
    导出记录到CSV文件
    
    Args:
        records: 记录列表
        output_path: 输出文件路径
        
    Returns:
        是否导出成功
    """
    if not records:
        print("没有可导出的记录")
        return False
    
    try:
        # 提取所有字段
        fieldnames = list(records[0].keys())
        
        # 移除内部字段
        if '_match_score' in fieldnames:
            fieldnames.remove('_match_score')
        
        with open(output_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            
            for record in records:
                # 创建可写入的副本
                row = {}
                for key in fieldnames:
                    value = record.get(key)
                    # 处理列表/字典字段
                    if isinstance(value, (list, dict)):
                        row[key] = json.dumps(value, ensure_ascii=False)
                    else:
                        row[key] = value
                writer.writerow(row)
        
        print(f"✅ 导出成功: {len(records)} 条记录 -> {output_path}")
        return True
        
    except Exception as e:
        print(f"❌ 导出失败: {e}")
        return False

# ============ 测试函数 ============

def test_query_engine():
    """测试查询引擎"""
    print("🧪 测试查询引擎...")
    
    try:
        # 创建查询引擎实例
        engine = QueryEngine()
        print(f"记录总数: {engine.get_record_count()}")
        
        # 测试按知识点查询
        print("\n1. 测试按知识点查询:")
        results = engine.query_by_knowledge("导数")
        print(f"   找到 {len(results)} 条关于'导数'的错题")
        
        # 测试按科目查询
        print("\n2. 测试按科目查询:")
        results = engine.query_by_subject("高等数学")
        print(f"   找到 {len(results)} 条高等数学错题")
        
        # 测试按错误类型查询
        print("\n3. 测试按错误类型查询:")
        results = engine.query_by_error_type("概念错误")
        print(f"   找到 {len(results)} 条概念错误错题")
        
        # 测试关键词搜索
        print("\n4. 测试关键词搜索:")
        results = engine.search_keywords("导数 公式")
        print(f"   找到 {len(results)} 条包含'导数 公式'的错题")
        
        # 显示统计信息
        print("\n5. 统计信息:")
        subject_stats = engine.get_subject_statistics()
        print(f"   科目分布: {subject_stats}")
        
        error_stats = engine.get_error_type_statistics()
        print(f"   错误类型分布: {error_stats}")
        
        diff_stats = engine.get_difficulty_distribution()
        print(f"   难度分布: {diff_stats}")
        
        # 显示一条记录的详细信息
        print("\n6. 显示一条记录详情:")
        if engine.data:
            display_record(engine.data[0], show_full=True)
        
        print("\n✅ 查询引擎测试完成")
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

# ============ C语言开发者对照 ============
"""
C语言对照说明：

Python代码          C语言对应
-------------------------------
class QueryEngine   → struct QueryEngine + 函数集
self.data          → struct Question* array
load_data()        → load_data(QueryEngine* engine)
query_by_xxx()     → query_by_xxx(QueryEngine* engine, ...)

主要区别：
1. Python使用列表和字典，C语言需要自己管理数组和结构体
2. Python自动内存管理，C语言需要malloc/free
3. Python异常处理简单，C语言需要检查返回值和错误码
"""

if __name__ == "__main__":
    # 直接运行时执行测试
    test_query_engine()