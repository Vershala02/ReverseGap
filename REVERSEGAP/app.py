
import streamlit as st
import pandas as pd
from sqlalchemy import create_engine, text
from urllib.parse import quote_plus

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="ReverseGap",
    page_icon="🔍",
    layout="wide"
)

# ---------------- DESIGN ----------------

st.markdown("""
<style>
.main {
    background-color: #f7f9fc;
}
.hero {
    padding: 30px;
    border-radius: 15px;
    background: linear-gradient(120deg, #102a43, #176b87);
    color: white;
}
.hero h1 {
    color: white;
    font-size: 42px;
}
.hero p {
    color: #e5f3fa;
    font-size: 18px;
}
.stButton button {
    border-radius: 9px;
}
</style>
""", unsafe_allow_html=True)


# ---------------- DATABASE CONNECTION ----------------

@st.cache_resource
def get_engine():
    db = st.secrets["postgres"]
    password = quote_plus(db["password"])

    url = (
        f"postgresql+psycopg2://{db['user']}:{password}"
        f"@{db['host']}:{db['port']}/{db['database']}"
    )

    return create_engine(url, pool_pre_ping=True)


engine = None
db_connected = False

try:
    engine = get_engine()

    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))

    db_connected = True

except Exception:
    db_connected = False


# ---------------- CATEGORY DATA ----------------

categories = {
    "Flight & Travel": [
        "flight", "airline", "cancelled", "canceled",
        "boarding", "delay", "baggage", "ticket"
    ],
    "Banking & Finance": [
        "atm", "bank", "transaction", "withdrawal",
        "upi", "payment", "debited"
    ],
    "Product Warranty": [
        "product", "warranty", "repair", "replacement",
        "defective", "manufacturer"
    ],
    "Insurance": [
        "insurance", "claim", "policy", "coverage",
        "premium", "reimbursement"
    ]
}


# ---------------- INCIDENT OPTIONS ----------------

incident_options = {
    "Flight & Travel": [
        "flight_cancelled",
        "flight_delayed",
        "denied_boarding"
    ],
    "Banking & Finance": [
        "atm_failed",
        "upi_failed"
    ],
    "Product Warranty": [
        "product_defect",
        "product_damage"
    ],
    "Insurance": []
}


incident_labels = {
    "flight_cancelled": "Flight Cancelled",
    "flight_delayed": "Flight Delayed",
    "denied_boarding": "Denied Boarding",
    "atm_failed": "Failed ATM Transaction",
    "upi_failed": "Failed UPI Transaction",
    "product_defect": "Product Manufacturing Defect",
    "product_damage": "Product Physical Damage"
}


# ---------------- INCIDENT IDENTIFICATION ----------------

incident_keywords = {
    "denied_boarding": [
        "denied boarding",
        "boarding denied",
        "not allowed to board",
        "not permitted to board"
    ],
    "flight_cancelled": [
        "flight cancelled",
        "flight canceled",
        "airline cancelled",
        "airline canceled",
        "cancelled my flight",
        "canceled my flight",
        "flight cancellation"
    ],
    "flight_delayed": [
        "flight delayed",
        "flight delay",
        "delayed flight",
        "late flight"
    ],
    "atm_failed": [
        "atm",
        "cash not dispensed",
        "cash not received",
        "debited but",
        "withdrawal failed",
        "cash was not received"
    ],
    "upi_failed": [
        "upi",
        "beneficiary not credited",
        "payment failed"
    ],
    "product_damage": [
        "physical damage",
        "product damaged",
        "damaged product",
        "broken product"
    ],
    "product_defect": [
        "manufacturing defect",
        "defective",
        "not working",
        "stopped working"
    ]
}


incident_to_category = {
    "flight_cancelled": "Flight & Travel",
    "flight_delayed": "Flight & Travel",
    "denied_boarding": "Flight & Travel",
    "atm_failed": "Banking & Finance",
    "upi_failed": "Banking & Finance",
    "product_defect": "Product Warranty",
    "product_damage": "Product Warranty"
}


def identify_incident(problem):
    problem = problem.lower()

    for incident, keywords in incident_keywords.items():
        if any(keyword in problem for keyword in keywords):
            return incident

    return None


# ---------------- CATEGORY IDENTIFICATION ----------------

