# 🇮🇳 TaxGPT India: AI-Powered ITR Copilot

![Status](https://img.shields.io/badge/Status-Beta-blue)
![Python](https://img.shields.io/badge/Python-3.10+-yellow)
![AI](https://img.shields.io/badge/AI-Ollama%203.2-orange)

TaxGPT India is a **privacy-first**, local AI assistant designed to help Indian taxpayers analyze their financial documents (Form-16, AIS, Capital Gains), compute taxes deterministically, and optimize their filings under the Old vs. New Regime.

> **Why this matters**: Unlike cloud-based tools, TaxGPT runs entirely on your machine. Your sensitive financial data **never** leaves your device.

## 🚀 Key Features

*   **📄 Document Intelligence**: Drag & drop PDF parsing for Form-16.
*   **🧠 Hybrid AI Architecture**: Uses **Ollama 3.2** for reasoning/extraction and a **Deterministic Python Engine** for 100% accurate tax math.
*   **⚖️ Regime-vs-Regime**: Real-time comparison of Old vs. New Tax Regime (AY 2025-26).
*   **🔒 Privacy First**: Zero data egress. Everything runs on `localhost`.
*   **✨ Premium UI**: Clean, responsive interface built with TailwindCSS and Jinja2.

## 🏗️ Architecture

The system follows a monolithic "Service-Oriented" architecture within Flask:

```
├── app/
│   ├── services/
│   │   ├── ocr_engine.py      # PDF -> Text (PDFPlumber)
│   │   ├── llm_engine.py      # Text -> JSON (Ollama 3.2)
│   │   └── tax_engine.py      # JSON -> Tax Calc (Python Logic)
│   ├── routes/                # API & UI Endpoints
│   └── templates/             # Jinja2 + Tailwind Frontend
├── documents/                 # Local storage for temp uploads
└── run.py                     # Entry point
```

## 🛠️ Tech Stack

*   **Backend**: Flask, SQLModel/SQLAlchemy
*   **AI/ML**: Ollama (Llama 3.2), LangChain ideas, PDFPlumber
*   **Frontend**: HTML5, TailwindCSS, Vanilla JS
*   **Database**: SQLite (Dev) / PostgreSQL (Prod)

## 🏃‍♂️ Getting Started

### Prerequisites

1.  **Python 3.10+** installed.
2.  **[Ollama](https://ollama.ai)** installed and running.
    ```bash
    ollama serve
    ollama run llama3.2
    ```

### Installation

1.  Clone the repository:
    ```bash
    git clone https://github.com/yourusername/taxgpt-india.git
    cd taxgpt-india
    ```

2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

3.  Run the application:
    ```bash
    python run.py
    ```

4.  Open **http://localhost:5000** in your browser.

## 🧪 Usage

1.  Go to the **Analysis** page.
2.  Upload your **Form-16 Part B** (PDF).
3.  The system will:
    *   Extract Gross Salary, 80C, 80D, etc.
    *   Calculate tax under both regimes.
    *   Recommend the best option for you.

## ⚠️ Disclaimer

This project is for **educational purposes only**. It is not professional tax advice. Always consult a CA before filing your returns.

## 📜 License

MIT License
