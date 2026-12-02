from __future__ import annotations

import ast
import html
import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st
from recommender import TEDTalkRecommender
from auth_store import (initialize_db, register, authenticate, load_user_data, save_rating, set_saved, save_interests, dataset_user_for_account, record_watch_click, load_watch_history, clear_watch_history)

st.set_page_config(page_title="TED | Discover ideas", page_icon="🔴", layout="wide")

# ----------------------- Account authentication -----------------------------
initialize_db()
if "authenticated_user" not in st.session_state:
    st.session_state.authenticated_user = None

if not st.session_state.authenticated_user:
    st.markdown("<h1 style='text-align:center'>🔴 TED Talks</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center'>Sign in to your personal TED Talks space</p>", unsafe_allow_html=True)
    login_tab, register_tab = st.tabs(["Login", "Register"])
    with login_tab:
        with st.form("login_form"):
            login_name = st.text_input("Username", key="login_username")
            login_password = st.text_input("Password", type="password", key="login_password")
            login_submit = st.form_submit_button("Login", type="primary", use_container_width=True)
        if login_submit:
            if authenticate(login_name, login_password):
                st.session_state.authenticated_user = login_name.strip()
                st.session_state.account_loaded = False
                st.rerun()
            else:
                st.error("Incorrect username or password.")
    with register_tab:
        with st.form("register_form"):
            new_name = st.text_input("Choose a username", key="register_username")
            new_password = st.text_input("Create a password", type="password", key="register_password")
            confirm_password = st.text_input("Confirm password", type="password", key="confirm_password")
            st.caption("Create your own private account. Your ratings, interests and saved Library talks will be kept separate from other users.")
            register_submit = st.form_submit_button("Create account", type="primary", use_container_width=True)
        if register_submit:
            if new_password != confirm_password:
                st.error("Passwords do not match.")
            else:
                try:
                    register(new_name, new_password, None)
                    st.success("Account created. Please log in with your new credentials.")
                except ValueError as exc:
                    st.error(str(exc))
    st.info("Each account has its own ratings, interests and Library. Your password is stored as a secure hash.")
    st.stop()

current_user = st.session_state.authenticated_user
current_dataset_user = dataset_user_for_account(current_user)

# Speaker follows live in a separate SQLite file so the existing authentication
# database and its account/profile mappings are never altered.
FOLLOW_DB = Path(__file__).resolve().parent / "speaker_follows.db"

