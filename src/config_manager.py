#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置文件管理器
统一管理所有配置信息
"""

import os
import json
import sys
from pathlib import Path
from typing import Dict, Any, Optional

class ConfigManager:
    """配置管理器"""
    
    def __init__(self, config_file: str = None):
        """
        初始化配置管理器
        
        Args:
            config_file: 配置文件路径，None则自动查找
        """
        if config_file is None:
            # 尝试在多个位置查找配置文件
            possible_paths = [
                Path("config.json"),  # 当前目录
                Path(__file__).parent.parent / "config.json",  # 项目根目录
                Path("src/config.json"),  # src目录
            ]
            
            for path in possible_paths:
                if path.exists():
                    self.config_file = path
                    if self.get("system.debug_mode", False):
                        print(f"📄 找到配置文件: {self.config_file}")
                    break
            else:
                # 如果都没找到，使用当前目录
                self.config_file = Path("config.json")
                if self.get("system.debug_mode", False):
                    print(f"⚠ 未找到配置文件，将创建: {self.config_file}")
        else:
            self.config_file = Path(config_file)
            
        self.config = {}  # 先初始化为空字典
        self.config = self._load_config()
        
        # 确保必要的目录存在
        self._ensure_directories()
    
    def _load_config(self) -> Dict[str, Any]:
        """加载配置文件"""
        default_config = {
            "api_keys": {
                "zhipuai": "",
                "deepseek": "",
                "openai": ""
            },
            "ollama_settings": {
                "base_url": "http://localhost:11434",
                "default_model": "qwen2.5:7b",
                "timeout": 60
            },
            "baidu_ocr": {
                "api_key": "",
                "secret_key": ""
            },
            "paths": {
                "data_dir": "data",
                "processed_images": "processed_images",
                "reports": "reports",
                "visualizations": "visualizations",
                "exports": "exports"
            },
            "ocr_settings": {
                "language": "chi_sim+eng",
                "preprocess": True,
                "confidence_threshold": 0.6,
                "save_processed_images": True
            },
            "llm_settings": {
                "default_service": "auto",
                "temperature": 0.3,
                "max_tokens": 1000,
                "timeout": 30
            },
            "system": {
                "debug_mode": False,
                "auto_backup": True,
                "backup_interval_days": 7,
                "max_log_files": 10
            },
            "analysis": {
                "weak_point_threshold": 5,
                "review_reminder_days": 3,
                "auto_generate_report": True
            }
        }
        
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                
                # 合并配置（新的配置字段会使用默认值）
                self._merge_configs(default_config, loaded_config)
                if default_config.get("system", {}).get("debug_mode", False):
                    print(f"✅ 配置文件加载成功: {self.config_file}")
            else:
                # 如果配置文件不存在，创建默认配置
                if default_config.get("system", {}).get("debug_mode", False):
                    print(f"⚠ 配置文件不存在，创建默认配置: {self.config_file}")
                self.save_config(default_config)
                
        except json.JSONDecodeError as e:
            print(f"❌ 配置文件格式错误: {e}")
            print("💡 使用默认配置")
        except Exception as e:
            print(f"❌ 加载配置文件失败: {e}")
            print("💡 使用默认配置")
        
        return default_config
    
    def _merge_configs(self, default: Dict[str, Any], loaded: Dict[str, Any]) -> None:
        """合并配置（深度合并）"""
        for key, value in loaded.items():
            if key in default:
                if isinstance(value, dict) and isinstance(default[key], dict):
                    self._merge_configs(default[key], value)
                else:
                    default[key] = value
            else:
                # 如果loaded中有default中没有的key，也添加到config中
                default[key] = value
    
    def _ensure_directories(self) -> None:
        """确保必要的目录存在"""
        paths = self.config.get("paths", {})
        
        for key, path in paths.items():
            if key.endswith("_dir") or key.endswith("s"):  # 只处理目录
                full_path = Path(path)
                if not full_path.is_absolute():
                    full_path = self.config_file.parent / path
                
                full_path.mkdir(parents=True, exist_ok=True)
                if self.config.get("system", {}).get("debug_mode", False):
                    print(f"📁 确保目录存在: {full_path}")
    
    def save_config(self, config: Optional[Dict[str, Any]] = None) -> bool:
        """
        保存配置文件
        
        Args:
            config: 要保存的配置，None表示保存当前配置
            
        Returns:
            是否保存成功
        """
        try:
            if config is None:
                config = self.config
            
            # 确保配置文件所在目录存在
            self.config_file.parent.mkdir(parents=True, exist_ok=True)
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            
            print(f"✅ 配置文件已保存: {self.config_file}")
            return True
            
        except Exception as e:
            print(f"❌ 保存配置文件失败: {e}")
            return False
    
    def get(self, key_path: str, default: Any = None) -> Any:
        """
        获取配置值（支持点号分隔的路径）
        
        Args:
            key_path: 配置路径，如 "api_keys.zhipuai"
            default: 默认值
            
        Returns:
            配置值或默认值
        """
        try:
            keys = key_path.split('.')
            value = self.config
            
            for key in keys:
                if isinstance(value, dict):
                    value = value.get(key)
                else:
                    return default
            
            return value if value is not None else default
            
        except (KeyError, AttributeError):
            return default
    
    def set(self, key_path: str, value: Any) -> bool:
        """
        设置配置值（支持点号分隔的路径）
        
        Args:
            key_path: 配置路径
            value: 配置值
            
        Returns:
            是否设置成功
        """
        try:
            keys = key_path.split('.')
            config_dict = self.config
            
            # 遍历到倒数第二个键
            for key in keys[:-1]:
                if key not in config_dict:
                    config_dict[key] = {}
                config_dict = config_dict[key]
            
            # 设置最后一个键的值
            config_dict[keys[-1]] = value
            
            # 保存配置
            return self.save_config()
            
        except Exception as e:
            print(f"❌ 设置配置失败: {e}")
            return False
    
    def get_api_key(self, service: str) -> str:
        """
        获取API密钥
        
        Args:
            service: 服务名称，如 "zhipuai", "deepseek"
            
        Returns:
            API密钥
        """
        # 尝试从环境变量获取（优先级更高）
        env_key = f"{service.upper()}_API_KEY"
        if env_key in os.environ:
            return os.environ[env_key]
        
        # 从配置文件获取
        if service == "deepseek":
            # 尝试从两个位置获取DeepSeek API密钥
            key = self.get(f"api_keys.{service}", "")
            if not key:
                key = self.get("deepseek_api_key", "")
            return key
        else:
            return self.get(f"api_keys.{service}", "")
    
    def get_path(self, path_key: str, absolute: bool = True) -> Path:
        """
        获取路径
        
        Args:
            path_key: 路径键名
            absolute: 是否返回绝对路径
            
        Returns:
            路径对象
        """
        relative_path = self.get(f"paths.{path_key}", "")
        if not relative_path:
            raise ValueError(f"未找到路径配置: {path_key}")
        
        if absolute and not Path(relative_path).is_absolute():
            return self.config_file.parent / relative_path
        else:
            return Path(relative_path)
    
    def show_config(self, hide_sensitive: bool = True) -> None:
        """显示当前配置"""
        print("\n" + "═" * 60)
        print("当前系统配置")
        print("═" * 60)
        
        def print_dict(data: Dict[str, Any], indent: int = 0):
            for key, value in data.items():
                prefix = "  " * indent
                
                if isinstance(value, dict):
                    print(f"{prefix}{key}:")
                    print_dict(value, indent + 1)
                else:
                    # 隐藏敏感信息
                    if hide_sensitive and any(s in key.lower() for s in ['key', 'secret', 'token', 'password']):
                        if value and isinstance(value, str) and len(str(value)) > 0:
                            value_str = str(value)
                            masked = '*' * 8 + value_str[-4:] if len(value_str) > 4 else '****'
                            print(f"{prefix}{key}: {masked}")
                        else:
                            print(f"{prefix}{key}: (未设置)")
                    else:
                        print(f"{prefix}{key}: {value}")
        
        print_dict(self.config)
        print("═" * 60)
    
    def show_config_simple(self) -> None:
        """显示简化的配置信息"""
        print("\n" + "═" * 60)
        print("系统配置概览")
        print("═" * 60)
        
        # API密钥状态
        api_keys = self.config.get("api_keys", {})
        print("🔑 API密钥状态:")
        for service, key in api_keys.items():
            status = "✅ 已设置" if key and len(key) > 10 else "❌ 未设置"
            masked_key = "*" * 8 + key[-4:] if key and len(key) > 4 else ""
            print(f"  {service}: {status} {masked_key}")
        
        # Ollama配置
        ollama_settings = self.config.get("ollama_settings", {})
        print(f"\n💻 Ollama配置:")
        print(f"  地址: {ollama_settings.get('base_url', '未设置')}")
        print(f"  默认模型: {ollama_settings.get('default_model', '未设置')}")
        
        # 路径配置
        paths = self.config.get("paths", {})
        print(f"\n📁 路径配置:")
        for key, path in paths.items():
            print(f"  {key}: {path}")
        
        # 系统设置
        system = self.config.get("system", {})
        print(f"\n⚙️ 系统设置:")
        print(f"  调试模式: {'✅ 开启' if system.get('debug_mode', False) else '❌ 关闭'}")
        
        print("═" * 60)

# 创建全局配置管理器实例
config_manager = ConfigManager()

# 便捷访问函数
def get_config() -> Dict[str, Any]:
    """获取整个配置"""
    return config_manager.config

def get(key_path: str, default: Any = None) -> Any:
    """获取配置值"""
    return config_manager.get(key_path, default)

def get_api_key(service: str) -> str:
    """获取API密钥"""
    return config_manager.get_api_key(service)

def get_path(path_key: str, absolute: bool = True) -> Path:
    """获取路径"""
    return config_manager.get_path(path_key, absolute)

def update_config(new_config: Dict[str, Any]) -> bool:
    """更新配置"""
    config_manager._merge_configs(config_manager.config, new_config)
    return config_manager.save_config()

if __name__ == "__main__":
    # 测试配置管理器
    print("🧪 测试配置管理器...")
    
    # 显示当前配置
    config_manager.show_config()
    
    # 显示简化配置
    config_manager.show_config_simple()
    
    # 测试获取配置
    print(f"\n测试获取配置:")
    print(f"  OCR语言: {get('ocr_settings.language')}")
    print(f"  调试模式: {get('system.debug_mode')}")
    
    # 测试路径获取
    try:
        data_path = get_path("data_dir")
        print(f"  数据目录: {data_path}")
    except ValueError as e:
        print(f"  错误: {e}")
    
    print("\n✅ 配置管理器测试完成")