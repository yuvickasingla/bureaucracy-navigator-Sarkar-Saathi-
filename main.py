import os
from dotenv import load_dotenv
from rag import initialize_rag, retrieve
from agents import (
    intent_agent,
    rag_retriever_agent,
    url_resolver_agent,
    guide_generator_agent,
    friction_agent
)

load_dotenv()

# ── Pretty print helpers ─────────────────────────────────────────
def divider():
    print("\n" + "═" * 60)

def section(title):
    print(f"\n{'─' * 60}")
    print(f"  {title}")
    print(f"{'─' * 60}")

# ── Main Pipeline ────────────────────────────────────────────────
def run_pipeline(query: str):
    divider()
    print("  🇮🇳  INDIA BUREAUCRACY NAVIGATOR")
    print("  Powered by RAG + Generative AI + Agentic AI")
    divider()
    print(f"\n  📝 Your Query: {query}")

    # ── STEP 1: Initialize RAG ───────────────────────────────────
    print("\n⚙️  Initializing RAG Knowledge Base...")
    vectorstore = initialize_rag()

    # ── STEP 2: Intent Agent ─────────────────────────────────────
    intent = intent_agent(query)

    # ── STEP 3: RAG Retriever Agent ──────────────────────────────
    rag_results = rag_retriever_agent(intent, vectorstore)

    # ── STEP 4: URL Resolver Agent ───────────────────────────────
    urls = url_resolver_agent(intent, rag_results)

    # ── STEP 5: Guide Generator Agent ───────────────────────────
    guide = guide_generator_agent(intent, rag_results)

    # ── STEP 6: Friction Agent ───────────────────────────────────
    friction = friction_agent(intent, rag_results)

    # ════════════════════════════════════════════════════════════
    # FINAL OUTPUT
    # ════════════════════════════════════════════════════════════
    divider()
    print("  📋  RESULT")
    divider()

    section("🏛️  CERTIFICATE DETAILS")
    print(f"  Certificate : {intent['certificate']}")
    print(f"  State       : {intent['state']}")
    print(f"  District    : {intent['district']}")
    if intent['category'] != "Not specified":
        print(f"  Category    : {intent['category']}")

    section("🔗  OFFICIAL PORTALS")
    print(f"  Apply Online  : {urls['official_url']}")
    print(f"  Seva Kendra   : {urls['seva_kendra_url']}")
    print(f"  Timeline      : {urls['timeline']}")
    print(f"  Fee           : {urls['fee']}")

    section("📖  COMPLETE GUIDE")
    print(guide)

    section("⚠️  COMMON PROBLEMS & SOLUTIONS")
    print(friction)

    divider()
    print("  ✅  End of Report")
    divider()


# ── Entry Point ──────────────────────────────────────────────────
if __name__ == "__main__":
    print("\n" + "═" * 60)
    print("  🇮🇳  INDIA BUREAUCRACY NAVIGATOR")
    print("═" * 60)
    print("\nExamples you can try:")
    print("  - I need a caste certificate in Ludhiana Punjab")
    print("  - How to get income certificate in UP")
    print("  - Driving licence process in Maharashtra")
    print("  - OBC certificate for college admission in Karnataka")
    print("  - Passport application in Tamil Nadu")
    print("  - GST registration for my new business")
    print("  - MSME registration for my shop")
    print()

    query = input("Enter your query: ").strip()

    if query:
        run_pipeline(query)
    else:
        print("❌ No query entered. Please try again.")