def initialize_follow_store():
    with sqlite3.connect(FOLLOW_DB) as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS speaker_follows (
            username TEXT NOT NULL,
            speaker TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (username, speaker)
        )""")

def get_followed_speakers(username):
    with sqlite3.connect(FOLLOW_DB) as conn:
        rows = conn.execute(
            "SELECT speaker FROM speaker_follows WHERE username = ? ORDER BY speaker COLLATE NOCASE",
            (username,),
        ).fetchall()
    return [row[0] for row in rows]

def set_speaker_follow(username, speaker, follow):
    with sqlite3.connect(FOLLOW_DB) as conn:
        if follow:
            conn.execute(
                "INSERT OR IGNORE INTO speaker_follows (username, speaker) VALUES (?, ?)",
                (username, speaker),
            )
        else:
            conn.execute(
                "DELETE FROM speaker_follows WHERE username = ? AND speaker = ?",
                (username, speaker),
            )

def toggle_speaker_follow(speaker):
    followed = set(get_followed_speakers(current_user))
    set_speaker_follow(current_user, speaker, speaker not in followed)

initialize_follow_store()
if not st.session_state.get("account_loaded", False):
    account_ratings, account_saved, account_interests = load_user_data(current_user)
    st.session_state.ratings = account_ratings
    st.session_state.saved = account_saved
    st.session_state.interests = account_interests
    # Clear per-talk widget values from any previous account in this browser session.
    for widget_key in list(st.session_state.keys()):
        if str(widget_key).startswith(("home_rate_", "home_rate_save_")):
            st.session_state.pop(widget_key, None)
    st.session_state.account_loaded = True


# ---------------------------- Session state ---------------------------------
for key, default in {
    "page": "Home", "theme": "Light", "saved": [], "ratings": {},
    "active_topic": "All", "active_speaker": None, "search_text": "",
}.items():
    st.session_state.setdefault(key, default)

# ---------------------------- Theme -----------------------------------------
dark = st.session_state.theme == "Dark"
theme = {
    "bg": "#111318" if dark else "#F3F5F9",
    "panel": "#1B1E25" if dark else "#FFFFFF",
    "panel2": "#242832" if dark else "#E9EDF4",
    "text": "#F4F5F7" if dark else "#16191F",
    "muted": "#A0A7B2" if dark else "#707784",
    "line": "#303640" if dark else "#E2E6ED",
    "red": "#E62B2B",
    "chip": "#272C35" if dark else "#FFFFFF",
    "active": "#E62B2B",
    "shadow": "0 5px 18px rgba(15,25,40,.10)",
}
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
:root{{--bg:{theme['bg']};--panel:{theme['panel']};--panel2:{theme['panel2']};--text:{theme['text']};--muted:{theme['muted']};--line:{theme['line']};--red:{theme['red']};--chip:{theme['chip']};--shadow:{theme['shadow']};}}
html,body,[class*="css"]{{font-family:'DM Sans',sans-serif;}}
.stApp{{background:var(--bg);color:var(--text);}}
/* Keep Streamlit's top chrome in the layout instead of collapsing it. */
[data-testid="stHeader"]{{background:var(--bg);height:3.5rem !important;min-height:3.5rem !important;position:relative !important;z-index:1000 !important;}} 
[data-testid="stToolbar"]{{top:0 !important;right:.75rem !important;}} 
[data-testid="stMainBlockContainer"]{{padding-top:1rem !important;}}
.block-container{{max-width:1900px;padding:1rem 1.25rem 2rem !important;margin-top:0 !important;}}
h1,h2,h3,h4,p,label{{color:var(--text);}}
[data-testid="stSidebar"]{{background:var(--panel);border-right:1px solid var(--line);}}
[data-testid="stSidebar"]>div{{padding:1rem .8rem .9rem;}}
.brand{{font-size:1.55rem;font-weight:800;letter-spacing:-.07em;color:var(--text);padding:.35rem .5rem .1rem;}}
.brand span{{color:var(--red);}}
.brand-sub{{font-size:.57rem;letter-spacing:.18em;color:var(--muted);text-transform:uppercase;padding-left:.55rem;margin-bottom:1.4rem;}}
.side-label{{font-size:.65rem;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:var(--muted);padding:.9rem .55rem .4rem;}}
.side-foot{{font-size:.68rem;line-height:1.5;color:var(--muted);border-top:1px solid var(--line);padding:.9rem .55rem;margin-top:1rem;}}
.topbrand{{font-size:1.3rem;font-weight:800;letter-spacing:-.06em;white-space:nowrap;line-height:2.8rem;min-height:2.8rem;overflow:visible;display:flex;align-items:center;}}
.topbrand span{{color:var(--red);}}
.topline{{border-bottom:1px solid var(--line);padding-bottom:.65rem;margin-bottom:.75rem;min-height:2.8rem;}}
div[data-testid="stTextInput"] input{{border-radius:22px!important;background:var(--panel)!important;border:1px solid var(--line)!important;color:var(--text)!important;}}
div[data-testid="stButton"] > button{{
  border-radius:22px !important; border:1px solid var(--line) !important;
  background:var(--panel2) !important; color:var(--text) !important;
  -webkit-text-fill-color:var(--text) !important; font-weight:700 !important;
  min-height:2.1rem; padding:.25rem .65rem; opacity:1 !important;
}}
div[data-testid="stButton"] > button *{{
  color:var(--text) !important; -webkit-text-fill-color:var(--text) !important;
  opacity:1 !important;
}}
div[data-testid="stButton"] > button:hover{{
  border-color:var(--red) !important; color:var(--red) !important;
  -webkit-text-fill-color:var(--red) !important;
}}
div[data-testid="stButton"] > button:hover *{{
  color:var(--red) !important; -webkit-text-fill-color:var(--red) !important;
}}
button[kind="primary"]{{background:var(--red)!important;color:#fff!important;border-color:var(--red)!important;}}
.topic-active div.stButton>button{{background:var(--red)!important;color:#fff!important;border-color:var(--red)!important;}}
.topic-row [data-testid="column"]{{padding:0 .12rem;}}
/* Speaker avatar buttons: target Streamlit's keyed wrapper directly. */
div[class*="st-key-speaker_avatar_"] [data-testid="stButton"]{{
  display:flex!important;justify-content:center!important;width:100%!important;
}}
div[class*="st-key-speaker_avatar_"] [data-testid="stButton"] button,
div[class*="st-key-speaker_avatar_"] button{{
  box-sizing:border-box!important;width:42px!important;min-width:42px!important;
  max-width:42px!important;height:42px!important;min-height:42px!important;
  padding:0!important;margin:0 auto!important;border-radius:50%!important;
  background:linear-gradient(145deg,#dce6f4,#f4d6d6)!important;
  color:#252b35!important;-webkit-text-fill-color:#252b35!important;
  border:2px solid var(--panel)!important;
  box-shadow:0 0 0 1px var(--line)!important;
  font-size:.72rem!important;font-weight:800!important;line-height:1!important;
  display:flex!important;align-items:center!important;justify-content:center!important;
}}
div[class*="st-key-speaker_avatar_"] button:hover{{
  background:linear-gradient(145deg,#f4d6d6,#dce6f4)!important;
  color:#252b35!important;-webkit-text-fill-color:#252b35!important;
  border-color:var(--red)!important;transform:translateY(-1px)!important;
}}
div[class*="st-key-speaker_avatar_"] button p{{
  color:#252b35!important;-webkit-text-fill-color:#252b35!important;
  margin:0!important;padding:0!important;line-height:1!important;
}}
div[class*="st-key-speaker_avatar_"] button:focus-visible{{
  outline:2px solid var(--red)!important;outline-offset:3px!important;
}}
.avatar-name{{text-align:center;font-size:.57rem;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin-top:.25rem;}}
.speaker-active .avatar-name{{color:var(--red);font-weight:800;}}
.section-heading{{font-size:1.05rem;font-weight:800;letter-spacing:-.035em;margin:.8rem 0 .55rem;}}
.talk-card{{background:var(--panel);border:1px solid var(--line);border-radius:13px;overflow:hidden;box-shadow:var(--shadow);transition:transform .15s ease,border-color .15s ease;}}
.talk-card:hover{{transform:translateY(-3px);border-color:var(--red);}}
.thumb{{height:132px;position:relative;overflow:hidden;padding:.7rem .8rem;display:flex;flex-direction:column;justify-content:space-between;color:#fff;background:linear-gradient(135deg,#17233c,#496b9b);}}
.thumb:before{{content:"";position:absolute;width:170px;height:170px;border:1px solid rgba(255,255,255,.45);border-radius:50%;right:-35px;top:-90px;box-shadow:0 0 0 18px rgba(255,255,255,.08),0 0 0 38px rgba(255,255,255,.05);}}
.thumb:after{{content:"";position:absolute;width:90px;height:90px;border-radius:50%;background:rgba(255,255,255,.12);right:18%;bottom:-60px;}}
.thumb-label{{position:relative;z-index:1;align-self:flex-start;background:rgba(255,255,255,.92);color:#20242c;border-radius:20px;padding:3px 8px;font-size:.57rem;font-weight:700;max-width:85%;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}}
.thumb-title{{position:relative;z-index:1;font-size:1rem;font-weight:800;line-height:1.12;letter-spacing:-.035em;max-width:88%;text-shadow:0 1px 6px rgba(0,0,0,.2);}}
.thumb-duration{{position:absolute;z-index:2;right:8px;bottom:8px;background:rgba(0,0,0,.72);color:#fff;border-radius:5px;padding:2px 5px;font-size:.58rem;}}
.card-info{{padding:.65rem .7rem .7rem;}}
.card-speaker{{font-size:.65rem;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin-bottom:.25rem;}}
.card-title{{font-size:.82rem;font-weight:800;line-height:1.25;min-height:2.1rem;color:var(--text);}}
.card-tags{{font-size:.59rem;color:var(--muted);margin-top:.35rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}}
.card-actions{{display:flex;align-items:center;justify-content:space-between;margin-top:.45rem;}}
.note{{font-size:.7rem;color:var(--muted);background:var(--panel);border:1px solid var(--line);border-radius:9px;padding:.55rem .7rem;}}
hr{{border-color:var(--line);}}
[data-testid="stSelectbox"] div[data-baseweb="select"],[data-testid="stMultiSelect"] div[data-baseweb="select"]{{background:var(--panel);}}
/* Theme toggle: its own header column prevents overlap with search/profile. */
.st-key-theme_mode_toggle button,
.st-key-theme_mode_toggle button:focus,
.st-key-theme_mode_toggle button:active {{
  box-sizing:border-box !important;
  width:100% !important;
  min-width:150px !important;
  min-height:2.65rem !important;
  padding:.45rem .85rem !important;
  background:{'#F1F3F7' if dark else '#202631'} !important;
  color:{'#171A20' if dark else '#FFFFFF'} !important;
  -webkit-text-fill-color:{'#171A20' if dark else '#FFFFFF'} !important;
  border:1px solid {'#D5DAE3' if dark else '#202631'} !important;
  border-radius:12px !important;
  opacity:1 !important;
  visibility:visible !important;
  font-size:.86rem !important;
  font-weight:800 !important;
  white-space:nowrap !important;
  box-shadow:0 2px 7px rgba(0,0,0,.14) !important;
  transition:background .15s ease,border-color .15s ease,transform .15s ease !important;
}}
.st-key-theme_mode_toggle button div,
.st-key-theme_mode_toggle button p,
.st-key-theme_mode_toggle button span,
.st-key-theme_mode_toggle button [data-testid="stMarkdownContainer"] {{
  color:{'#171A20' if dark else '#FFFFFF'} !important;
  -webkit-text-fill-color:{'#171A20' if dark else '#FFFFFF'} !important;
  opacity:1 !important;
  visibility:visible !important;
  white-space:nowrap !important;
}}
.st-key-theme_mode_toggle button:hover {{
  background:{'#FFFFFF' if dark else '#343D4B'} !important;
  color:{'#C91F28' if dark else '#FFD7D7'} !important;
  -webkit-text-fill-color:{'#C91F28' if dark else '#FFD7D7'} !important;
  border-color:#E62B2B !important;
  transform:translateY(-1px) !important;
}}
.st-key-theme_mode_toggle button:hover div,
.st-key-theme_mode_toggle button:hover p,
.st-key-theme_mode_toggle button:hover span {{
  color:{'#C91F28' if dark else '#FFD7D7'} !important;
  -webkit-text-fill-color:{'#C91F28' if dark else '#FFD7D7'} !important;
}}
@media (max-width: 1050px) {{
  .st-key-theme_mode_toggle button {{
    min-width:125px !important;
    font-size:.78rem !important;
    padding:.4rem .45rem !important;
  }}
}}
/* Header controls: keep search, theme toggle and profile readable in both themes. */
.header-profile [data-testid="stSelectbox"]{{min-width:180px !important;width:100% !important;}}
.header-profile [data-baseweb="select"]{{min-width:180px !important;width:100% !important;}}
.header-profile [data-baseweb="select"] input{{min-width:0 !important;}}
.header-profile [data-baseweb="popover"]{{min-width:240px !important;}}
.header-profile [role="option"]{{white-space:nowrap !important;color:var(--text) !important;}}
.header-profile [data-baseweb="select"] *{{color:var(--text) !important;}}
/* Streamlit's nested markdown spans can override button text colour. Use a
   higher-specificity selector for every descendant of the theme button. */
div.st-key-theme_mode_toggle [data-testid="stButton"] > button,
div.st-key-theme_mode_toggle [data-testid="stButton"] > button:focus,
div.st-key-theme_mode_toggle [data-testid="stButton"] > button:active{{
  background:{'#F1F3F7' if dark else '#202631'} !important;
  color:{'#171A20' if dark else '#FFFFFF'} !important;
  -webkit-text-fill-color:{'#171A20' if dark else '#FFFFFF'} !important;
  border:1px solid {'#D5DAE3' if dark else '#202631'} !important;
  opacity:1 !important;
}}
div.st-key-theme_mode_toggle [data-testid="stButton"] > button *,
div.st-key-theme_mode_toggle [data-testid="stButton"] > button p,
div.st-key-theme_mode_toggle [data-testid="stButton"] > button span,
div.st-key-theme_mode_toggle [data-testid="stButton"] > button [data-testid="stMarkdownContainer"]{{
  color:{'#171A20' if dark else '#FFFFFF'} !important;
  -webkit-text-fill-color:{'#171A20' if dark else '#FFFFFF'} !important;
  opacity:1 !important;
}}
div.st-key-theme_mode_toggle [data-testid="stButton"] > button:hover{{
  background:{'#FFFFFF' if dark else '#343D4B'} !important;
  color:{'#C91F28' if dark else '#FFD7D7'} !important;
  -webkit-text-fill-color:{'#C91F28' if dark else '#FFD7D7'} !important;
  border-color:#E62B2B !important;
}}
div.st-key-theme_mode_toggle [data-testid="stButton"] > button:hover *{{
  color:{'#C91F28' if dark else '#FFD7D7'} !important;
  -webkit-text-fill-color:{'#C91F28' if dark else '#FFD7D7'} !important;
}}
/* Speaker help tooltip: force readable foreground/background in both themes.
   Streamlit renders the help text in a portal outside the keyed button wrapper,
   so the selectors must target the tooltip itself rather than the avatar button. */
[data-testid="stTooltipContent"],
[data-testid="stTooltipContent"] *,
[data-baseweb="tooltip"],
[data-baseweb="tooltip"] *,
[role="tooltip"],
[role="tooltip"] * {{
  background-color:var(--panel2) !important;
  color:var(--text) !important;
  -webkit-text-fill-color:var(--text) !important;
  opacity:1 !important;
  text-shadow:none !important;
}}
[data-testid="stTooltipContent"],
[data-baseweb="tooltip"],
[role="tooltip"] {{
  border:1px solid var(--line) !important;
  border-radius:8px !important;
  box-shadow:0 5px 18px rgba(0,0,0,.28) !important;
}}
[data-testid="stTooltipContent"] p,
[data-baseweb="tooltip"] p,
[role="tooltip"] p {{
  color:var(--text) !important;
  -webkit-text-fill-color:var(--text) !important;
  font-weight:600 !important;
}}
/* Theme-aware Streamlit alerts (st.info, st.warning, st.success, st.error).
   The default pale-blue alert background made white text unreadable in Dark Mode. */
[data-testid="stAlert"],
[data-testid="stAlert"] > div,
[data-testid="stAlert"] [data-testid="stMarkdownContainer"],
[data-testid="stAlert"] [data-testid="stMarkdownContainer"] *,
[data-testid="stNotification"],
[data-testid="stNotification"] * {{
  background-color:var(--panel2) !important;
  color:var(--text) !important;
  -webkit-text-fill-color:var(--text) !important;
  border-color:var(--line) !important;
  opacity:1 !important;
}}
[data-testid="stAlert"] {{
  border:1px solid var(--line) !important;
  border-radius:10px !important;
}}
[data-testid="stAlert"] svg {{
  fill:var(--text) !important;
  color:var(--text) !important;
}}
[data-testid="stAlert"] a {{
  color:var(--red) !important;
  -webkit-text-fill-color:var(--red) !important;
}}

/* Placeholder text was also too dark against the dark search field. */
div[data-testid="stTextInput"] input{{color:var(--text) !important;-webkit-text-fill-color:var(--text) !important;}}
div[data-testid="stTextInput"] input::placeholder{{
  color:var(--muted) !important;-webkit-text-fill-color:var(--muted) !important;opacity:1 !important;
}}
@media(max-width:900px){{.block-container{{padding:.7rem;}}.thumb{{height:115px;}}}}

/* Fix Watch links and disabled action buttons: Streamlit renders these with
   BaseWeb defaults, so the general stButton rules do not cover them. */
[data-testid="stLinkButton"] a,
[data-testid="stLinkButton"] a:visited,
[data-testid="stLinkButton"] a:focus,
[data-testid="stLinkButton"] a:active {{
  background:var(--panel2) !important;
  color:var(--text) !important;
  -webkit-text-fill-color:var(--text) !important;
  border:1px solid var(--line) !important;
  border-radius:22px !important;
  opacity:1 !important;
  text-decoration:none !important;
}}
[data-testid="stLinkButton"] a *,
[data-testid="stLinkButton"] a span,
[data-testid="stLinkButton"] a p {{
  color:var(--text) !important;
  -webkit-text-fill-color:var(--text) !important;
  opacity:1 !important;
}}
[data-testid="stLinkButton"] a:hover {{
  background:var(--panel) !important;
  color:var(--red) !important;
  -webkit-text-fill-color:var(--red) !important;
  border-color:var(--red) !important;
}}
[data-testid="stLinkButton"] a:hover * {{
  color:var(--red) !important;
  -webkit-text-fill-color:var(--red) !important;
}}
div[data-testid="stButton"] > button:disabled,
div[data-testid="stButton"] > button:disabled * {{
  background:var(--panel2) !important;
  color:var(--muted) !important;
  -webkit-text-fill-color:var(--muted) !important;
  border-color:var(--line) !important;
  opacity:1 !important;
}}

</style>
""", unsafe_allow_html=True)

