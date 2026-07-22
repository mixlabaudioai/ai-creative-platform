from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class AssetFactory:
    """Create structured asset definitions for scene authoring."""

    def create_asset(self, name: str, asset_type: str = "mesh", material: str | None = None, dimensions: list[float] | None = None) -> dict[str, Any]:
        return {
            "name": name,
            "type": asset_type,
            "material": material or "default",
            "dimensions": dimensions or [1.0, 1.0, 1.0],
            "location": [0.0, 0.0, 0.0],
            "rotation": [0.0, 0.0, 0.0],
        }

    def load_asset(self, name: str) -> dict[str, Any]:
        """Load a named JSON preset from the local asset library."""
        asset_name = Path(name).stem
        path = Path(__file__).resolve().parent / f"{asset_name}.json"
        if not path.exists():
            raise FileNotFoundError(f"Asset preset not found: {asset_name}")
        with path.open("r", encoding="utf-8") as handle:
            asset = json.load(handle)
        if not isinstance(asset, dict) or not asset.get("name"):
            raise ValueError(f"Invalid asset preset: {asset_name}")
        return asset

    def list_assets(self) -> list[str]:
        return sorted(path.stem for path in Path(__file__).resolve().parent.glob("*.json"))
