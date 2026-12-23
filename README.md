# GraphRAG-Dify-Neo4j

> 基于 Dify、Neo4j 与 Ollama 构建的通用知识图谱问答项目。项目当前以电影知识图谱作为示例数据，展示如何将自然语言问题转换为 Cypher 查询、访问图数据库，并将查询结果组织为自然语言答案。架构可按相同思路扩展到其他领域。

## 1. 项目简介

本项目探索一种结合大语言模型（LLM）与知识图谱（Knowledge Graph）的问答方式：

1. 用户用自然语言提出问题。
2. Dify 工作流调用 LLM，将问题转换为只读 Cypher 查询。
3. Neo4j 执行查询并返回结构化结果。
4. Python 节点解析查询结果，整理为上下文。
5. 最终 LLM 严格依据本次查询上下文生成中文答案。

项目重点是让模型通过图结构中的实体和关系检索信息，而不是仅依赖模型自身记忆回答。

**当前示例领域：电影知识图谱。** 通用化指工作流设计思路可迁移；若更换领域，需要同步调整图谱 schema、查询生成提示词、结果解析逻辑和测试问题。

## 2. 项目架构

```text
用户自然语言问题
        |
        v
     Dify 工作流
        |
        v
LLM：生成只读 Cypher 查询
        |
        v
      Neo4j
  执行图数据查询
        |
        v
Python：解析查询结果
        |
        v
LLM：依据 context 生成答案
        |
        v
    返回用户
```

### 主要组件

| 组件 | 用途 |
|---|---|
| Dify | 编排问答流程、管理 LLM 节点和工具节点 |
| Neo4j 5.x | 存储实体、关系并执行 Cypher 查询 |
| Ollama | 在本机运行大语言模型和向量模型 |
| qwen3.5:2b | 当前配置的本地生成模型 |
| bge-m3:latest | 当前配置的 Embedding 模型 |
| Python | 清理模型输出、解析 Neo4j 返回结果 |

> 说明：当前展示的工作流核心路径是自然语言到 Cypher 的图查询问答。虽然环境中配置了 BGE-M3，但是否已在该工作流中实际执行向量检索，需要以 Dify 工作流节点配置为准；不要将未接入的功能描述为已实现。

## 3. 当前知识图谱数据模型

当前电影示例图谱包含三类节点和三种关系。

### 节点

| 节点标签 | 属性 |
|---|---|
| `Movie` | `movie_id`、`name`、`year` |
| `Person` | `person_id`、`name` |
| `Genre` | `genre_id`、`name` |

### 关系

| 关系 | 方向 | 关系属性 |
|---|---|---|
| `ACTED_IN` | `(Person)-[:ACTED_IN]->(Movie)` | `role` |
| `DIRECTED` | `(Person)-[:DIRECTED]->(Movie)` | 无 |
| `IN_GENRE` | `(Movie)-[:IN_GENRE]->(Genre)` | 无 |

### 示例 Cypher

查询某位演员出演过的电影：

```cypher
MATCH (p:Person)-[r:ACTED_IN]->(m:Movie)
WHERE p.name CONTAINS '摩根·弗里曼'
RETURN p.name AS actor,
       r.role AS role,
       m.name AS movie,
       m.year AS year
LIMIT 20
```

查询电影所属类型：

```cypher
MATCH (m:Movie)-[:IN_GENRE]->(g:Genre)
WHERE m.name CONTAINS '肖申克的救赎'
RETURN m.name AS movie,
       m.year AS year,
       g.name AS genre
LIMIT 20
```

## 4. Dify 工作流设计

工作流当前采用以下逻辑分工：

### 4.1 Cypher 查询生成 LLM

根据当前用户问题和数据库 schema 生成一条只读 Cypher 查询。

主要约束：

- 只使用已定义的节点、属性和关系。
- 使用正确的关系方向。
- 中文实体名称优先保留用户原始写法。
- 使用 `CONTAINS` 进行字符串匹配。
- 查询必须包含 `RETURN` 和 `LIMIT`。
- 不允许生成写入、删除或数据库管理操作。
- 只输出 Cypher，不输出解释或 Markdown 代码围栏。

### 4.2 Python：清理与校验 Cypher

