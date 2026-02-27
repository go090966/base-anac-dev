"""Tree Service — classificazione d.lgs. 33/2013 e costruzione albero AT."""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .models import ClassifyRequest, ClassifyResult, BuildTreeRequest
from .classifier import classify_url
from .tree_builder import build_tree

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Tree service ready")
    yield


app = FastAPI(
    title="Tree Service",
    version="1.0.0",
    lifespan=lifespan,
    root_path="/api/tree",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/tree/health")
async def health():
    return {"status": "ok", "service": "tree-service"}


@app.post("/api/tree/classify")
async def classify_entries(body: ClassifyRequest):
    """Classifica una lista di URL entries rispetto alla Tabella 1."""
    results = []
    for entry in body.entries:
        result = classify_url(
            url=entry.url,
            title=entry.title or "",
            path_text=entry.path_text or "",
        )
        results.append(ClassifyResult(url=entry.url, **result))

    classified = sum(1 for r in results if r.at_section_l1)
    return {
        "results": [r.model_dump() for r in results],
        "total": len(results),
        "classified": classified,
        "unclassified": len(results) - classified,
    }


@app.post("/api/tree/build-tree")
async def build_at_tree(body: BuildTreeRequest):
    """Costruisce albero AT gerarchico da URL entries."""
    entries = [e.model_dump() for e in body.entries]
    tree = build_tree(entries)
    return {
        "tree": tree,
        "total_entries": len(entries),
        "total_sections": len(tree),
    }


@app.get("/api/tree/tabella1")
async def get_tabella1_structure():
    """Restituisce la struttura della Tabella 1 per reference."""
    from .classifier import TABELLA1

    result = []
    for code, section in TABELLA1.items():
        l1 = {
            "code": code,
            "label": section["label_l1"],
            "subsections": [],
        }
        for sub_code, sub in section.get("subsections", {}).items():
            l1["subsections"].append({
                "code": sub_code,
                "label": sub["label"],
                "keywords": sub.get("keywords", []),
            })
        result.append(l1)
    return {"sections": result}