# ---------------------------- Model -----------------------------------------
@st.cache_resource(show_spinner="Loading TED Talks…")
def get_engine():
    return TEDTalkRecommender()

try:
    model = get_engine()
except Exception as exc:
    st.error("Could not load the recommendation model. Check the data folders and recommender.py.")
    st.exception(exc)
    st.stop()

# Cache recommendation results across Streamlit reruns. The model itself is
# cached above with cache_resource; these caches avoid repeating scoring work
# when users change unrelated controls such as theme or navigation.
@st.cache_data(show_spinner=False, ttl=900)
def cached_hybrid(_engine, seed_talk_id=None, interests=None, top_n=40):
    return _engine.hybrid_recommendations(seed_talk_id=seed_talk_id, interests=interests, top_n=top_n)

@st.cache_data(show_spinner=False, ttl=900)
def cached_collaborative(_engine, user_id, top_n=40):
    return _engine.collaborative_recommendations(user_id, top_n=top_n)

@st.cache_data(show_spinner=False, ttl=900)
def cached_content(_engine, talk_id, top_n=40):
    return _engine.content_recommendations(talk_id, top_n=top_n)

def safe(value, fallback=""):
    if value is None or pd.isna(value):
        return fallback
    return html.escape(str(value))

def topic_list(value):
    """Parse topic values without exposing list brackets or quote marks."""
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        raw_items = list(value)
    else:
        text = str(value).strip()
        if not text or text.casefold() in {"nan", "none", "null"}:
            return []
        raw_items = None
        if text.startswith(("[", "(")) and text.endswith(("]", ")")):
            try:
                parsed = ast.literal_eval(text)
                if isinstance(parsed, (list, tuple, set)):
                    raw_items = list(parsed)
            except (ValueError, SyntaxError):
                pass
        if raw_items is None:
            raw_items = text.replace(";", ",").split(",")

    cleaned = []
    for item in raw_items:
        label = str(item).strip().strip("[](){} \'\"")
        if label and label.casefold() not in {"nan", "none", "null"}:
            cleaned.append(label)
    return cleaned

