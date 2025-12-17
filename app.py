import shutup
shutup.please()

import gradio as gr
from service import Service

# --- CSS for a Modern Medical Chat UI ---
css = """
:root {
    --primary-color: #00A67E;
    --primary-hover: #008F6C;
    --secondary-color: #F7F9FA;
    --accent-color: #0066CC;
    --text-primary: #2C3E50;
    --text-secondary: #5A6C7D;
    --border-light: #DDE5ED;
    --success-color: #00A67E;
    --warning-color: #FF9500;
    --error-color: #DC3545;
    --shadow-sm: 0 1px 3px 0 rgba(0, 0, 0, 0.08);
    --shadow-md: 0 2px 8px 0 rgba(0, 0, 0, 0.1);
    --shadow-lg: 0 4px 16px 0 rgba(0, 0, 0, 0.12);
}

* {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Microsoft YaHei", "PingFang SC", "Helvetica Neue", Arial, sans-serif;
}

/* --- Global Container --- */
.gradio-container {
    max-width: 1400px !important;
    margin: 0 auto !important;
    background: #F0F4F8 !important;
    padding: 24px !important;
}

/* --- Header Banner --- */
.header-banner {
    background: white;
    padding: 28px 36px;
    border-radius: 20px;
    margin-bottom: 20px;
    box-shadow: var(--shadow-sm);
    border: 1px solid var(--border-light);
}

.header-title {
    color: var(--text-primary);
    font-size: 32px;
    font-weight: 700;
    margin: 0 0 8px 0;
    letter-spacing: -0.3px;
}

.header-subtitle {
    color: var(--text-secondary);
    font-size: 14px;
    font-weight: 400;
    margin: 0;
}

/* --- Main Content Card --- */
.main-content {
    background: white;
    border-radius: 20px;
    padding: 24px;
    box-shadow: var(--shadow-sm);
    border: 1px solid var(--border-light);
}

/* --- Chat Column --- */
.chat-column {
    flex: 2.5;
    min-width: 0;
}

.sidebar-column {
    flex: 1;
    min-width: 320px;
    display: flex;
    flex-direction: column;
    gap: 16px;
}

/* --- Chatbot Styling --- */
.chatbot-wrapper {
    background: var(--secondary-color);
    border-radius: 16px;
    border: 1px solid var(--border-light);
    overflow: hidden;
    height: 550px;
}

/* --- Input Area --- */
.input-wrapper {
    background: white;
    border-radius: 16px;
    padding: 20px;
    margin-top: 16px;
    border: 1px solid var(--border-light);
    box-shadow: var(--shadow-sm);
}

.input-wrapper textarea {
    border: 1px solid var(--border-light) !important;
    border-radius: 12px !important;
    padding: 16px 18px !important;
    font-size: 15px !important;
    line-height: 1.6 !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    background: var(--secondary-color) !important;
    resize: none !important;
    margin-bottom: 12px !important;
}

.input-wrapper textarea:focus {
    border-color: var(--primary-color) !important;
    box-shadow: 0 0 0 3px rgba(0, 166, 126, 0.1) !important;
    outline: none !important;
    background: white !important;
}

.input-wrapper textarea::placeholder {
    color: #A0AEC0 !important;
}

.input-wrapper button {
    width: 100% !important;
}

/* --- Buttons --- */
.send-btn {
    background: var(--primary-color) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 12px 28px !important;
    font-weight: 600 !important;
    font-size: 15px !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    cursor: pointer !important;
    min-width: auto !important;
    height: auto !important;
    white-space: nowrap !important;
    line-height: 1.5 !important;
}

.send-btn:hover {
    background: var(--primary-hover) !important;
    box-shadow: 0 4px 12px rgba(0, 166, 126, 0.3) !important;
    transform: translateY(-1px) !important;
}

.send-btn:active {
    transform: translateY(0) scale(0.98) !important;
}

.clear-btn {
    background: white !important;
    color: var(--text-secondary) !important;
    border: 1px solid var(--border-light) !important;
    border-radius: 12px !important;
    padding: 11px 20px !important;
    font-weight: 500 !important;
    font-size: 14px !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    margin-top: 12px !important;
    cursor: pointer !important;
    width: 100% !important;
}

.clear-btn:hover {
    border-color: #94A3B8 !important;
    background: var(--secondary-color) !important;
    color: var(--text-primary) !important;
    box-shadow: 0 3px 8px rgba(0, 0, 0, 0.1) !important;
    transform: translateY(-1px) !important;
}

.clear-btn:active {
    transform: translateY(0) scale(0.98) !important;
}

/* --- Sidebar Panels --- */
.sidebar-panel {
    background: white;
    border: 1px solid var(--border-light);
    border-radius: 16px;
    padding: 20px;
    box-shadow: var(--shadow-sm);
}

.panel-title {
    font-size: 15px;
    font-weight: 600;
    color: var(--text-primary);
    margin-bottom: 16px;
    padding-bottom: 12px;
    border-bottom: 2px solid var(--border-light);
    display: flex;
    align-items: center;
    gap: 6px;
}

/* --- Context Display --- */
.context-accordion {
    background: white !important;
    border: 1px solid var(--border-light) !important;
    border-radius: 16px !important;
    overflow: hidden !important;
}

.context-text {
    background: var(--secondary-color) !important;
    font-family: "Consolas", "Monaco", "Courier New", monospace !important;
    font-size: 12px !important;
    color: var(--text-secondary) !important;
    padding: 14px !important;
    border-radius: 12px !important;
    line-height: 1.6 !important;
    max-height: 300px !important;
    overflow-y: auto !important;
}

/* --- Example Buttons --- */
#examples {
    display: flex;
    flex-direction: column;
    gap: 12px;
    padding: 0 4px 4px 4px;
}

#examples button {
    background: white !important;
    border: 1px solid var(--border-light) !important;
    border-radius: 12px !important;
    padding: 16px 20px !important;
    font-size: 14px !important;
    font-weight: 400 !important;
    color: var(--text-primary) !important;
    text-align: left !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    cursor: pointer !important;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06) !important;
    width: calc(100% - 8px) !important;
    display: flex !important;
    align-items: center !important;
    justify-content: flex-start !important;
    position: relative !important;
    overflow: hidden !important;
    margin: 0 auto !important;
}

#examples button::before {
    content: '' !important;
    position: absolute !important;
    left: 0 !important;
    top: 0 !important;
    height: 100% !important;
    width: 4px !important;
    background: var(--primary-color) !important;
    transform: scaleY(0) !important;
    transition: transform 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    border-radius: 12px 0 0 12px !important;
}

#examples button:hover {
    border-color: var(--primary-color) !important;
    background: var(--secondary-color) !important;
    transform: translateX(4px) !important;
    box-shadow: 0 4px 14px rgba(0, 166, 126, 0.18) !important;
    color: var(--primary-color) !important;
}

#examples button:hover::before {
    transform: scaleY(1) !important;
}

#examples button:active {
    transform: translateX(2px) scale(0.99) !important;
}

/* --- Disclaimer Box --- */
.disclaimer-box {
    background: #FFF8E1;
    border-left: 3px solid var(--warning-color);
    padding: 14px 16px;
    border-radius: 12px;
    font-size: 13px;
    color: #7A5C00;
    line-height: 1.6;
}

.disclaimer-box strong {
    display: block;
    margin-bottom: 6px;
    font-size: 13px;
    font-weight: 600;
    color: #5C4400;
}

/* --- Status Badge --- */
.status-badge {
    display: inline-block;
    padding: 4px 10px;
    border-radius: 12px;
    font-size: 12px;
    font-weight: 500;
    background: #E8F5E9;
    color: #2E7D32;
    margin-left: 8px;
}

/* --- Scrollbar --- */
::-webkit-scrollbar {
    width: 8px;
    height: 8px;
}

::-webkit-scrollbar-track {
    background: var(--secondary-color);
    border-radius: 8px;
}

::-webkit-scrollbar-thumb {
    background: #CBD5E1;
    border-radius: 8px;
    transition: background 0.2s;
}

::-webkit-scrollbar-thumb:hover {
    background: #94A3B8;
}

/* --- Responsive Design --- */
@media (max-width: 1024px) {
    .main-content {
        flex-direction: column !important;
    }
    
    .sidebar-column {
        min-width: 100%;
    }
}
"""

