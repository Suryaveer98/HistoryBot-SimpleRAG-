# HistoriographRAG – History Teaching Assistant

## 1. Project Overview

HistoriographRAG is a simple AI-powered history assistant designed as a college-level project. It can answer questions about Indian history, such as colonial policies, tribal movements, revenue systems, and the 1857 rebellion.

The main idea is to combine a small knowledge base of historical topics with an AI model to generate answers. The system retrieves relevant information from stored documents and then provides clear, concise explanations.

This project demonstrates the concept of Retrieval-Augmented Generation (RAG) in an easy-to-understand way.



## 2. Features

Answers student questions about Indian history.

Suggests related questions for further learning.

Uses a simple search-and-retrieve method for accurate answers.

Fully implemented with Python, FastAPI, and a static HTML front-end.



## 3. How It Works (Simplified)

### 1>Data Storage

Historical topics are stored in a JSON file (history_data.json) with sections, topics, key points, and examples.

### 2>Embedding Generation

Each topic is converted into a vector representation using a lightweight embedding model.

These vectors are stored in a Pinecone vector database for fast retrieval.

### 3>Question Processing

When a user asks a question, the system converts the question into a vector and finds the closest topics in the database.

### 4>Answer Generation

The AI model generates a short explanation using only the retrieved context.

Responses are kept concise (under 60 words) and student-friendly.

### 5>Suggested Questions

The system also recommends related questions to help students explore topics further.



## 4.System Architecture

User → Frontend (HTML/JS) → FastAPI Backend → RAG Pipeline → Pinecone Vector Database → AI Model

### Components:-
>Frontend: HTML and JavaScript for user interaction.

>Backend: Python + FastAPI handles queries and retrieval.

>Database: Pinecone stores vector representations of historical topics.

>AI Model: Generates short answers based on retrieved context.



## 5. Tools & Technologies

>Python – main programming language.

>FastAPI – backend API framework.

>Pinecone – vector database for retrieval.

>SentenceTransformers – lightweight embeddings for semantic search.

>Groq LLaMA-3.3-70B – large language model for generating answers.

>HTML/JS – simple frontend for student interaction.



## 6.Folder Structure

.
├── main.py               # Backend and API
├── ingest.py             # Converts history data into vector database
├── generate_question.py  # Creates suggested questions
├── history_data.json     # Historical topics knowledge base
├── questions.json        # Suggested questions
├── index.html            # Frontend
├── requirements.txt      # Python dependencies
└── .env                  # API keys (Pinecone, Groq)



## 7.Limitation
The project only covers Indian history topics stored in the JSON file.

The AI cannot answer questions outside its knowledge base.

No long-term memory; each question is independent.

Suggested questions are generated with a simple heuristic and not dynamically learned.



## 8.Installation ans Setup
 ### 1>Clone the project:
   git clone <your-repo-link>
   cd historiographrag

 ### 2>Create Virtual Environment:
   python -m venv venv
   source venv/bin/activate

 ### 3>Install Dependencies and Setup .env file:
   pip install -r requirements.txt

   PINECONE_API_KEY=your_pinecone_api_key
   GROQ_API_KEY=your_groq_api_key

 ### 4>Build the vector index:
   python ingest.py

 ### 5>Run the Backend:
   uvicorn main:app --reload

 ### 6>Run the Frontend:
   Open index.html in your browser and start asking history questions!

   
