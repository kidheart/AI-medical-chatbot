#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试Neo4j连接配置
验证get_neo4j_graph函数是否正确读取环境变量并建立连接
"""

import os
import sys
from dotenv import load_dotenv
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 加载环境变量
load_dotenv()

def test_env_variables():
    """测试环境变量是否正确加载"""
    logger.info("=== 测试环境变量配置 ===")
    
    uri = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
    username = os.getenv('NEO4J_USERNAME', 'neo4j')
    password = os.getenv('NEO4J_PASSWORD', 'neo4j')
    
    logger.info(f"NEO4J_URI: {uri}")
    logger.info(f"NEO4J_USERNAME: {username}")
    logger.info(f"NEO4J_PASSWORD: {'*' * len(password)} (长度: {len(password)})")
    
    # 验证bolt协议
    if uri.startswith('bolt://'):
        logger.info("✓ URI使用bolt协议")
    else:
        logger.warning(f"⚠ URI不是bolt协议: {uri}")
    
    return uri, username, password

def test_connection():
    """测试数据库连接"""
    logger.info("\n=== 测试数据库连接 ===")
    
    try:
        # 导入neo4j_import模块中的函数
        from neo4j_import import get_neo4j_graph
        
        # 尝试连接
        graph = get_neo4j_graph()
        
        logger.info("✓ 连接测试成功！")
        
        # 执行额外的验证查询
        logger.info("\n=== 执行验证查询 ===")
        
        # 测试1: 简单查询
        result = graph.run("RETURN 'Hello Neo4j' AS message").evaluate()
        logger.info(f"✓ 简单查询测试: {result}")
        
        # 测试2: 统计节点数
        node_count = graph.run("MATCH (n) RETURN count(n) as count").evaluate()
        logger.info(f"✓ 当前数据库节点数: {node_count}")
        
        # 测试3: 统计关系数
        rel_count = graph.run("MATCH ()-[r]->() RETURN count(r) as count").evaluate()
        logger.info(f"✓ 当前数据库关系数: {rel_count}")
        
        logger.info("\n✓✓✓ 所有连接测试通过！✓✓✓")
        return True
        
    except Exception as e:
        logger.error(f"\n❌ 连接测试失败: {str(e)}")
        logger.error(f"错误类型: {type(e).__name__}")
        return False

if __name__ == "__main__":
    print("\n" + "="*70)
    print("Neo4j连接配置测试")
    print("="*70 + "\n")
    
    # 测试环境变量
    test_env_variables()
    
    # 测试连接
    success = test_connection()
    
    if success:
        print("\n" + "="*70)
        print("✓ 连接配置测试成功！")
        print("="*70 + "\n")
        sys.exit(0)
    else:
        print("\n" + "="*70)
        print("❌ 连接配置测试失败，请检查配置")
        print("="*70 + "\n")
        sys.exit(1)
