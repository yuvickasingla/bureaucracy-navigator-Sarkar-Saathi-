import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.documents import Document
from tavily import TavilyClient
from rag import build_temp_vectorstore, retrieve

load_dotenv()

def get_llm():
    return ChatGroq(
        api_key=os.getenv("GROQ_API_KEY"),
        model_name="llama-3.3-70b-versatile",
        temperature=0.2
    )

def get_tavily():           
    return TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

# ════════════════════════════════════════════════════════════════
# AGENT 1 — INTENT AGENT
# ════════════════════════════════════════════════════════════════
def intent_agent(query: str) -> dict:
    llm = get_llm()
    prompt = f"""
You are an Intent Extraction Agent for an Indian Government Services Navigator.

Analyze the user query and extract:
1. certificate_type: What certificate or service they need
2. state: Which Indian state (full name, e.g. Punjab, Uttar Pradesh)
3. district: Which district if mentioned (else write "Not specified")
4. category: SC / ST / OBC / General / EWS (if mentioned, else "Not specified")

User Query: "{query}"

Respond ONLY in this exact format:
CERTIFICATE: <certificate name>
STATE: <state name>
DISTRICT: <district name or Not specified>
CATEGORY: <category or Not specified>
"""
    response = llm.invoke(prompt)
    raw = response.content.strip()

    result = {
        "certificate": "Unknown",
        "state":       "Unknown",
        "district":    "Not specified",
        "category":    "Not specified"
    }
    for line in raw.split("\n"):
        if line.startswith("CERTIFICATE:"):
            result["certificate"] = line.replace("CERTIFICATE:", "").strip()
        elif line.startswith("STATE:"):
            result["state"]       = line.replace("STATE:", "").strip()
        elif line.startswith("DISTRICT:"):
            result["district"]    = line.replace("DISTRICT:", "").strip()
        elif line.startswith("CATEGORY:"):
            result["category"]    = line.replace("CATEGORY:", "").strip()
    return result


# ════════════════════════════════════════════════════════════════
# AGENT 2 — WEB SEARCH + RAG AGENT
# Fetches live data from official government websites
# ════════════════════════════════════════════════════════════════
def web_rag_agent(intent: dict) -> tuple:
    tavily = get_tavily()

    cert  = intent["certificate"]
    state = intent["state"]

    # Build targeted search queries for official sources
    queries = [
        f"{cert} {state} official government portal apply online site:gov.in",
        f"how to apply {cert} {state} step by step process documents required",
        f"{cert} {state} official website URL fees timeline eligibility"
    ]

    all_docs = []
    sources  = []

    for q in queries:
        try:
            results = tavily.search(
                query=q,
                search_depth="advanced",
                max_results=3,
                include_domains=[
                    "gov.in", "nic.in", "india.gov.in",
                    "digitalindia.gov.in", "uidai.gov.in",
                    "passportindia.gov.in", "sarathi.parivahan.gov.in",
                    "gst.gov.in", "incometax.gov.in"
                ]
            )
            for r in results.get("results", []):
                content = r.get("content", "")
                url     = r.get("url", "")
                title   = r.get("title", "")
                if content and len(content) > 100:
                    all_docs.append(Document(
                        page_content=f"Source: {title}\nURL: {url}\n\n{content}",
                        metadata={"url": url, "title": title}
                    ))
                    if url not in sources:
                        sources.append(url)
        except Exception:
            pass

    # Fallback: broader search if no gov.in results
    if len(all_docs) < 2:
        try:
            results = tavily.search(
                query=f"{cert} {state} government apply process India",
                search_depth="advanced",
                max_results=5
            )
            for r in results.get("results", []):
                content = r.get("content", "")
                url     = r.get("url", "")
                title   = r.get("title", "")
                if content and len(content) > 100:
                    all_docs.append(Document(
                        page_content=f"Source: {title}\nURL: {url}\n\n{content}",
                        metadata={"url": url, "title": title}
                    ))
                    if url not in sources:
                        sources.append(url)
        except Exception:
            pass

    # Build temporary vectorstore from live fetched content
    vectorstore = build_temp_vectorstore(all_docs) if all_docs else None
    return vectorstore, sources, all_docs


