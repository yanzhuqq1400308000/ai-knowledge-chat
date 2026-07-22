"""大模型调用封装：同时支持 Anthropic(Claude) 与 OpenAI，方便切换。

没填 Key 时进入「演示模式」，返回标注过的模拟回答——这样即使没有 API Key
也能把界面跑起来截图、录 demo，放进作品集。
"""

import os
from typing import List


def answer(query: str, context_chunks: List[str], provider: str = None, api_key: str = None) -> str:
    """结合检索到的上下文块，让大模型生成回答。

    provider: 'anthropic' 或 'openai'，默认读环境变量 LLM_PROVIDER（缺省 anthropic）。
    """
    provider = (provider or os.getenv("LLM_PROVIDER", "anthropic")).lower()
    context = "\n\n---\n\n".join(context_chunks) if context_chunks else "（知识库为空）"
    system = (
        "你是一个严谨的中文问答助手。只能依据下面提供的<资料>回答，"
        "如果资料里没有相关信息，就如实说'资料中未提及'，不要编造。"
    )
    user_prompt = f"<资料>\n{context}\n</资料>\n\n问题：{query}\n请基于资料作答。"

    if provider == "openai":
        key = api_key or os.getenv("OPENAI_API_KEY")
        return _call_openai(system, user_prompt) if key else _demo(query, context_chunks)
    key = api_key or os.getenv("ANTHROPIC_API_KEY")
    return _call_anthropic(system, user_prompt) if key else _demo(query, context_chunks)


def _call_anthropic(system: str, user_prompt: str) -> str:
    import anthropic
    client = anthropic.Anthropic()
    resp = client.messages.create(
        model=os.getenv("ANTHROPIC_MODEL", "claude-3-7-sonnet-latest"),
        max_tokens=1024,
        system=system,
        messages=[{"role": "user", "content": user_prompt}],
    )
    return "".join(b.text for b in resp.content if b.type == "text")


def _call_openai(system: str, user_prompt: str) -> str:
    from openai import OpenAI
    client = OpenAI()
    resp = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user_prompt},
        ],
    )
    return resp.choices[0].message.content


def _demo(query: str, context_chunks: List[str]) -> str:
    """无 Key 时的演示回答（明确标注，避免被误认为真实模型输出）。"""
    snippet = context_chunks[0][:120] + "…" if context_chunks else "（空）"
    return (
        f"【演示模式·未配置 API Key】\n"
        f"针对你的问题「{query}」，检索到的相关资料开头是：\n「{snippet}」\n"
        f"配置 ANTHROPIC_API_KEY（或 OpenAI Key）后，这里会替换为模型真实生成的回答。"
    )
