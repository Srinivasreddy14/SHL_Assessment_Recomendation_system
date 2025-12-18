import os
import pandas as pd
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser

class SHLAdvisor:
    def __init__(self, excel_path: str):
        self.excel_path = excel_path
        self.vector_db = None
        self.llm = None
        self.prompt = None
        self.is_ready = False

    def initialize(self):
        """Loads data, builds FAISS index, and sets up LLM."""
        print("--- Initializing SHL RAG Engine ---")
        
        # 1. API Setup
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY not found in environment variables.")

        # 2. Data Loading
        if not os.path.exists(self.excel_path):
            # Create a dummy file if missing just to prevent crash during testing
            print(f"Warning: {self.excel_path} not found. Ensure you upload the dataset.")
            return

        print("Loading dataset...")
        df = pd.read_excel(self.excel_path, sheet_name="Train-Set")
        
        # 3. Process Data
        knowledge_base = []
        grouped = df.groupby('Assessment_url')['Query'].apply(list).reset_index()

        for _, row in grouped.iterrows():
            url = row['Assessment_url']
            user_queries = " ".join(row['Query'])
            
            # Extract readable name
            slug = url.split('/')[-2] if url.endswith('/') else url.split('/')[-1]
            name = slug.replace('-', ' ').title()

            doc = Document(
                page_content=f"Assessment Name: {name}\nKeywords: {name}\nTypical User Queries: {user_queries}",
                metadata={"url": url, "name": name}
            )
            knowledge_base.append(doc)

        # 4. Vector Store
        print("Building Vector Index...")
        embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001", google_api_key=api_key)
        self.vector_db = FAISS.from_documents(knowledge_base, embeddings)

        # 5. LLM Setup
        self.llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.1, google_api_key=api_key)
        
        # --- STRICT JSON PROMPT ---
        self.prompt = PromptTemplate(
            template="""
            You are an expert SHL Assessment Consultant.
            USER QUERY: "{query}"

            RETRIEVED CANDIDATES:
            {context}

            INSTRUCTIONS:
            1. Recommend 1-3 assessments relevant to the user's role.
            2. You MUST return a valid JSON object with a key "recommended_assessments".
            3. For each assessment, you MUST infer/generate these specific fields:
               - "url": The exact URL from the candidate.
               - "name": A clean, professional title.
               - "adaptive_support": "Yes" or "No" (Infer based on test type).
               - "description": A 1-sentence professional summary.
               - "duration": An integer (minutes). Default to 30 or 45 if unknown.
               - "remote_support": "Yes" or "No".
               - "test_type": A list of strings (e.g., ["Cognitive", "Coding"]).

            EXAMPLE JSON OUTPUT:
            {{
                "recommended_assessments": [
                    {{
                        "url": "https://www.shl.com/...",
                        "name": "Python Coding Test",
                        "adaptive_support": "No",
                        "description": "Evaluates Python scripting and data structures.",
                        "duration": 45,
                        "remote_support": "Yes",
                        "test_type": ["Technical", "Coding"]
                    }}
                ]
            }}

            JSON OUTPUT:
            """,
            input_variables=["query", "context"]
        )
        
        self.is_ready = True
        print("--- Engine Ready ---")

    def get_recommendations(self, user_query: str):
        if not self.is_ready:
            # Fallback for testing without DB
            return {"recommended_assessments": []}

        # 1. Retrieve
        retriever = self.vector_db.as_retriever(search_kwargs={"k": 6})
        docs = retriever.invoke(user_query)
        
        # 2. Context
        context_text = "\n".join([f"Name: {d.metadata['name']}\nURL: {d.metadata['url']}" for d in docs])

        # 3. Generate
        chain = self.prompt | self.llm | JsonOutputParser()
        try:
            return chain.invoke({"query": user_query, "context": context_text})
        except Exception as e:
            print(f"Error: {e}")
            return {"recommended_assessments": []}