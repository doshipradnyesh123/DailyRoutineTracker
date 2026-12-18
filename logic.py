"""Data, scoring, badges and history storage for the Kids Daily Routine app."""
import hashlib
import hmac
import json
import os
import sqlite3
from datetime import date, timedelta

import streamlit as st

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "routine.db")

SECTIONS = [  # id, title with emoji, plain title (PDF), colour
    ("morning", "🌅 Morning Power-Up", "Morning Power-Up", "#ff9f43"),
    ("school", "🏫 School Time", "School Time", "#54a0ff"),
    ("home", "🏡 After School", "After School", "#1dd1a1"),
    ("night", "🌙 Evening & Bedtime", "Evening & Bedtime", "#8e7cf3"),
]

# id, section, emoji, label, times per day
ACTIVITIES = [
    ("wake", "morning", "☀️", "I woke up with a smile", 1),
    ("brush_am", "morning", "🦷", "I brushed my teeth", 1),
    ("bath", "morning", "🛁", "I took a bath & wore clean clothes", 1),
    ("water", "morning", "💧", "I drank water (2 glasses)", 2),
    ("breakfast", "morning", "🍳", "I ate my breakfast", 1),
    ("prayer", "morning", "🙏", "I said my prayers", 1),
    ("bag", "morning", "🎒", "I packed my school bag", 1),
    ("school", "school", "🏫", "I went to school & listened to my teacher", 1),
    ("lunch", "school", "🍛", "I ate my lunch", 1),
    ("study", "school", "📚", "I studied at school", 1),
    ("displine", "school", "📝", "I followed school rules and behaved well", 1),
    ("wash_home", "home", "🧼", "I washed my hands & feet when I came home", 1),
    ("change", "home", "👕", "I changed my clothes", 1),
    ("wash_eat", "home", "🍴", "I washed my hands before eating (3 times)", 3),
    ("snacks", "home", "🍛", "I ate my snacks", 1),
    ("play", "home", "⚽", "I played outdoor games", 1),
    ("tidy", "home", "🧸", "I tidied up my toys & room", 1),
    ("homework", "home", "📚", "I did my homework on time", 1),
    ("read", "night", "📖", "I read a book", 1),
    ("help", "night", "🤝", "I helped my family at home", 1),
    ("dinner", "night", "🍽️", "I ate my dinner", 1),
    ("hobby", "night", "🎨", "I did my hobby class", 1),
    ("brush_pm", "night", "🦷", "I brushed my teeth before bed", 1),
    ("sleep", "night", "😴", "I went to sleep on time", 1),
]
ACT = {a[0]: a for a in ACTIVITIES}

MOODS = [
    # Positive
    "Happy", "Excited", "Proud", "Loved", "Silly",
    # Focus and energy
    "Focused", "Motivated", "Determined", "Curious", "Creative",
    "Brave", "Confident", "Thankful",
    # Calm and neutral
    "Calm", "Okay", "Sleepy", "Tired", "Bored",
    # Difficult feelings
    "Sad", "Angry", "Scared", "Worried", "Shy", "Grumpy",
]

MOOD_EMOJI = {
    "Happy": "😊",
    "Excited": "🤩",
    "Proud": "😎",
    "Loved": "🥰",
    "Silly": "🤪",
    "Focused": "🎯",
    "Motivated": "💪",
    "Determined": "🔥",
    "Curious": "🤔",
    "Creative": "🎨",
    "Brave": "🦁",
    "Confident": "😏",
    "Thankful": "🙏",
    "Calm": "😌",
    "Okay": "😐",
    "Sleepy": "😴",
    "Tired": "🥱",
    "Bored": "😑",
    "Sad": "😢",
    "Angry": "😠",
    "Scared": "😨",
    "Worried": "😟",
    "Shy": "🙈",
    "Grumpy": "😤",
}

LEVELS = [(0, "Seedling", "🌱"), (1000, "Explorer", "🧭"), (2500, "Star", "⭐"),
          (5000, "Hero", "🦸"), (8000, "Champion", "🏆"), (12000, "Legend", "👑")]

