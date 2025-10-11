import os
from fastapi import HTTPException
import psycopg2
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain.chains.question_answering import load_qa_chain
from langchain.prompts import PromptTemplate
from langchain_community.document_loaders import PyMuPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from pydantic import BaseModel
from typing import List


session_indexes = {}  # key: session_id, value: FAISS vector store
# FAISS path and OpenAI key
FAISS_INDEX_PATH = os.getenv("FAISS_INDEX_DIR", "/Volumes/PortableSSD/workspaces/student-study-buddy/faiss")

# Global FAISS & embeddings
vector_store = None
embeddings = None

# --- Postgres Connection ---
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("POSTGRES_USER", "postgres")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "password")
DB_NAME = os.getenv("POSTGRES_DB", "myragdb")


class Message(BaseModel):
    role: str
    content: str
    created_at: str

class SessionDetails(BaseModel):
    session_id: str
    created_at: str
    messages: List[Message]

def get_db_conn():
    return psycopg2.connect(
        host="localhost",
        user=DB_USER,
        password=DB_PASSWORD,
        dbname=DB_NAME
    )

# --- RAG Initialization ---
def init_rag_components():
    global vector_store, embeddings
    if embeddings is None:
        OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
        print (f"OPENAI_API_KEY 2: {OPENAI_API_KEY}")
        embeddings = OpenAIEmbeddings(openai_api_key=OPENAI_API_KEY)
    if os.path.exists(FAISS_INDEX_PATH):
        try:
            vector_store = FAISS.load_local(
                FAISS_INDEX_PATH, embeddings, allow_dangerous_deserialization=True
            )
        except:
            vector_store = None
    else:
        vector_store = None


def save_session_to_db(session_id: str, user_id: int):
    try:
        conn = get_db_conn()
        cur = conn.cursor()
        cur.execute("INSERT INTO sessions (session_id,user_id) VALUES (%s,%s) ON CONFLICT DO NOTHING", (session_id,user_id))
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Error saving session: {e}")

def is_valid_session(session_id: str, user_id: int) -> bool:
    try:
        conn = get_db_conn()
        cur = conn.cursor()
        cur.execute(
            "SELECT 1 FROM sessions WHERE session_id = %s AND user_id = %s",
            (session_id, user_id)
        )
        result = cur.fetchone()
        cur.close()
        conn.close()
        return result is not None
    except Exception as e:
        print(f"Error validating session: {e}")
        return False
    
def save_message_to_db(session_id: str, sender: str, text: str):
    try:
        conn = get_db_conn()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO messages (session_id, role, content) VALUES (%s, %s, %s)",
            (session_id, sender, text)
        )
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Error saving message: {e}")

def get_session_details_for_session(session_id: str, user_id:int) -> SessionDetails:
    try:
        conn = get_db_conn()
        cur = conn.cursor()

        # Get session metadata
        cur.execute(
            "SELECT session_id, created_at FROM sessions WHERE session_id = %s AND user_id = %s",
            (session_id,user_id)
        )
        session_row = cur.fetchone()
        if not session_row:
            raise HTTPException(status_code=404, detail="Session not found or not owned by user")

        # Get messages
        cur.execute(
            "SELECT role, content, created_at FROM messages WHERE session_id = %s ORDER BY created_at ASC",
            (session_id,)
        )
        messages_rows = cur.fetchall()

        messages = [
            Message(role=row[0], content=row[1], created_at=str(row[2]))
            for row in messages_rows
        ]

        return SessionDetails(
            session_id=session_row[0],
            created_at=str(session_row[1]),
            messages=messages
        )

    finally:
        cur.close()
        conn.close()
        
# --- Process PDF ---
def process_and_store_pdf(file_path: str, session_id: str = "default"):
    global session_indexes, embeddings
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    print (f"OPENAI_API_KEY 2: {OPENAI_API_KEY}")
    if embeddings is None:
        embeddings = OpenAIEmbeddings(openai_api_key=OPENAI_API_KEY)
    loader = PyMuPDFLoader(file_path)
    documents = loader.load()
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    docs = text_splitter.split_documents(documents)

    # Get session-specific vector store
    vector_store = session_indexes.get(session_id)
    if vector_store is None:
        vector_store = FAISS.from_documents(docs, embeddings)
    else:
        vector_store.add_documents(docs)

    # Save to session-specific folder
    os.makedirs(os.path.join(FAISS_INDEX_PATH, session_id), exist_ok=True)
    vector_store.save_local(os.path.join(FAISS_INDEX_PATH, session_id))

    session_indexes[session_id] = vector_store

# --- Query RAG Pipeline with session support ---

# services/rag_pipeline_phase2.py


def query_rag_pipeline_2(query: str, session_id: str = "default") -> str:
    global session_indexes

    # If session index doesn't exist, initialize/load it
    if session_id not in session_indexes:
        # Load persistent index from Postgres (or disk)
        session_indexes[session_id] = load_faiss_index(session_id)
    vector_store = session_indexes[session_id]

    if not vector_store:
        return "No documents available for this session."

    docs = vector_store.similarity_search(query)

    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0,
        openai_api_key=os.getenv("OPENAI_API_KEY")
    )

    prompt_template = """
    You are an AI assistant. Use the context to answer the question.
    If the answer is not in the context, respond "I don't have enough information."
    Context: {context}
    Question: {question}
    Answer:
    """
    chain = load_qa_chain(
        llm,
        chain_type="stuff",
        prompt=PromptTemplate(template=prompt_template, input_variables=["context", "question"])
    )

    response = chain.run(input_documents=docs, question=query)
    return response

# Example: initializing a session when a user starts
def init_session(session_id: str):
    """Initialize a session if it doesn't exist yet."""
    if session_id not in session_indexes:
        session_indexes[session_id] = None  # will be created on first PDF upload


def load_faiss_index(session_id: str):
    """
    Load the FAISS index for a given session.
    Returns None if index doesn't exist.
    """
    embeddings = OpenAIEmbeddings(openai_api_key=os.getenv("OPENAI_API_KEY"))
    index_path = os.path.join(FAISS_INDEX_PATH, session_id)

    if os.path.exists(index_path) and os.path.isdir(index_path):
        try:
            return FAISS.load_local(
                index_path,
                embeddings,
                allow_dangerous_deserialization=True
            )
        except Exception as e:
            print(f"Error loading FAISS index for session {session_id}: {e}")
            return None
    else:
        # No index exists yet for this session
        return None
    
# Clean up the file after processing
def clean_up_file(file_path: str):
    if os.path.exists(file_path):
        os.remove(file_path)