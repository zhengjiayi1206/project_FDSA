项目说明
- 本仓库聚合了两个核心能力：① 基于本地法规文档（`knowledge_files/*.docx`）的向量化检索与问答；② 通过 MCP（Model Context Protocol）把检索能力暴露给大模型，实现“模型调用工具”式的法律问答。
- 组件拆分：`RetrieverClass.py` 负责切分法规、摘要生成、嵌入入库与检索；`mcp_server.py` 将检索封装为 MCP 工具；`agent.py` 示例如何用 OpenAI 兼容接口调用 MCP；`multi-agent.py` 是最小化多智能体演示；`law_train.py` 展示 QLoRA 微调流程。
- 知识库示例放在 `knowledge_files/`，启动后会把对应法条切分并写入本地 Chroma 向量库（默认 `./chroma_db`）。首次构建耗时较长，后续会直接复用。

环境准备
- Python 3.10+。
- 建议依赖（可按需安装）：`python-docx`, `chromadb`, `pandas`, `langchain`, `langchain-openai`, `openai`, `mcp`, `fastmcp`, `uuid`, `asyncio`, `torch`（用于训练脚本），以及 Qwen 相关模型依赖。
- 如需运行 `law_train.py`，还需 `accelerate`, `peft`, `bitsandbytes`, `transformers`, `trl`, `datasets`, `evaluate` 等深度学习依赖，并准备好本地模型与训练数据。

快速开始：检索与工具调用
1) 准备知识库：将待检索的法规 docx 放入 `knowledge_files/`，或直接使用示例（刑法、民法典、劳动法等）。`mcp_server.py` 默认读取 `中华人民共和国刑法_20201226.docx`，如需更换请修改文件路径。
2) 启动 MCP 服务器：`python mcp_server.py`（stdio 模式）。首次运行会自动切分文本、生成摘要并向量化写入 `./chroma_db`。
3) 调用示例（agent 模式）：运行 `python agent.py`。示例中会调用本地兼容 OpenAI 接口的 `qlora` 模型，并可在需要时让模型调用 `query_law(question, type)` MCP 工具。
   - `type` 取值：`summary`（整篇总结）、`partial_summary`（局部总结）、`segment`（局部检索，默认）、`chunk`（粗粒度块）。
4) 直接检索（无需 MCP）：在 Python 里
   ```python
   import asyncio
   from RetrieverClass import Retriever

   retriever = asyncio.run(Retriever.create("./knowledge_files/中华人民共和国刑法_20201226.docx"))
   df = retriever.query("正当防卫的适用条件？", type="segment", n_results=5)
   print(df)  # pandas DataFrame，含相似度与文本
   ```

文件与目录
- `RetrieverClass.py`：文档读取、切分（chunk+segment）、异步摘要、嵌入写入/检索（Chroma）。
- `AiClass.py`：基于 `langchain_openai.ChatOpenAI` 的异步调用与 embedding 示例。
- `mcp_server.py`：注册 `query_law` MCP 工具；默认使用刑法文档；运行后暴露 stdio 接口。
- `agent.py`：示范如何在聊天循环中列出 MCP 工具并让模型调用（当前示例使用本地 `qlora` 服务，可改为云端模型）。
- `multi-agent.py`：最小多智能体路由示例。
- `law_train.py`：Qwen3-14B 的 QLoRA 微调脚本（含数据准备、tokenize、Trainer 配置）。
- `prompt/summary.txt`：摘要提示词模板，`RetrieverClass` 用其生成局部/全局摘要。
- `knowledge_files/`：示例法规 docx；运行后向量存储在 `chroma_db/`。

配置与注意事项
- API 密钥：代码中存在演示用的明文 key/URL，请在生产环境改为环境变量或安全配置，避免泄露。
- 本地模型：`agent.py` 默认指向 `http://127.0.0.1:6006/v1`（兼容 OpenAI 协议的本地隧道/服务），根据实际部署调整 `MODEL` 与 `base_url`。
- 重新构建索引：删除 `./chroma_db` 或修改 `collection_name` 后重启 `mcp_server.py`，会重新切分与入库。
- 日志：`mcp_server.py` 中已降低 Chroma 的日志等级；可按需调整。

训练（可选）
- 参考 `law_train.py`：准备好 HF Dataset（`./dataset_sft/train|test`），本地模型目录（`MODEL_PATH`），再运行脚本进行 QLoRA 微调。脚本示例使用 Qwen3-14B，需足够显存并安装 GPU 相关依赖。

常见命令
- 启动 MCP：`python mcp_server.py`
- 调用示例代理：`python agent.py`
- 快速检索（纯 Python 调用）：见“快速开始”中的示例代码