BADGES = [  # id, emoji, name, how to earn, test(done_ids, pct)
    ("early_bird", "🐦", "Early Bird", "Wake up happy, brush teeth, eat breakfast",
     lambda d, p: {"wake", "brush_am", "breakfast"} <= d),
    ("water_hero", "💧", "Water Hero", "Drink both glasses of water", lambda d, p: "water" in d),
    ("clean_champ", "🧼", "Clean Champ", "Bath, brushing and hand-washing all done",
     lambda d, p: {"bath", "brush_am", "brush_pm", "wash_home", "wash_eat"} <= d),
    ("bookworm", "📖", "Bookworm", "Read a book", lambda d, p: "read" in d),
    ("super_helper", "🤝", "Super Helper", "Help family and tidy up",
     lambda d, p: {"help", "tidy"} <= d),
    ("homework_hero", "📚", "Homework Hero", "Finish homework on time", lambda d, p: "homework" in d),
    ("outdoor_ace", "⚽", "Outdoor Ace", "Play outdoor games", lambda d, p: "play" in d),
    ("sleep_star", "🌙", "Sleep Star", "Brush teeth and sleep on time",
     lambda d, p: {"brush_pm", "sleep"} <= d),
    ("perfect_day", "🏆", "Perfect Day", "Finish everything in one day", lambda d, p: p >= 1),
]
STREAK_BADGES = [("streak3", "🔥", "3-Day Streak", "Score 80%+ three days in a row", 3),
                 ("streak7", "🌈", "7-Day Streak", "Score 80%+ seven days in a row", 7)]
BADGE_INFO = {b[0]: b[1:4] for b in BADGES}
BADGE_INFO.update({b[0]: b[1:4] for b in STREAK_BADGES})

QUOTES = ["Small steps every day make big heroes! 🦸", "Good habits are superpowers! ⚡",
          "You are doing amazing – keep shining! ✨", "Brave, kind and smart – that’s you! 💛",
          "Every tick makes your day brighter! 🌈", "Be the best version of YOU today! 🚀",
          "Little things done with love are BIG things! ❤️"]


def level_for(xp):
    idx = max(i for i, l in enumerate(LEVELS) if xp >= l[0])
    nxt = LEVELS[idx + 1][0] if idx + 1 < len(LEVELS) else None
    return idx, LEVELS[idx], nxt


def score(counts):
    """counts: {activity_id: times done}. Returns dict with xp, pct, done ids, section info."""
    done, xp = set(), 0
    for aid, _, _, _, n in ACTIVITIES:
        c = min(counts.get(aid, 0), n)
        xp += round(10 * c / n)
        if c >= n:
            done.add(aid)
    perfect_sections = []
    for sid, *_ in SECTIONS:
        ids = [a[0] for a in ACTIVITIES if a[1] == sid]
        if all(i in done for i in ids):
            perfect_sections.append(sid)
            xp += 5
    pct = len(done) / len(ACTIVITIES)
    if pct >= 1:
        xp += 25
    return dict(xp=xp, pct=pct, done=done, n_done=len(done), total=len(ACTIVITIES),
                perfect_sections=perfect_sections)


def day_badges(done, pct):
    return [b[0] for b in BADGES if b[4](done, pct)]


def stars_for(pct):
    return round(pct * 5)


def streak_from(hist, upto):
    """hist: {iso_day: pct}. Consecutive days (>=80%) ending at `upto`."""
    s, d = 0, upto
    while hist.get(d.isoformat(), 0) >= 0.8:
        s += 1
        d -= timedelta(days=1)
    return s


# ---------------- storage: Supabase (cloud) with SQLite fallback (local) ----------------
def make_key(name, family=""):
    """One child = name + secret family code, so different families never share data."""
    n = " ".join((name or "").lower().split())
    if not n:
        return ""
    f = (family or "").strip().lower()
    return f"{n}|{hashlib.sha256(f.encode()).hexdigest()[:10]}" if f else n


def registered_children():
    """Children allowed to use the app, from secrets.toml: [[children]] name + family_code."""
    try:
        items = st.secrets["children"]
        return [dict(name=str(c["name"]).strip(), family_code=str(c["family_code"]).strip()) for c in items]
    except Exception:
        return []


def verify(name, code):
    """Return (display_name, storage_key) only if this name AND family code are registered, else None."""
    n = " ".join((name or "").lower().split())
    f = (code or "").strip().lower()
    if not n or not f:
        return None
    found = None
    for c in registered_children():            # no early exit: same work for every guess
        ok_name = " ".join(c["name"].lower().split()) == n
        ok_code = hmac.compare_digest(c["family_code"].lower().encode(), f.encode())
        if ok_name and ok_code:
            found = (c["name"], make_key(c["name"], c["family_code"]))
    return found


def _secret(key):
    try:
        return st.secrets["supabase"][key]
    except Exception:
        return ""


@st.cache_resource(show_spinner=False)
def _client(url, key):
    from supabase import create_client
    return create_client(url, key)


def _sb():
    url, key = _secret("url"), _secret("key")
    return _client(url, key) if (url and key) else None


