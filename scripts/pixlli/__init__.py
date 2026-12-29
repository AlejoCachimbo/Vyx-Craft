"""Pixlli-style LabPBR 1.3 texture engine. Run with /tmp/vyx-pbr-venv/bin/python."""

from .pixlli_engine import (
    MATERIAL_PRESETS,
    classify_default,
    make_contact_sheet,
    process_domain,
    process_texture,
    resolve_params,
)

__all__ = [
    "MATERIAL_PRESETS",
    "classify_default",
    "make_contact_sheet",
    "process_domain",
    "process_texture",
    "resolve_params",
]
