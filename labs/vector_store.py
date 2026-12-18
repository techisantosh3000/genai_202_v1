"""Qdrant Vector Database Adapter & Deterministic Offline Embedding Utilities."""

from __future__ import annotations

import math
import re
import time
from typing import Any

from labs.config import QDRANT_BASE_URL

_POLICY_SYNONYM_GROUPS: list[set[str]] = [
    {"refund", "money", "back", "reimburse", "credit", "return", "returned"},
    {"delivery", "shipping", "ship", "courier", "free", "fee", "charge", "cod"},
    {"damaged", "broken", "defective", "cracked", "faulty", "replace", "replacement"},
    {"cancel", "cancellation", "stop", "dispatched", "shipped"},
]


def compute_policy_embedding(raw_text: str, vector_size: int = 64) -> list[float]:
    """Computes an L2-normalized, synonym-expanded dense embedding vector for offline RAG.

    Args:
        raw_text (str): Input policy paragraph or natural-language customer question.
        vector_size (int): Target embedding dimensionality (defaults to 64).

    Returns:
        list[float]: Unit-normalized floating-point vector of length `vector_size`.
    """
    tokens = set(re.findall(r"[a-z0-9]+", raw_text.lower()))
    expanded_terms = set(tokens)
    for token in tokens:
        for group in _POLICY_SYNONYM_GROUPS:
            if token in group:
                expanded_terms |= group

    dense_vector = [0.0] * vector_size
    for term in expanded_terms:
        bucket = sum(ord(ch) * (idx + 1) for idx, ch in enumerate(term)) % vector_size
        dense_vector[bucket] += 1.0

    norm = math.sqrt(sum(val * val for val in dense_vector)) or 1.0
    return [round(val / norm, 4) for val in dense_vector]


def get_qdrant_client(collection_name: str = "shopeasy_policies", vector_size: int = 64) -> Any:
    """Connects to local Qdrant and initializes a clean cosine-distance collection.

    Args:
        collection_name (str): Name of the Qdrant collection to create or reset.
        vector_size (int): Dimensionality of stored vectors (defaults to 64).

    Returns:
        Any: Configured `QdrantClient` ready for upsert and similarity search operations.
    """
    from qdrant_client import QdrantClient  # type: ignore
    from qdrant_client.models import Distance, VectorParams  # type: ignore

    try:
        client = QdrantClient(url=QDRANT_BASE_URL, timeout=2.0)
        client.get_collections()
        engine_label = f"Qdrant Server ({QDRANT_BASE_URL})"
    except Exception:
        client = QdrantClient(":memory:")
        engine_label = "Qdrant Local Engine (:memory:)"

    try:
        if client.collection_exists(collection_name):
            client.delete_collection(collection_name)
            time.sleep(0.25)
        client.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
        )
    except Exception as storage_err:
        print(f"[Qdrant Notice] Server storage error ({type(storage_err).__name__}); using :memory: engine.")
        client = QdrantClient(":memory:")
        engine_label = "Qdrant Local Engine (:memory:)"
        client.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
        )

    print(f"[Qdrant Ready] Engine={engine_label} | Collection='{collection_name}'")
    return client


def upsert_policy_chunks(
    qdrant_client: Any,
    handbook_text: str,
    collection_name: str = "shopeasy_policies",
) -> list[dict[str, str]]:
    """Splits a policy manual into paragraph cards, embeds each card, and upserts into Qdrant.

    Args:
        qdrant_client (Any): Active `QdrantClient` instance.
        handbook_text (str): Multi-paragraph policy text separated by blank lines.
        collection_name (str): Target Qdrant collection name.

    Returns:
        list[dict[str, str]]: List of stored policy card metadata dictionaries.
    """
    from qdrant_client.models import PointStruct  # type: ignore

    paragraphs = [p.strip() for p in handbook_text.strip().split("\n\n") if p.strip()]
    points: list[PointStruct] = []
    stored_cards: list[dict[str, str]] = []

    for idx, paragraph in enumerate(paragraphs, start=1):
        title = paragraph.split(":")[0].strip() if ":" in paragraph else f"Policy Card #{idx}"
        payload = {"card_id": f"CARD-{idx:02d}", "title": title, "text": paragraph}
        stored_cards.append(payload)
        points.append(
            PointStruct(
                id=idx,
                vector=compute_policy_embedding(paragraph),
                payload=payload,
            )
        )

    qdrant_client.upsert(collection_name=collection_name, points=points)
    return stored_cards


def search_policies(
    qdrant_client: Any,
    query_text: str,
    top_k: int = 2,
    collection_name: str = "shopeasy_policies",
) -> list[dict[str, Any]]:
    """Queries Qdrant by semantic cosine similarity and returns ranked policy cards.

    Args:
        qdrant_client (Any): Active `QdrantClient` instance.
        query_text (str): Natural-language customer inquiry.
        top_k (int): Maximum number of matching cards to return.
        collection_name (str): Target Qdrant collection name.

    Returns:
        list[dict[str, Any]]: Ranked policy payloads enriched with similarity `score`.
    """
    hits = qdrant_client.query_points(
        collection_name=collection_name,
        query=compute_policy_embedding(query_text),
        limit=top_k,
    ).points

    results: list[dict[str, Any]] = []
    for hit in hits:
        item = dict(hit.payload or {})
        item["score"] = round(float(hit.score), 4)
        results.append(item)
    return results
