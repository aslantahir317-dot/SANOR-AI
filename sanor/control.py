"""Permission-based integration catalog for the SANOR Android companion app.

This API describes integrations; actual app launching and Android permissions
must be handled by the installed Android client and confirmed by the user.
"""
from __future__ import annotations

from fastapi import APIRouter

router = APIRouter(prefix="/v1/control", tags=["control-center"])

INTEGRATIONS = [
    {"id": "browser", "name": "Tarayıcı", "capability": "open_url", "permission": "user_confirmation"},
    {"id": "files", "name": "Dosyalar", "capability": "user_selected_files", "permission": "system_file_picker"},
    {"id": "camera", "name": "Kamera", "capability": "capture_photo", "permission": "android_camera"},
    {"id": "share", "name": "Paylaşım", "capability": "android_share_sheet", "permission": "user_confirmation"},
    {"id": "app_links", "name": "Diğer uygulamalar", "capability": "explicit_android_intent", "permission": "user_confirmation"},
]


@router.get("/integrations")
def list_integrations() -> dict[str, object]:
    return {
        "name": "SANOR CONTROL CENTER",
        "access_model": "explicit_permissions",
        "integrations": INTEGRATIONS,
        "note": "Android uygulaması gerçek izinleri kullanıcıdan alır. Gizli veya sınırsız uygulama erişimi desteklenmez.",
    }
