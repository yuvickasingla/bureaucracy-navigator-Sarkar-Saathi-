import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

def get_llm():
    return ChatGroq(
        api_key=os.getenv("GROQ_API_KEY"),
        model_name="llama-3.3-70b-versatile",
        temperature=0.2
    )

# ════════════════════════════════════════════════════════════════
# CONVERSATIONAL MEMORY AGENT
# ════════════════════════════════════════════════════════════════
class ConversationalAgent:
    def __init__(self, user_name="User", user_state=""):
        self.llm          = get_llm()
        self.user_name    = user_name
        self.user_state   = user_state
        self.history      = []
        self.context      = {}

    def set_context(self, intent, guide, urls, friction=""):
        self.context = {
            "certificate":     intent.get("certificate", ""),
            "state":           intent.get("state", ""),
            "district":        intent.get("district", ""),
            "category":        intent.get("category", ""),
            "guide":           guide,
            "friction":        friction,
            "official_url":    urls.get("official_url", ""),
            "seva_kendra_url": urls.get("seva_kendra_url", ""),
            "timeline":        urls.get("timeline", ""),
            "fee":             urls.get("fee", ""),
        }

    def chat(self, user_message: str) -> str:
        llm = get_llm()
        ctx = ""
        if self.context:
            ctx = f"""
=== SEARCH CONTEXT ===
Certificate  : {self.context['certificate']}
State        : {self.context['state']}
District     : {self.context['district']}
Category     : {self.context['category']}
Official URL : {self.context['official_url']}
Timeline     : {self.context['timeline']}
Fee          : {self.context['fee']}

Full Guide:
{self.context['guide']}

Common Problems:
{self.context['friction']}
=== END CONTEXT ===
"""
        hist = ""
        for msg in self.history[-8:]:
            role = self.user_name if msg["role"] == "user" else "Sarkar Saathi"
            hist += f"{role}: {msg['content']}\n\n"

        prompt = f"""You are Sarkar Saathi, a friendly expert Indian Government Services assistant.
You are talking to {self.user_name} who lives in {self.user_state or self.context.get('state','India')}.

{ctx}

=== CONVERSATION HISTORY ===
{hist}
=== END HISTORY ===

{self.user_name}'s new question: {user_message}

INSTRUCTIONS:
- Answer based on the search context above — be SPECIFIC not generic
- If they say "step 3" or "that document" — refer to the guide above
- If they ask about delays or rejection — refer to their specific certificate
- Cite RTI Act 2005 or Right to Service Act for legal questions
- Be concise, warm and practical
- If you don't know something — say so honestly

Answer:"""
        response = llm.invoke(prompt)
        answer   = response.content.strip()
        self.history.append({"role": "user",      "content": user_message})
        self.history.append({"role": "assistant", "content": answer})
        return answer

    def get_history(self):
        return self.history

    def set_history(self, history):
        self.history = history

    def get_session_key(self):
        return f"{self.context.get('certificate','unknown')}_{self.context.get('state','unknown')}".replace(" ", "_").lower()

    def clear(self):
        self.history = []
        self.context = {}


# ════════════════════════════════════════════════════════════════
# AGENT 6 — RTI AUTO-DRAFTER
# ════════════════════════════════════════════════════════════════
def rti_drafter_agent(certificate, state, application_date,
                      applicant_name, application_number, issue_description):
    llm = get_llm()

    pio_prompt = f"""
You are an RTI expert for India.
For a delayed/rejected {certificate} application in {state}, provide:
PIO_OFFICE: <exact Public Information Officer office name>
PIO_DESIGNATION: <exact designation>
DEPARTMENT: <exact department name>
RTI_FEE: <RTI fee, usually Rs 10>
SLA_DAYS: <legally mandated days for {certificate} in {state}>
RIGHT_TO_SERVICE_ACT: <exact name of Right to Service Act for {state} with year>
Be specific and accurate.
"""
    pio_raw  = llm.invoke(pio_prompt).content.strip()
    pio_info = {
        "office":      "Public Information Officer",
        "designation": "Tehsildar / Competent Authority",
        "department":  "Revenue Department",
        "fee":         "Rs. 10",
        "sla":         "30 working days",
        "act":         "Right to Information Act 2005"
    }
    for line in pio_raw.split("\n"):
        if line.startswith("PIO_OFFICE:"):
            pio_info["office"]      = line.replace("PIO_OFFICE:", "").strip()
        elif line.startswith("PIO_DESIGNATION:"):
            pio_info["designation"] = line.replace("PIO_DESIGNATION:", "").strip()
        elif line.startswith("DEPARTMENT:"):
            pio_info["department"]  = line.replace("DEPARTMENT:", "").strip()
        elif line.startswith("RTI_FEE:"):
            pio_info["fee"]         = line.replace("RTI_FEE:", "").strip()
        elif line.startswith("SLA_DAYS:"):
            pio_info["sla"]         = line.replace("SLA_DAYS:", "").strip()
        elif line.startswith("RIGHT_TO_SERVICE_ACT:"):
            pio_info["act"]         = line.replace("RIGHT_TO_SERVICE_ACT:", "").strip()

    draft_prompt = f"""
Draft a formal legally sound RTI application under RTI Act 2005 for:

Applicant Name       : {applicant_name}
Certificate Needed   : {certificate}
State                : {state}
Application Date     : {application_date}
Application Number   : {application_number}
Issue                : {issue_description}
PIO Office           : {pio_info['office']}
Department           : {pio_info['department']}
Legal SLA            : {pio_info['sla']}

The RTI must include:
1. Proper salutation to PIO
2. Subject line
3. Clear information sought (5-7 specific questions)
4. Reference to RTI Act 2005 Section 6(1)
5. Reference to Right to Service Act violation
6. Request for action under Section 20 for delay
7. Closing with applicant details
8. List of enclosures

Write in formal English with exact section numbers.
"""
    draft = llm.invoke(draft_prompt).content.strip()

    return {
        "rti_application": draft,
        "pio_info":        pio_info,
        "submission_note": f"""
HOW TO SUBMIT THIS RTI:
1. Print on plain A4 paper
2. Attach postal order / DD of {pio_info['fee']} in favour of Accounts Officer
3. Send by Speed Post to: {pio_info['office']}, {pio_info['department']}, {state}
4. Keep acknowledgement copy safely
5. Response must come within 30 days under RTI Act
6. If no response in 30 days — file First Appeal to First Appellate Authority
7. If still no response — file Second Appeal to State/Central Information Commission
"""
    }


