import streamlit as st
from auth import (signup, login, save_search_history,
                  save_chat_history, get_search_history)
from agents_advanced import (
    ConversationalAgent, rti_drafter_agent,
    rejection_predictor_agent, dependency_mapper_agent,
    eligibility_screener_agent
)
from agents import (
    intent_agent, web_rag_agent,
    url_resolver_agent, guide_generator_agent, friction_agent
)
from agents_extra import scam_alert_agent, document_scanner_agent
 
st.set_page_config(
    page_title="Sarkar Saathi",
    page_icon="🇮🇳",
    layout="wide",
    initial_sidebar_state="expanded"
)
 
# ── Session state init ────────────────────────────────────────────
for k, v in {
    "logged_in":   False,
    "user":        None,
    "mem_agent":   None,
    "last_result": None,
    "query_val":   "",
    "chat_open":   False,
    "chat_history": [],
    "cv_result":   None,
}.items():
    if k not in st.session_state:
        st.session_state[k] = v
 
# ── Global CSS ────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=Inter:wght@300;400;500;600;700&display=swap');
 
:root {
  --a:#E8500A; --a2:#F97316;
  --g:#059669; --g2:#10B981;
  --b:#2563EB; --b2:#3B82F6;
  --r:#DC2626; --r2:#EF4444;
  --gold:#D97706;
  --bg:#0A0F1C; --bg2:#0F1628;
  --s:#141D2E;  --s2:#1A2540; --s3:#1F2D4A;
  --t:#F1F5F9;  --t2:#CBD5E1; --t3:#94A3B8;
  --br:#1E2D45; --br2:#243352;
  --rd:12px;
}
 
html,body,[class*="css"]{
  font-family:'Inter',sans-serif !important;
  background:var(--bg) !important;
  color:var(--t) !important;
}
#MainMenu,footer,header{visibility:hidden;}
.block-container{padding:0 2rem 4rem !important;max-width:1300px;}
 
/* ── Force all text readable ── */
p,span,div,label,li,td,th,
.stMarkdown,.stMarkdown p,.stMarkdown div,.stMarkdown li,
div[data-testid="stMarkdownContainer"],
div[data-testid="stMarkdownContainer"] p,
div[data-testid="stMarkdownContainer"] li{color:var(--t) !important;}
 
