import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(
    page_title="AMARIS Customer Intelligence",
    page_icon="💎",
    layout="wide"
)
# AMARIS BRAND STYLING
st.markdown("""
<style>

/* Background */
.stApp {
    background-color: #FFFFFF;
}

/* Headings */
h1, h2, h3 {
    color: #171477 !important;
    font-family: Georgia, serif !important;
}

/* Body text */
p, label {
    color: #222222;
}

/* Buttons */
.stButton > button {
    background-color: #171477;
    color: white;
    border-radius: 0px;
    border: 1px solid #171477;
    padding: 12px 24px;
}

/* Button hover */
.stButton > button:hover {
    background-color: white;
    color: #171477;
    border: 1px solid #171477;
}

/* Metric cards */
div[data-testid="stMetric"] {
    background-color: white;
    border: 1px solid #E5E5E5;
    padding: 18px;
    border-radius: 0px;
}

</style>
""", unsafe_allow_html=True)
# ---------- Load AMARIS catalogue ----------
@st.cache_data
def load_catalogue():
    file_path = Path(__file__).parent / "amaris_products.xlsx"
    df = pd.read_excel(file_path, sheet_name="Product_Catalogue")

    essential_columns = [
        "Product_ID", "Product_Name", "Product_URL",
        "Product_Category", "Price_INR", "Collection",
        "Occasion", "Metal", "Gemstone", "Design_Style"
    ]
    df = df[essential_columns].copy()
    df["Price_INR"] = pd.to_numeric(df["Price_INR"], errors="coerce")
    return df

try:
    amaris_products = load_catalogue()
except Exception as e:
    st.error(
        "I couldn't load amaris_products.xlsx. Check that the Excel file "
        "is in the same GitHub repository folder as app.py and that its "
        "sheet is named Product_Catalogue."
    )
    st.exception(e)
    st.stop()


# ---------- Page heading ----------
st.markdown("""
<div style="text-align:center; padding:25px 0 10px 0;">
    <h1 style="
        font-family: Georgia, serif;
        letter-spacing: 12px;
        font-size: 48px;
        font-weight: 400;
        color: #171477;
    ">
        AMARIS
    </h1>
    <p style="
        letter-spacing: 3px;
        font-size: 13px;
        color: #555555;
    ">
        CUSTOMER INTELLIGENCE & PERSONALISED MARKETING
    </p>
</div>
""", unsafe_allow_html=True)
st.subheader("Customer Intelligence & Personalised Marketing Engine")
st.write(
    "Enter a customer's demographics, spending characteristics and "
    "jewellery preferences to generate a customer profile, product "
    "recommendations and a personalised marketing approach."
)

st.divider()

# ---------- Inputs ----------
st.header("1. Customer information")

col1, col2, col3 = st.columns(3)

with col1:
    age = st.number_input("Age", min_value=18, max_value=100, value=30, step=1)
    gender = st.selectbox(
        "Gender",
        ["Female", "Male", "Other", "Prefer not to say"]
    )

with col2:
    annual_income = st.number_input(
        "Annual income (₹)", min_value=0, value=600000, step=50000
    )
    spending_score = st.slider(
        "Spending score (1–100)", min_value=1, max_value=100, value=50
    )

with col3:
    budget = st.number_input(
        "Jewellery budget (₹)", min_value=1, value=100000, step=5000
    )

st.header("2. Jewellery preferences")

def options_for(column):
    vals = (
        amaris_products[column]
        .dropna()
        .astype(str)
        .str.strip()
    )
    return ["No preference"] + sorted([v for v in vals.unique() if v])

p1, p2, p3 = st.columns(3)

with p1:
    preferred_category = st.selectbox(
        "Preferred category", options_for("Product_Category")
    )
    preferred_metal = st.selectbox(
        "Preferred metal", options_for("Metal")
    )

with p2:
    preferred_gemstone = st.selectbox(
        "Preferred gemstone", options_for("Gemstone")
    )
    preferred_occasion = st.selectbox(
        "Occasion", options_for("Occasion")
    )

