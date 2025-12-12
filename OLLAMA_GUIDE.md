# Ollama 使用指南

## 🚀 快速开始

### 1. 安装Ollama
访问 https://ollama.com/ 下载并安装Ollama。

### 2. 启动Ollama服务
安装后，Ollama会自动在后台运行。可以通过以下命令检查：

ollama serve

### 3. 下载数学相关的模型
推荐下载以下模型（选择1-2个即可）：

# 轻量级模型（推荐）
ollama pull qwen2.5:7b

# 中型模型
ollama pull qwen2.5:14b

# 专门用于代码/数学的模型
ollama pull deepseek-coder:6.7b

### 4. 查看已安装的模型
ollama list

📦 推荐模型
模型名称	             大小	        特点	                    推荐指数
qwen2.5:7b	            4.5GB	    中文优化，数学能力强	     ⭐⭐⭐⭐⭐
qwen2.5:14b	            8.2GB	    更强的推理能力	             ⭐⭐⭐⭐
llama3.2:3b	            2.0GB	    轻量快速	                 ⭐⭐⭐
deepseek-coder:6.7b	    3.8GB	    代码和数学能力强	          ⭐⭐⭐⭐

🔧 系统集成
自动检测
本系统会自动检测Ollama是否可用：

检查 http://localhost:11434 是否可访问

列出可用的模型

选择最适合的模型

手动配置
如果Ollama运行在其他地址，可以在 config.json 中修改：

"ollama_settings": {
  "base_url": "http://localhost:11434",
  "default_model": "qwen2.5:7b"
}

🛠️ 故障排除
问题1：连接失败
❌ 无法连接到Ollama，请确保已安装并运行Ollama

解决方案：
检查Ollama是否正在运行
运行 ollama serve 启动服务
在浏览器中访问 http://localhost:11434/api/tags 测试


问题2：没有可用模型
⚠ Ollama可用但没有模型

解决方案
# 下载推荐模型
ollama pull qwen2.5:7b

问题3：内存不足

解决方案：
1. 使用更小的模型（如 llama3.2:3b）
2. 关闭其他占用内存的程序
3. 增加虚拟内存


📊 性能优化
1. 选择合适的模型
    4GB内存以下：使用 llama3.2:3b
    8GB内存：使用 qwen2.5:7b
    16GB内存以上：使用 qwen2.5:14b

2. 调整超时时间
在 config.json 中增加超时时间：
    "ollama_settings": {
      "timeout": 120
    }

3. 批量处理
避免同时处理多个分析任务。


🎯 使用技巧
1. 离线使用
下载模型后即可完全离线使用
无需网络连接
保护隐私，数据不上传

2. 多模型切换
系统支持在多个模型间切换，选择最适合的模型。

3. 模型更新
定期更新模型以获得更好的效果：
ollama pull qwen2.5:7b


🔍 高级功能
1. 自定义提示词
可以修改 ollama_manager.py 中的提示词模板。

2. 调整参数
修改生成参数（温度、最大长度等）：
    "options": {
      "temperature": 0.3,  # 降低温度获得更稳定的输出
      "num_predict": 1000  # 控制生成长度
    }

3. 模型融合
可以结合多个模型的输出获得更好的结果。


📈 测试方法
1. 测试连接
运行测试脚本：
python ollama_manager.py

2. 测试性能
使用示例数据进行测试：
python test_ollama.py


🤝 社区支持
Ollama官方文档：https://ollama.com/
模型仓库：https://ollama.com/library
GitHub Issues：报告问题

提示： 第一次使用建议先下载 qwen2.5:7b 模型，平衡性能和效果。