def talk_duration(value):
    try:
        return f"{int(float(value)//60)} min"
    except Exception:
        return "TED"

def artwork(talk_id):
    colors = [
        ("#14213D","#4776A8"),("#252044","#A34E84"),("#123C3A","#4D9B88"),
        ("#3B1F2B","#D15C66"),("#172B4D","#3478B8"),("#49321D","#D38B45"),
        ("#28234B","#7668C8"),("#153B48","#4E9AA8"),("#3A1F48","#B45A9C"),
        ("#202A36","#647E9F"),
    ]
    return colors[sum(ord(c) for c in str(talk_id)) % len(colors)]

def show_talk_card(row, key_prefix):
    tid = str(row.get("talkid", ""))
    title = safe(row.get("title", "Untitled talk"), "Untitled talk")
    speaker = safe(row.get("speaker", "TED Speaker"), "TED Speaker")
    tags = topic_list(row.get("tags", ""))[:2]
    c1,c2 = artwork(tid)
    mins = talk_duration(row.get("duration"))
    tags_text = " · ".join(safe(t) for t in tags) or "Ideas worth spreading"
    st.markdown(
        f'<div class="talk-card"><div class="thumb" style="background:linear-gradient(125deg,{c1},{c2})">'
        f'<div class="thumb-label">{safe(tags[0] if tags else "TED Talk")}</div>'
        f'<div class="thumb-title">{title}</div><div class="thumb-duration">{mins}</div></div>'
        f'<div class="card-info"><div class="card-speaker">{speaker} · {mins}</div>'
        f'<div class="card-title">{title}</div><div class="card-tags">{tags_text}</div></div></div>',
        unsafe_allow_html=True
    )
    save_col, watch_col = st.columns([1,1], gap="small")
    with save_col:
        saved = tid in st.session_state.saved
        if st.button("♥ Saved" if saved else "＋ Save", key=f"{key_prefix}_save_{tid}", use_container_width=True):
            if saved:
                st.session_state.saved.remove(tid)
                set_saved(current_user, tid, False)
            else:
                st.session_state.saved.append(tid)
                set_saved(current_user, tid, True)
            st.rerun()
    with watch_col:
        url = str(row.get("url", "") or "")
        if url.startswith("https://www.ted.com/"):
            if st.button("Watch ↗", key=f"{key_prefix}_watch_{tid}", use_container_width=True):
                # We can record the outbound watch action, but cannot verify playback
                # because the video opens on TED's external website.
                record_watch_click(current_user, tid, title, speaker, url)
                st.session_state[f"pending_watch_{tid}"] = True
                st.rerun()
            if st.session_state.get(f"pending_watch_{tid}"):
                st.link_button("Continue to TED ↗", url, use_container_width=True)
        else:
            st.button("Watch", key=f"{key_prefix}_watch_{tid}", disabled=True, use_container_width=True)
    with st.expander("Rate", expanded=False):
        rating = st.select_slider("Your rating", options=[1,2,3,4,5],
                                  value=int(st.session_state.ratings.get(tid,4)),
                                  key=f"{key_prefix}_rate_{tid}")
        if st.button("Save rating", key=f"{key_prefix}_rate_save_{tid}"):
            st.session_state.ratings[tid] = int(rating)
            save_rating(current_user, tid, int(rating))
            st.toast("Rating saved to your account")

