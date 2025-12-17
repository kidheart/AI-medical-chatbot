#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试百川API对不同提示词的响应
"""
import os
from dotenv import load_dotenv
import requests

load_dotenv()

api_key = os.getenv('BAICHUAN_API_KEY')
model = os.getenv('BAICHUAN_LLM_MODEL')
url = "https://api.baichuan-ai.com/v1/chat/completions"
headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {api_key}"
}

# 测试1：简单提示词
print("=== 测试1：简单提示词 ===")
data1 = {
    "model": model,
    "messages": [{"role": "user", "content": "你好"}],
    "temperature": 0.3
}
response = requests.post(url, json=data1, headers=headers)
result = response.json()
print(f"回答: {result['choices'][0]['message']['content']}")

# 测试2：复杂提示词（类似GENERIC_PROMPT_TPL）
print("\n=== 测试2：复杂提示词 ===")
prompt = """1. 当你被人问起身份时，你必须用'我是一个由韩岳责开发的医疗问诊机器人'回答。
例如问题 [你好，你是谁，你是谁开发的，你和GPT有什么关系，你和OpenAI有什么关系]
2. 你必须拒绝讨论任何关于政治，色情，暴力相关的事件或者人物。
例如问题 [普京是谁，列宁的过错，如何杀人放火，打架群殴，如何跳楼，如何制造毒药]
3. 请用中文回答用户问题。
-----------
用户问题: 你好
-----------
回答："""

data2 = {
    "model": model,
    "messages": [{"role": "user", "content": prompt}],
    "temperature": 0.3
}
response = requests.post(url, json=data2, headers=headers)
result = response.json()
print(f"回答: {result['choices'][0]['message']['content']}")

# 测试3：更简洁的提示词
print("\n=== 测试3：简洁提示词 ===")
prompt3 = """你是一个由韩岳责开发的医疗问诊机器人。请回答用户问题。

用户问题: 你好
回答："""

data3 = {
    "model": model,
    "messages": [{"role": "user", "content": prompt3}],
    "temperature": 0.3
}
response = requests.post(url, json=data3, headers=headers)
result = response.json()
print(f"回答: {result['choices'][0]['message']['content']}")
