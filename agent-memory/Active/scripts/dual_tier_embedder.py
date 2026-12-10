#!/usr/bin/env python3
"""
Dual-tier embedding router for vector-sync.py
Tier 1: bge-small.en.v1.5 (384-dim, fast) — routine indexing
Tier 2: nomic-embed-text-v1.5 (768-dim, 8192 ctx) — long docs, complex queries
"""
from llama_cpp import Llama
from pathlib import Path
from typing import List, Optional
import threading

# Model paths
BGE_PATH = Path("/home/amti/local-ai/models/bge-small-en-v1.5-f16.gguf")
NOMIC_PATH = Path("/home/amti/local-ai/models/nomic-embed-text-v1.5.Q4_K_M.gguf")

# Thread-local model instances (llama.cpp not thread-safe)
_local = threading.local()

def get_tier1() -> Llama:
    """Get or create bge-small embedder (Tier 1)."""
    if not hasattr(_local, 'tier1'):
        _local.tier1 = Llama(
            model_path=str(BGE_PATH),
            embedding=True,
            n_ctx=512,
            n_gpu_layers=35,
            verbose=False
        )
    return _local.tier1

def get_tier2() -> Llama:
    """Get or create nomic embedder (Tier 2)."""
    if not hasattr(_local, 'tier2'):
        _local.tier2 = Llama(
            model_path=str(NOMIC_PATH),
            embedding=True,
            n_ctx=2048,  # nomic trained on 2048
            n_gpu_layers=35,
            verbose=False
        )
    return _local.tier2

def embed_tier1(text: str) -> List[float]:
    """Tier 1: bge-small (384-dim, fast)."""
    return get_tier1().embed(text)

def embed_tier2(text: str) -> List[float]:
    """Tier 2: nomic (768-dim, long context)."""
    return get_tier2().embed(text)

def should_use_tier2(text: str, force_tier2: bool = False) -> bool:
    """
    Decide which tier to use.
    Tier 2 for: long texts (>400 tokens), complex queries, explicit force.
    """
    if force_tier2:
        return True
    # Rough token estimate: ~1.3 tokens per word
    word_count = len(text.split())
    return word_count > 300  # ~400 tokens

def embed(text: str, force_tier2: bool = False) -> List[float]:
    """
    Main embedding function with automatic tier routing.
    Returns embedding vector (384 or 768 dim depending on tier).
    """
    if should_use_tier2(text, force_tier2):
        return embed_tier2(text)
    return embed_tier1(text)

def embed_with_tier(text: str, force_tier2: Optional[bool] = None) -> tuple[List[float], int]:
    """
    Embed and return (vector, tier_used).
    Tier 1 = 384-dim, Tier 2 = 768-dim.
    If force_tier2 is True -> always tier 2
    If force_tier2 is False -> always tier 1
    If force_tier2 is None -> auto-route via should_use_tier2()
    """
    if force_tier2 is True:
        return embed_tier2(text), 2
    if force_tier2 is False:
        return embed_tier1(text), 1
    # force_tier2 is None -> auto-route
    if should_use_tier2(text):
        return embed_tier2(text), 2
    return embed_tier1(text), 1

# Backwards compatibility
def get_embedder(tier: int = 1) -> Llama:
    """Get embedder instance for manual use."""
    return get_tier2() if tier == 2 else get_tier1()

if __name__ == "__main__":
    # Quick test
    test_short = "short query"
    test_long = "long query " * 200
    
    v1, t1 = embed_with_tier(test_short)
    v2, t2 = embed_with_tier(test_long)
    
    print(f"Short text: tier={t1}, dim={len(v1)}")
    print(f"Long text: tier={t2}, dim={len(v2)}")