def show_grid(frame, key_prefix, max_items=40):
    if frame is None or frame.empty:
        st.info("No talks found. Try another topic or search term.")
        return
    frame = frame.drop_duplicates("talkid").head(max_items).reset_index(drop=True)
    for start in range(0, len(frame), 4):
        cols = st.columns(4, gap="small")
        for col, (_, row) in zip(cols, frame.iloc[start:start+4].iterrows()):
            with col:
                show_talk_card(row, key_prefix)
                st.write("")

# ---------------------------- Sidebar ----------------------------------------
def open_topic(topic):
    """Open Explore with only the newly selected Discover topic active."""
    st.session_state.active_topic = topic
    st.session_state.active_speaker = None
    st.session_state.search_text = ""
    st.session_state.page = "Explore"


def select_speaker(speaker):
    """Show all talks by the selected speaker, independent of old filters.

    Clear the topic/search filters so a previously selected topic (for example,
    TEDx) cannot hide all talks by a speaker who has talks under other topics.
    """
    currently_selected = st.session_state.get("active_speaker")
    st.session_state.active_speaker = None if currently_selected == speaker else speaker
    st.session_state.active_topic = "All"
    st.session_state.search_text = ""


with st.sidebar:
    st.markdown('<div class="brand"><span>TED</span> Talks</div><div class="brand-sub">Ideas worth spreading</div>', unsafe_allow_html=True)
    st.markdown('<div class="side-label">YOUR SPACE</div>', unsafe_allow_html=True)
    nav = st.radio("Navigation", ["Home","Explore","Subscriptions","Library","History"],
                   key="page", label_visibility="collapsed")
    st.markdown('<div class="side-label">DISCOVER</div>', unsafe_allow_html=True)
    for label in ["Learning","Technology","Science","Society","Health"]:
        st.button(
            label,
            key=f"side_{label}",
            use_container_width=True,
            on_click=open_topic,
            args=(label,),
        )
    st.markdown('<div class="side-label">PERSONALIZE YOUR FEED</div>', unsafe_allow_html=True)
    available_interests = ["Technology", "Education", "Science", "Health", "Society", "Business", "Psychology", "Environment", "Design", "AI"]
    chosen_interests = st.multiselect("Your interests", available_interests, default=st.session_state.interests, key="account_interest_picker")
    if st.button("Save interests", key="save_account_interests", use_container_width=True):
        st.session_state.interests = chosen_interests
        save_interests(current_user, chosen_interests)
        st.success("Your interests have been saved.")
    st.markdown('<div class="side-foot">Your personal space for discovering ideas, saving talks and exploring new perspectives.</div>', unsafe_allow_html=True)

