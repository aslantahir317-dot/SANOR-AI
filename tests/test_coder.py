import unittest

from pydantic import ValidationError

from sanor.coder import CodeRequest, UIComponent, generate_activity


class SanorCoderTests(unittest.TestCase):
    def test_generates_supported_android_components(self):
        source = generate_activity(
            "com.sanor.demo", "Deneme",
            [UIComponent(type="text", label="Merhaba"),
             UIComponent(type="button", label="Kaydet"),
             UIComponent(type="input", label="Not yaz"),
             UIComponent(type="checkbox", label="Tamamlandı")]
        )
        self.assertIn('package com.sanor.demo;', source)
        self.assertIn('setText("Merhaba")', source)
        self.assertIn('setOnClickListener', source)
        self.assertIn('setHint("Not yaz")', source)
        self.assertIn('setText("Tamamland\\\\u0131")', source)
        self.assertIn("import android.widget.CheckBox;", source)

    def test_rejects_invalid_package(self):
        with self.assertRaises(ValidationError):
            CodeRequest(package_name="not valid", components=[{"type": "text", "label": "x"}])

    def test_rejects_unknown_component(self):
        with self.assertRaises(ValidationError):
            CodeRequest(components=[{"type": "shell", "label": "run"}])

    def test_rejects_too_many_components(self):
        with self.assertRaises(ValidationError):
            CodeRequest(components=[{"type": "text", "label": "x"}] * 21)


if __name__ == "__main__":
    unittest.main()
