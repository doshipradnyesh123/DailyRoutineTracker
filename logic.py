"""Data, scoring, badges and history storage for the Kids Daily Routine app."""
import json
import os
import sqlite3
from datetime import date, timedelta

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

MOODS = ["Happy", "Excited", "Okay", "Sad", "Sleepy"]
MOOD_EMOJI = {"Happy": "😊", "Excited": "🤩", "Okay": "😐", "Sad": "😢", "Sleepy": "😴"}

LEVELS = [(0, "Seedling", "🌱"), (1000, "Explorer", "🧭"), (2500, "Star", "⭐"),
          (5000, "Hero", "🦸"), (8000, "Champion", "🏆"), (12000, "Legend", "👑")]

BADGES = [  # id, emoji, name, how to earn, test(done_ids, pct)
    ("early_bird", "🐦", "Early Bird", "Wake up happy, brush teeth, eat breakfast",
     lambda d, p: {"wake", "brush_am", "breakfast"} <= d),
    ("water_hero", "💧", "Water Hero", "Drink all 5 glasses of water", lambda d, p: "water" in d),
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


# ---------------- storage ----------------
def _conn():
    c = sqlite3.connect(DB_PATH)
    c.execute("""CREATE TABLE IF NOT EXISTS reports(
        child TEXT, day TEXT, counts TEXT, mood TEXT, xp INT, pct REAL,
        badges TEXT, extras TEXT, PRIMARY KEY(child, day))""")
    c.execute("""CREATE TABLE IF NOT EXISTS settings(
        child TEXT PRIMARY KEY, reward TEXT, target INT, baseline INT)""")
    return c


def save_report(child, day, counts, mood, xp, pct, badges, extras):
    with _conn() as c:
        c.execute("INSERT OR REPLACE INTO reports VALUES(?,?,?,?,?,?,?,?)",
                  (child, day, json.dumps(counts), mood, xp, pct, json.dumps(badges), json.dumps(extras)))


def history(child):
    with _conn() as c:
        rows = c.execute("SELECT day,counts,mood,xp,pct,badges,extras FROM reports "
                         "WHERE child=? ORDER BY day", (child,)).fetchall()
    return [dict(day=r[0], counts=json.loads(r[1]), mood=r[2], xp=r[3], pct=r[4],
                 badges=json.loads(r[5]), extras=json.loads(r[6])) for r in rows]


def total_xp(child, exclude_day=None):
    return sum(r["xp"] for r in history(child) if r["day"] != exclude_day)


def get_reward(child):
    with _conn() as c:
        r = c.execute("SELECT reward,target,baseline FROM settings WHERE child=?", (child,)).fetchone()
    return dict(reward=r[0], target=r[1], baseline=r[2]) if r else None


def set_reward(child, reward, target, baseline):
    with _conn() as c:
        c.execute("INSERT OR REPLACE INTO settings VALUES(?,?,?,?)", (child, reward, target, baseline))


# ---------------- scratch-card tracking ----------------
def _opened_table(c):
    c.execute("CREATE TABLE IF NOT EXISTS opened(child TEXT, badge TEXT, n INT, PRIMARY KEY(child, badge))")


def get_opened(child):
    with _conn() as c:
        _opened_table(c)
        return {b: n for b, n in c.execute("SELECT badge,n FROM opened WHERE child=?", (child,))}


def set_opened(child, badge, n):
    with _conn() as c:
        _opened_table(c)
        c.execute("INSERT OR REPLACE INTO opened VALUES(?,?,?)", (child, badge, n))
