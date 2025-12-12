#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件导入模块 - 支持CSV、Excel、JSON等格式导入
"""

import os
import csv
import json
import pandas as pd
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass

@dataclass
class ImportResult:
    """导入结果"""
    success: bool
    message: str
    imported_count: int
    skipped_count: int
    errors: List[str]
    file_path: str

class FileImporter:
    """文件导入器"""
    
    def __init__(self, target_csv: str = None):
        """
        初始化文件导入器
        
        Args:
            target_csv: 目标CSV文件路径
        """
        if target_csv is None:
            # 使用默认数据文件
            project_root = Path(__file__).parent.parent
            self.target_csv = project_root / "data" / "wrong_questions_template.csv"
        else:
            self.target_csv = Path(target_csv)
        
        # 确保目标文件存在
        if not self.target_csv.exists():
            self._create_empty_target_csv()
        
        # 支持的格式
        self.supported_formats = {
            '.csv': 'CSV文件',
            '.xls': 'Excel文件',
            '.xlsx': 'Excel文件',
            '.json': 'JSON文件',
            '.txt': '文本文件'
        }
    
    def _create_empty_target_csv(self):
        """创建空的CSV文件"""
        self.target_csv.parent.mkdir(parents=True, exist_ok=True)
        
        # 标准字段
        standard_fields = [
            'question_id', 'subject', 'question_text', 'user_answer',
            'correct_answer', 'error_type', 'error_subtype', 'error_details',
            'correction_notes', 'is_understood', 'difficulty_level',
            'knowledge_tags', 'time_spent', 'review_count', 'mastery_level',
            'confidence_score', 'tags', 'correct_steps', 'user_steps',
            'last_review_date', 'source_type', 'exam_date', 'exam_name',
            'chapter', 'section', 'priority_score', 'review_interval',
            'learning_objective', 'related_questions', 'teacher_comment'
        ]
        
        with open(self.target_csv, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=standard_fields)
            writer.writeheader()
    
    def import_file(self, file_path: str, auto_classify: bool = True) -> ImportResult:
        """
        导入文件
        
        Args:
            file_path: 源文件路径
            auto_classify: 是否自动分类
            
        Returns:
            导入结果
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            return ImportResult(
                success=False,
                message=f"文件不存在: {file_path}",
                imported_count=0,
                skipped_count=0,
                errors=[f"文件不存在: {file_path}"],
                file_path=str(file_path)
            )
        
        file_ext = file_path.suffix.lower()
        
        if file_ext not in self.supported_formats:
            return ImportResult(
                success=False,
                message=f"不支持的文件格式: {file_ext}",
                imported_count=0,
                skipped_count=0,
                errors=[f"不支持的文件格式: {file_ext}"],
                file_path=str(file_path)
            )
        
        try:
            # 根据文件类型调用不同的导入方法
            if file_ext == '.csv':
                result = self._import_csv(file_path, auto_classify)
            elif file_ext in ['.xls', '.xlsx']:
                result = self._import_excel(file_path, auto_classify)
            elif file_ext == '.json':
                result = self._import_json(file_path, auto_classify)
            elif file_ext == '.txt':
                result = self._import_txt(file_path, auto_classify)
            else:
                result = ImportResult(
                    success=False,
                    message="未知文件格式",
                    imported_count=0,
                    skipped_count=0,
                    errors=["未知文件格式"],
                    file_path=str(file_path)
                )
            
            return result
            
        except Exception as e:
            return ImportResult(
                success=False,
                message=f"导入失败: {str(e)}",
                imported_count=0,
                skipped_count=0,
                errors=[str(e)],
                file_path=str(file_path)
            )
    
    def _import_csv(self, file_path: Path, auto_classify: bool) -> ImportResult:
        """导入CSV文件"""
        imported_count = 0
        skipped_count = 0
        errors = []
        
        try:
            # 读取源文件
            df = pd.read_csv(file_path, encoding='utf-8')
            
            # 读取目标文件（现有数据）
            if self.target_csv.exists() and os.path.getsize(self.target_csv) > 0:
                target_df = pd.read_csv(self.target_csv, encoding='utf-8')
                existing_ids = set(target_df['question_id'].astype(str))
            else:
                target_df = pd.DataFrame()
                existing_ids = set()
            
            # 标准化列名
            df = self._standardize_columns(df)
            
            # 自动分类
            if auto_classify:
                df = self._auto_classify_data(df)
            
            # 转换数据
            records_to_import = []
            for idx, row in df.iterrows():
                try:
                    # 转换为标准格式
                    record = self._convert_to_standard_format(row)
                    
                    # 检查是否已存在（基于题目文本）
                    if record.get('question_text'):
                        # 生成新ID
                        if target_df.empty:
                            new_id = 1
                        else:
                            new_id = int(target_df['question_id'].max()) + imported_count + 1
                        
                        record['question_id'] = new_id
                        records_to_import.append(record)
                        imported_count += 1
                    else:
                        skipped_count += 1
                        errors.append(f"第{idx+2}行: 题目文本为空，已跳过")
                        
                except Exception as e:
                    skipped_count += 1
                    errors.append(f"第{idx+2}行处理失败: {str(e)}")
            
            # 写入目标文件
            if records_to_import:
                # 如果目标文件有数据，追加；否则创建新文件
                if target_df.empty:
                    result_df = pd.DataFrame(records_to_import)
                else:
                    result_df = pd.concat([target_df, pd.DataFrame(records_to_import)], ignore_index=True)
                
                result_df.to_csv(self.target_csv, index=False, encoding='utf-8')
            
            return ImportResult(
                success=True,
                message=f"成功导入 {imported_count} 条记录，跳过 {skipped_count} 条",
                imported_count=imported_count,
                skipped_count=skipped_count,
                errors=errors,
                file_path=str(file_path)
            )
            
        except Exception as e:
            return ImportResult(
                success=False,
                message=f"CSV导入失败: {str(e)}",
                imported_count=0,
                skipped_count=0,
                errors=[str(e)],
                file_path=str(file_path)
            )
    
    def _import_excel(self, file_path: Path, auto_classify: bool) -> ImportResult:
        """导入Excel文件"""
        try:
            # 读取Excel文件
            excel_file = pd.ExcelFile(file_path)
            
            imported_count = 0
            skipped_count = 0
            all_errors = []
            
            for sheet_name in excel_file.sheet_names:
                print(f"📄 处理工作表: {sheet_name}")
                
                df = excel_file.parse(sheet_name)
                
                # 标准化列名
                df = self._standardize_columns(df)
                
                # 自动分类
                if auto_classify:
                    df = self._auto_classify_data(df)
                
                # 转换为CSV格式并导入
                temp_csv = file_path.parent / f"temp_{sheet_name}.csv"
                df.to_csv(temp_csv, index=False, encoding='utf-8')
                
                result = self._import_csv(temp_csv, auto_classify=False)
                
                # 清理临时文件
                if temp_csv.exists():
                    temp_csv.unlink()
                
                imported_count += result.imported_count
                skipped_count += result.skipped_count
                all_errors.extend(result.errors)
            
            return ImportResult(
                success=True,
                message=f"成功导入 {imported_count} 条记录，跳过 {skipped_count} 条",
                imported_count=imported_count,
                skipped_count=skipped_count,
                errors=all_errors,
                file_path=str(file_path)
            )
            
        except Exception as e:
            return ImportResult(
                success=False,
                message=f"Excel导入失败: {str(e)}",
                imported_count=0,
                skipped_count=0,
                errors=[str(e)],
                file_path=str(file_path)
            )
    
    def _import_json(self, file_path: Path, auto_classify: bool) -> ImportResult:
        """导入JSON文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 转换为DataFrame
            if isinstance(data, list):
                df = pd.DataFrame(data)
            elif isinstance(data, dict):
                # 如果是嵌套结构，尝试提取
                for key, value in data.items():
                    if isinstance(value, list):
                        df = pd.DataFrame(value)
                        break
                else:
                    df = pd.DataFrame([data])
            else:
                return ImportResult(
                    success=False,
                    message="JSON格式不支持",
                    imported_count=0,
                    skipped_count=0,
                    errors=["JSON格式不支持"],
                    file_path=str(file_path)
                )
            
            # 保存为临时CSV并导入
            temp_csv = file_path.parent / "temp_json.csv"
            df.to_csv(temp_csv, index=False, encoding='utf-8')
            
            result = self._import_csv(temp_csv, auto_classify)
            
            # 清理临时文件
            if temp_csv.exists():
                temp_csv.unlink()
            
            return result
            
        except Exception as e:
            return ImportResult(
                success=False,
                message=f"JSON导入失败: {str(e)}",
                imported_count=0,
                skipped_count=0,
                errors=[str(e)],
                file_path=str(file_path)
            )
    
    def _import_txt(self, file_path: Path, auto_classify: bool) -> ImportResult:
        """导入文本文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            # 解析文本文件格式
            records = []
            current_record = {}
            
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                
                # 尝试解析键值对
                if ':' in line:
                    key, value = line.split(':', 1)
                    key = key.strip()
                    value = value.strip()
                    
                    if key.lower() == '题目' or key.lower() == 'question':
                        # 如果已有记录，保存前一个
                        if current_record:
                            records.append(current_record)
                            current_record = {}
                        current_record['question_text'] = value
                    elif key.lower() == '答案' or key.lower() == 'answer':
                        current_record['user_answer'] = value
                    elif key.lower() == '科目' or key.lower() == 'subject':
                        current_record['subject'] = value
                    elif key.lower() == '错误类型' or key.lower() == 'error_type':
                        current_record['error_type'] = value
                    elif key.lower() == '难度' or key.lower() == 'difficulty':
                        try:
                            current_record['difficulty_level'] = int(value)
                        except:
                            current_record['difficulty_level'] = 3
                elif current_record:
                    # 追加到题目文本
                    if 'question_text' in current_record:
                        current_record['question_text'] += '\n' + line
            
            # 添加最后一个记录
            if current_record:
                records.append(current_record)
            
            # 转换为DataFrame
            if records:
                df = pd.DataFrame(records)
                
                # 保存为临时CSV并导入
                temp_csv = file_path.parent / "temp_txt.csv"
                df.to_csv(temp_csv, index=False, encoding='utf-8')
                
                result = self._import_csv(temp_csv, auto_classify)
                
                # 清理临时文件
                if temp_csv.exists():
                    temp_csv.unlink()
                
                return result
            else:
                return ImportResult(
                    success=False,
                    message="未找到有效记录",
                    imported_count=0,
                    skipped_count=0,
                    errors=["未找到有效记录"],
                    file_path=str(file_path)
                )
            
        except Exception as e:
            return ImportResult(
                success=False,
                message=f"文本文件导入失败: {str(e)}",
                imported_count=0,
                skipped_count=0,
                errors=[str(e)],
                file_path=str(file_path)
            )
    
    def _standardize_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """标准化列名"""
        column_mapping = {}
        
        for col in df.columns:
            col_lower = str(col).lower()
            
            if '题目' in col_lower or 'question' in col_lower:
                column_mapping[col] = 'question_text'
            elif '答案' in col_lower or 'answer' in col_lower:
                column_mapping[col] = 'user_answer'
            elif '正确' in col_lower and '答案' in col_lower:
                column_mapping[col] = 'correct_answer'
            elif '科目' in col_lower or 'subject' in col_lower:
                column_mapping[col] = 'subject'
            elif '错误类型' in col_lower or 'error' in col_lower:
                column_mapping[col] = 'error_type'
            elif '难度' in col_lower or 'difficulty' in col_lower:
                column_mapping[col] = 'difficulty_level'
            elif '知识点' in col_lower or 'knowledge' in col_lower:
                column_mapping[col] = 'knowledge_tags'
            elif '掌握程度' in col_lower or 'mastery' in col_lower:
                column_mapping[col] = 'mastery_level'
            elif '备注' in col_lower or 'note' in col_lower:
                column_mapping[col] = 'correction_notes'
            elif '日期' in col_lower or 'date' in col_lower:
                column_mapping[col] = 'last_review_date'
        
        # 重命名列
        if column_mapping:
            df = df.rename(columns=column_mapping)
        
        return df
    
    def _auto_classify_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """自动分类数据"""
        import re
        
        # 确保有必要的列
        if 'question_text' not in df.columns:
            return df
        
        for idx, row in df.iterrows():
            question = str(row.get('question_text', ''))
            
            # 自动识别科目
            if 'subject' not in df.columns or pd.isna(row.get('subject')):
                subject = self._detect_subject(question)
                df.at[idx, 'subject'] = subject
            
            # 自动识别知识点
            if 'knowledge_tags' not in df.columns or pd.isna(row.get('knowledge_tags')):
                tags = self._extract_knowledge_tags(question, row.get('subject', ''))
                df.at[idx, 'knowledge_tags'] = ','.join(tags) if tags else ''
            
            # 自动识别难度
            if 'difficulty_level' not in df.columns or pd.isna(row.get('difficulty_level')):
                difficulty = self._estimate_difficulty(question)
                df.at[idx, 'difficulty_level'] = difficulty
            
            # 自动设置错误类型（如果未设置）
            if 'error_type' not in df.columns or pd.isna(row.get('error_type')):
                df.at[idx, 'error_type'] = '待分析'
        
        return df
    
    def _detect_subject(self, text: str) -> str:
        """检测科目"""
        text_lower = text.lower()
        
        subject_keywords = {
            '高等数学': ['导数', '积分', '极限', '微分', '级数', '函数'],
            '线性代数': ['矩阵', '行列式', '向量', '特征值', '线性方程组'],
            '概率论': ['概率', '期望', '方差', '分布', '随机变量'],
            '大学物理': ['力', '运动', '电磁', '光', '热', '波'],
            '大学化学': ['化学式', '反应', '元素', '分子', '原子']
        }
        
        for subject, keywords in subject_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    return subject
        
        return '未知'
    
    def _extract_knowledge_tags(self, text: str, subject: str) -> List[str]:
        """提取知识点标签"""
        tags = []
        text_lower = text.lower()
        
        knowledge_map = {
            '高等数学': {
                '导数': ['导数', '求导', '微分', "f'", 'df/dx'],
                '积分': ['积分', '∫', '定积分', '不定积分'],
                '极限': ['极限', 'lim', '趋向', '收敛', '发散'],
                '微分方程': ['微分方程', "dy/dx", "y'"],
                '级数': ['级数', '泰勒', '傅里叶', '收敛半径']
            },
            '线性代数': {
                '矩阵': ['矩阵', '行列式', 'det', '转置', '逆矩阵'],
                '向量': ['向量', '线性相关', '线性无关', '基', '维数'],
                '特征值': ['特征值', '特征向量', 'λ', '对角化'],
                '线性方程组': ['方程组', '高斯消元', '解空间', '秩']
            }
        }
        
        if subject in knowledge_map:
            for knowledge, keywords in knowledge_map[subject].items():
                for keyword in keywords:
                    if keyword in text_lower:
                        tags.append(knowledge)
                        break
        
        return tags[:3]  # 最多返回3个标签
    
    def _estimate_difficulty(self, text: str) -> int:
        """估计难度"""
        text_lower = text.lower()
        
        # 根据关键词判断难度
        easy_keywords = ['简单', '基础', '基本', '求值', '计算']
        hard_keywords = ['证明', '推导', '复杂', '综合', '应用题']
        
        for keyword in easy_keywords:
            if keyword in text_lower:
                return 2
        
        for keyword in hard_keywords:
            if keyword in text_lower:
                return 4
        
        # 根据题目长度估计
        if len(text) > 200:
            return 4
        elif len(text) > 100:
            return 3
        else:
            return 2
    
    def _convert_to_standard_format(self, row: pd.Series) -> Dict[str, Any]:
        """转换为标准格式"""
        import time
        
        record = {}
        
        # 标准字段映射
        field_mapping = {
            'question_text': ('question_text', str, ''),
            'subject': ('subject', str, '未知'),
            'user_answer': ('user_answer', str, ''),
            'correct_answer': ('correct_answer', str, ''),
            'error_type': ('error_type', str, '待分析'),
            'error_subtype': ('error_subtype', str, ''),
            'error_details': ('error_details', str, ''),
            'correction_notes': ('correction_notes', str, ''),
            'difficulty_level': ('difficulty_level', self._parse_difficulty, 3),
            'knowledge_tags': ('knowledge_tags', self._parse_tags, []),
            'mastery_level': ('mastery_level', int, 0),
            'time_spent': ('time_spent', int, 0),
            'review_count': ('review_count', int, 0),
            'confidence_score': ('confidence_score', float, 0.0),
            'last_review_date': ('last_review_date', self._parse_date, time.strftime("%Y-%m-%d")),
            'source_type': ('source_type', str, '文件导入')
        }
        
        for field, (target_field, converter, default) in field_mapping.items():
            if field in row and not pd.isna(row[field]):
                try:
                    record[target_field] = converter(row[field])
                except:
                    record[target_field] = default
            else:
                record[target_field] = default
        
        # 确保必要字段
        record['is_understood'] = False
        record['priority_score'] = 5
        record['review_interval'] = 7
        
        return record
    
    def _parse_tags(self, value) -> List[str]:
        """解析标签"""
        if isinstance(value, str):
            # 处理逗号分隔的标签
            if ',' in value:
                return [tag.strip() for tag in value.split(',') if tag.strip()]
            # 处理JSON格式
            elif value.startswith('[') and value.endswith(']'):
                try:
                    return json.loads(value)
                except:
                    return [value]
            else:
                return [value]
        elif isinstance(value, list):
            return value
        else:
            return []
