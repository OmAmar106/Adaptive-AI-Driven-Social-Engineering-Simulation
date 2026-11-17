from __future__ import annotations

import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from adaptive_ml.constants import DEFAULT_ARTIFACT_ROOT


class ModelRegistry:
    def __init__(self, root: Path | str = DEFAULT_ARTIFACT_ROOT):
        self.root = Path(root)
        self.models_dir = self.root / "models"
        self.registry_path = self.root / "registry.json"

    def read(self) -> dict[str, Any]:
        if not self.registry_path.exists():
            return {"active_version": None, "previous_version": None, "versions": []}
        return json.loads(self.registry_path.read_text(encoding="utf-8"))

    def register(self, version: str, metadata: dict[str, Any], activate: bool) -> dict[str, Any]:
        self.root.mkdir(parents=True, exist_ok=True)
        state = self.read()
        state["versions"] = [item for item in state["versions"] if item["version"] != version]
        state["versions"].append(
            {
                "version": version,
                "created_at": metadata.get("created_at"),
                "model_name": metadata.get("selected_model"),
                "macro_f1": metadata.get("selected_metrics", {}).get("f1_macro"),
                "synthetic_data": metadata.get("synthetic_data", False),
            }
        )
        if activate:
            current = state.get("active_version")
            if current != version:
                state["previous_version"] = current
            state["active_version"] = version
        state["updated_at"] = datetime.now(timezone.utc).isoformat()
        self.registry_path.write_text(json.dumps(state, indent=2), encoding="utf-8")
        return state

    def activate(self, version: str) -> dict[str, Any]:
        state = self.read()
        if not (self.models_dir / version / "model.joblib").exists():
            raise FileNotFoundError(f"Model version does not exist: {version}")
        current = state.get("active_version")
        if current != version:
            state["previous_version"] = current
        state["active_version"] = version
        state["updated_at"] = datetime.now(timezone.utc).isoformat()
        self.registry_path.write_text(json.dumps(state, indent=2), encoding="utf-8")
        return state

    def rollback(self) -> dict[str, Any]:
        state = self.read()
        previous = state.get("previous_version")
        if not previous:
            raise RuntimeError("No previous model version is available for rollback.")
        active = state.get("active_version")
        state["active_version"] = previous
        state["previous_version"] = active
        state["updated_at"] = datetime.now(timezone.utc).isoformat()
        self.registry_path.write_text(json.dumps(state, indent=2), encoding="utf-8")
        return state

    def active_model_path(self) -> Path:
        state = self.read()
        version = state.get("active_version")
        if not version:
            raise FileNotFoundError("No active adaptive-scenario model is registered.")
        path = self.models_dir / version / "model.joblib"
        if not path.exists():
            raise FileNotFoundError(f"Registered model artifact is missing: {path}")
        return path

    def prune(self, keep: int = 3) -> None:
        state = self.read()
        protected = {state.get("active_version"), state.get("previous_version")}
        versions = sorted(
            (item for item in self.models_dir.iterdir() if item.is_dir()),
            key=lambda item: item.stat().st_mtime,
            reverse=True,
        ) if self.models_dir.exists() else []
        retained = 0
        for path in versions:
            if path.name in protected or retained < keep:
                retained += 1
                continue
            shutil.rmtree(path)
