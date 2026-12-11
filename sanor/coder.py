"""SANOR CODER: safe, deterministic Android UI source generator.

It generates Java from a constrained component schema. It does not execute
model-produced code, shell commands, plugins, or arbitrary build scripts.
"""
from __future__ import annotations

import json
import re
from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field, field_validator

router = APIRouter(prefix="/v1/coder", tags=["coder"])


class UIComponent(BaseModel):
    type: Literal["text", "button", "input", "checkbox"]
    label: str = Field(min_length=1, max_length=80)

    @field_validator("label")
    @classmethod
    def clean_label(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Bileşen etiketi boş olamaz.")
        return value.strip()


class CodeRequest(BaseModel):
    package_name: str = Field(default="com.sanor.generated", min_length=5, max_length=120)
    app_name: str = Field(default="SANOR Uygulamam", min_length=2, max_length=40)
    components: list[UIComponent] = Field(min_length=1, max_length=20)

    @field_validator("package_name")
    @classmethod
    def valid_package(cls, value: str) -> str:
        if not re.fullmatch(r"[a-z][a-z0-9_]*(?:\\.[a-z][a-z0-9_]*){1,5}", value):
            raise ValueError("Geçersiz Android paket adı.")
        return value


def _j(value: str) -> str:
    return json.dumps(value, ensure_ascii=True)


def generate_activity(package_name: str, app_name: str,
                      components: list[UIComponent]) -> str:
    """Generate a complete Activity using only the supported UI component types."""
    imports = {"import android.app.Activity;", "import android.os.Bundle;",
               "import android.graphics.Color;", "import android.view.Gravity;",
               "import android.widget.LinearLayout;", "import android.widget.TextView;"}
    lines = [
        f"package {package_name};", "", *sorted(imports), "",
        "public final class MainActivity extends Activity {",
        "    @Override",
        "    protected void onCreate(Bundle state) {",
        "        super.onCreate(state);",
        "        LinearLayout root = new LinearLayout(this);",
        "        root.setOrientation(LinearLayout.VERTICAL);",
        "        root.setPadding(24, 32, 24, 32);",
        "        root.setBackgroundColor(Color.rgb(245, 247, 255));",
        "        TextView heading = new TextView(this);",
        f"        heading.setText({_j(app_name)});",
        "        heading.setTextSize(26);",
        "        root.addView(heading);",
    ]
    for index, component in enumerate(components):
        label = _j(component.label)
        if component.type == "text":
            lines.extend([
                f"        TextView text{index} = new TextView(this);",
                f"        text{index}.setText({label});",
                "        text" + str(index) + ".setTextSize(18);",
                f"        root.addView(text{index});",
            ])
        elif component.type == "button":
            imports.add("import android.widget.Button;")
            lines.extend([
                f"        Button button{index} = new Button(this);",
                f"        button{index}.setText({label});",
                f"        button{index}.setOnClickListener(v -> button{index}.setText({_j(component.label + ' ✓')}));",
                f"        root.addView(button{index});",
            ])
        elif component.type == "input":
            imports.add("import android.widget.EditText;")
            lines.extend([
                f"        EditText input{index} = new EditText(this);",
                f"        input{index}.setHint({label});",
                f"        root.addView(input{index});",
            ])
        elif component.type == "checkbox":
            imports.add("import android.widget.CheckBox;")
            lines.extend([
                f"        CheckBox check{index} = new CheckBox(this);",
                f"        check{index}.setText({label});",
                f"        root.addView(check{index});",
            ])
    lines.extend(["        setContentView(root);", "    }", "}"])
    # Keep imports at the top and include only types used by this screen.
    import_lines = sorted(imports)
    return "\\n".join([f"package {package_name};", "", *import_lines, "",
                         *lines[len([f"package {package_name};", "", *sorted({
                             "import android.app.Activity;", "import android.os.Bundle;",
                             "import android.graphics.Color;", "import android.view.Gravity;",
                             "import android.widget.LinearLayout;", "import android.widget.TextView;"})])+2:]])


@router.get("/capabilities")
def capabilities() -> dict[str, object]:
    return {"name": "SANOR CODER", "mode": "safe-template-codegen",
            "component_types": ["text", "button", "input", "checkbox"],
            "max_components": 20,
            "notice": "Kısıtlı bileşen şemasından Java üretir; rastgele kod veya komut çalıştırmaz."}


@router.post("/generate")
def generate_code(request: CodeRequest) -> dict[str, object]:
    return {"language": "java", "filename": "MainActivity.java",
            "source": generate_activity(request.package_name, request.app_name, request.components),
            "component_count": len(request.components), "status": "generated"}
