# RAG Agent - Handles document queries and response generation

# === IMPORTS ===
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableParallel
from langchain_core.messages import HumanMessage, AIMessage

from logger import log_error, log_info, log_success
from chunking import chroma

# === CONFIGURATION ===
load_dotenv()

llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.3,
    max_tokens=1000
)

# === PROMPTS ===
RAG_SYSTEM_PROMPT = """You are a helpful assistant. Answer the user's questions using the provided context.

Rules:
1. Only use information from the provided context
2. If the context doesn't contain relevant information, say "I don't have information about this topic"
3. When citing sources, mention the file name
4. Be concise and accurate

Context:
{context}
"""

rag_prompt = ChatPromptTemplate.from_messages([
    ("system", RAG_SYSTEM_PROMPT),
    MessagesPlaceholder(variable_name="chat_history"),
    ("human", "{input}")
])


# === HELPER FUNCTIONS ===
def format_docs(docs: list) -> str:
    """Format documents into a single string with source information."""
    formatted = []
    for doc in docs:
        source = doc.metadata.get("source", "Unknown Source")
        content = doc.page_content
        formatted.append(f"[Source: {source}]\n{content}")
    return "\n\n---\n\n".join(formatted)


def get_retriever(k: int = 4):
    """Get a retriever from the Chroma vector store."""
    return chroma.as_retriever(
        search_type="similarity",
        search_kwargs={"k": k}
    )


# === MAIN FUNCTIONS ===
def create_rag_chain():
    """Create a RAG chain using LCEL."""
    retriever = get_retriever()
    
    # LCEL chain - retrieval + formatting + LLM
    rag_chain = (
        RunnableParallel(
            context=retriever | format_docs,
            input=RunnablePassthrough(),
            chat_history=RunnablePassthrough()
        )
        | rag_prompt
        | llm
        | StrOutputParser()
    )
    
    log_success("RAG chain created")
    return rag_chain, retriever


def query_with_history(
    question: str,
    chat_history: list = None
) -> dict:
    """
    Query the RAG system with chat history support.
    
    Args:
        question: User's question
        chat_history: List of previous messages
    
    Returns:
        dict: {"answer": str, "sources": list}
    """
    if chat_history is None:
        chat_history = []
    
    try:
        retriever = get_retriever()
        
        # Retrieve relevant documents
        docs = retriever.invoke(question)
        context = format_docs(docs)
        
        # Build prompt and invoke LLM
        messages = rag_prompt.invoke({
            "context": context,
            "input": question,
            "chat_history": chat_history
        })
        
        response = llm.invoke(messages)
        answer = response.content
        
        # Extract sources
        sources = get_sources_from_docs(docs)
        
        log_success(f"Question answered: {question[:50]}...")
        
        return {
            "answer": answer,
            "sources": sources
        }
    
    except Exception as e:
        log_error(f"Query error: {e}")
        return {
            "answer": f"Error occurred: {str(e)}",
            "sources": []
        }


def get_sources_from_docs(docs: list) -> list:
    """Extract source information from documents."""
    sources = []
    
    for doc in docs:
        source_info = {
            "source": doc.metadata.get("source", "Unknown"),
            "page": doc.metadata.get("page", None),
            "content_preview": doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content
        }
        # Avoid duplicate sources
        if source_info["source"] not in [s["source"] for s in sources]:
            sources.append(source_info)
    
    return sources


# === CHAT MEMORY ===
class ChatMemory:
    """Manages conversation history."""
    
    def __init__(self, max_messages: int = 10):
        """
        Args:
            max_messages: Maximum number of message pairs to store
        """
        self.max_messages = max_messages
        self.messages = []
    
    def add_message(self, role: str, content: str) -> None:
        """Add a new message to history."""
        if role == "human":
            self.messages.append(HumanMessage(content=content))
        elif role == "ai":
            self.messages.append(AIMessage(content=content))
        
        # Trim old messages if exceeding limit
        if len(self.messages) > self.max_messages * 2:
            self.messages = self.messages[-self.max_messages * 2:]
        
        log_info(f"Message added: {role} - {len(self.messages)} total messages")
    
    def get_history(self) -> list:
        """Return a copy of the message history."""
        return self.messages.copy()
    
    def clear(self) -> None:
        """Clear all message history."""
        self.messages = []
        log_info("Chat history cleared")


# === ENTRY POINT (for testing) ===
if __name__ == "__main__":
    print("Testing agent module...")
    
    # Memory test
    memory = ChatMemory(max_messages=5)
    memory.add_message("human", "Hello")
    memory.add_message("ai", "Hello! How can I help you?")
    
    print(f"Chat history: {len(memory.get_history())} messages")