# 在 FileImporter 类中添加以下方法：

def _parse_difficulty(self, value) -> int:
    """解析难度"""
    if isinstance(value, (int, float)):
        return max(1, min(5, int(value)))
    elif isinstance(value, str):
        try:
            # 尝试从字符串中提取数字
            import re
            numbers = re.findall(r'\d+', value)
            if numbers:
                difficulty = int(numbers[0])
                return max(1, min(5, difficulty))
            
            # 根据文本判断难度
            text = value.lower()
            if '简单' in text or '基础' in text or 'easy' in text:
                return 1
            elif '中等' in text or '中等' in text or 'medium' in text:
                return 3
            elif '困难' in text or '难' in text or 'hard' in text:
                return 5
            else:
                return 3
        except:
            return 3
    else:
        return 3

def _parse_mastery(self, value) -> int:
    """解析掌握度"""
    if isinstance(value, (int, float)):
        return max(0, min(10, int(value)))
    elif isinstance(value, str):
        try:
            # 尝试从字符串中提取数字
            import re
            numbers = re.findall(r'\d+', value)
            if numbers:
                mastery = int(numbers[0])
                return max(0, min(10, mastery))
            
            # 根据文本判断
            text = value.lower()
            if '掌握' in text or '熟练' in text or '完全' in text:
                return 8
            elif '一般' in text or '中等' in text:
                return 5
            elif '不懂' in text or '不会' in text or '没掌握' in text:
                return 2
            else:
                return 5
        except:
            return 5
    else:
        return 5

