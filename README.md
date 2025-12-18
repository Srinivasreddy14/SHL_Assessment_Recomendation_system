# SHL Assessment Recommender (AI-Powered)

![Status](https://img.shields.io/badge/Status-Live-success) ![Python](https://img.shields.io/badge/Python-3.9+-blue) ![Docker](https://img.shields.io/badge/Docker-Ready-2496ED) ![Azure](https://img.shields.io/badge/Azure-Deployed-0078D4)

An intelligent RAG (Retrieval-Augmented Generation) application that helps HR professionals find the right SHL assessments using natural language queries. Built with FastAPI, LangChain, Google Gemini, and deployed on Azure.

## 🚀 Live Demo
**Base URL:** `https://shl-assessment-url-c4gjfmg9f2cxa4a4.southeastasia-01.azurewebsites.net/`  
**API Documentation:** `https://shl-assessment-url-c4gjfmg9f2cxa4a4.southeastasia-01.azurewebsites.net/docs`

## ✨ Features
* **Semantic Search:** Find assessments by describing the role (e.g., "Junior Java Dev with SQL skills").
* **Smart Metadata:** Returns Duration, Adaptive Support, and Remote Availability for every test.
* **Dual Interface:** * **Web UI:** A clean, card-based dashboard for human users.
    * **REST API:** A strict JSON endpoint for machine integration.
* **RAG Architecture:** Uses FAISS for retrieval and Google Gemini for reasoning.

## 🛠️ Tech Stack
* **Backend:** FastAPI, Uvicorn
* **AI/LLM:** LangChain, Google Gemini (gemini-2.5-flash)
* **Vector DB:** FAISS (Facebook AI Similarity Search)
* **Frontend:** HTML, CSS, JavaScript (Vanilla)
* **Deployment:** Docker, Azure Web App for Containers

## 📂 Project Structure
```text
shl_app/
├── dataset/
│   └── Gen_AI Dataset.xlsx   # Source data for assessments
├── static/                   # CSS and JS files
├── templates/                # HTML templates
├── main.py                   # FastAPI application entry point
├── rag_engine.py             # RAG logic (LangChain + Gemini)
├── Dockerfile                # Docker configuration
└── requirements.txt          # Python dependencies
