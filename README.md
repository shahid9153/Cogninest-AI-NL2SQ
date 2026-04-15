# 🏥 AI-Powered Natural Language to SQL (NL2SQL) System
**Position:** AI/ML Developer Intern Screening | **Company:** COGNINEST AI

## 📌 Project Overview
[cite_start]This repository contains a professional-grade NL2SQL system designed for a Clinic Management System[cite: 17]. [cite_start]Unlike traditional prompting, this project implements an **Agentic RAG (Retrieval-Augmented Generation)** architecture using **Vanna 2.0**[cite: 68, 71]. [cite_start]It allows users to query a complex SQLite database containing patient, doctor, appointment, treatment, and invoice data using natural English [cite: 18-29].

[cite_start]**LLM Provider:** Google Gemini (`gemini-2.5-flash`) [cite: 89, 207]

---

## 🏗️ Architecture Overview
The system utilizes a modern agentic workflow. [cite_start]When a user asks a question, the Vanna Agent retrieves context from a local vector memory (seeded with validated Q&A pairs), generates a SQL query via Gemini, validates the query for safety, and executes it against the database[cite: 72, 77, 104].

```mermaid
graph TD
    A[User / Client] -->|POST /chat| B[FastAPI Server]
    B --> C{Vanna 2.0 Agent}
    
    subgraph Agentic RAG Workflow
    C -->|1. Search Context| D[(DemoAgentMemory)]
    D -->|2. Retrieve Q&A Pairs| C
    C -->|3. Generate SQL| E[Google Gemini]
    E -->|4. Return SQL| C
    C -->|5. Validate & Execute| F[(SQLite Database)]
    F -->|6. Return Data| C
    C -->|7. Generate Chart| G[Plotly Tool]
    end
    
    C -->|8. Structured JSON Response| B
    B --> A
