"""
KindSpace - Digital Safety & Emotional Wellbeing
SparkX Junior | Generative AI track | Prompt J2

Run with:   streamlit run app.py
"""

import time
import streamlit as st
from google import genai
from google.genai import types

# ---------------------------------------------------------------
# Settings you can change
# ---------------------------------------------------------------
MODEL_NAME = "gemini-3.5-flash-lite"   # if you get a "model not found" error, use the model name Google suggests in the error

# ---------------------------------------------------------------
# AI instructions (system prompts) - the "brain" of each mode
# ---------------------------------------------------------------
PAUSE_PROMPT = """
You are KindSpace, a friendly helper for students aged 11-14 in India.
The user will give you a message they want to post or send online.
Messages may be in English, Hindi or Hinglish. Reply in simple English.

Reply in EXACTLY this format:
RATING: KIND or COULD HURT or HURTFUL
FEELING: 1-2 short sentences on how the person receiving it might feel.
KINDER: a kinder version that keeps the user's real point (if the message is already kind, say why it is nice instead).
TIP: one short, encouraging tip.

Rules: be warm and encouraging, never shame or lecture the user.
Disagreeing politely is fine - only flag insults, mocking, exclusion, threats, or rude tone.
"""

SUPPORT_PROMPT = """
You are KindSpace, a caring and calm helper for students aged 11-14 in India.
The user has received a hurtful message or is being treated badly online.
Your reply must:
1. Start by showing you understand how they feel. Never blame them.
2. Help them name their feeling in simple words.
3. Suggest calm next steps: don't reply in anger, take a screenshot as proof,
   block or report the person, mute the chat, and talk to a trusted adult
   (parent, teacher, school counsellor).
4. Keep it short (under 150 words), warm, and in simple English.

SAFETY RULE: if the message involves threats, blackmail, sharing private photos,
stalking, or the user talks about hurting themselves, clearly tell them to tell
a parent or teacher RIGHT NOW, and share:
- National Cyber Crime Helpline: 1930 / cybercrime.gov.in
- Tele-MANAS (free mental health support): 14416
"""

SCENARIO_PROMPT = """
You are KindSpace, running an empathy game for students aged 11-14.
Create ONE short, realistic online situation (3-4 sentences) that a middle-school
student in India might face - for example in a class WhatsApp group, gaming chat,
or Instagram comments. Someone is being left out, mocked, or treated unfairly.
End with: "What would you do?"
Do not give the answer. Keep it age-appropriate - no violence or adult topics.
"""

FEEDBACK_PROMPT = """
You are KindSpace, giving feedback in an empathy game for students aged 11-14.
You will see a situation and the student's answer.
Reply with:
SCORE: a number from 1 to 5 (5 = very kind and safe choice)
FEEDBACK: 2-3 encouraging sentences. Praise what was good, and gently suggest
what could make it even kinder or safer (e.g. checking on the hurt person
privately, not forwarding the post, telling an adult if it is serious).
"""

# ---------------------------------------------------------------
# Page setup
# ---------------------------------------------------------------
st.set_page_config(page_title="KindSpace", page_icon="💚", layout="centered")

if "streak" not in st.session_state:
    st.session_state.streak = 0
if "scenario" not in st.session_state:
    st.session_state.scenario = ""

# ---------------------------------------------------------------
# API key: from .streamlit/secrets.toml, or typed in the sidebar
# ---------------------------------------------------------------
api_key = ""
try:
    api_key = st.secrets["GEMINI_API_KEY"]
except Exception:
    pass

with st.sidebar:
    st.header("⚙️ Setup")
    if not api_key:
        api_key = st.text_input("Gemini API key", type="password")
    else:
        st.success("API key loaded ✅")
    st.divider()
    st.metric("💚 Kindness streak", st.session_state.streak)
    st.caption("You earn a point every time you choose the kinder version of a message.")
    st.divider()
    st.caption("🔒 Privacy: KindSpace does not save your messages.")
    st.caption("🆘 Cyber Crime Helpline: **1930** · cybercrime.gov.in")
    st.caption("🧠 Tele-MANAS (mental health): **14416**")


def ask_ai(system_prompt: str, user_text: str) -> str:
    """Send text to Gemini with the given instructions and return its reply."""
    if not api_key:
        st.error("Please add your Gemini API key in the sidebar first.")
        st.stop()
    client = genai.Client(api_key=api_key)
    last_error = None
    for attempt in range(3):  # try up to 3 times if Google's server is busy
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=user_text,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    temperature=0.7,
                ),
            )
            return response.text or ""
        except Exception as e:
            last_error = e
            msg = str(e)
            if "API_KEY_INVALID" in msg or "API key not valid" in msg:
                st.error("🔑 The API key isn't working. Please check it and try again.")
                st.stop()
            time.sleep(2 * (attempt + 1))
    st.warning("😅 The AI is very busy right now. Please wait a few seconds and click the button again.")
    st.caption(f"Details: {type(last_error).__name__}")
    st.stop()