# ════════════════════════════════════════════════════════════════
# AGENT 3 — URL RESOLVER AGENT
# Extracts the correct official portal URL
# ════════════════════════════════════════════════════════════════
def url_resolver_agent(intent: dict, sources: list, all_docs: list) -> dict:
    llm = get_llm()

    # Give LLM the sources and ask it to identify official URL
    sources_text = "\n".join(sources[:10])
    docs_preview = "\n\n".join([d.page_content[:300] for d in all_docs[:4]])

    prompt = f"""
You are an Official Government Portal URL Resolver for India.

For the following certificate and state, identify the CORRECT official government portal.

Certificate : {intent['certificate']}
State       : {intent['state']}

Sources found by web search:
{sources_text}

Content preview:
{docs_preview}

Based on this, provide:
OFFICIAL_URL: <the most authentic official government URL to apply>
SEVA_KENDRA: <helpdesk or seva kendra URL if different, else same as above>
TIMELINE: <estimated processing timeline>
FEE: <application fee>

Only use URLs from gov.in, nic.in, or well-known official portals.
If unsure, use the most relevant gov.in URL found.
Respond ONLY in the exact format above.
"""
    response = llm.invoke(prompt)
    raw = response.content.strip()

    result = {
        "official_url":    "https://services.india.gov.in",
        "seva_kendra_url": "https://services.india.gov.in",
        "timeline":        "15–30 working days",
        "fee":             "Varies by state"
    }
    for line in raw.split("\n"):
        if line.startswith("OFFICIAL_URL:"):
            result["official_url"]    = line.replace("OFFICIAL_URL:", "").strip()
        elif line.startswith("SEVA_KENDRA:"):
            result["seva_kendra_url"] = line.replace("SEVA_KENDRA:", "").strip()
        elif line.startswith("TIMELINE:"):
            result["timeline"]        = line.replace("TIMELINE:", "").strip()
        elif line.startswith("FEE:"):
            result["fee"]             = line.replace("FEE:", "").strip()
    return result


# ════════════════════════════════════════════════════════════════
# AGENT 4 — GUIDE GENERATOR AGENT (GENERATIVE AI)
# ════════════════════════════════════════════════════════════════
def guide_generator_agent(intent: dict, vectorstore, all_docs: list) -> str:
    llm = get_llm()

    if vectorstore:
        query   = f"{intent['certificate']} {intent['state']} apply process"
        results = retrieve(query, vectorstore, k=4)
        context = "\n\n---\n\n".join([r.page_content for r in results])
    else:
        context = "\n\n".join([d.page_content[:500] for d in all_docs[:4]])

    prompt = f"""
You are an expert Indian Government Services Guide.

Using the context below, generate a clear helpful guide for:
Certificate : {intent['certificate']}
State       : {intent['state']}
District    : {intent['district']}
Category    : {intent['category']}

CONTEXT FROM LIVE GOVERNMENT SOURCES:
{context}

Generate a guide with these exact sections:
1. OVERVIEW — What this certificate is and why it is needed
2. ELIGIBILITY — Who can apply
3. STEP-BY-STEP PROCESS — Numbered steps clearly explained
4. DOCUMENTS REQUIRED — Bullet list
5. TIME AND COST — Timeline and fee
6. IMPORTANT TIPS — 3-4 practical tips

Be specific to the state. Be concise and practical.
Write in simple English anyone can understand.
"""
    response = llm.invoke(prompt)
    return response.content.strip()


# ════════════════════════════════════════════════════════════════
# AGENT 5 — FRICTION AGENT
# ════════════════════════════════════════════════════════════════
def friction_agent(intent: dict, vectorstore, all_docs: list) -> str:
    llm = get_llm()

    if vectorstore:
        query   = f"{intent['certificate']} {intent['state']} problems rejection issues"
        results = retrieve(query, vectorstore, k=3)
        context = "\n\n---\n\n".join([r.page_content for r in results])
    else:
        context = "\n\n".join([d.page_content[:400] for d in all_docs[:3]])

    prompt = f"""
You are a Bureaucracy Friction Detector for Indian government services.

Based on the context, identify TOP 3 common problems people face 
when applying for {intent['certificate']} in {intent['state']},
and provide a practical solution for each.

CONTEXT:
{context}

Respond in this exact format:

PROBLEM 1: <problem>
SOLUTION 1: <solution>

PROBLEM 2: <problem>
SOLUTION 2: <solution>

PROBLEM 3: <problem>
SOLUTION 3: <solution>

Be specific and practical.
"""
    response = llm.invoke(prompt)
    return response.content.strip()
