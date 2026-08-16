from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, StorageContext
from llama_index.core import Settings
from llama_index.embeddings.openai import OpenAIEmbedding
from llama_index.llms.openai import OpenAI
import os

class UKRegulationsRAG:
    """RAG system for UK procurement regulations and corruption cases"""
    
    def __init__(self, data_dir: str = "rag/documents/uk_regulations"):
        self.data_dir = data_dir
        self.index = None
        self.query_engine = None
        self._initialize_rag()
    
    def _initialize_rag(self):
        """Initialize the RAG system with UK regulations"""
        # Load documents
        documents = SimpleDirectoryReader(self.data_dir).load_data()
        
        # Configure settings
        Settings.embed_model = OpenAIEmbedding()
        Settings.llm = OpenAI(model="gpt-4", temperature=0)
        
        # Create index
        self.index = VectorStoreIndex.from_documents(documents)
        self.query_engine = self.index.as_query_engine()
    
    def query_regulations(self, question: str, context: str = "") -> str:
        """Query UK procurement regulations"""
        full_question = f"""
        Context about a public spending case: {context}
        
        Question: {question}
        
        Please reference specific UK procurement regulations and provide guidance on compliance issues.
        """
        
        return self.query_engine.query(full_question)
    
    def check_compliance(self, contract_data: dict) -> str:
        """Check contract compliance with UK regulations"""
        context = f"""
        Contract details:
        - Value: {contract_data.get('amount', 'N/A')}
        - Procurement method: {contract_data.get('procurement_method', 'N/A')}
        - Supplier: {contract_data.get('supplier', 'N/A')}
        """
        
        question = "Does this contract comply with UK Public Contracts Regulations 2015? What specific risks should be investigated?"
        
        return self.query_regulations(question, context)