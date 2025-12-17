#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Neo4j连接测试脚本
用于测试与Neo4j数据库的连接，并根据连接结果提供故障排除建议
"""

from neo4j import GraphDatabase
import getpass
import time

def test_neo4j_connection(uri, username, password):
    """测试Neo4j连接"""
    print(f"正在尝试连接到: {uri}")
    print(f"用户名: {username}")
    
    try:
        # 创建驱动并验证连接
        driver = GraphDatabase.driver(uri, auth=(username, password))
        
        # 测试连接
        with driver.session() as session:
            # 执行简单查询以验证连接
            result = session.run("RETURN 'Connection successful!' AS message")
            for record in result:
                print(f"✅ {record['message']}")
        
        print("\n✅ 成功连接到Neo4j数据库!")
        return driver
    
    except Exception as e:
        print(f"\n❌ 连接失败: {str(e)}")
        print("\n故障排除建议:")
        
        # 根据错误类型提供更具体的建议
        error_str = str(e).lower()
        
        if "authentication" in error_str or "password" in error_str:
            print("1. 密码可能不正确，请确认您首次登录后设置的新密码")
            print("2. 用户名可能错误，请确认正确的用户名")
        elif "connection refused" in error_str or "closed" in error_str:
            print("1. Neo4j服务可能未启动，请确保服务正在运行")
            print("2. 端口7687可能被防火墙阻止")
            print("3. 尝试使用不同的协议(bolt:// 或 neo4j://)")
        elif "no such host" in error_str or "unknown host" in error_str:
            print("1. 主机名/IP地址可能不正确")
            print("2. 确保网络连接正常")
        else:
            print("1. 确保Neo4j服务正在运行")
            print("2. 验证端口7687是否正确")
            print("3. 确认用户名和密码正确")
            print("4. 检查防火墙设置")
            print("5. 尝试使用不同的协议或主机名(localhost vs 127.0.0.1)")
        
        return None

def main():
    print("===== Neo4j连接测试工具 =====")
    print("请输入Neo4j连接信息")
    print()
    
    # 默认值，用户可以直接按回车使用默认值
    default_uri = "bolt://localhost:7687"
    default_username = "neo4j"
    
    # 获取用户输入
    uri = input(f"Neo4j URI [{default_uri}]: ") or default_uri
    username = input(f"用户名 [{default_username}]: ") or default_username
    
    # 安全获取密码，不在屏幕上显示
    password = getpass.getpass(f"密码 (默认首次登录后的新密码): ")
    
    print()
    print("开始连接测试...")
    print("=" * 50)
    
    # 测试连接
    driver = test_neo4j_connection(uri, username, password)
    
    # 如果连接成功，可以执行一些额外的测试
    if driver:
        print("\n额外信息:")
        print("- 推荐使用neo4j-admin import进行大规模数据导入")
        print("- 确保数据文件已正确放置在Neo4j的import目录下")
        print("- 首次使用Neo4j时，建议修改默认密码")
        
        # 关闭驱动
        driver.close()
        print("\n连接已关闭")
    
    print("\n===== 测试完成 =====")
    
if __name__ == "__main__":
    main()