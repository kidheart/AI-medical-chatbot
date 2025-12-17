"""
Service V2.0 - 增强版服务层
特性：
- 返回 AI 回答 + 上下文数据（透明度设计）
- 结构化输出（病情分析 -> 治疗建议 -> 免责声明）
- 强化身份植入
"""

from prompt_v2 import *
from utils import *
from agent_v2 import AgentV2

from langchain.chains import LLMChain
from langchain.prompts import Prompt
import os


class ServiceV2:
    def __init__(self):
        self.agent = AgentV2()
    
    def get_summary_message(self, message, history):
        """
        多轮对话上下文归纳
        """
        llm = get_llm_model()
        prompt = Prompt.from_template(SUMMARY_PROMPT_TPL)
        llm_chain = LLMChain(llm=llm, prompt=prompt, verbose=os.getenv('VERBOSE'))
        
        chat_history = ''
        for q, a in history[-2:]:  # 只保留最近 2 轮对话
            chat_history += f'问题:{q}, 答案:{a}\n'
        
        return llm_chain.invoke({'query': message, 'chat_history': chat_history})['text']
    
    def answer_with_context(self, message, history):
        """
        生成回答并返回上下文数据
        
        Args:
            message: 用户输入
            history: 对话历史 [[q1, a1], [q2, a2], ...]
        
        Returns:
            tuple: (ai_response, context_data)
                - ai_response: AI 的回答（结构化输出）
                - context_data: 参考数据（Neo4j 查询结果、向量召回内容等）
        """
        # 多轮对话上下文归纳
        if history:
            message = self.get_summary_message(message, history)
        
        # 调用 Agent 获取回答和上下文
        response, context = self.agent.query_with_context(message)
        
        return response, context


if __name__ == '__main__':
    service = ServiceV2()
    
    # 测试单轮对话
    print("=== 测试 1：身份问题 ===")
    response, context = service.answer_with_context('你好，你是谁开发的？', [])
    print(f"回答：{response}")
    print(f"上下文：{context}\n")
    
    # 测试医疗问题
    print("=== 测试 2：医疗问题 ===")
    response, context = service.answer_with_context('糖尿病是什么病？', [])
    print(f"回答：{response}")
    print(f"上下文：{context}\n")
    
    # 测试多轮对话
    print("=== 测试 3：多轮对话 ===")
    history = [
        ['糖尿病是什么病？', '糖尿病是一种代谢性疾病...']
    ]
    response, context = service.answer_with_context('吃什么药好？', history)
    print(f"回答：{response}")
    print(f"上下文：{context}")
