"""
server/tools.py
---------------
Helper functions for the smart MCP tool endpoints:
  - lookup_price      : product info via Open Food Facts (free, no auth)
  - suggest_recipes   : recipe ideas via Google Gemini (free tier)
  - categorize_items  : grocery category grouping via Google Gemini (free tier)
"""

import json
import httpx
from langchain.chat_models import init_chat_model


# ---------------------------------------------------------------------------
# 1. Price / Product Lookup  — Open Food Facts API (free, no API key needed)
# ---------------------------------------------------------------------------

async def lookup_price(item_name: str) -> dict:
    """
    Search Open Food Facts for a grocery item and return product details.
    Actual prices are not available from free public APIs, so a price note
    is included instead.
    """
    base = {
        "item_name": item_name,
        "found": False,
        "price_note": "Prices vary by store. Check your local grocery store for exact pricing.",
        "source": "Open Food Facts",
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(
                "https://world.openfoodfacts.org/cgi/search.pl",
                params={
                    "search_terms": item_name,
                    "search_simple": 1,
                    "action": "process",
                    "json": 1,
                    "page_size": 3,
                    "fields": "product_name,product_name_en,brands,categories,nutrition_grades",
                },
                headers={"User-Agent": "AgentFlow-AI/1.0 (ashay@agentflow.ai)"},
            )

        # Guard against empty or non-JSON responses
        if not response.content or response.status_code != 200:
            return {**base, "price_note": "Product lookup service unavailable. Check your local store for pricing."}

        data = response.json()
    except (httpx.RequestError, json.JSONDecodeError, Exception):
        return {**base, "price_note": "Could not reach product database. Prices vary by store."}

    products = data.get("products", [])

    # Filter to products that actually have a name
    named = [p for p in products if p.get("product_name") or p.get("product_name_en")]
    if not named:
        return base

    product = named[0]
    return {
        "item_name": item_name,
        "found": True,
        "product_name": product.get("product_name") or product.get("product_name_en", "Unknown"),
        "brand": product.get("brands") or "Unknown",
        "categories": (product.get("categories") or "")[:200],   # trim long category strings
        "nutrition_grade": (product.get("nutrition_grades") or "").upper() or None,
        "price_note": "Prices vary by store. Check your local grocery store or app for exact pricing.",
        "source": "Open Food Facts",
    }


# ---------------------------------------------------------------------------
# 2. Recipe Suggestions  — powered by Google Gemini via LangChain (free tier)
# ---------------------------------------------------------------------------

async def suggest_recipes(item_names: list[str], list_name: str) -> dict:
    """
    Given a list of grocery item names, ask an LLM to suggest 3 simple
    recipes that can be made with some or all of those ingredients.
    """
    llm = init_chat_model(model="gemini-2.0-flash", model_provider="google-genai")

    items_str = ", ".join(item_names)
    prompt = (
        f"I have the following grocery items: {items_str}.\n\n"
        "Suggest exactly 3 simple recipes I can make using some or all of these ingredients. "
        "For each recipe:\n"
        "1. Give the recipe name\n"
        "2. List which of my ingredients it uses\n"
        "3. Write a 2-sentence description\n\n"
        "Format each recipe clearly, separated by a blank line."
    )

    response = await llm.ainvoke(prompt)
    return {
        "items_used": item_names,
        "recipes_text": response.content,
    }


# ---------------------------------------------------------------------------
# 3. Auto-Categorization  — powered by Google Gemini via LangChain (free tier)
# ---------------------------------------------------------------------------

async def categorize_items(item_names: list[str]) -> dict:
    """
    Given a list of grocery item names, ask an LLM to group them into
    standard grocery store categories and return the result as a dict.
    """
    llm = init_chat_model(model="gemini-2.0-flash", model_provider="google-genai")

    items_str = ", ".join(item_names)
    prompt = (
        f"Categorize these grocery items into standard grocery store sections: {items_str}\n\n"
        "Use these category names where applicable:\n"
        "Produce, Dairy & Eggs, Meat & Seafood, Bakery, Pantry & Dry Goods, "
        "Frozen Foods, Beverages, Snacks, Personal Care, Household, Other\n\n"
        "Return ONLY a valid JSON object where keys are category names and values are "
        "arrays of item names. Only include categories that have at least one item. "
        "Do not include any explanation or markdown — raw JSON only."
    )

    response = await llm.ainvoke(prompt)

    try:
        # Strip potential markdown code fences if the LLM wraps the JSON
        raw = response.content.strip().strip("```json").strip("```").strip()
        categories = json.loads(raw)
    except (json.JSONDecodeError, ValueError):
        # Graceful fallback — put everything in Other
        categories = {"Other": item_names}

    return {
        "categories": categories,
        "total_items": len(item_names),
    }
