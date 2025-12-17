#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试Neo4j查询是否正常
"""
from utils import get_neo4j_conn

# 测试连接
neo4j_conn = get_neo4j_conn()
print("Neo4j连接成功！")

# 测试查询1：统计节点数
print("\n=== 测试1：统计所有节点 ===")
result = neo4j_conn.run("MATCH (n) RETURN count(n) as count").data()
print(f"节点总数: {result}")

# 测试查询2：查询疾病节点
print("\n=== 测试2：查询疾病节点 ===")
result = neo4j_conn.run("MATCH (n:Disease) RETURN count(n) as count").data()
print(f"疾病节点数: {result}")

# 测试查询3：查询鼻炎
print("\n=== 测试3：查询鼻炎 ===")
cypher = "MATCH (n:Disease) WHERE n.name='鼻炎' RETURN n.desc AS RES"
result = neo4j_conn.run(cypher).data()
print(f"查询结果: {result}")

# 测试查询4：查询糖尿病
print("\n=== 测试4：查询糖尿病 ===")
cypher = "MATCH (n:Disease) WHERE n.name='糖尿病' RETURN n.desc AS RES"
result = neo4j_conn.run(cypher).data()
print(f"查询结果: {result}")

# 测试查询5：列出前10个疾病名称
print("\n=== 测试5：列出前10个疾病名称 ===")
result = neo4j_conn.run("MATCH (n:Disease) RETURN n.name LIMIT 10").data()
for item in result:
    print(f"  - {item}")