# --- Gradio Interface ---
with gr.Blocks(
    css=css, 
    theme=gr.themes.Default(
        primary_hue="emerald",
        secondary_hue="blue",
        neutral_hue="slate"
    ),
    title="智能医疗问诊助手"
) as demo:

    # Header
    gr.HTML("""
        <div class="header-banner">
            <h1 class="header-title">智能医疗问诊助手</h1>
            <p class="header-subtitle">
                基于知识图谱与向量检索技术 | 开发者：韩岳责 
                <span class="status-badge">在线服务</span>
            </p>
        </div>
    """)

    with gr.Row(elem_classes="main-content"):
        # --- Left Column: Chat Interface ---
        with gr.Column(elem_classes="chat-column", scale=2):
            chatbot = gr.Chatbot(
                elem_classes="chatbot-wrapper",
                bubble_full_width=False,
                show_label=False,
                avatar_images=(None, None),
                height=550
            )
            
            with gr.Group(elem_classes="input-wrapper"):
                msg = gr.Textbox(
                    placeholder="请输入您的健康问题，例如：糖尿病有什么症状？",
                    show_label=False,
                    lines=2,
                    container=False
                )
                submit_btn = gr.Button(
                    "发送", 
                    variant="primary", 
                    elem_classes="send-btn"
                )
            
            clear_btn = gr.Button("清空对话", elem_classes="clear-btn")

        # --- Right Column: Sidebar ---
        with gr.Column(elem_classes="sidebar-column", scale=1):
            # AI Thinking Process
            with gr.Accordion("AI 思考过程", open=False, elem_classes="context-accordion"):
                context_display = gr.Textbox(
                    label="",
                    placeholder="AI 回答后，这里会显示推理过程和数据来源...",
                    lines=10,
                    interactive=False,
                    elem_classes="context-text"
                )
            
            # Example Questions
            with gr.Group(elem_classes="sidebar-panel"):
                gr.HTML("<div class='panel-title'>快速提问</div>")
                with gr.Column(elem_id="examples"):
                    example1 = gr.Button("你好，你是谁？", elem_classes="example-item", size="sm")
                    example2 = gr.Button("糖尿病是一种什么病？", elem_classes="example-item", size="sm")
                    example3 = gr.Button("感冒了吃什么药？", elem_classes="example-item", size="sm")
                    example4 = gr.Button("高血压患者饮食上要注意什么？", elem_classes="example-item", size="sm")

            # Disclaimer
            with gr.Group(elem_classes="sidebar-panel"):
                gr.HTML("""
                    <div class="disclaimer-box">
                        <strong>免责声明</strong>
                        本AI助手提供的信息仅供参考，不能替代专业医疗诊断和建议。
                        如有健康问题，请及时就医咨询专业医生。
                    </div>
                """)

    # --- Backend Logic ---
    def respond(message, history):
        if not message.strip():
            return history, ""
        
        try:
            service = Service()
            response = service.answer(message, history)
            history.append([message, response])
            
            # Create context info
            context_info = (
                f"查询问题:\n{message}\n\n"
                f"数据来源:\n"
                f"  • 知识图谱 (Neo4j)\n"
                f"  • 向量数据库 (ChromaDB)\n\n"
                f"处理状态: 已完成"
            )
            return history, context_info
            
        except Exception as e:
            error_msg = f"抱歉，系统遇到了一些问题。\n\n错误信息：{str(e)}\n\n请确保：\n1. Neo4j 数据库已启动（端口 7687）\n2. 向量数据库已初始化\n3. 网络连接正常"
            history.append([message, error_msg])
            
            context_info = f"错误: {str(e)}"
            return history, context_info

    def clear_all():
        return [], ""

    # --- Event Listeners ---
    submit_btn.click(
        respond,
        inputs=[msg, chatbot],
        outputs=[chatbot, context_display]
    ).then(lambda: "", None, msg)

    msg.submit(
        respond,
        inputs=[msg, chatbot],
        outputs=[chatbot, context_display]
    ).then(lambda: "", None, msg)

    clear_btn.click(clear_all, None, [chatbot, context_display])
    
    # Example button clicks
    example1.click(lambda: "你好，你是谁？", None, msg)
    example2.click(lambda: "糖尿病是一种什么病？", None, msg)
    example3.click(lambda: "感冒了吃什么药？", None, msg)
    example4.click(lambda: "高血压患者饮食上要注意什么？", None, msg)


if __name__ == '__main__':
    demo.launch(share=False, server_name="127.0.0.1", server_port=7861)
