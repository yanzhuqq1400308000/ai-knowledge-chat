# 🤖 AI 知识库问答（RAG Demo）

> 上传一份文档，直接向它提问 —— 基于检索增强生成（RAG）的中文问答 Web 应用。
> 纯 Python 实现，零向量数据库依赖，部署到 Streamlit Cloud 即可获得在线演示链接。

[![Deploy to Streamlit Cloud](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://share.streamlit.io)

---

## ✨ 功能特性

- **文档问答**：上传 `.txt` / `.md`（或粘贴文本），切分后基于内容回答，不胡编。
- **透明 RAG**：每次回答都展示「检索到的资料块」，让检索过程可见、可解释。
- **双模型支持**：内置 Anthropic(Claude) 与 OpenAI 切换，一行环境变量即可换模型。
- **演示模式**：未配置 API Key 也能跑通界面，方便截图 / 录 demo 放进作品集。
- **轻量可解释**：检索用关键词重叠度实现，不引入 LangChain / 向量库，代码易读好讲。

## 🛠 技术栈

| 层 | 选型 | 说明 |
|---|---|---|
| 界面 | Streamlit | 快速构建可交互 Web 应用 |
| 大模型 | Anthropic / OpenAI SDK | 通过 `llm.py` 统一封装，可插拔 |
| 检索 | 自研轻量分块 + 关键词召回 | `retrieval.py`，无需向量数据库 |

## 🚀 快速开始

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2.（可选）配置模型 Key —— 不配置也能跑演示模式
export ANTHROPIC_API_KEY=sk-ant-xxxx        # 用 Claude
# 或 export OPENAI_API_KEY=sk-xxxx           # 用 GPT
# 或 export LLM_PROVIDER=openai              # 切换供应商

# 3. 启动
streamlit run app.py
```

打开浏览器 → 左侧上传 `sample_docs/intro.txt` → 点「建立知识库」→ 提问，例如：
> 「帮帮的核心功能有哪些？」 / 「定位不准怎么办？」

## ☁️ 一键部署（拿在线链接写进简历）

1. 把本仓库推到 GitHub（公开）。
2. 打开 https://share.streamlit.io → 关联仓库 → 选 `app.py` → Deploy。
3. 在 Streamlit Cloud 的 Secrets 里填入 `ANTHROPIC_API_KEY = xxx`。
4. 得到形如 `https://xxx.streamlit.app` 的在线地址，可直接发给面试官。

## 📁 目录结构

```
ai-knowledge-chat/
├── app.py              # Streamlit 主程序（界面 + 对话逻辑）
├── retrieval.py        # RAG 检索：分块 + 关键词召回
├── llm.py              # 大模型封装：Anthropic / OpenAI 双支持 + 演示模式
├── requirements.txt
├── sample_docs/        # 示例文档，开箱即问
└── README.md
```

## 💡 设计亮点（面试可讲）

- **RAG 不是黑盒**：用最直观的「分块 + 关键词打分」实现检索，便于解释原理，
  也方便后续升级为向量检索（替换 `retrieve()` 即可，接口不变）。
- **关注点分离**：检索(`retrieval.py`)与生成(`llm.py`)解耦，符合工程化思维。
- **可插拔模型层**：新增模型只需在 `llm.py` 加一个 `_call_xxx()`，对上层透明。

## 🔧 可扩展方向

- 支持 PDF / Word（加 `PyPDF2` / `python-docx` 解析）。
- 关键词召回升级为向量检索（接 `sentence-transformers` 或 Embedding API）。
- 多文档、带引用的答案、对话历史持久化。

---

⭐ 如果对你有启发，欢迎 Star / Fork。
