#!/usr/bin/env python3
"""
LoRA fine-tuning of nomic-embed-text-v1.5 using contrastive triplets.
Uses mean-pooled [CLS] embeddings with InfoNCE loss.

Run via accelerate:
    accelerate launch --mixed_precision=fp16 train_lora_v2.py \
      --data /tmp/triplets_v2.jsonl \
      --model nomic-ai/nomic-embed-text-v1.5 \
      --output ./nomic-lora-r8 \
      --lora_r 8 --lora_alpha 16 \
      --batch 1 --accum 16 --lr 2e-4 --epochs 3

After training, merge adapter to GGUF for production use.
"""

import argparse
import json
import os
import torch
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader
from peft import LoraConfig, get_peft_model, TaskType
from transformers import AutoModel, AutoTokenizer
from accelerate import Accelerator


class TripletDataset(Dataset):
    def __init__(self, path, tokenizer, max_len=512):
        self.tok = tokenizer
        self.max_len = max_len
        self.data = []
        with open(path) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                t = json.loads(line)
                self.data.append((t["anchor"], t["positive"], t["negative"]))
    
    def __len__(self):
        return len(self.data)
    
    def __getitem__(self, i):
        return self.data[i]


def mean_pooling(model_output, attention_mask):
    """Mean pooling of token embeddings using attention mask."""
    token_embeddings = model_output.last_hidden_state
    input_mask_expanded = attention_mask.unsqueeze(-1).expand(token_embeddings.size()).float()
    return torch.sum(token_embeddings * input_mask_expanded, 1) / torch.clamp(input_mask_expanded.sum(1), min=1e-9)


def collate_fn(batch, tokenizer, max_len):
    anchors = [b[0] for b in batch]
    positives = [b[1] for b in batch]
    negatives = [b[2] for b in batch]
    
    # Tokenize all three
    def tok(texts):
        return tokenizer(
            texts, padding=True, truncation=True,
            max_length=512, return_tensors="pt"
        )
    
    return {
        "anchor": tok(anchors),
        "positive": tok(positives),
        "negative": tok(negatives),
    }


def contrastive_loss(anchor_emb, pos_emb, neg_emb, margin=0.3):
    """
    Contrastive loss: push anchor closer to positive, farther from negative.
    """
    pos_sim = F.cosine_similarity(anchor_emb, pos_emb, dim=-1)
    neg_sim = F.cosine_similarity(anchor_emb, neg_emb, dim=-1)
    loss = F.relu(margin - pos_sim + neg_sim).mean()
    return loss


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", required=True)
    ap.add_argument("--model", default="nomic-ai/nomic-embed-text-v1.5")
    ap.add_argument("--output", required=True)
    ap.add_argument("--lora_r", type=int, default=8)
    ap.add_argument("--lora_alpha", type=int, default=16)
    ap.add_argument("--batch", type=int, default=1)
    ap.add_argument("--accum", type=int, default=16)
    ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--epochs", type=int, default=3)
    args = ap.parse_args()
    
    accelerator = Accelerator(
        mixed_precision="fp16",
        gradient_accumulation_steps=args.accum,
    )
    
    tokenizer = AutoTokenizer.from_pretrained(args.model, trust_remote_code=True)
    model = AutoModel.from_pretrained(args.model, trust_remote_code=True, torch_dtype=torch.float16)
    model.gradient_checkpointing_enable()
    
    # LoRA config
    lora_cfg = LoraConfig(
        r=8,
        lora_alpha=16,
        target_modules=["query", "key", "value", "dense"],
        lora_dropout=0.05,
        bias="none",
        task_type=TaskType.FEATURE_EXTRACTION,
    )
    model = get_peft_model(model, lora_cfg)
    model.print_trainable_parameters()
    
    dataset = TripletDataset(args.data, tokenizer)
    loader = DataLoader(dataset, batch_size=args.batch, shuffle=True, collate_fn=lambda b: collate_fn(b, tokenizer, 512))
    
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=0.01)
    
    model, optimizer, loader = accelerator.prepare(model, optimizer, loader)
    
    model.train()
    for epoch in range(args.epochs):
        total_loss = 0
        for step, batch in enumerate(loader):
            with accelerator.accumulate(model):
                # Get embeddings
                a_out = model(**batch["anchor"])
                p_out = model(**batch["positive"])
                n_out = model(**batch["negative"])
                
                # Mean pooling
                a_emb = mean_pooling(a_out, batch["anchor"]["attention_mask"])
                p_emb = mean_pooling(p_out, batch["positive"]["attention_mask"])
                n_emb = mean_pooling(n_out, batch["negative"]["attention_mask"])
                
                loss = contrastive_loss(a_emb, p_emb, n_emb)
                accelerator.backward(loss)
                
                if accelerator.sync_gradients:
                    accelerator.clip_grad_norm_(model.parameters(), 1.0)
                    optimizer.step()
                    optimizer.zero_grad()
                
                total_loss += loss.item()
        
        avg_loss = total_loss / len(loader)
        if accelerator.is_main_process:
            print(f"Epoch {epoch+1}/{args.epochs} | Loss: {avg_loss:.4f}")
    
    if accelerator.is_main_process:
        model.save_pretrained(args.output)
        print(f"Saved LoRA adapter to {args.output}")

if __name__ == "__main__":
    main()
