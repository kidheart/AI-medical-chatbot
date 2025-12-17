# Neo4j医疗知识图谱部署与数据导入指南

## 前言

本指南将帮助您完成Neo4j数据库的安装、配置和数据导入流程，以支持医疗知识图谱问答系统的正常运行。

## 一、安装Neo4j数据库

### Windows系统安装

1. **下载Neo4j Desktop**
   - 访问[Neo4j官方网站](https://neo4j.com/download/)
   - 下载适用于Windows的Neo4j Desktop安装包

2. **安装Neo4j Desktop**
   - 运行下载的安装程序
   - 按照安装向导完成安装过程
   - 安装完成后启动Neo4j Desktop

3. **创建Neo4j项目**
   - 在Neo4j Desktop中点击"New Project"创建新项目
   - 为项目命名（例如："Medical Knowledge Graph"）

4. **添加Neo4j数据库**
   - 在项目中点击"Add Database"
   - 选择"Create a Local DBMS"
   - 设置密码为`neo4j`（与.env文件中的配置保持一致）
   - 设置数据库名称或保持默认
   - 选择合适的Neo4j版本（推荐4.x或5.x）
   - 点击"Create"

### Linux系统安装

如果您使用的是Linux系统，可以按照以下步骤安装Neo4j服务器版：

```bash
# 更新包管理器
sudo apt update

# 安装OpenJDK（Neo4j需要Java环境）
sudo apt install openjdk-11-jdk

# 下载并添加Neo4j仓库密钥
wget -O - https://debian.neo4j.com/neotechnology.gpg.key | sudo apt-key add -
echo 'deb https://debian.neo4j.com stable 4.4' | sudo tee -a /etc/apt/sources.list.d/neo4j.list

# 安装Neo4j
sudo apt update
sudo apt install neo4j

# 启动Neo4j服务
sudo systemctl start neo4j

# 设置开机自启
sudo systemctl enable neo4j
```

## 二、配置Neo4j数据库

### 数据库配置（Windows Neo4j Desktop）

1. **启动数据库**
   - 在Neo4j Desktop中选择创建的数据库
   - 点击"Start"

2. **设置初始密码**
   - 数据库首次启动时，默认密码为`neo4j`
   - 启动后点击"Open Browser"
   - 在浏览器界面中，使用默认凭据登录
   - 系统会提示更改密码，请将密码设置为`neo4j`（与.env文件保持一致）

### 数据库配置（Linux）

1. **设置密码**
   - 打开Neo4j浏览器：http://localhost:7474
   - 使用默认用户名`neo4j`和密码`neo4j`登录
   - 将密码修改为`neo4j`

2. **创建doctest数据库**
   - 在Neo4j Browser中执行以下命令创建doctest数据库（如果使用Neo4j 4.x+多数据库功能）：
   ```cypher
   CREATE DATABASE doctest;
   ```
   - 如果使用的是Neo4j 3.x或未启用多数据库功能，可以跳过此步骤，使用默认数据库

## 三、运行数据导入脚本

### 前提条件

确保以下条件已满足：

1. Neo4j数据库服务已成功启动
2. 已安装必要的Python依赖：py2neo, pandas, tqdm, python-dotenv
3. doctor目录下的nodes和relations文件夹包含完整的数据文件

### 执行导入

1. **打开命令行终端**
   - Windows：打开命令提示符或PowerShell
   - Linux：打开终端

2. **导航到项目目录**
   ```bash
   cd d:\xwechat_files\wxid_vryj4hkesnih11_4398\msg\file\2024-09\llm_project
   ```

3. **运行导入脚本**
   ```bash
   python neo4j_import.py
   ```

4. **确认清空数据库**
   - 脚本会询问是否清空现有数据库数据
   - 首次导入时，输入`y`并按回车确认

5. **等待导入完成**
   - 导入过程可能需要一些时间，具体取决于数据量
   - 脚本会显示导入进度和日志信息

## 四、验证导入结果

导入完成后，脚本会自动执行验证步骤。您也可以手动在Neo4j Browser中执行以下命令验证：

1. **检查节点总数**
   ```cypher
   MATCH (n) RETURN count(n) as totalNodes;
   ```

2. **检查关系总数**
   ```cypher
   MATCH ()-[r]->() RETURN count(r) as totalRelations;
   ```

3. **查询示例数据**
   ```cypher
   MATCH (d:Disease)-[:HAS_SYMPTOM]->(s:Symptom) 
   RETURN d.name as 疾病, collect(s.name) as 症状 
   LIMIT 5;
   ```

## 五、启动应用程序

数据导入成功后，可以启动医疗问答应用程序：

```bash
python app.py
```

## 六、常见问题及解决方案

### 1. 连接Neo4j失败

- **问题**：导入脚本提示"Cannot open connection to ConnectionProfile('bolt://localhost:7687')"
- **解决方案**：
  - 确认Neo4j服务是否已启动
  - 检查端口是否被占用
  - 验证防火墙设置是否允许连接
  - 确保.env文件中的连接配置正确

### 2. 密码错误

- **问题**：认证失败
- **解决方案**：
  - 确保Neo4j数据库密码设置为`neo4j`
  - 检查.env文件中的NEO4J_PASSWORD配置

### 3. 数据导入缓慢

- **问题**：导入大量数据时速度较慢
- **解决方案**：
  - 可以修改导入脚本中的batch_size参数（增大批量处理的大小）
  - 关闭不必要的日志记录
  - 确保系统有足够的内存和CPU资源

### 4. 导入过程中断

- **问题**：导入过程中遇到错误而中断
- **解决方案**：
  - 检查日志文件neo4j_import.log获取详细错误信息
  - 修复数据文件中的问题（如格式错误、编码问题等）
  - 重新执行导入脚本

## 七、后续维护

1. **备份数据库**：定期备份Neo4j数据库以防止数据丢失
2. **更新数据**：如需更新知识图谱数据，可以修改CSV文件后重新运行导入脚本
3. **优化查询**：根据实际使用情况调整索引和查询语句

---

希望本指南能够帮助您成功部署Neo4j并导入医疗知识图谱数据。如有其他问题，请参考Neo4j官方文档或寻求技术支持。