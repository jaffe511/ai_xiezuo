// AI Novel Generator Web 界面脚本

class NovelGenerator {
    constructor() {
        this.history = JSON.parse(localStorage.getItem('novel_gen_history') || '[]');
        this.init();
    }

    init() {
        this.bindEvents();
        this.renderHistory();
        this.loadLastGeneration();
    }

    bindEvents() {
        // 表单提交
        document.getElementById('generateForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.generateContent();
        });

        // 高级选项切换
        document.getElementById('toggleAdvanced').addEventListener('click', () => {
            const advancedFields = document.getElementById('advancedFields');
            const toggleBtn = document.getElementById('toggleAdvanced');
            
            if (advancedFields.style.display === 'none') {
                advancedFields.style.display = 'block';
                toggleBtn.textContent = '高级选项 ▲';
            } else {
                advancedFields.style.display = 'none';
                toggleBtn.textContent = '高级选项 ▼';
            }
        });

        // 清空按钮
        document.getElementById('clearBtn').addEventListener('click', () => {
            this.clearContent();
        });

        // 复制按钮
        document.getElementById('copyBtn').addEventListener('click', () => {
            this.copyContent();
        });

        // 下载按钮
        document.getElementById('downloadBtn').addEventListener('click', () => {
            this.downloadContent();
        });