/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"]{
  background:var(--s) !important;
  border-radius:10px !important;
  padding:3px !important;
  border:1px solid var(--br2) !important;
  gap:2px !important;
}
.stTabs [data-baseweb="tab"]{
  color:var(--t3) !important;
  font-weight:500 !important;
  font-size:0.83rem !important;
  border-radius:8px !important;
  padding:7px 14px !important;
  background:transparent !important;
  letter-spacing:0.2px !important;
}
.stTabs [aria-selected="true"]{background:var(--a) !important;color:#FFF !important;}
.stTabs [data-baseweb="tab-panel"]{padding-top:1.5rem !important;}
 
/* ── Form inputs ── */
.stTextInput label,.stSelectbox label,.stNumberInput label,
.stCheckbox label,.stTextArea label,.stRadio label{
  color:var(--t2) !important;font-weight:500 !important;font-size:0.83rem !important;
}
.stTextInput input,.stTextArea textarea{
  background:var(--s2) !important;color:var(--t) !important;
  border:1px solid var(--br2) !important;border-radius:8px !important;
  font-size:0.92rem !important;
}
.stTextInput input:focus,.stTextArea textarea:focus{
  border-color:var(--a) !important;
  box-shadow:0 0 0 3px rgba(232,80,10,0.15) !important;
}
div[data-baseweb="select"]>div{
  background:var(--s2) !important;
  border:1px solid var(--br2) !important;
  border-radius:8px !important;
  color:var(--t) !important;
}
div[data-baseweb="select"] span{color:var(--t) !important;}
div[data-baseweb="popover"],div[data-baseweb="menu"]{
  background:var(--s2) !important;border:1px solid var(--br2) !important;
}
div[data-baseweb="menu"] li{color:var(--t) !important;}
div[data-baseweb="menu"] li:hover{background:var(--s3) !important;}
 
/* ── Buttons ── */
.stButton>button[kind="primary"]{
  background:var(--a) !important;border:none !important;
  border-radius:8px !important;color:#FFF !important;
  font-weight:600 !important;font-size:0.88rem !important;
  height:42px !important;letter-spacing:0.2px !important;
}
.stButton>button[kind="primary"]:hover{opacity:0.88 !important;}
.stButton>button[kind="secondary"]{
  background:var(--s2) !important;border:1px solid var(--br2) !important;
  border-radius:8px !important;color:var(--t2) !important;
  font-weight:500 !important;font-size:0.83rem !important;
}
 
/* ── Misc ── */
.stCheckbox label p{color:var(--t2) !important;font-size:0.85rem !important;}
.stExpander{border:1px solid var(--br2) !important;border-radius:10px !important;background:var(--s) !important;}
.stExpander summary{color:var(--t2) !important;font-weight:500 !important;}
.stNumberInput input{color:var(--t) !important;background:var(--s2) !important;}
.stProgress>div>div{background:var(--a) !important;}
.stRadio label{color:var(--t2) !important;}
.stAlert p{color:var(--t) !important;}
div[data-testid="stFileUploader"]{
  background:var(--s) !important;
  border:2px dashed var(--br2) !important;
  border-radius:10px !important;
}
div[data-testid="stFileUploader"] *{color:var(--t2) !important;}
 
/* ── Topbar ── */
.topbar{
  background:linear-gradient(180deg,var(--bg2) 0%,transparent 100%);
  border-bottom:1px solid var(--br);
  padding:1.2rem 2rem 1rem;
  margin:0 -2rem 2rem;
  display:flex;align-items:center;justify-content:space-between;
}
.brand{font-family:'Cormorant Garamond',serif;font-size:1.6rem;font-weight:700;color:var(--t) !important;letter-spacing:-0.5px;}
.brand span{color:var(--a) !important;}
.brand-sub{font-size:0.68rem;color:var(--t3) !important;letter-spacing:1.5px;text-transform:uppercase;margin-top:1px;}
.tricolor{width:32px;height:3px;background:linear-gradient(90deg,var(--a) 33%,#FFF 33% 66%,var(--g) 66%);border-radius:2px;margin-bottom:5px;}
 
/* ── Auth page ── */
.auth-hero{text-align:center;padding:3rem 1rem 2rem;}
.big-title{font-family:'Cormorant Garamond',serif;font-size:3.8rem;font-weight:700;color:var(--t) !important;line-height:1;margin-bottom:0.5rem;}
.big-title span{color:var(--a) !important;}
.tagline{font-size:0.88rem;color:var(--t3) !important;letter-spacing:0.5px;margin-bottom:2.5rem;}
.feat-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;max-width:860px;margin:0 auto 3rem;}
.feat-pill{background:var(--s);border:1px solid var(--br2);border-radius:10px;padding:14px 10px;text-align:center;}
.feat-pill .fi{font-size:1.5rem;margin-bottom:5px;}
.feat-pill .fn{font-size:0.75rem;font-weight:600;color:var(--t2) !important;}
.feat-pill .fd{font-size:0.68rem;color:var(--t3) !important;margin-top:2px;}
.auth-card-title{font-family:'Cormorant Garamond',serif;font-size:1.5rem;font-weight:700;color:var(--t) !important;margin-bottom:0.2rem;}
.auth-card-sub{font-size:0.8rem;color:var(--t3) !important;margin-bottom:1.4rem;}
 
/* ── Section headings ── */
.sh{
  font-family:'Cormorant Garamond',serif;font-size:1.2rem;font-weight:700;
  color:var(--t) !important;margin:2rem 0 0.8rem;
  display:flex;align-items:center;gap:8px;letter-spacing:-0.2px;
}
.sh::after{content:'';flex:1;height:1px;background:var(--br2);}
 
/* ── Cards ── */
.gc{background:var(--s);border:1px solid var(--br2);border-radius:var(--rd);padding:1.4rem 1.6rem;margin-bottom:1rem;}
.gc-title{font-size:0.68rem;font-weight:600;color:var(--t3) !important;text-transform:uppercase;letter-spacing:1.2px;margin-bottom:1rem;padding-bottom:0.6rem;border-bottom:1px solid var(--br);}
 
/* ── Meta chips ── */
.metas{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:1rem;}
.meta{background:var(--s2);border:1px solid var(--br2);border-radius:8px;padding:8px 14px;flex:1;min-width:110px;}
.meta .mk{font-size:0.62rem;font-weight:600;color:var(--t3) !important;text-transform:uppercase;letter-spacing:0.8px;display:block;margin-bottom:3px;}
.meta .mv{font-size:0.87rem;font-weight:600;color:var(--t) !important;}
 
/* ── Tags ── */
.tag{display:inline-block;padding:4px 12px;border-radius:20px;font-size:0.76rem;font-weight:500;margin:3px;}
.tag.t{background:rgba(37,99,235,0.12);color:var(--b2) !important;border:1px solid rgba(37,99,235,0.25);}
.tag.f{background:rgba(5,150,105,0.12);color:var(--g2) !important;border:1px solid rgba(5,150,105,0.25);}
 
/* ── Portal cards ── */
.portal{background:var(--s2);border:1px solid var(--br2);border-radius:10px;padding:1rem 1.2rem;margin-bottom:8px;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px;}
.portal .pk{font-size:0.62rem;font-weight:600;color:var(--t3) !important;text-transform:uppercase;letter-spacing:0.8px;display:block;margin-bottom:3px;}
.portal .pv{font-size:0.87rem;font-weight:500;color:var(--t) !important;word-break:break-all;}
.pbtn{background:var(--a);color:#FFF !important;padding:7px 16px;border-radius:7px;text-decoration:none !important;font-weight:600;font-size:0.79rem;white-space:nowrap;flex-shrink:0;}
.pbtn.g{background:var(--g);}
 
/* ── Agent steps ── */
.as{display:flex;align-items:center;gap:10px;padding:8px 12px;border-radius:8px;margin:4px 0;font-size:0.82rem;font-weight:500;}
.as.run{background:rgba(232,80,10,0.08);border-left:2px solid var(--a);color:var(--a2) !important;}
.as.done{background:rgba(5,150,105,0.08);border-left:2px solid var(--g2);color:var(--g2) !important;}
.as.wait{background:var(--s2);border-left:2px solid var(--br2);color:var(--t3) !important;}
 
/* ── Info boxes ── */
.ib{border-radius:8px;padding:10px 14px;margin:5px 0;font-size:0.85rem;line-height:1.6;}
.ib.prob{background:rgba(220,38,38,0.08);border:1px solid rgba(220,38,38,0.2);color:#FCA5A5 !important;}
.ib.sol{background:rgba(5,150,105,0.08);border:1px solid rgba(5,150,105,0.2);color:#6EE7B7 !important;}
.ib.warn{background:rgba(217,119,6,0.08);border:1px solid rgba(217,119,6,0.2);color:#FCD34D !important;}
.ib.info{background:rgba(37,99,235,0.08);border:1px solid rgba(37,99,235,0.2);color:#93C5FD !important;}
.ib.scam{background:rgba(220,38,38,0.06);border:1px solid rgba(220,38,38,0.18);color:#FCA5A5 !important;border-left:3px solid var(--r2);}
 
/* ── Scam section wrapper ── */
.scam-section{border:1px solid rgba(220,38,38,0.2);border-radius:12px;padding:1.2rem 1.4rem;background:rgba(220,38,38,0.03);margin:1.5rem 0;}
.scam-header{display:flex;align-items:center;gap:10px;margin-bottom:1rem;padding-bottom:0.8rem;border-bottom:1px solid rgba(220,38,38,0.15);}
.scam-header .sh-title{font-family:'Cormorant Garamond',serif;font-size:1.05rem;font-weight:700;color:var(--t) !important;}
.scam-header .sh-badge{font-size:0.68rem;font-weight:600;padding:3px 10px;border-radius:20px;margin-left:auto;}
 
/* ── Document scanner field cards ── */
.field-card{background:var(--s2);border:1px solid var(--br2);border-radius:8px;padding:10px 14px;margin:4px 0;display:flex;justify-content:space-between;align-items:center;}
.field-card .fk{font-size:0.68rem;font-weight:600;color:var(--t3) !important;text-transform:uppercase;letter-spacing:0.8px;}
.field-card .fv{font-size:0.88rem;font-weight:500;color:var(--t) !important;text-align:right;}
 
/* ── Dependency nodes ── */
.dn{display:inline-block;border-radius:6px;padding:4px 12px;margin:3px;font-size:0.79rem;font-weight:500;border:1px solid;}
.dn.t{background:var(--a);color:#FFF !important;border-color:var(--a);}
.dn.h{background:rgba(5,150,105,0.1);color:var(--g2) !important;border-color:rgba(5,150,105,0.3);}
.dn.n{background:rgba(232,80,10,0.1);color:var(--a2) !important;border-color:rgba(232,80,10,0.3);}
.dn.d{background:rgba(124,58,237,0.1);color:#A78BFA !important;border-color:rgba(124,58,237,0.3);}
 
/* ── Scheme cards ── */
.sc-card{background:var(--s);border:1px solid var(--br2);border-left:3px solid var(--a);border-radius:10px;padding:14px 16px;margin-bottom:8px;}
.sc-cat{font-size:0.62rem;font-weight:600;text-transform:uppercase;letter-spacing:1px;color:var(--a2) !important;margin-bottom:4px;}
.sc-name{font-family:'Cormorant Garamond',serif;font-size:1rem;font-weight:700;color:var(--t) !important;margin-bottom:5px;}
.sc-val{background:rgba(232,80,10,0.1);border-radius:5px;padding:2px 8px;font-size:0.74rem;font-weight:600;color:var(--a2) !important;display:inline-block;}
 
/* ── Chat bubbles ── */
.cb-u{background:var(--a);color:#FFF !important;border-radius:14px 14px 3px 14px;padding:10px 14px;margin:6px 0 6px 20%;font-size:0.86rem;line-height:1.6;}
.cb-b{background:var(--s2);border:1px solid var(--br2);border-radius:14px 14px 14px 3px;padding:10px 14px;margin:6px 20% 6px 0;font-size:0.86rem;line-height:1.6;color:var(--t) !important;}
 
/* ── Floating chat panel ── */
.fc-panel{position:fixed;bottom:80px;right:20px;width:340px;max-height:460px;background:var(--s);border:1px solid var(--br2);border-radius:14px;box-shadow:0 16px 48px rgba(0,0,0,0.5);z-index:999;display:flex;flex-direction:column;overflow:hidden;}
.fc-head{background:var(--s2);border-bottom:1px solid var(--br);padding:12px 16px;display:flex;align-items:center;justify-content:space-between;}
.fc-head .ft{font-family:'Cormorant Garamond',serif;font-size:1rem;font-weight:700;color:var(--t) !important;}
.fc-head .fs{font-size:0.67rem;color:var(--t3) !important;margin-top:1px;}
.fc-msgs{flex:1;overflow-y:auto;padding:10px 12px;background:var(--bg2);max-height:280px;display:flex;flex-direction:column;gap:5px;}
.fc-msgs::-webkit-scrollbar{width:3px;}
.fc-msgs::-webkit-scrollbar-thumb{background:var(--br2);border-radius:2px;}
.fm-u{background:var(--a);color:#FFF !important;border-radius:10px 10px 2px 10px;padding:7px 11px;font-size:0.81rem;line-height:1.5;align-self:flex-end;max-width:88%;}
.fm-b{background:var(--s2);border:1px solid var(--br);color:var(--t) !important;border-radius:10px 10px 10px 2px;padding:7px 11px;font-size:0.81rem;line-height:1.5;align-self:flex-start;max-width:88%;}
.fm-empty{text-align:center;padding:1.5rem 1rem;color:var(--t3) !important;font-size:0.81rem;line-height:1.7;}
 
/* ── History items ── */
.hi{background:var(--s);border:1px solid var(--br);border-radius:8px;padding:8px 10px;margin-bottom:5px;}
.hi .hn{font-size:0.8rem;font-weight:500;color:var(--t2) !important;}
.hi .hd{font-size:0.7rem;color:var(--t3) !important;margin-top:2px;}
 
/* ── Sidebar ── */
section[data-testid="stSidebar"]{background:var(--bg2) !important;border-right:1px solid var(--br) !important;}
section[data-testid="stSidebar"]>div{background:var(--bg2) !important;}
section[data-testid="stSidebar"] *{color:var(--t) !important;}
section[data-testid="stSidebar"] .stButton button{
  background:var(--s) !important;border:1px solid var(--br2) !important;
  color:var(--t2) !important;border-radius:7px !important;
  font-size:0.79rem !important;text-align:left !important;
  font-weight:400 !important;padding:5px 10px !important;
  height:auto !important;line-height:1.4 !important;white-space:normal !important;
}
section[data-testid="stSidebar"] .stButton button:hover{
  background:var(--s2) !important;border-color:var(--a) !important;color:var(--t) !important;
}
</style>
""", unsafe_allow_html=True)
 
# ── Static data ───────────────────────────────────────────────────
ALL_STATES = [
    "Andhra Pradesh","Arunachal Pradesh","Assam","Bihar","Chhattisgarh","Goa",
    "Gujarat","Haryana","Himachal Pradesh","Jharkhand","Karnataka","Kerala",
    "Madhya Pradesh","Maharashtra","Manipur","Meghalaya","Mizoram","Nagaland",
    "Odisha","Punjab","Rajasthan","Sikkim","Tamil Nadu","Telangana","Tripura",
    "Uttar Pradesh","Uttarakhand","West Bengal",
    "Andaman & Nicobar Islands","Chandigarh",
    "Dadra & Nagar Haveli and Daman & Diu","Delhi (NCT)",
    "Jammu & Kashmir","Ladakh","Lakshadweep","Puducherry"
]
ALL_CERTS = [
    "Caste Certificate (SC/ST/OBC)","Income Certificate",
    "Domicile / Residence Certificate","EWS Certificate","Nativity Certificate",
    "Birth Certificate","Death Certificate","Marriage Certificate",
    "Aadhaar Card (Enrolment / Update)","PAN Card","Voter ID Card",
    "Passport (Fresh / Renewal)","Driving Licence","Vehicle Registration",
    "Learner Licence","Pollution Under Control Certificate",
    "Property Mutation / Intkal","Land Records / Jamabandi",
    "Encumbrance Certificate","Land Conversion Certificate",
    "Ration Card","Antyodaya Anna Yojana Card",
    "Disability Certificate (UDID)","Senior Citizen Card",
    "Widow / Surviving Member Certificate","BPL Certificate",
    "GST Registration","MSME / Udyam Registration","Trade Licence",
    "Shop & Establishment Registration","FSSAI Food Licence",
    "Scholarship Applications (NSP)","Employment Certificate",
    "Character Certificate","Migration Certificate",
    "Kisan Credit Card","Soil Health Card","PM Kisan Registration",
    "Ayushman Bharat (PMJAY) Card","Divyang Certificate",
    "No Objection Certificate (NOC)","Solvency Certificate",
    "Caste Validity Certificate"
]
EXAMPLES = [
    "OBC certificate in Ludhiana Punjab",
    "Income certificate Lucknow UP",
    "Driving licence Maharashtra",
    "Passport renewal Tamil Nadu",
    "GST registration new business",
    "Ration card Gujarat",
    "Property mutation Punjab",
    "Disability certificate Karnataka",
    "EWS certificate Rajasthan",
    "Birth certificate Delhi",
]
 
 
# ══════════════════════════════════════════════════════════════════
# HELPER — run full pipeline and display results
# ══════════════════════════════════════════════════════════════════
def run_and_display_pipeline(fq: str, pb, sbox, user, mem_agent):
    STEPS = [
        ("🧠", "Intent Agent",      "Parsing certificate & location"),
        ("🌐", "Web Search + RAG",  "Fetching from government sources"),
        ("🔗", "URL Resolver",      "Identifying official portals"),
        ("✍️", "Guide Generator",  "Writing step-by-step process"),
        ("⚠️", "Friction Agent",   "Finding common obstacles"),
        ("🔴", "Scam Alert Agent",  "Checking fraud & scam patterns"),
    ]
 
    def render_steps(done, msg=""):
        html = ""
        for i, (ic, nm, dc) in enumerate(STEPS):
            if i < done:      cls, sym = "done", "✓"
            elif i == done:   cls, sym = "run",  "◌"
            else:             cls, sym = "wait", "·"
            txt = msg if i == done else dc
            html += (f"<div class='as {cls}'><span>{ic}</span>"
                     f"<span style='flex:1'><b>{nm}</b> — {txt}</span>"
                     f"<span style='opacity:0.55;font-size:0.78rem'>{sym}</span></div>")
        sbox.markdown(html, unsafe_allow_html=True)
 
    # ── Run agents sequentially ───────────────────────────────────
    render_steps(0); pb.progress(5)
    intent = intent_agent(fq)
    pb.progress(18)
 
    render_steps(1); pb.progress(22)
    vs, sources, docs = web_rag_agent(intent)
    render_steps(1, f"{len(docs)} documents indexed")
    pb.progress(40)
 
    render_steps(2)
    urls = url_resolver_agent(intent, sources, docs)
    pb.progress(52)
 
    render_steps(3)
    guide = guide_generator_agent(intent, vs, docs)
    pb.progress(66)
 
    render_steps(4)
    frict = friction_agent(intent, vs, docs)
    pb.progress(78)
 
    render_steps(5)
    scam = scam_alert_agent(intent["certificate"], intent["state"], intent["district"])
    pb.progress(100)
    render_steps(6)   # all done — every step shows green
 
    # ── Persist to session ────────────────────────────────────────
    if mem_agent:
        mem_agent.set_context(intent, guide, urls, frict)
    st.session_state.chat_history = []
    save_search_history(user["email"], {
        "certificate": intent["certificate"],
        "state":       intent["state"],
        "district":    intent["district"],
        "query":       fq,
    })
    st.session_state.last_result = {
        "intent": intent, "urls": urls,
        "guide": guide, "friction": frict,
        "sources": sources, "scam": scam,
    }
 
    # ── Divider ───────────────────────────────────────────────────
    st.markdown("<hr style='border:none;border-top:1px solid var(--br2);margin:1.5rem 0'>",
                unsafe_allow_html=True)
 
    # ── Certificate overview ──────────────────────────────────────
    st.markdown(
        "<div style='font-size:0.62rem;font-weight:600;color:var(--t3);"
        "text-transform:uppercase;letter-spacing:1.2px;margin-bottom:0.6rem'>"
        "Certificate Overview</div>",
        unsafe_allow_html=True)
    st.markdown(f"""
    <div class='gc'>
      <div class='metas'>
        <div class='meta'><span class='mk'>Certificate</span><span class='mv'>{intent['certificate']}</span></div>
        <div class='meta'><span class='mk'>State / UT</span><span class='mv'>{intent['state']}</span></div>
        <div class='meta'><span class='mk'>District</span><span class='mv'>{intent['district']}</span></div>
        <div class='meta'><span class='mk'>Category</span><span class='mv'>{intent['category']}</span></div>
      </div>
      <span class='tag t'>⏱ {urls['timeline']}</span>
      <span class='tag f'>₹ {urls['fee']}</span>
    </div>""", unsafe_allow_html=True)
 
    # ── Official portals ──────────────────────────────────────────
    st.markdown(
        "<div style='font-size:0.62rem;font-weight:600;color:var(--t3);"
        "text-transform:uppercase;letter-spacing:1.2px;margin:1rem 0 0.6rem'>"
        "Official Portals</div>",
        unsafe_allow_html=True)
    st.markdown(f"""
    <div class='portal'>
      <div>
        <span class='pk'>Apply Online — Official Government Portal</span>
        <span class='pv'>{urls['official_url']}</span>
      </div>
      <a href='{urls['official_url']}' target='_blank' class='pbtn'>Open →</a>
    </div>
    <div class='portal'>
      <div>
        <span class='pk'>Seva Kendra / Citizen Help Centre</span>
        <span class='pv'>{urls['seva_kendra_url']}</span>
      </div>
      <a href='{urls['seva_kendra_url']}' target='_blank' class='pbtn g'>Open →</a>
    </div>""", unsafe_allow_html=True)
 
    # ── Step-by-step guide ────────────────────────────────────────
    st.markdown(
        "<div style='font-size:0.62rem;font-weight:600;color:var(--t3);"
        "text-transform:uppercase;letter-spacing:1.2px;margin:1rem 0 0.6rem'>"
        "Step-by-Step Process</div>",
        unsafe_allow_html=True)
    st.markdown(
        f"<div class='gc' style='font-size:0.87rem;line-height:1.9;"
        f"white-space:pre-wrap;color:var(--t2)'>{guide}</div>",
        unsafe_allow_html=True)
 
    # ── Problems & solutions ──────────────────────────────────────
    lines = [l.strip() for l in frict.split("\n") if l.strip()]
    probs = [l for l in lines if l.upper().startswith("PROBLEM")]
    sols  = [l for l in lines if l.upper().startswith("SOLUTION")]
    if probs or sols:
        st.markdown(
            "<div style='font-size:0.62rem;font-weight:600;color:var(--t3);"
            "text-transform:uppercase;letter-spacing:1.2px;margin:1rem 0 0.6rem'>"
            "Common Problems & Solutions</div>",
            unsafe_allow_html=True)
        p_col, s_col = st.columns(2)
        for i in range(max(len(probs), len(sols))):
            if i < len(probs):
                p_col.markdown(
                    f"<div class='ib prob'>❌ <b>Problem {i+1}</b><br>"
                    f"<span style='opacity:0.85'>{probs[i].split(':',1)[-1].strip()}</span></div>",
                    unsafe_allow_html=True)
            if i < len(sols):
                s_col.markdown(
                    f"<div class='ib sol'>✅ <b>Solution {i+1}</b><br>"
                    f"<span style='opacity:0.85'>{sols[i].split(':',1)[-1].strip()}</span></div>",
                    unsafe_allow_html=True)
 
    # ── Scam alert (integrated) ───────────────────────────────────
    risk       = scam["risk_level"].lower()
    risk_emoji = "🟢" if "low" in risk else "🔴" if "high" in risk else "🟡"
    risk_bg    = ("rgba(220,38,38,0.06)"  if "high"   in risk else
                  "rgba(217,119,6,0.06)"  if "medium" in risk else
                  "rgba(5,150,105,0.06)")
    risk_bc    = ("rgba(220,38,38,0.22)"  if "high"   in risk else
                  "rgba(217,119,6,0.22)"  if "medium" in risk else
                  "rgba(5,150,105,0.22)")
    risk_tc    = ("#FCA5A5" if "high"   in risk else
                  "#FCD34D" if "medium" in risk else "#6EE7B7")
    badge_bg   = ("rgba(220,38,38,0.15)" if "high"   in risk else
                  "rgba(217,119,6,0.15)" if "medium" in risk else
                  "rgba(5,150,105,0.15)")
 
    st.markdown(f"""
    <div class='scam-section' style='background:{risk_bg};border-color:{risk_bc}'>
      <div class='scam-header'>
        <span style='font-size:1.1rem'>🔴</span>
        <span class='sh-title'>Scam & Fraud Alert</span>
        <span class='sh-badge' style='background:{badge_bg};color:{risk_tc}'>
          {risk_emoji} {scam['risk_level']} Risk
        </span>
      </div>
      <div style='display:flex;align-items:center;gap:12px;padding-bottom:0.8rem'>
        <span style='font-size:1.6rem'>{risk_emoji}</span>
        <div>
          <div style='font-size:0.62rem;font-weight:600;text-transform:uppercase;
               letter-spacing:1px;color:{risk_tc};margin-bottom:2px'>
            Fraud Risk for {intent['certificate']} in {intent['state']}
          </div>
          <div style='font-family:"Cormorant Garamond",serif;font-size:1rem;
               font-weight:700;color:{risk_tc}'>
            {scam['risk_level']} — Always use official portals only
          </div>
          <div style='font-size:0.77rem;color:{risk_tc};margin-top:2px;opacity:0.75'>
            Never pay anyone upfront. Verify every URL before entering details.
          </div>
        </div>
      </div>
    """, unsafe_allow_html=True)
 
    sa1, sa2 = st.columns(2)
    with sa1:
        if scam.get("fake_websites"):
            st.markdown(
                "<div style='font-size:0.68rem;font-weight:600;color:var(--t3);"
                "text-transform:uppercase;letter-spacing:1px;margin-bottom:6px'>"
                "⚠ Fake Websites</div>",
                unsafe_allow_html=True)
            for w in scam["fake_websites"][:3]:
                parts = w.split("|")
                fake  = parts[0].replace("FAKE:", "").strip()
                real  = parts[1].replace("REAL:", "").strip() if len(parts) > 1 else ""
                st.markdown(
                    f"<div style='background:rgba(220,38,38,0.07);border:1px solid "
                    f"rgba(220,38,38,0.18);border-radius:7px;padding:8px 12px;margin:4px 0;"
                    f"font-size:0.81rem'><span style='color:#FCA5A5'>❌ {fake}</span>"
                    f"{'<br><span style=\"color:var(--g2)\">✅ '+real+'</span>' if real else ''}"
                    f"</div>",
                    unsafe_allow_html=True)
        if scam.get("red_flags"):
            st.markdown(
                "<div style='font-size:0.68rem;font-weight:600;color:var(--t3);"
                "text-transform:uppercase;letter-spacing:1px;margin:0.8rem 0 6px'>"
                "🚩 Red Flags</div>",
                unsafe_allow_html=True)
            for flag in scam["red_flags"][:3]:
                st.markdown(f"<div class='ib prob' style='font-size:0.81rem'>🚩 {flag}</div>",
                            unsafe_allow_html=True)
        if scam.get("fake_comms"):
            st.markdown(
                "<div style='font-size:0.68rem;font-weight:600;color:var(--t3);"
                "text-transform:uppercase;letter-spacing:1px;margin:0.8rem 0 6px'>"
                "📱 Fake Calls & Messages</div>",
                unsafe_allow_html=True)
            for comm in scam["fake_comms"][:2]:
                st.markdown(f"<div class='ib warn' style='font-size:0.81rem'>📱 {comm}</div>",
                            unsafe_allow_html=True)
    with sa2:
        if scam.get("safe_rules"):
            st.markdown(
                "<div style='font-size:0.68rem;font-weight:600;color:var(--t3);"
                "text-transform:uppercase;letter-spacing:1px;margin-bottom:6px'>"
                "🛡 Safety Rules</div>",
                unsafe_allow_html=True)
            for i, rule in enumerate(scam["safe_rules"][:4], 1):
                st.markdown(
                    f"<div style='background:rgba(5,150,105,0.07);border:1px solid "
                    f"rgba(5,150,105,0.18);border-radius:7px;padding:8px 12px;margin:4px 0;"
                    f"font-size:0.81rem;color:var(--g2);display:flex;gap:8px'>"
                    f"<b style='flex-shrink:0'>{i}.</b><span>{rule}</span></div>",
                    unsafe_allow_html=True)
        if scam.get("scams"):
            st.markdown(
                "<div style='font-size:0.68rem;font-weight:600;color:var(--t3);"
                "text-transform:uppercase;letter-spacing:1px;margin:0.8rem 0 6px'>"
                "🚨 Common Scams</div>",
                unsafe_allow_html=True)
            for s in scam["scams"][:2]:
                parts = {p.split(":",1)[0].strip(): p.split(":",1)[1].strip()
                         for p in s.split("|") if ":" in p}
                name  = parts.get("SCAM", s)
                avoid = parts.get("AVOID", "")
                st.markdown(
                    f"<div class='ib scam' style='font-size:0.81rem'>🚨 <b>{name}</b>"
                    f"{'<br><span style=\"color:var(--g2);font-size:0.78rem\">✅ '+avoid+'</span>' if avoid else ''}"
                    f"</div>",
                    unsafe_allow_html=True)
        if scam.get("helplines"):
            st.markdown(
                "<div style='font-size:0.68rem;font-weight:600;color:var(--t3);"
                "text-transform:uppercase;letter-spacing:1px;margin:0.8rem 0 6px'>"
                "📞 Helplines</div>",
                unsafe_allow_html=True)
            for h in scam["helplines"][:2]:
                st.markdown(f"<div class='ib info' style='font-size:0.81rem'>📞 {h}</div>",
                            unsafe_allow_html=True)
 
    st.markdown("</div>", unsafe_allow_html=True)  # close scam-section
 
    if sources:
        with st.expander(f"View {len(sources)} government sources used"):
            for s in sources[:8]:
                st.markdown(
                    f"<a href='{s}' target='_blank' style='color:var(--b2);"
                    f"font-size:0.81rem;display:block;margin:2px 0'>{s}</a>",
                    unsafe_allow_html=True)
 
    st.markdown(
        "<div class='ib info' style='margin-top:1rem;font-size:0.82rem'>"
        "💬 Open the chat (sidebar or 💬 button) to ask follow-up questions with full memory."
        "</div>",
        unsafe_allow_html=True)
 
 
# ══════════════════════════════════════════════════════════════════
# FLOATING CHAT
# ══════════════════════════════════════════════════════════════════
def render_floating_chat():
    mem_agent    = st.session_state.get("mem_agent")
    last         = st.session_state.get("last_result")
    is_open      = st.session_state.get("chat_open", False)
    ctx_cert     = last["intent"]["certificate"] if last else None
    ctx_state    = last["intent"]["state"]       if last else None
    ctx_label    = f"{ctx_cert} · {ctx_state}"   if ctx_cert else "Search a certificate first"
    chat_history = st.session_state.get("chat_history", [])
 
    msgs_html = "".join([
        f"<div class='fm-u'>{m['content']}</div>" if m["role"] == "user"
        else f"<div class='fm-b'>{m['content']}</div>"
        for m in chat_history[-12:]
    ])
    if not msgs_html:
        msgs_html = (
            f"<div class='fm-empty'>🧠 <b>{ctx_cert}</b> in <b>{ctx_state}</b>"
            f"<br>Ask anything about the result.</div>"
            if ctx_cert else
            "<div class='fm-empty'>Search for a certificate first,<br>"
            "then ask follow-up questions here.</div>"
        )
 
    if is_open:
        st.markdown(f"""
        <div class='fc-panel'>
          <div class='fc-head'>
            <div>
              <div class='ft'>Sarkar Saathi</div>
              <div class='fs'>📋 {ctx_label}</div>
            </div>
          </div>
          <div class='fc-msgs' id='fcm'>{msgs_html}</div>
        </div>
        <script>
          setTimeout(()=>{{
            var e=document.getElementById('fcm');
            if(e) e.scrollTop=e.scrollHeight;
          }},80);
        </script>
        """, unsafe_allow_html=True)
 
    _, cb = st.columns([22, 1])
    with cb:
        if st.button("✕" if is_open else "💬", key="ft", help="Toggle chat"):
            st.session_state.chat_open = not is_open
            st.rerun()
 
    if is_open:
        fi1, fi2 = st.columns([5, 1])
        with fi1:
            fi = st.text_input("fc", placeholder="Ask anything...",
                               label_visibility="collapsed", key="fmsg")
        with fi2:
            fs = st.button("↑", type="primary", use_container_width=True, key="fsend")
 
        qc = st.columns(4)
        quick_qs = ["Missing doc?", "Track status?", "Legal rights?", "Rejected?"]
        for qi, qt in enumerate(quick_qs):
            if qc[qi].button(qt, key=f"fq{qi}", use_container_width=True):
                if mem_agent and last:
                    with st.spinner(""):
                        resp = mem_agent.chat(qt)
                    st.session_state.chat_history += [
                        {"role": "user",      "content": qt},
                        {"role": "assistant", "content": resp},
                    ]
                    save_chat_history(st.session_state.user["email"],
                                      mem_agent.get_session_key(),
                                      st.session_state.chat_history)
                    st.rerun()
 
        if fs and fi.strip():
            if mem_agent and last:
                with st.spinner(""):
                    resp = mem_agent.chat(fi)
                st.session_state.chat_history += [
                    {"role": "user",      "content": fi},
                    {"role": "assistant", "content": resp},
                ]
                save_chat_history(st.session_state.user["email"],
                                  mem_agent.get_session_key(),
                                  st.session_state.chat_history)
                st.rerun()
            else:
                st.warning("Search for a certificate first.")
 
 
# ══════════════════════════════════════════════════════════════════
# AUTH PAGE
# ══════════════════════════════════════════════════════════════════
def show_auth():
    st.markdown("""
    <div class='auth-hero'>
      <div class='tricolor' style='width:36px;margin:0 auto 14px'></div>
      <div class='big-title'>Sarkar <span>Saathi</span></div>
      <div class='tagline'>India's AI-Powered Government Services Navigator · All 36 States &amp; UTs</div>
    </div>
    """, unsafe_allow_html=True)
 
    st.markdown("""
    <div class='feat-grid'>
      <div class='feat-pill'><div class='fi'>🤖</div><div class='fn'>12 AI Agents</div><div class='fd'>Run in parallel</div></div>
      <div class='feat-pill'><div class='fi'>📚</div><div class='fn'>Live RAG</div><div class='fd'>Real govt sources</div></div>
      <div class='feat-pill'><div class='fi'>🔴</div><div class='fn'>Scam Alert</div><div class='fd'>Auto every search</div></div>
      <div class='feat-pill'><div class='fi'>📸</div><div class='fn'>CV Scanner</div><div class='fd'>Read your documents</div></div>
      <div class='feat-pill'><div class='fi'>⚖️</div><div class='fn'>RTI Drafter</div><div class='fd'>Legal documents</div></div>
      <div class='feat-pill'><div class='fi'>📊</div><div class='fn'>Rejection AI</div><div class='fd'>Risk prediction</div></div>
      <div class='feat-pill'><div class='fi'>🧩</div><div class='fn'>Dependency Map</div><div class='fd'>What to get first</div></div>
      <div class='feat-pill'><div class='fi'>🎯</div><div class='fn'>Scheme Finder</div><div class='fd'>All you qualify for</div></div>
    </div>
    """, unsafe_allow_html=True)
 
    _, col, _ = st.columns([1, 1.2, 1])
    with col:
        lt, su = st.tabs(["Sign In", "Create Account"])
 
        with lt:
            st.markdown("<div class='auth-card-title'>Welcome back</div>", unsafe_allow_html=True)
            st.markdown("<div class='auth-card-sub'>Access your history and saved results</div>",
                        unsafe_allow_html=True)
            em = st.text_input("Email address", placeholder="you@example.com", key="lem")
            pw = st.text_input("Password", type="password", placeholder="Enter password", key="lpw")
            if st.button("Sign In →", type="primary", use_container_width=True, key="lbtn"):
                if em and pw:
                    r = login(em, pw)
                    if r["success"]:
                        st.session_state.logged_in    = True
                        st.session_state.user         = r["user"]
                        st.session_state.mem_agent    = ConversationalAgent(
                            r["user"]["name"], r["user"]["state"])
                        st.session_state.chat_history = []
                        st.rerun()
                    else:
                        st.error(r["message"])
                else:
                    st.warning("Please fill in all fields.")
 
        with su:
            st.markdown("<div class='auth-card-title'>Create account</div>", unsafe_allow_html=True)
            st.markdown("<div class='auth-card-sub'>Free · No credit card needed</div>",
                        unsafe_allow_html=True)
            nm  = st.text_input("Full name",     placeholder="Rajesh Kumar",    key="snm")
            sem = st.text_input("Email address", placeholder="you@example.com", key="sem")
            sst = st.selectbox("Your state / UT", ALL_STATES, key="sst")
            sp1 = st.text_input("Password",         type="password",
                                placeholder="Min 6 characters", key="sp1")
            sp2 = st.text_input("Confirm password", type="password",
                                placeholder="Repeat password",  key="sp2")
            if st.button("Create Account →", type="primary", use_container_width=True, key="sbtn"):
                if all([nm, sem, sp1, sp2]):
                    if sp1 != sp2:
                        st.error("Passwords do not match.")
                    else:
                        r = signup(nm, sem, sp1, sst)
                        if r["success"]:
                            st.session_state.logged_in    = True
                            st.session_state.user         = r["user"]
                            st.session_state.mem_agent    = ConversationalAgent(nm, sst)
                            st.session_state.chat_history = []
                            st.rerun()
                        else:
                            st.error(r["message"])
                else:
                    st.warning("Please fill in all fields.")
 
 
# ══════════════════════════════════════════════════════════════════
# MAIN APP
# ══════════════════════════════════════════════════════════════════
def show_app():
    user      = st.session_state.user
    mem_agent = st.session_state.mem_agent
    if mem_agent and st.session_state.chat_history:
        mem_agent.set_history(st.session_state.chat_history)
 
    # ── Top bar ───────────────────────────────────────────────────
    st.markdown(f"""
    <div class='topbar'>
      <div>
        <div class='tricolor'></div>
        <div class='brand'>Sarkar <span>Saathi</span></div>
        <div class='brand-sub'>Government Services Navigator</div>
      </div>
      <div style='font-size:0.8rem;color:var(--t3)'>{user['name']} &nbsp;·&nbsp; {user['state']}</div>
    </div>
    """, unsafe_allow_html=True)
 
    # ── Sidebar ───────────────────────────────────────────────────
    with st.sidebar:
        st.markdown(f"""
        <div style='padding:1rem 0 0.8rem;border-bottom:1px solid var(--br);margin-bottom:1rem'>
          <div style='font-size:0.62rem;font-weight:600;color:var(--t3);
               text-transform:uppercase;letter-spacing:1.2px;margin-bottom:6px'>Account</div>
          <div style='font-size:0.92rem;font-weight:600;color:var(--t)'>{user['name']}</div>
          <div style='font-size:0.74rem;color:var(--t3)'>{user['email']}</div>
          <div style='font-size:0.74rem;color:var(--t3);margin-top:2px'>📍 {user['state']}</div>
        </div>
        """, unsafe_allow_html=True)
 
        st.markdown(
            "<div style='font-size:0.62rem;font-weight:600;color:var(--t3);"
            "text-transform:uppercase;letter-spacing:1.2px;margin-bottom:8px'>"
            "Quick Search</div>",
            unsafe_allow_html=True)
        for ex in EXAMPLES:
            if st.button(ex, use_container_width=True, key=f"ex_{ex}"):
                st.session_state.query_val = ex
                st.rerun()
 
        hist = get_search_history(user["email"])
        if hist:
            st.markdown(
                "<div style='font-size:0.62rem;font-weight:600;color:var(--t3);"
                "text-transform:uppercase;letter-spacing:1.2px;margin:1rem 0 8px'>"
                "Recent</div>",
                unsafe_allow_html=True)
            for h in reversed(hist[-4:]):
                st.markdown(
                    f"<div class='hi'>"
                    f"<div class='hn'>{h.get('certificate','')}</div>"
                    f"<div class='hd'>{h.get('state','')} · {h.get('timestamp','')}</div>"
                    f"</div>",
                    unsafe_allow_html=True)
 
        st.markdown(
            "<div style='margin-top:1rem;border-top:1px solid var(--br);padding-top:1rem'></div>",
            unsafe_allow_html=True)
 
        chat_label = "Close Chat" if st.session_state.chat_open else "💬 Open Chat"
        if st.button(chat_label, use_container_width=True, key="sct"):
            st.session_state.chat_open = not st.session_state.chat_open
            st.rerun()
        if st.session_state.chat_history:
            if st.button("Clear Chat", use_container_width=True, key="sclr"):
                st.session_state.chat_history = []
                if mem_agent:
                    mem_agent.clear()
                st.rerun()
        if st.button("Sign Out", use_container_width=True, key="logout"):
            for k in ["logged_in","user","mem_agent","last_result",
                      "query_val","chat_history","chat_open","cv_result"]:
                st.session_state[k] = (False if k == "logged_in"
                                       else [] if k == "chat_history"
                                       else None)
            st.rerun()
 
    # ── Tabs — exactly 6 items → indices 0..5 ────────────────────
    tabs = st.tabs([
        "🔍 Search",
        "📸 Document Scanner",
        "⚖️ RTI Drafter",
        "📊 Rejection Predictor",
        "🧩 Dependency Map",
        "🎯 Scheme Finder",
    ])
 
    # ══════════════════════════════════════════════════════════════
    # TAB 0 — SEARCH (Navigator + integrated Scam Alert)
    # ══════════════════════════════════════════════════════════════
    with tabs[0]:
        c1, c2 = st.columns([5, 1])
        with c1:
            q = st.text_input(
                "q",
                value=st.session_state.get("query_val", ""),
                placeholder="e.g.  OBC certificate in Ludhiana, Punjab",
                label_visibility="collapsed",
                key="mq")
        with c2:
            go = st.button("Search →", type="primary",
                           use_container_width=True, key="sb1")
 
        with st.expander("Browse by certificate & state"):
            bc1, bc2, bc3 = st.columns(3)
            with bc1: sc = st.selectbox("Certificate", ALL_CERTS, key="sc")
            with bc2: ss = st.selectbox("State / UT",  ALL_STATES, key="ss")
            with bc3: sd = st.text_input("District (optional)",
                                          placeholder="e.g. Ludhiana", key="sd")
            s2 = st.button("Search →", type="primary", key="sb2")
            if s2:
                q  = f"{sc} in {sd + ',' if sd.strip() else ''} {ss}"
                go = True
 
        if go and q.strip():
            st.markdown(
                f"<div style='font-size:0.78rem;color:var(--t3);margin:0.5rem 0 1rem;"
                f"padding:8px 12px;background:var(--s);border:1px solid var(--br2);"
                f"border-radius:7px'>Searching: "
                f"<span style='color:var(--t);font-weight:500'>{q}</span></div>",
                unsafe_allow_html=True)
            pb   = st.progress(0)
            sbox = st.empty()
            try:
                run_and_display_pipeline(q, pb, sbox, user, mem_agent)
            except Exception as e:
                st.error(f"Something went wrong: {e}")
                st.info("Check your API keys in the .env file.")
 
    # ══════════════════════════════════════════════════════════════
    # TAB 1 — DOCUMENT SCANNER (Computer Vision)
    # ══════════════════════════════════════════════════════════════
    with tabs[1]:
        st.markdown("<div class='sh'>📸 Document Scanner</div>", unsafe_allow_html=True)
        st.markdown("""
        <div class='gc'>
          <div class='gc-title'>How it works</div>
          Upload a photo or PDF of any Indian government document — Aadhaar, PAN, Voter ID,
          Driving Licence, Ration Card, Birth Certificate, Caste Certificate, or Passport.
          The AI reads it using <b>Computer Vision</b> and extracts all details automatically.
          Then search for any certificate using your detected state and district.
        </div>""", unsafe_allow_html=True)
 
        uploaded = st.file_uploader(
            "Upload document photo or PDF",
            type=["jpg", "jpeg", "png", "webp", "pdf"],
            help="Supported: JPG, PNG, WEBP, PDF. Max 10 MB.",
            key="doc_upload")
 
        if uploaded:
            c1, c2 = st.columns([1, 2])
            with c1:
                if uploaded.type == "application/pdf":
                    st.markdown(
                        f"<div class='ib info'>📄 PDF: <b>{uploaded.name}</b> "
                        f"({uploaded.size // 1024} KB)</div>",
                        unsafe_allow_html=True)
                else:
                    st.image(uploaded, caption="Uploaded Document",
                             use_container_width=True)
            with c2:
                st.markdown(f"""
                <div class='gc'>
                  <div class='gc-title'>File Details</div>
                  <div class='field-card'>
                    <span class='fk'>File Name</span>
                    <span class='fv'>{uploaded.name}</span>
                  </div>
                  <div class='field-card'>
                    <span class='fk'>File Size</span>
                    <span class='fv'>{uploaded.size // 1024} KB</span>
                  </div>
                  <div class='field-card'>
                    <span class='fk'>File Type</span>
                    <span class='fv'>{uploaded.type}</span>
                  </div>
                </div>""", unsafe_allow_html=True)
                scan_btn = st.button("📸 Scan Document →", type="primary",
                                     use_container_width=True, key="scan_btn")
 
            if scan_btn:
                with st.spinner("🔍 Reading document with Computer Vision..."):
                    if uploaded.type == "application/pdf":
                        try:
                            import fitz  # PyMuPDF
                            uploaded.seek(0)
                            pdf_data  = uploaded.read()
                            pdf_doc   = fitz.open(stream=pdf_data, filetype="pdf")
                            page      = pdf_doc[0]
                            pix       = page.get_pixmap(dpi=150)
                            img_bytes = pix.tobytes("jpeg")
                            img_type  = "image/jpeg"
                        except Exception as pdf_err:
                            st.error(f"PDF read error: {pdf_err}  →  run: pip install pymupdf")
                            st.stop()
                    else:
                        uploaded.seek(0)
                        img_bytes = uploaded.read()
                        img_type  = (uploaded.type
                                     if uploaded.type.startswith("image/")
                                     else "image/jpeg")
 
                    result = document_scanner_agent(img_bytes, img_type)
                st.session_state["cv_result"] = result
 
        # ── Show scan results ─────────────────────────────────────
        cv = st.session_state.get("cv_result")
        if cv:
            st.markdown(
                "<hr style='border:none;border-top:1px solid var(--br2);margin:1.5rem 0'>",
                unsafe_allow_html=True)
 
            conf_color = {"High": "var(--g2)", "Medium": "var(--gold)",
                          "Low": "#FCA5A5"}.get(cv["confidence"], "var(--t3)")
            st.markdown(f"""
            <div class='gc'>
              <div class='metas'>
                <div class='meta'>
                  <span class='mk'>Document Type</span>
                  <span class='mv'>{cv['doc_type']}</span>
                </div>
                <div class='meta'>
                  <span class='mk'>Confidence</span>
                  <span class='mv' style='color:{conf_color}'>{cv['confidence']}</span>
                </div>
                <div class='meta'>
                  <span class='mk'>Clarity</span>
                  <span class='mv'>{cv['quality'].get('CLARITY', '—')}</span>
                </div>
                <div class='meta'>
                  <span class='mk'>Complete</span>
                  <span class='mv'>{cv['quality'].get('COMPLETE', '—')}</span>
                </div>
              </div>
            </div>""", unsafe_allow_html=True)
 
            if cv["fields"]:
                identity_fields = ["NAME","FATHER_NAME","DATE_OF_BIRTH","GENDER","ID_NUMBER"]
                address_fields  = ["ADDRESS","STATE","DISTRICT","PIN_CODE"]
                doc_fields      = ["ISSUE_DATE","EXPIRY_DATE","ISSUING_AUTHORITY"]
 
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown(
                        "<div style='font-size:0.68rem;font-weight:600;color:var(--t3);"
                        "text-transform:uppercase;letter-spacing:1px;margin-bottom:6px'>"
                        "Personal Details</div>",
                        unsafe_allow_html=True)
                    for fk in identity_fields:
                        val = cv["fields"].get(fk, "")
                        if val and val != "N/A":
                            label = fk.replace("_", " ").title()
                            disp  = ("•" * (len(val)-4) + val[-4:]
                                     if fk == "ID_NUMBER" and len(val) > 4 else val)
                            st.markdown(
                                f"<div class='field-card'>"
                                f"<span class='fk'>{label}</span>"
                                f"<span class='fv'>{disp}</span></div>",
                                unsafe_allow_html=True)
                with col2:
                    st.markdown(
                        "<div style='font-size:0.68rem;font-weight:600;color:var(--t3);"
                        "text-transform:uppercase;letter-spacing:1px;margin-bottom:6px'>"
                        "Address & Document Details</div>",
                        unsafe_allow_html=True)
                    for fk in address_fields + doc_fields:
                        val = cv["fields"].get(fk, "")
                        if val and val != "N/A":
                            label = fk.replace("_", " ").title()
                            st.markdown(
                                f"<div class='field-card'>"
                                f"<span class='fk'>{label}</span>"
                                f"<span class='fv'>{val}</span></div>",
                                unsafe_allow_html=True)
 
            # ── Auto-search section ───────────────────────────────
            ext_state    = cv["fields"].get("STATE", "")
            ext_district = cv["fields"].get("DISTRICT", "")
            ext_name     = cv["fields"].get("NAME", "")
 
            if ext_state and ext_state != "N/A":
                st.markdown(
                    "<hr style='border:none;border-top:1px solid var(--br2);margin:1.5rem 0'>",
                    unsafe_allow_html=True)
                st.markdown(f"""
                <div style='background:rgba(232,80,10,0.08);border:1px solid rgba(232,80,10,0.25);
                     border-radius:12px;padding:1.2rem 1.4rem;margin-bottom:1rem'>
                  <div style='font-size:0.68rem;font-weight:600;text-transform:uppercase;
                       letter-spacing:1.2px;color:var(--a2);margin-bottom:6px'>
                    ✅ Document Read Successfully
                  </div>
                  <div style='font-family:"Cormorant Garamond",serif;font-size:1.2rem;
                       font-weight:700;color:var(--t);margin-bottom:4px'>
                    {ext_name + ' · ' if ext_name and ext_name != 'N/A' else ''}{ext_state}{' · ' + ext_district if ext_district and ext_district != 'N/A' else ''}
                  </div>
                  <div style='font-size:0.82rem;color:var(--t3)'>
                    Select the certificate you need — guide, official portal and
                    scam alerts will be generated automatically for your location.
                  </div>
                </div>""", unsafe_allow_html=True)
 
                qs1, qs2 = st.columns([4, 1])
                with qs1:
                    qs_cert = st.selectbox("Which certificate do you need?",
                                           ALL_CERTS, key="qs_cert")
                with qs2:
                    st.markdown("<br>", unsafe_allow_html=True)
                    qs_go = st.button("Get Guide →", type="primary",
                                      use_container_width=True, key="qs_go")
 
                if qs_go:
                    dist = (ext_district
                            if ext_district and ext_district != "N/A" else "")
                    fq   = f"{qs_cert} in {dist + ', ' if dist else ''}{ext_state}"
                    st.markdown(
                        f"<div style='font-size:0.78rem;color:var(--t3);margin:0.5rem 0 1rem;"
                        f"padding:8px 12px;background:var(--s);border:1px solid var(--br2);"
                        f"border-radius:7px'>Generating guide for: "
                        f"<span style='color:var(--t);font-weight:500'>{fq}</span></div>",
                        unsafe_allow_html=True)
                    pb2   = st.progress(0)
                    sbox2 = st.empty()
                    try:
                        run_and_display_pipeline(fq, pb2, sbox2, user, mem_agent)
                        st.session_state["cv_result"] = None
                    except Exception as e:
                        st.error(f"Error: {e}")
 
            # ── Issues & suggestions ──────────────────────────────
            valid_issues = [i for i in cv.get("issues", [])
                            if i and i != "None" and len(i) > 3]
            if valid_issues:
                st.markdown(
                    "<div style='font-size:0.62rem;font-weight:600;color:var(--t3);"
                    "text-transform:uppercase;letter-spacing:1.2px;margin:1rem 0 0.6rem'>"
                    "Issues Found</div>",
                    unsafe_allow_html=True)
                for issue in valid_issues:
                    st.markdown(f"<div class='ib warn'>⚠ {issue}</div>",
                                unsafe_allow_html=True)
 
            valid_sugg = [s for s in cv.get("suggestions", [])
                          if s and len(s) > 3]
            if valid_sugg:
                st.markdown(
                    "<div style='font-size:0.62rem;font-weight:600;color:var(--t3);"
                    "text-transform:uppercase;letter-spacing:1.2px;margin:1rem 0 0.6rem'>"
                    "Suggestions</div>",
                    unsafe_allow_html=True)
                for sugg in valid_sugg:
                    st.markdown(f"<div class='ib info'>💡 {sugg}</div>",
                                unsafe_allow_html=True)
 
            if st.button("🔄 Scan Another Document", key="reset_cv"):
                st.session_state["cv_result"] = None
                st.rerun()
 
    # ══════════════════════════════════════════════════════════════
    # TAB 2 — RTI DRAFTER
    # ══════════════════════════════════════════════════════════════
    with tabs[2]:
        st.markdown("<div class='sh'>⚖️ RTI Application Drafter</div>",
                    unsafe_allow_html=True)
        st.markdown(
            "<div class='gc'><div class='gc-title'>About</div>"
            "If your certificate is delayed or rejected without reason, you have a legal right "
            "to file an RTI. This agent drafts a <b>legally formatted application</b> ready to "
            "print and post.</div>",
            unsafe_allow_html=True)
 
        c1, c2 = st.columns(2)
        with c1:
            rc  = st.selectbox("Certificate applied for", ALL_CERTS, key="rc")
            rs  = st.selectbox("State", ALL_STATES, key="rs")
            rn  = st.text_input("Your full name", value=user["name"], key="rn")
        with c2:
            rd  = st.text_input("Application date", placeholder="15 January 2025", key="rd")
            ran = st.text_input("Reference / application number",
                                placeholder="PB/2025/12345", key="ran")
            ri  = st.selectbox("Issue type", [
                "Application delayed beyond legal timeline",
                "Application rejected without proper reason",
                "No acknowledgement received",
                "Officer not responding",
                "Bribe demanded by official",
                "Application lost by department",
            ], key="ri")
        rx = st.text_area("Additional details (optional)", height=80, key="rx")
 
        if st.button("Draft RTI Application →", type="primary", key="rti_go"):
            if rn.strip() and rd.strip():
                with st.spinner("Drafting your RTI application..."):
                    res = rti_drafter_agent(
                        rc, rs, rd, rn,
                        ran or "Not Available",
                        f"{ri}. {rx}" if rx else ri)
                st.success("RTI application drafted successfully.")
                pio = res["pio_info"]
                st.markdown(
                    f"<div class='gc'><div class='gc-title'>PIO Details</div>"
                    f"<div class='metas'>"
                    f"<div class='meta'><span class='mk'>Office</span><span class='mv'>{pio['office']}</span></div>"
                    f"<div class='meta'><span class='mk'>Department</span><span class='mv'>{pio['department']}</span></div>"
                    f"<div class='meta'><span class='mk'>Fee</span><span class='mv'>{pio['fee']}</span></div>"
                    f"<div class='meta'><span class='mk'>Legal SLA</span><span class='mv'>{pio['sla']}</span></div>"
                    f"</div></div>",
                    unsafe_allow_html=True)
                st.markdown(
                    f"<div class='gc'><pre style='white-space:pre-wrap;"
                    f"font-family:\"Inter\",sans-serif;font-size:0.84rem;"
                    f"color:var(--t2);line-height:1.8'>{res['rti_application']}</pre></div>",
                    unsafe_allow_html=True)
                st.download_button(
                    "⬇ Download RTI Application (.txt)",
                    data=res["rti_application"],
                    file_name="RTI_Application.txt",
                    mime="text/plain")
                st.markdown(
                    f"<div class='ib sol'><b>How to Submit</b>"
                    f"<pre style='white-space:pre-wrap;font-size:0.81rem;"
                    f"margin-top:6px;color:inherit'>{res['submission_note']}</pre></div>",
                    unsafe_allow_html=True)
            else:
                st.warning("Please enter your name and application date.")
 
    # ══════════════════════════════════════════════════════════════
    # TAB 3 — REJECTION PREDICTOR
    # ══════════════════════════════════════════════════════════════
    with tabs[3]:
        st.markdown("<div class='sh'>📊 Rejection Risk Predictor</div>",
                    unsafe_allow_html=True)
        st.markdown(
            "<div class='gc'><div class='gc-title'>About</div>"
            "Before submitting, this agent analyses your documents and profile to "
            "<b>predict rejection probability</b> and tells you exactly what to fix first.</div>",
            unsafe_allow_html=True)
 
        c1, c2 = st.columns(2)
        with c1:
            rpc   = st.selectbox("Certificate", ALL_CERTS, key="rpc")
            rps   = st.selectbox("State", ALL_STATES, key="rps")
            rpage = st.number_input("Age", 18, 100, 25, key="rpage")
            rpcat = st.selectbox("Category",
                                 ["General","OBC","SC","ST","EWS"], key="rpcat")
            rpinc = st.text_input("Annual family income",
                                  placeholder="e.g. Rs 3,50,000", key="rpinc")
        with c2:
            st.markdown(
                "<div style='font-size:0.83rem;font-weight:500;color:var(--t2);"
                "margin-bottom:8px'>Documents you currently have</div>",
                unsafe_allow_html=True)
            DOC_OPTS = [
                "Aadhaar Card","PAN Card","Voter ID","Ration Card","Passport",
                "Birth Certificate","10th Marksheet","Father's Caste Certificate",
                "Income Certificate","Bank Passbook","Utility Bills",
                "Passport Photos","Affidavit","School Leaving Certificate",
            ]
            sel_docs = []
            dc1, dc2 = st.columns(2)
            for i, d in enumerate(DOC_OPTS):
                if (dc1 if i % 2 == 0 else dc2).checkbox(d, key=f"d{i}"):
                    sel_docs.append(d)
 
        if st.button("Analyse Rejection Risk →", type="primary", key="rp_go"):
            with st.spinner("Analysing your application risk..."):
                res = rejection_predictor_agent(
                    rpc, rps, sel_docs,
                    {"age": rpage, "category": rpcat,
                     "annual_income": rpinc, "state": rps})
            risk  = res["risk_level"].lower()
            emoji = "🟢" if "low" in risk else "🔴" if "high" in risk else "🟡"
            bg    = ("rgba(5,150,105,0.07)"  if "low"  in risk else
                     "rgba(220,38,38,0.07)"  if "high" in risk else
                     "rgba(217,119,6,0.07)")
            bc    = ("rgba(5,150,105,0.2)"   if "low"  in risk else
                     "rgba(220,38,38,0.2)"   if "high" in risk else
                     "rgba(217,119,6,0.2)")
            tc    = ("var(--g2)"              if "low"  in risk else
                     "#FCA5A5"               if "high" in risk else "#FCD34D")
            st.markdown(
                f"<div style='background:{bg};border:1px solid {bc};border-radius:12px;"
                f"padding:20px;text-align:center;margin:1rem 0'>"
                f"<div style='font-size:2.5rem'>{emoji}</div>"
                f"<div style='font-family:\"Cormorant Garamond\",serif;font-size:1.5rem;"
                f"font-weight:700;color:{tc};margin-top:4px'>{res['probability']} Rejection Risk</div>"
                f"<div style='font-size:0.83rem;color:{tc};margin-top:4px;opacity:0.8'>"
                f"Level: {res['risk_level']} &nbsp;·&nbsp; Best time: {res['best_time']}</div>"
                f"</div>",
                unsafe_allow_html=True)
 
            c1, c2 = st.columns(2)
            with c1:
                if res["missing_docs"]:
                    st.markdown(
                        "<div class='sh' style='font-size:1rem;margin-top:1rem'>"
                        "Missing Documents</div>",
                        unsafe_allow_html=True)
                    for d in res["missing_docs"]:
                        st.markdown(f"<div class='ib prob'>❌ {d}</div>",
                                    unsafe_allow_html=True)
            with c2:
                if res["tips"]:
                    st.markdown(
                        "<div class='sh' style='font-size:1rem;margin-top:1rem'>"
                        "How to Strengthen</div>",
                        unsafe_allow_html=True)
                    for t in res["tips"]:
                        st.markdown(f"<div class='ib sol'>✅ {t}</div>",
                                    unsafe_allow_html=True)
            if res["risks"]:
                st.markdown(
                    "<div class='sh' style='font-size:1rem;margin-top:1rem'>"
                    "Risk Factors</div>",
                    unsafe_allow_html=True)
                for rv in res["risks"]:
                    st.markdown(f"<div class='ib warn'>⚠ {rv}</div>",
                                unsafe_allow_html=True)
 
    # ══════════════════════════════════════════════════════════════
    # TAB 4 — DEPENDENCY MAPPER
    # ══════════════════════════════════════════════════════════════
    with tabs[4]:
        st.markdown("<div class='sh'>🧩 Dependency Chain Mapper</div>",
                    unsafe_allow_html=True)
        st.markdown(
            "<div class='gc'><div class='gc-title'>About</div>"
            "Shows all certificates you need <b>before applying</b> for your target — "
            "in the optimal order. Prevents rejected applications and wasted trips.</div>",
            unsafe_allow_html=True)
 
        c1, c2, c3 = st.columns([2, 2, 1])
        with c1: dc = st.selectbox("Target certificate", ALL_CERTS, key="dc")
        with c2: ds = st.selectbox("State", ALL_STATES, key="ds")
        with c3:
            st.markdown("<br>", unsafe_allow_html=True)
            dgo = st.button("Map →", type="primary",
                            use_container_width=True, key="dgo")
 
        if dgo:
            with st.spinner("Mapping dependency chain..."):
                res = dependency_mapper_agent(dc, ds)
 
            st.markdown(
                f"<div style='text-align:center;margin:1.5rem 0'>"
                f"<span class='dn t' style='font-size:0.92rem;padding:8px 20px'>"
                f"🎯 {res['target']}</span></div>",
                unsafe_allow_html=True)
 
            c1, c2 = st.columns(2)
            with c1:
                if res["direct_deps"]:
                    st.markdown(
                        "<div style='font-size:0.68rem;font-weight:600;color:var(--t3);"
                        "text-transform:uppercase;letter-spacing:1px;margin-bottom:6px'>"
                        "Direct Dependencies</div>",
                        unsafe_allow_html=True)
                    for d in res["direct_deps"]:
                        st.markdown(f"<span class='dn n'>⬆ {d}</span>",
                                    unsafe_allow_html=True)
                if res["level2_deps"]:
                    st.markdown(
                        "<div style='font-size:0.68rem;font-weight:600;color:var(--t3);"
                        "text-transform:uppercase;letter-spacing:1px;margin:10px 0 6px'>"
                        "Level 2 Dependencies</div>",
                        unsafe_allow_html=True)
                    for d in res["level2_deps"]:
                        st.markdown(f"<span class='dn d'>📋 {d}</span>",
                                    unsafe_allow_html=True)
            with c2:
                if res["already_have"]:
                    st.markdown(
                        "<div style='font-size:0.68rem;font-weight:600;color:var(--t3);"
                        "text-transform:uppercase;letter-spacing:1px;margin-bottom:6px'>"
                        "You Likely Already Have</div>",
                        unsafe_allow_html=True)
                    for d in res["already_have"]:
                        st.markdown(f"<span class='dn h'>✓ {d}</span>",
                                    unsafe_allow_html=True)
                if res["need_to_get"]:
                    st.markdown(
                        "<div style='font-size:0.68rem;font-weight:600;color:var(--t3);"
                        "text-transform:uppercase;letter-spacing:1px;margin:10px 0 6px'>"
                        "Need to Get First</div>",
                        unsafe_allow_html=True)
                    for d in res["need_to_get"]:
                        st.markdown(f"<span class='dn n'>→ {d}</span>",
                                    unsafe_allow_html=True)
 
            if res["optimal_order"]:
                st.markdown(
                    "<div class='sh' style='font-size:1rem;margin-top:1.5rem'>"
                    "Optimal Application Order</div>",
                    unsafe_allow_html=True)
                for i, step in enumerate(res["optimal_order"]):
                    is_last = i == len(res["optimal_order"]) - 1
                    st.markdown(
                        f"<div style='background:{'rgba(232,80,10,0.08)' if is_last else 'var(--s)'};"
                        f"border:1px solid {'rgba(232,80,10,0.25)' if is_last else 'var(--br2)'};"
                        f"border-radius:8px;padding:10px 14px;margin:4px 0;"
                        f"display:flex;align-items:center;gap:10px'>"
                        f"<span style='background:{'var(--a)' if is_last else 'var(--s3)'};"
                        f"color:white;border-radius:50%;width:24px;height:24px;"
                        f"display:inline-flex;align-items:center;justify-content:center;"
                        f"font-weight:600;font-size:0.78rem;flex-shrink:0'>{i+1}</span>"
                        f"<span style='color:var(--t2);font-size:0.86rem'>{step}</span></div>",
                        unsafe_allow_html=True)
 
            c1, c2 = st.columns(2)
            with c1:
                st.markdown(
                    f"<div class='gc' style='text-align:center;margin-top:1rem'>"
                    f"<div style='font-family:\"Cormorant Garamond\",serif;font-size:1.5rem;"
                    f"font-weight:700;color:var(--t)'>{res['total_time']}</div>"
                    f"<div style='font-size:0.62rem;color:var(--t3);text-transform:uppercase;"
                    f"letter-spacing:0.8px;margin-top:2px'>Total Time from Scratch</div></div>",
                    unsafe_allow_html=True)
            with c2:
                try:    cx = int(res["complexity"])
                except: cx = 5
                cc = "var(--g2)" if cx <= 3 else "var(--a2)" if cx <= 7 else "#FCA5A5"
                st.markdown(
                    f"<div class='gc' style='text-align:center;margin-top:1rem'>"
                    f"<div style='font-family:\"Cormorant Garamond\",serif;font-size:1.5rem;"
                    f"font-weight:700;color:{cc}'>{cx} / 10</div>"
                    f"<div style='font-size:0.62rem;color:var(--t3);text-transform:uppercase;"
                    f"letter-spacing:0.8px;margin-top:2px'>Complexity Score</div></div>",
                    unsafe_allow_html=True)
 
    # ══════════════════════════════════════════════════════════════
    # TAB 5 — SCHEME FINDER
    # ══════════════════════════════════════════════════════════════
    with tabs[5]:
        st.markdown("<div class='sh'>🎯 Eligibility Screener</div>",
                    unsafe_allow_html=True)
        st.markdown(
            "<div class='gc'><div class='gc-title'>About</div>"
            "Most Indians miss government schemes they qualify for. Enter your profile "
            "and this agent finds <b>all eligible central and state schemes</b> — "
            "ranked by annual benefit value.</div>",
            unsafe_allow_html=True)
 
        c1, c2, c3 = st.columns(3)
        with c1:
            est = st.selectbox(
                "State / UT", ALL_STATES,
                index=(ALL_STATES.index(user["state"])
                       if user["state"] in ALL_STATES else 0),
                key="est")
            esa = st.number_input("Age", 1, 100, 28, key="esa")
            esg = st.selectbox("Gender", ["Male","Female","Other"], key="esg")
            esc = st.selectbox("Category",
                               ["General","OBC","SC","ST","EWS","Minority"], key="esc")
        with c2:
            esi = st.text_input("Annual family income",
                                placeholder="e.g. 2,40,000", key="esi")
            eso = st.selectbox("Occupation", [
                "Student","Farmer","Salaried Employee","Self-Employed",
                "Daily Wage Worker","Unemployed","Homemaker","Retired",
                "Differently-Abled",
            ], key="eso")
            esl = st.text_input("Land owned (acres)",
                                placeholder="e.g. 2.5 or None", key="esl")
        with c3:
            st.markdown(
                "<div style='font-size:0.83rem;font-weight:500;color:var(--t2);"
                "margin-bottom:8px'>Additional profile</div>",
                unsafe_allow_html=True)
            ebpl = st.checkbox("BPL Card Holder",         key="ebpl")
            ewid = st.checkbox("Widow / Single Woman",    key="ewid")
            esen = st.checkbox("Senior Citizen (60+)",    key="esen")
            epwd = st.checkbox("Person with Disability",  key="epwd")
            erur = st.checkbox("Rural Resident",          key="erur")
            ekis = st.checkbox("Farmer / Kisaan",         key="ekis")
            ewom = st.checkbox("Woman Entrepreneur",      key="ewom")
 
        if st.button("Find Eligible Schemes →", type="primary", key="es_go"):
            with st.spinner("Screening all central and state schemes..."):
                profile = {
                    "state":        est,
                    "age":          esa,
                    "gender":       esg,
                    "category":     esc,
                    "annual_income": esi or "Not specified",
                    "occupation":   eso,
                    "land_owned":   esl or "None",
                    "bpl_card":     "Yes" if ebpl else "No",
                    "widow":        "Yes" if ewid else "No",
                    "senior":       "Yes" if esen else "No",
                    "disability":   "Yes" if epwd else "No",
                    "rural":        "Yes" if erur else "No",
                    "farmer":       "Yes" if ekis else "No",
                    "woman_entrepreneur": "Yes" if ewom else "No",
                }
                res = eligibility_screener_agent(profile)
 
            st.success(f"Found {res['total']} schemes you may be eligible for.")
            for i, s in enumerate(res["schemes"]):
                if not s.get("name"):
                    continue
                st.markdown(f"""
                <div class='sc-card'>
                  <div class='sc-cat'>{s.get('category','')}</div>
                  <div class='sc-name'>{i+1}. {s.get('name','')}</div>
                  <div style='font-size:0.84rem;color:var(--t2);margin-bottom:5px;
                       line-height:1.6'>{s.get('benefit','')}</div>
                  <div style='font-size:0.77rem;color:var(--t3);margin-bottom:8px'>
                    ✓ {s.get('why','')}</div>
                  <div style='display:flex;gap:8px;flex-wrap:wrap;align-items:center'>
                    <span class='sc-val'>₹ {s.get('value','N/A')}/year</span>
                    <span style='font-size:0.74rem;color:var(--t3)'>{s.get('apply','')}</span>
                  </div>
                </div>""", unsafe_allow_html=True)
 
    # ── Floating chat (always last, outside all tabs) ─────────────
    render_floating_chat()
 
 
# ══════════════════════════════════════════════════════════════════
# ENTRY POINT
# ══════════════════════════════════════════════════════════════════
if not st.session_state.logged_in:
    show_auth()
else:
    show_app()
 