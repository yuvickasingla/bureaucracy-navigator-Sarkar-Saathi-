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
# AGENT 11 — SCAM / TOUT ALERT SYSTEM
# ════════════════════════════════════════════════════════════════
def scam_alert_agent(certificate: str, state: str, district: str = "") -> dict:
    llm = get_llm()
 
    prompt = f"""
You are an expert on scams, frauds and touts targeting Indian government
certificate applicants. You have deep knowledge of how people get cheated
when applying for government certificates.
 
Analyze scam risks for:
Certificate : {certificate}
State       : {state}
District    : {district or 'Not specified'}
 
Provide a detailed scam alert report:
 
SCAM_RISK_LEVEL: <Low / Medium / High / Very High>
 
FAKE_WEBSITES:
- FAKE: <fake or suspicious website URL pattern> | REAL: <real official URL>
- FAKE: <another fake pattern> | REAL: <real official URL>
 
COMMON_SCAMS:
- SCAM: <scam name> | HOW: <how it works> | AMOUNT: <typical money lost> | AVOID: <how to avoid>
- SCAM: <scam name> | HOW: <how it works> | AMOUNT: <typical money lost> | AVOID: <how to avoid>
- SCAM: <scam name> | HOW: <how it works> | AMOUNT: <typical money lost> | AVOID: <how to avoid>
 
TOUT_HOTSPOTS:
- LOCATION: <specific location touts operate> | TACTIC: <what they say/do> | AVOID: <how to avoid>
- LOCATION: <another location> | TACTIC: <tactic> | AVOID: <how to avoid>
 
FAKE_CALLS_MESSAGES:
- <description of fake call/SMS/WhatsApp scam targeting this certificate>
- <another fake communication scam>
 
RED_FLAGS:
- <warning sign 1 that someone is trying to scam you>
- <warning sign 2>
- <warning sign 3>
- <warning sign 4>
- <warning sign 5>
 
SAFE_RULES:
- <golden rule 1 to stay safe>
- <golden rule 2>
- <golden rule 3>
- <golden rule 4>
 
OFFICIAL_HELPLINES:
- <helpline name>: <number> — <purpose>
- <helpline name>: <number> — <purpose>
 
Be very specific to {state} and {certificate}.
Include real scam patterns that actually happen in India.
"""
    raw    = llm.invoke(prompt).content.strip()
    result = {
        "raw":           raw,
        "risk_level":    "Medium",
        "fake_websites": [],
        "scams":         [],
        "tout_spots":    [],
        "fake_comms":    [],
        "red_flags":     [],
        "safe_rules":    [],
        "helplines":     []
    }
    section = ""
    for line in raw.split("\n"):
        line = line.strip()
        if not line: continue
        if line.startswith("SCAM_RISK_LEVEL:"):
            result["risk_level"] = line.replace("SCAM_RISK_LEVEL:","").strip()
        elif "FAKE_WEBSITES" in line:       section = "fake_web"
        elif "COMMON_SCAMS" in line:        section = "scams"
        elif "TOUT_HOTSPOTS" in line:       section = "touts"
        elif "FAKE_CALLS_MESSAGES" in line: section = "comms"
        elif "RED_FLAGS" in line:           section = "flags"
        elif "SAFE_RULES" in line:          section = "rules"
        elif "OFFICIAL_HELPLINES" in line:  section = "help"
        elif line.startswith("-"):
            item = line[1:].strip()
            if section == "fake_web":  result["fake_websites"].append(item)
            elif section == "scams":   result["scams"].append(item)
            elif section == "touts":   result["tout_spots"].append(item)
            elif section == "comms":   result["fake_comms"].append(item)
            elif section == "flags":   result["red_flags"].append(item)
            elif section == "rules":   result["safe_rules"].append(item)
            elif section == "help":    result["helplines"].append(item)
    return result
 
 


def document_scanner_agent(image_bytes: bytes, image_type: str = "image/jpeg") -> dict:
    import base64
    import os
    from groq import Groq
    from dotenv import load_dotenv
    load_dotenv()

    client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    b64_image = base64.standard_b64encode(image_bytes).decode("utf-8")

    prompt = """You are an expert Indian government document reader.

Carefully examine this document image and extract ALL visible information.

Respond in this EXACT format:

DOCUMENT_TYPE: <Aadhaar Card / PAN Card / Voter ID / Driving Licence / Ration Card / Birth Certificate / Caste Certificate / Income Certificate / Passport / Other>
CONFIDENCE: <High / Medium / Low>

EXTRACTED_FIELDS:
- NAME: <full name as on document>
- FATHER_NAME: <father's or husband's name if visible>
- DATE_OF_BIRTH: <DOB if visible>
- GENDER: <Male/Female/Other if visible>
- ADDRESS: <full address if visible>
- STATE: <state name extracted from address>
- DISTRICT: <district name extracted from address>
- PIN_CODE: <pincode if visible>
- ID_NUMBER: <document number — last 4 digits only for privacy>
- ISSUE_DATE: <date of issue if visible>
- EXPIRY_DATE: <expiry date if visible>
- ISSUING_AUTHORITY: <issuing office if visible>

DOCUMENT_QUALITY:
- CLARITY: <Clear / Slightly Blurry / Very Blurry>
- COMPLETE: <Yes / Partial>
- READABLE: <Yes / Partially / No>

ISSUES_FOUND:
- <any visible problem with the document>

SUGGESTIONS:
- <suggestion based on what was found>
- <suggestion 2>

If any field is not visible write N/A. Never make up information."""

    try:
        response = client.chat.completions.create(
            model="meta-llama/llama-4-scout-17b-16e-instruct",
            messages=[{
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{image_type};base64,{b64_image}"
                        }
                    },
                    {
                        "type": "text",
                        "text": prompt
                    }
                ]
            }],
            max_tokens=1024,
            temperature=0.1
        )
        raw = response.choices[0].message.content.strip()
    except Exception as e:
        raw = f"Error processing image: {str(e)}"

    # Parse response
    result = {
        "raw":         raw,
        "doc_type":    "Unknown",
        "confidence":  "Low",
        "fields":      {},
        "quality":     {},
        "issues":      [],
        "suggestions": []
    }
    section = ""
    for line in raw.split("\n"):
        line = line.strip()
        if not line: continue
        if line.startswith("DOCUMENT_TYPE:"):
            result["doc_type"]   = line.replace("DOCUMENT_TYPE:","").strip()
        elif line.startswith("CONFIDENCE:"):
            result["confidence"] = line.replace("CONFIDENCE:","").strip()
        elif "EXTRACTED_FIELDS" in line: section = "fields"
        elif "DOCUMENT_QUALITY" in line: section = "quality"
        elif "ISSUES_FOUND"     in line: section = "issues"
        elif "SUGGESTIONS"      in line: section = "suggestions"
        elif line.startswith("- ") and section == "fields":
            if ":" in line:
                k, v = line[2:].split(":", 1)
                result["fields"][k.strip()] = v.strip()
        elif line.startswith("- ") and section == "quality":
            if ":" in line:
                k, v = line[2:].split(":", 1)
                result["quality"][k.strip()] = v.strip()
        elif line.startswith("- ") and section == "issues":
            result["issues"].append(line[2:].strip())
        elif line.startswith("- ") and section == "suggestions":
            result["suggestions"].append(line[2:].strip())

    return result
