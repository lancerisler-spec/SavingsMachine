import math
import pandas as pd
import streamlit as st

# ----------------------------
# Page config + custom style
# ----------------------------
st.set_page_config(
    page_title="Financial Access – Savings Planner",
    page_icon="💸",
    layout="centered"
)

st.markdown(
    """
    <style>
    /* Overall Background */
    body {
        background-color: #f7faf7 !important; /* soft off-white/green */
    }
    .main .block-container {
        padding-top: 1.5rem;
        padding-bottom: 3rem;
        max-width: 900px;
    }

    /* Light, uplifting green card */
    .fa-card {
        background: #e8f9e9;                 /* light mint green */
        border-radius: 18px;
        padding: 1.2rem 1.4rem;
        border: 1px solid #c4e8c7;           /* soft green border */
        box-shadow: 0px 2px 6px rgba(0,0,0,0.06);
        margin-bottom: 1rem;
    }

    /* CHIPS */
    .fa-chip {
        display: inline-block;
        padding: 0.25rem 0.7rem;
        border-radius: 999px;
        font-size: 0.7rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        background: #c9f7cf;                 /* leafy green */
        color: #146f27;                      /* deep natural green */
        border: 1px solid #93e5a2;
        margin-bottom: 0.3rem;
    }

    /* TITLES */
    .main-title {
        font-size: 2.3rem;
        font-weight: 700;
        margin-bottom: 0.1rem;
        color: #244c2c;    /* darker forest green */
    }
    .subtitle {
        color: #4d6a52;   /* readable muted green */
        font-size: 1rem;
        margin-bottom: 1.3rem;
    }
    .section-title {
        font-size: 1.1rem;
        font-weight: 600;
        margin-top: 0.8rem;
        margin-bottom: 0.4rem;
        color: #244c2c;  /* deep green */
    }

    /* Metric cards (goal amount, months, etc.) */
    div[data-testid="stMetricValue"] {
        color: #1e3e24 !important;  /* readable dark green text */
        font-weight: 700 !important;
    }

    div[data-testid="stMetricLabel"] {
        color: #385d3f !important;  /* darker readable label */
        font-weight: 500 !important;
    }

    /* Metric container card background */
    .stMetric {
        background: #e8f9e9 !important;      /* match light green card theme */
        border-radius: 15px !important;
        padding: 0.8rem !important;
        border: 1px solid #c4e8c7 !important;
        box-shadow: 0px 2px 4px rgba(0,0,0,0.05);
        color: #1e3e24 !important;
    }

    /* Buttons (friendly green/blue gradient) */
    .stButton>button {
        border-radius: 999px;
        padding: 0.5rem 1.2rem;
        background: linear-gradient(135deg, #22c55e, #2dd4bf);
        color: white;
        font-weight: 600;
        border: none;
        font-size: 1rem;
        box-shadow: 0px 2px 5px rgba(0,0,0,0.12);
    }
    .stButton>button:hover {
        filter: brightness(1.05);
    }

    /* Improve text contrast globally */
    p, label, span, .stMarkdown, .stTextInput label {
        color: #1e3e24 !important;  /* rich readable greenish-black */
        font-weight: 450;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ----------------------------
# Sidebar: mission + vibe
# ----------------------------
st.sidebar.markdown("### 💚 Financial Access")
st.sidebar.write(
    "This tool is built to make money decisions **simple and kind**, especially for "
    "people who haven’t had access to financial coaching."
)
st.sidebar.write(
    "- No jargon\n"
    "- No products to sell\n"
    "- Just clear, small steps you can actually take"
)
st.sidebar.write("Use rough estimates if you’re not sure of exact numbers — this is a starting point, not a test.")

# ----------------------------
# Header
# ----------------------------
st.markdown('<div class="fa-chip">For everyday people, not Wall Street</div>', unsafe_allow_html=True)
st.markdown('<div class="main-title">Savings Goal Planner</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">Answer a few quick questions. We’ll give you a simple monthly savings number and '
    'a short action plan that fits your reality.</div>',
    unsafe_allow_html=True
)

st.markdown('<div class="fa-card">', unsafe_allow_html=True)

# =====================================================
# STEP 1 – GOAL BASICS (with dropdown helpers)
# =====================================================
st.markdown('<div class="section-title">Step 1 · What are you trying to do?</div>', unsafe_allow_html=True)

goal_type = st.selectbox(
    "Pick the goal that is closest to what you want:",
    [
        "Build a small emergency cushion",
        "Save for a move / deposit",
        "Buy a used car",
        "Pay off a chunk of debt",
        "Buy something important (laptop, tools, etc.)",
        "Other / custom goal",
    ],
)

custom_goal_name = ""
if goal_type == "Other / custom goal":
    custom_goal_name = st.text_input("In your own words, what are you saving for?")
    display_goal_name = custom_goal_name or "Your goal"
else:
    display_goal_name = goal_type

# Suggested amounts + timelines (very rough, just to guide)
suggested_amount = None
suggested_months = None

if goal_type == "Build a small emergency cushion":
    suggested_amount = 1000.0
    suggested_months = 12
elif goal_type == "Save for a move / deposit":
    suggested_amount = 2000.0
    suggested_months = 10
elif goal_type == "Buy a used car":
    suggested_amount = 6000.0
    suggested_months = 24
elif goal_type == "Pay off a chunk of debt":
    suggested_amount = 1500.0
    suggested_months = 12
elif goal_type == "Buy something important (laptop, tools, etc.)":
    suggested_amount = 900.0
    suggested_months = 8

time_choice = st.selectbox(
    "When would you *like* to reach this goal?",
    [
        "In the next 3 months",
        "In about 6 months",
        "In about 1 year",
        "In about 2 years",
        "I’m flexible / not sure",
    ],
)

time_choice_to_months = {
    "In the next 3 months": 3,
    "In about 6 months": 6,
    "In about 1 year": 12,
    "In about 2 years": 24,
    "I’m flexible / not sure": suggested_months or 12,
}
months_to_goal = time_choice_to_months[time_choice]

col_ga, col_ca = st.columns(2)
with col_ga:
    goal_amount = st.number_input(
        "Goal amount ($)",
        min_value=0.0,
        value=float(suggested_amount or 0.0),
        help="Rough estimate is totally okay.",
    )
with col_ca:
    current_savings = st.number_input(
        "Already saved toward this goal ($)",
        min_value=0.0,
        value=0.0,
    )

# =====================================================
# STEP 2 – MONEY PICTURE (dropdowns + numbers)
# =====================================================
st.markdown('<div class="section-title">Step 2 · Your monthly money picture</div>', unsafe_allow_html=True)

# Simple range dropdowns to help people estimate
income_band = st.selectbox(
    "About how much do you bring home each month (after taxes)?",
    [
        "Under $1,000",
        "$1,000 – $2,000",
        "$2,000 – $3,000",
        "$3,000 – $4,000",
        "$4,000 – $5,500",
        "Over $5,500",
        "I know my exact number",
    ],
)

exact_income = 0.0
if income_band == "I know my exact number":
    exact_income = st.number_input("Monthly take-home income ($)", min_value=0.0, step=50.0)
else:
    band_midpoints = {
        "Under $1,000": 800,
        "$1,000 – $2,000": 1500,
        "$2,000 – $3,000": 2500,
        "$3,000 – $4,000": 3500,
        "$4,000 – $5,500": 4750,
        "Over $5,500": 6000,
    }
    exact_income = float(band_midpoints[income_band])

expense_band = st.selectbox(
    "About how much do you spend on essentials each month? (rent, food, gas, minimum payments)",
    [
        "Under $800",
        "$800 – $1,200",
        "$1,200 – $1,800",
        "$1,800 – $2,500",
        "Over $2,500",
        "I know my exact number",
    ],
)

exact_expenses = 0.0
if expense_band == "I know my exact number":
    exact_expenses = st.number_input("Monthly essential expenses ($)", min_value=0.0, step=25.0)
else:
    expense_midpoints = {
        "Under $800": 650,
        "$800 – $1,200": 1000,
        "$1,200 – $1,800": 1500,
        "$1,800 – $2,500": 2150,
        "Over $2,500": 2700,
    }
    exact_expenses = float(expense_midpoints[expense_band])

income_stability = st.selectbox(
    "How steady does your income feel right now?",
    [
        "Very steady (similar every month)",
        "Mostly steady (some changes)",
        "Unsteady (changes a lot / gig work)",
    ],
)

saving_feeling = st.selectbox(
    "Be honest: how hard does it feel to save money each month?",
    [
        "Pretty hard right now",
        "Manageable if I’m intentional",
        "I’m already saving regularly",
    ],
)

st.markdown('</div>', unsafe_allow_html=True)  # close fa-card

st.markdown("")

# =====================================================
# CALCULATION
# =====================================================
if st.button("💡 Build my savings plan"):
    # money math
    remaining = max(goal_amount - current_savings, 0)
    required_monthly = remaining / months_to_goal if months_to_goal > 0 else 0
    free_cash_flow = exact_income - exact_expenses

    st.markdown('<div class="fa-card">', unsafe_allow_html=True)

    # Top metrics
    col1, col2, col3 = st.columns(3)
    col1.metric("Goal amount", f"${goal_amount:,.0f}")
    col2.metric("Still to save", f"${remaining:,.0f}")
    col3.metric("Months to goal", f"{months_to_goal}")

    st.markdown('<div class="section-title">Your monthly savings number</div>', unsafe_allow_html=True)
    st.write(
        f"To reach **{display_goal_name}** in **{months_to_goal} months**, you’d need to set aside about "
        f"**${required_monthly:,.0f} per month**."
    )

    st.write(
        f"Based on your answers, you have about **${free_cash_flow:,.0f} left** after essentials each month "
        "(this can be off a bit — it’s just a estimate to get you started)."
    )

    # Feasibility message
    feasible = required_monthly <= free_cash_flow and free_cash_flow > 0

    if free_cash_flow <= 0:
        st.error(
            "Right now, there isn’t much (or any) room left after essentials. "
            "Before focusing on this specific goal, the mission is usually: **stabilize the month-to-month first**."
        )
        action_label = "Starter focus"
        bullets = [
            "Track where your money is going for 1–2 months (no shame, just data).",
            "Look for 1–2 small costs you could reduce, even $10–$20.",
            "If possible, look for one small way to boost income (extra shift, side gig, selling unused items).",
        ]
    elif feasible:
        st.success("✅ This plan looks **doable** with your current numbers.")

        action_label = "Your 3-step action plan"
        bullets = [
            f"1. Aim to move **${required_monthly:,.0f}** into a separate “{display_goal_name}” account each month.",
            f"2. Set up an automatic transfer on payday so you don’t have to think about it.",
            "3. Check in once a month and celebrate any progress — even if you don’t hit the exact number.",
        ]
    else:
        st.warning("⚠️ With your current numbers, this goal is **tight** for that timeline.")

        # Recalculate extended timeline and affordable goal
        if free_cash_flow > 0:
            extended_months = math.ceil(remaining / free_cash_flow)
        else:
            extended_months = None
        affordable_goal = free_cash_flow * months_to_goal + current_savings

        action_label = "Your 3-step action plan"
        bullets = [
            f"1. If you keep this timeline, a more realistic target is around **${affordable_goal:,.0f}**.",
            (
                f"2. If you want to keep the full ${goal_amount:,.0f} goal, stretching the timeline to "
                f"about **{extended_months} months** would match your budget better."
                if extended_months
                else "2. Any extra breathing room in your monthly budget (even $20–$30) will help this goal happen."
            ),
            "3. Pick one small expense to trim **or** one way to slightly increase income — not both at once.",
        ]

    # ---------------------------------
    # Time horizon → where to keep money
    # ---------------------------------
    if months_to_goal <= 9:
        horizon = "Short-term goal (under ~9 months)"
        storage = "Mostly **high-yield savings** or a basic savings account so the money is safe and ready."
    elif 9 < months_to_goal <= 36:
        horizon = "Medium-term goal (around 9–36 months)"
        storage = (
            "A mix of **high-yield savings** and maybe some **conservative bond funds** if you’re comfortable with "
            "small ups and downs."
        )
    else:
        horizon = "Long-term-ish goal (over 3 years)"
        storage = (
            "You have more time. Some people keep part in savings for safety and part in **diversified stock funds** "
            "for growth. Risk still exists, so only do this if you’re okay with ups and downs."
        )

    # ---------------------------------
    # Simple projection chart
    # ---------------------------------
    st.markdown('<div class="section-title">How your savings could grow</div>', unsafe_allow_html=True)

    # Build a simple projection using required_monthly (even if tight)
    months_list = list(range(0, months_to_goal + 1))
    balances = [current_savings + required_monthly * m for m in months_list]
    df = pd.DataFrame({"Month": months_list, "Projected balance ($)": balances}).set_index("Month")
    st.line_chart(df)

    st.caption(
        "This simple chart assumes you save the same amount each month and ignores interest. "
        "Real life will bounce around this line — that’s okay."
    )

    # ---------------------------------
    # Final concise recommendation block
    # ---------------------------------
    st.markdown('<div class="section-title">Quick summary (no jargon)</div>', unsafe_allow_html=True)

    st.markdown(f"**Time horizon:** {horizon}")
    st.markdown(f"**Where to keep this money (educational only):** {storage}")

    st.markdown(f"**{action_label}:**")
    for b in bullets:
        st.markdown(f"- {b}")

    st.caption(
        "This tool is for **education**, not personalized investment advice. "
        "You are the expert on your own life — take what helps and ignore what doesn’t."
    )

    st.markdown('</div>', unsafe_allow_html=True)  # close fa-card

else:
    st.info("Fill in the steps above, then click **“Build my savings plan”** for a short, clear action plan.")



