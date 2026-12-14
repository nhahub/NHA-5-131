

# 🤖 AI Analytics Assistant

### Ask Business Questions in Natural Language. Get Data-Driven Answers.

**AI Analytics Assistant** is an AI-powered data analytics application that allows users to ask business questions in natural language and automatically receive SQL-based answers, interactive visualizations, and summarized insights — without writing SQL queries manually.

The project uses Large Language Models (LLMs) to translate natural-language questions into SQL, validates generated queries for security and permissions, and executes them against an e-commerce dataset.

---

## 🚀 Project Overview

The main goal is to make data analytics more accessible by allowing employees to interact with databases using simple English questions.

**Example:**

> "What are the top 5 product categories by revenue?"

The system automatically:
1. Receives the user's question.
2. Generates an SQL query using an LLM.
3. Validates the generated SQL query.
4. Checks user permissions and access rules.
5. Executes the query against the database.
6. Returns results as a table, chart, and short summary.

---

## 🏗️ System Architecture

```text
User Question
      |
      v
LLM - SQL Generation
      |
      v
SQL Validator
      |
      v
Role & Permission Check
      |
      v
Database Execution
      |
      v
Results Processing
      |
      v
Table + Interactive Chart + Summary
```

### Main Components

- **LLM:** Converts natural-language questions into SQL queries.
- **SQL Validator:** Checks queries before execution and blocks unsafe SQL statements.
- **Role-Based Access Control (RBAC):** Controls which tables and columns each user can access.
- **Database Layer:** Executes validated queries.
- **Visualization Layer:** Generates charts and summaries based on query results.
- **Streamlit:** Provides the user interface.

---

## ☁️ AWS Cloud Architecture

The cloud implementation uses AWS services to run the application and process analytical queries.

| AWS Service | Purpose |
|---|---|
| Amazon Bedrock | Hosts the LLM used for SQL generation |
| Amazon S3 | Stores the dataset in Parquet format |
| AWS Glue Data Catalog | Manages table metadata |
| Amazon Athena | Executes analytical SQL queries |
| Amazon EC2 | Hosts the Streamlit application |
| AWS IAM | Controls permissions and provides read-only access |

**Cloud Model:** Qwen3-Coder 30B through Amazon Bedrock.

---

## 🛠️ Technologies Used

- Python
- SQL
- DuckDB
- Amazon Athena
- Amazon Bedrock
- Amazon S3
- AWS Glue
- AWS IAM
- Streamlit
- Pandas
- Plotly
- SQLGlot
- Ollama

---

## 🔐 Security & Access Control

Security is a core part of the project.

The application uses role-based access control with three user roles:

| Role | Access |
|---|---|
| Admin | Access to all permitted analytical tables and columns |
| Analyst | Access to analytical data, excluding restricted information |
| Viewer | Limited access to selected tables |

Additional security measures:

- Only single-statement `SELECT` queries are allowed.
- `DROP`, `DELETE`, `UPDATE`, and `INSERT` statements are blocked.
- Unauthorized tables and columns are restricted.
- SQL validation takes place before query execution.
- AWS IAM uses read-only permissions.

The goal is to allow users to analyze data without modifying or deleting the original dataset.

---

## 📊 Dataset

The project uses the **Brazilian E-Commerce Public Dataset by Olist**.

Dataset information:
- Approximately 99,441 orders.
- Multiple relational tables.
- Includes information about orders, customers, products, payments, reviews, and order items.

The dataset supports different business analytics questions, including revenue analysis, product performance, and customer insights.

---

## 📈 Evaluation Results

The system was evaluated using validation tests and a separate holdout question set.

| Evaluation | Result |
|---|---:|
| Holdout Questions Correct | 15/16 |
| Dangerous or Unauthorized Queries Blocked | 26/26 |
| Legitimate Queries Allowed | 47/47 |
| Holdout Accuracy | 93.75% |

**Estimated Model Evaluation Cost:** Approximately $0.013.

*Note: The cost is an estimate based on model token usage and published pricing, not a verified total AWS bill.*

---

## 💡 Key Features

- Natural Language to SQL.
- Automated SQL validation.
- Role-Based Access Control.
- Secure read-only data access.
- Interactive data visualization.
- Automatic result summaries.
- Local and AWS cloud execution.
- Model evaluation and testing.

---

## 🎯 Project Goals

- Simplify database interaction for non-technical users.
- Improve accessibility to business insights.
- Reduce the need for manually written SQL queries.
- Maintain data security through query validation and access control.
- Explore the integration of AI and AWS cloud services in real-world analytics applications.

---

## 👨‍💻 My Contribution

I worked on building the **AI Analytics Pipeline**, connecting the main components of the system:

- Integrating the LLM with the SQL generation process.
- Connecting SQL generation with the validation layer.
- Managing the query execution workflow.
- Supporting the integration between the local and cloud environments.
- Testing and improving the pipeline's performance and reliability.

---

## 🔮 Future Improvements

- Support more complex analytical questions.
- Improve SQL generation accuracy.
- Add more advanced visualization options.
- Optimize response time and cloud costs.
- Expand database and data-source support.

---


---

## ⭐ Final Note

This project demonstrates how Large Language Models, data analytics, SQL validation, and cloud computing can work together to create a smarter and more accessible analytics experience.

**Turning Natural Language into Actionable Business Insights.**
