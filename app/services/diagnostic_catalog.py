import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional

CATALOG_DIR = Path(__file__).resolve().parent.parent / "config" / "diagnostic"


@lru_cache(maxsize=1)
def _load() -> Dict[str, Any]:
    data: Dict[str, Any] = {}
    for name in ("sectors", "questions", "fields"):
        with open(CATALOG_DIR / f"{name}.json", encoding="utf-8") as fh:
            data[name] = json.load(fh)
    return data


def reload_catalog() -> None:
    _load.cache_clear()


def list_sectors() -> List[Dict[str, str]]:
    return [
        {"id": s["id"], "label": s["label"], "description": s.get("description", "")}
        for s in _load()["sectors"]
    ]


def get_fields() -> List[Dict[str, Any]]:
    return _load()["fields"]


def get_sector(sector_id: str) -> Optional[Dict[str, Any]]:
    """Devuelve el rubro con sus preguntas completas y su plantilla de nodos de proceso."""
    data = _load()
    sector = next((s for s in data["sectors"] if s["id"] == sector_id), None)
    if not sector:
        return None
    return {
        "id": sector["id"],
        "label": sector["label"],
        "description": sector.get("description", ""),
        "questions": [data["questions"][qid] for qid in sector["questions"]],
        "nodes": [
            {"name": n["name"], "tool": "Por definir", "status": "FRICCION", "solution": n["solution"]}
            for n in sector["nodes"]
        ],
    }
