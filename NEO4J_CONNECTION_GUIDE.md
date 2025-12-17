# Neo4j 连接与数据导入指南

## 🔍 问题分析

从测试结果和Neo4j浏览器截图可以看出，您已成功部署了Neo4j数据库并能通过浏览器访问。主要问题是：

1. **密码认证失败** - Neo4j首次登录后会要求修改默认密码`neo4j`
2. **Python脚本需要正确的连接参数** - 包括正确的URI、用户名和密码

## 🚀 快速连接步骤

### 1. 更新连接密码

请按照以下步骤修改`neo4j_import.py`文件中的密码配置：

```python
# 打开 neo4j_import.py 文件
# 找到 get_neo4j_graph() 函数
# 将密码更新为您在Neo4j浏览器中设置的实际密码
def get_neo4j_graph():
    # ...
    # ⚠️ 重要：请更新为您在Neo4j浏览器中设置的新密码 ⚠️
    password = "YOUR_ACTUAL_PASSWORD"  # 请修改此行！
    # ...
```

### 2. 验证连接

更新密码后，运行以下命令测试连接：

```bash
python neo4j_import.py
```

## 📊 数据导入选项

### 选项1: 使用Python脚本导入（推荐）

1. 确保密码配置正确
2. 运行导入脚本：
   ```bash
   python neo4j_import.py
   ```

### 选项2: 使用Neo4j浏览器导入

1. 访问 http://localhost:7474
2. 使用您设置的凭据登录
3. 复制并执行以下命令（已自动生成）：

   ```cypher
   # 清空数据库(谨慎使用)
   MATCH (n) DETACH DELETE n;
   
   # 导入节点数据
   LOAD CSV WITH HEADERS FROM 'file:///[数据路径]/疾病.csv' AS row
   CREATE (d:疾病 {id: row.id, name: row.name});
   
   # 导入其他节点和关系...
   ```

### 选项3: 使用neo4j-admin命令（高性能）

在Neo4j安装目录的bin文件夹中执行：

```bash
# 首先停止Neo4j服务
neo4j stop

# 执行导入命令
neo4j-admin import \
  --database=doctest \
  --nodes="[数据路径]/疾病.csv" \
  --nodes="[数据路径]/症状.csv" \
  # 其他节点和关系...

# 启动服务
neo4j start
```

## ⚠️ 重要提示

1. **密码设置** - Neo4j首次登录必须修改默认密码`neo4j`
2. **数据路径** - LOAD CSV命令需要数据文件放在Neo4j的import目录下
3. **端口配置** - 默认连接端口为7687，Web界面端口为7474
4. **防火墙设置** - 确保这些端口未被防火墙阻止

## 🛠️ 故障排除

### 连接错误

- **认证失败** - 检查密码是否正确
- **连接被拒绝** - 确认Neo4j服务正在运行
- **端口错误** - 验证Neo4j是否监听在端口7687

### 导入错误

- **文件未找到** - 确保CSV文件路径正确
- **内存不足** - 对于大数据集，考虑使用neo4j-admin导入
- **CSV格式错误** - 检查CSV文件格式是否正确（逗号分隔，UTF-8编码）

## 📋 连接参数参考

```
- 协议: bolt://
- 主机: localhost 或 127.0.0.1
- 端口: 7687
- 用户名: neo4j
- 密码: [您设置的新密码]
```

---

完成以上配置后，您应该能够成功连接Neo4j并导入医疗知识图谱数据。如有任何问题，请参考错误信息或联系支持。