# A speaker selected on Home/Explore should not filter personal-library pages.
# Clear it on personal-library pages so saved/history views are not filtered by a speaker.
if nav in {"Library", "History", "Subscriptions"} and st.session_state.active_speaker is not None:
    st.session_state.active_speaker = None

# ---------------------------- Header -----------------------------------------
# Keep the theme toggle in its own column: it must never sit on top of the search box.
h1, h2, h3, h4 = st.columns([1.0, 5.5, 1.25, 1.4], gap="small", vertical_alignment="center")
with h1:
    st.markdown('<div class="topbrand"><span>TED</span> Talks</div>', unsafe_allow_html=True)
with h2:
    search = st.text_input(
        "Search talks",
        key="search_text",
        placeholder="Search TED Talks by title, speaker or topic…",
        label_visibility="collapsed",
    )
with h3:
    with st.container(key="theme_toggle"):
        mode_label = "☀  LIGHT MODE" if dark else "☾  DARK MODE"
        if st.button(
            mode_label,
            key="theme_mode_toggle",
            help="Switch to light mode" if dark else "Switch to dark mode",
            use_container_width=True,
        ):
            st.session_state.theme = "Light" if dark else "Dark"
            st.rerun()
with h4:
    st.caption(f"Signed in: **{safe(current_user)}**")
    if st.button("Log out", key="account_logout", use_container_width=True):
        for key in list(st.session_state.keys()):
            if key in {"ratings", "saved", "interests", "account_loaded", "authenticated_user"} or str(key).startswith(("home_rate_", "home_rate_save_")):
                st.session_state.pop(key, None)
        st.rerun()
st.markdown('<div class="topline"></div>', unsafe_allow_html=True)

# ---------------------------- Topic chips ------------------------------------
all_topics = []
for raw in model.talks["tags"].fillna("").astype(str):
    all_topics.extend(topic_list(raw))
topic_counts = pd.Series(all_topics).value_counts() if all_topics else pd.Series(dtype=int)
topics = ["All"] + topic_counts.head(15).index.tolist()
st.markdown('<div class="side-label" style="padding-left:0">BROWSE TOPICS</div>', unsafe_allow_html=True)
chip_cols = st.columns(min(len(topics), 9), gap="small")
for i, topic in enumerate(topics[:9]):
    with chip_cols[i]:
        if st.button(topic, key=f"chip_{topic}", type="primary" if st.session_state.active_topic == topic else "secondary", use_container_width=True):
            st.session_state.active_topic = topic
            st.rerun()

# ---------------------------- Speaker circles --------------------------------
speaker_series = model.talks["speaker"].astype("string").str.strip()
speaker_names = speaker_series[speaker_series.notna() & speaker_series.ne("")].value_counts().head(12).index.tolist()
if speaker_names and nav in {"Home", "Explore"}:
    # Keep the discovery strip lightweight: selecting an avatar opens that
    # speaker's profile below; follow controls live only on the profile.
    avatar_cols = st.columns(12, gap="small")
    for i, name in enumerate(speaker_names):
        initials = "".join(part[0] for part in str(name).split()[:2]).upper()
        short_name = str(name).split()[0]
        is_active = st.session_state.active_speaker == name
        with avatar_cols[i]:
            st.button(
                initials,
                key=f"speaker_avatar_{i}",
                help=f"View {name}'s speaker profile",
                use_container_width=True,
                on_click=select_speaker,
                args=(name,),
                type="primary" if is_active else "secondary",
            )
            st.markdown(f'<div class="avatar-name">{safe(short_name)}</div>', unsafe_allow_html=True)