        // 清空历史
        document.getElementById('clearHistory').addEventListener('click', () => {
            if (confirm('确定要清空所有历史记录吗？')) {
                this.clearHistory();
            }
        });
    }

    async generateContent() {
        const form = document.getElementById('generateForm');
        const generateBtn = document.getElementById('generateBtn');
        const loadingIndicator = document.getElementById('loadingIndicator');

        // 获取表单数据
        const formData = new FormData(form);
        const data = {
            mode: formData.get('mode'),
            prompt: formData.get('prompt'),
            style: formData.get('style') || null,
            characters: formData.get('characters') || null,
            background: formData.get('background') || null,
            chapters: formData.get('chapters') ? parseInt(formData.get('chapters')) : null
        };

        // 显示加载状态
        generateBtn.disabled = true;
        generateBtn.textContent = '⏳ 生成中...';
        loadingIndicator.style.display = 'flex';

        try {
            const response = await fetch('/api/generate', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(data)
            });

            const result = await response.json();

            if (result.success) {
                this.displayContent(result.content, result.mode);
                this.addToHistory(data, result);
                this.showToast('生成成功！', 'success');
            } else {
                throw new Error(result.error || '生成失败');
            }
        } catch (error) {
            console.error('生成错误:', error);
            this.showToast('生成失败: ' + error.message, 'error');
            this.displayError(error.message);
        } finally {
            // 恢复按钮状态
            generateBtn.disabled = false;
            generateBtn.textContent = '🚀 开始生成';
            loadingIndicator.style.display = 'none';
        }
    }

    displayContent(content, mode) {
        const resultContent = document.getElementById('resultContent');
        
        // 转换换行符为 HTML
        const htmlContent = this.formatContent(content);
        
        resultContent.innerHTML = `
            <div class="content-display">
                ${htmlContent}
            </div>
        `;

        // 保存到 localStorage
        localStorage.setItem('last_generation', JSON.stringify({
            content: content,
            mode: mode,
            timestamp: new Date().toISOString()
        }));
    }

    formatContent(content) {
        // 将 Markdown 格式转换为 HTML
        let html = content
            .replace(/\n\n/g, '</p><p>')
            .replace(/\n/g, '<br>')
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/\*(.*?)\*/g, '<em>$1</em>')
            .replace(/`(.*?)`/g, '<code>$1</code>')
            .replace(/^### (.*$)/gm, '<h3>$1</h3>')
            .replace(/^## (.*$)/gm, '<h2>$1</h2>')
            .replace(/^# (.*$)/gm, '<h1>$1</h1>');

        return `<p>${html}</p>`;
    }

    displayError(error) {
        const resultContent = document.getElementById('resultContent');
        resultContent.innerHTML = `
            <div class="error-message">
                <div class="error-icon">❌</div>
                <p class="error">${error}</p>
                <p class="error-hint">请检查网络连接或稍后重试</p>
            </div>
        `;
    }

    clearContent() {
        const resultContent = document.getElementById('resultContent');
        resultContent.innerHTML = `
            <div class="placeholder">
                <div class="placeholder-icon">✨</div>
                <p>生成的内容将在这里显示</p>
            </div>
        `;
        localStorage.removeItem('last_generation');
    }

    copyContent() {
        const resultContent = document.getElementById('resultContent');
        const text = resultContent.innerText;

        if (!text || text === '生成的内容将在这里显示') {
            this.showToast('没有可复制的内容', 'error');
            return;
        }

        navigator.clipboard.writeText(text).then(() => {
            this.showToast('内容已复制到剪贴板', 'success');
        }).catch(err => {
            this.showToast('复制失败', 'error');
        });
    }

    downloadContent() {
        const resultContent = document.getElementById('resultContent');
        const text = resultContent.innerText;

        if (!text || text === '生成的内容将在这里显示') {
            this.showToast('没有可下载的内容', 'error');
            return;
        }

        const blob = new Blob([text], { type: 'text/plain;charset=utf-8' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        
        const timestamp = new Date().toISOString().slice(0, 19).replace(/[:-]/g, '');
        a.href = url;
        a.download = `novel_gen_${timestamp}.txt`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);

        this.showToast('文件下载已开始', 'success');
    }

    addToHistory(requestData, result) {
        const historyItem = {
            id: Date.now(),
            mode: requestData.mode,
            prompt: requestData.prompt.substring(0, 100),
            content: result.content,
            timestamp: new Date().toISOString()
        };

        this.history.unshift(historyItem);
        
        // 限制历史记录数量
        if (this.history.length > 50) {
            this.history = this.history.slice(0, 50);
        }

        this.saveHistory();
        this.renderHistory();
    }

    saveHistory() {
        localStorage.setItem('novel_gen_history', JSON.stringify(this.history));
    }

    renderHistory() {
        const historyList = document.getElementById('historyList');
        
        if (this.history.length === 0) {
            historyList.innerHTML = '<div class="empty-history">暂无历史记录</div>';
            return;
        }

        historyList.innerHTML = this.history.map(item => `
            <div class="history-item" data-id="${item.id}">
                <div class="history-item-header">
                    <span class="history-mode">${this.getModeName(item.mode)}</span>
                    <span class="history-time">${this.formatTime(item.timestamp)}</span>
                </div>
                <div class="history-prompt">${item.prompt}</div>
            </div>
        `).join('');

        // 添加点击事件
        document.querySelectorAll('.history-item').forEach(item => {
            item.addEventListener('click', () => {
                const id = parseInt(item.dataset.id);
                this.loadHistoryItem(id);
            });
        });
    }

    getModeName(mode) {
        const modeNames = {
            'continue': '续写',
            'outline': '大纲',
            'custom': '自定义',
            'world-building': '世界观',
            'character': '角色',
            'plot': '情节'
        };
        return modeNames[mode] || mode;
    }

    formatTime(timestamp) {
        const date = new Date(timestamp);
        const now = new Date();
        const diff = now - date;

        if (diff < 60000) {
            return '刚刚';
        } else if (diff < 3600000) {
            return Math.floor(diff / 60000) + '分钟前';
        } else if (diff < 86400000) {
            return Math.floor(diff / 3600000) + '小时前';
        } else {
            return date.toLocaleDateString('zh-CN');
        }
    }

    loadHistoryItem(id) {
        const item = this.history.find(h => h.id === id);
        if (item) {
            this.displayContent(item.content, item.mode);
            document.getElementById('mode').value = item.mode;
            document.getElementById('prompt').value = item.prompt;
            this.showToast('历史记录已加载', 'success');
        }
    }

    clearHistory() {
        this.history = [];
        this.saveHistory();
        this.renderHistory();
        this.showToast('历史记录已清空', 'success');
    }

    loadLastGeneration() {
        const lastGeneration = localStorage.getItem('last_generation');
        if (lastGeneration) {
            try {
                const data = JSON.parse(lastGeneration);
                this.displayContent(data.content, data.mode);
            } catch (e) {
                console.error('加载上次生成内容失败:', e);
            }
        }
    }

    showToast(message, type = 'success') {
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.textContent = message;
        document.body.appendChild(toast);

        setTimeout(() => {
            toast.style.animation = 'slideIn 0.3s ease reverse';
            setTimeout(() => {
                document.body.removeChild(toast);
            }, 300);
        }, 3000);
    }
}

// 初始化应用
document.addEventListener('DOMContentLoaded', () => {
    new NovelGenerator();
});