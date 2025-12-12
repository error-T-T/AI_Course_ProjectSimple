// 数学错题分析系统 - JavaScript文件

// 全局工具函数
const MathAnalyzer = {
    // 初始化MathJax
    initMathJax: function() {
        if (window.MathJax) {
            MathJax.typesetPromise();
        }
    },
    
    // 格式化日期
    formatDate: function(dateString) {
        if (!dateString) return '未知';
        try {
            const date = new Date(dateString);
            return date.toLocaleDateString('zh-CN', {
                year: 'numeric',
                month: '2-digit',
                day: '2-digit'
            });
        } catch (e) {
            return dateString;
        }
    },
    
    // 获取掌握度颜色类
    getMasteryClass: function(mastery) {
        if (mastery >= 7) return 'success';
        if (mastery >= 5) return 'warning';
        return 'danger';
    },
    
    // 获取难度颜色类
    getDifficultyClass: function(difficulty) {
        const classes = ['success', 'info', 'warning', 'orange', 'danger'];
        const index = Math.min(Math.max(1, difficulty), 5) - 1;
        return classes[index] || 'secondary';
    },
    
    // 显示Toast消息
    showToast: function(message, type = 'info') {
        // 创建Toast容器（如果不存在）
        let toastContainer = document.getElementById('toastContainer');
        if (!toastContainer) {
            toastContainer = document.createElement('div');
            toastContainer.id = 'toastContainer';
            toastContainer.className = 'position-fixed top-0 end-0 p-3';
            toastContainer.style.zIndex = '1050';
            document.body.appendChild(toastContainer);
        }
        
        // 创建Toast
        const toastId = 'toast-' + Date.now();
        const toast = document.createElement('div');
        toast.id = toastId;
        toast.className = `toast align-items-center text-bg-${type} border-0`;
        toast.setAttribute('role', 'alert');
        toast.innerHTML = `
            <div class="d-flex">
                <div class="toast-body">
                    ${message}
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        `;
        
        toastContainer.appendChild(toast);
        
        // 显示Toast
        const bsToast = new bootstrap.Toast(toast, {
            autohide: true,
            delay: 3000
        });
        bsToast.show();
        
        // 移除Toast元素
        toast.addEventListener('hidden.bs.toast', function() {
            toast.remove();
        });
    },
    
    // 显示确认对话框
    showConfirm: function(message, callback) {
        if (confirm(message)) {
            if (typeof callback === 'function') {
                callback();
            }
        }
    },
    
    // 加载数据
    loadData: async function(url, options = {}) {
        try {
            const response = await fetch(url, options);
            if (!response.ok) {
                throw new Error(`HTTP错误 ${response.status}: ${response.statusText}`);
            }
            return await response.json();
        } catch (error) {
            console.error('数据加载失败:', error);
            this.showToast(`数据加载失败: ${error.message}`, 'danger');
            throw error;
        }
    },
    
    // 导出数据
    exportData: async function(format = 'csv') {
        try {
            const data = {
                format: format
            };
            
            const result = await this.loadData('/api/export', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data)
            });
            
            if (result.success) {
                this.showToast(`导出成功！共导出 ${result.count} 条记录`, 'success');
                
                // 创建下载链接
                const downloadLink = document.createElement('a');
                downloadLink.href = `/exports/${result.filename}`;
                downloadLink.download = result.filename;
                downloadLink.style.display = 'none';
                document.body.appendChild(downloadLink);
                downloadLink.click();
                document.body.removeChild(downloadLink);
            } else {
                this.showToast(`导出失败: ${result.error}`, 'danger');
            }
        } catch (error) {
            this.showToast(`导出失败: ${error.message}`, 'danger');
        }
    },
    
    // 复制到剪贴板
    copyToClipboard: function(text) {
        navigator.clipboard.writeText(text).then(() => {
            this.showToast('已复制到剪贴板', 'success');
        }).catch(err => {
            console.error('复制失败:', err);
            this.showToast('复制失败', 'danger');
        });
    }
};

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    // 初始化MathJax
    MathAnalyzer.initMathJax();
    
    // 全局事件监听
    document.addEventListener('click', function(e) {
        // 复制数学公式
        if (e.target.closest('.math-formula')) {
            const formula = e.target.closest('.math-formula').textContent.trim();
            if (e.ctrlKey && e.shiftKey) {
                e.preventDefault();
                MathAnalyzer.copyToClipboard(formula);
            }
        }
        
        // 导出按钮
        if (e.target.closest('[data-action="export"]')) {
            e.preventDefault();
            const format = e.target.closest('[data-action="export"]').dataset.format || 'csv';
            MathAnalyzer.exportData(format);
        }
    });
    
    // 添加键盘快捷键
    document.addEventListener('keydown', function(e) {
        // Ctrl+E 导出数据
        if (e.ctrlKey && e.key === 'e') {
            e.preventDefault();
            MathAnalyzer.exportData();
        }
        
        // Ctrl+R 刷新页面
        if (e.ctrlKey && e.key === 'r') {
            e.preventDefault();
            window.location.reload();
        }
        
        // Ctrl+H 返回首页
        if (e.ctrlKey && e.key === 'h') {
            e.preventDefault();
            window.location.href = '/';
        }
    });
    
    // 打印页面的提示
    window.addEventListener('beforeprint', function() {
        MathAnalyzer.showToast('正在准备打印...', 'info');
    });
    
    window.addEventListener('afterprint', function() {
        MathAnalyzer.showToast('打印完成', 'success');
    });
});

// 添加到app.js文件的末尾
window.AILoader = {
    show: function(message = 'AI正在处理中...') {
        const loader = document.getElementById('globalLoading');
        const messageEl = document.getElementById('loadingMessage');
        if (loader && messageEl) {
            messageEl.textContent = message;
            loader.style.display = 'flex';
        }
    },
    
    hide: function() {
        const loader = document.getElementById('globalLoading');
        if (loader) {
            loader.style.display = 'none';
        }
    },
    
    showToast: function(message, type = 'info') {
        const toast = document.createElement('div');
        toast.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
        toast.style.top = '20px';
        toast.style.right = '20px';
        toast.style.zIndex = '10000';
        toast.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        
        document.body.appendChild(toast);
        
        // 3秒后自动移除
        setTimeout(() => {
            toast.remove();
        }, 3000);
    }
};

// 暴露全局对象
window.MathAnalyzer = MathAnalyzer;

console.log('数学错题分析系统 - JavaScript已加载');