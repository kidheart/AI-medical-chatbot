#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Neo4j连接测试脚本
用于诊断Neo4j数据库连接问题
"""

import os
import socket
import time
import logging
from py2neo import Graph, Neo4jError

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("neo4j_test.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def test_port_connection(host, port):
    """测试端口连接"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        result = s.connect_ex((host, port))
        s.close()
        return result == 0
    except Exception as e:
        logger.error(f"端口测试失败: {e}")
        return False

def test_neo4j_connection():
    """测试Neo4j连接"""
    # 连接信息
    uri = "bolt://127.0.0.1:7687"
    username = "703cc79b-96e1-4f0e-ba36-531b93dcbc5e"
    password = "neo4j"
    
    try:
        # 1. 测试端口连接
        host = "127.0.0.1"
        port = 7687
        logger.info(f"开始诊断Neo4j连接问题")
        logger.info(f"测试端口连接: {host}:{port}")
        
        if test_port_connection(host, port):
            logger.info(f"✅ 端口 {host}:{port} 可访问")
        else:
            logger.error(f"❌ 端口 {host}:{port} 不可访问，请确认Neo4j服务是否启动")
            return False
        
        # 2. 尝试Neo4j连接
        logger.info(f"尝试Neo4j连接: {uri}")
        logger.info(f"用户名: {username}")
        
        # 使用不同的连接方式尝试
        connection_methods = [
            {"name": "默认方式", "uri": uri},
            {"name": "使用localhost", "uri": "bolt://localhost:7687"},
            {"name": "使用neo4j协议", "uri": "neo4j://127.0.0.1:7687"}
        ]
        
        for method in connection_methods:
            try:
                logger.info(f"尝试 {method['name']}: {method['uri']}")
                graph = Graph(method['uri'], auth=(username, password))
                # 测试查询
                result = graph.run("RETURN 1 AS test").evaluate()
                logger.info(f"✅ {method['name']} 连接成功！测试结果: {result}")
                return True
            except Exception as e:
                logger.error(f"❌ {method['name']} 连接失败: {str(e)}")
                logger.error(f"错误类型: {type(e).__name__}")
                
        logger.error("所有连接方式均失败")
        return False
        
    except Exception as e:
        logger.error(f"❌ 连接过程中出现错误: {str(e)}")
        logger.error(f"错误类型: {type(e).__name__}")
        return False
    finally:
        logger.info("连接诊断完成")
        logger.info("\n故障排除建议:")
        logger.info("1. 确认Neo4j服务已启动")
        logger.info("2. 检查Neo4j浏览器界面是否可以访问 (默认 http://localhost:7474)")
        logger.info("3. 确认用户名和密码是否正确")
        logger.info("4. 检查Neo4j配置文件中的网络设置")
        logger.info("5. 尝试使用Neo4j Desktop或浏览器重置密码")
        logger.info("6. 检查防火墙设置是否允许端口7687")

if __name__ == "__main__":
    print("=== Neo4j连接诊断工具 ===")
    print("开始测试Neo4j数据库连接...")
    
    # 先等待1秒，确保日志正确输出
    time.sleep(1)
    
    success = test_neo4j_connection()
    
    if success:
        print("\n🎉 连接成功！")
    else:
        print("\n❌ 连接失败，请查看日志获取详细信息")