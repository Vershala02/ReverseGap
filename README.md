# 🔍 ReverseGap
### Know Your Rights. Claim What's Yours.

**ReverseGap** is an AI-powered rights and benefits discovery platform designed to help people identify potential refunds, compensation, reimbursements, and other entitlements when something goes wrong.

Users can describe their problems in natural language or manually select a category. ReverseGap identifies the relevant incident and retrieves matching policy rules, eligibility conditions, supporting clauses, and suggested next steps from a PostgreSQL database.

---

## 🚨 Problem Statement

People often miss out on benefits and compensation because:

- They are unaware of their consumer rights and entitlements.
- Official policies are difficult to understand.
- Finding relevant rules across multiple sources is time-consuming.
- They may not know the correct steps or documents required to raise a claim.

## 💡 Our Solution

ReverseGap simplifies the process of discovering potential entitlements through a centralized platform.

It helps users:
- Describe an issue in their own words.
- Identify the relevant category and incident.
- Discover potentially applicable benefits and compensation.
- Review eligibility conditions and supporting policy clauses.
- Find official sources and suggested next steps.

## ✨ Key Features

- **Problem Analysis:** Identifies potential issues from user descriptions using prototype keyword-based logic.
- **Category Selection:** Supports Flight & Travel, Banking & Finance, Product Warranty, and Insurance.
- **Policy Matching:** Retrieves relevant entitlement rules from PostgreSQL.
- **Eligibility Conditions:** Displays conditions associated with each matching rule.
- **Source Transparency:** Shows policy information, verification status, and source links.
- **Suggested Next Steps:** Displays supporting documents and possible actions.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend logic |
| Streamlit | Interactive web application |
| PostgreSQL | Database management |
| SQLAlchemy | Database connectivity |
| Pandas | Data retrieval and processing |
| Git & GitHub | Version control |

## 🏗️ Application Workflow

1. User describes a problem or selects a category manually.
2. ReverseGap identifies the possible category and incident.
3. The application queries the PostgreSQL database.
4. Matching entitlement rules and policy clauses are retrieved.
5. Conditions, verification status, source information, and suggested next steps are displayed.

## 🗄️ Database Structure

The PostgreSQL database currently contains the following tables:

| Table | Purpose |
|---|---|
| `users` | Stores user information |
| `user_cases` | Stores submitted problem descriptions |
| `incident_types` | Maintains incident categories |
| `sources` | Stores source organizations and URLs |
| `policies` | Stores policy information |
| `policy_clauses` | Stores relevant policy clauses |
| `entitlement_rules` | Stores potential benefits and eligibility conditions |
| `eligibility_results` | Stores eligibility-related result records |

## 📂 Project Structure

```text
ReverseGap/
│
├── app.py
├── requirements.txt
├── README.md
│
└── .streamlit/
    └── secrets.toml
```

**Note:** `secrets.toml` contains local database credentials and should never be committed to GitHub.

## ⚙️ Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/Vershala02/ReverseGap.git
```

### 2. Navigate to the project directory

```bash
cd ReverseGap
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure PostgreSQL credentials

Create a `.streamlit/secrets.toml` file:

```toml
[postgres]
host = "localhost"
port = "5432"
database = "your_database_name"
user = "your_username"
password = "your_password"
```

Replace the values with your own PostgreSQL credentials.

### 5. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## 🔮 Future Scope

- Integration of an actual Large Language Model (LLM) for intelligent problem understanding.
- AI-powered eligibility assessment based on user-provided facts.
- Integration of verified and updated official policy databases.
- Automated claim guidance and document checklists.
- Expansion into additional sectors such as insurance, healthcare, and consumer services.
- Personalized recommendations and claim tracking.

## ⚠️ Disclaimer

ReverseGap is currently a prototype intended for information discovery and awareness. Database matches do not constitute confirmed eligibility or legal advice. Some policy records are illustrative or awaiting verification. Users should consult the latest official policies and relevant authorities before making claims.

## 👩‍💻 Project

Developed as a hackathon project with the aim of making rights and benefits easier to discover and understand.

---

**ReverseGap — Know Your Rights. Claim What's Yours.**
