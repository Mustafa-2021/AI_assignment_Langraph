# Quick Start Guide

Get the application running in 5 minutes!

## 1. Install Dependencies

```bash
pip install -r requirements.txt
```

## 2. Start Qdrant (Vector Database)

```bash
docker run -p 6333:6333 qdrant/qdrant
```

## 3. Configure API Keys

Create a `.env` file in the project root:

```bash
OPENAI_API_KEY=sk-your-key-here
OPENWEATHER_API_KEY=your-key-here
LANGCHAIN_API_KEY=your-key-here
LANGCHAIN_TRACING_V2=true
```

**Get your API keys:**
- OpenAI: https://platform.openai.com/api-keys
- OpenWeather: https://openweathermap.org/api
- LangSmith: https://smith.langchain.com/

## 4. Run the Application

```bash
streamlit run app.py
```

## 5. Test It!

### Upload a PDF
1. Click "Browse files" in the sidebar
2. Select a PDF document
3. Click "Process PDF"

### Try Example Queries

**Weather:**
```
What's the weather in London?
```

**Document (after uploading PDF):**
```
Summarize the main points
```

## Run Tests

```bash
pytest
```

## Troubleshooting

**Qdrant not running?**
```bash
docker run -p 6333:6333 qdrant/qdrant
```

**Missing API keys?**
Check your `.env` file is in the project root with valid keys.

**Import errors?**
```bash
pip install -r requirements.txt --force-reinstall
```

## Project Structure

```
├── app.py              # Streamlit UI (START HERE)
├── pipeline.py         # LangGraph pipeline
├── weather_api.py      # Weather API integration
├── pdf_processor.py    # PDF processing
├── vector_store.py     # Vector database
└── test_*.py          # Test files
```

That's it! You're ready to go! 🚀