st.write("")

# A single follow action is shown only after a speaker is selected, like a
# creator/channel profile on YouTube or Instagram.
if st.session_state.active_speaker and nav in {"Home", "Explore"}:
    profile_speaker = st.session_state.active_speaker
    profile_talk_count = int(model.talks[model.talks["speaker"].astype(str).eq(str(profile_speaker))].shape[0])
    profile_col, action_col = st.columns([5, 1.3], vertical_alignment="center")
    with profile_col:
        st.markdown(f"### {safe(profile_speaker)}")
        st.caption(f"TED Speaker · {profile_talk_count} talks")
    with action_col:
        is_followed = profile_speaker in set(get_followed_speakers(current_user))
        if is_followed:
            st.caption("Following")
            profile_follow_label = "Unfollow"
        else:
            profile_follow_label = "＋ Follow"
        if st.button(
            profile_follow_label,
            key="speaker_profile_follow_toggle",
            use_container_width=True,
            type="secondary",
        ):
            set_speaker_follow(current_user, profile_speaker, not is_followed)
            st.rerun()
    st.divider()

# ---------------------------- Build result set -------------------------------
topic_filter = (
    [st.session_state.active_topic]
    if nav == "Explore" and st.session_state.active_topic != "All"
    else None
)
feed_error = None
try:
    # Speaker selection must search the full TED dataset, not only the current
    # Home recommendation batch (which may not contain that speaker).
    if st.session_state.active_speaker and nav not in {"History", "Subscriptions"}:
        results = model.talks.copy()
    elif nav == "Subscriptions":
        followed_speakers = get_followed_speakers(current_user)
        results = model.talks[model.talks["speaker"].isin(followed_speakers)].copy()
    elif nav == "History":
        results = model.talks.head(0).copy()
    elif nav == "Library":
        results = model.talks[model.talks["talkid"].astype(str).isin(st.session_state.saved)].copy()
    elif search.strip() or nav == "Explore" or topic_filter:
        # Start from the full dataset; apply search and topic filters uniformly
        # below so they also work when a speaker filter is active.
        results = model.talks.copy()
    else:
        # Try the hybrid model first. If it fails or has no candidates, show
        # real dataset talks instead of leaving the page empty.
        best_rated = sorted(st.session_state.ratings.items(), key=lambda item: item[1], reverse=True)
        seed_id = best_rated[0][0] if best_rated else None
        results = cached_hybrid(model, seed_id, st.session_state.interests, 40)
        if results is None or results.empty:
            results = model.talks.head(40).copy()
except Exception as exc:
    feed_error = exc
    results = model.talks.head(40).copy()

try:
    # Apply search on every page, including Home and Explore. Try exact
    # substring matching first; only if that returns nothing, use conservative
    # typo-tolerant token matching (e.g. "technolgy" -> "technology").
    if search.strip():
        import difflib
        import re

        query = search.strip()
        searchable_columns = [c for c in ("title", "speaker", "tags") if c in results.columns]
        search_text = results[searchable_columns].fillna("").astype(str)
        combined_text = search_text.agg(" ".join, axis=1)

        exact_mask = pd.Series(False, index=results.index)
        for column in searchable_columns:
            exact_mask |= search_text[column].str.contains(
                query, case=False, regex=False, na=False
            )

        if exact_mask.any():
            results = results[exact_mask]
        else:
            # Build a vocabulary from the current searchable TED talks. Short
            # words are left exact to avoid noisy fuzzy matches.
            vocabulary = set()
            for value in combined_text:
                vocabulary.update(
                    token.casefold()
                    for token in re.findall(r"[a-zA-Z0-9]+", value)
                    if len(token) >= 4
                )

            query_tokens = [
                token.casefold()
                for token in re.findall(r"[a-zA-Z0-9]+", query)
            ]
            corrected_tokens = []
            for token in query_tokens:
                if len(token) < 4 or token in vocabulary:
                    corrected_tokens.append(token)
                    continue
                closest = difflib.get_close_matches(
                    token, vocabulary, n=1, cutoff=0.78
                )
                corrected_tokens.append(closest[0] if closest else token)

            # Match all query words against each talk's combined title,
            # speaker and topic text. If no useful correction was found,
            # preserve the original no-results behavior.
            corrected_query = " ".join(corrected_tokens)
            if corrected_tokens and corrected_tokens != query_tokens:
                fuzzy_mask = pd.Series(True, index=results.index)
                for token in corrected_tokens:
                    fuzzy_mask &= combined_text.str.contains(
                        re.escape(token), case=False, regex=True, na=False
                    )
                results = results[fuzzy_mask]
            else:
                results = results.head(0)

    # Apply the selected topic consistently after the base result set is built.
    if topic_filter:
        tag_values = results["tags"].fillna("").astype(str)
        results = results[tag_values.str.contains(
            topic_filter[0], case=False, regex=False, na=False
        )]
except Exception as exc:
    feed_error = feed_error or exc
    results = model.talks.head(40).copy()

