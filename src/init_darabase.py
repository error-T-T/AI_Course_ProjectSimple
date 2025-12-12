#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据库初始化脚本
创建更详细的错题数据库结构
"""

import sqlite3
import json
import csv
from pathlib import Path
from datetime import datetime

class EnhancedDatabase:
    """增强版数据库"""
    
    def __init__(self, db_path: str = "data/wrong_questions.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(exist_ok=True)
        self.conn = None
        self.cursor = None
        self.init_database()
    
    def init_database(self):
        """初始化数据库表"""
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
        
        # 创建主表
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question_id INTEGER UNIQUE,
            subject TEXT NOT NULL,
            question_text TEXT NOT NULL,
            question_type TEXT,
            chapter TEXT,
            section TEXT,
            difficulty_level INTEGER CHECK (difficulty_level >= 1 AND difficulty_level <= 5),
            source_type TEXT,
            exam_date DATE,
            exam_name TEXT,
            time_spent INTEGER,
            original_score REAL,
            full_score REAL,
            importance_level INTEGER DEFAULT 3,
            tags TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        # 创建答案表
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS answers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question_id INTEGER,
            user_answer TEXT,
            correct_answer TEXT,
            error_type TEXT,
            error_subtype TEXT,
            error_details TEXT,
            correction_notes TEXT,
            is_understood BOOLEAN DEFAULT FALSE,
            understanding_level INTEGER DEFAULT 0,
            confidence_score REAL DEFAULT 0.0,
            FOREIGN KEY (question_id) REFERENCES questions (question_id) ON DELETE CASCADE
        )
        ''')
        
        # 创建知识点表
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS knowledge_points (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            category TEXT,
            description TEXT,
            importance INTEGER DEFAULT 3,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        # 创建题目-知识点关联表
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS question_knowledge (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question_id INTEGER,
            knowledge_id INTEGER,
            relevance_score INTEGER DEFAULT 3,
            FOREIGN KEY (question_id) REFERENCES questions (question_id) ON DELETE CASCADE,
            FOREIGN KEY (knowledge_id) REFERENCES knowledge_points (id) ON DELETE CASCADE,
            UNIQUE(question_id, knowledge_id)
        )
        ''')
        
        # 创建复习记录表
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS review_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question_id INTEGER,
            review_date DATE NOT NULL,
            mastery_level INTEGER CHECK (mastery_level >= 0 AND mastery_level <= 10),
            review_interval INTEGER DEFAULT 7,
            next_review_date DATE,
            review_count INTEGER DEFAULT 0,
            notes TEXT,
            FOREIGN KEY (question_id) REFERENCES questions (question_id) ON DELETE CASCADE
        )
        ''')
        
        # 创建统计分析表
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS statistics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date DATE UNIQUE NOT NULL,
            total_questions INTEGER DEFAULT 0,
            reviewed_count INTEGER DEFAULT 0,
            avg_mastery REAL DEFAULT 0.0,
            weak_knowledge_points TEXT,
            strong_knowledge_points TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        # 创建索引
        self.cursor.execute('CREATE INDEX IF NOT EXISTS idx_questions_subject ON questions (subject)')
        self.cursor.execute('CREATE INDEX IF NOT EXISTS idx_questions_difficulty ON questions (difficulty_level)')
        self.cursor.execute('CREATE INDEX IF NOT EXISTS idx_review_records_date ON review_records (review_date)')
        self.cursor.execute('CREATE INDEX IF NOT EXISTS idx_knowledge_name ON knowledge_points (name)')
        
        self.conn.commit()
        print(f"✅ 数据库已初始化: {self.db_path}")
    
    def import_from_csv(self, csv_path: str):
        """从CSV导入数据"""
        csv_path = Path(csv_path)
        if not csv_path.exists():
            print(f"❌ CSV文件不存在: {csv_path}")
            return False
        
        try:
            with open(csv_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                records = list(reader)
            
            print(f"📄 从CSV导入 {len(records)} 条记录")
            
            for record in records:
                self.add_question(record)
            
            print(f"✅ CSV数据导入完成")
            return True
            
        except Exception as e:
            print(f"❌ 导入失败: {e}")
            return False
    
    def add_question(self, question_data: dict):
        """添加题目"""
        try:
            # 插入到questions表
            self.cursor.execute('''
            INSERT OR REPLACE INTO questions 
            (question_id, subject, question_text, difficulty_level, source_type, exam_date, tags)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                question_data.get('question_id'),
                question_data.get('subject', '未知'),
                question_data.get('question_text', ''),
                question_data.get('difficulty_level', 3),
                question_data.get('source_type', '导入'),
                question_data.get('exam_date', datetime.now().date().isoformat()),
                json.dumps(question_data.get('tags', []), ensure_ascii=False)
            ))
            
            question_id = question_data.get('question_id')
            
            # 插入到answers表
            self.cursor.execute('''
            INSERT OR REPLACE INTO answers 
            (question_id, user_answer, correct_answer, error_type, error_details)
            VALUES (?, ?, ?, ?, ?)
            ''', (
                question_id,
                question_data.get('user_answer', ''),
                question_data.get('correct_answer', ''),
                question_data.get('error_type', '未知'),
                question_data.get('error_details', '')
            ))
            
            # 处理知识点
            knowledge_tags = question_data.get('knowledge_tags', [])
            if isinstance(knowledge_tags, str):
                knowledge_tags = json.loads(knowledge_tags)
            
            for tag in knowledge_tags:
                # 添加到知识点表
                self.cursor.execute('''
                INSERT OR IGNORE INTO knowledge_points (name) VALUES (?)
                ''', (tag,))
                
                # 获取知识点ID
                self.cursor.execute('SELECT id FROM knowledge_points WHERE name = ?', (tag,))
                knowledge_id = self.cursor.fetchone()[0]
                
                # 建立关联
                self.cursor.execute('''
                INSERT OR REPLACE INTO question_knowledge (question_id, knowledge_id) VALUES (?, ?)
                ''', (question_id, knowledge_id))
            
            # 添加初始复习记录
            self.cursor.execute('''
            INSERT INTO review_records (question_id, review_date, mastery_level)
            VALUES (?, ?, ?)
            ''', (
                question_id,
                question_data.get('last_review_date', datetime.now().date().isoformat()),
                question_data.get('mastery_level', 0)
            ))
            
            self.conn.commit()
            return True
            
        except Exception as e:
            print(f"❌ 添加题目失败: {e}")
            return False
    
    def get_statistics(self) -> dict:
        """获取统计信息"""
        try:
            # 总题数
            self.cursor.execute('SELECT COUNT(*) FROM questions')
            total_questions = self.cursor.fetchone()[0]
            
            # 已掌握题数
            self.cursor.execute('''
            SELECT COUNT(DISTINCT q.question_id) 
            FROM questions q
            JOIN review_records rr ON q.question_id = rr.question_id
            WHERE rr.mastery_level >= 7
            ''')
            mastered_questions = self.cursor.fetchone()[0]
            
            # 平均掌握度
            self.cursor.execute('SELECT AVG(mastery_level) FROM review_records WHERE review_date = (SELECT MAX(review_date) FROM review_records)')
            avg_mastery = self.cursor.fetchone()[0] or 0
            
            # 科目分布
            self.cursor.execute('SELECT subject, COUNT(*) FROM questions GROUP BY subject')
            subject_dist = dict(self.cursor.fetchall())
            
            # 错误类型分布
            self.cursor.execute('SELECT error_type, COUNT(*) FROM answers GROUP BY error_type')
            error_dist = dict(self.cursor.fetchall())
            
            # 知识点统计
            self.cursor.execute('''
            SELECT kp.name, COUNT(qk.question_id) as question_count
            FROM knowledge_points kp
            LEFT JOIN question_knowledge qk ON kp.id = qk.knowledge_id
            GROUP BY kp.id
            ORDER BY question_count DESC
            LIMIT 10
            ''')
            knowledge_stats = dict(self.cursor.fetchall())
            
            return {
                'total_questions': total_questions,
                'mastered_questions': mastered_questions,
                'avg_mastery': round(avg_mastery, 1),
                'subject_distribution': subject_dist,
                'error_type_distribution': error_dist,
                'knowledge_distribution': knowledge_stats
            }
            
        except Exception as e:
            print(f"❌ 获取统计失败: {e}")
            return {}
    
    def export_to_csv(self, output_path: str = "data/export.csv"):
        """导出数据到CSV"""
        try:
            # 查询完整数据
            self.cursor.execute('''
            SELECT 
                q.question_id,
                q.subject,
                q.question_text,
                q.difficulty_level,
                q.exam_date,
                a.user_answer,
                a.correct_answer,
                a.error_type,
                a.error_details,
                GROUP_CONCAT(kp.name) as knowledge_tags,
                MAX(rr.mastery_level) as mastery_level,
                MAX(rr.review_date) as last_review_date
            FROM questions q
            LEFT JOIN answers a ON q.question_id = a.question_id
            LEFT JOIN question_knowledge qk ON q.question_id = qk.question_id
            LEFT JOIN knowledge_points kp ON qk.knowledge_id = kp.id
            LEFT JOIN review_records rr ON q.question_id = rr.question_id
            GROUP BY q.question_id
            ORDER BY q.question_id
            ''')
            
            rows = self.cursor.fetchall()
            columns = [desc[0] for desc in self.cursor.description]
            
            with open(output_path, 'w', encoding='utf-8', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(columns)
                writer.writerows(rows)
            
            print(f"✅ 数据已导出到: {output_path} ({len(rows)} 条记录)")
            return True
            
        except Exception as e:
            print(f"❌ 导出失败: {e}")
            return False
    
    def close(self):
        """关闭数据库连接"""
        if self.conn:
            self.conn.close()
            print("✅ 数据库连接已关闭")

def main():
    """主函数"""
    print("🧪 增强版数据库测试")
    
    db = EnhancedDatabase()
    
    # 测试数据
    test_question = {
        'question_id': 1001,
        'subject': '高等数学',
        'question_text': '求函数 $f(x) = x^2$ 的导数',
        'user_answer': '$f(x) = 2x$',
        'correct_answer': '$f\'(x) = 2x$',
        'error_type': '符号错误',
        'error_details': '忘记了导数符号',
        'knowledge_tags': ['导数', '微分'],
        'difficulty_level': 2,
        'mastery_level': 3,
        'last_review_date': '2024-01-15'
    }
    
    # 添加测试数据
    print("\n1. 添加测试题目...")
    db.add_question(test_question)
    
    # 获取统计
    print("\n2. 获取统计信息...")
    stats = db.get_statistics()
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    
    # 导出数据
    print("\n3. 导出数据到CSV...")
    db.export_to_csv()
    
    db.close()
    
    print("\n✅ 数据库测试完成")

if __name__ == "__main__":
    main()