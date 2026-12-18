"""Seed ShopEasy Phase 2 stores (Neo4j + Milvus) from data/seed/shopeasy_seed.json.

Usage (from genai_201_v1 root):
    .\.venv\Scripts\python.exe scripts/seed_phase2_stores.py
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

SEED_PATH = PROJECT_ROOT / "data" / "seed" / "shopeasy_seed.json"
COLLECTION_NAME = "shopeasy_policy_chunks"


def load_seed() -> dict:
    """Load ShopEasy synthetic seed records from data/seed/shopeasy_seed.json."""
    if not SEED_PATH.exists():
        raise FileNotFoundError(f"Seed file not found: {SEED_PATH}")
    return json.loads(SEED_PATH.read_text(encoding="utf-8"))


def seed_neo4j(seed: dict) -> bool:
    """Idempotently seed personas, policies, orders, and refund relationships into Neo4j."""
    uri = os.getenv("NEO4J_URI", "bolt://127.0.0.1:7687")
    user = os.getenv("NEO4J_USER", "neo4j")
    password = os.getenv("NEO4J_PASSWORD", "change_me_local")

    try:
        from neo4j import GraphDatabase
    except ImportError:
        print("[SKIP] neo4j driver not installed. Run: pip install neo4j")
        return False

    try:
        driver = GraphDatabase.driver(uri, auth=(user, password))
        driver.verify_connectivity()
    except Exception as exc:
        print(f"[SKIP] Neo4j unreachable at {uri}: {exc}")
        return False

    with driver.session() as session:
        # Constraints for idempotent merges
        session.run("CREATE CONSTRAINT IF NOT EXISTS FOR (p:Persona) REQUIRE p.id IS UNIQUE")
        session.run("CREATE CONSTRAINT IF NOT EXISTS FOR (pol:Policy) REQUIRE pol.id IS UNIQUE")
        session.run("CREATE CONSTRAINT IF NOT EXISTS FOR (o:Order) REQUIRE o.order_id IS UNIQUE")
        session.run("CREATE CONSTRAINT IF NOT EXISTS FOR (r:RefundRequest) REQUIRE r.request_id IS UNIQUE")

        for persona in seed.get("personas", []):
            session.run(
                """
                MERGE (p:Persona {id: $id})
                SET p.name = $name, p.role = $role, p.scopes = $scopes
                """,
                **persona,
            )

        for pol in seed.get("policies", []):
            session.run(
                """
                MERGE (pol:Policy {id: $id})
                SET pol.title = $title, pol.category = $category, pol.text = $text
                """,
                **pol,
            )

        for order in seed.get("orders", []):
            session.run(
                """
                MERGE (o:Order {order_id: $order_id})
                SET o.customer = $customer,
                    o.item = $item,
                    o.category = $category,
                    o.payment_method = $payment_method,
                    o.payment_status = $payment_status,
                    o.amount_inr = $amount_inr,
                    o.delivered_days_ago = $delivered_days_ago
                WITH o
                MATCH (pol:Policy {id: $policy_id})
                MERGE (o)-[:GOVERNED_BY]->(pol)
                """,
                **order,
            )

        for req in seed.get("refund_requests", []):
            session.run(
                """
                MERGE (r:RefundRequest {request_id: $request_id})
                SET r.amount_inr = $amount_inr,
                    r.reason = $reason,
                    r.status = $status,
                    r.requires_manager = $requires_manager
                WITH r
                MATCH (o:Order {order_id: $order_id})
                MATCH (p:Persona {id: $requested_by})
                MERGE (r)-[:FOR_ORDER]->(o)
                MERGE (p)-[:REQUESTED]->(r)
                """,
                **req,
            )

        counts = session.run(
            """
            MATCH (n) RETURN labels(n)[0] AS label, count(n) AS total
            ORDER BY label
            """
        ).data()

    driver.close()
    print(f"[OK] Neo4j seeded at {uri} -> {counts}")
    return True


def seed_milvus(seed: dict) -> bool:
    """Embed and upsert ShopEasy policy chunks into the Milvus collection."""
    host = os.getenv("MILVUS_HOST", "127.0.0.1")
    port = os.getenv("MILVUS_PORT", "19530")

    try:
        from pymilvus import MilvusClient
    except ImportError:
        print("[SKIP] pymilvus not installed. Run: pip install pymilvus sentence-transformers")
        return False

    try:
        from sentence_transformers import SentenceTransformer
    except ImportError:
        print("[SKIP] sentence-transformers not installed. Run: pip install sentence-transformers")
        return False

    try:
        client = MilvusClient(uri=f"http://{host}:{port}")
        client.list_collections()
    except Exception as exc:
        print(f"[SKIP] Milvus unreachable at {host}:{port}: {exc}")
        return False

    policies = seed.get("policies", [])
    if not policies:
        print("[SKIP] No policies found in seed JSON.")
        return False

    embedder = SentenceTransformer("all-MiniLM-L6-v2")
    texts = [f"{p['title']}: {p['text']}" for p in policies]
    vectors = embedder.encode(texts, normalize_embeddings=True).tolist()
    dim = len(vectors[0])

    if client.has_collection(COLLECTION_NAME):
        client.drop_collection(COLLECTION_NAME)

    client.create_collection(
        collection_name=COLLECTION_NAME,
        dimension=dim,
        metric_type="COSINE",
        auto_id=False,
    )

    rows = [
        {
            "id": idx + 1,
            "vector": vectors[idx],
            "policy_id": p["id"],
            "title": p["title"],
            "category": p["category"],
            "text": p["text"],
        }
        for idx, p in enumerate(policies)
    ]
    client.insert(collection_name=COLLECTION_NAME, data=rows)
    print(f"[OK] Milvus seeded at {host}:{port} -> collection '{COLLECTION_NAME}' ({len(rows)} rows, dim={dim})")
    return True


def main() -> int:
    """CLI entry point orchestrating Neo4j and Milvus Phase 2 seeding."""
    seed = load_seed()
    print(f"Loaded seed: {len(seed.get('orders', []))} orders, {len(seed.get('policies', []))} policies")
    neo4j_ok = seed_neo4j(seed)
    milvus_ok = seed_milvus(seed)
    if not (neo4j_ok or milvus_ok):
        print("\n[WARN] Neither Neo4j nor Milvus was seeded. Start Rancher Desktop and run:")
        print("       docker compose -f docker-compose.phase2.yml up -d")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