def backend_name():
    return "supabase" if _sb() else "sqlite"


def _clear_caches():
    _history_sb.clear()
    _opened_sb.clear()
    _reward_sb.clear()


# ----- Supabase reads are cached (Streamlit reruns on every tick) and cleared after every write
@st.cache_data(ttl=600, show_spinner=False)
def _history_sb(child):
    rows = (_sb().table("reports").select("day,counts,mood,xp,pct,badges,extras")
            .eq("child", child).order("day").execute().data)
    return [dict(day=str(r["day"]), counts=r["counts"] or {}, mood=r["mood"], xp=r["xp"], pct=r["pct"],
                 badges=r["badges"] or [], extras=r["extras"] or {}) for r in rows]


@st.cache_data(ttl=600, show_spinner=False)
def _opened_sb(child):
    rows = _sb().table("opened").select("badge,n").eq("child", child).execute().data
    return {r["badge"]: r["n"] for r in rows}


@st.cache_data(ttl=600, show_spinner=False)
def _reward_sb(child):
    rows = _sb().table("settings").select("reward,target,baseline").eq("child", child).limit(1).execute().data
    return dict(rows[0]) if rows else None


# ----- SQLite (used only when no Supabase secrets are set)
def _conn():
    c = sqlite3.connect(DB_PATH)
    c.execute("""CREATE TABLE IF NOT EXISTS reports(
        child TEXT, day TEXT, counts TEXT, mood TEXT, xp INT, pct REAL,
        badges TEXT, extras TEXT, PRIMARY KEY(child, day))""")
    c.execute("""CREATE TABLE IF NOT EXISTS settings(
        child TEXT PRIMARY KEY, reward TEXT, target INT, baseline INT)""")
    c.execute("CREATE TABLE IF NOT EXISTS opened(child TEXT, badge TEXT, n INT, PRIMARY KEY(child, badge))")
    return c


def _read(fn_sb, fn_lite, default):
    """Reads never crash the page; a problem is shown once as a warning by the app."""
    try:
        return fn_sb() if _sb() else fn_lite()
    except Exception as e:  # network / key / table problems
        st.session_state["db_error"] = str(e)
        return default


def save_report(child, day, counts, mood, xp, pct, badges, extras):
    if _sb():
        _sb().table("reports").upsert(
            dict(child=child, day=day, counts=counts, mood=mood, xp=int(xp), pct=float(pct),
                 badges=badges, extras=extras), on_conflict="child,day").execute()
        _clear_caches()
        return
    with _conn() as c:
        c.execute("INSERT OR REPLACE INTO reports VALUES(?,?,?,?,?,?,?,?)",
                  (child, day, json.dumps(counts), mood, xp, pct, json.dumps(badges), json.dumps(extras)))


def history(child):
    def lite():
        with _conn() as c:
            rows = c.execute("SELECT day,counts,mood,xp,pct,badges,extras FROM reports "
                             "WHERE child=? ORDER BY day", (child,)).fetchall()
        return [dict(day=r[0], counts=json.loads(r[1]), mood=r[2], xp=r[3], pct=r[4],
                     badges=json.loads(r[5]), extras=json.loads(r[6])) for r in rows]
    return _read(lambda: _history_sb(child), lite, [])


def total_xp(child, exclude_day=None):
    return sum(r["xp"] for r in history(child) if r["day"] != exclude_day)


def get_reward(child):
    def lite():
        with _conn() as c:
            r = c.execute("SELECT reward,target,baseline FROM settings WHERE child=?", (child,)).fetchone()
        return dict(reward=r[0], target=r[1], baseline=r[2]) if r else None
    return _read(lambda: _reward_sb(child), lite, None)


def set_reward(child, reward, target, baseline):
    if _sb():
        _sb().table("settings").upsert(dict(child=child, reward=reward, target=int(target),
                                            baseline=int(baseline)), on_conflict="child").execute()
        _clear_caches()
        return
    with _conn() as c:
        c.execute("INSERT OR REPLACE INTO settings VALUES(?,?,?,?)", (child, reward, target, baseline))


def get_opened(child):
    def lite():
        with _conn() as c:
            return {b: n for b, n in c.execute("SELECT badge,n FROM opened WHERE child=?", (child,))}
    return _read(lambda: _opened_sb(child), lite, {})


def set_opened(child, badge, n):
    if _sb():
        _sb().table("opened").upsert(dict(child=child, badge=badge, n=int(n)), on_conflict="child,badge").execute()
        _clear_caches()
        return
    with _conn() as c:
        c.execute("INSERT OR REPLACE INTO opened VALUES(?,?,?)", (child, badge, n))
