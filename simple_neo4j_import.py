#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
简化版Neo4j医疗知识图谱数据导入脚本
直接使用Neo4j LOAD CSV命令的方式导入数据
提供执行命令和说明
"""

import os
import sys

def print_welcome():
    """打印欢迎信息"""
    print("=" * 60)
    print("        简化版Neo4j数据导入助手")
    print("=" * 60)
    print("本脚本提供Neo4j数据导入的命令和说明")
    print("请确保Neo4j服务已启动并可访问")
    print("=" * 60)
    print()

def get_data_paths():
    """获取数据文件路径"""
    # 数据文件的绝对路径
    base_dir = os.path.dirname(os.path.abspath(__file__))
    nodes_dir = os.path.join(base_dir, "doctor", "doctor", "nodes")
    relations_dir = os.path.join(base_dir, "doctor", "doctor", "relations")
    
    # 转换为Neo4j可识别的路径格式 (使用正斜杠)
    neo4j_nodes_path = nodes_dir.replace('\\', '/')
    neo4j_relations_path = relations_dir.replace('\\', '/')
    
    return neo4j_nodes_path, neo4j_relations_path

def generate_import_commands(nodes_path, relations_path):
    """生成Neo4j导入命令"""
    commands = []
    
    # 使用Neo4j浏览器执行的命令
    commands.append("""
    # === Neo4j浏览器导入命令 ===
    # 1. 清空数据库(谨慎使用)
    MATCH (n) DETACH DELETE n;
    
    # 2. 导入节点数据
    LOAD CSV WITH HEADERS FROM 'file:///%s/疾病.csv' AS row
    CREATE (d:疾病 {id: row.id, name: row.name});
    
    LOAD CSV WITH HEADERS FROM 'file:///%s/症状.csv' AS row
    CREATE (s:症状 {id: row.id, name: row.name});
    
    LOAD CSV WITH HEADERS FROM 'file:///%s/检查.csv' AS row
    CREATE (c:检查 {id: row.id, name: row.name});
    
    LOAD CSV WITH HEADERS FROM 'file:///%s/药品.csv' AS row
    CREATE (m:药品 {id: row.id, name: row.name});
    
    LOAD CSV WITH HEADERS FROM 'file:///%s/治疗方案.csv' AS row
    CREATE (t:治疗方案 {id: row.id, name: row.name});
    
    LOAD CSV WITH HEADERS FROM 'file:///%s/科室.csv' AS row
    CREATE (dpt:科室 {id: row.id, name: row.name});
    
    LOAD CSV WITH HEADERS FROM 'file:///%s/人群.csv' AS row
    CREATE (p:人群 {id: row.id, name: row.name});
    
    LOAD CSV WITH HEADERS FROM 'file:///%s/并发症.csv' AS row
    CREATE (com:并发症 {id: row.id, name: row.name});
    
    LOAD CSV WITH HEADERS FROM 'file:///%s/预防措施.csv' AS row
    CREATE (prev:预防措施 {id: row.id, name: row.name});
    
    # 3. 创建索引
    CREATE INDEX ON :疾病(name);
    CREATE INDEX ON :症状(name);
    CREATE INDEX ON :检查(name);
    CREATE INDEX ON :药品(name);
    
    # 4. 导入关系数据
    LOAD CSV WITH HEADERS FROM 'file:///%s/疾病-症状.csv' AS row
    MATCH (d:疾病 {id: row.source}), (s:症状 {id: row.target})
    CREATE (d)-[:HAS_SYMPTOM {relation: row.relation}]->(s);
    
    LOAD CSV WITH HEADERS FROM 'file:///%s/疾病-检查.csv' AS row
    MATCH (d:疾病 {id: row.source}), (c:检查 {id: row.target})
    CREATE (d)-[:NEEDS_CHECK {relation: row.relation}]->(c);
    
    LOAD CSV WITH HEADERS FROM 'file:///%s/疾病-药品.csv' AS row
    MATCH (d:疾病 {id: row.source}), (m:药品 {id: row.target})
    CREATE (d)-[:USES_DRUG {relation: row.relation}]->(m);
    
    LOAD CSV WITH HEADERS FROM 'file:///%s/疾病-治疗方案.csv' AS row
    MATCH (d:疾病 {id: row.source}), (t:治疗方案 {id: row.target})
    CREATE (d)-[:HAS_TREATMENT {relation: row.relation}]->(t);
    
    LOAD CSV WITH HEADERS FROM 'file:///%s/疾病-科室.csv' AS row
    MATCH (d:疾病 {id: row.source}), (dpt:科室 {id: row.target})
    CREATE (d)-[:BELONGS_TO_DEPT {relation: row.relation}]->(dpt);
    
    LOAD CSV WITH HEADERS FROM 'file:///%s/疾病-人群.csv' AS row
    MATCH (d:疾病 {id: row.source}), (p:人群 {id: row.target})
    CREATE (d)-[:AFFECTS {relation: row.relation}]->(p);
    
    LOAD CSV WITH HEADERS FROM 'file:///%s/疾病-并发症.csv' AS row
    MATCH (d:疾病 {id: row.source}), (com:并发症 {id: row.target})
    CREATE (d)-[:MAY_CAUSE {relation: row.relation}]->(com);
    
    LOAD CSV WITH HEADERS FROM 'file:///%s/疾病-预防措施.csv' AS row
    MATCH (d:疾病 {id: row.source}), (prev:预防措施 {id: row.target})
    CREATE (d)-[:PREVENTED_BY {relation: row.relation}]->(prev);
    
    LOAD CSV WITH HEADERS FROM 'file:///%s/药品-症状.csv' AS row
    MATCH (m:药品 {id: row.source}), (s:症状 {id: row.target})
    CREATE (m)-[:TREATS {relation: row.relation}]->(s);
    
    LOAD CSV WITH HEADERS FROM 'file:///%s/治疗方案-药品.csv' AS row
    MATCH (t:治疗方案 {id: row.source}), (m:药品 {id: row.target})
    CREATE (t)-[:INCLUDES {relation: row.relation}]->(m);
    
    # 5. 验证导入结果
    MATCH (n) RETURN DISTINCT labels(n) AS NodeTypes, count(n) AS Count;
    MATCH ()-[r]->() RETURN DISTINCT type(r) AS RelationTypes, count(r) AS Count;
    """)
    
    # neo4j-admin import命令 (更高效)
    commands.append("""
    # === neo4j-admin import命令 (命令行方式) ===
    # 请在Neo4j安装目录的bin文件夹中执行
    
    # 首先停止Neo4j服务
    # neo4j stop 或 net stop neo4j
    
    # 然后执行导入命令(请根据实际情况修改路径)
    neo4j-admin import \
      --database=doctest \
      --nodes="%s/疾病.csv" \
      --nodes="%s/症状.csv" \
      --nodes="%s/检查.csv" \
      --nodes="%s/药品.csv" \
      --nodes="%s/治疗方案.csv" \
      --nodes="%s/科室.csv" \
      --nodes="%s/人群.csv" \
      --nodes="%s/并发症.csv" \
      --nodes="%s/预防措施.csv" \
      --relationships="%s/疾病-症状.csv" \
      --relationships="%s/疾病-检查.csv" \
      --relationships="%s/疾病-药品.csv" \
      --relationships="%s/疾病-治疗方案.csv" \
      --relationships="%s/疾病-科室.csv" \
      --relationships="%s/疾病-人群.csv" \
      --relationships="%s/疾病-并发症.csv" \
      --relationships="%s/疾病-预防措施.csv" \
      --relationships="%s/药品-症状.csv" \
      --relationships="%s/治疗方案-药品.csv" \
      --delimiter=,
    
    # 启动Neo4j服务
    # neo4j start 或 net start neo4j
    """)
    
    return commands

def print_important_notes():
    """打印重要说明"""
    print("\n" + "="*60)
    print("               重要说明")
    print("="*60)
    print("1. Neo4j LOAD CSV方法需要将数据文件放在Neo4j的import目录下")
    print("   例如: C:\\Neo4j\\import 或 /var/lib/neo4j/import")
    print()
    print("2. neo4j-admin import方法更高效，但需要停止Neo4j服务")
    print("   并且会创建一个全新的数据库")
    print()
    print("3. 使用Neo4j浏览器时，请访问 http://localhost:7474")
    print("   默认用户名/密码: neo4j/neo4j (首次登录需要修改)")
    print()
    print("4. 如果您使用Docker运行Neo4j，请确保挂载了数据目录")
    print("="*60)

def main():
    """主函数"""
    print_welcome()
    
    # 获取数据路径
    try:
        nodes_path, relations_path = get_data_paths()
        print(f"✓ 数据文件路径:")
        print(f"  节点数据: {nodes_path}")
        print(f"  关系数据: {relations_path}")
        print()
    except Exception as e:
        print(f"✗ 获取数据路径失败: {e}")
        sys.exit(1)
    
    # 生成导入命令
    commands = generate_import_commands(nodes_path, relations_path)
    
    # 打印Neo4j浏览器导入命令
    print("\n【Neo4j浏览器导入方法】")
    print("请复制以下命令到Neo4j浏览器中执行:")
    print("""\n--- 复制以下内容到Neo4j浏览器 ---""")
    print(commands[0] % (nodes_path, nodes_path, nodes_path, nodes_path, 
                        nodes_path, nodes_path, nodes_path, nodes_path, nodes_path, 
                        relations_path, relations_path, relations_path, relations_path, 
                        relations_path, relations_path, relations_path, relations_path, 
                        relations_path, relations_path))
    print("""--- 复制结束 ---\n""")
    
    # 打印neo4j-admin导入命令
    print("\n【neo4j-admin导入方法 (更高效)】")
    print("请在Neo4j的bin目录下执行以下命令:")
    print("""\n--- 复制以下内容到命令行 ---""")
    print(commands[1] % (nodes_path, nodes_path, nodes_path, nodes_path, nodes_path, 
                        nodes_path, nodes_path, nodes_path, nodes_path, 
                        relations_path, relations_path, relations_path, relations_path, 
                        relations_path, relations_path, relations_path, relations_path, 
                        relations_path, relations_path))
    print("""--- 复制结束 ---\n""")
    
    # 打印重要说明
    print_important_notes()
    
    print("\n导入脚本准备完毕！请根据您的Neo4j安装情况选择合适的导入方法。")

if __name__ == "__main__":
    main()