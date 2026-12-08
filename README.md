# My Daily Routine Adventure (Streamlit)

1. `pip install -r requirements.txt`
2. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and add your email details
   (Gmail: turn on 2-step verification, then create an App password).
3. `streamlit run app.py`

Files: app.py (screens & animation) | logic.py (activities, XP, badges, history) | report.py (PDF)

Progress is saved in `routine.db` next to the app. On Streamlit Community Cloud this file is
reset when the app restarts, so for long-term history run it on your own PC/server or ask for a
Google Sheets / Supabase version.
