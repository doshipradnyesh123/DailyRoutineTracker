"""Kids Daily Routine - Streamlit app (animated, with XP, levels, streaks, badges & rewards).
Submit -> saved to Supabase (or local SQLite), PDF made, emailed to parent, and available to download."""
import smtplib
from datetime import date, timedelta
from email.message import EmailMessage

import pandas as pd
import streamlit as st
import charts
import logic as L
from report import build_pdf
from scratch import scratch_card

st.set_page_config(page_title="My Daily Routine", page_icon="⭐", layout="centered")

# ---------------------------------------------------------------- styling & animation
FLOATERS = "".join(
    f'<span style="left:{x}%;animation-duration:{9 + i % 5 * 2}s;animation-delay:{i * 0.9}s;font-size:{22 + i % 3 * 8}px">{e}</span>'
    for i, (x, e) in enumerate(zip([5, 14, 24, 33, 43, 52, 62, 71, 81, 90, 18, 77], "⭐🌈🦄🎈✨🌟🧸🚀🌼🍎💫🦋")))
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Baloo+2:wght@500;700;800&family=Fredoka:wght@400;500;600&display=swap');
html,body,.stApp,.stApp p,.stApp label,.stApp li,.stApp button,.stApp input,.stApp textarea,
.stApp [data-testid="stMarkdownContainer"] *,.stApp [data-testid="stMetric"] *{{font-family:'Fredoka','Baloo 2',sans-serif!important}}
.stApp h1,.stApp h2,.stApp h3,.stApp h4,.title,.big,.secbar{{font-family:'Baloo 2','Fredoka',sans-serif!important}}
.stApp{{background:linear-gradient(135deg,#ffe0ec,#fff1bf,#d6f7e6,#d4eaff,#ecd9ff,#ffe0ec);background-size:400% 400%;
 animation:bgshift 20s ease infinite;color:#2d2a4a}}
@keyframes bgshift{{0%{{background-position:0% 50%}}50%{{background-position:100% 50%}}100%{{background-position:0% 50%}}}}
[data-testid="stHeader"]{{background:transparent}}
.block-container{{padding-top:2.2rem;max-width:860px}}
.stApp label p{{font-size:1.08rem!important;font-weight:500!important;color:#2d2a4a!important}}
div[data-testid="stVerticalBlockBorderWrapper"]{{background:rgba(255,255,255,.78);border:3px solid #fff!important;
 border-radius:26px!important;box-shadow:0 8px 22px rgba(108,92,231,.16);backdrop-filter:blur(4px)}}
div[data-testid="stCheckbox"]{{transition:transform .2s ease}}
div[data-testid="stCheckbox"]:hover{{transform:scale(1.04) rotate(-.6deg)}}
div[data-testid="stMetric"]{{background:linear-gradient(135deg,#fff,#fff3d6);border:2px solid #ffd27d;border-radius:20px;padding:10px 14px}}
.stTabs [role="tablist"]{{gap:8px;background:transparent}}
.stTabs [role="tab"]{{border-radius:999px;padding:8px 18px;background:rgba(255,255,255,.75);font-weight:600;
 border:2px solid #fff;transition:transform .2s}}
.stTabs [role="tab"]:hover{{transform:translateY(-3px)}}
.stTabs [aria-selected="true"]{{background:linear-gradient(90deg,#ff7a59,#ffb703)!important;color:#fff!important}}
.stTabs [aria-selected="true"] p{{color:#fff!important}}
.stTabs [data-baseweb="tab-highlight"],.stTabs [data-baseweb="tab-border"]{{display:none}}
.stButton>button,.stDownloadButton>button{{border-radius:999px;border:none;font-weight:600;font-size:1.05rem;padding:.6rem 1.2rem;
 background:linear-gradient(90deg,#54a0ff,#8e7cf3);color:#fff;transition:transform .2s,box-shadow .2s}}
.stButton>button:hover,.stDownloadButton>button:hover{{transform:translateY(-3px) scale(1.02);box-shadow:0 8px 18px rgba(108,92,231,.35);color:#fff}}
.stButton>button[kind="primary"]{{background:linear-gradient(90deg,#ff7a59,#ffb703,#2fbf71);background-size:200% auto;
 animation:rainbow 4s linear infinite;font-size:1.25rem;padding:.8rem 1.2rem}}
.secbar{{display:flex;justify-content:space-between;align-items:center;color:#fff;font-size:1.35rem;font-weight:800;
 padding:6px 16px;border-radius:16px;margin-bottom:10px;text-shadow:0 1px 2px rgba(0,0,0,.2);animation:pop .5s ease both}}
.secbar small{{font-size:.95rem;background:rgba(255,255,255,.3);padding:2px 10px;border-radius:999px}}
.aboutbar{{background:linear-gradient(90deg,#ff7a59,#ff5fa2);}}
.stApp .title{{font-size:2.7rem!important;line-height:1.15;padding:4px 0;text-shadow:none}}
.stApp .tag{{font-size:1.15rem!important;font-weight:500}}
.stTabs button[role="tab"]{{padding:10px 20px!important;border-radius:999px!important;height:auto!important;margin-right:4px}}
.stTabs button[role="tab"] p{{font-size:1.1rem!important;font-weight:600!important}}
label[data-baseweb="checkbox"] p{{white-space:normal!important;overflow:visible!important;text-overflow:clip!important}}
.stTabs [role="tablist"]{{padding:6px 4px;flex-wrap:wrap}}
.floaters span{{position:fixed;bottom:-60px;opacity:.28;z-index:0;pointer-events:none;animation:floatUp linear infinite}}
@keyframes floatUp{{0%{{transform:translateY(0) rotate(0)}}100%{{transform:translateY(-115vh) rotate(360deg)}}}}
@keyframes bounce{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-14px)}}}}
@keyframes rainbow{{0%{{background-position:0% 50%}}100%{{background-position:200% 50%}}}}
@keyframes pop{{0%{{transform:scale(.3);opacity:0}}70%{{transform:scale(1.15)}}100%{{transform:scale(1);opacity:1}}}}
@keyframes shine{{0%{{background-position:-200px 0}}100%{{background-position:200px 0}}}}
@keyframes wiggle{{0%,100%{{transform:rotate(-6deg)}}50%{{transform:rotate(6deg)}}}}
.title{{text-align:center;font-size:2.1rem;font-weight:900;margin:0;
 background:linear-gradient(90deg,#ff7a59,#ffb703,#2fbf71,#54a0ff,#8e7cf3,#ff7a59);background-size:200% auto;
 -webkit-background-clip:text;background-clip:text;color:transparent;animation:rainbow 5s linear infinite}}
.tag{{text-align:center;opacity:.8;margin:2px 0 10px}}
.hero{{display:flex;align-items:center;gap:14px;padding:12px 16px;border-radius:20px;
 background:linear-gradient(135deg,rgba(255,183,3,.18),rgba(108,92,231,.18));border:2px dashed rgba(108,92,231,.45)}}
.mascot{{font-size:3.2rem;animation:bounce 1.6s ease-in-out infinite}}
.bubble{{flex:1}} .bubble b{{font-size:1.05rem}}
.bar{{height:20px;border-radius:12px;background:rgba(128,128,128,.25);overflow:hidden;margin-top:6px}}
.fill{{height:100%;border-radius:12px;transition:width .7s ease;
 background:linear-gradient(90deg,#ff7a59,#ffb703,#2fbf71);position:relative}}
.fill::after{{content:"";position:absolute;inset:0;
 background:linear-gradient(110deg,transparent 30%,rgba(255,255,255,.55) 50%,transparent 70%);
 background-size:200px 100%;animation:shine 1.8s linear infinite}}
.chips span{{display:inline-block;margin:4px 6px 0 0;padding:3px 10px;border-radius:999px;font-weight:700;
 background:rgba(108,92,231,.18);animation:pop .5s ease both}}
.sec-done{{color:#2fbf71;font-weight:800;animation:pop .5s ease both}}
.sticker{{text-align:center;padding:12px 6px;border-radius:18px;border:2px solid rgba(255,183,3,.7);
 background:rgba(255,183,3,.12);animation:pop .6s ease both}}
.sticker .em{{font-size:2.4rem;display:inline-block;animation:wiggle 2s ease-in-out infinite}}
.sticker.locked{{filter:grayscale(1);opacity:.45;border-color:rgba(128,128,128,.5);background:transparent}}
.sticker.locked .em{{animation:none}}
.sticker small{{display:block;opacity:.8}}
.big{{font-size:1.7rem;font-weight:900;animation:pop .6s ease both}}
</style>
<div class="floaters">{FLOATERS}</div>
""", unsafe_allow_html=True)

st.markdown('<p class="title">⭐ My Daily Routine Adventure ⭐</p>', unsafe_allow_html=True)
st.markdown(f'<p class="tag">{L.QUOTES[date.today().toordinal() % len(L.QUOTES)]}</p>', unsafe_allow_html=True)


# ---------------------------------------------------------------- helpers
def secret(section, key, default=""):
    try:
        return st.secrets[section][key]
    except Exception:
        return default


def send_email(to_addr, subject, body, pdf_bytes, filename):
    host, port = secret("smtp", "host"), int(secret("smtp", "port", 587))
    user, pwd = secret("smtp", "user"), secret("smtp", "password")
    if not (host and user and pwd):
        raise RuntimeError("Email is not set up yet (see .streamlit/secrets.toml.example).")
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = secret("smtp", "from_addr", user), to_addr, subject
    msg.set_content(body)
    msg.add_attachment(pdf_bytes, maintype="application", subtype="pdf", filename=filename)
    with smtplib.SMTP(host, port, timeout=30) as s:
        s.starttls()
        s.login(user, pwd)
        s.send_message(msg)


def mascot_for(pct):
    if pct >= 1:
        return "🦄", "SUPER STAR! Everything done – you are a champion!"
    if pct >= 0.7:
        return "🦁", "Roar! Almost there – you are so brave!"
    if pct >= 0.4:
        return "🦊", "Great going! Keep ticking – you can do it!"
    if pct > 0:
        return "🐥", "Nice start! Every tick gives you XP!"
    return "🐣", "Good day! Tick your first activity to begin!"


def bar_html(pct):
    return f'<div class="bar"><div class="fill" style="width:{int(pct * 100)}%"></div></div>'


ss = st.session_state
ss.setdefault("ver", 0)

tab_today, tab_prog, tab_stick, tab_reward = st.tabs(["📝 Today", "📈 My Progress", "🏅 Sticker Book", "🎁 Rewards"])

# ================================================================= TODAY
with tab_today:
    with st.container(border=True):
        st.markdown('<div class="secbar aboutbar">👦👧 About me</div>', unsafe_allow_html=True)
        a1, a2 = st.columns(2)
        name = a1.text_input("My name", placeholder="Write your name")
        age_class = a2.text_input("Age / Class", placeholder="e.g. 8 years / Class 3")
        a3, a4 = st.columns(2)
        day = a3.date_input("Date", value=date.today(), max_value=date.today())
        parent_email = a4.text_input("Parent’s email", value=secret("app", "default_to"),
                                     placeholder="mom or dad’s email")
        family = st.text_input("Family code (Share With You)", type="password", placeholder="Your family’s secret word",
                               help="Ask your parent. Your name and family code must match the ones they registered.")
        who = L.verify(name, family)
        if not L.registered_children():
            st.warning("No children are registered yet. A parent must add them in secrets.toml (see README).")
        elif name.strip() and family.strip():
            if who:
                st.success(f"✅ Welcome, {who[0]}!")
            else:
                st.error("❌ Name and family code do not match. Please check with your parent.")
        if st.button("🔄 Start a fresh page"):
            ss["ver"] += 1
            ss.pop("result", None)
            st.rerun()
    child = who[1] if who else ""
    hero = st.empty()
    mood = st.radio("How do I feel today?", L.MOODS, horizontal=True,
                    format_func=lambda m: f"{L.MOOD_EMOJI[m]} {m}", key=f"mood{ss['ver']}")

    counts = {}
    for sid, title, _, colr in L.SECTIONS:
        acts = [a for a in L.ACTIVITIES if a[1] == sid]
        n_ok = sum(1 for a in acts if int(ss.get(f"{ss['ver']}_{a[0]}", 0)) >= a[4])
        with st.container(border=True):
            st.markdown(f'<div class="secbar" style="background:linear-gradient(90deg,{colr},{colr}bb)">'
                        f'<span>{title}</span><small>{n_ok}/{len(acts)} ✓</small></div>', unsafe_allow_html=True)
            cols = st.columns(2)
            for j, (aid, _, emo, label, n) in enumerate(acts):
                with cols[j % 2]:
                    key = f"{ss['ver']}_{aid}"
                    if n == 1:
                        counts[aid] = int(st.checkbox(f"{emo} {label}", key=key))
                    else:
                        counts[aid] = st.slider(f"{emo} {label}", 0, n, 0, key=key)
            sec_ids = [a[0] for a in acts]
            if all(counts[i] >= L.ACT[i][4] for i in sec_ids):
                st.markdown('<div class="sec-done">✨ Section complete! +5 bonus XP ✨</div>', unsafe_allow_html=True)

    with st.container(border=True):
        st.markdown('<div class="secbar" style="background:linear-gradient(90deg,#ff5fa2,#ff9ac7)">💛 My heart &amp; mind</div>', unsafe_allow_html=True)
        learned = st.text_input("One new thing I learned today", key=f"l{ss['ver']}")
        kind = st.text_input("One kind thing I did today", key=f"k{ss['ver']}")
        thanks = st.text_input("I am thankful for…", key=f"t{ss['ver']}")
        c1, c2 = st.columns(2)
        screen = c1.slider("📱 Screen time today (hours)", 0.0, 6.0, 1.0, 0.5, key=f"sc{ss['ver']}")
        sleep = c2.slider("😴 Hours I slept last night", 5.0, 13.0, 9.0, 0.5, key=f"sl{ss['ver']}")
    note = st.text_area("Parent’s note (optional)", key=f"n{ss['ver']}")

    live = L.score(counts)
    emo, msg = mascot_for(live["pct"])
    hero.markdown(
        f'<div class="hero"><div class="mascot">{emo}</div><div class="bubble"><b>{msg}</b>'
        f'{bar_html(live["pct"])}<div class="chips"><span>✅ {live["n_done"]}/{live["total"]} done</span>'
        f'<span>⚡ {live["xp"]} XP today</span></div></div></div>', unsafe_allow_html=True)

    if st.button("🚀 Submit my report", type="primary", width="stretch"):
        if not who:
            st.error("🔒 Name and family code do not match, so the report was NOT submitted. "
                     "Please check the “About me” box.")
        elif not parent_email.strip():
            st.error("Please add the parent’s email in the “About me” box.")
        else:
            iso = day.isoformat()
            hist = {r["day"]: r["pct"] for r in L.history(child)}
            before = L.total_xp(child, exclude_day=iso)
            hist[iso] = live["pct"]
            streak = L.streak_from(hist, day)
            badges = L.day_badges(live["done"], live["pct"])
            badges += [b[0] for b in L.STREAK_BADGES if streak >= b[4] and live["pct"] >= 0.8]
            extras = dict(learned=learned, kind=kind, thanks=thanks, screen=screen, sleep=sleep, note=note)
            db_msg = None
            try:
                L.save_report(child, iso, counts, mood, live["xp"], live["pct"], badges, extras)
            except Exception as e:  # still give the PDF/email even if the database is down
                db_msg = f"Could not save progress to the database: {e}"
            after = before + live["xp"]
            lvl_before, lvl_after = L.level_for(before), L.level_for(after)
            stats = dict(xp=live["xp"], pct=live["pct"], n_done=live["n_done"], total=live["total"],
                         level=lvl_after, streak=streak, badges=badges, total_xp=after)
            child_name = who[0]
            date_str = day.strftime("%d %b %Y")
            pdf = build_pdf(child_name, date_str, age_class, mood, counts, extras, stats)
            fname = f"routine_{child_name.replace(' ', '_')}_{iso}.pdf"
            res = dict(pdf=pdf, fname=fname, stats=stats, leveled=lvl_after[0] > lvl_before[0], email=None, db=db_msg)
            try:
                send_email(parent_email.strip(), f"Daily Routine Report - {child_name} - {date_str}",
                           f"Hello,\n\n{child_name} finished {live['n_done']} of {live['total']} activities on "
                           f"{date_str} and earned {live['xp']} XP (streak: {streak} day(s)).\n"
                           "The full report is attached.\n\n- My Daily Routine Adventure", pdf, fname)
                res["email"] = ("ok", f"Report emailed to {parent_email.strip()} 📧")
            except Exception as e:
                res["email"] = ("err", f"Could not send email: {e}")
            ss["result"] = res
            if live["pct"] >= 0.8:
                st.balloons()
            if live["pct"] >= 1:
                st.snow()

    res = ss.get("result")
    if res:
        s = res["stats"]
        _, (_, lname, lemo), _ = s["level"]
        st.markdown(f'<div class="big">🎉 You earned {s["xp"]} XP! &nbsp; 🔥 Streak: {s["streak"]} day(s)</div>',
                    unsafe_allow_html=True)
        if res["leveled"]:
            st.success(f"🆙 LEVEL UP! You are now a {lemo} {lname}!")
        if s["badges"]:
            st.markdown(f'<div class="big">🎁 You won {len(s["badges"])} scratch card(s)!</div>'
                        '<div class="tag">Open the 🏅 Sticker Book tab and scratch to see your sticker!</div>',
                        unsafe_allow_html=True)
        if res["db"]:
            st.error(res["db"])
        kind_, text = res["email"]
        (st.info if kind_ == "ok" else st.warning)(text)
        st.download_button("⬇️ Download my PDF report", res["pdf"], file_name=res["fname"],
                           mime="application/pdf", width="stretch")

# ================================================================= PROGRESS
with tab_prog:
    st.markdown('<div class="secbar" style="background:linear-gradient(90deg,#54a0ff,#8e7cf3)">'
                '🔎 Find my history</div>', unsafe_allow_html=True)
    with st.form("find_history"):
        q1, q2 = st.columns(2)
        q_name = q1.text_input("Child’s name", value=name)
        q_code = q2.text_input("Family code", type="password", value=family)
        t = date.today()
        q_range = st.date_input("Date range (from – to)", value=(t - timedelta(days=29), t), max_value=t)
        go = st.form_submit_button("🔍 Search", width="stretch")
    if go:
        ss["find"] = dict(name=q_name, code=q_code, range=q_range)
    f = ss.get("find")
    if f:
        who_q = L.verify(f["name"], f["code"])
        if not who_q:
            st.error("❌ Name and family code do not match. Please check and try again.")
        else:
            disp, key = who_q
            rng = f["range"]
            rng = list(rng) if isinstance(rng, (tuple, list)) else [rng]
            start, end = rng[0], rng[-1]
            all_hist = L.history(key)
            hist = [r for r in all_hist if start.isoformat() <= r["day"] <= end.isoformat()]

            total = sum(r["xp"] for r in all_hist)
            _, (_, lname, lemo), nxt = L.level_for(total)
            hmap = {r["day"]: r["pct"] for r in all_hist}
            s0 = date.today() if hmap.get(date.today().isoformat(), 0) >= .8 else date.today() - timedelta(days=1)
            m = st.columns(3)
            m[0].metric("Level", f"{lemo} {lname}")
            m[1].metric("Total XP (all time)", total)
            m[2].metric("🔥 Streak", f"{L.streak_from(hmap, s0)} day(s)")
            if nxt:
                st.markdown(f"**{nxt - total} XP to the next level**" + bar_html(total / nxt), unsafe_allow_html=True)

            st.subheader(f"📅 {disp}: {start.strftime('%d %b %Y')} – {end.strftime('%d %b %Y')}")
            if not hist:
                st.info("No reports found in this date range.")
            else:
                n = len(hist)
                labels = [date.fromisoformat(r["day"]).strftime("%d %b") for r in hist]
                num = lambda r, k: float(r["extras"].get(k) or 0)
                tot_xp = sum(r["xp"] for r in hist)
                avg_pct = round(sum(r["pct"] for r in hist) / n * 100)
                charts.render("kpi", "", dict(items=[
                    dict(icon="📅", label="Days reported", value=n, c0="#54a0ff", c1="#8e7cf3"),
                    dict(icon="⚡", label="XP earned", value=tot_xp, c0="#ff9f43", c1="#ff5fa2"),
                    dict(icon="🎯", label="Avg completed", value=avg_pct, suffix="%", c0="#1dd1a1", c1="#10ac84"),
                    dict(icon="🏆", label="Perfect days", value=sum(1 for r in hist if r["pct"] >= 1), c0="#feca57", c1="#ff9f43"),
                    dict(icon="📱", label="Avg screen (h)", value=round(sum(num(r, "screen") for r in hist) / n, 1), dec=1, c0="#ff6b6b", c1="#ee5a24"),
                    dict(icon="😴", label="Avg sleep (h)", value=round(sum(num(r, "sleep") for r in hist) / n, 1), dec=1, c0="#a29bfe", c1="#6c5ce7"),
                ]), height=260)

                df = pd.DataFrame({
                    "Date": [r["day"] for r in hist],
                    "Mood": [L.MOOD_EMOJI.get(r["mood"], "") + " " + (r["mood"] or "") for r in hist],
                    "Completed %": [round(r["pct"] * 100) for r in hist],
                    "XP": [r["xp"] for r in hist],
                    "Screen (h)": [r["extras"].get("screen", "") for r in hist],
                    "Sleep (h)": [r["extras"].get("sleep", "") for r in hist],
                    "Learned": [r["extras"].get("learned", "") for r in hist],
                    "Kind thing": [r["extras"].get("kind", "") for r in hist],
                    "Thankful for": [r["extras"].get("thanks", "") for r in hist],
                })

                # --- animated charts ---
                charts.render("xp", "⚡ XP & completion (⭐ = perfect day)",
                              dict(labels=labels, xp=[r["xp"] for r in hist],
                                   pct=[round(r["pct"] * 100) for r in hist]), height=400)
                sec_vals = []
                for sid, _, _, _ in L.SECTIONS:
                    ids = [a for a in L.ACTIVITIES if a[1] == sid]
                    day_fracs = [sum(1 for a in ids if r["counts"].get(a[0], 0) >= a[4]) / len(ids) for r in hist]
                    sec_vals.append(round(sum(day_fracs) / n * 100))
                mood_n = {}
                for r in hist:
                    mood_n[r["mood"]] = mood_n.get(r["mood"], 0) + 1
                mood_col = {
    # Positive
    "Happy": "#feca57", "Excited": "#ff6b81","Proud": "#ff9f43","Loved": "#fd79a8","Silly": "#fab1a0",
    # Focus and energy
    "Focused": "#0abde3","Motivated": "#ee5253","Determined": "#e17055","Curious": "#00cec9", "Creative": "#a55eea","Brave": "#f79f1f","Confident": "#5f27cd","Thankful": "#1dd1a1",
    # Calm and neutral
    "Calm": "#48dbfb","Okay": "#54a0ff","Sleepy": "#a29bfe","Tired": "#b2bec3", "Bored": "#dfe6e9",
    # Difficult feelings
    "Sad": "#a4b0be","Angry": "#d63031", "Scared": "#6c5ce7", "Worried": "#fdcb6e", "Shy": "#ffbe76", "Grumpy": "#834d3b",
}
                g1, g2 = st.columns(2)
                with g1:
                    charts.render("radar", "🎯 My strong areas",
                                  dict(labels=["Morning", "School", "After school", "Bedtime"], values=sec_vals), height=380)
                with g2:
                    charts.render("mood", "😊 How I felt",
                                  dict(labels=[f"{L.MOOD_EMOJI.get(m, '')} {m}" for m in mood_n], values=list(mood_n.values()),
                                       colors=[mood_col.get(m, "#dfe6e9") for m in mood_n], total=n), height=380)
                charts.render("sleep", "🌙 Sleep vs 📱 screen time",
                              dict(labels=labels, sleep=[num(r, "sleep") for r in hist],
                                   screen=[num(r, "screen") for r in hist]), height=380)
    else:
        st.caption("Enter the child’s name, the family code and a date range, then press Search.")

# ================================================================= STICKERS
with tab_stick:
    if not child:
        st.info("Enter your name and family code in the “About me” box on the Today tab (they must match).")
    else:
        earned = {}
        for r in L.history(child):
            for bd in r["badges"]:
                earned[bd] = earned.get(bd, 0) + 1
        opened = L.get_opened(child)
        waiting = [bd for bd in earned if earned[bd] > opened.get(bd, 0)]
        allb = [(b[0], b[1], b[2], b[3]) for b in L.BADGES] + [(b[0], b[1], b[2], b[3]) for b in L.STREAK_BADGES]

        if waiting:
            st.markdown(f'<div class="big">🎁 {len(waiting)} scratch card(s) waiting for you!</div>', unsafe_allow_html=True)
            st.caption("Scratch the silver with your finger or mouse to find your sticker. "
                       "Then press “Put in my book”.")
            cols = st.columns(3)
            for i, bid in enumerate(waiting):
                em, nm, how = L.BADGE_INFO[bid]
                with cols[i % 3]:
                    scratch_card(em, nm, how)
                    if st.button("📖 Put in my book", key=f"keep_{bid}", width="stretch"):
                        L.set_opened(child, bid, earned[bid])
                        st.rerun()
                if i % 3 == 2:
                    cols = st.columns(3)
            st.divider()
        else:
            st.caption("Finish activities to win scratch cards. Collect all the stickers! 🏅")

        st.subheader("📖 My Sticker Book")
        cols = st.columns(3)
        for i, (bid, em, nm, how) in enumerate(allb):
            n = earned.get(bid, 0)
            if n and bid in waiting and opened.get(bid, 0) == 0:
                card = (f'<div class="sticker locked"><span class="em">🎁</span><br><b>Mystery sticker</b>'
                        f'<small>Scratch your card above!</small></div>')
            else:
                card = (f'<div class="sticker {"" if n else "locked"}"><span class="em">{em}</span><br><b>{nm}</b>'
                        f'<small>{how}</small><small>{"×" + str(n) if n else "🔒 not yet"}</small></div>')
            cols[i % 3].markdown(card, unsafe_allow_html=True)
            if i % 3 == 2:
                cols = st.columns(3)

# ================================================================= REWARDS
with tab_reward:
    if not child:
        st.info("Enter your name and family code in the “About me” box on the Today tab (they must match).")
    else:
        total = L.total_xp(child)
        goal = L.get_reward(child)
        if goal:
            got = max(total - goal["baseline"], 0)
            p = min(got / goal["target"], 1)
            st.markdown(f'<div class="big">🎁 {goal["reward"]}</div>{bar_html(p)}', unsafe_allow_html=True)
            st.write(f"{got} / {goal['target']} XP")
            if p >= 1:
                st.success("🎉 Reward unlocked! Ask mom or dad to give it to you!")
        else:
            st.info("No reward set yet. Ask your parent to set one below!")
        with st.expander("👨‍👩‍👧 Parent corner – set a reward"):
            r_text = st.text_input("Reward (e.g. Ice-cream trip, new story book)", value=goal["reward"] if goal else "")
            r_target = st.number_input("XP needed", 100, 5000, goal["target"] if goal else 500, 50)
            if st.button("Save reward & restart the XP count") and r_text.strip():
                L.set_reward(child, r_text.strip(), int(r_target), total)
                st.rerun()

# ---------------------------------------------------------------- footer
st.divider()
if ss.get("db_error"):
    st.warning(f"Database problem: {ss.pop('db_error')}")
st.caption("☁️ Progress is saved." if L.backend_name() == "supabase"
           else "💾 Progress is not saved so try later to submit or download your PDF report.")
