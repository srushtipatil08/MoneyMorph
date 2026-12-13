# MoneyMorph AI Chatbot Setup Guide

## Overview
The MoneyMorph AI Chatbot is a RAG-powered (Retrieval-Augmented Generation) assistant that helps users understand investments, asset allocation, and financial concepts.

## Features
✅ Answers questions about FDs, Mutual Funds, Stocks, Gold, and Inflation  
✅ Explains MoneyMorph's allocation logic  
✅ Rejects non-finance questions politely  
✅ Context-aware conversations (remembers last 3 exchanges)  
✅ Adjustable response length (short/detailed/normal)  
✅ Vector database (FAISS) for efficient retrieval  
✅ Beautiful floating chat widget on dashboard  

## Prerequisites
1. **Python 3.8+** installed
2. **OpenAI API Key** from [OpenAI Platform](https://platform.openai.com/api-keys)
3. All Python packages installed (see Installation)

## Installation

### 1. Install Required Packages
All packages are already installed if you followed the main setup. If not:

```bash
pip install openai faiss-cpu sentence-transformers djangorestframework langchain langchain-community langchain-openai tiktoken
```

### 2. Set Up OpenAI API Key

#### Option A: Environment Variable (Recommended)
Add to your `.env` file:
```
OPENAI_API_KEY=your-actual-api-key-here
```

#### Option B: System Environment Variable
**Windows:**
```powershell
setx OPENAI_API_KEY "your-actual-api-key-here"
```

**Linux/Mac:**
```bash
export OPENAI_API_KEY="your-actual-api-key-here"
```

### 3. Run Migrations
```bash
python manage.py makemigrations chatbot
python manage.py migrate chatbot
```

### 4. Initialize Vector Store
The vector store will be automatically created on first use. To pre-build it:

```bash
python manage.py shell
```

Then run:
```python
from chatbot.utils.embeddings import create_vector_store
from pathlib import Path

knowledge_dir = Path('chatbot/knowledge_base')
cache_dir = Path('chatbot/vector_store')
create_vector_store(knowledge_dir, cache_dir)
```

## Usage

### Starting the Server
```bash
python manage.py runserver
```

### Accessing the Chatbot
1. Login to your account
2. Go to Dashboard
3. Look for the floating chat button (bottom-right corner)
4. Click to open chat window
5. Start asking questions!

### Example Queries

**Finance Questions (Will Answer):**
- "What is inflation and how does it affect my investments?"
- "Why should I invest in mutual funds?"
- "Explain FD vs Mutual Funds in short"
- "What is MoneyMorph's allocation logic?"
- "How do I beat inflation?"
- "What are blue-chip stocks?"

**Non-Finance Questions (Will Reject):**
- "What's the weather today?"
- "Tell me a joke"
- "How to cook pasta?"

## API Endpoints

### 1. Ask Chatbot
**POST** `/api/chat/ask/`

Request:
```json
{
    "query": "What is inflation?",
    "session_id": "optional-session-id"
}
```

Response:
```json
{
    "response": "Inflation is the rate at which...",
    "is_relevant": true,
    "sources": ["inflation", "allocation_logic"],
    "timestamp": "2025-10-28T12:00:00Z",
    "response_time_ms": 1234
}
```

### 2. Get Chat History
**GET** `/api/chat/logs/`

Query Params:
- `limit`: Number of logs (default: 20)
- `session_id`: Filter by session

### 3. Health Check
**GET** `/api/chat/health/`

### 4. Rebuild Knowledge Base (Admin Only)
**POST** `/api/chat/rebuild/`

## Knowledge Base

### Location
All knowledge base files are in:
```
chatbot/knowledge_base/
├── allocation_logic.txt
├── fixed_deposits.txt
├── mutual_funds.txt
├── stocks.txt
└── inflation.txt
```

### Adding New Content
1. Create or edit `.txt` files in `knowledge_base/` directory
2. Use Markdown format with `##` headers for better chunking
3. Rebuild vector store:
```bash
python manage.py shell
```
```python
from chatbot.utils.rag_pipeline import RAGPipeline
pipeline = RAGPipeline()
pipeline.rebuild_knowledge_base()
```

## Configuration

### Response Length
The chatbot automatically detects:
- **Short**: If query contains "in short", "briefly", "quick"
- **Detailed**: If query contains "in detail", "explain", "elaborate"
- **Normal**: Default mode

### Model Settings
Edit `chatbot/utils/rag_pipeline.py`:
```python
def __init__(self, api_key: str = None, model: str = 'gpt-3.5-turbo'):
    # Change model to 'gpt-4' for better responses (costs more)
```

### Embedding Model
Edit `chatbot/utils/embeddings.py`:
```python
def __init__(self, model_name='all-MiniLM-L6-v2'):
    # Options: 'all-MiniLM-L6-v2' (fast), 'all-mpnet-base-v2' (accurate)
```

## Troubleshooting

### Error: "OpenAI API key not found"
**Solution**: Set the `OPENAI_API_KEY` environment variable (see step 2)

### Error: "RAG pipeline not initialized"
**Solution**: 
1. Check if OpenAI API key is valid
2. Check if knowledge base files exist
3. Restart Django server

### Error: "No module named 'faiss'"
**Solution**:
```bash
pip install faiss-cpu
```

### Slow First Response
**Solution**: First query initializes the vector store (10-15 seconds). Subsequent queries are fast (<2 seconds).

### Chat Button Not Appearing
**Solution**:
1. Clear browser cache (Ctrl+Shift+R)
2. Check if `chatbot_widget.html` is included in dashboard
3. Check browser console for JavaScript errors

## Cost Estimation

### OpenAI API Costs (GPT-3.5-Turbo)
- Average query: $0.002-$0.005
- 1000 queries: ~$3-$5
- Monthly (100 users, 50 queries each): ~$15-$25

### Reducing Costs
1. Use `gpt-3.5-turbo` instead of `gpt-4` (10x cheaper)
2. Set lower `max_tokens` limit
3. Cache common responses
4. Implement rate limiting

## Performance

### Response Times
- First query: 10-15 seconds (loads vector store)
- Subsequent queries: 1-3 seconds
- Retrieval: <100ms (FAISS is very fast)
- LLM API: 1-2 seconds

### Optimization Tips
1. Pre-build vector store on deployment
2. Use smaller embedding models for faster encoding
3. Reduce `top_k` in retrieval (currently 3)
4. Implement caching for common queries

## Security

### API Key Protection
- Never commit `.env` file to Git
- Use environment variables in production
- Rotate API keys regularly

### Rate Limiting
Add to `settings.py`:
```python
REST_FRAMEWORK = {
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle'
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '20/hour',
        'user': '100/hour'
    }
}
```

## Monitoring

### View Chat Logs (Admin)
1. Login to `/admin/`
2. Go to "Chat Logs"
3. View all user queries and responses
4. Filter by relevance, user, date

### Analytics
Query the database:
```python
from chatbot.models import ChatLog

# Total queries
ChatLog.objects.count()

# Relevant vs irrelevant
ChatLog.objects.filter(is_relevant=True).count()

# Average response time
from django.db.models import Avg
ChatLog.objects.aggregate(Avg('response_time_ms'))
```

## Maintenance

### Regular Tasks
1. **Weekly**: Review chat logs for missed questions
2. **Monthly**: Update knowledge base with new content
3. **Quarterly**: Rebuild vector store after major updates
4. **Yearly**: Review OpenAI costs and optimize

### Backup
Backup the following:
- `db.sqlite3` (contains chat logs)
- `chatbot/knowledge_base/` (source content)
- `chatbot/vector_store/` (cached embeddings)

## Support

For issues or questions:
1. Check console logs: `python manage.py runserver`
2. Check browser console (F12)
3. Review Django logs
4. Check OpenAI API dashboard for usage/errors

## Future Enhancements
- [ ] Voice input/output
- [ ] Multi-language support
- [ ] Image-based explanations (charts)
- [ ] Personalized recommendations
- [ ] Integration with user's actual portfolio
- [ ] Email/SMS alerts for financial news

---

**Built with ❤️ for MoneyMorph**