# ---------------------------- Page content -----------------------------------
if nav == "Home":
    st.markdown('<div class="section-heading">Recommended for you</div>', unsafe_allow_html=True)
    mode1,mode2 = st.columns([1,4])
    with mode1:
        mode = st.selectbox("Feed", ["For you","Content based","Collaborative"], label_visibility="collapsed")
    if search.strip():
        # A search query takes priority over recommendation mode selection.
        pass
    elif mode == "Content based":
        seed = st.selectbox("Find talks related to", ["Choose a talk"] + model.talks["title"].tolist())
        if seed != "Choose a talk":
            try:
                seed_id = str(model.talks.loc[model.talks["title"].eq(seed), "talkid"].iloc[0])
                results = cached_content(model, seed_id, 40)
            except Exception as exc:
                feed_error = exc
                results = model.talks.head(40).copy()
        else:
            results = model.talks.head(0).copy()
    elif mode == "Collaborative":
        if current_dataset_user:
            try:
                results = cached_collaborative(model, current_dataset_user, 40)
                if results.empty:
                    st.info("This linked research profile has insufficient similar-user ratings. Showing the TED library instead.")
                    results = model.talks.head(40).copy()
            except Exception as exc:
                feed_error = exc
                results = model.talks.head(40).copy()
        else:
            st.info("Your new account is not linked to a research profile. Collaborative recommendations will become available when sufficient shared interaction data is collected. Your For You feed already uses your own interests and ratings.")
            results = model.talks.head(40).copy()
    st.caption(f"{len(results):,} talks to explore")
elif nav == "Explore":
    st.markdown('<div class="section-heading">Explore talks</div>', unsafe_allow_html=True)
    st.caption("Browse the library by topic, speaker or keyword.")
    if st.session_state.active_topic != "All":
        st.caption(f"Selected topic: **{safe(st.session_state.active_topic)}**")
elif nav == "Subscriptions":
    st.markdown('<div class="section-heading">Speakers you follow</div>', unsafe_allow_html=True)
    followed_speakers = get_followed_speakers(current_user)
    if not followed_speakers:
        st.info("You are not following any speakers yet. Open a speaker profile from Home or Explore and select Follow.")
    else:
        st.caption("Latest talks from the speakers you follow")
        for followed_name in followed_speakers:
            row_col, unfollow_col = st.columns([5, 1.2], vertical_alignment="center")
            with row_col:
                speaker_talk_count = int(model.talks[model.talks["speaker"].astype(str).eq(str(followed_name))].shape[0])
                st.markdown(f"**{safe(followed_name)}**")
                st.caption(f"{speaker_talk_count} talks")
            with unfollow_col:
                st.caption("Following")
                if st.button("Unfollow", key=f"subscription_unfollow_{followed_name}", use_container_width=True):
                    set_speaker_follow(current_user, followed_name, False)
                    st.rerun()
        st.divider()
elif nav == "Library":
    st.markdown('<div class="section-heading">Your Library</div>', unsafe_allow_html=True)
    st.caption("Talks you have saved. Select Saved on a talk to remove it from your Library.")
    if not st.session_state.saved:
        st.info("Your Library is empty. Save a TED Talk from Home or Explore to add it here.")
elif nav == "History":
    st.markdown('<div class="section-heading">History</div>', unsafe_allow_html=True)
    st.caption("History records the talks you click to open on TED. Playback completion cannot be verified because videos play on TED's website.")
    history_rows = load_watch_history(current_user)
    if history_rows:
        if st.button("Clear history", key="clear_watch_history"):
            clear_watch_history(current_user)
            st.rerun()
        for talk_id, title, speaker, url, watched_at in history_rows:
            hcol1, hcol2 = st.columns([5, 1])
            with hcol1:
                st.markdown(f"**{safe(title)}**")
                st.caption(f"{safe(speaker)} · Opened {safe(watched_at)}")
            with hcol2:
                st.link_button("Open TED ↗", url, use_container_width=True)
            st.divider()
    else:
        st.info("No viewing activity yet. Click **Watch** on a TED Talk to add it to your history.")

# A selected speaker filters the final feed, including Home recommendation modes.
if st.session_state.active_speaker and nav not in {"History", "Subscriptions"}:
    results = results[results["speaker"].astype(str).eq(str(st.session_state.active_speaker))].copy()
    clear_col, label_col = st.columns([1, 8], vertical_alignment="center")
    with clear_col:
        if st.button("Clear", key="clear_speaker_filter"):
            st.session_state.active_speaker = None
            st.rerun()
    with label_col:
        st.caption(f"Showing talks by {st.session_state.active_speaker}")

if feed_error is not None:
    st.warning("The recommendation model encountered an error, so the app is showing talks directly from the dataset. Details:")
    with st.expander("Show technical error"):
        st.exception(feed_error)

if nav == "Explore" and st.session_state.active_topic != "All":
    selected_topic = st.session_state.active_topic.casefold().strip()
    results = results[
        results["tags"].apply(
            lambda value: any(
                tag.casefold().strip() == selected_topic
                for tag in topic_list(value)
            )
        )
    ].copy()

if nav != "History":
    page_key = f"visible_count_{nav}"
    st.session_state.setdefault(page_key, 8)
    visible_count = min(int(st.session_state[page_key]), 40)
    show_grid(results, nav.lower().replace(" ", "_"), visible_count)
    if len(results) > visible_count and visible_count < 40:
        if st.button("Load 8 more talks", key=f"load_more_{nav}", use_container_width=False):
            st.session_state[page_key] = min(visible_count + 8, 40)
            st.rerun()

st.markdown("---")
st.caption("TED Talks Recommendation System · Content-based, collaborative and hybrid recommendations · Academic demo data")