with p3:
    preferred_style = st.selectbox(
        "Design preference", options_for("Design_Style")
    )

generate = st.button(
    "Generate Customer Intelligence Report",
    type="primary",
    use_container_width=True
)


# ---------- Report generation ----------
if generate:
    if annual_income < 0 or budget <= 0:
        st.error("Please enter a valid income and budget.")
        st.stop()

    # Descriptive profile
    age_group = (
        "Young Adult" if age < 25 else
        "Adult" if age < 40 else
        "Middle-aged Adult" if age < 60 else
        "Senior Adult"
    )

    spending_group = (
        "Low Spending" if spending_score < 40 else
        "Moderate Spending" if spending_score < 70 else
        "High Spending"
    )

    # Income bands are transparent illustrative thresholds.
    income_group = (
        "Lower Income" if annual_income < 500000 else
        "Middle Income" if annual_income < 1500000 else
        "Higher Income"
    )

    st.divider()
    st.header("3. Customer intelligence report")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Age group", age_group)
    m2.metric("Spending profile", spending_group)
    m3.metric("Annual income", f"₹{annual_income:,.0f}")
    m4.metric("Available budget", f"₹{budget:,.0f}")
    

    profile_col, interpretation_col = st.columns(2)

    with profile_col:
        st.subheader("Customer profile")
        profile = pd.DataFrame({
            "Attribute": [
                "Age", "Age group", "Gender", "Annual income",
                "Income classification", "Spending score",
                "Spending behaviour", "Jewellery budget"
            ],
            "Customer information": [
                age, age_group, gender, f"₹{annual_income:,.0f}",
                income_group, f"{spending_score}/100",
                spending_group, f"₹{budget:,.0f}"
            ]
        })
        st.dataframe(profile, hide_index=True, use_container_width=True)

    with interpretation_col:
        st.subheader("Customer summary")
        st.write(
            f"The customer is a {age_group.lower()}, identifies as "
            f"{gender.lower()}, and falls into the {income_group.lower()} "
            f"category under the prototype's illustrative income bands. "
            f"Their entered spending score of {spending_score}/100 is "
            f"classified as {spending_group.lower()}."
        )
        st.caption(
            "Income bands are illustrative thresholds, not classifications "
            "learned from the synthetic dataset. Spending score is an input "
            "provided by the operator."
        )

    # Product matching
    st.header("4. AMARIS product recommendations")

    products = amaris_products.copy()
    products = products[products["Price_INR"].notna()]
    products = products[products["Price_INR"] <= budget].copy()

    preferences = {
        "Product_Category": preferred_category,
        "Metal": preferred_metal,
        "Gemstone": preferred_gemstone,
        "Occasion": preferred_occasion,
        "Design_Style": preferred_style
    }

    weights = {
        "Product_Category": 4,
        "Metal": 2,
        "Gemstone": 2,
        "Occasion": 3,
        "Design_Style": 2
    }

    if not products.empty:
        products["Match_Score"] = 0
        products["Match_Reasons"] = ""

        for column, preference in preferences.items():
            if preference != "No preference":
                # Unknown/missing catalogue attributes are not matches.
                matched = products[column].fillna("").astype(str).str.contains(
                    preference, case=False, regex=False
                )
                products.loc[matched, "Match_Score"] += weights[column]
                products.loc[matched, "Match_Reasons"] += preference + "; "

        products["Match_Reasons"] = (
            products["Match_Reasons"].str.rstrip("; ")
        )
        products = products.sort_values(
            ["Match_Score", "Price_INR"],
            ascending=[False, True]
        )
        recommendations = products.head(5).copy()

        st.caption(
            "Match scores are heuristic rankings based on the preferences "
            "entered. They are not probabilities or evidence of predicted "
            "purchase behaviour."
        )

        for _, product in recommendations.iterrows():
            with st.container(border=True):
                left, right = st.columns([3, 1])
                with left:
                    st.subheader(str(product["Product_Name"]))
                    st.write(
                        f"**Category:** {product['Product_Category']}  \n"
                        f"**Collection:** {product['Collection']}  \n"
                        f"**Occasion:** {product['Occasion']}  \n"
                        f"**Metal:** {product['Metal']}  \n"
                        f"**Gemstone:** {product['Gemstone']}  \n"
                        f"**Design:** {product['Design_Style']}"
                    )
                    reasons = product["Match_Reasons"]
                    st.write(
                        "**Matched preferences:** "
                        + (reasons if reasons else "No specified attribute match")
                    )
                with right:
                    st.metric("Price", f"₹{product['Price_INR']:,.0f}")
                    st.metric("Match score", int(product["Match_Score"]))
                    if pd.notna(product["Product_URL"]):
                        st.link_button("View product", str(product["Product_URL"]))

    else:
        recommendations = pd.DataFrame()
        st.warning("No AMARIS products are listed within this budget.")

    # Marketing strategy
    st.header("5. Personalised marketing strategy")

    if spending_score >= 70:
        campaign = "AMARIS Exclusive Collection"
        positioning = "Premium and exclusive jewellery"
        channel = "Personalised WhatsApp outreach and email showcase"
        message_angle = "Highlight craftsmanship, distinctive design and exclusivity."
    elif spending_score >= 40:
        campaign = "Discover Your AMARIS Style"
        positioning = "Curated jewellery discovery"
        channel = "WhatsApp product recommendations and email showcase"
        message_angle = "Present a curated selection aligned with the stated preferences."
    else:
        campaign = "AMARIS Everyday Elegance"
        positioning = "Versatile jewellery within the stated budget"
        channel = "Concise WhatsApp recommendations"
        message_angle = "Emphasise versatility and products within the customer's budget."

    s1, s2 = st.columns(2)
    with s1:
        st.write(f"**Suggested campaign:** {campaign}")
        st.write(f"**Positioning:** {positioning}")
        st.write(f"**Recommended channel:** {channel}")
    with s2:
        st.write(f"**Message angle:** {message_angle}")
        st.write(
            "**Personalisation basis:** "
            "The demographics, spending score, budget and preferences "
            "entered above."
        )

    # Message generation
    st.header("6. Personalised marketing message")

    message = (
        "Hello!\n\n"
        "We have curated a selection from AMARIS that we think you might "
        "enjoy exploring.\n\n"
    )

    if not recommendations.empty:
        for _, product in recommendations.head(3).iterrows():
            message += (
                f"• {product['Product_Name']} — "
                f"₹{product['Price_INR']:,.0f}\n"
                f"{product['Product_URL']}\n\n"
            )

    message += (
        "Discover jewellery that complements your personal style. "
        "Explore the AMARIS collection today!"
    )

    st.text_area("Message draft", value=message, height=220)

    # Downloadable report
    report_text = f"""AMARIS JEWELS - CUSTOMER INTELLIGENCE REPORT

CUSTOMER PROFILE
Age: {age}
Age group: {age_group}
Gender: {gender}
Annual income: INR {annual_income:,.0f}
Income classification: {income_group}
Spending score: {spending_score}/100
Spending behaviour: {spending_group}
Budget: INR {budget:,.0f}

MARKETING STRATEGY
Campaign: {campaign}
Positioning: {positioning}
Channel: {channel}
Message angle: {message_angle}

PERSONALISED MESSAGE
{message}

LIMITATIONS
This report is generated from user-entered customer information and
rule-based product matching. It is a prototype and does not represent
validated predictions of AMARIS customer behaviour.
"""

    st.download_button(
        "Download customer report (.txt)",
        data=report_text,
        file_name="AMARIS_Customer_Intelligence_Report.txt",
        mime="text/plain"
    )

    if not recommendations.empty:
        csv = recommendations.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download product recommendations (.csv)",
            data=csv,
            file_name="AMARIS_Product_Recommendations.csv",
            mime="text/csv"
        )

    st.caption(
        "Prototype note: this app uses customer inputs and a product catalogue. "
        "The notebook's K-Means clusters were trained on randomly paired "
        "customer and jewellery transaction records, so this app does not "
        "assign a cluster to a new customer or treat those pairings as "
        "validated behavioural relationships."
    )
