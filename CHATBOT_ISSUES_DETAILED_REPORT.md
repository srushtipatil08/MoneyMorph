# MoneyMorph Chatbot - Complete Issues & Technical Details Report
**Date:** October 28, 2025  
**Project:** MoneyMorph Lump-Sum Allocation Simulator  
**Component:** AI Chatbot with RAG Pipeline

---

## 🚨 **CRITICAL ISSUE: OpenAI API Quota Exceeded**

### **Primary Problem:**
The chatbot is returning error messages instead of actual responses because the OpenAI API account has insufficient quota/credits.

### **Error Details:**
```
Error code: 429 - {'error': {'message': 'You exceeded your current quota, please check your plan and billing details.', 'type': 'insufficient_quota', 'param': None, 'code': 'insufficient_quota'}}
```

### **Root Cause:**
- **OpenAI Account Status:** Free tier (deprecated)
- **Current Balance:** $0.00
- **API Key:** Valid but has no credits/quota
- **Free Tier Limitation:** OpenAI no longer provides free API credits for new accounts
- **Tier Requirement:** Must upgrade to paid plan to use API

### **Location in Code:**
- File: `c:\Code\project\MoneyMorph\project\chatbot\utils\rag_pipeline.py`
- Line ~115-125: OpenAI client initialization
- File: `c:\Code\project\MoneyMorph\project\chatbot\views.py`
- Line ~180-230: Where API calls are made via `pipeline.generate_response()`

### **API Key Location:**
```
File: c:\Code\project\MoneyMorph\project\.env
OPENAI_API_KEY=<removed-for-security>
```

---

## 📋 **CURRENT ARCHITECTURE OVERVIEW**

### **Technology Stack:**
1. **Backend Framework:** Django 4.2.16
2. **AI Model:** OpenAI GPT-3.5-Turbo (requires paid subscription)
3. **Vector Database:** FAISS (Facebook AI Similarity Search)
4. **Embedding Model:** sentence-transformers/all-MiniLM-L6-v2 (90.9MB, already downloaded)
5. **API Framework:** Django REST Framework
6. **Database:** SQLite (db.sqlite3)
7. **Python Version:** 3.13

### **Chatbot Components:**

#### **1. RAG Pipeline** (`chatbot/utils/rag_pipeline.py`)
- **Purpose:** Retrieval-Augmented Generation for context-aware responses
- **Process Flow:**
  1. Check if query is finance-related
  2. Retrieve relevant context from vector database (FAISS)
  3. Build prompt with context + query
  4. Send to OpenAI GPT-3.5-Turbo
  5. Return AI-generated response
- **Current Status:** ✅ Fully implemented, ❌ Cannot execute due to OpenAI quota

#### **2. Vector Store** (`chatbot/vector_store/`)
- **Status:** ✅ Successfully initialized
- **Documents Loaded:** 16 chunks from 5 knowledge base files
- **Embeddings:** ✅ Created and cached (embeddings_cache.pkl)
- **FAISS Index:** ✅ Built with 16 documents
- **Knowledge Base Files:**
  - `allocation_logic.txt` - MoneyMorph allocation strategies
  - `fixed_deposits.txt` - FD rates, types, taxation
  - `mutual_funds.txt` - MF categories, SIP, risks
  - `stocks.txt` - Stock types, blue-chip vs penny stocks
  - `inflation.txt` - Inflation impact on investments

