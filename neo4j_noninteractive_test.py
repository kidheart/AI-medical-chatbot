#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Neo4j非交互式连接测试脚本
使用常见配置组合自动测试与Neo4j数据库的连接
"""

from neo4j import GraphDatabase
import time

def test_single_connection(uri, username, password, label):
    """测试单个Neo4j连接配置"""
    print(f"\n[{label}] 测试连接: {uri}")
    print(f"用户名: {username}, 密码: {'*' * len(password)}")
    
    try:
        start_time = time.time()
        driver = GraphDatabase.driver(uri, auth=(username, password))
        
        # 验证连接
        driver.verify_connectivity()
        
        # 执行简单查询
        with driver.session() as session:
            result = session.run("RETURN 'Connection successful!' AS message")
            for record in result:
                print(f"✅ 连接成功: {record['message']}")
        
        elapsed = time.time() - start_time
        print(f"连接耗时: {elapsed:.2f} 秒")
        
        driver.close()
        return True
    
    except Exception as e:
        print(f"❌ 连接失败: {str(e)}")
        return False

def main():
    print("===== Neo4j非交互式连接测试 =====")
    print("正在尝试使用常见配置组合测试连接...")
    print("=" * 60)
    
    # 常见的连接配置组合
    configs = [
        # (uri, username, password, label)
        ("bolt://localhost:7687", "neo4j", "neo4j", "配置1"),  # 默认密码
        ("bolt://127.0.0.1:7687", "neo4j", "neo4j", "配置2"),  # 使用IP地址
        ("bolt://localhost:7687", "neo4j", "123456", "配置3"),  # 常见密码
        ("bolt://localhost:7687", "neo4j", "password", "配置4"), # 常见密码
        ("neo4j://localhost:7687", "neo4j", "neo4j", "配置5"), # neo4j协议
    ]
    
    # 测试所有配置
    successful = False
    for uri, username, password, label in configs:
        if test_single_connection(uri, username, password, label):
            successful = True
            break
    
    print("\n" + "=" * 60)
    print("连接测试完成!")
    
    if successful:
        print("\n✅ 已找到可工作的连接配置!")
        print("\n请将此配置更新到您的neo4j_import.py文件中:")
        print(f"- URI: {uri}")
        print(f"- 用户名: {username}")
        print(f"- 密码: {password}")
    else:
        print("\n❌ 所有测试配置均失败")
        print("\n故障排除建议:")
        print("1. 确认Neo4j服务已启动")
        print("2. 检查是否已修改默认密码(首次登录必须修改)")
        print("3. 验证端口7687是否开放")
        print("4. 检查防火墙设置")
        print("5. 确认Neo4j浏览器是否可以访问 http://localhost:7474")
        print("\n提示: 使用Neo4j浏览器登录后，可以在设置中查看正确的连接参数")
    
    print("\n===== 测试结束 =====")

if __name__ == "__main__":
    main()