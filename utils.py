# openai llm
from langchain_openai import OpenAIEmbeddings
from langchain_openai import ChatOpenAI

# baichuan llm
from custom_baichuan import CustomChatBaichuan
from langchain_community.embeddings import BaichuanTextEmbeddings

# claude llm
from langchain_community.chat_models import ChatAnthropic

from config import *
import os
from py2neo import Graph
from dotenv import load_dotenv

load_dotenv()


# 1 定义模型获取函数 get_embeddings_model、get_llm_model
def get_embeddings_model():
    embeddings_model = os.getenv('EMBEDDINGS_MODEL')
    
    if embeddings_model == 'openai':
        return OpenAIEmbeddings(
            model=os.getenv('OPENAI_EMBEDDINGS_MODEL')
        )
    elif embeddings_model == 'baichuan':
        return BaichuanTextEmbeddings()
    else:
        raise ValueError(f"Unsupported embeddings model: {embeddings_model}")


def get_llm_model():
    llm_model = os.getenv('LLM_MODEL')
    
    if llm_model == 'openai':
        return ChatOpenAI(
            model=os.getenv('OPENAI_LLM_MODEL'),
            temperature=float(os.getenv('TEMPERATURE', 0.7)),
            max_tokens=int(os.getenv('MAX_TOKENS', 2000)),
        )
    elif llm_model == 'baichuan':
        return CustomChatBaichuan(
            model=os.getenv('BAICHUAN_LLM_MODEL'),
            temperature=float(os.getenv('TEMPERATURE', 0.7)),
        )
    elif llm_model == 'claude':
        return ChatAnthropic(
            model=os.getenv('CLAUDE_LLM_MODEL'),
            temperature=float(os.getenv('TEMPERATURE', 0.7)),
            max_tokens=int(os.getenv('MAX_TOKENS', 2000)),
        )
    else:
        raise ValueError(f"Unsupported LLM model: {llm_model}")


# json 输出格式化
def structured_output_parser(response_schemas):
    text = '''
    请从以下文本中，抽取出实体信息，并按json格式输出，json包含首尾的 "```json" 和 "```"。
    以下是字段含义和类型，要求输出json中，必须包含下列所有字段：\n
    '''    # 提示词，用在agent/58/命名实体识别
    for schema in response_schemas:
        text += schema.name + ' 字段，表示：' + schema.description + '，类型为：' + schema.type + '\n'
    return text


def replace_token_in_string(string, slots):
    for key, value in slots:
        string = string.replace('%' + key + '%', value)
    return string


def get_neo4j_conn():   # 获得图数据库的链接
    return Graph(
        os.getenv('NEO4J_URI'),
        auth=(os.getenv('NEO4J_USERNAME'), os.getenv('NEO4J_PASSWORD'))
    )


if __name__ == '__main__':
    llm_model = get_llm_model()
    print(llm_model.predict('抖音是什么？'))
