import os
import json
import random
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware  # <--- NEW IMPORT
from pydantic import BaseModel
from dotenv import load_dotenv

# Import AI Libraries
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_pinecone import PineconeVectorStore

# 1. SETUP
load_dotenv()
app = FastAPI()

# --- NEW: UNLOCK SERVER FOR WEBSITE (CORS) ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all connections (website, mobile, etc.)
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods (POST, GET, etc.)
    allow_headers=["*"],
)
# ---------------------------------------------

# Load Keys
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
INDEX_NAME = "history-avatar-index"

# 2. Load the Question Bank
try:
    with open("questions.json", "r", encoding="utf-8") as f:
        QUESTION_BANK = json.load(f)
        print(f"✅ Loaded {len(QUESTION_BANK)} questions.")
except FileNotFoundError:
    print("❌ Error: questions.json not found! Make sure you created it.")
    QUESTION_BANK = []

# 3. Initialize AI Components
# Use the Free Embedding Model
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

# Connect to Pinecone Database
vectorstore = PineconeVectorStore(
    index_name=INDEX_NAME,
    embedding=embeddings,
    pinecone_api_key=PINECONE_API_KEY
)

# Initialize Groq (The Intelligent Brain)
# Using the updated model to avoid deprecation errors
llm = ChatGroq(
    temperature=0.3,
    model_name="llama-3.3-70b-versatile",
    api_key=GROQ_API_KEY
)


class UserRequest(BaseModel):
    session_stage: str  # 'intro' or 'chat'
    message: str = ""


@app.post("/chat")
async def chat_endpoint(req: UserRequest):
    # --- SCENARIO 1: INTRO ---
    if req.session_stage == "intro":
        return {
            "avatar_response": (
                "Namaste! I am your history guide. We are exploring 'How, When and Where'. "
                "I can explain why dates matter, how James Mill periodised history, "
                "or what official British records tell us. Where shall we start?"
            ),
            "suggested_questions": [
                "Why are dates important?",
                "Who was James Mill?",
                "What are official records?"
            ]
        }

    # --- SCENARIO 2: CHAT & SUGGEST ---

    # 1. Search Knowledge Base (RAG)
    docs = vectorstore.similarity_search(req.message, k=3)
    context_text = "\n\n".join([d.page_content for d in docs])

    # 2. Generate Answer (Groq)
    system_prompt = (
        "You are an expert historian teaching students about historiography. "
        "Answer the question using ONLY the provided context. "
        "Keep it clear, short (under 60 words), and educational."
        f"\n\nCONTEXT:\n{context_text}"
    )

    try:
        response = llm.invoke([("system", system_prompt), ("human", req.message)])
        ai_answer = response.content
    except Exception as e:
        ai_answer = "I am having trouble reading the archives right now. Please try again."
        print(f"Groq Error: {e}")

    # 3. Smart Suggestions Logic
    detected_category = "general"

    if docs:
        content_snippet = (docs[0].page_content + str(docs[0].metadata)).lower()

        if "mill" in content_snippet or "period" in content_snippet:
            detected_category = "periodisation"
        elif "date" in content_snippet:
            detected_category = "dates"
        elif "colonial" in content_snippet or "british" in content_snippet:
            detected_category = "colonialism"
        elif "survey" in content_snippet or "map" in content_snippet or "census" in content_snippet:
            detected_category = "surveys"
        elif "record" in content_snippet or "archive" in content_snippet:
            detected_category = "records"
        elif "source" in content_snippet or "diary" in content_snippet:
            detected_category = "sources"

    # Filter questions from bank
    relevant_qs = [q['text'] for q in QUESTION_BANK if q.get('category') == detected_category]

    # Pick 3 suggestions
    if len(relevant_qs) >= 3:
        next_options = random.sample(relevant_qs, 3)
    else:
        # Fallback to random general questions if we don't have enough specific ones
        all_qs = [q['text'] for q in QUESTION_BANK]
        next_options = random.sample(all_qs, 3) if len(all_qs) > 3 else all_qs

    return {
        "avatar_response": ai_answer,
        "suggested_questions": next_options
    }