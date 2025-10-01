from typing import Dict, List, Tuple, Set
from schema.schema_summary import SCHEMA_SUMMARY
import difflib
import re

# --------------------------
# Load schema summary
# --------------------------
SCHEMA_DICT: Dict[str, List[str]] = SCHEMA_SUMMARY

# Generic/common columns (ignored for scoring relevance)
GENERIC_COLUMNS = {
    "id",
    "created",
    "created_on",
    "updated",
    "updated_on",
    "active",
    "deleted",
    "description",
    "email",
    "title",
}

# Synonyms (bidirectional only for critical keys)
SYNONYMS = {
    # Core entities
    "user": ["customer", "client", "account", "member", "employee"],
    "login": ["signin", "authentication", "credentials", "session"],
    "role": ["permission", "access_level", "privilege"],
    "order": [
        "sale_order",
        "purchase_order",
        "pos_sale_order",
        "distributor_sale_order",
    ],
    "invoice": ["bill", "customer_invoice"],
    # Inventory
    "inventory": ["stock", "product_inventory_warehouse"],
    "stock": ["quantity"],
    # Products
    "product": ["item", "sku"],
    "sku": ["model_number"],
    # Warehousing
    "warehouse": ["ware_house", "branch"],
    # Names
    "name": ["product_name", "brand_name", "category_name"],
    "product_name": ["name"],
    # Numbers
    "total": ["sum", "aggregate"],
    "average": ["avg", "mean"],
    "count": ["number", "qty", "quantity"],
    "price": ["amount", "rate", "retail_price", "base_price"],
}

BIDIRECTIONAL_KEYS = {"product", "name", "stock", "order", "invoice"}
for k in list(SYNONYMS.keys()):
    if k in BIDIRECTIONAL_KEYS:
        for v in SYNONYMS[k]:
            SYNONYMS.setdefault(v, []).append(k)

# --------------------------
# Join hints
# --------------------------
JOIN_HINTS = {
    "pos_sale_order_line_item": [
        "pos_sale_order_line_item.pos_sale_order_id → pos_sale_order.id",
        "pos_sale_order_line_item.product_id → product.id",
    ],
    "purchase_order_line_item": [
        "purchase_order_line_item.purchase_order_id → purchase_order.id",
        "purchase_order_line_item.product_id → product.id",
    ],
    "distributor_sale_order_line_item": [
        "distributor_sale_order_line_item.distributor_sale_order_id → distributor_sale_order.id",
        "distributor_sale_order_line_item.product_id → product.id",
    ],
    "product_inventory_warehouse": [
        "product_inventory_warehouse.product_id → product.id",
        "product_inventory_warehouse.warehouse_id → ware_house.id",
        "Use product.product_name with LIKE for filtering",
    ],
    "user_roles": [
        "user_roles.user_id → user.user_id",
        "user_roles.role_id → role.role_id",
    ],
    "role_permissions": [
        "role_permissions.role_id → role.role_id",
        "role_permissions.permission_id → permission.permission_id",
    ],
}

# --------------------------
# Helpers
# --------------------------


def normalize(word: str) -> str:
    """Normalize word by lowercasing, stripping plurals, and removing symbols."""
    w = re.sub(r"[^a-z0-9]", "", word.lower().strip())
    if w.endswith("ies"):
        return w[:-3] + "y"
    if w.endswith("es"):
        return w[:-2]
    if w.endswith("s") and not w.endswith("ss"):
        return w[:-1]
    return w


def fuzzy_match(word: str, vocab: List[str], cutoff: float = 0.75) -> str:
    """Fuzzy match word against vocab with prefix preference."""
    norm_vocab = [normalize(v) for v in vocab]
    if word in norm_vocab:
        return word
    for v in norm_vocab:
        if v.startswith(word) or word.startswith(v):
            return v
    matches = difflib.get_close_matches(word, norm_vocab, n=1, cutoff=cutoff)
    return matches[0] if matches else word


def expand_with_synonyms(words: List[str]) -> List[str]:
    """Expand with one-level synonyms (no recursive explosion)."""
    expanded = set(words)
    for w in list(words):
        for syn in SYNONYMS.get(w, []):
            expanded.add(syn)
    return list(expanded)


