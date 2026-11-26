import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ------------------------------------------------------------
# PAGE CONFIGURATION AND DATABASE
# ------------------------------------------------------------
st.set_page_config(
    page_title="Feed the Future | Mexico & Guanajuato",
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
</style>
""", unsafe_allow_html=True)

for key, default in {
    "saved_projects": [], "game_round": 0, "game_score": 0,
    "game_answers": {}, "game_finished": False,
    "community_missions": [], "school_upgrades": [],
    "completed_missions": [], "xp_points": 0
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

def navigate_to(page_name):
    """Update the sidebar radio value through a button callback."""
    st.session_state["page_choice"] = page_name


def reset_widget_selection(widget_key):
    """Clear a widget value safely from its button callback."""
    st.session_state[widget_key] = []


PAGES = [
    "Home", "SDG 2: Zero Hunger", "All 17 SDGs", "2050 Simulator",
    "Take Action", "Food Systems Challenge", "Community Builder",
    "Sustainable School", "Mexico Explorer", "Missions & Achievements",
    "User Area", "Resources"
]

with st.sidebar:
    st.markdown("## 🌾 FEED THE FUTURE")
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


def community_scene_svg(garden=False, market=False, clean=False):
    """Responsive SVG scene that changes with the user's choices."""
    garden_scene = """
      <rect x="92" y="250" width="170" height="42" rx="8" fill="#8A6845"/>
      <path d="M110 250 Q120 210 130 250 M150 250 Q160 205 170 250 M190 250 Q200 212 210 250"
            stroke="#477A42" stroke-width="8" fill="none" stroke-linecap="round"/>
      <circle cx="130" cy="226" r="10" fill="#D97822"/><circle cx="170" cy="220" r="10" fill="#D97822"/>
      <circle cx="210" cy="228" r="10" fill="#D97822"/>
    """ if garden else """
      <rect x="92" y="250" width="170" height="42" rx="8" fill="#B8A98E"/>
      <text x="177" y="276" text-anchor="middle" font-size="13" fill="#fff">Open community space</text>
    """
    market_scene = """
      <rect x="620" y="190" width="170" height="105" rx="8" fill="#F2B84B"/>
      <path d="M605 195 L705 145 L805 195 Z" fill="#D97822"/>
      <rect x="646" y="220" width="28" height="28" rx="4" fill="#76945A"/>
      <rect x="686" y="220" width="28" height="28" rx="4" fill="#76945A"/>
      <rect x="726" y="220" width="28" height="28" rx="4" fill="#76945A"/>
      <text x="705" y="282" text-anchor="middle" font-size="13" fill="#26332B">Local food market</text>
    """ if market else """
      <rect x="620" y="205" width="170" height="90" rx="8" fill="#D9D2C4"/>
      <text x="705" y="254" text-anchor="middle" font-size="13" fill="#66736A">Local market</text>
    """
    clean_scene = """
      <circle cx="520" cy="245" r="28" fill="#76945A"/>
      <path d="M520 220 L520 270 M495 245 L545 245" stroke="#fff" stroke-width="5" stroke-linecap="round"/>
      <text x="520" y="292" text-anchor="middle" font-size="12" fill="#26332B">Less food waste</text>
    """ if clean else ""
    return f"""
    <svg viewBox="0 0 900 360" width="100%" role="img" aria-label="Interactive illustration of a community food system">
      <defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stop-color="#DDEAD7"/><stop offset="1" stop-color="#F3EBDD"/>
      </linearGradient></defs>
      <rect width="900" height="360" rx="24" fill="url(#sky)"/>
      <circle cx="770" cy="65" r="30" fill="#F2B84B"/>
      <path d="M0 292 Q180 245 350 290 T700 282 T900 290 L900 360 L0 360Z" fill="#9DB786"/>
      <rect x="320" y="180" width="115" height="112" rx="7" fill="#D9A66C"/>
      <path d="M305 185 L377 130 L450 185Z" fill="#405B35"/>
      <rect x="350" y="220" width="28" height="72" fill="#8A6845"/>
      <rect x="390" y="205" width="28" height="28" fill="#F3EBDD"/>
      <rect x="470" y="210" width="95" height="82" rx="6" fill="#76945A"/>
      <path d="M458 214 L517 170 L577 214Z" fill="#405B35"/>
      <rect x="495" y="238" width="22" height="25" fill="#F3EBDD"/>
      {garden_scene}{market_scene}{clean_scene}
      <path d="M0 300 H900" stroke="#fff" stroke-width="5" opacity=".65"/>
      <text x="34" y="42" font-size="18" font-weight="700" fill="#26332B">YOUR COMMUNITY, YOUR DECISIONS</text>
      <text x="34" y="66" font-size="12" fill="#435047">Choose actions below to see the food system change</text>
    </svg>
    """

def school_scene_svg(garden=False, compost=False, water=False, solar=False):
    garden_scene = '<rect x="85" y="245" width="180" height="38" rx="7" fill="#8A6845"/><path d="M105 245 Q115 205 125 245 M155 245 Q165 205 175 245 M205 245 Q215 205 225 245" stroke="#477A42" stroke-width="8" fill="none"/>' if garden else ""
    compost_scene = '<rect x="690" y="235" width="65" height="58" rx="7" fill="#8A6845"/><path d="M700 235 L745 235 L738 220 L707 220Z" fill="#405B35"/><text x="722" y="310" text-anchor="middle" font-size="12" fill="#26332B">Compost</text>' if compost else ""
    water_scene = '<rect x="580" y="115" width="48" height="58" rx="8" fill="#73B7C8"/><path d="M604 173 V205 H630" stroke="#39899D" stroke-width="5" fill="none"/><text x="604" y="100" text-anchor="middle" font-size="12" fill="#26332B">Rainwater</text>' if water else ""
    solar_scene = '<g fill="#315A78" stroke="#fff" stroke-width="2"><path d="M355 115 L410 115 L400 137 L345 137Z"/><path d="M415 115 L470 115 L460 137 L405 137Z"/></g>' if solar else ""
    return f"""
    <svg viewBox="0 0 900 360" width="100%" role="img" aria-label="School sustainability builder illustration">
      <rect width="900" height="360" rx="24" fill="#E5EFDF"/>
      <circle cx="790" cy="60" r="28" fill="#F2B84B"/>
      <path d="M0 290 Q220 260 450 290 T900 285 L900 360 L0 360Z" fill="#9DB786"/>
      <rect x="285" y="150" width="330" height="145" rx="10" fill="#F3EBDD" stroke="#405B35" stroke-width="4"/>
      <path d="M260 155 L450 70 L640 155Z" fill="#405B35"/>
      {solar_scene}
      <rect x="420" y="220" width="60" height="75" fill="#8A6845"/>
      <g fill="#8FC3D0"><rect x="320" y="185" width="48" height="38" rx="4"/><rect x="532" y="185" width="48" height="38" rx="4"/></g>
      <text x="450" y="178" text-anchor="middle" font-size="18" font-weight="700" fill="#26332B">OUR SCHOOL</text>
      {garden_scene}{compost_scene}{water_scene}
      <text x="34" y="42" font-size="18" font-weight="700" fill="#26332B">BUILD A MORE SUSTAINABLE SCHOOL</text>
      <text x="34" y="66" font-size="12" fill="#435047">Every upgrade changes the campus and its impact score</text>
    </svg>
    """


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

    st.markdown("---")
    st.subheader("See how community action can change a food system")
    st.write("Select practical improvements and watch the community illustration respond.")
    h1, h2, h3 = st.columns(3)
    with h1:
        home_garden = st.checkbox("Add a community garden", key="home_scene_garden")
    with h2:
        home_market = st.checkbox("Improve the local food market", key="home_scene_market")
    with h3:
        home_clean = st.checkbox("Reduce food waste", key="home_scene_waste")
    st.markdown(community_scene_svg(home_garden, home_market, home_clean), unsafe_allow_html=True)
    completed_home_actions = sum([home_garden, home_market, home_clean])
    st.progress(completed_home_actions / 3, text=f"{completed_home_actions} of 3 community improvements explored")
    st.caption("This is an educational illustration. It represents possible actions, not measured changes in a real community.")

    st.subheader("Related Sustainable Development Goals")
    related = section_rows("Home")
    related = related[related["Tema"].str.startswith("Related goal:")]
    render_section("Home", columns=2, show_sources=True) if False else None
    for _, record in related.iterrows():
        with st.expander(record["Tema"]):
            st.write(record["Informacion"])
            if record["Enlace"]:
                st.markdown(f"[{record['Fuente']} ↗]({record['Enlace']})")

    # Our team's video is placed at the very bottom of the Home page.
    st.markdown("---")
    st.subheader("Our project video")
    st.video("https://www.youtube.com/watch?v=xFtQQ0PsWH4")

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
        st.markdown("### Comparison: Mexico and Guanajuato (2022–2024)")
        comparison = pd.DataFrame({
            "Year": [2022, 2022, 2024, 2024],
            "Geographic level": ["Mexico", "Guanajuato", "Mexico", "Guanajuato"],
            "Population with deprivation (%)": [18.2, 18.3, 14.4, 16.9]
        })
        fig = px.bar(
            comparison, x="Year", y="Population with deprivation (%)",
            color="Geographic level", barmode="group", text="Population with deprivation (%)",
            title="Population with deprivation in access to nutritious and quality food"
        )
        fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig.update_layout(
            xaxis_title="", yaxis_title="Population (%)", yaxis_range=[0, 23],
            plot_bgcolor="white", paper_bgcolor="white", legend_title_text="Geographic level"
        )
        st.plotly_chart(fig, use_container_width=True)
        st.caption("Sources: CONEVAL (2022) and INEGI (2024). Estimates refer to the same multidimensional poverty indicator; consult the linked reports for methodology notes.")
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
            if practical_detail:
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
                st.warning(f"Correct answer: {question['options'][question['correct']]}")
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
# COMMUNITY BUILDER: BUDGET-BASED FOOD SECURITY GAME
# ------------------------------------------------------------
elif page == "Community Builder":
    header("INTERACTIVE GAME", "Build a stronger food system",
           "You are helping a community of 500 people. Choose improvements, manage a limited budget, and see how your decisions could affect food access.")
    st.info("All costs and impact points in this game are fictional learning values. They are not real project budgets or scientific predictions.")

    community_projects = {
        "Community garden": {"cost": 15000, "availability": 12, "access": 3, "waste": 2, "description": "Grow some fresh food locally and create opportunities for community participation."},
        "Support local farmers": {"cost": 25000, "availability": 15, "access": 4, "waste": 1, "description": "Support local production and strengthen connections between growers and nearby buyers."},
        "Improve food transportation": {"cost": 20000, "availability": 4, "access": 12, "waste": 5, "description": "Help food reach markets and neighborhoods more reliably."},
        "Food storage center": {"cost": 30000, "availability": 5, "access": 4, "waste": 14, "description": "Improve storage so more food can remain usable before distribution."},
        "Food donation network": {"cost": 10000, "availability": 2, "access": 10, "waste": 9, "description": "Connect safe surplus food with organizations that can distribute it responsibly."},
        "Nutrition education": {"cost": 8000, "availability": 1, "access": 5, "waste": 6, "description": "Share practical information about food planning, nutrition, and reducing waste."}
    }
    budget = 100000
    selected_projects = st.multiselect("Choose the projects your community will fund",
                                       list(community_projects.keys()), key="community_builder_projects")
    spent = sum(community_projects[item]["cost"] for item in selected_projects)
    remaining = budget - spent
    st.markdown(community_scene_svg(
        "Community garden" in selected_projects,
        any(item in selected_projects for item in ["Improve food transportation", "Support local farmers"]),
        any(item in selected_projects for item in ["Food storage center", "Food donation network"])
    ), unsafe_allow_html=True)

    m1, m2, m3 = st.columns(3)
    with m1:
        metric_card("$100,000", "Starting budget", "Fictional game budget")
    with m2:
        metric_card(f"${spent:,.0f}", "Budget used", f"{len(selected_projects)} projects selected")
    with m3:
        metric_card(f"${remaining:,.0f}", "Budget remaining", "Must not fall below zero")
    st.progress(min(spent / budget, 1.0), text=f"{spent / budget:.0%} of the budget allocated")

    if remaining < 0:
        st.error("You are over budget. Remove or replace projects until your plan fits the $100,000 limit.")
    else:
        availability_gain = sum(community_projects[item]["availability"] for item in selected_projects)
        access_gain = sum(community_projects[item]["access"] for item in selected_projects)
        waste_reduction = sum(community_projects[item]["waste"] for item in selected_projects)
        score = min(100, round(40 + availability_gain * 0.65 + access_gain * 0.55 + waste_reduction * 0.45))
        st.subheader("Your community impact")
        x1, x2, x3 = st.columns(3)
        with x1:
            st.metric("Food availability improvement", f"+{availability_gain} points")
        with x2:
            st.metric("Food access improvement", f"+{access_gain} points")
        with x3:
            st.metric("Food waste reduction", f"-{waste_reduction} points")
        st.metric("Community plan score", f"{score}/100")
        st.progress(score / 100, text="Illustrative planning score")
        if not selected_projects:
            st.info("Choose at least one project to see how your plan could work.")
        elif score >= 75:
            st.success("Your plan balances several parts of the food system. Review whether the projects can be maintained over time.")
        else:
            st.warning("Your plan is a starting point. Consider how to balance food availability, access, and waste reduction.")
        with st.expander("Review project details and costs"):
            for item in selected_projects:
                details = community_projects[item]
                st.markdown(f"**{item} — ${details['cost']:,.0f}**")
                st.write(details["description"])
    st.button("Reset community plan", on_click=reset_widget_selection,
              args=("community_builder_projects",))


# ------------------------------------------------------------
# SUSTAINABLE SCHOOL BUILDER
# ------------------------------------------------------------
elif page == "Sustainable School":
    header("DESIGN CHALLENGE", "Build a sustainable school",
           "Start with a regular school campus. Choose upgrades that support food, water, and resource sustainability.")
    st.info("This is a fictional design exercise. Costs and points are game values, not construction estimates.")
    upgrades = {
        "School food garden": {"cost": 12000, "points": 20, "field": "garden", "detail": "A garden can be used for learning about growing food, plant care, and local production."},
        "Composting area": {"cost": 7000, "points": 15, "field": "compost", "detail": "A supervised composting project can teach how suitable organic leftovers may be returned to the soil."},
        "Rainwater collection": {"cost": 10000, "points": 18, "field": "water", "detail": "A collection system can demonstrate water conservation, subject to local rules and safe maintenance."},
        "Solar panels": {"cost": 18000, "points": 20, "field": "solar", "detail": "Solar panels can introduce renewable energy and energy-use planning."},
        "Food donation partnership": {"cost": 5000, "points": 12, "field": "donation", "detail": "A school can coordinate with a verified organization to understand what safe, appropriate support is needed."},
        "Food waste monitoring": {"cost": 3000, "points": 15, "field": "monitor", "detail": "A school team can measure uneaten food in aggregate, without collecting personal information, and suggest improvements."}
    }
    school_budget = 50000
    selected_upgrades = st.multiselect("Select the upgrades for your school",
                                       list(upgrades.keys()), key="school_builder_upgrades")
    school_spent = sum(upgrades[item]["cost"] for item in selected_upgrades)
    school_remaining = school_budget - school_spent
    fields = {upgrades[item]["field"] for item in selected_upgrades}
    st.markdown(school_scene_svg(
        garden="garden" in fields, compost="compost" in fields,
        water="water" in fields, solar="solar" in fields
    ), unsafe_allow_html=True)

    a, b, c = st.columns(3)
    with a:
        metric_card("$50,000", "School budget", "Fictional design budget")
    with b:
        metric_card(f"${school_spent:,.0f}", "Investment", f"{len(selected_upgrades)} upgrades")
    with c:
        metric_card(f"${school_remaining:,.0f}", "Remaining", "Available budget")
    if school_remaining < 0:
        st.error("Your school is over budget. Remove an upgrade to continue.")
    else:
        school_score = min(100, sum(upgrades[item]["points"] for item in selected_upgrades))
        st.metric("Sustainable school score", f"{school_score}/100")
        st.progress(school_score / 100)
        if not selected_upgrades:
            st.info("Choose an upgrade to begin designing your school.")
        for item in selected_upgrades:
            st.markdown(f"**{item} — ${upgrades[item]['cost']:,.0f}**")
            st.write(upgrades[item]["detail"])
        if school_score >= 70:
            st.success("Your campus plan includes several complementary sustainability improvements.")
        elif selected_upgrades:
            st.info("Good start. Consider combining food, water, and resource-management improvements.")
    st.button("Reset school design", on_click=reset_widget_selection,
              args=("school_builder_upgrades",))


# ------------------------------------------------------------
# MEXICO AND GUANAJUATO DATA EXPLORER
# ------------------------------------------------------------
elif page == "Mexico Explorer":
    header("REGIONAL DATA EXPLORER", "Explore the evidence",
           "Switch between the national and Guanajuato perspectives. Only information available in the project's database is displayed.")
    region = st.radio("Choose the geographic perspective", ["Mexico", "Guanajuato"], horizontal=True)
    all_home = section_rows("Home")
    all_data = section_rows("SDG 2: Zero Hunger / Data & Charts")
    combined = pd.concat([all_home, all_data], ignore_index=True).drop_duplicates(subset=["ID"])
    term = region.casefold()
    relevant = combined[combined.apply(
        lambda row: term in " ".join([
            str(row.get("Tema", "")), str(row.get("Informacion", "")),
            str(row.get("Fuente", ""))
        ]).casefold(), axis=1)]
    st.markdown(f"### {region}: available project records")
    if relevant.empty:
        st.warning("There are no records explicitly tagged for this geographic perspective in the current database.")
    else:
        for _, record in relevant.iterrows():
            render_record(record, True, "card")
    st.caption("This explorer filters the project's existing sourced records. It does not estimate missing values or represent every state on a geographic map.")
    st.markdown("### Compare the available indicators")
    st.write("For a broader comparison of the national and state figures already included in the project, open **SDG 2 → Data & Charts**.")


# ------------------------------------------------------------
# MISSIONS AND ACHIEVEMENTS
# ------------------------------------------------------------
elif page == "Missions & Achievements":
    header("LEARN THROUGH ACTION", "Missions & achievements",
           "Complete activities across the platform to earn experience points and track your learning progress.")
    missions = [
        ("Explore SDG 2", "Read the SDG 2 overview and learn the meaning of food security.", 20),
        ("Test a future scenario", "Use the 2050 Simulator and compare at least two scenarios.", 20),
        ("Plan a community", "Select projects in the Community Builder and stay within budget.", 30),
        ("Design a sustainable school", "Choose at least two school upgrades within budget.", 30),
        ("Take practical action", "Explore a Take Action idea and save a project.", 20),
        ("Complete the food challenge", "Finish all five rounds of the Food Systems Challenge.", 30)
    ]
    completed = set(st.session_state.completed_missions)
    for title, description, xp in missions:
        done = title in completed
        col1, col2 = st.columns([5, 1])
        with col1:
            st.markdown(f"**{'✓ ' if done else ''}{title}**")
            st.caption(description)
        with col2:
            st.caption(f"{xp} XP")
        if not done and st.button("Mark mission complete", key=f"mission_{title}"):
            st.session_state.completed_missions.append(title)
            st.session_state.xp_points += xp
            st.rerun()
        elif done:
            st.success("Completed")
        st.divider()
    total_xp = sum(item[2] for item in missions)
    st.metric("Experience points", f"{st.session_state.xp_points} / {total_xp} XP")
    st.progress(min(st.session_state.xp_points / total_xp, 1.0))
    if st.session_state.xp_points >= 120:
        st.balloons()
        st.success("Achievement unlocked: Food Systems Explorer")
    elif st.session_state.xp_points >= 50:
        st.success("Achievement unlocked: Curious Learner")
    else:
        st.info("Keep exploring the platform to unlock your first achievement.")
    if st.button("Reset mission progress"):
        st.session_state.completed_missions = []
        st.session_state.xp_points = 0
        st.rerun()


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