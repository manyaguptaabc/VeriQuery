# VeriQuery
### AI-Powered Business Intelligence and Analytics Platform

VeriQuery is an AI-powered Business Intelligence platform that enables users to explore business data, analyze customer behaviour, and retrieve actionable insights using natural language.

It combines Generative AI, Text-to-SQL, Machine Learning, PostgreSQL, and interactive analytics dashboards to make business data exploration more accessible.

## Key Features

- **Interactive Business Intelligence Dashboard:** Visualizes revenue, orders, product categories, and customer analytics.
- **Natural Language to SQL:** Converts user questions into SQL queries using Google Gemini.
- **AI Agent:** Intelligently routes questions into three capabilities:
  - SQL Query – retrieves business insights from PostgreSQL.
  - General Response – answers general questions about VeriQuery.
  - Clarification – requests additional details for incomplete questions.
- **SQL Validation and Security:** Uses SQLGlot-based validation to restrict unsafe SQL operations and unauthorized data access.
- **Customer Segmentation:** Applies RFM analysis and K-Means clustering to identify customer behaviour patterns.
- **Revenue Analytics:** Analyzes product category revenue, monthly trends, and customer segment performance.
- **REST API:** Provides backend endpoints through FastAPI.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python, SQL |
| Data Analysis | Pandas, NumPy |
| Machine Learning | Scikit-learn, K-Means Clustering |
| Generative AI | Google Gemini API |
| Backend | FastAPI, Uvicorn |
| Frontend | Streamlit |
| Database | PostgreSQL, SQLAlchemy |
| SQL Security | SQLGlot |
| Testing | Pytest |
| Visualization | Streamlit Charts, Matplotlib |
| Version Control | Git, GitHub |

## Dataset and Analytics

The project uses an e-commerce dataset containing more than 1.6 million records across 9 datasets.

Key analytics include:

- Customer purchase behaviour
- Revenue and sales performance
- Product category analysis
- Monthly revenue trends
- RFM-based customer segmentation
- Customer segment revenue comparison

Customer segmentation covers 93,358 customers across 4 behavioural groups.

## AI Agent Architecture

The AI Agent uses Gemini to understand user questions and select the appropriate capability.

```text
                 User Question
                       |
                       v
                Gemini AI Planner
                       |
             +---------+---------+
             |         |         |
             v         v         v
          SQL_QUERY  GENERAL  CLARIFICATION
             |       RESPONSE       |
             v         |            v
        SQL Generator  |       Ask for More
             |         |          Details
             v         v
        SQL Validator  AI Response
          (SQLGlot)      |
             |
             v
       Read-Only PostgreSQL
             |
             v
        Query Results
```

### AI Agent Capabilities

| Capability | Function |
|---|---|
| SQL_QUERY | Generates, validates, and executes business SQL queries |
| GENERAL_RESPONSE | Handles general questions and platform-related queries |
| CLARIFICATION | Requests more information when a question is incomplete |

## Project Architecture

```text
VeriQuery/
│
├── data/
├── notebooks/
├── sql/
├── tests/
│
├── src/
│   ├── agent/
│   ├── analytics/
│   ├── api/
│   ├── dashboard/
│   ├── database/
│   ├── guardrails/
│   ├── llm/
│   ├── ml/
│   └── rag/
│
├── requirements.txt
├── README.md
└── .gitignore
```

## Dashboard Modules

The Streamlit dashboard provides the following sections:

1. Business Overview
2. Product Category Analysis
3. Monthly Revenue Trends
4. Customer Segmentation
5. Revenue by Customer Segment
6. AI Business Assistant

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/manyaguptaabc/VeriQuery.git
cd VeriQuery
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate the Environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Configure the required Gemini API key and PostgreSQL database connection settings in your local environment file.

Never commit API keys, passwords, or other secrets to GitHub.

### 6. Start the FastAPI Backend

```bash
uvicorn src.api.main:app --reload
```

Backend URL:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### 7. Start the Streamlit Dashboard

Open a second terminal, activate the virtual environment, and run:

```bash
streamlit run src/dashboard/app.py
```

Dashboard URL:

`http://localhost:8501`

## Testing

The project includes automated tests for API functionality, AI Agent routing, and SQL validation.

Latest test results:

- Total tests: 65
- Passed: 65
- Failed: 0

Run the test suite:

```bash
pytest -v
```

## Security

- SQL validation using SQLGlot.
- Restrictions on unsafe SQL operations.
- Authorized schema, table, and column validation.
- Read-only database query execution for Text-to-SQL.
- Query execution timeout.
- Restricted SQL result limits.

## Future Improvements

- Expand RAG-based knowledge retrieval.
- Improve AI response verification.
- Add more advanced business analytics.
- Enhance dashboard visualizations.
- Improve deployment and production monitoring.

## Project Status

**Core application implemented and tested.**

The FastAPI backend, PostgreSQL analytics, Gemini-powered AI Agent, Text-to-SQL workflow, SQL validation, and Streamlit dashboard have been integrated.

The automated test suite currently passes all 65 tests.

## Author

**Manya Gupta**

GitHub: [manyaguptaabc](https://github.com/manyaguptaabc)

Repository: [VeriQuery](https://github.com/manyaguptaabc/VeriQuery)

## Dashboard Screenshots

### 1. Business Overview
![Business Overview](screenshots/business_overview.png)

### 2. Product Category Analysis
![Product Category Analysis](screenshots/product_category_analysis.png)

### 3. Monthly Revenue Trends
![Monthly Revenue](screenshots/monthly_revenue.png)

### 4. Customer Segmentation
![Customer Segmentation](screenshots/customer_segmentation.png)

### 5. Revenue by Customer Segment
![Segment Revenue](screenshots/segment_revenue.png)

### 6. AI Business Assistant
![AI Business Assistant](screenshots/ai_business_assistant.png)

## Example: AI Business Assistant

**User Question:**
Show the top 5 product categories by revenue.

**AI Agent Workflow:**
1. Gemini classifies the request as `SQL_QUERY`.
2. The SQL Generator creates a query.
3. SQLGlot validates the generated SQL.
4. The query executes against the read-only PostgreSQL database.
5. Results are returned to the dashboard.

**Query Results:**

| Product Category | Revenue |
|---|---:|
| health_beauty | 1,412,089.53 |
| watches_gifts | 1,264,333.12 |
| bed_bath_table | 1,225,209.26 |
| sports_leisure | 1,118,256.91 |
| computers_accessories | 1,032,723.77 |