对 LLM 输出进行基础格式处理和校验，例如：

- 检查空输出。
- 清理思考标签和 Markdown 代码围栏。
- 检查 `MATCH`、`RETURN`、`LIMIT`。
- 检查 LIMIT 是否超过 20。
- 拦截常见写入和管理关键字。
- 将整理后的查询传递给后续节点。

**安全提示：** Python 关键字检查属于基础防护，不是完整的 Cypher 安全解析器。生产环境应额外采用只读数据库账号、参数化查询、严格的查询结构白名单和执行超时。不能仅依赖提示词或正则表达式保证安全。

### 4.3 Neo4j 查询节点

将经过校验的 Cypher 发送到 Neo4j，获取实际查询结果。

### 4.4 Python：解析查询结果

解析 Neo4j 返回的 JSON：

- 检查 `errors`。
- 遍历 `results` 和 `data`。
- 提取所需字段。
- 按工作流需要组织为 `context`。
- 对适合去重的名单进行去重。

注意：解析代码必须与实际 Cypher 的返回列保持一致。若查询返回演员、角色、电影和年份，解析器不能只读取第一列，否则会丢失其他查询信息。

### 4.5 最终答案生成 LLM

最终 LLM 必须严格依据本次查询的 `context` 回答：

- 不使用历史查询结果。
- 不补造演员、电影、导演、年份或类型。
- 尽可能完整呈现本次返回的记录。
- 查询失败和查询为空时明确说明。
- 不把有限条查询结果表述为现实世界中的完整名单。

## 5. 本地运行环境

当前记录的开发环境如下：

| 项目 | 配置 |
|---|---|
| 主机系统 | Windows |
| Linux 环境 | WSL2，Ubuntu 24.04 |
| 容器运行环境 | Docker Desktop |
| Dify | 1.21.0，Docker Compose 部署 |
| Neo4j | 5.26 Community |
| Ollama | 安装在 Windows 主机 |
| Neo4j Browser | `http://localhost:7474/browser/` |
| Neo4j Bolt | `localhost:7687` |
| Ollama API（Windows 主机） | `http://localhost:11434` |

### Ollama 模型

| 模型 | 当前用途 | 备注 |
|---|---|---|
| `qwen3.5:2b` | 文本生成与问答 | 本机已安装 |
| `bge-m3:latest` | 文本 Embedding | 本机已安装，向量维度 1024 |

查看本地模型：

```powershell
ollama list
```

检查 Ollama API：

```powershell
Invoke-RestMethod http://localhost:11434/api/tags
```

**容器网络注意：** 在容器中，`localhost` 指向容器自身，不等于 Windows 主机。Dify 容器访问 Windows 上的 Ollama 或 Neo4j 时，应根据 Docker Desktop/WSL 网络环境配置可达的主机地址，并在 Dify 模型供应商或工具配置中使用该地址。不要直接假设容器内的 `localhost:11434` 可用。

## 6. 目录结构

```text
GraphRAG-Dify-Neo4j/
├── 01_Dify_Workflow/       # Dify 工作流导出文件
├── 02_Neo4j_Database/      # Neo4j 数据库备份
│   └── backup/
├── 03_Python_Code/         # Python 处理代码
├── 04_Prompts/             # LLM 系统提示词
│   ├── cypher_generation_prompt.md
│   └── answer_generation_prompt.md
├── 05_Docker_Config/       # Docker、Dify、Neo4j、Ollama 配置说明
│   ├── Dify/
│   ├── neo4j-config.md
│   └── ollama-config.md
├── 06_Documentation/       # 项目文档
│   └── README.md
├── 07_Screenshots/         # 工作流和运行截图（待补充）
├── .gitignore
└── README.md
```

实际文件以仓库中最终整理结果为准。不要为了匹配示例结构而提交不存在的文件。

## 7. 部署与恢复概览

本仓库包含项目配置和备份材料，但不保证将所有服务、数据卷和密钥自动恢复。首次部署或迁移时，请按以下顺序核对：