def _parse_date(self, value):
    """解析日期"""
    if isinstance(value, str) and value.strip():
        # 尝试解析日期
        try:
            from datetime import datetime
            # 尝试常见格式
            formats = ['%Y-%m-%d', '%Y/%m/%d', '%d/%m/%Y', '%m/%d/%Y']
            for fmt in formats:
                try:
                    dt = datetime.strptime(value.strip(), fmt)
                    return dt.strftime('%Y-%m-%d')
                except:
                    continue
        except:
            pass
    # 使用当前日期
    import time
    return time.strftime("%Y-%m-%d")

def import_file_interactive():
    """交互式文件导入"""
    print("\n[📁 文件导入功能]")
    print("支持格式: CSV, Excel (.xls, .xlsx), JSON, TXT")
    
    file_path = input("请输入文件路径: ").strip()
    
    # 支持拖放文件
    file_path = file_path.strip('"').strip("'")
    
    if not os.path.exists(file_path):
        print(f"❌ 文件不存在: {file_path}")
        return
    
    print("\n导入选项:")
    print("1. 自动分类（推荐）")
    print("2. 原样导入")
    
    choice = input("请选择导入方式 (1-2): ").strip()
    auto_classify = (choice == "1")
    
    print("\n🔍 正在导入文件...")
    
    importer = FileImporter()
    result = importer.import_file(file_path, auto_classify)
    
    print("\n" + "═" * 60)
    print("📋 导入结果")
    print("═" * 60)
    
    if result.success:
        print(f"✅ {result.message}")
        print(f"📊 导入成功: {result.imported_count} 条")
        print(f"📊 跳过记录: {result.skipped_count} 条")
        
        if result.errors:
            print(f"\n⚠ 导入过程中有以下错误:")
            for error in result.errors[:5]:  # 只显示前5个错误
                print(f"  • {error}")
            if len(result.errors) > 5:
                print(f"  ... 还有 {len(result.errors) - 5} 个错误未显示")
    else:
        print(f"❌ {result.message}")
    
    print("═" * 60)
    
    # 询问是否查看数据
    if result.success and result.imported_count > 0:
        view_choice = input("\n是否查看导入的数据？ (y/n): ").strip().lower()
        if view_choice == 'y':
            from query_engine import QueryEngine
            try:
                engine = QueryEngine()
                print(f"\n📊 当前总记录数: {engine.get_record_count()}")
                
                # 显示最新导入的记录
                recent = engine.data[-min(5, len(engine.data)):]
                for i, record in enumerate(recent, 1):
                    print(f"\n{i}. ID: {record.get('question_id')}")
                    print(f"   题目: {record.get('question_text', '')[:60]}...")
                    print(f"   科目: {record.get('subject')}")
            except:
                print("⚠ 无法查询数据")

if __name__ == "__main__":
    import_file_interactive()