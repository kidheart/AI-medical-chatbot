#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试LLM响应问题
"""
from utils import get_llm_model
from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
from prompt import GRAPH_PROMPT_TPL

llm = get_llm_model()

# 测试1：简单问题
print("=== 测试1：简单问题 ===")
result = llm.invoke("你好，请介绍一下你自己")
print(f"结果类型: {type(result)}")
print(f"结果内容: {result}")
print(f"结果content: {result.content if hasattr(result, 'content') else 'N/A'}")

# 测试2：使用LLMChain
print("\n=== 测试2：使用LLMChain ===")
prompt = PromptTemplate.from_template(GRAPH_PROMPT_TPL)
graph_chain = LLMChain(
    llm=llm,
    prompt=prompt,
    verbose=True
)
inputs = {
    'query': '糖尿病是什么病？',
    'query_result': '问题：什么叫糖尿病?\n答案：【糖尿病】的定义：糖尿病是一种比较常见的内分泌代谢性疾病。'
}
result = graph_chain.invoke(inputs)
print(f"结果: {result}")
print(f"text字段: {result.get('text', 'N/A')}")