def identify_category(problem):

    incident = identify_incident(problem)

    if incident:
        return incident_to_category.get(incident), incident

    problem = problem.lower()
    scores = {}

    for category, keywords in categories.items():
        scores[category] = sum(
            1 for word in keywords if word in problem
        )

    best_category = max(scores, key=scores.get)

    if scores[best_category] == 0:
        return "Other / Needs Review", None

    return best_category, None


# ---------------- DATABASE POLICY MATCHING ----------------

def get_matching_rules(incident):

    if not engine:
        return pd.DataFrame()

    query = text("""
        SELECT
            er.rule_id,
            er.sector,
            er.incident_type,
            er.entitlement_name,
            er.conditions,
            er.benefit_type,
            er.benefit_amount,
            er.benefit_unit,
            er.next_steps,
            er.escalation_path,

            pc.clause_ref,
            pc.topic,
            pc.clause_text,
            pc.verification_status AS clause_verification_status,

            p.title AS policy_title,
            p.verification_status,
            p.country,
            p.last_verified_date,

            s.organization,
            s.url AS source_url

        FROM entitlement_rules er

        LEFT JOIN policy_clauses pc
            ON er.clause_id = pc.clause_id

        LEFT JOIN policies p
            ON pc.policy_id = p.policy_id

        LEFT JOIN sources s
            ON p.source_id = s.source_id

        WHERE er.incident_type = :incident

        ORDER BY er.rule_id
    """)

    with engine.connect() as conn:
        results = pd.read_sql(
            query,
            conn,
            params={"incident": incident}
        )

    return results


# ---------------- SAMPLE GUIDANCE ----------------

guidance = {
    "Flight & Travel": {
        "documents": [
            "Flight ticket",
            "Booking confirmation",
            "Cancellation or delay notification"
        ]
    },
    "Banking & Finance": {
        "documents": [
            "Transaction ID",
            "Bank statement",
            "ATM or payment receipt"
        ]
    },
    "Product Warranty": {
        "documents": [
            "Purchase invoice",
            "Warranty card",
            "Product photographs"
        ]
    },
    "Insurance": {
        "documents": [
            "Insurance policy",
            "Claim reference number",
            "Supporting documents"
        ]
    }
}


# ---------------- HEADER ----------------

st.markdown("""
<div class="hero">
    <h1>Know Your Rights. Claim What's Yours.</h1>
    <p>
    Something went wrong? You may be entitled to a refund,
    compensation or other benefits.
    Let ReverseGap help you find out.
    </p>
</div>
""", unsafe_allow_html=True)

st.write("")


# ---------------- DATABASE STATUS ----------------

if db_connected:
    st.success("🟢 Database connected successfully")
else:
    st.warning(
        "Database is currently unavailable. "
        "You can still explore the interface in demo mode."
    )


# ---------------- MAIN AI EXPERIENCE ----------------

st.header("How can we help you today?")

st.write(
    "Describe what happened in your own words. "
    "ReverseGap will identify a possible category and issue "
    "and search the available policy database."
)

with st.form("problem_form"):

    problem = st.text_area(
        "Describe your problem",
        placeholder=(
            "Example: My flight was cancelled by the airline "
            "and I have not received my refund."
        ),
        height=130
    )

    submitted = st.form_submit_button(
        "🔍 Analyse My Problem",
        use_container_width=True
    )


# ---------------- MANUAL CATEGORY SELECTION ----------------

st.markdown("---")
st.subheader("Or explore a category directly")

selected_category = st.selectbox(
    "Select the category you need help with",
    ["Select a category"] + list(categories.keys())
)

available_incidents = incident_options.get(
    selected_category, []
)

selected_incident = None

if available_incidents:

    selected_incident = st.selectbox(
        "Select your specific issue",
        ["Select an issue"] + available_incidents,
        format_func=lambda x: (
            "Select an issue"
            if x == "Select an issue"
            else incident_labels.get(x, x)
        )
    )

elif selected_category != "Select a category":

    st.info(
        "Incident types for this category have not been "
        "added to the current database yet."
    )

manual_submit = st.button(
    "Explore Selected Category",
    use_container_width=True,
    disabled=(
        selected_category == "Select a category"
        or not available_incidents
        or selected_incident == "Select an issue"
    )
)


# ---------------- SAVE ANALYSIS RESULT ----------------

if submitted:

    if not problem.strip():

        st.warning("Please describe your problem first.")

    else:

        category, incident = identify_category(problem)

        st.session_state["result"] = {
            "problem": problem,
            "category": category,
            "incident": incident
        }


