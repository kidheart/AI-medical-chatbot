#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Neo4j医疗知识图谱数据导入脚本
用于导入doctor目录下的nodes和relations CSV文件到Neo4j数据库
"""

import os
import sys
from py2neo import Graph, Node, Relationship, Transaction
from dotenv import load_dotenv
import pandas as pd
import logging
from tqdm import tqdm
import time

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("neo4j_import.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# 加载环境变量
load_dotenv()

def get_neo4j_graph():
    """
    获取Neo4j数据库连接
    从环境变量读取连接配置，使用bolt协议连接
    
    Returns:
        Graph: py2neo Graph对象
        
    Raises:
        Exception: 连接失败时抛出异常
    """
    try:
        # 从环境变量读取连接配置
        uri = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
        username = os.getenv('NEO4J_USERNAME', 'neo4j')
        password = os.getenv('NEO4J_PASSWORD', 'neo4j')
        
        # 验证bolt协议配置
        if not uri.startswith('bolt://'):
            logger.warning(f"URI不是bolt协议: {uri}，建议使用bolt://协议")
        
        logger.info(f"尝试连接到Neo4j数据库: {uri}")
        logger.info(f"用户名: {username}")
        logger.info("使用bolt协议连接...")
        
        # 创建数据库连接
        graph = Graph(uri, auth=(username, password))
        
        # 执行连接测试查询以验证连接有效性
        logger.info("执行连接测试查询...")
        result = graph.run("RETURN 'Connection successful' AS connection_test, 1+1 AS test_calc")
        test_data = result.data()
        
        if test_data and len(test_data) > 0:
            test_value = test_data[0].get('connection_test')
            test_calc = test_data[0].get('test_calc')
            logger.info(f"✓ 成功连接到Neo4j数据库！")
            logger.info(f"✓ 连接测试结果: {test_value}")
            logger.info(f"✓ 计算测试结果: {test_calc}")
            
            # 获取数据库版本信息
            version_result = graph.run("CALL dbms.components() YIELD name, versions RETURN name, versions[0] as version")
            version_data = version_result.data()
            if version_data and len(version_data) > 0:
                db_name = version_data[0].get('name', 'Unknown')
                db_version = version_data[0].get('version', 'Unknown')
                logger.info(f"✓ 数据库信息: {db_name} {db_version}")
        else:
            logger.warning("连接测试查询返回空结果，但连接似乎成功")
        
        return graph
        
    except Exception as e:
        logger.error(f"连接Neo4j数据库失败: {str(e)}")
        logger.error(f"详细错误类型: {type(e).__name__}")
        
        # 根据错误类型提供更具体的建议
        error_str = str(e).lower()
        if "unauthorized" in error_str or "authentication" in error_str:
            logger.error("\n🔑 密码认证失败！")
            logger.error("请按照以下步骤操作:")
            logger.error("1. 检查 .env 文件中的 NEO4J_PASSWORD 配置")
            logger.error("2. 确保密码与Neo4j数据库中设置的密码一致")
            logger.error("3. 如果是首次使用，默认密码为 'neo4j'，首次登录后必须修改")
            logger.error(f"4. 当前配置: URI={uri}, USERNAME={username}")
        elif "connection refused" in error_str or "failed to establish connection" in error_str:
            logger.error("\n🔌 连接被拒绝！")
            logger.error("故障排除步骤:")
            logger.error("1. 确保Neo4j服务已启动")
            logger.error("2. 检查Neo4j是否监听在端口7687 (bolt协议默认端口)")
            logger.error("3. 验证URI配置是否正确")
            logger.error(f"4. 当前URI: {uri}")
            logger.error("5. 尝试在浏览器访问 http://localhost:7474 确认Neo4j是否运行")
        else:
            logger.error("\n❌ 连接失败！")
            logger.error("故障排除步骤:")
            logger.error("1. 确保Neo4j服务已启动")
            logger.error("2. 检查 .env 文件中的连接配置是否正确")
            logger.error("3. 验证用户名密码是否正确")
            logger.error("4. 检查防火墙设置是否允许连接")
            logger.error("5. 确认使用的是bolt协议 (bolt://)")
            logger.error(f"6. 当前配置: URI={uri}, USERNAME={username}")
        raise

def clear_database(graph):
    """
    清空数据库中的所有节点和关系
    
    Args:
        graph: Neo4j数据库连接对象
        
    Raises:
        Exception: 清空操作失败时抛出异常
    """
    try:
        logger.info("开始清空数据库中的现有数据...")
        logger.info("执行Cypher查询: MATCH (n) DETACH DELETE n")
        
        # 先统计要删除的数据量
        node_count = graph.run("MATCH (n) RETURN count(n) as count").evaluate()
        rel_count = graph.run("MATCH ()-[r]->() RETURN count(r) as count").evaluate()
        logger.info(f"准备删除 {node_count} 个节点和 {rel_count} 个关系")
        
        # 执行删除操作
        graph.run("MATCH (n) DETACH DELETE n")
        
        # 验证删除结果
        remaining_nodes = graph.run("MATCH (n) RETURN count(n) as count").evaluate()
        if remaining_nodes == 0:
            logger.info("✓ 数据库清空完成，所有节点和关系已删除")
        else:
            logger.warning(f"⚠️ 数据库清空后仍有 {remaining_nodes} 个节点残留")
            
    except Exception as e:
        logger.error(f"❌ 清空数据库失败: {str(e)}")
        logger.error(f"错误类型: {type(e).__name__}")
        logger.error("故障排除步骤:")
        logger.error("1. 检查是否有足够的数据库权限")
        logger.error("2. 确认数据库连接是否正常")
        logger.error("3. 检查是否有其他进程正在使用数据库")
        logger.error("4. 尝试重启Neo4j服务后再试")
        raise

def import_nodes(graph, nodes_dir):
    """导入节点数据"""
    logger.info(f"开始导入节点数据，目录: {nodes_dir}")
    
    # 定义节点文件和对应的标签
    node_files = {
        'Disease.csv': 'Disease',
        'Drug.csv': 'Drug',
        'Symptom.csv': 'Symptom',
        'Category.csv': 'Category',
        'Department.csv': 'Department',
        'Check.csv': 'Check',
        'Medicine.csv': 'Medicine',
        'Food.csv': 'Food',
        'Producer.csv': 'Producer'
    }
    
    total_nodes = 0
    
    for csv_file, label in node_files.items():
        file_path = os.path.join(nodes_dir, csv_file)
        if not os.path.exists(file_path):
            logger.warning(f"节点文件不存在: {file_path}，跳过")
            continue
            
        try:
            logger.info(f"开始导入节点文件: {csv_file}，标签: {label}")
            
            # 使用pandas分批读取大文件
            batch_size = 1000
            node_count = 0
            
            # 先读取表头了解字段结构
            df_sample = pd.read_csv(file_path, nrows=1)
            fields = df_sample.columns.tolist()
            logger.info(f"节点{label}的字段: {fields}")
            
            # 分批导入数据
            for chunk in tqdm(pd.read_csv(file_path, chunksize=batch_size), desc=f"导入{label}节点"):
                chunk = chunk.fillna('')  # 填充空值
                
                # 开始事务
                tx = graph.begin()
                try:
                    for _, row in chunk.iterrows():
                        # 创建节点属性字典
                        properties = {}
                        for field in fields:
                            properties[field] = str(row[field]) if pd.notna(row[field]) else ''
                        
                        # 创建节点
                        node = Node(label, **properties)
                        tx.create(node)
                        node_count += 1
                    
                    # 提交事务
                    tx.commit()
                    
                except Exception as e:
                    tx.rollback()
                    logger.error(f"导入批次失败: {str(e)}")
                    raise
            
            total_nodes += node_count
            logger.info(f"节点文件{csv_file}导入完成，共导入{node_count}个节点")
            
        except Exception as e:
            logger.error(f"导入节点文件{csv_file}时出错: {str(e)}")
            raise
    
    logger.info(f"所有节点导入完成，共导入{total_nodes}个节点")
    return total_nodes

def import_relations(graph, relations_dir):
    """导入关系数据"""
    logger.info(f"开始导入关系数据，目录: {relations_dir}")
    
    # 定义关系文件和对应的关系类型
    relation_files = {
        'DISEASE_SYMPTOM.csv': ('Disease', 'Symptom', 'HAS_SYMPTOM'),
        'DISEASE_CATEGORY.csv': ('Disease', 'Category', 'BELONGS_TO'),
        'DISEASE_DEPARTMENT.csv': ('Disease', 'Department', 'BELONGS_TO_DEPARTMENT'),
        'DISEASE_CHECK.csv': ('Disease', 'Check', 'NEED_CHECK'),
        'DISEASE_DRUG.csv': ('Disease', 'Drug', 'RECOMMEND_DRUG'),
        'DISEASE_MEDICINE.csv': ('Disease', 'Medicine', 'RECOMMEND_MEDICINE'),
        'DISEASE_FOOD.csv': ('Disease', 'Food', 'RECOMMEND_FOOD'),
        'DRUG_PRODUCER.csv': ('Drug', 'Producer', 'PRODUCED_BY'),
        'DRUG_DEPARTMENT.csv': ('Drug', 'Department', 'USE_IN_DEPARTMENT'),
        'MEDICINE_DEPARTMENT.csv': ('Medicine', 'Department', 'USE_IN_DEPARTMENT')
    }
    
    total_relations = 0
    
    for csv_file, (source_label, target_label, rel_type) in relation_files.items():
        file_path = os.path.join(relations_dir, csv_file)
        if not os.path.exists(file_path):
            logger.warning(f"关系文件不存在: {file_path}，跳过")
            continue
            
        try:
            logger.info(f"开始导入关系文件: {csv_file}，关系类型: {rel_type}")
            
            # 读取关系数据
            df = pd.read_csv(file_path)
            df = df.fillna('')
            
            # 获取源节点和目标节点的ID列名（假设第一列为源，第二列为目标）
            columns = df.columns.tolist()
            if len(columns) < 2:
                logger.error(f"关系文件{csv_file}格式错误，需要至少两列")
                continue
            
            source_id_col = columns[0]
            target_id_col = columns[1]
            
            logger.info(f"关系映射: {source_label}({source_id_col}) -[{rel_type}]-> {target_label}({target_id_col})")
            
            # 分批处理关系
            batch_size = 1000
            relation_count = 0
            
            for i in tqdm(range(0, len(df), batch_size), desc=f"导入{rel_type}关系"):
                chunk = df.iloc[i:i+batch_size]
                
                # 开始事务
                tx = graph.begin()
                try:
                    for _, row in chunk.iterrows():
                        source_id = str(row[source_id_col])
                        target_id = str(row[target_id_col])
                        
                        # 查询源节点和目标节点
                        # 注意：这里假设节点有name或id属性作为唯一标识，根据实际情况调整
                        source_node = tx.run(
                            f"MATCH (n:{source_label}) WHERE n.name = $id OR n.id = $id RETURN n LIMIT 1", 
                            id=source_id
                        ).evaluate()
                        
                        target_node = tx.run(
                            f"MATCH (n:{target_label}) WHERE n.name = $id OR n.id = $id RETURN n LIMIT 1", 
                            id=target_id
                        ).evaluate()
                        
                        # 如果两个节点都存在，则创建关系
                        if source_node and target_node:
                            rel = Relationship(source_node, rel_type, target_node)
                            tx.create(rel)
                            relation_count += 1
                        else:
                            if not source_node:
                                logger.debug(f"未找到源节点 {source_label}:{source_id}")
                            if not target_node:
                                logger.debug(f"未找到目标节点 {target_label}:{target_id}")
                    
                    # 提交事务
                    tx.commit()
                    
                except Exception as e:
                    tx.rollback()
                    logger.error(f"导入关系批次失败: {str(e)}")
                    raise
            
            total_relations += relation_count
            logger.info(f"关系文件{csv_file}导入完成，共导入{relation_count}个关系")
            
        except Exception as e:
            logger.error(f"导入关系文件{csv_file}时出错: {str(e)}")
            raise
    
    logger.info(f"所有关系导入完成，共导入{total_relations}个关系")
    return total_relations

def create_indexes(graph):
    """创建索引以提高查询性能"""
    logger.info("开始创建索引...")
    
    # 为常见的节点类型创建索引
    indexes = [
        ('Disease', 'name'),
        ('Symptom', 'name'),
        ('Drug', 'name'),
        ('Medicine', 'name'),
        ('Department', 'name'),
        ('Category', 'name'),
        ('Check', 'name'),
        ('Food', 'name'),
        ('Producer', 'name')
    ]
    
    for label, property_name in indexes:
        try:
            # 检查索引是否已存在
            existing_indexes = list(graph.run(
                "SHOW INDEXES WHERE label = $label AND properties = [$property]", 
                label=label, property=property_name
            ))
            
            if not existing_indexes:
                graph.run(
                    f"CREATE INDEX IF NOT EXISTS FOR (n:{label}) ON (n.{property_name})"
                )
                logger.info(f"创建索引: {label}.{property_name}")
            else:
                logger.info(f"索引已存在: {label}.{property_name}")
        except Exception as e:
            logger.error(f"创建索引 {label}.{property_name} 失败: {str(e)}")
    
    logger.info("索引创建完成")

def verify_import(graph):
    """验证导入结果"""
    logger.info("开始验证导入结果...")
    
    # 统计节点总数
    node_count = graph.run("MATCH (n) RETURN count(n) as count").evaluate()
    logger.info(f"数据库中的节点总数: {node_count}")
    
    # 统计关系总数
    rel_count = graph.run("MATCH ()-[r]->() RETURN count(r) as count").evaluate()
    logger.info(f"数据库中的关系总数: {rel_count}")
    
    # 统计各类型节点数量
    logger.info("各类型节点数量:")
    node_types = ['Disease', 'Symptom', 'Drug', 'Medicine', 'Department', 'Category', 'Check', 'Food', 'Producer']
    for node_type in node_types:
        count = graph.run(f"MATCH (n:{node_type}) RETURN count(n) as count").evaluate()
        if count > 0:
            logger.info(f"  {node_type}: {count}")
    
    # 统计各类型关系数量
    logger.info("各类型关系数量:")
    rel_types = ['HAS_SYMPTOM', 'BELONGS_TO', 'BELONGS_TO_DEPARTMENT', 'NEED_CHECK', 
                'RECOMMEND_DRUG', 'RECOMMEND_MEDICINE', 'RECOMMEND_FOOD', 
                'PRODUCED_BY', 'USE_IN_DEPARTMENT']
    for rel_type in rel_types:
        count = graph.run(f"MATCH ()-[r:{rel_type}]->() RETURN count(r) as count").evaluate()
        if count > 0:
            logger.info(f"  {rel_type}: {count}")
    
    # 执行一个简单的查询测试
    sample_query = "MATCH (d:Disease)-[:HAS_SYMPTOM]->(s:Symptom) RETURN d.name as 疾病, collect(s.name) as 症状 LIMIT 5"
    logger.info(f"执行示例查询: {sample_query}")
    results = graph.run(sample_query).data()
    for i, result in enumerate(results, 1):
        logger.info(f"  示例 {i}: 疾病='{result['疾病']}', 症状={result['症状']}")
    
    logger.info("导入验证完成")

def main():
    """主函数"""
    logger.info("开始Neo4j医疗知识图谱数据导入")
    start_time = time.time()
    
    try:
        # 获取Neo4j连接
        graph = get_neo4j_graph()
        
        # 清空数据库
        if input("是否清空现有数据库中的数据？(y/n): ").lower() == 'y':
            clear_database(graph)
        else:
            logger.info("跳过清空数据库操作")
        
        # 定义数据目录
        base_dir = os.path.dirname(os.path.abspath(__file__))
        # 根据实际目录结构，nodes和relations位于doctor/doctor/目录下
        doctor_dir = os.path.join(base_dir, 'doctor', 'doctor')
        nodes_dir = os.path.join(doctor_dir, 'nodes')
        relations_dir = os.path.join(doctor_dir, 'relations')
        
        logger.info(f"节点数据目录: {nodes_dir}")
        logger.info(f"关系数据目录: {relations_dir}")
        
        # 验证数据目录
        if not os.path.exists(nodes_dir):
            raise FileNotFoundError(f"节点数据目录不存在: {nodes_dir}")
        if not os.path.exists(relations_dir):
            raise FileNotFoundError(f"关系数据目录不存在: {relations_dir}")
        
        # 导入节点
        import_nodes(graph, nodes_dir)
        
        # 导入关系
        import_relations(graph, relations_dir)
        
        # 创建索引
        create_indexes(graph)
        
        # 验证导入
        verify_import(graph)
        
        end_time = time.time()
        logger.info(f"数据导入完成，总耗时: {end_time - start_time:.2f}秒")
        logger.info("医疗知识图谱数据已成功导入到Neo4j数据库中！")
        
    except Exception as e:
        logger.error(f"数据导入失败: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    # 显示配置提示
    print("\n" + "="*70)
    print("⚠️  重要提示 ⚠️")
    print("请确保您已在 .env 文件中配置了正确的Neo4j连接参数:")
    print("  - NEO4J_URI (默认: bolt://localhost:7687)")
    print("  - NEO4J_USERNAME (默认: neo4j)")
    print("  - NEO4J_PASSWORD (请设置为您的实际密码)")
    print("Neo4j首次登录后必须修改默认密码 'neo4j'")
    print("="*70 + "\n")
    
    main()