# ════════════════════════════════════════════════════════════════
# AGENT 7 — REJECTION PREDICTOR
# ════════════════════════════════════════════════════════════════
def rejection_predictor_agent(certificate, state, user_documents, user_profile):
    llm = get_llm()

    docs_text    = "\n".join([f"- {d}" for d in user_documents])
    profile_text = "\n".join([f"- {k}: {v}" for k, v in user_profile.items()])

    prompt = f"""
You are an expert Indian bureaucracy analyst.

Analyze rejection risk for:
Certificate : {certificate}
State       : {state}

User's Documents:
{docs_text}

User Profile:
{profile_text}

Provide:
REJECTION_PROBABILITY: <percentage>
RISK_LEVEL: <Low / Medium / High / Very High>

MISSING_DOCUMENTS:
- <missing document 1>
- <missing document 2>

REJECTION_RISKS:
- RISK: <reason> | SEVERITY: High/Medium/Low | FIX: <solution>
- RISK: <reason> | SEVERITY: High/Medium/Low | FIX: <solution>
- RISK: <reason> | SEVERITY: High/Medium/Low | FIX: <solution>

STRENGTHENING_TIPS:
- <tip 1>
- <tip 2>
- <tip 3>

BEST_TIME_TO_APPLY: <best time>

Be very specific to {state}.
"""
    raw    = llm.invoke(prompt).content.strip()
    result = {
        "raw": raw, "probability": "Unknown", "risk_level": "Medium",
        "missing_docs": [], "risks": [], "tips": [],
        "best_time": "Tuesday to Thursday, avoid March"
    }
    lines           = raw.split("\n")
    current_section = ""
    for line in lines:
        line = line.strip()
        if line.startswith("REJECTION_PROBABILITY:"):
            result["probability"]  = line.replace("REJECTION_PROBABILITY:", "").strip()
        elif line.startswith("RISK_LEVEL:"):
            result["risk_level"]   = line.replace("RISK_LEVEL:", "").strip()
        elif line.startswith("BEST_TIME_TO_APPLY:"):
            result["best_time"]    = line.replace("BEST_TIME_TO_APPLY:", "").strip()
        elif "MISSING_DOCUMENTS" in line:
            current_section = "missing"
        elif "REJECTION_RISKS" in line:
            current_section = "risks"
        elif "STRENGTHENING_TIPS" in line:
            current_section = "tips"
        elif line.startswith("-") and current_section == "missing":
            result["missing_docs"].append(line[1:].strip())
        elif line.startswith("-") and current_section == "risks":
            result["risks"].append(line[1:].strip())
        elif line.startswith("-") and current_section == "tips":
            result["tips"].append(line[1:].strip())
    return result


