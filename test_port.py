#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单的端口测试脚本
用于检查Neo4j端口是否开放
"""

import socket
import sys

def test_port(host, port):
    """测试指定主机和端口是否可访问"""
    print(f"测试连接到 {host}:{port}...")
    
    try:
        # 创建socket对象
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        # 设置超时时间为5秒
        s.settimeout(5)
        
        # 尝试连接
        result = s.connect_ex((host, port))
        
        if result == 0:
            print(f"✅ 成功: {host}:{port} 端口开放")
            return True
        else:
            print(f"❌ 失败: {host}:{port} 端口未开放或被防火墙阻止")
            print(f"    错误代码: {result}")
            return False
    
    except socket.gaierror:
        print(f"❌ 失败: 无法解析主机名 '{host}'")
        return False
    except socket.error as e:
        print(f"❌ 失败: 连接错误 - {e}")
        return False
    finally:
        # 关闭socket
        s.close()

if __name__ == "__main__":
    print("=== Neo4j端口测试工具 ===")
    print()
    
    # 测试主要的Neo4j端口
    ports_to_test = [
        ("127.0.0.1", 7687, "Neo4j Bolt协议"),
        ("localhost", 7687, "Neo4j Bolt协议(localhost)"),
        ("127.0.0.1", 7474, "Neo4j HTTP界面")
    ]
    
    any_open = False
    
    for host, port, desc in ports_to_test:
        print(f"\n测试 {desc}:")
        if test_port(host, port):
            any_open = True
    
    print("\n=== 测试结果 ===")
    if any_open:
        print("✓ 至少一个端口开放，但可能需要检查Neo4j服务配置")
    else:
        print("✗ 所有测试的端口都未开放")
        print()
        print("请确认:")
        print("1. Neo4j服务已经启动")
        print("2. 防火墙允许访问这些端口")
        print("3. Neo4j配置正确")
    
    sys.exit(0 if any_open else 1)