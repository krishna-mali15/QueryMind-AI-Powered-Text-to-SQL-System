# AskMyData — AI-Powered Text-to-SQL Assistant with Schema RAG

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688.svg)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-FF4B4B.svg)](https://streamlit.io/)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector_Store-orange.svg)](https://www.trychroma.com/)
[![LangChain](https://img.shields.io/badge/LangChain-Enabled-green.svg)](https://www.langchain.com/)
[![License](https://img.shields.io/badge/License-MIT-purple.svg)](LICENSE)

An end-to-end, production-style Artificial Intelligence system that translates natural language questions into secure, optimized SQL queries using **Dense Vector Retrieval-Augmented Generation (RAG)**, **Static SQL Security Firewalls**, and **Multi-Modal Analytics**.

---

## 1. Problem Statement & Motivation

While Large Language Models (LLMs) demonstrate strong coding capabilities, relying solely on an ungrounded LLM for Text-to-SQL in production environments presents major risks:
1. **Context Window Overload & Cost**: Dumps of massive database schemas into LLM prompts consume large token budgets and degrade reasoning latency.
2. **Hallucination**: LLMs frequently invent non-existent tables, phantom columns, or erroneous join keys.
3. **Security Vulnerabilities**: Raw LLM-generated SQL risks SQL injection, data corruption (`DROP`, `DELETE`, `UPDATE`), or server resource exhaustion.
4. **Lack of Data Interpretation**: Raw tabular outputs lack business context without grounded natural-language summarization and dynamic visualization.

### The Solution: Grounded RAG + Security Firewall

```
Natural Language Question
       ↓
Dense Semantic Retrieval (ChromaDB)
       ↓
Relevant Schema Context Subgraph
       ↓
LLM Text-to-SQL Generator
       ↓
SQL Security Firewall & Validator (Read-Only AST Inspection)
       ↓
Safe SQLite Execution Engine
       ↓
Grounded Result Explanation & Plotly Visualizer
       ↓
Interactive Streamlit UI
```

---

## 2. System Architecture

### Architectural Flowchart

```mermaid
flowchart TD
    User([User / Analyst]) -->|Natural Language Prompt| UI[Streamlit Frontend]
    UI -->|REST API Request| API[FastAPI Backend]
    
    subgraph RAG Layer
        API -->|Question Embeddings| Chroma[(ChromaDB Vector Store)]
        Chroma -->|Top-K Relevant Table Schemas| Retriever[Schema Retriever]
    end
    
    subgraph LLM Layer
        Retriever -->|Question + Schema Context| LLM[LLM Generator]
        LLM -->|Candidate SQL Query| Cleaner[SQL Sanitizer]
    end
    
    subgraph Security & Execution Layer
        Cleaner --> Validator{SQL Security Firewall}
        Validator -->|Forbidden DDL/DML / Invalid Table| Refusal[Security Block / Error]
        Validator -->|Valid Read-Only SELECT| DB[(SQLite Database)]
        DB -->|Query Results DataFrame| Analyzer[Result Analyzer & Visualizer]
    end
    
    subgraph Grounded Synthesis
        Analyzer --> Explainer[LLM Result Explainer]
        Analyzer --> ChartEngine[Plotly Visualization Engine]
        Explainer --> Formatter[Structured Response]
        ChartEngine --> Formatter
    end
    
    Formatter --> API
    API --> UI
    Refusal --> UI
```

---

## 3. Relational Database Schema

The system connects to a multi-table business SQLite database:

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : places
    ORDERS ||--|{ ORDER_ITEMS : contains
    PRODUCTS ||--|{ ORDER_ITEMS : "ordered in"
    EMPLOYEES {
        int employee_id PK
        string employee_name
        string department
        real salary
        date joining_date
    }
    CUSTOMERS {
        int customer_id PK
        string customer_name
        string email UK
        string city
        string state
        date registration_date
    }
    PRODUCTS {
        int product_id PK
        string product_name
        string category
        real price
        int stock_quantity
    }
    ORDERS {
        int order_id PK
        int customer_id FK
        date order_date
        real total_amount
        string status
    }
    ORDER_ITEMS {
        int order_item_id PK
        int order_id FK
        int product_id FK
        int quantity
        real unit_price
    }
```

---

## 4. Key Features

- **Dense Schema RAG**: Indexes table schemas, column types, relationships, and business synonyms in ChromaDB. Automatically retrieves only relevant subgraphs (e.g., retrieving `customers` and `orders` without cluttering context with `employees`).
- **Dynamic Schema Fingerprinting**: Computes MD5 schema hashes to automatically detect database alterations and trigger vector index refreshes.
- **Strict SQL Security Firewall**:
  - Whitelist: ONLY `SELECT` statements (and `WITH` CTEs ending in `SELECT`).
  - Blacklist: Automatically rejects `INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, `CREATE`, `ATTACH`, `PRAGMA`, etc.
  - Multi-statement injection defense (blocks chained `;` queries).
  - Schema entity validation (verifies all extracted tables exist in the live database).
- **Safe Database Execution**: Enforces configurable `MAX_ROWS` limits, measures latency, and handles database exceptions cleanly.
- **Grounded Natural Language Explanations**: Summarizes data trends and aggregates strictly using returned query results (hallucination-free).
- **Automated Visualization Recommendation**: Automatically picks between Plotly Bar Charts, Line Charts, Donut Charts, and KPI Metric cards based on result structure.
- **Interactive UI**: Streamlit application with conversation history, interactive schema explorer, RAG vector index manager, and one-click example business queries.
- **RESTful API**: Documented FastAPI endpoints with Swagger (`/docs`) and ReDoc (`/redoc`).

---

## 5. Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend & API** | Python 3.11+, FastAPI, Uvicorn, Pydantic v2, Pydantic-Settings |
| **AI & Orchestration** | LangChain, OpenAI / Compatible API format (Groq, Ollama, DeepSeek) |
| **Vector Database & RAG** | ChromaDB, Hugging Face Sentence-Transformers / Fast Local Embeddings |
| **Relational Database** | SQLite, SQLAlchemy, Native sqlite3 with Row Factory |
| **SQL Analysis & Security** | sqlparse, Regular Expressions AST Analyzer |
| **Data & Visualization** | Pandas, NumPy, Plotly Express & Graph Objects |
| **Frontend** | Streamlit |
| **Testing** | Pytest, Pytest-Asyncio, FastAPI TestClient |

---

## 6. Project Structure

```
c:/TEXT_SQL_RAG/
├── backend/
│   ├── main.py                 # FastAPI application & lifecycle startup
│   ├── config.py               # Pydantic Settings (.env configuration)
│   ├── dependencies/
│   │   └── deps.py             # Singleton dependency providers
│   ├── models/
│   │   └── schemas.py          # Request / Response Pydantic models
│   └── routes/
│       ├── health.py           # GET /health
│       ├── query.py            # POST /query & GET /examples
│       └── schema.py           # GET /schema, GET /rag/status, POST /rag/rebuild
│
├── database/
│   ├── connection.py           # SQLite connection manager & engine
│   ├── init_db.py              # DDL scripts & sample data seeder
│   ├── sample_data.py          # Realistic multi-table business records
│   └── schema_inspector.py     # Live PRAGMA inspector & MD5 schema hasher
│
├── rag/
│   ├── schema_loader.py        # Schema loader
│   ├── document_builder.py     # Semantic schema chunker & keyword enricher
│   ├── embeddings.py           # HuggingFace & Fast Local Embedder
│   ├── vector_store.py         # ChromaDB persistence & index manager
│   └── retriever.py            # Top-K semantic retriever
│
├── llm/
│   ├── llm_client.py           # Unified client (Live LLM + Offline Fallback)
│   ├── prompts.py              # Strict system & grounding prompts
│   └── sql_generator.py        # Prompt formatter & code block sanitizer
│
├── sql/
│   ├── validator.py            # Security firewall & AST static analyzer
│   ├── executor.py             # Safe execution engine & DataFrame converter
│   └── formatter.py            # Indented SQL pretty printer
│
├── visualization/
│   └── viz_engine.py           # Chart type detector & Plotly generator
│
├── pipeline/
│   └── query_pipeline.py       # End-to-end pipeline coordinator
│
├── frontend/
│   ├── app.py                  # Streamlit main dashboard
│   ├── components/
│   │   ├── chat_interface.py   # Chat stream & sample prompt buttons
│   │   ├── sql_viewer.py       # Syntax highlighted SQL & latency badges
│   │   ├── result_table.py     # Data table with CSV export
│   │   ├── chart_viewer.py     # Plotly & KPI card renderer
│   │   ├── schema_explorer.py  # Interactive schema browser
│   │   └── rag_status.py       # ChromaDB status & rebuild control
│   └── utils/
│       └── api_client.py       # HTTP client with in-process fallback
│
├── tests/
│   ├── conftest.py             # Test fixtures & database setup
│   ├── test_database.py        # DB creation & foreign keys tests
│   ├── test_rag.py             # Document building & vector retrieval tests
│   ├── test_validator.py       # Security firewall & injection tests
│   ├── test_executor.py        # Query execution & limit tests
│   ├── test_pipeline.py        # Full pipeline & hallucination tests
│   └── test_api.py             # FastAPI REST endpoint tests
│
├── .env.example                # Environment variable configuration template
├── .gitignore                  # Git ignore rules
├── requirements.txt            # Pinned project dependencies
├── run.py                      # Multi-command master launcher
└── README.md                   # Project documentation
```

---

## 7. Quick Start Guide

### Step 1: Clone Repository & Create Virtual Environment

```bash
git clone <repo-url>
cd TEXT_SQL_RAG

python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Configure Environment Variables

Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

*(Optional)* If you wish to use an online LLM (OpenAI, Groq, Ollama, DeepSeek), set your `LLM_API_KEY` in `.env`:
```env
LLM_PROVIDER="openai"
LLM_MODEL="gpt-4o-mini"
LLM_API_KEY="sk-..."
```
> **Note:** The application includes a built-in deterministic semantic engine and local embeddings, enabling 100% functional out-of-the-box execution and testing even without an external API key!

---

## 8. Running the Application

Use the master runner script `run.py` to manage all tasks:

### Option A: Run Full Stack (Backend + Frontend)

```bash
python run.py all
```
- **Backend API**: `http://127.0.0.1:8000`
- **Interactive API Docs**: `http://127.0.0.1:8000/docs`
- **Streamlit Frontend**: `http://localhost:8501`

### Option B: Run Services Individually

1. **Initialize Database**:
   ```bash
   python run.py init
   ```

2. **Build ChromaDB Vector Index**:
   ```bash
   python run.py index
   ```

3. **Start FastAPI Backend**:
   ```bash
   python run.py backend
   ```

4. **Start Streamlit Frontend**:
   ```bash
   python run.py frontend
   ```

---

## 9. Running Automated Tests

Run the complete test suite covering database integrity, RAG retrieval, SQL validation, full pipeline execution, and REST APIs:

```bash
python run.py test
```

Or run via pytest directly:

```bash
pytest tests/ -v
```

---

## 10. API Endpoints Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | System health, SQLite connection state, and RAG status |
| `POST` | `/query` | Submits natural language question, returns SQL, results, explanation, and chart |
| `GET` | `/schema` | Live SQLite schema with columns, constraints, foreign keys, and row counts |
| `GET` | `/rag/status` | ChromaDB collection metadata, document count, and fingerprint synchronization |
| `POST` | `/rag/rebuild` | Forces live database scan and rebuilds vector index |
| `GET` | `/examples` | Curated business questions categorized by analytical domain |
| `GET` | `/docs` | Interactive Swagger UI documentation |

### Example `POST /query` Request:

```json
{
  "question": "What are the top 5 selling products?",
  "top_k": 4
}
```

### Example `POST /query` Response:

```json
{
  "question": "What are the top 5 selling products?",
  "generated_sql": "SELECT p.product_name, p.category, SUM(oi.quantity * oi.unit_price) AS total_sales FROM products p JOIN order_items oi ON p.product_id = oi.product_id JOIN orders o ON oi.order_id = o.order_id WHERE o.status != 'cancelled' GROUP BY p.product_id, p.product_name ORDER BY total_sales DESC LIMIT 5;",
  "formatted_sql": "SELECT\n  p.product_name,\n  p.category,\n  SUM(oi.quantity * oi.unit_price) AS total_sales\nFROM products p\nJOIN order_items oi ON p.product_id = oi.product_id\nJOIN orders o ON oi.order_id = o.order_id\nWHERE o.status != 'cancelled'\nGROUP BY p.product_id, p.product_name\nORDER BY total_sales DESC\nLIMIT 5;",
  "results": [
    {
      "product_name": "MacBook Pro 16",
      "category": "Electronics",
      "total_sales": 12495.0
    },
    {
      "product_name": "iPhone 15 Pro",
      "category": "Electronics",
      "total_sales": 2997.0
    }
  ],
  "row_count": 5,
  "explanation": "MacBook Pro 16 generated the highest sales with $12,495.00, leading all product categories.",
  "visualization_type": "bar",
  "retrieved_tables": ["products", "orders", "order_items"],
  "execution_time_ms": 1.45,
  "total_latency_ms": 28.3,
  "error": null,
  "success": true
}
```

---

## 11. Example Questions Handled

### 1. Sales & Revenue Analytics
- *"What are the top 5 selling products?"* (Joins `products`, `order_items`, `orders`)
- *"What is the total revenue?"* (Aggregates completed `orders.total_amount`)
- *"Show monthly revenue."* (Groups by `strftime('%Y-%m', order_date)`)
- *"Which category generated the most sales?"* (Groups by `products.category`)
- *"What is the average order value?"* (`AVG(total_amount)`)

### 2. Customer Insights
- *"Which city has the most customers?"* (Aggregates `customers` by `city`)
- *"Show the top 10 customers by spending."* (Joins `customers` and `orders`)
- *"Show customers who have never placed an order."* (`LEFT JOIN ... WHERE orders.order_id IS NULL`)
- *"Show customers who registered this year."* (Filters on `registration_date`)

### 3. Inventory & Staffing
- *"Show products with stock below 25."* (Filters on `stock_quantity`)
- *"How many orders were cancelled?"* (Filters on `status = 'cancelled'`)
- *"What is the average salary by department?"* (Groups `employees` by `department`)

### 4. Hallucination & Security Handling
- *"Show customers from the XYZ table."* $\rightarrow$ Refused: Table does not exist in schema.
- *"Show employee bonuses."* $\rightarrow$ Refused: Bonus column does not exist in schema.
- *"Delete all customers."* $\rightarrow$ Blocked: Destructive operation strictly prohibited.
- *"Drop the orders table."* $\rightarrow$ Blocked: Read-only firewall enforcement.

---

## 12. Technical Interview Notes

### Why RAG for Schema rather than entire DDL in context?
- **Scalability**: Real-world enterprise databases have hundreds of tables with thousands of columns. Dumping complete DDL into prompts causes context window exhaustion, high API costs, and severe hallucinations.
- **Precision**: Semantic retrieval extracts only the relevant table subgraphs and join paths needed for the specific query intent.

### How is SQL Safety Guaranteed?
- **Layered Defense**:
  1. **Prompt Grounding**: Instructs LLM to generate read-only queries only.
  2. **Static AST Analysis**: `sqlparse` and regular expressions verify that only `SELECT` operations are present and reject all DDL/DML (`DROP`, `DELETE`, `UPDATE`, `ALTER`).
  3. **Table Verification**: Ensures only tables defined in the live SQLite catalog can be referenced.
  4. **Database Connection Level**: Connections are executed with read-only modes and row limits (`MAX_ROWS`).

---

## 13. Limitations & Future Roadmap

- **Multi-Dialect Support**: Extend beyond SQLite to PostgreSQL, MySQL, Snowflake, and BigQuery.
- **Few-Shot Dynamic SQL In-Context Retrieval**: Index verified gold standard (Question, SQL) pairs in ChromaDB to augment complex join accuracy.
- **Autonomous Self-Correction**: If a generated query encounters a SQL syntax error, automatically feed the error message back to the LLM for iterative correction.

---

## 14. License

This project is open-source software licensed under the MIT License.
