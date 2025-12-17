import shutup
shutup.please()

import gradio as gr
from service_v2 import ServiceV2

# 初始化服务
service = ServiceV2()

# 医疗蓝配色 CSS
css = '''
.gradio-container { 
    max-width: 1000px !important; 
    margin: 0 auto !important;
}

/* 医疗蓝 Header */
.header-box {
    background: linear-gradient(to right, #1890ff, #096dd9);
    padding: 20px 30px;
    border-radius: 8px;
    margin-bottom: 20px;
    color: white;
}

.header-box h1 {
    margin: 0 0 8px 0;
    font-size: 22px;
    font-weight: 600;
}

.header-box p {
    margin: 0;
    font-size: 14px;
    opacity: 0.9;
}

/* 按钮样式 */
button { 
    border-radius: 6px !important;
    font-size: 14px !important;
}

/* 输入框 */
textarea {
    border-radius: 6px !important;
}

/* 免责声明 */
.disclaimer {
    background-color: #fffbe6;
    border-left: 3px solid #faad14;
    padding: 12px 16px;
    margin-top: 16px;
    border-radius: 4px;
    font-size: 13px;
    color: #8c8c8c;
}
'''


def chat_fn(message, history):
    """聊天函数"""
    if not message:
        return history, ""
    
    # 调用服务
    ai_response, context_data = service.answer_with_context(message, history)
    history.append([message, ai_response])
    
    return history, context_data


# 使用 Blocks 构建界面
with gr.Blocks(css=css, title="医疗问诊机器人") as demo:
    
    # Header
    gr.HTML("""
        <div class="header-box">
            <h1>医疗问诊机器人</h1>
            <p>开发者：韩岳责 | 基于知识图谱 + RAG 技术</p>
        </div>
    """)
    
    # 聊天区域
    chatbot = gr.Chatbot(height=550, show_label=False)
    
    # 数据来源展示
    with gr.Accordion("🔍 查看数据来源", open=False):
        context_box = gr.Textbox(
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
        submit = gr.Button("发送", variant="primary", scale=1)
    
    clear = gr.Button("清空对话")
    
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
        <div class="disclaimer">
            <strong>免责声明：</strong>本 AI 助手仅提供医疗健康知识参考，不构成专业医疗建议。
            如有疾病症状，请及时就医。开发者：韩岳责
        </div>
    """)
    
    # 事件绑定
    submit.click(chat_fn, inputs=[msg, chatbot], outputs=[chatbot, context_box]).then(
        lambda: "", None, msg
    )
    msg.submit(chat_fn, inputs=[msg, chatbot], outputs=[chatbot, context_box]).then(
        lambda: "", None, msg
    )
    clear.click(lambda: ([], ""), None, [chatbot, context_box])


if __name__ == '__main__':
    demo.launch(share=False, server_name="127.0.0.1", server_port=7860)
