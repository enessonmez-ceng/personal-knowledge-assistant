# 🧠 Personal Knowledge Assistant

A RAG (Retrieval-Augmented Generation) powered personal assistant that lets you upload documents and ask questions about their content. Built with LangChain, OpenAI, ChromaDB, and Streamlit.

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![LangChain](https://img.shields.io/badge/LangChain-0.3+-green.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.40+-red.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## ✨ Features

- 📄 **Multi-format Support** - Upload PDF, TXT, and DOCX files
- 🔍 **Semantic Search** - Find relevant information using vector embeddings
- 💬 **Chat Interface** - Conversational UI with chat history
- 📚 **Source Citations** - See exactly where answers come from
- 🎨 **Modern UI** - Beautiful gradient design with Streamlit

## 🏗️ Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Streamlit UI  │────▶│   RAG Agent     │────▶│    ChromaDB     │
│   (frontend/)   │     │   (backend/)    │     │  Vector Store   │
└─────────────────┘     └─────────────────┘     └─────────────────┘
                               │
                               ▼
                        ┌─────────────────┐
                        │  OpenAI GPT-4o  │
                        │     mini        │
                        └─────────────────┘
```

## 📁 Project Structure

```
personal-knowledge-assistant/
├── backend/
│   ├── agent.py       # RAG agent with LCEL chains
│   ├── chunking.py    # Document processing & vector storage
│   └── logger.py      # Colored logging utilities
├── frontend/
│   └── app.py         # Streamlit web application
├── chroma_db/         # Persistent vector database (auto-created)
├── .env               # Environment variables (API keys)
├── requirements.txt   # Python dependencies
├── LICENSE            # MIT License
└── README.md
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- OpenAI API key

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/personal-knowledge-assistant.git
   cd personal-knowledge-assistant
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv
   
   # Windows
   .venv\Scripts\activate
   
   # macOS/Linux
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   # Create .env file
   echo "OPENAI_API_KEY=your-api-key-here" > .env
   ```

5. **Run the application**
   ```bash
   cd frontend
   streamlit run app.py
   ```

6. **Open in browser**
   - Local: http://localhost:8501

## 💡 Usage

1. **Upload Documents** - Use the sidebar to upload PDF, TXT, or DOCX files
2. **Process Files** - Click "Process Documents" to chunk and index your files
3. **Ask Questions** - Type your questions in the chat input
4. **View Sources** - Expand the "Sources" section to see where answers came from

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| LLM | OpenAI GPT-4o-mini |
| Embeddings | OpenAI text-embedding-3-small |
| Vector Store | ChromaDB |
| Framework | LangChain (LCEL) |
| Frontend | Streamlit |
| Document Loaders | PyPDF, docx2txt |

## 📦 Dependencies

```
langchain>=0.3.0
langchain-openai>=0.2.0
langchain-chroma>=0.1.0
langchain-community>=0.3.0
langchain-text-splitters>=0.3.0
streamlit>=1.40.0
chromadb>=0.5.0
python-dotenv>=1.0.0
pypdf>=4.0.0
docx2txt>=0.8
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `OPENAI_API_KEY` | Your OpenAI API key | Yes |

### Customization

You can modify the following in `backend/agent.py`:

- **LLM Model**: Change `gpt-4o-mini` to other OpenAI models
- **Temperature**: Adjust creativity (0.0 - 1.0)
- **Chunk Size**: Modify in `backend/chunking.py` (default: 1000)
- **Retrieval K**: Number of documents to retrieve (default: 4)

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [LangChain](https://langchain.com/) for the amazing RAG framework
- [OpenAI](https://openai.com/) for GPT models and embeddings
- [Streamlit](https://streamlit.io/) for the easy-to-use web framework
- [ChromaDB](https://www.trychroma.com/) for the vector database

---

<p align="center">
  Made with ❤️ using LangChain & OpenAI
</p>
