"""Tree Builder — costruisce albero AT da URL entries classificate."""
import logging
from typing import Optional
from urllib.parse import urlparse

from .models import TreeNode

logger = logging.getLogger(__name__)


def build_tree(entries: list[dict]) -> list[dict]:
    """
    Costruisce un albero gerarchico AT da URL entries.

    Struttura: Sezione L1 → Sezione L2 → cartelle URL → file

    Returns lista di nodi root (sezioni L1).
    """
    # Raccogli sezioni
    sections: dict[str, dict[str, list[dict]]] = {}
    unclassified = []

    for entry in entries:
        l1 = entry.get("at_section_l1")
        l2 = entry.get("at_section_l2")

        if not l1:
            unclassified.append(entry)
            continue

        if l1 not in sections:
            sections[l1] = {}

        key_l2 = l2 or "__root__"
        if key_l2 not in sections[l1]:
            sections[l1][key_l2] = []

        sections[l1][key_l2].append(entry)

    # Costruisci albero
    tree = []

    for l1_label in sorted(sections.keys()):
        l1_node = TreeNode(
            label=l1_label,
            kind="section",
            children=[],
            metadata={"entry_count": sum(len(v) for v in sections[l1_label].values())},
        )

        for l2_label in sorted(sections[l1_label].keys()):
            entries_in_l2 = sections[l1_label][l2_label]

            if l2_label == "__root__":
                # Aggiungi direttamente sotto L1
                for e in _build_file_nodes(entries_in_l2):
                    l1_node.children.append(e)
            else:
                l2_node = TreeNode(
                    label=l2_label,
                    kind="section",
                    children=_build_file_nodes(entries_in_l2),
                    metadata={"entry_count": len(entries_in_l2)},
                )
                l1_node.children.append(l2_node)

        tree.append(l1_node)

    # Unclassified
    if unclassified:
        unc_node = TreeNode(
            label="Non classificato",
            kind="section",
            children=_build_file_nodes(unclassified),
            metadata={"entry_count": len(unclassified)},
        )
        tree.append(unc_node)

    return [n.model_dump() for n in tree]


def _build_file_nodes(entries: list[dict]) -> list[TreeNode]:
    """Costruisce nodi file da entries, raggruppando per directory URL."""
    # Raggruppa per parent_url
    by_parent: dict[str, list[dict]] = {}
    root_files: list[dict] = []

    for e in entries:
        parent = e.get("parent_url")
        if parent:
            if parent not in by_parent:
                by_parent[parent] = []
            by_parent[parent].append(e)
        else:
            root_files.append(e)

    nodes = []

    # File senza parent vanno direttamente
    for f in root_files:
        nodes.append(_entry_to_node(f))

    # Directory con file
    for parent_url, children in sorted(by_parent.items()):
        parsed = urlparse(parent_url)
        dir_name = parsed.path.rstrip("/").split("/")[-1] or parsed.netloc

        dir_node = TreeNode(
            label=dir_name,
            url=parent_url,
            kind="folder",
            children=[_entry_to_node(c) for c in sorted(children, key=lambda x: x.get("filename", ""))],
            metadata={"file_count": len(children)},
        )
        nodes.append(dir_node)

    return nodes


def _entry_to_node(entry: dict) -> TreeNode:
    """Converte una URL entry in TreeNode."""
    return TreeNode(
        label=entry.get("filename") or entry.get("url", "unknown"),
        url=entry.get("url"),
        kind="file",
        metadata={
            "extension": entry.get("extension", ""),
            "size": entry.get("size", 0),
            "timestamp": entry.get("timestamp"),
        },
    )
