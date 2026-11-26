import streamlit as st
import pandas as pd
import plotly.express as px
import html
import re
from pathlib import Path

# ------------------------------------------------------------
# PAGE CONFIGURATION AND DATABASE
# ------------------------------------------------------------
st.set_page_config(
    page_title="Zero Hunger | Mexico & Guanajuato",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent
DATABASE_FILE = BASE_DIR / "ods2_base_datos_completa.csv"
REQUIRED_COLUMNS = ["ID", "Seccion", "Tema", "Informacion", "Fuente", "Enlace"]

@st.cache_data
def load_database(file_path, modified_time):
    data = pd.read_csv(file_path, encoding="utf-8-sig")
    data.columns = [str(column).strip() for column in data.columns]
    missing = [column for column in REQUIRED_COLUMNS if column not in data.columns]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))
    data["ID"] = pd.to_numeric(data["ID"], errors="coerce")
    for column in ["Seccion", "Tema", "Informacion", "Fuente", "Enlace"]:
        data[column] = data[column].fillna("").astype(str).str.strip()
    return data

try:
    if not DATABASE_FILE.exists():
        raise FileNotFoundError(
            f"Database not found: {DATABASE_FILE.name}. "
            "Place the CSV file in the same folder as app.py."
        )
    DATABASE = load_database(str(DATABASE_FILE), DATABASE_FILE.stat().st_mtime)
except Exception as error:
    st.error("The content database could not be loaded.")
    st.exception(error)
    st.stop()

def section_rows(section_name):
    return DATABASE[DATABASE["Seccion"].str.casefold() == section_name.casefold()].copy()

def get_record(section_name, topic):
    rows = section_rows(section_name)
    match = rows[rows["Tema"].str.casefold() == topic.casefold()]
    return None if match.empty else match.iloc[0]

# Everyday examples are illustrative classroom scenarios, not official statistics.
EVERYDAY_EXAMPLES = {
    "Mexico indicator: food access deprivation": "Imagine a school with 500 students. If the national rate of 14.4% were applied just as an example, about 72 students would represent that proportion. This does NOT mean that 72 students at your school experience food deprivation; it only makes the national percentage easier to understand.",
    "Mexico indicator: food security and dietary diversity": "In a hypothetical group of 500 people, 69.4% would be about 347 people. This is only a way to picture the percentage, not a survey of your school or neighborhood.",
    "Change between 2022 and 2024": "Think of comparing two snapshots of the same country: the number went down, but 18.8 million people were still represented by the indicator in 2024. A decrease is progress, not proof that the problem is solved.",
    "Poverty and inequality": "For example, two families may live in the same town, but one may have enough income and transport to buy varied food while the other has to choose cheaper, less varied options. The example shows how income and access can affect food choices.",
    "Limited physical and economic access": "A neighborhood may have no nearby market with fresh produce. Even if nutritious food is available elsewhere, transport costs and distance can make it difficult to obtain regularly.",
    "Water scarcity": "If a farm has less water during a dry period, its harvest may be smaller. That can affect the farmer's income and the amount of produce reaching local markets.",
    "Climate change": "A period of unusually heavy rain or drought can damage crops or delay harvests. This can affect farmers, food availability, and prices.",
    "Production and distribution challenges": "If vegetables are not stored or transported properly, some may spoil before reaching a store. Improving storage and handling can reduce those losses.",
    "Health": "For example, if a person often cannot access a varied diet, they may not regularly get all the nutrients their body needs. This is a general illustration, not a diagnosis of anyone.",
    "Education and development": "A student who does not have reliable access to enough food may find it harder to concentrate during class. This is one reason food security matters in schools.",
    "Economy and livelihoods": "If a farming family loses part of its harvest because of drought, it may earn less money and have fewer resources for the next growing season.",
    "Inequality": "Two communities may face the same food-price increase, but a community with fewer shops, transport options, or resources may have a harder time responding.",
    "Food is part of a connected system": "A drought can reduce harvests; fewer crops can mean less supply at markets; and reduced supply can make some foods harder to find or afford. One issue can affect several parts of the food system.",
}

TAKE_ACTION_DETAILS = {
    "Community gardens": "Start by asking whether your school already has a garden or a suitable space. If one exists, ask the teacher or person responsible what help is needed: watering, preparing soil, labeling plants, keeping the area clean, or recording growth. If there is no garden, propose a small pilot and first check sunlight, water access, permissions, and who will maintain it.",
    "Responsible consumption": "At school, notice which foods are often left uneaten and avoid taking more than you can finish. At home, check what is already in the fridge before shopping, plan meals, and store food appropriately.",
    "Food education": "You could create a short classroom presentation or poster explaining food security, balanced food choices, or food waste. Use a reliable source, include its name and date, and explain the idea in your own words.",
    "Volunteering": "Look for verified local projects such as a community garden or food bank. Ask a teacher or trusted adult to help check the organization and its official contact information before getting involved.",
    "Donations": "Before organizing a collection, contact a verified organization and ask what items it currently needs, how they should be packed, and when they can be received. Do not assume every organization can accept every type of food.",
    "Everyday actions": "Choose one realistic habit to practice this week: plan a meal, use food already available, avoid unnecessary waste, or share a reliable fact about food security.",
    "Informed participation": "Before joining a project, find out who organizes it, what the community says it needs, what tasks volunteers actually do, and how the project is maintained over time.",
    "School initiative: reduce food waste": "Ask permission from school staff to observe or measure uneaten food without collecting personal information. Summarize which foods are most often left and suggest practical changes such as portion choices or awareness messages.",
    "Community initiative: reduce food waste": "With a local group, prepare a short information session about planning purchases and storing food. Adapt it to the questions and needs people in that community identify.",
    "Home initiative: reduce food waste": "Before shopping, check the food already available, plan a few meals, and make a list. During the week, use foods that need to be eaten sooner.",
    "School initiative: promote gardens": "Ask whether the school has a garden or a space where one could be created. Prepare a simple proposal covering permission, sunlight, water, suitable plants, maintenance, and the people responsible for caring for it.",
    "Community initiative: promote local production": "Find out whether nearby growers or community gardens welcome visitors or collaboration. Ask what support they need instead of assuming what would be useful.",
    "Home initiative: promote local growing": "Start by checking how much sunlight and space are available. Learn which edible plants suit the local climate and how much care and water they require.",
    "Share nutrition information": "Choose one fact from an official source, turn it into a short poster or post, and include the institution, publication date, and link so others can verify it.",
    "Support a community initiative": "Research a project, verify its official channels, and ask what its current priorities are. A useful collaboration responds to the needs identified by the organization and community.",
}

def render_record(record, show_source=True, style="card"):
    if record is None:
        return
    title = record["Tema"]
    body = record["Informacion"]
    source = record["Fuente"]
    link = record["Enlace"]
    example = EVERYDAY_EXAMPLES.get(title)
    if example:
        body = f"{body} {example}"
    if style == "card":
        st.markdown(
            f'<div class="card"><h3>{title}</h3><p>{body}</p></div>',
            unsafe_allow_html=True
        )
    else:
        st.subheader(title)
        st.write(body)
    if show_source and (source or link):
        source_text = f"**Source:** {source}" if source else ""
        link_text = f" · [Open source ↗]({link})" if link else ""
        st.markdown(source_text + link_text)

