"""
医疗问诊机器人 V2.0 - 专业版
开发者：韩岳责
"""

import shutup
shutup.please()

import gradio as gr
from service_v2 import ServiceV2

# 初始化服务
service = ServiceV2()

# 自定义 CSS - 真正的医疗蓝配色（专业、简洁）
custom_css = """
/* 全局样式 */
.gradio-container {
    max-width: 1100px !important;
    margin: 0 auto !important;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Microsoft YaHei', sans-serif;
}

/* Header 区域 - 医疗蓝 */
.header-box {
    background: linear-gradient(to right, #1890ff, #096dd9);
    padding: 24px 32px;
    border-radius: 8px;
    margin-bottom: 20px;
    box-shadow: 0 2px 8px rgba(24, 144, 255, 0.15);
}

.header-title {
    color: white;
    font-size: 24px;
    font-weight: 600;
    margin: 0 0 8px 0;
}

.header-desc {
    color: rgba(255, 255, 255, 0.85);
    font-size: 14px;
    margin: 0;
}

/* Chatbot 区域 */
#chatbot {
    height: 550px !important;
}

/* 按钮样式 */
button {
    border-radius: 6px !important;
    font-size: 14px !important;
    padding: 8px 20px !important;
}

.primary-button {
    background-color: #1890ff !important;
    color: white !important;
    border: none !important;
}

.primary-button:hover {
    background-color: #40a9ff !important;
}

/* 输入框 */
textarea {
    border: 1px solid #d9d9d9 !important;
    border-radius: 6px !important;
    font-size: 14px !important;
}

textarea:focus {
    border-color: #1890ff !important;
    box-shadow: 0 0 0 2px rgba(24, 144, 255, 0.1) !important;
}

/* 示例问题 */
.examples {
    margin-top: 12px;
}

/* 上下文展示区域 */
.context-box {
    background-color: #f5f5f5;
    border: 1px solid #e8e8e8;
    border-radius: 6px;
    padding: 12px;
    font-family: 'Consolas', 'Monaco', monospace;
    font-size: 12px;
    line-height: 1.6;
    color: #595959;
    white-space: pre-wrap;
}

/* 免责声明 */
.disclaimer-box {
    background-color: #fffbe6;
    border-left: 3px solid #faad14;
    padding: 12px 16px;
    margin-top: 16px;
    border-radius: 4px;
    font-size: 13px;
    color: #8c8c8c;
}
"""


# 构建界面
with gr.Blocks(css=custom_css, title="医疗问诊机器人") as demo:
    
    # Header
    gr.HTML("""
        <div class="header-box">
            <h1 class="header-title">医疗问诊机器人</h1>
            <p class="header-desc">开发者：韩岳责 | 基于知识图谱 + RAG 技术</p>
        </div>
    """)
    
    # 聊天区域
    chatbot = gr.Chatbot(
        elem_id="chatbot",
        height=550,
        show_label=False
    )
    
    # 上下文展示（折叠）
    with gr.Accordion("🔍 查看数据来源", open=False):
        context_display = gr.Textbox(
            label="",
            placeholder="AI 回答后，这里会显示参考的数据来源",
            lines=8,
            interactive=False
        )
    
    # 输入区域
    with gr.Row():
        msg = gr.Textbox(
            placeholder="请输入您的问题...",
            show_label=False,
            scale=4
        )
        submit_btn = gr.Button("发送", variant="primary", scale=1)
    
    clear_btn = gr.Button("清空对话")
    
    # 示例问题
    gr.Examples(
        examples=[
            "你好，你是谁开发的？",
            "糖尿病是一种什么病？",
            "感冒吃什么药好得快？",
            "高血压患者有哪些饮食禁忌？"
        ],
        inputs=msg,
        label="示例问题"
    )
    
    # 免责声明
    gr.HTML("""
        <div class="disclaimer-box">
            <strong>免责声明：</strong>本 AI 助手仅提供医疗健康知识参考，不构成专业医疗建议。
            如有疾病症状，请及时就医。开发者：韩岳责
        </div>
    """)
    
    # 交互逻辑
    def respond(message, chat_history):
        if not message:
            return "", chat_history, ""
        # 调用服务
        ai_response, context_data = service.answer_with_context(message, chat_history)
        chat_history = chat_history + [[message, ai_response]]
        return "", chat_history, context_data
    
    def clear_all():
        return [], ""
    
    msg.submit(respond, inputs=[msg, chatbot], outputs=[msg, chatbot, context_display])
    submit_btn.click(respond, inputs=[msg, chatbot], outputs=[msg, chatbot, context_display])
    clear_btn.click(clear_all, inputs=None, outputs=[chatbot, context_display])


if __name__ == '__main__':
    demo.queue()
    demo.launch(
        share=False,
        server_name="127.0.0.1",
        server_port=7860,
        show_error=True
    )