def get_field(reply: str, name: str) -> str:
    """Pull out a line like 'RATING: KIND' from the AI reply."""
    for line in reply.splitlines():
        if line.strip().upper().startswith(name + ":"):
            return line.split(":", 1)[1].strip()
    return ""


# ---------------------------------------------------------------
# Header
# ---------------------------------------------------------------
st.title("💚 KindSpace")
st.subheader("Think kind. Post kind. Feel safe online.")

tab1, tab2, tab3 = st.tabs(["✋ Pause Before You Post", "🫂 Someone Was Mean to Me", "👟 Walk in Their Shoes"])

# ---------------------------------------------------------------
# Mode 1: Pause Before You Post
# ---------------------------------------------------------------
with tab1:
    st.write("Type a message you're about to send. KindSpace will check how it might feel to the other person.")
    msg = st.text_area("Your message", placeholder="e.g. lol ur drawing looks like a 2 year old made it", key="pause_msg")

    if st.button("Check my message", type="primary"):
        if msg.strip():
            with st.spinner("Thinking about how this might feel..."):
                reply = ask_ai(PAUSE_PROMPT, msg)
            rating = get_field(reply, "RATING").upper()
            feeling = get_field(reply, "FEELING")
            kinder = get_field(reply, "KINDER")
            tip = get_field(reply, "TIP")

            if "HURTFUL" in rating:
                st.error("🔴 This could really hurt someone")
            elif "COULD" in rating:
                st.warning("🟡 This might hurt someone")
            elif "KIND" in rating:
                st.success("🟢 This looks kind!")

            if feeling:
                st.markdown(f"**💭 How they might feel:** {feeling}")
            if kinder:
                st.markdown(f"**✨ Kinder version:** {kinder}")
            if tip:
                st.info(f"💡 {tip}")
            if not (feeling or kinder):
                st.write(reply)  # fallback if the AI used a different format

            st.session_state.last_kinder = kinder
        else:
            st.warning("Please type a message first.")

    if st.session_state.get("last_kinder"):
        if st.button("💚 I'll use the kinder version"):
            st.session_state.streak += 1
            st.session_state.last_kinder = ""
            st.balloons()
            st.rerun()

# ---------------------------------------------------------------
# Mode 2: Someone Was Mean to Me
# ---------------------------------------------------------------
with tab2:
    st.write("Got a hurtful message? You're not alone. Paste it or describe what happened.")
    hurt = st.text_area("What happened?", placeholder="e.g. Someone in my class group keeps posting memes making fun of my voice", key="hurt_msg")

    if st.button("Help me with this", type="primary"):
        if hurt.strip():
            with st.spinner("Listening..."):
                reply = ask_ai(SUPPORT_PROMPT, hurt)
            st.markdown(reply)
            st.divider()
            st.caption("Remember: it's never your fault. A trusted adult can always help. 💚")
        else:
            st.warning("Please tell me what happened first.")

# ---------------------------------------------------------------
# Bonus: Walk in Their Shoes (empathy game)
# ---------------------------------------------------------------
with tab3:
    st.write("Practise being an upstander! Read the situation and decide what you'd do.")

    if st.button("🎲 Give me a situation"):
        with st.spinner("Creating a situation..."):
            st.session_state.scenario = ask_ai(SCENARIO_PROMPT, "Create a new situation.")

    if st.session_state.scenario:
        st.info(st.session_state.scenario)
        answer = st.text_area("What would you do?", key="game_answer")
        if st.button("Submit my answer", type="primary"):
            if answer.strip():
                with st.spinner("Checking..."):
                    reply = ask_ai(
                        FEEDBACK_PROMPT,
                        f"Situation: {st.session_state.scenario}\n\nStudent's answer: {answer}",
                    )
                score = get_field(reply, "SCORE")
                feedback = get_field(reply, "FEEDBACK")
                if score:
                    digits = "".join(c for c in score if c.isdigit())[:1]
                    n = int(digits) if digits else 0
                    st.markdown(f"### Empathy score: {'💚' * n}{'🤍' * (5 - n)}")
                st.write(feedback or reply)
            else:
                st.warning("Please write your answer first.")

st.divider()
st.caption("Built for SparkX 2026 · KindSpace uses Generative AI to make the internet kinder.")
