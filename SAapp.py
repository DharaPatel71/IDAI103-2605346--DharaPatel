import datetime as dt
import html
import streamlit as st
from google import genai
from google.genai import types
from prompts import FEATURES, VERSIONS, RULES

st.set_page_config(page_title="ArtRestorer AI", layout="wide")
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Allura&family=Outfit:wght@500;600;700&display=swap');
html,body,.stApp,p,label,li,td,th,button,input,textarea,[data-baseweb]{font-family:Outfit,sans-serif!important}
.stApp{background:#F7F0E8;color:#302B32}
header[data-testid="stHeader"]{background:transparent}
.block-container{max-width:1150px}
h1,h2,h3{font-family:Allura,cursive!important;font-weight:400!important;color:#59445F!important;letter-spacing:0!important;line-height:1.2!important}
h1{font-size:4rem!important} h2{font-size:3.1rem!important} h3{font-size:2.2rem!important}
p,label,li{color:#302B32}
.hero{background:#59445F;border-radius:180px 180px 18px 18px;padding:4rem 2rem 2.5rem;text-align:center;outline:1px solid #D5AE69;outline-offset:-12px;margin-bottom:1rem}
.hero h1{color:#F7F0E8!important;margin:0} .hero p{color:#F7F0E8;max-width:36rem;margin:.5rem auto}
.swatches i{display:inline-block;width:46px;height:12px;border-radius:50%;margin:0 3px;transform:rotate(-12deg)}
.rooms{display:flex;flex-wrap:wrap;gap:.6rem;justify-content:center;margin:.5rem 0}
.rooms a{padding:.4rem 1.1rem;border-radius:30px;color:#302B32!important;text-decoration:none;border:1px solid #59445F}
.rooms a:hover{background:#D9B8C7}
[class*="st-key-card_"],[class*="st-key-banner_"]{border:0!important;padding:1.4rem;transition:transform .25s}
[class*="st-key-card_"]:hover{transform:translateY(-4px)}
[class*="_big_"]{min-height:25rem;border-radius:140px 140px 14px 14px;text-align:center;align-items:center;justify-content:center;outline:1px solid #D5AE69;outline-offset:-10px}
[class*="_small_"]{border-left:8px solid!important;border-radius:4px 22px 22px 4px}
[class*="_investigate_"]{background:#E3B4A4;border-color:#C77C62!important}
[class*="_restore_"]{background:#C9B8DC;border-color:#A995C7!important}
[class*="_preserve_"]{background:#BCCBC0;border-color:#81968A!important}
[class*="_interpret_"]{background:#D9B8C7;border-color:#A9708B!important}
[class*="st-key-banner_"]{border-radius:90px 14px 14px 14px;border-bottom:5px solid #D5AE69!important}
.stButton button,.stDownloadButton button{background:#59445F;border:1px solid #59445F;border-radius:30px;padding-left:1.4rem;padding-right:1.4rem}
.stButton button p,.stDownloadButton button p{color:#F7F0E8}
.stButton button:hover,.stDownloadButton button:hover{background:#302B32;border-color:#D5AE69}
input,textarea,[data-baseweb="select"]>div{background:#FFFCF8!important;color:#302B32!important}
[data-baseweb="tag"]{background:#D9B8C7!important} [data-baseweb="tag"] span{color:#302B32!important}
@media(max-width:640px){.hero{border-radius:90px 90px 14px 14px}[class*="_big_"]{min-height:18rem}}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}
/* Typography */
p,li{font-size:1.13rem!important;font-weight:500!important;line-height:1.65!important}
label p,[data-testid="stWidgetLabel"] p{font-size:1.14rem!important;font-weight:600!important}
input,textarea,[data-baseweb="select"],[data-baseweb="tag"] span,[role="option"],td{font-size:1.08rem!important;font-weight:500!important}
th,strong{font-weight:700!important}
.stButton button p,.stDownloadButton button p{font-size:1.12rem!important;font-weight:600!important}
.rooms a{font-size:1.12rem;font-weight:600}
[data-testid="stCaptionContainer"] p{font-size:1rem!important}
h1,h2,h3{-webkit-text-stroke:.6px currentColor}
h1{font-size:4.8rem!important} h2{font-size:3.8rem!important} h3{font-size:2.75rem!important}
.hero p{font-size:1.25rem!important}
@media(max-width:640px){h1{font-size:3.5rem!important} h2{font-size:2.9rem!important} h3{font-size:2.3rem!important}}
</style>""", unsafe_allow_html=True)

s = st.session_state
for k, v in {"profile": None, "page": "home", "recent": [], "results": {}, "passports": []}.items():
    s.setdefault(k, v)

ARTS = ["Sketching","Pencil drawing","Charcoal drawing","Watercolour painting","Acrylic painting","Oil painting","Poster colour painting","Gouache painting","Digital art","Mixed media","Other"]
LEVELS = ["Beginner","Intermediate","Advanced","Professional"]
INTERESTS = {"Art history":["Story Behind the Canvas","Style DNA"], "Painting techniques":["Style DNA","Colour Time Machine"],
 "Artwork restoration":["Restoration Detective","Restoration Strategy Comparator"], "Historical paintings":["Lost Legacy Reconstructor","Story Behind the Canvas"],
 "Cultural heritage":["Digital Heritage Passport","Cultural Connection Finder"], "Colour theory":["Colour Time Machine"],
 "Artistic symbolism":["Symbol Decoder"], "Learning new techniques":["Conservation Advisor","Style DNA"]}

def go(page):
    s.page = page
    if page in FEATURES:
        s.recent = [page] + [p for p in s.recent if p != page][:3]

def onboarding():
    p = s.profile or {}
    st.title("Welcome to ArtRestorer AI.")
    st.subheader("Let's make your creative experience personal.")
    name = st.text_input("What would you like to be called?", p.get("name", ""))
    arts = st.multiselect("What kind of art do you enjoy creating?", ARTS, p.get("arts", []))
    other = st.text_input("Your other artistic interests", p.get("other", "")) if "Other" in arts else ""
    level = st.radio("How would you describe your artistic experience?", LEVELS, index=LEVELS.index(p.get("level", "Beginner")), horizontal=True)
    likes = st.multiselect("What interests you most about art?", list(INTERESTS), p.get("likes", []))
    goals = st.text_area("Your artistic goals (optional)", p.get("goals", ""))
    if st.button("Save preferences" if s.profile else "Let's Get Started"):
        s.profile = dict(name=name.strip() or "Guest", arts=arts, other=other, level=level, likes=likes, goals=goals)
        go("home"); st.rerun()

ROOMS = {
 "investigate": ("The Investigation Room", "Read the clues in an artwork.", ["Restoration Detective","Style DNA","Symbol Decoder"]),
 "restore": ("The Restoration Atelier", "Imagine careful ways to bring it back.", ["Lost Legacy Reconstructor","Colour Time Machine","Restoration Strategy Comparator"]),
 "preserve": ("The Conservation Archive", "Protect and record what survives.", ["Digital Heritage Passport","Conservation Advisor","Script Revival"]),
 "interpret": ("The Story Gallery", "Share what a work can mean.", ["Story Behind the Canvas","Museum Curator Mode","Cultural Connection Finder"]),
}
ICONS = dict(zip([f for r in ROOMS.values() for f in r[2]],
    ["search","fingerprint","auto_awesome","extension","palette","balance","badge","shield","history_edu","auto_stories","museum","hub"]))

def room_of(name):
    return next(k for k, r in ROOMS.items() if name in r[2])

def card(name, size):
    with st.container(border=True, key=f"card_{size}_{room_of(name)}_{name.replace(' ', '_')}"):
        st.markdown(f"## :material/{ICONS[name]}:" if size == "big" else f"### :material/{ICONS[name]}: {name}")
        if size == "big": st.subheader(name)
        st.write(FEATURES[name][0])
        st.button("Open", key=f"open_card_{name}", on_click=go, args=(name,))

def home():
    p = s.profile
    dots = "".join(f'<i style="background:{c}"></i>' for c in ["#D9B8C7","#A995C7","#C77C62","#81968A","#D5AE69"])
    st.markdown(f'<div class="hero"><h1>Welcome, {html.escape(p["name"])}</h1><p>Your private museum and studio. Describe a damaged, faded or historical artwork, then choose a room.</p><div class="swatches">{dots}</div></div>', unsafe_allow_html=True)
    st.markdown('<div class="rooms">' + "".join(f'<a href="#{k}" target="_self">{r[0]}</a>' for k, r in ROOMS.items()) + '</div>', unsafe_allow_html=True)
    st.button("Profile and preferences", on_click=go, args=("profile",))
    rec = list(dict.fromkeys(f for i in p["likes"] for f in INTERESTS[i]))[:3]
    if rec:
        st.header("Chosen for you")
        for col, f in zip(st.columns(3), rec):
            col.button(f, key=f"open_rec_{f}", icon=f":material/{ICONS[f]}:", on_click=go, args=(f,), use_container_width=True)
    for i, (key, (title, line, names)) in enumerate(ROOMS.items()):
        st.header(title, anchor=key); st.write(line)
        cols = st.columns([5, 6] if i % 2 == 0 else [6, 5], gap="large")
        big, small = (cols[0], cols[1]) if i % 2 == 0 else (cols[1], cols[0])
        with big: card(names[0], "big")
        with small:
            for name in names[1:]: card(name, "small")
    st.header("Recently explored")
    if not s.recent: st.caption("Open a tool and it will appear here.")
    for f in s.recent:
        st.button(f, key=f"recent_{f}", on_click=go, args=(f,))

def profile():
    st.button("Back to dashboard", on_click=go, args=("home",))
    p = s.profile
    st.header("Your profile")
    st.write(f"**Art you create:** {', '.join(p['arts'] + [p['other']] if p['other'] else p['arts']) or 'Not specified'}")
    st.write(f"**Experience:** {p['level']}")
    onboarding()

def generate(name, details, version, temp):
    p = s.profile
    system = (f"{VERSIONS[version]}\n{RULES}\nTask: {FEATURES[name][2]}\nReader: {p['level']} level; "
              f"creates {p['arts']} {p['other']}; interests {p['likes']}; goals: {p['goals'] or 'none given'}. Match depth to this level.")
    try:
        client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
        r = client.models.generate_content(model=st.secrets.get("GEMINI_MODEL", "gemini-3.1-flash-lite"), contents=details,
              config=types.GenerateContentConfig(system_instruction=system, temperature=temp))
        if not r.text: st.error("Gemini returned no text. Rephrase the description and try again."); return None
        return r.text
    except (KeyError, FileNotFoundError):
        st.error("No API key found. Add GEMINI_API_KEY to .streamlit/secrets.toml or your app's Secrets.")
    except Exception as e:
        st.error(f"Gemini request failed. Check your key, model name and quota, then try again. ({type(e).__name__}: {getattr(e, 'code', '')})")

def feature(name):
    st.button("Back to dashboard", on_click=go, args=("home",))
    with st.container(key=f"banner_{room_of(name)}"):
        st.markdown(f"## :material/{ICONS[name]}:"); st.title(name); st.write(FEATURES[name][0])
    values = []
    for label, options in FEATURES[name][1]:
        key = f"{name}_{label}"
        values.append((label, st.selectbox(label, options, key=key) if options else st.text_area(label, key=key)))
    with st.expander("Testing settings"):
        temp = st.slider("Temperature (0.3 conservative, 0.7 creative)", 0.0, 1.0, 0.3, 0.1, key="temp_"+name)
        compare = st.checkbox("Compare prompt versions A and B (two requests)", key="cmp_"+name)
        version = st.radio("Prompt version", list(VERSIONS), horizontal=True, key="ver_"+name, disabled=compare)
    if st.button("Generate"):
        if not values[0][1].strip():
            st.warning(f"Fill in “{values[0][0]}” first.")
        else:
            details = "\n".join(f"{l}: {v.strip() or 'Not provided'}" for l, v in values)
            with st.spinner("Studying your description"):
                out = {}
                for ver in (list(VERSIONS) if compare else [version]):
                    text = generate(name, details, ver, temp)
                    if text: out[f"Version {ver}, temperature {temp}"] = text
            if out:
                s.results[name] = out
                if name == "Digital Heritage Passport":
                    for tag, text in out.items():
                        s.passports.append(f"# Digital Heritage Passport\nCreated {dt.datetime.now():%d %B %Y, %H:%M} ({tag}). AI-generated; verify before use.\n\n## Your description\n{details}\n\n## Record\n{text}")
    out = s.results.get(name)
    if out:
        for col, (tag, text) in zip(st.columns(len(out)), out.items()):
            with col:
                st.caption(tag); st.markdown(text)
                st.download_button("Download response", text, f"{name}.md", key="dl_"+tag)
    if name == "Digital Heritage Passport" and s.passports:
        st.header("Saved passports")
        st.caption("Kept for this session only. Download to keep them.")
        for i, record in enumerate(s.passports, 1):
            st.download_button(f"Download passport {i}", record, f"heritage_passport_{i}.md", key=f"pp{i}")

if not s.profile: onboarding()
elif s.page == "home": home()
elif s.page == "profile": profile()
else: feature(s.page)
