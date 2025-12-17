# 🏥 AI Medical Chatbot (医疗问诊机器人)

> 基于知识图谱 (Neo4j) + RAG (检索增强生成) 技术的垂直领域医疗问答 AI。

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.17959855.svg)](https://doi.org/10.5281/zenodo.17959855)

## 📖 项目简介 (Introduction)

本项目通过结合 **知识图谱** 的结构化知识与 **RAG** 的非结构化文本检索能力，解决通用大模型在医疗领域的“幻觉”问题。系统构建了包含 2.2 万+ 医疗实体和 20 万+ 关系的知识库，能提供更准确、可解释的医疗问答服务。

## ✨ 核心亮点 (Highlights)

*   **🧠 庞大的知识库**：内置 22,462 个医疗实体（疾病、药物、症状等）和 196,232 条关系边。
*   **⛓️ 混合检索架构**：同时融合 **向量检索 (ChromaDB)** 与 **图谱查询 (Neo4j)**，兼顾广度与深度。
*   **💰 智能路由优化**：基于实体识别的智能分流策略，降低 70% 的 LLM 调用成本。
*   **🔍 透明度设计 (Trust UX)**：实时展示 AI 的思考路径和参考数据来源，建立用户信任。

## 🛠️ 技术栈 (Tech Stack)

*   **大模型 (LLM)**: OpenAI / Baichuan (可切换)
*   **开发框架**: LangChain
*   **图数据库**: Neo4j (存储结构化医疗知识)
*   **向量数据库**: ChromaDB (存储非结构化文档)
*   **Web 界面**: Gradio

## 🚀 快速开始 (Quick Start)

### 1. 环境准备
确保已安装 Python 3.8+ 和 Neo4j。

```bash
# 克隆项目
git clone https://github.com/kidheart/AI-medical-chatbot.git
cd AI-medical-chatbot

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置数据库
1.  启动 **Neo4j** 服务。
2.  修改环境变量或配置 (参考 `.env.example` 或 `config.py`)。
3.  导入数据：
    ```bash
    python neo4j_import.py
    ```

### 3. 运行应用
```bash
python app_final.py
```
访问浏览器 `http://127.0.0.1:7860` 即可使用。

## 📂 目录结构 (Structure)

```text
├── agent.py            # 智能体核心逻辑 (RAG & Tool Selection)
├── service.py          # 业务服务层
├── app_final.py        # Gradio 前端入口
├── config.py           # 配置与 Prompt 模板
├── data/               # 原始数据文件
└── neo4j_import.py     # 图数据库导入脚本
```

## ⚠️ 免责声明 (Disclaimer)

本系统仅供学术研究和技术展示使用，输出内容的准确性取决于底层大模型和数据源。**不构成任何医疗建议**。如有身体不适，请前往正规医院就诊。

---
**开发者**: 韩岳责
