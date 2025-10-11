from langchain_community.document_loaders import PyMuPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain.chains.question_answering import load_qa_chain
from langchain.prompts import PromptTemplate
import os

# Define a variable to hold the vector store in memory for a single session
# For Phase 1, we will only have one document at a time
vector_store = None

def process_and_store_pdf(file_path: str):
    """
    Loads, chunks, and embeds a PDF file, storing the embeddings in a FAISS vector store.
    """
    global vector_store
    
    # 1. Load the PDF document using PyMuPDFLoader
    loader = PyMuPDFLoader(file_path)
    documents = loader.load()

    # 2. Split the document into smaller, manageable chunks
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, 
         chunk_overlap=200, 
         length_function=len)
    docs = text_splitter.split_documents(documents)

    # 3. Create a vector store from the document chunks
    # We use OpenAIEmbeddings to convert the text chunks into vectors
    embeddings = OpenAIEmbeddings(openai_api_key=os.getenv("OPENAI_API_KEY"))
    vector_store = FAISS.from_documents(docs, embeddings)
    print("PDF processed and vector store created.")

def query_rag_pipeline(query: str) -> str:
    """
    Performs simlarity search and uses llm to answer the user query"""

    global vector_store
    if not vector_store:
        return "No document has been processed yet. Please upload a PDF first."

    #1 Perform similarity search to retrieve relevant document chunks
    docs = vector_store.similarity_search(query)
    # Add a print statement to see the retrieved documents
    for doc in docs:
        print(f"--- Retrieved Document ---")
        print(doc.page_content)
        print(f"--- Metadata: {doc.metadata}")
        print("-" * 20)
        
    #2 Use a language model to generate an answer based on the retrieved chunks
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0, openai_api_key=os.getenv("OPENAI_API_KEY"))

    #3 Define a prompt template for the QA chain
    prompt_template = """
    You are an AI study assistant. Use the following context to answer the question.
    If the answer is not in the context, say "I don't have enough information to answer that based on the provided notes."
    
    Context: {context}
    Question: {question}
    Answer:
    """
    PROMPT = PromptTemplate(template=prompt_template, input_variables=["context", "question"])

    #4 Setup QA Chain to process the request
    chain = load_qa_chain(llm, chain_type="stuff", prompt=PROMPT)
    
    # 5. Run the chain with the found documents and the user's query
    response = chain.run(input_documents=docs, question=query)

    return response

# Clean up the file after processing
def clean_up_file(file_path: str):
    if os.path.exists(file_path):
        os.remove(file_path)