#### **3. Chat API Endpoints** (`chatbot/views.py`)
- **POST /api/chat/ask/** - Main chat endpoint
  - Status: ✅ Functional but returns errors due to OpenAI quota
  - Accepts: `{"query": "string", "session_id": "string"}`
  - Returns: `{"response": "string", "is_relevant": bool, "sources": [], "timestamp": "datetime", "response_time_ms": int}`
  
- **GET /api/chat/logs/** - Chat history (requires auth)
- **POST /api/chat/rebuild/** - Rebuild vector store (admin only)
- **GET /api/chat/health/** - Health check endpoint

#### **4. Frontend Widget** (`core/templates/chatbot_widget.html`)
- **Status:** ✅ Working perfectly
- **Location:** Fixed at bottom-right of dashboard
- **Features:**
  - Purple floating button with chat icon
  - Animated chat window with typing indicator
  - Session management
  - CSRF token handling
  - Message history display
- **Current Behavior:** Opens successfully, sends requests, but receives error responses

#### **5. Database Model** (`chatbot/models.py`)
- **ChatLog Model:** ✅ Migrated and functional
  - Fields: user, user_query, bot_response, is_relevant, response_time_ms, session_id, timestamp
  - Purpose: Store all conversations for analytics

---

## 🔧 **ATTEMPTED FIXES & CURRENT STATE**

### **Fix Attempt #1: Added Mock Responses**
- **File Modified:** `chatbot/views.py`
- **Lines Added:** ~45-120 (get_mock_response function)
- **Purpose:** Provide intelligent fallback responses when OpenAI fails
- **Implementation:**
  - Keyword-based response matching
  - Covers: inflation, mutual funds, stocks, FDs, allocation logic, market predictions
  - Includes disclaimers for market prediction queries
  - Handles global market questions
- **Current Status:** ❌ NOT WORKING - Exception not being caught properly

### **Fix Attempt #2: Enhanced Exception Handling**
- **File Modified:** `chatbot/views.py`
- **Lines Modified:** ~200-270
- **Changes:**
  - Wrapped OpenAI calls in try-except blocks
  - Check for 'insufficient_quota', '429', 'quota', 'billing' in error strings
  - Fall back to mock responses on OpenAI errors
- **Current Status:** ⚠️ PARTIALLY WORKING - Still shows error to users

### **Why Mock Responses Aren't Showing:**
The exception is being raised at the RAG pipeline level (`rag_pipeline.py` line ~115-180) before it reaches the view's exception handler. The error propagates as:
```
RAGPipeline.generate_response() 
  → OpenAI client API call 
    → HTTPException(429, "insufficient_quota") 
      → Reaches views.py but error message is still sent to frontend
```

---

## 📊 **SYSTEM PERFORMANCE DETAILS**

### **First Query Initialization Time:**
- **Model Download:** ~8-10 minutes (90.9MB at 100-250 KB/s)
- **Embedding Creation:** ~2 seconds (16 documents, all-MiniLM-L6-v2)
- **FAISS Index Build:** <1 second
- **Total First-Time Setup:** ~10 minutes (ONE-TIME ONLY)

### **Subsequent Queries (if OpenAI worked):**
- **Vector Retrieval:** ~50-100ms
- **OpenAI API Call:** ~1-3 seconds
- **Total Response Time:** ~2-4 seconds

### **Storage Used:**
- Sentence-transformers model: 90.9MB (`C:\Users\Bhavesh\.cache\huggingface\hub\`)
- Embeddings cache: ~50KB (`chatbot/vector_store/embeddings_cache.pkl`)
- FAISS index: In-memory, ~100KB
- Knowledge base: ~30KB (5 text files)

---

## 🎯 **COMPREHENSIVE SOLUTIONS**

### **SOLUTION 1: Add OpenAI Credits (Quickest Fix)**
**Time:** 5 minutes  
**Cost:** Minimum $5 (covers ~50,000-100,000 tokens)

**Steps:**
1. Go to https://platform.openai.com/account/billing
2. Click "Add payment method"
3. Add credit card and purchase at least $5 in credits
4. Current API key will automatically work
5. Restart Django server: `python manage.py runserver`
6. Test chatbot - should work immediately

**Pros:**
- Fastest solution
- Best quality responses (GPT-3.5-Turbo)
- Full RAG pipeline with vector search
- Production-ready

**Cons:**
- Requires payment ($5 minimum)
- Ongoing costs (~$0.002 per request)

---

### **SOLUTION 2: Switch to Google Gemini API (FREE!)**
**Time:** 20-30 minutes  
**Cost:** $0 (15 requests/minute free forever)

**Implementation:**
1. Get Gemini API key: https://makersuite.google.com/app/apikey
2. Install package: `pip install google-generativeai`
3. Modify `chatbot/utils/rag_pipeline.py`:

```python
import google.generativeai as genai

class RAGPipeline:
    def __init__(self, api_key: str = None, model: str = 'gemini-pro'):
        self.api_key = api_key or os.getenv('GEMINI_API_KEY')
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel(model)
        
    def generate_response(self, query, conversation_history=None):
        # Build prompt with context (same as before)
        prompt = self.build_context_prompt(query, contexts)
        
        # Call Gemini instead of OpenAI
        response = self.model.generate_content(prompt)
        return response.text, is_relevant, sources
```

4. Update `.env`:
```
GEMINI_API_KEY=your_gemini_key_here
```

**Pros:**
- ✅ Completely FREE
- ✅ Generous rate limits (15 req/min)
- ✅ Good quality (comparable to GPT-3.5)
- ✅ No billing required

**Cons:**
- Requires code modification
- Different API syntax

---

### **SOLUTION 3: Use Hugging Face Inference API (FREE Tier)**
**Time:** 30 minutes  
**Cost:** $0 (limited free tier, then $0.0001-0.001 per request)

**Models Available:**
- `mistralai/Mistral-7B-Instruct-v0.2` (FREE)
- `meta-llama/Llama-2-7b-chat-hf` (FREE)
- `google/flan-t5-xxl` (FREE)

**Implementation:**
1. Get HF token: https://huggingface.co/settings/tokens
2. Install: `pip install huggingface_hub`
3. Modify `rag_pipeline.py`:

```python
from huggingface_hub import InferenceClient

class RAGPipeline:
    def __init__(self):
        self.client = InferenceClient(token=os.getenv('HF_TOKEN'))
        self.model = "mistralai/Mistral-7B-Instruct-v0.2"
        
    def generate_response(self, query, conversation_history=None):
        prompt = self.build_context_prompt(query, contexts)
        response = self.client.text_generation(
            prompt,
            model=self.model,
            max_new_tokens=500
        )
        return response, is_relevant, sources
```

**Pros:**
- ✅ FREE tier available
- ✅ Open-source models
- ✅ Multiple model choices
- ✅ No credit card required for free tier

**Cons:**
- Rate limits on free tier
- Slightly lower quality than GPT/Gemini
- May have slow response times

---

### **SOLUTION 4: Run LLM Locally with Ollama (100% FREE, OFFLINE)**
**Time:** 1-2 hours  
**Cost:** $0 (requires disk space: 4-8GB per model)

**Setup:**
1. Download Ollama: https://ollama.ai/download
2. Install models:
```bash
ollama pull llama2:7b
ollama pull mistral
```
3. Modify `rag_pipeline.py`:

```python
import requests

class RAGPipeline:
    def __init__(self):
        self.api_url = "http://localhost:11434/api/generate"
        self.model = "llama2:7b"
        
    def generate_response(self, query, conversation_history=None):
        prompt = self.build_context_prompt(query, contexts)
        
        response = requests.post(self.api_url, json={
            "model": self.model,
            "prompt": prompt,
            "stream": False
        })
        
        return response.json()['response'], is_relevant, sources
```

**Pros:**
- ✅ Completely FREE forever
- ✅ No internet required after download
- ✅ Full privacy (data never leaves computer)
- ✅ No rate limits
- ✅ Multiple models available

**Cons:**
- Large downloads (4-8GB per model)
- Requires good CPU/RAM (8GB+ recommended)
- Slower than cloud APIs (10-30 seconds per response)
- Installation complexity

---

### **SOLUTION 5: Fix Mock Response System (TEMPORARY)**
**Time:** 15 minutes  
**Cost:** $0

**Current Issue:** Exception not being caught at view level

**Fix Required in `chatbot/views.py`:**

```python
@api_view(['POST'])
@permission_classes([AllowAny])
def chat_ask(request):
    query = request.data.get('query')
    session_id = request.data.get('session_id', '')
    
    # ALWAYS try mock response first if OpenAI unavailable
    try:
        pipeline = get_rag_pipeline()
        if pipeline is None:
            raise Exception("Pipeline not initialized")
            
        # Try OpenAI
        ai_response, is_relevant, sources = pipeline.generate_response(query)
        
    except Exception as e:
        # ANY error: use mock response
        print(f"Using mock response due to: {str(e)}")
        ai_response, is_relevant, sources = get_mock_response(query)
    
    # Log and return
    ChatLog.objects.create(
        user=request.user if request.user.is_authenticated else None,
        user_query=query,
        bot_response=ai_response,
        is_relevant=is_relevant,
        session_id=session_id
    )
    
    return Response({
        'response': ai_response,
        'is_relevant': is_relevant,
        'sources': sources
    })
```

**Pros:**
- Quick fix
- No external dependencies
- Works immediately

**Cons:**
- Limited responses (only predefined answers)
- Not real AI (keyword matching)
- Can't handle complex/nuanced questions
- Not production-ready

---

## 🔍 **MOCK RESPONSE CAPABILITIES & LIMITATIONS**

### **What Mock Responses Can Handle:**
✅ "What is inflation?"  
✅ "Explain mutual funds"  
✅ "Tell me about fixed deposits"  
✅ "What are stocks?"  
✅ "What is MoneyMorph allocation logic?"  
✅ "What will happen to Indian stock market tomorrow?" (with disclaimer)  
✅ "Tell me about global financial markets"  

### **What Mock Responses CANNOT Handle:**
❌ "Compare SBI FD rates vs HDFC FD rates for 5 years"  
❌ "Should I invest ₹5 lakhs in aggressive or moderate portfolio?"  
❌ "Calculate returns if I invest ₹50000 at 6% inflation for 10 years"  
❌ "What's the difference between large-cap and small-cap mutual funds in detail?"  
❌ "Explain tax implications of selling stocks after 1 year vs 3 years"  
❌ Any query requiring calculation, comparison, or personalized advice  

### **Mock Response Logic:**
- **Method:** Keyword-based pattern matching
- **Coverage:** ~8-10 predefined topics
- **Flexibility:** Low (cannot understand context or nuance)
- **Quality:** Educational but generic

---

## 💡 **RECOMMENDED SOLUTION**

### **BEST OPTION: Google Gemini API**

**Why Gemini is Ideal:**
1. **FREE Forever** - No billing required
2. **15 requests/minute** - Sufficient for development + small user base
3. **Good Quality** - Comparable to GPT-3.5-Turbo
4. **Easy Integration** - Similar API structure to OpenAI
5. **Production-Ready** - Used by millions globally
6. **Rate Limit Upgrade** - Can increase if needed later

**Implementation Time:** 20-30 minutes

### **Step-by-Step Gemini Integration:**

**Step 1:** Get API key (2 minutes)
- Go to https://makersuite.google.com/app/apikey
- Click "Create API Key"
- Copy key

**Step 2:** Install package (1 minute)
```bash
pip install google-generativeai
```

**Step 3:** Update `.env` file (1 minute)
```
GEMINI_API_KEY=your_gemini_key_here
```

**Step 4:** Modify `chatbot/utils/rag_pipeline.py` (15 minutes)
- Replace OpenAI import with Gemini
- Update __init__ method
- Modify generate_response method to use Gemini API

**Step 5:** Test (5 minutes)
```bash
python manage.py runserver
# Test chatbot in browser
```

**Expected Result:** Chatbot works perfectly with real AI responses, completely free!

---

## 📈 **COST COMPARISON**

| Solution | Setup Cost | Monthly Cost (1000 queries) | Response Quality | Rate Limits |
|----------|-----------|----------------------------|------------------|-------------|
| OpenAI GPT-3.5 | $5 min | ~$2-5 | ⭐⭐⭐⭐⭐ | 60 req/min |
| **Google Gemini** | **$0** | **$0** | **⭐⭐⭐⭐** | **15 req/min** |
| HuggingFace API | $0 | $0-1 | ⭐⭐⭐ | 10 req/min (free) |
| Ollama Local | $0 | $0 | ⭐⭐⭐ | Unlimited |
| Mock Responses | $0 | $0 | ⭐⭐ | Unlimited |

---

## 🚦 **FINAL RECOMMENDATIONS**

### **For Immediate Development:**
→ **Use Google Gemini API** (20-30 min setup, FREE forever)

### **For Production with Budget:**
→ **Use OpenAI GPT-4** (best quality, $5-20/month)

### **For Zero-Cost Forever:**
→ **Use Ollama locally** (2-hour setup, free forever, slower)

### **For Demo/Testing Only:**
→ **Fix mock responses** (15 min, limited capability)

---

## 📁 **KEY FILES TO MODIFY**

### **For Gemini Integration:**
1. `c:\Code\project\MoneyMorph\project\chatbot\utils\rag_pipeline.py` (main changes)
2. `c:\Code\project\MoneyMorph\project\.env` (add GEMINI_API_KEY)
3. `c:\Code\project\MoneyMorph\project\requirements.txt` (add google-generativeai)

### **For Mock Response Fix:**
1. `c:\Code\project\MoneyMorph\project\chatbot\views.py` (simplified exception handling)

---

## 🔗 **USEFUL LINKS**

- **OpenAI Billing:** https://platform.openai.com/account/billing
- **Google Gemini API:** https://makersuite.google.com/app/apikey
- **Gemini Documentation:** https://ai.google.dev/docs
- **Hugging Face Inference:** https://huggingface.co/inference-api
- **Ollama Download:** https://ollama.ai/download
- **OpenAI Pricing:** https://openai.com/pricing

---

## 📞 **NEXT STEPS TO PROVIDE TO CHATGPT**

**Copy this entire report to ChatGPT and ask:**

*"I have a Django chatbot using OpenAI that's failing with error 429 (insufficient quota). I've documented all the issues in detail above. I want to switch to Google Gemini API (free) instead. Can you provide the exact code changes I need to make to `rag_pipeline.py` to replace OpenAI with Gemini while keeping the same RAG architecture with FAISS vector search?"*

**Include this context:**
- Current model: OpenAI GPT-3.5-Turbo
- RAG pipeline with FAISS vector store (working)
- 16 document chunks already embedded and cached
- Need to maintain same query flow: relevance check → vector retrieval → context building → LLM call → response
- Django REST Framework API endpoints already set up
- Python 3.13, Django 4.2.16

---

## ✅ **VERIFICATION CHECKLIST**

After implementing any solution, verify:

- [ ] Server starts without errors
- [ ] Chatbot widget appears on dashboard
- [ ] Chat button opens the window
- [ ] Sending "What is inflation?" returns a proper response
- [ ] Sending "Tell me about mutual funds" works
- [ ] Response appears in <5 seconds
- [ ] No 429 or quota errors in terminal
- [ ] ChatLog entries are created in database
- [ ] Session ID is maintained across messages

---

**END OF REPORT**

*Generated: October 28, 2025*  
*Status: OpenAI quota exceeded, mock responses partially working, Gemini integration recommended*
