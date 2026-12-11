import pytest

from sanor.tokenizer import SanorTokenizer


def test_round_trip_turkish_text():
    tokenizer = SanorTokenizer()
    text = "Merhaba dünya! ŞĞİıçöü"
    assert tokenizer.decode(tokenizer.encode(text)) == text


def test_empty_text():
    tokenizer = SanorTokenizer()
    assert tokenizer.encode("") == []
    assert tokenizer.decode([]) == ""


def test_rejects_invalid_token_ids():
    with pytest.raises(ValueError):
        SanorTokenizer().decode([256])


def test_rejects_non_text_input():
    with pytest.raises(TypeError):
        SanorTokenizer().encode(b"hello")
