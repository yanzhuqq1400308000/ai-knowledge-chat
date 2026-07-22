"""极简 RAG 检索模块（不依赖向量数据库）。

思路：把文档切成小块(chunks)，用户提问时用「关键词重叠度」给 chunk 打分，
取分数最高的若干块作为上下文喂给大模型。适合中小文档的快速演示，
比把整篇文档硬塞给模型更省 token、答案也更聚焦。

这也是面试时很好讲清楚的一个点：RAG = 检索(Retrieval) + 生成(Generation)，
本模块负责「检索」这一步。
"""

import re
from typing import List


def _tokenize(text: str) -> List[str]:
    """把文本切成 token：英文/数字按词，中文按字（再补相邻二元组提升召回）。"""
    text = text.lower()
    tokens = re.findall(r"[a-z0-9]+", text)            # 英文单词 / 数字
    cjk = re.findall(r"[一-鿿]", text)                  # 中文字符（单字）
    bigrams = ["".join(p) for p in zip(cjk, cjk[1:])]   # 中文二元组
    return tokens + cjk + bigrams


def chunk_text(text: str, chunk_size: int = 420, overlap: int = 80) -> List[str]:
    """把长文本切成带重叠的块（字符滑动窗口，绝不丢内容）。

    窗口大小 chunk_size、步长 chunk_size-overlap，相邻块重叠 overlap 个字符，
    保证任意短语都完整落在某块内，检索时整句精确匹配不会因边界被切断而失效。
    """
    step = max(1, chunk_size - overlap)
    n, start = len(text), 0
    chunks = []
    while start < n:
        end = min(start + chunk_size, n)
        chunks.append(text[start:end])
        if end == n:
            break
        start += step
    return [c for c in chunks if c.strip()]


def retrieve(query: str, chunks: List[str], top_k: int = 4) -> List[str]:
    """返回与 query 最相关的 top_k 个 chunk。

    打分 = 关键词重叠度 + 整句精确命中加权（×10）。这样"原样出现在某块里
    的问题/短语"会明显优先，避免只靠单字匹配导致的串味。
    """
    q = query.lower()
    q_tokens = set(_tokenize(query))
    if not q_tokens:
        return chunks[:top_k]
    scored = []
    for ch in chunks:
        ch_low = ch.lower()
        overlap = len(q_tokens & set(_tokenize(ch)))
        exact = 10 if q in ch_low else 0          # 整句精确命中强加权
        score = overlap + exact
        if score > 0:
            scored.append((score, ch))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [ch for _, ch in scored[:top_k]]
