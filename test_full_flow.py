#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试完整流程
"""
from service import Service

service = Service()

print("=== 测试1：糖尿病问题 ===")
result = service.answer('糖尿病是什么病？', [])
print(f"结果类型: {type(result)}")
print(f"结果内容: {result}")
print(f"结果长度: {len(str(result)) if result else 0}")

print("\n=== 测试2：鼻炎问题 ===")
result = service.answer('鼻炎怎么治疗？', [])
print(f"结果类型: {type(result)}")
print(f"结果内容: {result}")

print("\n=== 测试3：打招呼 ===")
result = service.answer('你好', [])
print(f"结果类型: {type(result)}")
print(f"结果内容: {result}")
