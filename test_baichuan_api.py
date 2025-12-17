#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试百川API是否正常工作
"""
import os
from dotenv import load_dotenv
import requests

load_dotenv()

api_key = os.getenv('BAICHUAN_API_KEY')
model = os.getenv('BAICHUAN_LLM_MODEL')

print(f"API Key: {api_key}")
print(f"Model: {model}")

# 测试API调用
url = "https://api.baichuan-ai.com/v1/chat/completions"
headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {api_key}"
}
data = {
    "model": model,
    "messages": [
        {"role": "user", "content": "你好，请介绍一下你自己"}
    ]
}

print("\n=== 测试1：简单问题 ===")
data1 = {
    "model": model,
    "messages": [{"role": "user", "content": "你好"}],
    "temperature": 0.7
}
response = requests.post(url, json=data1, headers=headers)
print(f"状态码: {response.status_code}")
print(f"响应: {response.json()}")

print("\n=== 测试2：医疗问题 ===")
data2 = {
    "model": model,
    "messages": [{"role": "user", "content": "请根据以下信息回答：鼻炎怎么治疗？\n信息：鼻炎的治疗方法包括药物治疗和手术治疗。"}],
    "temperature": 0.7
}
response = requests.post(url, json=data2, headers=headers)
print(f"状态码: {response.status_code}")
print(f"响应: {response.json()}")
