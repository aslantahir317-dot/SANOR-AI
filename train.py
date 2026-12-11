"""Train the SANOR from-scratch byte-level Transformer."""
from __future__ import annotations

import argparse
import os
from pathlib import Path

import torch

from sanor.model import SanorGPT
from sanor.tokenizer import SanorTokenizer


def evaluate(model, train_data, val_data, block_size, batch_size, device, iterations):
    model.eval()
    scores = {}
    with torch.no_grad():
        for name, source in (("train", train_data), ("validation", val_data)):
            losses = []
            max_start = len(source) - block_size - 1
            if max_start <= 0:
                scores[name] = None
                continue
            for _ in range(iterations):
                starts = torch.randint(max_start, (batch_size,))
                x = torch.stack([source[i:i + block_size] for i in starts]).to(device)
                y = torch.stack([source[i + 1:i + block_size + 1] for i in starts]).to(device)
                _, loss = model(x, y)
                losses.append(float(loss.item()))
            scores[name] = sum(losses) / len(losses) if losses else None
    model.train()
    return scores


def main():
    parser = argparse.ArgumentParser(description="Train SANOR from random initialization or resume a SANOR checkpoint")
    parser.add_argument("--data", default="data/train.txt")
    parser.add_argument("--out", default="checkpoints/sanor.pt")
    parser.add_argument("--steps", type=int, default=1000)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--block-size", type=int, default=128)
    parser.add_argument("--lr", type=float, default=3e-4)
    parser.add_argument("--log-every", type=int, default=50)
    parser.add_argument("--eval-every", type=int, default=100)
    parser.add_argument("--eval-iters", type=int, default=10)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()

    if args.steps < 1 or args.batch_size < 1 or args.block_size < 16:
        raise SystemExit("steps, batch-size ve block-size değerlerini kontrol et.")
    if args.log_every < 1 or args.eval_every < 1 or args.eval_iters < 1:
        raise SystemExit("log-every, eval-every ve eval-iters en az 1 olmalı.")

    torch.manual_seed(42)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    data_path = Path(args.data)
    if not data_path.is_file():
        raise SystemExit(f"Eğitim verisi bulunamadı: {data_path}")
    text = data_path.read_text(encoding="utf-8")
    tokenizer = SanorTokenizer()
    raw = torch.tensor(tokenizer.encode(text), dtype=torch.long)
    if len(raw) < args.block_size * 2 + 2:
        raise SystemExit("Eğitim verisi çok kısa. En az iki bağlam penceresi kadar Türkçe örnek ekle.")

    split = int(len(raw) * 0.9)
    if split < args.block_size + 2:
        split = len(raw) // 2
    train_data, val_data = raw[:split], raw[split:]
    if len(val_data) < args.block_size + 2:
        val_data = train_data

    out = Path(args.out)
    config = dict(vocab_size=256, block_size=args.block_size,
                  n_layer=4, n_head=4, n_embd=128, dropout=0.1)
    model = SanorGPT(**config).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr)
    start_step = 0

    if args.resume:
        if not out.is_file():
            raise SystemExit(f"Devam edilecek checkpoint bulunamadı: {out}")
        checkpoint = torch.load(out, map_location=device, weights_only=True)
        config = checkpoint["config"]
        model = SanorGPT(**config).to(device)
        model.load_state_dict(checkpoint["model"])
        optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr)
        if "optimizer" in checkpoint:
            optimizer.load_state_dict(checkpoint["optimizer"])
        start_step = int(checkpoint.get("step", 0))
        if config["block_size"] != args.block_size:
            print(f"Checkpoint block_size={config['block_size']}; kayıtlı model ayarı kullanılacak.", flush=True)

    block_size = int(config["block_size"])

    def batch(source):
        max_start = len(source) - block_size - 1
        if max_start <= 0:
            raise SystemExit("Eğitim veya doğrulama bölümü block-size için çok kısa.")
        starts = torch.randint(max_start, (args.batch_size,))
        x = torch.stack([source[i:i + block_size] for i in starts]).to(device)
        y = torch.stack([source[i + 1:i + block_size + 1] for i in starts]).to(device)
        return x, y

    model.train()
    last_loss = None
    for step in range(start_step + 1, start_step + args.steps + 1):
        x, y = batch(train_data)
        _, loss = model(x, y)
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()
        last_loss = float(loss.item())

        if step % args.log_every == 0 or step == start_step + args.steps:
            print(f"step {step} loss={last_loss:.4f} device={device}", flush=True)
        if step % args.eval_every == 0 or step == start_step + args.steps:
            metrics = evaluate(model, train_data, val_data, block_size,
                               args.batch_size, device, args.eval_iters)
            print(f"evaluation train={metrics['train']} validation={metrics['validation']}", flush=True)

    out.parent.mkdir(parents=True, exist_ok=True)
    final_metrics = evaluate(model, train_data, val_data, block_size,
                             args.batch_size, device, args.eval_iters)
    checkpoint = {
        "config": config,
        "model": model.cpu().state_dict(),
        "optimizer": optimizer.state_dict(),
        "step": start_step + args.steps,
        "train_loss": last_loss,
        "validation_loss": final_metrics["validation"],
        "data_bytes": len(raw),
    }
    temporary = out.with_suffix(out.suffix + ".tmp")
    torch.save(checkpoint, temporary)
    os.replace(temporary, out)
    print(f"Model kaydedildi: {out}")
    print(f"Son doğrulama kaybı: {final_metrics['validation']}")


if __name__ == "__main__":
    main()
