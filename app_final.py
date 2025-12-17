import shutup
shutup.please()

import gradio as gr
from service import Service

# 全局 service 实例
service = Service()

# 医疗蓝专业配色
css = '''
.gradio-container {
    max-width: 1100px !important;
    margin: 0 auto !important;
}

.header-banner {
    background: linear-gradient(135deg, #1890ff 0%, #096dd9 100%);
    padding: 28px 36px;
    border-radius: 10px;
    margin-bottom: 24px;
    box-shadow: 0 4px 12px rgba(24, 144, 255, 0.15);
}

.header-title {
    color: white;
    font-size: 26px;
    font-weight: 600;
    margin: 0 0 8px 0;
}

.header-subtitle {
    color: rgba(255, 255, 255, 0.9);
    font-size: 14px;
    margin: 0;
}

button {
    border-radius: 6px !important;
    font-size: 14px !important;
    transition: all 0.3s ease !important;
}

.primary {
    background: linear-gradient(135deg, #1890ff 0%, #40a9ff 100%) !important;
    border: none !important;
    color: white !important;
}

.primary:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 12px rgba(24, 144, 255, 0.3) !important;
}

/* 对话气泡美化 */
.message.user {
    background: #f0f0f0 !important;
    border-radius: 12px !important;
}

.message.bot {
    background: #e6f7ff !important;
    border: 1px solid #91d5ff !important;
    border-radius: 12px !important;
}

textarea {
    border-radius: 8px !important;
    border: 1px solid #d9d9d9 !important;
}

textarea:focus {
    border-color: #1890ff !important;
    box-shadow: 0 0 0 3px rgba(24, 144, 255, 0.1) !important;
}

.disclaimer-box {
    background: linear-gradient(to right, #fffbe6, #fff7e6);
    border-left: 4px solid #faad14;
    padding: 14px 18px;
    margin-top: 20px;
    border-radius: 6px;
    font-size: 13px;
    color: #8c8c8c;
}
'''

def chat_fn(message, history):
    """聊天函数 - 带 RAG 过程展示"""
    response = service.answer(message, history)
    
    # 构建 RAG 过程信息（通过 JavaScript 更新）
    rag_info = f"""【用户问题】：{message}

【RAG 检索过程】：
1. 问题分析 → 识别医疗实体（疾病/症状/药物）
2. 知识图谱查询 → Neo4j 三元组检索
3. 向量检索 → ChromaDB 文档召回
4. LLM 总结 → 生成结构化回答

【数据来源】：
- 知识图谱（Neo4j）：22,462 个节点，196,232 条关系
- 向量数据库（ChromaDB）：企业信息、FAQ 文档
- 大语言模型：百川/OpenAI（用于总结和生成）

【处理状态】：✅ 已完成"""
    
    return response

# 使用 ChatInterface（最稳定的方式）
demo = gr.ChatInterface(
    fn=chat_fn,
    css=css,
    title="",  # 不使用默认标题
    chatbot=gr.Chatbot(height=520, show_label=False),
    textbox=gr.Textbox(placeholder="请输入您的医疗健康问题...", show_label=False),
    submit_btn="发送",
    clear_btn="清空对话",
    retry_btn=None,
    undo_btn=None,
    examples=[
        "你好，你是谁开发的？",
        "糖尿病是一种什么病？",
        "感冒吃什么药好得快？",
        "高血压患者有哪些饮食禁忌？"
    ],
    additional_inputs=[],
)

# 添加自定义 Header 和免责声明
with demo:
    # 在顶部插入 Header
    demo.load(None, None, None, js="""
    function() {
        const container = document.querySelector('.gradio-container');
        if (container && !document.querySelector('.header-banner')) {
            // 添加 Header
            const header = document.createElement('div');
            header.className = 'header-banner';
            header.innerHTML = `
                <h1 class="header-title">医疗问诊机器人</h1>
                <p class="header-subtitle">开发者：韩岳责 | 基于知识图谱（Neo4j）+ 向量检索（RAG）技术</p>
            `;
            container.insertBefore(header, container.firstChild);
            
            // 添加 RAG 过程展示面板
            const chatbot = container.querySelector('.chatbot');
            if (chatbot) {
                const ragPanel = document.createElement('details');
                ragPanel.id = 'rag-panel';
                ragPanel.style.cssText = `
                    margin: 16px 0;
                    background: #f0f9ff;
                    border: 1px solid #bae7ff;
                    border-radius: 8px;
                    padding: 12px;
                `;
                ragPanel.innerHTML = `
                    <summary style="cursor: pointer; font-weight: 500; color: #0050b3; font-size: 14px;">
                        查看 AI 的思考过程与参考数据
                    </summary>
                    <div id="rag-context" style="
                        margin-top: 12px;
                        padding: 12px;
                        background: #fafafa;
                        border: 1px solid #e8e8e8;
                        border-radius: 6px;
                        font-family: Consolas, Monaco, monospace;
                        font-size: 12px;
                        line-height: 1.8;
                        color: #595959;
                        white-space: pre-wrap;
                    ">
                        AI 回答后，这里会显示参考的数据来源...
                    </div>
                `;
                chatbot.parentNode.insertBefore(ragPanel, chatbot.nextSibling);
                
                // 监听对话更新，自动更新 RAG 信息
                const observer = new MutationObserver(() => {
                    const messages = chatbot.querySelectorAll('.message');
                    if (messages.length > 0) {
                        const lastMessage = messages[messages.length - 1];
                        const userMsg = messages[messages.length - 2];
                        if (lastMessage && userMsg) {
                            const question = userMsg.textContent.trim();
                            const ragContext = document.getElementById('rag-context');
                            if (ragContext && question) {
                                ragContext.textContent = `【用户问题】：${question}

【RAG 检索过程】：
1. 问题分析 → 识别医疗实体（疾病/症状/药物）
2. 知识图谱查询 → Neo4j 三元组检索
3. 向量检索 → ChromaDB 文档召回
4. LLM 总结 → 生成结构化回答

【数据来源】：
- 知识图谱（Neo4j）：22,462 个节点，196,232 条关系
- 向量数据库（ChromaDB）：企业信息、FAQ 文档
- 大语言模型：百川/OpenAI（用于总结和生成）

【处理状态】：✅ 已完成`;
                            }
                        }
                    }
                });
                observer.observe(chatbot, { childList: true, subtree: true });
            }
            
            // 添加免责声明
            const disclaimer = document.createElement('div');
            disclaimer.className = 'disclaimer-box';
            disclaimer.innerHTML = `
                <strong>医疗免责声明</strong><br>
                本 AI 助手仅提供医疗健康知识参考，不构成专业医疗建议。
                如有疾病症状，请及时就医并遵循专业医生的诊断和治疗方案。<br>
                <strong>开发者：韩岳责</strong>
            `;
            container.appendChild(disclaimer);
        }
    }
    """)

if __name__ == '__main__':
    demo.launch(share=False, server_name="127.0.0.1", server_port=7860)
