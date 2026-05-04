from __future__ import annotations

import json
from dataclasses import dataclass
from importlib.resources import files
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class ConstraintAliases:
    property_aliases: dict[str, str]
    target_aliases: dict[str, str]


DEFAULT_ALIAS_RESOURCE = (
    files("isolated_chad_kg_validation.resources") / "chad_ap_aliases.json"
)


def load_constraint_aliases(path: str | Path | None = None) -> ConstraintAliases:
    if path is None:
        resource = DEFAULT_ALIAS_RESOURCE
        data = json.loads(resource.read_text(encoding="utf-8"))
    else:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    return ConstraintAliases(
        property_aliases=dict(data.get("property_aliases", {})),
        target_aliases=dict(data.get("target_aliases", {})),
    )


def _apply_alias(symbol: str, aliases: dict[str, str]) -> str:
    return aliases.get(symbol, symbol)


def apply_property_alias(symbol: str, aliases: ConstraintAliases | None) -> str:
    if aliases is None:
        return symbol
    return _apply_alias(symbol, aliases.property_aliases)


def apply_target_alias(symbol: str, aliases: ConstraintAliases | None) -> str:
    if aliases is None:
        return symbol
    return _apply_alias(symbol, aliases.target_aliases)