def score_table_relevance(table: str, cols: List[str], q_words: List[str]) -> int:
    """Score how relevant a table is to a query."""
    score = 0
    t_norm = normalize(table)

    # Table name relevance
    if t_norm in q_words:
        score += 10
    elif any(q in t_norm or t_norm in q for q in q_words):
        score += 5

    # Synonym hits
    for q in q_words:
        if q in SYNONYMS and t_norm in SYNONYMS[q]:
            score += 5

    # Column matches
    for col in cols:
        col_name = normalize(col.split()[0])
        if col_name in q_words and col_name not in GENERIC_COLUMNS:
            score += 3
        if "id" in col_name and any(x in q_words for x in ["order", "product", "user"]):
            score += 1

    return score


def collect_fk_links(schema: Dict[str, List[str]]) -> Dict[str, Set[str]]:
    """Extract foreign key relationships from schema text."""
    fk_map = {t: set() for t in schema}
    for table, cols in schema.items():
        for col in cols:
            if "->" in col:
                ref = col.split("->")[1].split(".")[0].strip()
                if ref in schema:
                    fk_map[table].add(ref)
                    fk_map[ref].add(table)
    return fk_map


def expand_related_tables(
    initial: Set[str], fk_map: Dict[str, Set[str]], max_hops: int = 2
) -> Set[str]:
    """Expand to related tables via FK up to N hops."""
    expanded = set(initial)
    frontier = set(initial)
    for _ in range(max_hops):
        new_frontier = set()
        for t in frontier:
            for neighbor in fk_map.get(t, []):
                if neighbor not in expanded:
                    expanded.add(neighbor)
                    new_frontier.add(neighbor)
        frontier = new_frontier
    return expanded


def enforce_product_name_like(sql: str) -> str:
    """Ensure product_name filters use LIKE instead of =."""
    if "product_name" in sql:
        sql = re.sub(
            r"p\.product_name\s*=\s*'([^']+)'",
            r"p.product_name LIKE '%\1%'",
            sql,
            flags=re.IGNORECASE,
        )
    return sql


# --------------------------
# Main functions
# --------------------------


def get_relevant_schema(
    question: str,
    schema: Dict[str, List[str]] = SCHEMA_DICT,
    top_n: int = 8,
    min_score: int = 2,
) -> Dict[str, List[str]]:
    """Select a subset of schema relevant to a natural language question."""
    raw_words = re.findall(r"\b\w+\b", question.lower())
    q_words = [normalize(w) for w in raw_words if len(w) > 2]

    vocab = set(schema.keys()) | {
        normalize(c.split()[0]) for cols in schema.values() for c in cols
    }
    q_words = [fuzzy_match(w, list(vocab), cutoff=0.75) for w in q_words]
    q_words = expand_with_synonyms(q_words)

    scores: List[Tuple[str, int]] = []
    for table, cols in schema.items():
        score = score_table_relevance(table, cols, q_words)
        if score >= min_score:
            scores.append((table, score))

    scores.sort(key=lambda x: x[1], reverse=True)
    top_tables = {t for t, _ in scores[:top_n]}

    fk_map = collect_fk_links(schema)
    expanded_tables = expand_related_tables(top_tables, fk_map, max_hops=2)

    # Conditional forced inclusions
    if any(w in q_words for w in ["order", "sale"]):
        if "pos" in q_words:
            expanded_tables |= {"pos_sale_order", "pos_sale_order_line_item"}
        if "purchase" in q_words:
            expanded_tables |= {"purchase_order", "purchase_order_line_item"}
        if "distributor" in q_words:
            expanded_tables |= {
                "distributor_sale_order",
                "distributor_sale_order_line_item",
            }

    if any(w in q_words for w in ["invoice"]):
        expanded_tables |= {
            "invoice_distributor_sale_order",
            "invoice_distributor_sale_order_line_item",
            "distributor_sale_order",
        }

    if any(w in q_words for w in ["product", "sku", "item", "product_name"]):
        expanded_tables |= {"product", "product_inventory_warehouse"}

    if any(w in q_words for w in ["stock", "inventory", "quantity"]):
        expanded_tables |= {
            "product_inventory_warehouse",
            "inventory_adjustment",
            "inventory_adjustment_line_items",
            "product",
        }

    return {t: schema[t] for t in sorted(expanded_tables) if t in schema}


def schema_to_prompt(schema_subset: Dict[str, List[str]]) -> str:
    """Format schema subset into text for LLM prompts (always include ALL columns)."""
    lines = ["# Schema (only use these tables/columns)"] 
    for table in sorted(schema_subset):
        cols = ", ".join(schema_subset[table])  # ✅ keep all columns
        lines.append(f"Table: {table} → {cols}")
        if table in JOIN_HINTS:
            for hint in JOIN_HINTS[table]:
                lines.append(f"  Join: {hint}")
    return "\n".join(lines)
