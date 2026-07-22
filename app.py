"""AI 知识库问答（RAG）演示应用。

运行：
    pip install -r requirements.txt
    streamlit run app.py
首次使用在左侧侧边栏填入 API Key（或设置环境变量 ANTHROPIC_API_KEY / OPENAI_API_KEY）。
不上 Key 也能跑「演示模式」看界面。
"""

import streamlit as st

from retrieval import chunk_text, retrieve
from llm import answer

st.set_page_config(page_title="AI 知识库问答", page_icon="🤖")
st.title("🤖 AI 知识库问答 (RAG Demo)")

with st.sidebar:
    st.header("⚙️ 配置")
    api_key = st.text_input("API Key（也可设环境变量）", type="password")
    provider = st.selectbox("模型供应商", ["anthropic", "openai"])
    uploaded = st.file_uploader("上传文档 (.txt / .md)", type=["txt", "md"])
    pasted = st.text_area("或粘贴文本", height=150)
    if st.button("📥 建立知识库"):
        text = ""
        if uploaded:
            text = uploaded.read().decode("utf-8", errors="ignore")
        elif pasted:
            text = pasted
        if text.strip():
            chunks = chunk_text(text)
            st.session_state["chunks"] = chunks
            st.session_state["src_name"] = uploaded.name if uploaded else "粘贴文本"
            st.success(f"已切分 {len(chunks)} 块")
        else:
            st.warning("请先上传或粘贴内容")

if "chunks" not in st.session_state:
    st.info("👈 先在左侧上传 / 粘贴文档建立知识库，然后开始提问。")
    st.stop()

st.caption(f"当前知识库：{st.session_state.get('src_name', '')}（{len(st.session_state['chunks'])} 块）")

if "history" not in st.session_state:
    st.session_state["history"] = []

for q, a in st.session_state["history"]:
    with st.chat_message("user"):
        st.write(q)
    with st.chat_message("assistant"):
        st.write(a)

if prompt := st.chat_input("向你的知识库提问…"):
    with st.chat_message("user"):
        st.write(prompt)
    with st.chat_message("assistant"):
        with st.spinner("检索 + 生成中…"):
            top = retrieve(prompt, st.session_state["chunks"], top_k=4)
            reply = answer(prompt, top, provider=provider, api_key=api_key or None)
            with st.expander("🔍 检索到的资料块（RAG 透明化）"):
                for i, c in enumerate(top, 1):
                    st.caption(f"块 {i}")
                    st.write(c[:300])
            st.write(reply)
    st.session_state["history"].append((prompt, reply))
