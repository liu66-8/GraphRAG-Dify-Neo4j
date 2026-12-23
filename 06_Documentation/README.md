# 项目文档索引

本目录汇总 GraphRAG-Dify-Neo4j 项目的说明文档与配套材料。项目主文档（简介、架构、数据模型、部署、安全、扩展方向）位于仓库根目录 [`README.md`](../README.md)。

> 项目定位：通用知识图谱问答工程示例，当前以电影知识图谱作为实践数据。核心路径是自然语言 → 只读 Cypher → Neo4j 图查询 → Python 结果解析 → 依据查询上下文生成中文答案。向量检索尚未在该工作流中实际接入，不作为已实现功能描述。

## 文档导航

| 材料 | 路径 | 内容 |
|---|---|---|
| 主文档 | [`../README.md`](../README.md) | 项目简介、架构、数据模型、工作流设计、运行环境、部署恢复、安全检查、测试问题、扩展方向 |
| Cypher 生成提示词 | [`../04_Prompts/cypher_generation_prompt.md`](../04_Prompts/cypher_generation_prompt.md) | LLM 2 的 SYSTEM 提示词：schema、查询规则、模板、安全约束、输出格式 |
| 答案生成提示词 | [`../04_Prompts/answer_generation_prompt.md`](../04_Prompts/answer_generation_prompt.md) | 最终 LLM 的 SYSTEM 提示词：严格依据 `context` 回答 |
| Cypher 清理与校验 | [`../03_Python_Code/clean_cypher.py`](../03_Python_Code/clean_cypher.py) | 清理思考标签/代码围栏，校验 MATCH/RETURN/LIMIT，拦截写入与管理操作 |
| 查询结果解析 | [`../03_Python_Code/parse_neo4j_actors.py`](../03_Python_Code/parse_neo4j_actors.py) | 解析 Neo4j HTTP JSON，提取并去重，组织为 `context` |
| Dify 部署配置 | [`../05_Docker_Config/Dify/dify-config.md`](../05_Docker_Config/Dify/dify-config.md) | Dify 1.21.0 Docker Compose 部署信息与运行服务 |
| Neo4j 配置 | [`../05_Docker_Config/neo4j-config.md`](../05_Docker_Config/neo4j-config.md) | Neo4j 5.26 Community 容器、端口、卷、认证（密码以占位符表示）|
| Ollama 配置 | [`../05_Docker_Config/ollama-config.md`](../05_Docker_Config/ollama-config.md) | 本机 Ollama 模型（`qwen3.5:2b`、`bge-m3:latest`）与容器网络注意事项 |
| Dify Compose 文件 | [`../05_Docker_Config/Dify/`](../05_Docker_Config/Dify/) | `docker-compose.yaml`、`docker-compose.middleware.yaml`、`.env.example` |
| 工作流导出包 | [`../01_Dify_Workflow/`](../01_Dify_Workflow/) | Dify 应用导出包（已脱敏，凭据为占位符，导入后需重新配置）|
| 数据库备份 | [`../02_Neo4j_Database/backup/`](../02_Neo4j_Database/backup/) | Neo4j dump（小型电影示例图谱，已审核无敏感数据）|

## 主题对照（主文档章节）

1. 项目简介 → 主文档 §1
2. 项目背景与目标 → 主文档 §1、§11
3. GraphRAG 技术架构 → 主文档 §2
4. Dify 工作流设计 → 主文档 §4
5. Neo4j 知识图谱结构 → 主文档 §3
6. Cypher 查询生成机制 → 主文档 §4.1、Cypher 生成提示词
7. Python 数据处理机制 → 主文档 §4.2、§4.4、`03_Python_Code/`
8. Ollama 本地模型配置 → 主文档 §5、Ollama 配置文档
9. Docker 部署环境 → 主文档 §5、§7、Dify 配置文档
10. 项目目录说明 → 主文档 §6
11. 安装部署说明 → 主文档 §7
12. 工作流导入说明 → 主文档 §7（步骤 7）
13. 测试问题示例 → 主文档 §9
14. 安全注意事项 → 主文档 §8
15. 后续扩展方向 → 主文档 §10

## 安全提示

公开仓库前请检查所有文件，移除密码、API Key、Token、私有数据和不应公开的备份内容。不要提交 `.env` 或 `.env.backup`。仓库中的工作流导出包与 Neo4j 配置文档已用占位符替换真实凭据；部署时请在本地配置专用测试凭据，不要复用真实环境密码。