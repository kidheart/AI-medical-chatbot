#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试agent是否能正常工作
"""
from agent import Agent

if __name__ == '__main__':
    agent = Agent()
    
    print("=" * 50)
    print("测试1: 医疗问题（应该查询知识图谱）")
    print("=" * 50)
    try:
        result = agent.query('糖尿病是什么病？')
        print(f"回答: {result}")
    except Exception as e:
        print(f"错误: {e}")
    
    print("\n" + "=" * 50)
    print("测试2: 打招呼（应该使用通用LLM）")
    print("=" * 50)
    try:
        result = agent.query('你好')
        print(f"回答: {result}")
    except Exception as e:
        print(f"错误: {e}")