1. 安装 Docker Desktop，并确认 WSL2 集成正常。
2. 按项目记录部署 Dify 对应版本，并准备本机专用 `.env`。
3. 启动 Neo4j 5.26，并配置本机数据库认证信息。
4. 如需恢复 Neo4j 数据，先确认备份文件有效，再按 Neo4j 5.x 的数据库恢复流程操作。仓库中的 `neo4j.dump` 是小型电影示例图谱备份（schema 与少量示例节点），具体记录以实际运行库为准。
5. 安装并启动 Ollama，拉取所需模型。
6. 配置 Dify 的模型供应商和 Neo4j 连接地址。
7. 在 Dify 中导入工作流包，并核对凭据、变量映射和节点配置。仓库中的导出包已脱敏：HTTP 节点的 `api_key` 与 `Authorization` 头为占位符（`YOUR_NEO4J_PASSWORD` / `YOUR_BASE64_CREDENTIALS`），导入后必须替换为本机 Neo4j 的实际凭据（Basic 头为 `neo4j:密码` 的 base64 编码）。
8. 使用测试问题验证查询生成、Neo4j 执行、结果解析和最终回答。

### 重要提醒

- 不要直接把开发机上的 `.env` 复制到其他机器。
- `.env.example` 是模板，不一定包含当前实例所有必需配置。
- Docker Compose 文件可能引用相对路径、环境变量和 volumes；迁移时要检查依赖文件。
- Neo4j dump 的恢复操作可能覆盖目标数据库，执行前必须备份目标数据。
- Dify 工作流导出包不等于 Dify 全部运行数据、账号、插件和凭据的完整备份。

## 8. GitHub 上传前的安全检查

本项目计划公开到 GitHub。上传前务必检查：

- 不提交 `.env`、`.env.backup`、密码、API Key、Token 或私钥。
- 不提交含真实凭据的连接字符串。
- 不提交个人隐私、机器专属路径或不应公开的数据。
- 检查 Dify 导出包和数据库备份中是否包含敏感信息。
- 本仓库的工作流导出包与 Neo4j 配置文档已脱敏（凭据替换为占位符）；`docker-compose*.yaml` 中保留的长密钥为 Dify 上游公开默认值，生产部署应自行更换。
- 确认是否有权公开数据集、图片、工作流素材及第三方文件。
- 对公开仓库使用专门的测试凭据，不要复用真实环境密码。

建议使用 `.gitignore`：

```gitignore
# Environment and secrets
.env
.env.*
!.env.example
*.pem
*.key
secrets/
credentials/

# Python
__pycache__/
*.py[cod]
.venv/
venv/

# Logs and temporary files
*.log
.tmp/
temp/

# OS/editor
.DS_Store
Thumbs.db
.vscode/
.idea/
```

**注意：** `*.dump`、工作流导出包等文件是否公开，应在检查其内容、体积、授权和敏感信息后再决定。不要因为它们位于项目目录中就默认安全。

## 9. 测试问题示例

当前电影示例图谱可以使用以下问题进行工作流测试：

- 《肖申克的救赎》是哪一年上映的？
- 《肖申克的救赎》有哪些演员？
- 摩根·弗里曼出演过哪些电影？
- 弗兰克·达拉邦特导演过哪些电影？
- 《肖申克的救赎》属于什么电影类型？
- 摩根·弗里曼出演过的电影中，哪些是剧情片？

测试时应核对 Cypher 是否符合 schema、Neo4j 是否返回预期记录、Python 是否完整解析所有返回列，以及最终回答是否忠实于 `context`。

## 10. 后续可扩展方向

- 将电影 schema 替换为其他行业或业务领域的实体关系模型。
- 为不同领域维护独立的 schema 和查询生成提示词。
- 增加查询模板与自动化测试用例。
- 使用只读数据库账号和更严格的查询 AST/白名单校验。
- 完善多记录、多字段的通用结果解析器。
- 评估向量检索与图查询结合的混合检索方案。
- 增加部署脚本、版本锁定和备份恢复演练。

## 11. 项目定位

本项目是一个用于学习和实践的 GraphRAG/知识图谱问答工程示例，重点展示 Dify 工作流编排、Neo4j 图查询、本地 Ollama 模型调用及 Python 数据处理之间的协作方式。

当前数据模型以电影领域为例；要应用到其他领域，需要替换相应知识图谱数据模型、提示词、解析逻辑和测试集。
