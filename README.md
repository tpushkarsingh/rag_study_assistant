# Student Study Buddy: A Personal Knowledge Assistant

This repository contains the full-stack application for the **Student Study Buddy**, an AI-powered personal knowledge assistant built on a Retrieval-Augmented Generation (RAG) pipeline. This project is a blueprint for building a custom, agentic AI capable of understanding and interacting with your own private data.

**Project Status:** **Phase 1: Foundational RAG MVP** is complete and functional.

***

### 🚀 Roadmap & Vision

Our goal is to evolve this project from a single-document Q&A tool into a comprehensive, agentic knowledge assistant.

!(roadmap.png)

***

### ✨ Features

* **PDF Ingestion:** Upload any PDF document to create a custom knowledge base.
* **Contextual Q&A:** Ask questions about the document and receive accurate answers grounded solely in the provided content.
* **Hallucination-Free:** The RAG pipeline ensures the AI does not invent facts, providing trustworthy and verifiable responses.

***

### 🛠️ Technology Stack

This project is built with a modern, modular architecture.

**Backend**
* **Framework:** FastAPI
* **AI Libraries:** LangChain, langchain-community
* **LLM Integration:** OpenAI
* **Vector Store:** FAISS (In-memory)
* **Environment:** Python 3.10+

**Frontend**
* **Framework:** React.js
* **UI Components:** Tailwind CSS (or other styling library)
* **Package Manager:** npm / yarn

***

### 📦 Getting Started

Follow these steps to get the project up and running on your local machine.

#### **Prerequisites**

* Python 3.10 or higher
* Node.js and npm
* An OpenAI API Key

#### **1. Backend Setup**

Navigate to the backend directory, set up your environment, and start the server.

```bash
cd student-study-buddy/backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env

Open the .env file and replace YOUR_OPENAI_API_KEY with your actual key.

Run the server with Uvicorn:
uvicorn main:app --reload

2. Frontend Setup

Open a new terminal, navigate to the frontend directory, and start the React development server.

Bash
cd student-study-buddy/frontend/frontend
npm install
npm start
The frontend application will open in your browser at http://localhost:3000.

🤝 Contribution

This project is open-source, and we welcome contributions.

📄 License

This project is licensed under the MIT License.