# ════════════════════════════════════════════════════════════════
# AGENT 8 — DEPENDENCY CHAIN MAPPER
# ════════════════════════════════════════════════════════════════
def dependency_mapper_agent(certificate, state):
    llm = get_llm()

    prompt = f"""
You are an expert in Indian government certificate dependencies.

Map the complete dependency chain for: {certificate} in {state}

DIRECT_DEPENDENCIES:
- <certificate/document directly needed>

LEVEL_2_DEPENDENCIES:
- <what is needed to get the direct dependencies>

ALREADY_HAVE_LIKELY:
- <documents most people already have>

NEED_TO_GET_FIRST:
- <certificates that need to be applied for first>

OPTIMAL_ORDER:
Step 1: <first thing>
Step 2: <second thing>
Step 3: <third thing>
Step 4: <fourth thing if needed>
Step 5: Get {certificate}

TOTAL_ESTIMATED_TIME: <total time from scratch>
COMPLEXITY_SCORE: <1-10>
"""
    raw    = llm.invoke(prompt).content.strip()
    result = {
        "raw": raw, "target": certificate, "state": state,
        "direct_deps": [], "level2_deps": [], "already_have": [],
        "need_to_get": [], "optimal_order": [],
        "total_time": "Unknown", "complexity": "5"
    }
    lines           = raw.split("\n")
    current_section = ""
    for line in lines:
        line = line.strip()
        if "DIRECT_DEPENDENCIES" in line:
            current_section = "direct"
        elif "LEVEL_2_DEPENDENCIES" in line:
            current_section = "level2"
        elif "ALREADY_HAVE_LIKELY" in line:
            current_section = "have"
        elif "NEED_TO_GET_FIRST" in line:
            current_section = "get"
        elif "OPTIMAL_ORDER" in line:
            current_section = "order"
        elif line.startswith("TOTAL_ESTIMATED_TIME:"):
            result["total_time"]  = line.replace("TOTAL_ESTIMATED_TIME:", "").strip()
        elif line.startswith("COMPLEXITY_SCORE:"):
            result["complexity"]  = line.replace("COMPLEXITY_SCORE:", "").strip()
        elif line.startswith("-") and current_section == "direct":
            result["direct_deps"].append(line[1:].strip())
        elif line.startswith("-") and current_section == "level2":
            result["level2_deps"].append(line[1:].strip())
        elif line.startswith("-") and current_section == "have":
            result["already_have"].append(line[1:].strip())
        elif line.startswith("-") and current_section == "get":
            result["need_to_get"].append(line[1:].strip())
        elif line.startswith("Step") and current_section == "order":
            result["optimal_order"].append(line.strip())
    return result




# ════════════════════════════════════════════════════════════════
# AGENT 10 — ELIGIBILITY SCREENER
# ════════════════════════════════════════════════════════════════
def eligibility_screener_agent(user_profile):
    llm = get_llm()

    profile_text = "\n".join([f"- {k}: {v}" for k, v in user_profile.items()])

    prompt = f"""
You are an expert on Indian government welfare schemes and subsidies.

Based on the profile below, identify ALL central and state schemes the user qualifies for.

User Profile:
{profile_text}

TOTAL_SCHEMES_FOUND: <number>

SCHEMES:
SCHEME_NAME: <name>
CATEGORY: <Health/Education/Housing/Financial/Agriculture/Employment/Social Welfare>
BENEFIT: <what user gets with specific amounts>
ELIGIBILITY_MATCH: <why this user qualifies>
HOW_TO_APPLY: <portal URL or office>
ANNUAL_BENEFIT_VALUE: Rs <approximate annual value>
DEADLINE: <deadline or Ongoing>
---
SCHEME_NAME: <next scheme>
...

Include central + state schemes for {user_profile.get('state','India')}.
Rank by benefit value — highest first.
Be specific about amounts.
"""
    raw     = llm.invoke(prompt).content.strip()
    schemes = []
    current = {}
    total   = 0

    for line in raw.split("\n"):
        line = line.strip()
        if line.startswith("TOTAL_SCHEMES_FOUND:"):
            try:    total = int(line.replace("TOTAL_SCHEMES_FOUND:", "").strip())
            except: total = 0
        elif line.startswith("SCHEME_NAME:"):
            if current.get("name"):
                schemes.append(current)
            current = {"name": line.replace("SCHEME_NAME:", "").strip()}
        elif line.startswith("CATEGORY:"):
            current["category"] = line.replace("CATEGORY:", "").strip()
        elif line.startswith("BENEFIT:"):
            current["benefit"]  = line.replace("BENEFIT:", "").strip()
        elif line.startswith("ELIGIBILITY_MATCH:"):
            current["why"]      = line.replace("ELIGIBILITY_MATCH:", "").strip()
        elif line.startswith("HOW_TO_APPLY:"):
            current["apply"]    = line.replace("HOW_TO_APPLY:", "").strip()
        elif line.startswith("ANNUAL_BENEFIT_VALUE:"):
            current["value"]    = line.replace("ANNUAL_BENEFIT_VALUE:", "").strip()
        elif line.startswith("DEADLINE:"):
            current["deadline"] = line.replace("DEADLINE:", "").strip()
        elif line == "---" and current.get("name"):
            schemes.append(current)
            current = {}

    if current.get("name"):
        schemes.append(current)

    return {"total": total or len(schemes), "schemes": schemes, "raw": raw}
