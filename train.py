import argparse
from pathlib import Path
import torch
from sanor.model import SanorGPT

def main():
    parser = argparse.ArgumentParser(description="Train SANOR GPT from random initialization")
    parser.add_argument("--data", default="data/train.txt")
    parser.add_argument("--out", default="checkpoints/sanor.pt")
    parser.add_argument("--steps", type=int, default=3000)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--block-size", type=int, default=128)
    parser.add_argument("--lr", type=float, default=3e-4)
    parser.add_argument("--log-every", type=int, default=100)
    args = parser.parse_args()

    torch.manual_seed(42)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    text = Path(args.data).read_text(encoding="utf-8")
    raw = torch.tensor(list(text.encode("utf-8")), dtype=torch.long)
    if len(raw) < args.block_size + 2:
        raise SystemExit("Eğitim verisi çok kısa. data/train.txt dosyasına daha fazla Türkçe metin ekle.")
    split = int(len(raw) * 0.9)
    train_data, val_data = raw[:split], raw[split:]
    if len(val_data) < args.block_size + 2:
        val_data = train_data

    config = dict(vocab_size=256, block_size=args.block_size,
                  n_layer=4, n_head=4, n_embd=128, dropout=0.1)
    model = SanorGPT(**config).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr)

    def batch(source):
        ix = torch.randint(len(source) - args.block_size - 1, (args.batch_size,))
        x = torch.stack([source[i:i+args.block_size] for i in ix]).to(device)
        y = torch.stack([source[i+1:i+args.block_size+1] for i in ix]).to(device)
        return x, y

    model.train()
    for step in range(1, args.steps + 1):
        x, y = batch(train_data)
        _, loss = model(x, y)
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()
        if step % args.log_every == 0:
            print(f"step {step}/{args.steps} loss={loss.item():.4f} device={device}", flush=True)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"config": config, "model": model.cpu().state_dict()}, out)
    print(f"Model kaydedildi: {out}")

if __name__ == "__main__":
    main()