if manual_submit and selected_incident:

    st.session_state["result"] = {
        "problem": "Manually selected category",
        "category": selected_category,
        "incident": selected_incident
    }


# ---------------- RESULTS DASHBOARD ----------------

if "result" in st.session_state:

    result = st.session_state["result"]

    category = result["category"]
    incident = result.get("incident")

    st.markdown("---")
    st.header("Your Problem Analysis")

    st.info(f"Identified Category: {category}")

    if result["problem"] != "Manually selected category":
        st.write("**Your description:**")
        st.write(result["problem"])

    if not incident:

        st.warning(
            "We could not identify the exact incident. "
            "Please describe your problem in more detail "
            "or explore a category manually."
        )

    else:

        st.success(
            f"Identified Issue: {incident_labels.get(incident, incident)}"
        )

        st.subheader("Matching Benefits & Entitlements")

        if not db_connected:

            st.warning(
                "PostgreSQL is not connected. "
                "Please check your database connection to view "
                "matching policy records."
            )

        else:

            try:

                rules = get_matching_rules(incident)

                if rules.empty:

                    st.warning(
                        "No matching entitlement rules found "
                        "in the database for this issue."
                    )

                else:

                    st.write(
                        f"Found {len(rules)} matching database rules."
                    )

                    for _, rule in rules.iterrows():

                        with st.expander(
                            f"Rule {rule['rule_id']}: "
                            f"{rule['entitlement_name']}"
                        ):

                            st.markdown("**Benefit details**")

                            st.write(rule["entitlement_name"])

                            if pd.notna(rule["benefit_amount"]):

                                st.write(
                                    f"Benefit amount: "
                                    f"{rule['benefit_amount']} "
                                    f"{rule['benefit_unit'] or ''}"
                                )

                            st.write(
                                f"Benefit type: "
                                f"{rule['benefit_type']}"
                            )

                            st.markdown("**Conditions to check**")

                            conditions = rule["conditions"]

                            if conditions is not None:
                                st.json(conditions)
                            else:
                                st.write("No conditions recorded.")

                            st.markdown("**Supporting policy clause**")

                            st.write(
                                rule["clause_ref"] or "Not specified"
                            )

                            st.write(
                                rule["clause_text"] or "No clause text available."
                            )

                            st.markdown("**Policy information**")

                            st.write(
                                rule["policy_title"] or "Not specified"
                            )

                            status = rule["verification_status"]

                            if status == "verified":

                                st.success("Verified policy record")

                            elif status == "illustrative":

                                st.warning(
                                    "Illustrative sample data — "
                                    "not a confirmed policy entitlement."
                                )

                            else:

                                st.warning(
                                    f"Verification status: "
                                    f"{status or 'Not available'}"
                                )

                            clause_status = rule[
                                "clause_verification_status"
                            ]

                            st.caption(
                                "Clause verification status: "
                                f"{clause_status or 'Not available'}"
                            )

                            st.markdown("**Official source information**")

                            st.write(
                                rule["organization"] or "Not specified"
                            )

                            source_url = rule["source_url"]

                            if (
                                isinstance(source_url, str)
                                and source_url.startswith(("https://", "http://"))
                            ):
                                st.link_button(
                                    "Visit source",
                                    source_url
                                )

                            st.markdown("**Suggested next steps**")

                            st.write(
                                rule["next_steps"] or "Not available"
                            )

                            if pd.notna(rule["escalation_path"]):

                                st.write(
                                    f"Escalation: {rule['escalation_path']}"
                                )

                    st.info(
                        "Important: These are database matches, "
                        "not confirmed eligibility decisions. "
                        "Some records may be illustrative or awaiting "
                        "verification. Check the latest official policy "
                        "and all applicable conditions before making a claim."
                    )

            except Exception as e:

                st.error(
                    f"Policy matching failed: {e}"
                )

        # Supporting documents

        if category in guidance:

            st.subheader("Documents You May Need")

            for document in guidance[category]["documents"]:
                st.write(f"• {document}")

    if st.button("Start a New Case"):

        if "result" in st.session_state:
            del st.session_state["result"]

        st.rerun()


# ---------------- FOOTER ----------------

st.markdown("---")

st.caption(
    "ReverseGap | Making rights and benefits easier to discover."
)
