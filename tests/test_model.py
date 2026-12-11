import unittest
import torch
from sanor.model import SanorGPT, generate


class ModelTests(unittest.TestCase):
    def test_forward_shapes_and_loss(self):
        model = SanorGPT(vocab_size=256, block_size=16, n_layer=1,
                         n_head=2, n_embd=16, dropout=0.0)
        tokens = torch.randint(0, 256, (2, 12))
        logits, loss = model(tokens, tokens)
        self.assertEqual(tuple(logits.shape), (2, 12, 256))
        self.assertIsNotNone(loss)
        self.assertTrue(torch.isfinite(loss).item())

    def test_generate_returns_text(self):
        model = SanorGPT(vocab_size=256, block_size=16, n_layer=1,
                         n_head=2, n_embd=16, dropout=0.0)
        output = generate(model, "Merhaba", max_new_tokens=3, device="cpu")
        self.assertIsInstance(output, str)


if __name__ == "__main__":
    unittest.main()