def render_section(section_name, columns=1, show_sources=True):
    records = section_rows(section_name)
    if records.empty:
        st.info(f"No records are available for: {section_name}")
        return
    if columns == 1:
        for _, record in records.iterrows():
            render_record(record, show_sources, "plain")
            st.divider()
    else:
        cols = st.columns(columns)
        for index, (_, record) in enumerate(records.iterrows()):
            with cols[index % columns]:
                render_record(record, show_sources, "card")

COLORS = {
    "forest": "#405B35", "leaf": "#76945A", "orange": "#D97822",
    "yellow": "#F2B84B", "cream": "#F3EBDD", "paper": "#FFFFFF",
    "ink": "#26332B", "muted": "#66736A", "line": "#E5E0D5"
}

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
:root { --forest:#405B35; --leaf:#76945A; --orange:#D97822; --yellow:#F2B84B; --cream:#F3EBDD; --paper:#fff; --ink:#26332B; --muted:#66736A; --line:#E5E0D5; }
html, body, [class*="css"] {font-family:'DM Sans',sans-serif;} .stApp{background:var(--cream);color:var(--ink)}
[data-testid="stHeader"]{background:rgba(243,235,221,.88)} [data-testid="stSidebar"]{background:var(--forest)}
[data-testid="stSidebar"] *{color:#fff!important} [data-testid="stSidebar"] [data-testid="stRadio"] label{padding:8px 7px;border-radius:9px}
h1,h2,h3{font-family:'Manrope',sans-serif;color:var(--ink);letter-spacing:-.035em} h1{font-weight:800}
p,li{color:#435047;line-height:1.68}
.hero{background:linear-gradient(105deg,rgba(23,43,29,.96),rgba(64,91,53,.78) 65%,rgba(217,120,34,.4)),url('https://images.unsplash.com/photo-1500382017468-9049fed747ef?auto=format&fit=crop&w=1800&q=85') center/cover;padding:4.2rem 3.2rem;border-radius:28px;color:white;margin-bottom:1.5rem;min-height:330px;display:flex;flex-direction:column;justify-content:center;box-shadow:0 18px 45px rgba(38,51,43,.16)}
.hero h1,.hero p,.hero span{color:white!important}.hero h1{font-size:clamp(2.5rem,5vw,4.5rem);line-height:1.02;margin:.7rem 0 1rem}.hero p{max-width:760px;font-size:1.08rem;color:#F5F4ED!important}
.eyebrow,.section-kicker{color:#A6531C;font-size:.76rem;font-weight:700;text-transform:uppercase;letter-spacing:.13em}
.pill{display:inline-block;background:#FCE8C7;color:#75451F;padding:.35rem .7rem;border-radius:999px;font-size:.78rem;font-weight:700;letter-spacing:.03em}
.card{background:#fff;border:1px solid var(--line);border-radius:20px;padding:1.35rem 1.4rem;height:100%;box-shadow:0 8px 24px rgba(38,51,43,.055)} .card h3{margin-top:.2rem;font-size:1.12rem}
.feature-band{background:#E6EAD9;border:1px solid #D8DEC9;border-radius:22px;padding:1.4rem 1.6rem}.metric{background:#fff;border:1px solid var(--line);border-radius:16px;padding:1.1rem 1.2rem;box-shadow:0 5px 18px rgba(38,51,43,.045)}
.metric .number{font-family:'Manrope';font-size:2rem;font-weight:800;color:var(--forest)}.metric .label{font-size:.88rem;color:var(--muted)}
.note{background:#FFF4DF;border-left:4px solid var(--orange);padding:.9rem 1rem;border-radius:8px;color:#634B2D;font-size:.9rem}
.footer-panel{background:#263D2C;color:#fff;padding:1.7rem;border-radius:22px}.footer-panel h3,.footer-panel p{color:#fff!important}
div.stButton>button{border-radius:999px;border:0;background:var(--orange);color:#fff;font-weight:700;padding:.65rem 1.2rem}div.stButton>button:hover{background:#B95E19;color:#fff}
.stTabs [data-baseweb="tab"]{font-weight:700}.stTabs [aria-selected="true"]{color:var(--forest)!important}[data-testid="stMetric"]{background:#fff;padding:14px;border:1px solid var(--line);border-radius:14px}[data-testid="stImage"] img{border-radius:16px}
a{color:#8A4C1D!important;font-weight:700}[data-testid="stMetricValue"]{color:var(--forest)}[data-testid="stMetricLabel"]{color:var(--muted)}footer{visibility:hidden}
@media(max-width:700px){.hero{padding:2.2rem 1.4rem}}
/* Feed the Future interactive additions */
.builder-panel{background:#fff;border:1px solid var(--line);border-radius:20px;padding:1.2rem 1.35rem;box-shadow:0 8px 24px rgba(38,51,43,.05);margin:.5rem 0 1rem}
.simulation-note{background:#FFF4DF;border:1px solid #F0D8AE;border-radius:12px;padding:.85rem 1rem;color:#634B2D;font-size:.9rem}
.mission-done{border-left:4px solid #76945A;background:#EEF2E7;padding:.8rem 1rem;border-radius:10px;margin:.45rem 0}
.mission-pending{border-left:4px solid #D97822;background:#FFF4DF;padding:.8rem 1rem;border-radius:10px;margin:.45rem 0}
.builder-svg{width:100%;height:auto;display:block;background:#F7F4EC;border-radius:18px;border:1px solid #E5E0D5}
</style>
""", unsafe_allow_html=True)

for key, default in {
    "saved_projects": [], "game_round": 0, "game_score": 0,
    "game_answers": {}, "game_finished": False,
    "community_plan": {}, "school_plan": {},
    "community_created": False, "school_created": False,
    "mexico_explored": False, "sdg2_learned": False,
    "food_waste_learned": False, "missions_completed": set(),
    "mission_xp": 0
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

def navigate_to(page_name):
    """Update the sidebar radio value through a button callback."""
    st.session_state["page_choice"] = page_name



def builder_records(section_name):
    return section_rows(section_name).to_dict("records")


def render_project_illustration(title, selected, school=False):
    labels = {
        "Community gardens": "Garden beds", "Local food markets": "Local market",
        "Composting programs": "Compost", "Food donation initiatives": "Food hub",
        "Water-saving systems": "Water system", "Food-waste reduction programs": "Waste audit",
        "School gardens": "School garden", "Composting areas": "Compost area",
        "Solar panels": "Solar panels", "Food-waste monitoring": "Waste monitor",
        "Sustainable cafeteria practices": "Cafeteria"
    }
    active = [labels.get(x, x) for x in selected]
    if school:
        base = '''
        <rect x="90" y="110" width="420" height="220" rx="12" fill="#F4E7D1" stroke="#405B35" stroke-width="5"/>
        <path d="M65 115 L300 28 L535 115 Z" fill="#D97822" stroke="#405B35" stroke-width="5"/>
        <rect x="255" y="225" width="90" height="105" fill="#76945A"/>
        <rect x="125" y="165" width="72" height="58" fill="#B9D6E2" stroke="#405B35" stroke-width="4"/>
        <rect x="405" y="165" width="72" height="58" fill="#B9D6E2" stroke="#405B35" stroke-width="4"/>
        '''
        extras = {
            "School gardens": '<rect x="35" y="335" width="150" height="28" rx="8" fill="#76945A"/><path d="M55 335 q10 -35 20 0 q10 -45 20 0 q10 -28 20 0" fill="#405B35"/>',
            "Composting areas": '<rect x="420" y="335" width="78" height="35" rx="6" fill="#A87542"/><path d="M435 335 v-12 h48 v12" stroke="#405B35" stroke-width="4" fill="none"/>',
            "Water-saving systems": '<path d="M70 135 q-15 22 0 32 q15 -10 0 -32 M70 170 V205" fill="#6CA6C4" stroke="#405B35" stroke-width="3"/>',
            "Solar panels": '<g fill="#4D7893" stroke="#26332B" stroke-width="3"><path d="M215 74 l58 -20 9 26 -58 20z"/><path d="M282 52 l58 -20 9 26 -58 20z"/></g>',
            "Food-waste monitoring": '<rect x="365" y="250" width="50" height="48" rx="5" fill="#F2B84B" stroke="#405B35" stroke-width="3"/><path d="M375 265 h30 M375 277 h22" stroke="#405B35" stroke-width="3"/>',
            "Sustainable cafeteria practices": '<rect x="20" y="265" width="105" height="65" rx="8" fill="#D7E1C8" stroke="#405B35" stroke-width="3"/><path d="M40 285 h65 M40 300 h65" stroke="#405B35" stroke-width="3"/>'
        }
    else:
        base = '''
        <rect x="20" y="270" width="560" height="105" rx="12" fill="#D9E4C8"/>
        <path d="M0 310 Q140 250 280 310 T600 300" fill="none" stroke="#76945A" stroke-width="5"/>
        <rect x="215" y="175" width="160" height="105" rx="8" fill="#F2B84B" stroke="#405B35" stroke-width="4"/>
        <path d="M195 180 L295 115 L395 180 Z" fill="#D97822" stroke="#405B35" stroke-width="4"/>
        <rect x="275" y="220" width="42" height="60" fill="#405B35"/>
        '''
        extras = {
            "Community gardens": '<g fill="#76945A" stroke="#405B35" stroke-width="3"><rect x="25" y="220" width="120" height="55" rx="8"/><path d="M45 220 q8 -38 18 0 q10 -45 20 0 q12 -38 20 0" fill="#405B35"/></g>',
            "Local food markets": '<path d="M420 220 h130 v75 h-130z" fill="#F2B84B" stroke="#405B35" stroke-width="3"/><path d="M410 220 l25 -35 h100 l25 35z" fill="#D97822" stroke="#405B35" stroke-width="3"/>',
            "Composting programs": '<rect x="40" y="310" width="80" height="50" rx="7" fill="#A87542"/><path d="M50 310 v-12 h60 v12" fill="none" stroke="#405B35" stroke-width="4"/>',
            "Food donation initiatives": '<rect x="455" y="305" width="90" height="58" rx="8" fill="#F3EBDD" stroke="#405B35" stroke-width="3"/><path d="M500 315 v35 M482 333 h36" stroke="#D97822" stroke-width="7"/>',
            "Water-saving systems": '<path d="M165 170 q-22 30 0 45 q22 -15 0 -45" fill="#6CA6C4" stroke="#405B35" stroke-width="3"/>',
            "Food-waste reduction programs": '<circle cx="145" cy="330" r="25" fill="#76945A" stroke="#405B35" stroke-width="3"/><path d="M145 315 v30 M130 330 h30" stroke="#fff" stroke-width="4"/>'
        }
    icons = "".join(extras[x] for x in selected if x in extras)
    pills = "".join(
        f'<text x="{25+(i%3)*190}" y="{405+(i//3)*25}" font-size="13" fill="#405B35" font-weight="700">✓ {html.escape(label)}</text>'
        for i,label in enumerate(active)
    )
    svg = f'''<svg class="builder-svg" viewBox="0 0 600 470" role="img" aria-label="{html.escape(title)} illustration">
    <text x="24" y="35" font-size="20" fill="#26332B" font-weight="800">{html.escape(title)}</text>
    {base}{icons}{pills}
    <text x="24" y="455" font-size="11" fill="#66736A">Illustrative concept · selected features are highlighted</text>
    </svg>'''
    st.markdown(svg, unsafe_allow_html=True)


def complete_mission(mission_name, xp):
    if mission_name not in st.session_state.missions_completed:
        st.session_state.missions_completed.add(mission_name)
        st.session_state.mission_xp += xp


PAGES = [
    "Home", "SDG 2: Zero Hunger", "All 17 SDGs", "2050 Simulator",
    "Take Action", "Food Systems Challenge",
    "Community Builder", "Build a Sustainable School",
    "Mexico Explorer", "Missions and Achievements",
    "User Area", "Resources"
]

with st.sidebar:
    st.markdown("## 🌾 ZERO HUNGER")
    st.markdown("**SDG 2 · 2030 Agenda**")
    st.caption("Knowledge · Sustainability · Action")
    st.divider()
    page = st.radio("NAVIGATION", PAGES, key="page_choice")
    st.divider()
    st.markdown("**Our mission**")
    st.caption("Inform, engage, and promote collective action toward a future with food security.")
    st.caption("Educational project · Mexico")
    st.markdown("---")
    st.caption(f"Content database · {len(DATABASE)} records")

def header(kicker, title, subtitle=None):
    st.markdown(f'<div class="section-kicker">{kicker}</div>', unsafe_allow_html=True)
    st.title(title)
    if subtitle:
        st.write(subtitle)

def metric_card(number, label, detail=""):
    st.markdown(
        f'<div class="metric"><div class="number">{number}</div>'
        f'<div class="label">{label}</div><div style="font-size:.82rem;color:#66736A">{detail}</div></div>',
        unsafe_allow_html=True
    )

def photo_strip(items, columns=3):
    cols = st.columns(columns)
    for i, (url, caption) in enumerate(items):
        with cols[i % columns]:
            st.image(url, caption=caption, use_container_width=True)

def source_note():
    st.markdown(
        '<div class="note"><b>Data note:</b> simulator values are illustrative, not scientific forecasts. '
        'Always check the institution, publication year, methodology, and link before using a statistic.</div>',
        unsafe_allow_html=True
    )

# ------------------------------------------------------------
# HOME
# ------------------------------------------------------------
if page == "Home":
    home_intro = get_record("Home", "Main headline")
    headline = home_intro["Informacion"] if home_intro is not None else "Ending hunger takes more than producing food."
    st.markdown(
        f'<div class="hero"><span class="pill">SDG 2 · 2030 AGENDA</span>'
        f'<h1>Food security in Mexico<br>and Guanajuato.</h1><p>{headline}</p></div>',
        unsafe_allow_html=True
    )
    b1, b2, b3 = st.columns(3)
    with b1:
        st.button(
            "Explore SDG 2 →", use_container_width=True,
            on_click=navigate_to, args=("SDG 2: Zero Hunger",)
        )
    with b2:
        st.button(
            "Try the 2050 simulator →", use_container_width=True,
            on_click=navigate_to, args=("2050 Simulator",)
        )
    with b3:
        st.button(
            "Play the food challenge →", use_container_width=True,
            on_click=navigate_to, args=("Food Systems Challenge",)
        )

    st.markdown('<div class="section-kicker">MEXICO · GUANAJUATO</div>', unsafe_allow_html=True)
    st.subheader("Food security in Mexico and Guanajuato")
    intro = get_record("Home", "Introduction")
    if intro is not None:
        st.write(intro["Informacion"])
        if intro["Enlace"]:
            st.caption(f"Source: {intro['Fuente']} · {intro['Enlace']}")

    # The displayed figures are stored as complete sourced text in the database.
    home_records = section_rows("Home")
    for topic in ["Mexico indicator: food access deprivation",
                  "Guanajuato indicator: food access deprivation",
                  "Mexico indicator: food security and dietary diversity",
                  "Change between 2022 and 2024"]:
        record = get_record("Home", topic)
        if record is not None:
            render_record(record, True, "card")

    st.subheader("Explore the topic from four perspectives")
    cols = st.columns(4)
    perspective_records = [
        ("Home", "Explore the topic: Understand"),
        ("Home", "Explore the topic: Investigate"),
        ("Home", "Explore the topic: Imagine"),
        ("Home", "Explore the topic: Take action")
    ]
    for col, (_, topic) in zip(cols, perspective_records):
        record = get_record("Home", topic)
        with col:
            if record is not None:
                st.markdown(
                    f'<div class="card"><h3>{topic.split(": ",1)[-1]}</h3>'
                    f'<p>{record["Informacion"]}</p></div>', unsafe_allow_html=True
                )

    st.subheader("Food is part of a connected system")
    connected = get_record("Home", "Food is part of a connected system")
    if connected is not None:
        st.write(connected["Informacion"])
        st.caption(f"Source: {connected['Fuente']}")
    photo_strip([
        ("https://images.unsplash.com/photo-1490645935967-10de6ba17061?auto=format&fit=crop&w=900&q=85", "Nutrition and food diversity"),
        ("https://images.unsplash.com/photo-1466692476868-aef1dfb1e735?auto=format&fit=crop&w=900&q=85", "Gardens and local production"),
        ("https://images.unsplash.com/photo-1542838132-92c53300491e?auto=format&fit=crop&w=900&q=85", "Responsible consumption")
    ])
    st.subheader("Related Sustainable Development Goals")
    related = section_rows("Home")
    related = related[related["Tema"].str.startswith("Related goal:")]
    render_section("Home", columns=2, show_sources=True) if False else None
    for _, record in related.iterrows():
        with st.expander(record["Tema"]):
            st.write(record["Informacion"])
            if record["Enlace"]:
                st.markdown(f"[{record['Fuente']} ↗]({record['Enlace']})")

    st.subheader("Explore a connected food system")
    home_focus = st.selectbox("Choose a part of the food system to explore",
        ["Growing food", "Moving food", "Using food responsibly"], key="home_food_system_focus")
    home_messages = {
        "Growing food": ("Production depends on soil, water, climate, knowledge, and the people who grow food.",
                         "A school garden can help students observe growing conditions and resource needs."),
        "Moving food": ("Storage, handling, transport, and local markets influence whether food reaches people in good condition.",
                        "A class can map the journey of a local food from producer to cafeteria or home."),
        "Using food responsibly": ("Planning, safe storage, and understanding food waste can help households and schools use food carefully.",
                                   "Students can ask permission to observe cafeteria leftovers and suggest a small improvement.")
    }
    msg, example = home_messages[home_focus]
    st.markdown(f'<div class="feature-band"><b>{home_focus}</b><p>{msg}</p><p>{example}</p></div>', unsafe_allow_html=True)
    st.markdown("### Why SDG 2 matters")
    st.write("Food security is connected to health, education, equality, water, climate, livelihoods, and responsible production. Progress requires reliable information and cooperation—not only producing more food.")
    h1, h2, h3, h4 = st.columns(4)
    with h1: metric_card("4", "Dimensions of food security", "Availability · access · utilization · stability")
    with h2: metric_card("17", "Connected SDGs", "The 2030 Agenda links social, economic, and environmental goals")
    with h3: metric_card("2024", "Latest year in key Mexico records", "Check each indicator's own source and definition")
    with h4: metric_card("Not in CSV", "Guanajuato indicator", "No state-level value is available in the supplied database")
    nav_a, nav_b, nav_c = st.columns(3)
    with nav_a:
        st.button("Build a community →", use_container_width=True, on_click=navigate_to, args=("Community Builder",), key="home_community")
    with nav_b:
        st.button("Build a sustainable school →", use_container_width=True, on_click=navigate_to, args=("Build a Sustainable School",), key="home_school")
    with nav_c:
        st.button("Explore Mexico data →", use_container_width=True, on_click=navigate_to, args=("Mexico Explorer",), key="home_mexico")

    # Our team's video is placed at the very bottom of the Home page.
    st.markdown("---")
    st.subheader("Our project video")
    st.video("https://youtu.be/ooaU7QYMz2k?si=pQ6Td87auSiWbEmX")

# ------------------------------------------------------------
# SDG 2 CONTENT
# ------------------------------------------------------------
elif page == "SDG 2: Zero Hunger":
    header("LEARN", "SDG 2: Zero Hunger in Mexico and Guanajuato",
           "Explore national and state-level evidence, local challenges, and practical responses for communities in Guanajuato.")
    tab_names = ["Overview", "Causes", "Consequences", "Data & Charts", "What Can You Do?"]
    tabs = st.tabs(tab_names)

    with tabs[0]:
        render_section("SDG 2: Zero Hunger / Overview", columns=1)
        st.markdown("### Featured video: Understanding Zero Hunger")
        st.video("https://www.youtube.com/watch?v=IpeFw9AcBPg")
        st.caption("Educational video by ECLAC (CEPAL). The video is in Spanish.")

    with tabs[1]:
        st.subheader("Main causes")
        render_section("SDG 2: Zero Hunger / Causes", columns=2)

    with tabs[2]:
        st.subheader("Consequences for people and communities")
        render_section("SDG 2: Zero Hunger / Consequences", columns=2)

    with tabs[3]:
        st.subheader("Mexico and Guanajuato: access to nutritious and quality food")
        render_section("SDG 2: Zero Hunger / Data & Charts", columns=1)
        st.markdown("### Mexico trend: deprivation in access to nutritious and quality food")
        trend_record = get_record("Home", "Change between 2022 and 2024")
        if trend_record is not None:
            trend_match = re.search(r"from ([0-9.]+) million in 2022 to ([0-9.]+) million in 2024", trend_record["Informacion"])
            percent_match = re.search(r"from ([0-9.]+)% to ([0-9.]+)%", trend_record["Informacion"])
            if trend_match and percent_match:
                trend = pd.DataFrame({
                    "Year": [2022, 2024],
                    "People (millions)": [float(trend_match.group(1)), float(trend_match.group(2))],
                    "Population (%)": [float(percent_match.group(1)), float(percent_match.group(2))]
                })
                trend_metric = st.radio("Display trend as", ["People (millions)", "Population (%)"], horizontal=True, key="mexico_trend_metric")
                fig = px.line(trend, x="Year", y=trend_metric, markers=True, title=f"Mexico · {trend_metric}")
                fig.update_layout(plot_bgcolor="white", paper_bgcolor="white", xaxis=dict(tickmode="array", tickvals=[2022, 2024]))
                st.plotly_chart(fig, use_container_width=True)
                st.caption(f"Geographic area: Mexico · Years: 2022 and 2024 · Source: {trend_record['Fuente']} · {trend_record['Enlace']}")
        st.info("Guanajuato-specific values are not present in the supplied CSV database. They are therefore not plotted or estimated here.")
        with st.expander("Optional: upload your own CSV data"):
            st.write("Upload a dataset from an official source or a school research project.")
            uploaded = st.file_uploader("Choose a CSV file", type=["csv"], key="ods2_data_upload")
            if uploaded is not None:
                try:
                    data = pd.read_csv(uploaded)
                    st.dataframe(data, use_container_width=True)
                    numeric_columns = data.select_dtypes(include="number").columns.tolist()
                    if numeric_columns:
                        category = st.selectbox("Category column", data.columns.tolist(), key="csv_label_col")
                        value = st.selectbox("Numeric values", numeric_columns, key="csv_value_col")
                        st.plotly_chart(px.bar(data, x=category, y=value, title="Indicators from your file"),
                                        use_container_width=True)
                    else:
                        st.warning("The CSV needs at least one numeric column to create a chart.")
                except Exception as error:
                    st.error(f"Could not read the CSV: {error}")

    with tabs[4]:
        st.subheader("Small actions that can make a difference")
        actions = section_rows("SDG 2: Zero Hunger / What Can You Do?")
        for index, (_, record) in enumerate(actions.iterrows()):
            st.checkbox(record["Tema"], key=f"action_{index}")
            st.caption(record["Informacion"])
            if record["Enlace"]:
                st.markdown(f"[Source: {record['Fuente']} ↗]({record['Enlace']})")
        st.info("Individual actions do not replace public policies, but they can complement community efforts.")
        if st.button("I have reviewed the SDG 2 learning section", key="complete_sdg2_learning"):
            st.session_state.sdg2_learned = True
            complete_mission("Learn about SDG 2", 15)
            st.success("SDG 2 learning activity completed. Visit Missions and Achievements to see your badge.")


# ------------------------------------------------------------
# COMMUNITY BUILDER
# ------------------------------------------------------------
elif page == "Community Builder":
    header("INTERACTIVE PLANNING", "Community Builder",
           "Choose initiatives, distribute a fictional budget, and see how your plan changes the community illustration.")
    st.markdown('<div class="simulation-note"><b>Educational simulation:</b> The budget and project indicators are fictional planning tools. They are not real project costs, official impact estimates, or measured environmental outcomes.</div>', unsafe_allow_html=True)
    records = builder_records("Community Builder")
    names = [r["Tema"] for r in records]
    selected = st.multiselect("Select community projects", names, key="community_selected")
    left, right = st.columns([1.15, 1])
    with left:
        render_project_illustration("Your sustainable community", selected, school=False)
    with right:
        st.markdown("### Project benefits")
        if selected:
            for r in records:
                if r["Tema"] in selected:
                    with st.expander(r["Tema"]):
                        st.write(r["Informacion"])
                        st.caption(f"Source: {r['Fuente']}")
        else:
            st.info("Select one or more projects to see their explanations and add them to the illustration.")
    st.markdown("### Distribute your fictional budget")
    total_budget = 100000
    st.metric("Available fictional budget", f"${total_budget:,.0f} MXN")
    allocations = {}
    if selected:
        cols = st.columns(2)
        for i, name in enumerate(selected):
            with cols[i % 2]:
                allocations[name] = st.number_input(f"{name} · MXN", min_value=0, max_value=total_budget, step=1000, key=f"community_budget_{name}")
    allocated = sum(allocations.values())
    remaining = total_budget - allocated
    st.progress(min(allocated / total_budget, 1.0), text=f"${allocated:,.0f} allocated · ${remaining:,.0f} remaining")
    if allocated > total_budget:
        st.error("Your allocations exceed the fictional budget. Adjust the amounts before creating the plan.")
    if selected:
        st.markdown("### Plan summary")
        for name, amount in allocations.items():
            st.write(f"- **{name}:** ${amount:,.0f} MXN")
        st.caption(f"{len(selected)} initiatives selected. This is a planning indicator, not a measured community impact score.")
    if st.button("Create community plan", disabled=(not selected or allocated > total_budget), key="create_community_plan"):
        st.session_state.community_plan = {"projects": selected.copy(), "allocations": allocations.copy(), "total": allocated}
        st.session_state.community_created = True
        complete_mission("Create a sustainable community", 30)
        st.success("Your community plan has been created in this session.")
    if st.session_state.community_created and st.session_state.community_plan.get("projects"):
        st.markdown("### Your saved community plan")
        st.write(", ".join(st.session_state.community_plan["projects"]))
        st.caption(f"Fictional allocation: ${st.session_state.community_plan['total']:,.0f} MXN · Stored for this session only.")


# ------------------------------------------------------------
# BUILD A SUSTAINABLE SCHOOL
# ------------------------------------------------------------
elif page == "Build a Sustainable School":
    header("SCHOOL DESIGN SIMULATOR", "Build a Sustainable School",
           "Select improvements, plan a fictional budget, and explore the features of your school.")
    st.markdown('<div class="simulation-note"><b>Educational simulation:</b> Costs and the sustainability score are fictional learning aids, not official environmental measurements or engineering estimates.</div>', unsafe_allow_html=True)
    records = builder_records("Build a Sustainable School")
    names = [r["Tema"] for r in records]
    selected = st.multiselect("Choose school improvements", names, key="school_selected")
    left, right = st.columns([1.15, 1])
    with left:
        render_project_illustration("Your sustainable school", selected, school=True)
    with right:
        st.markdown("### Why these improvements matter")
        if selected:
            for r in records:
                if r["Tema"] in selected:
                    with st.expander(r["Tema"]):
                        st.write(r["Informacion"])
                        if r["Enlace"]:
                            st.markdown(f"[{r['Fuente']} ↗]({r['Enlace']})")
        else:
            st.info("Choose improvements to update the school illustration and see their educational explanations.")
    st.markdown("### Fictional school budget")
    total_budget = 150000
    st.metric("Available fictional budget", f"${total_budget:,.0f} MXN")
    allocations = {}
    if selected:
        cols = st.columns(2)
        for i, name in enumerate(selected):
            with cols[i % 2]:
                allocations[name] = st.number_input(f"{name} · MXN", min_value=0, max_value=total_budget, step=1000, key=f"school_budget_{name}")
    allocated = sum(allocations.values())
    remaining = total_budget - allocated
    st.progress(min(allocated / total_budget, 1.0), text=f"${allocated:,.0f} allocated · ${remaining:,.0f} remaining")
    if allocated > total_budget:
        st.error("Your allocations exceed the fictional budget. Adjust the amounts before creating the plan.")
    score = round(100 * len(selected) / len(names)) if names else 0
    st.metric("Illustrative improvement coverage", f"{score}/100", f"{len(selected)} of {len(names)} improvement categories selected")
    st.caption("This score only counts selected categories. It does not measure actual school sustainability or environmental performance.")
    if st.button("Create school plan", disabled=(not selected or allocated > total_budget), key="create_school_plan"):
        st.session_state.school_plan = {"projects": selected.copy(), "allocations": allocations.copy(), "total": allocated, "score": score}
        st.session_state.school_created = True
        complete_mission("Build a sustainable school", 30)
        st.success("Your school plan has been created in this session.")
    if st.session_state.school_created and st.session_state.school_plan.get("projects"):
        st.markdown("### Your school plan")
        for name, amount in st.session_state.school_plan["allocations"].items():
            st.write(f"- **{name}:** ${amount:,.0f} MXN")
        st.caption(f"Fictional allocation: ${st.session_state.school_plan['total']:,.0f} MXN · Session-only plan.")


# ------------------------------------------------------------
# MEXICO EXPLORER
# ------------------------------------------------------------
elif page == "Mexico Explorer":
    header("DATA EXPLORER", "Mexico Explorer",
           "Explore the food-security indicators included in your CSV database, with their years, units, geographic scope, and sources.")
    explorer_records = []
    for section in ["Home", "SDG 2: Zero Hunger / Data & Charts"]:
        explorer_records.extend(section_rows(section).to_dict("records"))
    indicator_records = [r for r in explorer_records if (
        "indicator:" in r["Tema"].lower() or "mexico trend:" in r["Tema"].lower()
        or r["Tema"] == "Change between 2022 and 2024"
    )]
    if indicator_records:
        labels = [r["Tema"] for r in indicator_records]
        chosen_label = st.selectbox("Choose an available indicator", labels, key="mexico_explorer_indicator")
        record = next(r for r in indicator_records if r["Tema"] == chosen_label)
        st.subheader(record["Tema"])
        st.write(record["Informacion"])
        st.markdown("**Geographic area:** Mexico")
        if "2022 and 2024" in record["Tema"] or record["Tema"] == "Change between 2022 and 2024":
            st.markdown("**Year:** 2022 and 2024")
        elif "2024" in record["Tema"] or "2024" in record["Informacion"]:
            st.markdown("**Year:** 2024")
        else:
            st.markdown("**Year:** See source publication and indicator definition")
        if "million" in record["Informacion"].lower():
            st.markdown("**Unit:** People (millions) and/or percentage of population, as stated in the source")
        elif "%" in record["Informacion"]:
            st.markdown("**Unit:** Percentage (%)")
        else:
            st.markdown("**Unit:** As defined in the source")
        st.markdown(f"**Source:** {record['Fuente']}")
        if record["Enlace"]:
            st.markdown(f"[Open original source ↗]({record['Enlace']})")
        st.markdown("### Available national trend")
        trend_record = get_record("Home", "Change between 2022 and 2024")
        if trend_record is not None:
            people = re.search(r"from ([0-9.]+) million in 2022 to ([0-9.]+) million in 2024", trend_record["Informacion"])
            percentages = re.search(r"from ([0-9.]+)% to ([0-9.]+)%", trend_record["Informacion"])
            if people and percentages:
                unit = st.radio("Trend unit", ["People (millions)", "Population (%)"], horizontal=True, key="explorer_trend_unit")
                vals = [float(x) for x in (people.groups() if unit.startswith("People") else percentages.groups())]
                chart_df = pd.DataFrame({"Year": [2022, 2024], unit: vals})
                fig = px.bar(chart_df, x="Year", y=unit, text=unit, title=f"Mexico · {unit}")
                fig.update_traces(texttemplate="%{text:.1f}", textposition="outside")
                fig.update_layout(plot_bgcolor="white", paper_bgcolor="white", xaxis_title="", yaxis_title=unit)
                st.plotly_chart(fig, use_container_width=True)
                st.caption(f"Source: {trend_record['Fuente']} · {trend_record['Enlace']}")
    st.markdown("### Guanajuato: state-level data availability")
    guanajuato_rows = DATABASE[DATABASE.apply(lambda row: row.astype(str).str.contains("Guanajuato", case=False).any(), axis=1)]
    if guanajuato_rows.empty:
        st.info("The supplied database does not contain a Guanajuato-specific food-security indicator. No state value is available to display or compare with Mexico.")
    else:
        st.dataframe(guanajuato_rows[["Seccion", "Tema", "Informacion", "Fuente", "Enlace"]], use_container_width=True)
    if st.button("I have explored the available Mexico indicators", key="complete_mexico_explorer"):
        st.session_state.mexico_explored = True
        complete_mission("Explore Mexico indicators", 20)
        st.success("Mexico Explorer learning activity completed.")


# ------------------------------------------------------------
# MISSIONS AND ACHIEVEMENTS
# ------------------------------------------------------------
elif page == "Missions and Achievements":
    header("YOUR LEARNING JOURNEY", "Missions and Achievements",
           "Complete learning activities and interactive projects to earn experience points and achievement badges.")
    mission_records = section_rows("Missions and Achievements").to_dict("records")
    mission_names = [r["Tema"] for r in mission_records]
    if st.session_state.game_finished:
        complete_mission("Complete the Food Systems Challenge", 40)
    if st.session_state.sdg2_learned:
        complete_mission("Learn about SDG 2", 15)
    if st.session_state.food_waste_learned:
        complete_mission("Learn about food waste", 15)
    total_xp = st.session_state.mission_xp
    done_count = len(st.session_state.missions_completed)
    m1, m2, m3 = st.columns(3)
    with m1: metric_card(f"{total_xp} XP", "Experience points", "Earned through completed activities")
    with m2: metric_card(f"{done_count}/{len(mission_names)}", "Missions completed", "Session progress")
    with m3: metric_card(f"{round(100*done_count/max(len(mission_names),1))}%", "Progress", "Based on completed missions")
    st.progress(done_count / max(len(mission_names), 1))
    st.markdown("### Available missions")
    for record in mission_records:
        name = record["Tema"]
        complete = name in st.session_state.missions_completed
        css = "mission-done" if complete else "mission-pending"
        status = "Completed · reward claimed" if complete else "Not completed"
        st.markdown(f'<div class="{css}"><b>{html.escape(name)}</b><br><span>{html.escape(status)}</span><p>{html.escape(record["Informacion"])}</p></div>', unsafe_allow_html=True)
        if record["Enlace"]:
            st.caption(f"Source: {record['Fuente']} · {record['Enlace']}")
        if name == "Learn about SDG 2" and not complete:
            if st.button("Complete SDG 2 reading activity", key="mission_sdg2"):
                st.session_state.sdg2_learned = True
                complete_mission(name, 15)
                st.rerun()
        elif name == "Learn about food waste" and not complete:
            with st.expander("Food waste learning activity"):
                st.write("Food waste can occur at home, at school, in markets, and during transport. Before proposing a solution, find out what is being discarded and why. Measuring and observing can help identify a realistic first step.")
                if st.button("I have reviewed the food-waste activity", key="mission_food_waste"):
                    st.session_state.food_waste_learned = True
                    complete_mission(name, 15)
                    st.rerun()
        elif name == "Explore Mexico indicators" and not complete:
            st.caption("Visit Mexico Explorer and use its completion button after reviewing an indicator.")
        elif name == "Complete the Food Systems Challenge" and not complete:
            st.caption("Finish all five rounds in Food Systems Challenge to earn this reward.")
        elif name == "Build a sustainable school" and not complete:
            st.caption("Create a school plan in Build a Sustainable School.")
        elif name == "Create a sustainable community" and not complete:
            st.caption("Create a community plan in Community Builder.")
    st.markdown("### Achievement badges")
    badges = [
        ("🌾", "Food Systems Learner", "Complete the SDG 2 learning activity", "Learn about SDG 2"),
        ("📊", "Data Explorer", "Explore the available Mexico indicators", "Explore Mexico indicators"),
        ("🧠", "Systems Thinker", "Complete all five challenge rounds", "Complete the Food Systems Challenge"),
        ("🏫", "Sustainable School Planner", "Create a school improvement plan", "Build a sustainable school"),
        ("🌱", "Community Builder", "Create a community plan", "Create a sustainable community"),
        ("♻️", "Waste Watcher", "Review the food-waste learning activity", "Learn about food waste")
    ]
    badge_cols = st.columns(3)
    for i,(emoji,title,desc,mission) in enumerate(badges):
        with badge_cols[i%3]:
            earned = mission in st.session_state.missions_completed
            st.markdown(f'<div class="card"><h3>{emoji} {title}</h3><p>{desc}</p><span class="pill">{"UNLOCKED" if earned else "LOCKED"}</span></div>', unsafe_allow_html=True)
    if st.button("Reset learning progress", key="reset_missions"):
        st.session_state.missions_completed = set()
        st.session_state.mission_xp = 0
        st.session_state.sdg2_learned = False
        st.session_state.food_waste_learned = False
        st.rerun()


# ------------------------------------------------------------
# ALL 17 SDGS
# ------------------------------------------------------------
elif page == "All 17 SDGs":
    header("THE 2030 AGENDA", "Explore all 17 Sustainable Development Goals",
           "The goals are interconnected. Progress in one area can support progress in many others.")
    goals = section_rows("All 17 SDGs")
    for start in range(0, len(goals), 4):
        cols = st.columns(4)
        batch = goals.iloc[start:start + 4]
        for column, (_, goal) in zip(cols, batch.iterrows()):
            with column:
                try:
                    goal_number = int(str(goal["Tema"]).split(".", 1)[0])
                    icon_url = f"https://sdgs.un.org/sites/default/files/goals/E_SDG_Icons-{goal_number:02d}.jpg"
                    st.image(icon_url, use_container_width=True)
                except Exception:
                    pass
                st.markdown(f"**{goal['Tema']}**")
                st.write(goal["Informacion"])
                if goal["Enlace"]:
                    st.markdown(f"[Official UN goal page ↗]({goal['Enlace']})")
    st.caption("Goal descriptions and links are loaded from the CSV content database.")

# ------------------------------------------------------------
# 2050 SIMULATOR
# ------------------------------------------------------------
elif page == "2050 Simulator":
    header("INTERACTIVE SIMULATION", "Explore possible futures toward 2050",
           "Use Mexico and Guanajuato as the context for an educational scenario. Adjust the variables and compare possible pathways; results are illustrative, not forecasts.")
    render_section("2050 Simulator", columns=1)
    source_note()
    st.markdown("### Adjust the variables")
    c1, c2 = st.columns(2)
    with c1:
        population = st.slider("Population growth (%)", 0, 60, 20, 1)
        production = st.slider("Improvement in food production (%)", -20, 60, 15, 1)
    with c2:
        consumption = st.slider("Improvement in responsible consumption (%)", 0, 60, 10, 1)
        policies = st.slider("Implementation of sustainable policies (%)", 0, 100, 65, 1)

    pressure = population * .45 - production * .55 - consumption * .20 - policies * .18
    food_index = max(0, min(100, 60 - pressure * .65))
    waste_index = max(0, min(100, consumption * .65 + policies * .35))
    production_index = max(0, min(100, 50 + production * .8))

    st.markdown("### Your scenario results")
    a, b, c = st.columns(3)
    with a:
        metric_card(f"{food_index:.0f}/100", "Illustrative food security index", "Educational indicator")
    with b:
        metric_card(f"{production_index:.0f}/100", "Illustrative production index", "Educational indicator")
    with c:
        metric_card(f"{waste_index:.0f}/100", "Responsible consumption index", "Educational indicator")

    st.markdown("### Compare scenarios")
    scenarios = pd.DataFrame({
        "Scenario": ["Optimistic", "Baseline", "Challenging", "Your scenario"],
        "Food security index": [82, 60, 35, food_index],
        "Production index": [78, 60, 42, production_index],
        "Responsible consumption index": [80, 48, 25, waste_index]
    })
    selected = st.selectbox("Indicator to compare", [
        "Food security index", "Production index", "Responsible consumption index"
    ])
    chart = px.bar(scenarios, x="Scenario", y=selected, color="Scenario",
                   title=f"Illustrative comparison: {selected}", range_y=[0, 100])
    chart.update_layout(yaxis_title="Illustrative index (0–100)", xaxis_title="")
    st.plotly_chart(chart, use_container_width=True)

    if food_index >= 70:
        st.success("Your combination represents a relatively favorable educational scenario.")
    elif food_index >= 45:
        st.info("Your combination represents an intermediate scenario. Sustainable production and policy improvements can influence the result.")
    else:
        st.warning("Your combination represents a scenario with greater challenges. Review how each variable affects the result.")

# ------------------------------------------------------------
# TAKE ACTION
# ------------------------------------------------------------
elif page == "Take Action":
    header("CITIZEN PARTICIPATION", "Your actions can help communities",
           "Explore examples of actions that can support food security and sustainability.")
    photo_strip([
        ("https://images.unsplash.com/photo-1466692476868-aef1dfb1e735?auto=format&fit=crop&w=900&q=85", "Community gardens"),
        ("https://images.unsplash.com/photo-1542838132-92c53300491e?auto=format&fit=crop&w=900&q=85", "Fresh food and consumption"),
        ("https://images.unsplash.com/photo-1511632765486-a01980e01a18?auto=format&fit=crop&w=900&q=85", "Community collaboration")
    ])
    action_records = section_rows("Take Action")
    cols = st.columns(3)
    for index, (_, record) in enumerate(action_records.iterrows()):
        with cols[index % 3]:
            action_text = record["Informacion"]
            practical_detail = TAKE_ACTION_DETAILS.get(record["Tema"])
            if practical_detail and len(action_text) < 180:
                action_text = f"{action_text} {practical_detail}"
            st.markdown(
                f'<div class="card"><h3>{record["Tema"]}</h3>'
                f'<p>{action_text}</p></div>', unsafe_allow_html=True
            )
            if record["Enlace"]:
                st.markdown(f"[{record['Fuente']} ↗]({record['Enlace']})")
            if st.button("Save project", key=f"save_project_{int(record['ID'])}"):
                name = record["Tema"]
                if name not in st.session_state.saved_projects:
                    st.session_state.saved_projects.append(name)
                st.success("Project saved to your User Area.")

    st.info("This is an educational demonstration: it does not process donations or register volunteers. Verify organizations before participating.")

# ------------------------------------------------------------
# FOOD SYSTEMS CHALLENGE
# ------------------------------------------------------------
elif page == "Food Systems Challenge":
    header("LEARN BY PLAYING", "Food Systems Challenge",
           "Make decisions about everyday food-system challenges. Earn points and learn why each choice matters.")

    game_records = section_rows("Food Systems Challenge")
    game_records = game_records[game_records["Tema"].str.startswith("Round ")]
    questions = [
        {
            "topic": "Round 1: Food waste at school",
            "question": "Your school cafeteria has a lot of uneaten food at the end of lunch. What is the best first step?",
            "options": ["Measure what is being wasted and learn why", "Throw everything away without checking", "Order more food every day"],
            "correct": 0
        },
        {
            "topic": "Round 2: Water shortages on farms",
            "question": "A farming community is experiencing water shortages. Which approach can help use water more sustainably?",
            "options": ["Ignore water use", "Explore efficient irrigation and soil-moisture practices", "Use more water at the hottest time of day"],
            "correct": 1
        },
        {
            "topic": "Round 3: Access to nutritious food",
            "question": "A neighborhood has limited access to varied, nutritious food. Which response is most useful?",
            "options": ["Assume everyone can travel elsewhere", "Focus only on advertising snacks", "Work with the community to identify barriers and improve access"],
            "correct": 2
        },
        {
            "topic": "Round 4: Food loss during transport",
            "question": "Fresh produce is being lost before reaching stores. What could help reduce these losses?",
            "options": ["Improve storage, handling, and transport conditions", "Leave produce exposed to heat", "Avoid checking the condition of deliveries"],
            "correct": 0
        },
        {
            "topic": "Round 5: Responsible consumption",
            "question": "You want to reduce food waste at home. Which habit is a good place to start?",
            "options": ["Buy more than you can use", "Plan meals and check what you already have", "Throw away food as soon as it is not perfectly shaped"],
            "correct": 1
        }
    ]

    if not st.session_state.game_finished:
        round_index = st.session_state.game_round
        if round_index < len(questions):
            question = questions[round_index]
            db_record = get_record("Food Systems Challenge", question["topic"])
            st.progress(round_index / len(questions), text=f"Round {round_index + 1} of {len(questions)}")
            st.markdown(
                f'<div class="feature-band"><div class="section-kicker">{question["topic"].split(": ",1)[-1]}</div>'
                f'<h3>{question["question"]}</h3></div>', unsafe_allow_html=True
            )
            answer = st.radio("Choose your answer:", question["options"],
                             key=f"game_answer_{round_index}", index=None)
            if st.button("Submit answer", disabled=answer is None):
                selected_answer = question["options"].index(answer)
                st.session_state.game_answers[round_index] = selected_answer
                if selected_answer == question["correct"]:
                    st.session_state.game_score += 1
                st.session_state.game_round += 1
                if st.session_state.game_round >= len(questions):
                    st.session_state.game_finished = True
                st.rerun()
            if db_record is not None:
                st.caption(f"Learning source: {db_record['Fuente']}")
    else:
        st.progress(1.0, text="Challenge completed")
        st.markdown(
            f'<div class="feature-band"><div class="section-kicker">FINAL SCORE</div>'
            f'<h2>{st.session_state.game_score} / {len(questions)}</h2>'
            f'<p>{"Excellent work! You made thoughtful choices across the food system." if st.session_state.game_score >= 4 else "Good effort! Review the explanations and try again to strengthen your understanding."}</p></div>',
            unsafe_allow_html=True
        )
        challenge_guidance = {
            0: "First identify the problem before choosing a solution: measure what is left, look for patterns, and then decide whether portions, menu planning, or awareness could help.",
            1: "Look for a solution that uses water more efficiently while still supporting crops. Efficient irrigation and monitoring soil moisture are more useful than simply using more water.",
            2: "Start by listening to the neighborhood. Identify whether the main barriers are distance, affordability, availability, or transport, then choose a response that addresses those barriers.",
            3: "Follow the food along the supply chain. Better storage, careful handling, and suitable transport conditions can help prevent produce from being lost before it reaches stores.",
            4: "Plan before buying: check what food is already available, decide what meals are needed, and store items appropriately to avoid unnecessary waste."
        }
        for index, question in enumerate(questions):
            db_record = get_record("Food Systems Challenge", question["topic"])
            selected_answer = st.session_state.game_answers.get(index, -1)
            st.markdown(f"**{index + 1}. {question['topic'].split(': ',1)[-1]}**")
            if selected_answer == question["correct"]:
                st.success(f"Correct: {question['options'][question['correct']]}")
            else:
                chosen = question["options"][selected_answer] if selected_answer >= 0 else "No answer recorded"
                why_not = {
                    0: "Choosing a solution before measuring does not reveal which foods are wasted or why. Ordering more food could even increase the amount left over.",
                    1: "Ignoring water use or watering during the hottest part of the day does not address scarcity and can increase avoidable water loss.",
                    2: "Assuming everyone can travel elsewhere overlooks barriers such as distance, prices, transport, and availability. Advertising snacks does not solve access to nutritious food.",
                    3: "Leaving produce exposed or skipping delivery checks does not protect it from damage or spoilage during transport.",
                    4: "Buying more than needed increases the chance food will go unused, and appearance alone does not determine whether food is safe or usable."
                }
                st.warning(f"Your selection: {chosen}")
                st.write(f"**Why that is not the best option:** {why_not[index]}")
                st.success(f"**Better answer:** {question['options'][question['correct']]}")
                st.markdown("**How to reach the correct answer**")
                st.write(challenge_guidance[index])
            if db_record is not None:
                st.markdown("**Why this is the best response**")
                st.write(db_record["Informacion"])
                if db_record["Enlace"]:
                    st.markdown(f"[{db_record['Fuente']} ↗]({db_record['Enlace']})")
        if st.button("Play again"):
            st.session_state.game_round = 0
            st.session_state.game_score = 0
            st.session_state.game_answers = {}
            st.session_state.game_finished = False
            st.rerun()

    intro_game = get_record("Food Systems Challenge", "Game introduction")
    if intro_game is not None:
        st.caption(intro_game["Informacion"])

# ------------------------------------------------------------
# USER AREA
# ------------------------------------------------------------
elif page == "User Area":
    header("YOUR SPACE", "User Area", "Review the projects you have saved.")
    st.subheader("Saved projects")
    if st.session_state.saved_projects:
        for project in st.session_state.saved_projects:
            st.markdown(f"- {project}")
        if st.button("Clear saved projects"):
            st.session_state.saved_projects = []
            st.rerun()
    else:
        st.write("You have not saved any projects yet. Visit Take Action to explore examples.")


# ------------------------------------------------------------
# RESOURCES
# ------------------------------------------------------------
elif page == "Resources":
    header("LIBRARY", "Reliable resources and sources",
           "Explore institutions and materials to learn more about SDG 2 and food security.")
    resources = section_rows("Resources")
    for index, (_, record) in enumerate(resources.iterrows()):
        st.markdown(
            f'<div class="card"><h3>{record["Tema"]}</h3>'
            f'<p>{record["Informacion"]}</p></div>', unsafe_allow_html=True
        )
        if record["Enlace"]:
            st.markdown(f"[{record['Fuente']} ↗]({record['Enlace']})")
        st.write("")

# ------------------------------------------------------------
# FOOTER
# ------------------------------------------------------------
footer = get_record("General / Footer", "Educational disclaimer")
st.markdown("---")
st.markdown(
    '<div class="footer-panel"><div class="section-kicker">SDG 2 · ZERO HUNGER</div>'
    '<h3>A fairer future is built together.</h3>'
    '<p>Educational platform · Mexico · 2030 Agenda</p>'
    '<p style="font-size:.82rem;opacity:.82">Informational content. Consult institutional sources for the methodology, date, and scope of each indicator. Simulations are illustrative and are not predictions.</p></div>',
    unsafe_allow_html=True
)
if footer is not None:
    st.caption(footer["Informacion"])
    if footer["Enlace"]:
        st.caption(f"General source: {footer['Fuente']} · {footer['Enlace']}")
st.caption(f"Content loaded from {DATABASE_FILE.name} · {len(DATABASE)} records.")