# AI Engineer Assignment - RAG Pipeline with LangGraph

A complete AI pipeline demonstrating RAG (Retrieval-Augmented Generation) using LangChain, LangGraph, and LangSmith.

## Features

- **LangGraph Agentic Pipeline**: Intelligent routing between weather API and document retrieval
- **Weather Integration**: Real-time weather data from OpenWeatherMap API
- **RAG System**: PDF document processing with vector embeddings and semantic search
- **Vector Database**: Qdrant for efficient similarity search
- **LangSmith Integration**: Automatic tracing and evaluation
- **Streamlit UI**: Interactive chat interface
- **Comprehensive Tests**: Unit tests for all components

## Project Structure

```
ai_engineer_assignment/
├── config.py                 # Configuration management
├── weather_api.py           # OpenWeatherMap API integration
├── pdf_processor.py         # PDF text extraction and chunking
├── vector_store.py          # Qdrant vector database operations
├── graph_state.py           # LangGraph state definition
├── pipeline.py              # Main LangGraph pipeline
├── app.py                   # Streamlit UI
├── test_weather_api.py      # Weather API tests
├── test_pdf_processor.py    # PDF processor tests
├── test_vector_store.py     # Vector store tests
├── test_pipeline.py         # Pipeline tests
├── requirements.txt         # Python dependencies
├── .env.example            # Environment variables template
└── README.md               # This file
```

## Prerequisites

- Python 3.8 or higher
- Docker (for Qdrant)
- OpenAI API key
- OpenWeatherMap API key
- LangSmith API key (optional, for tracing)

## Setup Instructions

### 1. Clone or Download the Project

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Start Qdrant Vector Database

Using Docker:
```bash
docker run -p 6333:6333 qdrant/qdrant
```

### 4. Configure Environment Variables

Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```

Edit `.env` and add your API keys:
```
OPENAI_API_KEY=your_openai_api_key_here
OPENWEATHER_API_KEY=your_openweather_api_key_here
LANGCHAIN_API_KEY=your_langsmith_api_key_here
LANGCHAIN_TRACING_V2=true
LANGCHAIN_ENDPOINT=https://api.smith.langchain.com
LANGCHAIN_PROJECT=ai-engineer-assignment
```

**Get API Keys:**
- OpenAI: https://platform.openai.com/api-keys
- OpenWeatherMap: https://openweathermap.org/api
- LangSmith: https://smith.langchain.com/

## Running the Application

### Start the Streamlit UI

```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

### Using the Application

1. **Upload a PDF**: Use the sidebar to upload a PDF document
2. **Process the PDF**: Click "Process PDF" to extract and index the content
3. **Ask Questions**: 
   - Weather queries: "What's the weather in London?"
   - Document queries: "What does the document say about...?"

## Running Tests

Run all tests:
```bash
pytest
```

Run specific test file:
```bash
pytest test_weather_api.py
pytest test_pdf_processor.py
pytest test_vector_store.py
pytest test_pipeline.py
```

Run with coverage:
```bash
pytest --cov=. --cov-report=html
```

## How It Works

### 1. Query Routing (LangGraph)

The pipeline uses LangGraph to intelligently route queries:

```
User Query → Router Node → Decision
                          ├─→ Weather Node → Generate Response
                          └─→ Document Retrieval → Generate Response
```

### 2. Weather Queries

- Extracts city name from query
- Calls OpenWeatherMap API
- Formats weather data
- Generates natural language response using LLM

### 3. Document Queries

- Generates embedding for query
- Searches Qdrant vector database
- Retrieves top-k similar chunks
- Uses RAG to generate contextual response

### 4. LangSmith Tracing

All LLM calls are automatically traced in LangSmith for evaluation and monitoring.

## Example Queries

### Weather Queries
- "What's the weather in Paris?"
- "Tell me the temperature in New York"
- "Is it raining in London?"

### Document Queries
- "Summarize the main points of the document"
- "What does the document say about [topic]?"
- "Explain the concept of [term] from the document"

## Architecture Details

### LangGraph Workflow

1. **Router Node**: Classifies query as weather or document-based
2. **Weather Node**: Fetches data from OpenWeatherMap API
3. **Document Node**: Retrieves relevant chunks from vector store
4. **Generate Node**: Creates final response using LLM with context

### Vector Store

- **Embeddings**: OpenAI `text-embedding-ada-002`
- **Database**: Qdrant (local instance)
- **Distance Metric**: Cosine similarity
- **Chunk Size**: 1000 characters with 200 character overlap

### LLM Configuration

- **Model**: GPT-3.5-turbo
- **Temperature**: 0.7
- **Tracing**: Enabled via LangSmith

## Troubleshooting

### Qdrant Connection Error
Ensure Qdrant is running:
```bash
docker ps | grep qdrant
```

### API Key Issues
Verify your `.env` file contains valid API keys and is in the project root.

### Import Errors
Reinstall dependencies:
```bash
pip install -r requirements.txt --force-reinstall
```

### PDF Processing Issues
Ensure the PDF is text-based (not scanned images).

## Code Quality

- **Modular Design**: Each component is self-contained
- **Type Hints**: All functions use type annotations
- **Docstrings**: Comprehensive documentation
- **Error Handling**: Robust error management
- **Test Coverage**: Unit tests for all major components

## License

This project is for assignment purposes.

## Contact

For questions or issues, please refer to the assignment guidelines.
