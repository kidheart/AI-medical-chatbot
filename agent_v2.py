"""
Agent V2.0 - 增强版智能体
特性：
- 返回回答 + 上下文数据
- 结构化医疗回答
- 强化 RAG 严谨性
"""

from utils import *
from config import *
from prompt_v2 import *

import os
from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
from langchain.vectorstores.chroma import Chroma
from langchain.vectorstores.faiss import FAISS
from langchain.schema import Document
from langchain.agents import Tool
from langchain.output_parsers import ResponseSchema, StructuredOutputParser


class AgentV2:
    def __init__(self):
        # 加载向量数据库
        self.vdb = Chroma(
            persist_directory=os.path.join(os.path.dirname(__file__), './data/db'),
            embedding_function=get_embeddings_model()
        )
        self.context_data = ""  # 存储上下文数据
    
    def generic_func(self, query):
        """
        通用对话（打招呼、身份问题等）
        """
        prompt = PromptTemplate.from_template(GENERIC_PROMPT_V2_TPL)
        llm_chain = LLMChain(
            llm=get_llm_model(),
            prompt=prompt,
            verbose=os.getenv('VERBOSE')
        )
        
        result = llm_chain.invoke({'query': query})['text']
        
        # 更新上下文数据
        self.context_data = "【数据来源】：大语言模型通用知识\n【检索方式】：直接调用 LLM\n【参考数据】：无需检索外部数据"
        
        if not result or result.strip() == '':
            return "抱歉，我还没学习如何回答这个问题，您可以向我问一些其它的问题，我会尽力帮您解决的。"
        
        return result
    
    def retrival_func(self, query):
        """
        文档检索（企业信息、FAQ 等）
        """
        # 向量检索
        documents = self.vdb.similarity_search_with_relevance_scores(query, k=1)
        query_result = [doc[0].page_content for doc in documents if doc[1] > 0.5]
        
        # 更新上下文数据
        if len(query_result) > 0:
            self.context_data = f"""【数据来源】：向量数据库（ChromaDB）
【检索方式】：语义相似度检索（Top-1, 阈值 > 0.5）
【相似度分数】：{documents[0][1]:.4f}
【召回文档】：
{chr(10).join(['  ' + doc for doc in query_result])}"""
        else:
            self.context_data = "【数据来源】：向量数据库（ChromaDB）\n【检索结果】：未找到相关文档（相似度 < 0.5）"
        
        # 生成回答
        prompt = PromptTemplate.from_template(RETRIVAL_PROMPT_V2_TPL)
        retrival_chain = LLMChain(
            llm=get_llm_model(),
            prompt=prompt,
            verbose=os.getenv('VERBOSE')
        )
        
        inputs = {
            'query': query,
            'context': '\n\n'.join(query_result) if len(query_result) else ''
        }
        
        result = retrival_chain.invoke(inputs)['text']
        
        if not result or result.strip() == '' or result.strip() == '不知道' or result.strip() == '不知道。':
            return "抱歉，我的知识库中暂时没有找到相关信息。如需补充数据，请联系开发者韩岳责。"
        
        return result
    
    def graph_func(self, x, query):
        """
        知识图谱查询（疾病、症状、药物等医疗问题）
        """
        # Step 1: 命名实体识别（NER）
        response_schemas = [
            ResponseSchema(type='list', name='disease', description='疾病名称实体'),
            ResponseSchema(type='list', name='symptom', description='疾病症状实体'),
            ResponseSchema(type='list', name='drug', description='药品名称实体'),
        ]
        
        output_parser = StructuredOutputParser(response_schemas=response_schemas)
        format_instructions = structured_output_parser(response_schemas)
        
        ner_prompt = PromptTemplate(
            template=NER_PROMPT_TPL,
            partial_variables={'format_instructions': format_instructions},
            input_variables=['query']
        )
        
        ner_chain = LLMChain(
            llm=get_llm_model(),
            prompt=ner_prompt,
            verbose=os.getenv('VERBOSE')
        )
        
        result = ner_chain.invoke({'query': query})['text']
        ner_result = output_parser.parse(result)
        
        # Step 2: 填充 Cypher 模板
        graph_templates = []
        for key, template in GRAPH_TEMPLATE.items():
            slot = template['slots'][0]
            slot_values = ner_result[slot]
            for value in slot_values:
                graph_templates.append({
                    'question': replace_token_in_string(template['question'], [[slot, value]]),
                    'cypher': replace_token_in_string(template['cypher'], [[slot, value]]),
                    'answer': replace_token_in_string(template['answer'], [[slot, value]]),
                })
        
        if not graph_templates:
            self.context_data = "【数据来源】：知识图谱（Neo4j）\n【NER 结果】：未识别到医疗实体（疾病/症状/药物）"
            return None
        
        # Step 3: 问题相似度匹配
        graph_documents = [
            Document(page_content=template['question'], metadata=template)
            for template in graph_templates
        ]
        db = FAISS.from_documents(graph_documents, get_embeddings_model())
        graph_documents_filter = db.similarity_search_with_relevance_scores(query, k=1)
        
        # Step 4: 执行 Cypher 查询
        query_result = []
        cypher_queries = []
        neo4j_conn = get_neo4j_conn()
        
        for document in graph_documents_filter:
            question = document[0].page_content
            cypher = document[0].metadata['cypher']
            answer = document[0].metadata['answer']
            cypher_queries.append(cypher)
            
            try:
                result = neo4j_conn.run(cypher).data()
                if result and any(value for value in result[0].values()):
                    answer_str = replace_token_in_string(answer, list(result[0].items()))
                    query_result.append(f'问题：{question}\n答案：{answer_str}')
            except Exception as e:
                pass
        
        # 更新上下文数据
        ner_info = f"疾病：{ner_result['disease']}, 症状：{ner_result['symptom']}, 药物：{ner_result['drug']}"
        if len(query_result) > 0:
            self.context_data = f"""【数据来源】：知识图谱（Neo4j）
【NER 识别】：{ner_info}
【Cypher 查询】：
{chr(10).join(['  ' + cql for cql in cypher_queries])}
【图谱结果】：
{chr(10).join(['  ' + res for res in query_result])}"""
        else:
            self.context_data = f"""【数据来源】：知识图谱（Neo4j）
【NER 识别】：{ner_info}
【Cypher 查询】：{cypher_queries[0] if cypher_queries else '无'}
【图谱结果】：数据库中暂无相关记录"""
        
        # Step 5: LLM 总结答案
        prompt = PromptTemplate.from_template(GRAPH_PROMPT_V2_TPL)
        graph_chain = LLMChain(
            llm=get_llm_model(),
            prompt=prompt,
            verbose=os.getenv('VERBOSE')
        )
        
        inputs = {
            'query': query,
            'context': '\n\n'.join(query_result) if len(query_result) else ''
        }
        
        result = graph_chain.invoke(inputs)['text']
        
        # 兜底机制
        if not result or result.strip() == '' or result.strip() == '不知道' or result.strip() == '不知道。':
            if len(query_result) > 0:
                return '\n\n'.join(query_result)
            else:
                return "抱歉，我的知识库中暂时没有找到相关医疗信息。如需补充数据，请联系开发者韩岳责。"
        
        return result
    
    def parse_tools(self, tools, query):
        """
        智能路由：根据关键词选择工具
        """
        query_lower = query.lower()
        
        # 优先级1：企业信息查询
        company_keywords = ['寻医问药', '成立', '客服', '电话', '投资', '公司']
        if any(keyword in query for keyword in company_keywords):
            for tool in tools:
                if tool.name == 'retrival_func':
                    return tool
        
        # 优先级2：身份问题
        greetings = ['你好', '您好', 'hello', 'hi', '你是谁', '你叫什么', '做什么的', '谁开发', '哪个公司', '什么团队']
        if any(greeting in query_lower for greeting in greetings):
            for tool in tools:
                if tool.name == 'generic_func':
                    return tool
        
        # 优先级3：医疗问题
        medical_keywords = ['疾病', '症状', '药', '治疗', '病', '感冒', '发烧', '咳嗽', '头痛',
                           '糖尿病', '高血压', '鼻炎', '吃什么', '怎么治', '什么引起', '并发症',
                           '怎么办', '阳痿', '早泄', '癌症', '肿瘤', '炎症', '禁忌', '检查', '科室']
        if any(keyword in query for keyword in medical_keywords):
            for tool in tools:
                if tool.name == 'graph_func':
                    return tool
        
        # 优先级4：兜底（通用 LLM）
        for tool in tools:
            if tool.name == 'generic_func':
                return tool
    
    def query_with_context(self, query):
        """
        查询并返回回答 + 上下文数据
        
        Returns:
            tuple: (response, context_data)
        """
        # 重置上下文数据
        self.context_data = ""
        
        # 定义工具
        tools = [
            Tool.from_function(
                name='generic_func',
                func=self.generic_func,
                description='通用对话（打招呼、身份问题等）',
            ),
            Tool.from_function(
                name='retrival_func',
                func=self.retrival_func,
                description='企业信息查询（寻医问药网相关）',
            ),
            Tool(
                name='graph_func',
                func=lambda x: self.graph_func(x, query),
                description='医疗问题查询（疾病、症状、药物等）',
            ),
        ]
        
        # 智能路由选择工具
        tool = self.parse_tools(tools, query)
        response = tool.func(query)
        
        return response, self.context_data


if __name__ == '__main__':
    agent = AgentV2()
    
    print("=== 测试 1：身份问题 ===")
    response, context = agent.query_with_context('你好，你是谁开发的？')
    print(f"回答：{response}")
    print(f"上下文：\n{context}\n")
    
    print("=== 测试 2：医疗问题 ===")
    response, context = agent.query_with_context('糖尿病由什么导致的？')
    print(f"回答：{response}")
    print(f"上下文：\n{context}\n")
