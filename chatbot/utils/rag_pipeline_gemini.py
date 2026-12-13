"""
RAG Pipeline using Google Gemini API - Much more intelligent and reliable than HuggingFace.
Provides ChatGPT-like answers with real reasoning capabilities.
"""

import os
from pathlib import Path
import google.generativeai as genai
from typing import Tuple, List, Dict, Optional
from .retriever import FAISSRetriever


class RAGPipelineGemini:
    """
    RAG pipeline powered by Google Gemini - Free, fast, and highly intelligent.
    """
    
    # Comprehensive finance keywords
    FINANCE_KEYWORDS = [
        # Investment & Money
        'investment', 'invest', 'investing', 'money', 'stock', 'stocks', 'share', 'shares',
        'mutual fund', 'mf', 'fd', 'fixed deposit', 'gold', 'silver', 'bond', 'bonds',
        'debenture', 'commodity', 'commodities', 'cryptocurrency', 'crypto', 'bitcoin',
        
        # Market Terms
        'market', 'markets', 'global market', 'stock market', 'share market', 'bull market',
        'bear market', 'market trend', 'market outlook', 'market view', 'market forecast',
        'market analysis', 'market crash', 'market rally', 'uptrend', 'downtrend',
        
        # Economic Terms
        'inflation', 'deflation', 'recession', 'economy', 'economic', 'gdp', 'growth rate',
        'interest rate', 'repo rate', 'fiscal', 'monetary', 'policy', 'budget',
        
        # Returns & Performance
        'return', 'returns', 'profit', 'loss', 'gain', 'yield', 'dividend', 'interest',
        'appreciation', 'depreciation', 'cagr', 'roi', 'performance', 'volatility',
        
        # Portfolio & Strategy
        'portfolio', 'allocation', 'asset allocation', 'diversification', 'rebalancing',
        'risk', 'risk profile', 'aggressive', 'conservative', 'moderate', 'balanced',
        'strategy', 'plan', 'planning', 'goal', 'goals', 'target',
        
        # Investment Types
        'equity', 'equities', 'debt', 'hybrid', 'elss', 'index fund', 'etf',
        'large cap', 'mid cap', 'small cap', 'blue chip', 'penny stock', 'ipo',
        'sectoral', 'thematic', 'international', 'overseas', 'global', 'emerging',
        
        # Savings & Wealth
        'savings', 'save', 'wealth', 'wealth creation', 'retirement', 'pension',
        'corpus', 'lump sum', 'sip', 'systematic', 'regular', 'monthly',
        
        # Indian Market Specific
        'nse', 'bse', 'sensex', 'nifty', 'rupee', 'inr', 'crore', 'lakh',
        'sebi', 'rbi', 'india', 'indian market', 'indian economy',
        
        # Financial Instruments
        'mutual', 'fund', 'funds', 'scheme', 'banking', 'bank', 'insurance',
        'tax', 'taxation', 'income tax', 'capital gain', 'trading', 'brokerage',
        
        # Time & Duration
        'short term', 'long term', 'medium term', 'years', 'months', 'tenure',
        'upcoming', 'future', 'forecast', 'prediction', 'outlook', 'trend',
        
        # App Specific
        'moneymorph', 'allocate', 'calculate', 'compare', 'suggest', 'recommend'
    ]
    
    def __init__(self, api_key: str = None):
        """
        Initialize RAG pipeline with Google Gemini.
        
        Args:
            api_key: Google API key (reads from GEMINI_API_KEY env if not provided)
        """
        self.api_key = api_key or os.getenv('GEMINI_API_KEY')
        
        if not self.api_key or self.api_key == 'your_gemini_api_key_here':
            print("WARNING: GEMINI_API_KEY not configured. Using fallback responses.")
            self.model = None
        else:
            try:
                genai.configure(api_key=self.api_key)
                # Use gemini-pro-latest with adjusted safety
                self.model = genai.GenerativeModel(
                    'gemini-pro-latest',
                    safety_settings={
                        'HARM_CATEGORY_HARASSMENT': 'BLOCK_NONE',
                        'HARM_CATEGORY_HATE_SPEECH': 'BLOCK_NONE',
                        'HARM_CATEGORY_SEXUALLY_EXPLICIT': 'BLOCK_NONE',
                        'HARM_CATEGORY_DANGEROUS_CONTENT': 'BLOCK_NONE',
                    }
                )
                print("✅ Google Gemini initialized successfully with relaxed safety!")
            except Exception as e:
                print(f"Gemini initialization error: {str(e)}")
                self.model = None
        
        # Initialize FAISS retriever
        try:
            cache_dir = Path(__file__).parent.parent / 'vector_store'
            self.retriever = FAISSRetriever(cache_dir=cache_dir)
            print(f"✅ FAISS retriever initialized")
        except Exception as e:
            print(f"FAISS initialization error: {str(e)}")
            self.retriever = None
    
    def is_finance_related(self, query: str) -> bool:
        """Check if query is finance-related."""
        query_lower = query.lower()
        return any(keyword in query_lower for keyword in self.FINANCE_KEYWORDS)
    
    def generate_response(self, query: str, conversation_history: List[Dict] = None) -> Tuple[str, bool, List[str]]:
        """
        Generate AI response using RAG with Google Gemini.
        
        Args:
            query: User's question
            conversation_history: Previous messages (optional)
            
        Returns:
            Tuple of (response, is_relevant, sources)
        """
        # Check if finance-related
        is_relevant = self.is_finance_related(query)
        
        if not is_relevant:
            return ("I'm MoneyMorph AI Advisor, specialized in finance and investments. "
                   "Please ask me about stocks, mutual funds, market trends, inflation, "
                   "investment planning, or any finance-related topics!"), False, []
        
        # Retrieve context from FAISS
        sources = []
        context_text = ""
        
        if self.retriever:
            try:
                retrieved_docs = self.retriever.retrieve_with_threshold(query, top_k=4, threshold=0.2)
                sources = [source for _, _, source in retrieved_docs]
                
                if retrieved_docs:
                    context_text = "\n\n📚 **Knowledge Base Context:**\n"
                    for idx, (text, score, source) in enumerate(retrieved_docs, 1):
                        context_text += f"\n[Source {idx}: {source}]\n{text}\n"
            except Exception as e:
                print(f"FAISS retrieval error: {str(e)}")
        
        # Build concise but effective prompt (shorter = faster response)
        system_instruction = """You are a helpful financial education assistant. Provide factual, educational information about personal finance, investments, and money management for Indian investors.

Focus on explaining concepts clearly and helping users understand financial topics. Do not provide specific investment advice or recommendations."""

        # Simpler prompt format to avoid safety blocks
        if context_text:
            prompt = f"""{system_instruction}

Context information:
{context_text}

User question: {query}

Please provide a clear, helpful answer based on the context and your knowledge."""
        else:
            prompt = f"""{system_instruction}

User question: {query}

Please provide a clear, helpful answer about this financial topic."""

        # Call Gemini API
        if not self.model:
            print("⚠️ WARNING: Gemini model not initialized, using fallback")
            return self._get_fallback_response(query), True, sources
        
        try:
            print(f"🔵 Calling Gemini API for query: {query[:50]}...")
            
            # Configure generation for faster responses
            generation_config = {
                'temperature': 0.7,
                'top_p': 0.9,
                'top_k': 40,
                'max_output_tokens': 500,  # Shorter responses = faster
            }
            
            # Disable overly restrictive safety settings for financial education content
            safety_settings = {
                'HARM_CATEGORY_HARASSMENT': 'BLOCK_NONE',
                'HARM_CATEGORY_HATE_SPEECH': 'BLOCK_NONE',
                'HARM_CATEGORY_SEXUALLY_EXPLICIT': 'BLOCK_NONE',
                'HARM_CATEGORY_DANGEROUS_CONTENT': 'BLOCK_NONE',
            }
            
            response = self.model.generate_content(
                prompt,
                generation_config=generation_config,
                safety_settings=safety_settings
            )
            
            print(f"✅ Gemini API responded successfully")
            
            # Handle empty or blocked responses - USE SMART FALLBACK WITH FAISS CONTEXT
            if not response.candidates or not response.candidates[0].content.parts:
                print(f"⚠️ Gemini blocked response (safety filter). Using smart fallback with FAISS context.")
                return self._get_smart_fallback(query, sources, context_text), True, sources
            
            ai_response = response.text.strip()
            
            if not ai_response:
                print("⚠️ Empty response text, using smart fallback")
                return self._get_smart_fallback(query, sources, context_text), True, sources
            
            print(f"✅ Returning Gemini response ({len(ai_response)} chars)")
            return ai_response, True, sources
            
        except Exception as e:
            error_str = str(e).lower()
            print(f"❌ Gemini API Error: {str(e)}")
            import traceback
            traceback.print_exc()
            
            # Check for quota/rate limit
            if 'quota' in error_str or 'rate' in error_str or 'limit' in error_str:
                return self._get_smart_fallback(query, sources, context_text), True, sources
            
            return self._get_smart_fallback(query, sources, context_text), True, sources
    
    def _get_smart_fallback(self, query: str, sources: List[str], context_text: str) -> str:
        """Generate intelligent response using FAISS context when Gemini is blocked."""
        query_lower = query.lower()
        
        # If we have FAISS context, use it to generate a contextual response
        if context_text and sources:
            # Extract the actual content from context_text
            import re
            matches = re.findall(r'\[Source \d+: (.*?)\](.*?)(?=\[Source \d+:|$)', context_text, re.DOTALL)
            
            if matches:
                response = f"📚 *FAISS Knowledge Base Response*\n\n"
                response += f"**{query}**\n\n"
                response += "*Retrieved from MoneyMorph knowledge base:*\n\n"
                
                # Group content by source to avoid repetition
                source_content = {}
                for source_name, content in matches:
                    source_name = source_name.strip()
                    content = content.strip()
                    if source_name not in source_content:
                        source_content[source_name] = []
                    if content and len(content) > 50:
                        source_content[source_name].append(content)
                
                # Generate response from unique sources
                for source_name, contents in list(source_content.items())[:2]:  # Top 2 sources
                    combined_content = " ".join(contents)
                    if len(combined_content) > 400:
                        combined_content = combined_content[:400] + "..."
                    
                    response += f"� **From {source_name.replace('_', ' ').title()}:**\n{combined_content}\n\n"
                
                response += f"\n---\n*Sources: {', '.join(set([s.replace('_', ' ').title() for s in sources]))}*"
                return response
        
        # If no FAISS context, use targeted fallbacks
        return self._get_fallback_response(query)
    
    def _get_fallback_response(self, query: str) -> str:
        """Provide intelligent fallback responses when API is unavailable."""
        query_lower = query.lower()
        
        # Market outlook queries
        if any(term in query_lower for term in ['market', 'outlook', 'trend', 'view', 'forecast', 'prediction']):
            return """**Market Outlook & Trends:**

Market movements are influenced by multiple factors:

**Key Indicators to Watch:**
- Economic growth (GDP) and inflation rates
- Corporate earnings reports
- RBI monetary policy and interest rates
- FII/DII investment flows
- Global market trends (US Fed policy, geopolitical events)

**General Market Dynamics:**
- **Bull Markets:** Occur during economic expansion, rising corporate profits
- **Bear Markets:** Happen during economic slowdown, uncertainty
- **Sideways Markets:** Consolidation phase, mixed signals

**Investment Approach:**
✓ Focus on long-term wealth creation (5+ years)
✓ Diversify across asset classes
✓ Continue SIPs during volatility
✓ Don't try to time the market

⚠️ **Important:** Past trends don't guarantee future results. Consult a financial advisor for personalized guidance."""

        # Mutual fund queries
        if 'mutual fund' in query_lower or 'mf' in query_lower:
            return """**Mutual Funds - Investment Guide:**

**What are Mutual Funds?**
Professionally managed pools of money from multiple investors, invested in stocks, bonds, or both.

**Types:**
- **Equity Funds:** 65%+ in stocks (higher risk, higher potential returns)
- **Debt Funds:** Fixed-income securities (lower risk, stable returns)
- **Hybrid Funds:** Mix of equity and debt (balanced approach)

**Benefits:**
✓ Professional management
✓ Diversification across many stocks/bonds
✓ Low minimum investment (₹500 via SIP)
✓ Liquidity (can sell anytime)
✓ Regulated by SEBI

**Investment Options:**
- **Lump Sum:** One-time investment
- **SIP:** Regular monthly investments (reduces timing risk)

**Risk Levels:**
- Conservative → Debt/Liquid funds
- Moderate → Balanced/Hybrid funds
- Aggressive → Equity/Small-cap funds

📌 Choose based on your risk tolerance and investment timeline!"""

        # Inflation queries
        if 'inflation' in query_lower:
            return """**Understanding Inflation:**

**What is Inflation?**
The rate at which prices of goods and services increase over time, reducing purchasing power.

**Impact on Investments:**
- Fixed deposits may not beat inflation (real return = FD rate - inflation)
- Equity investments historically outpace inflation long-term
- Gold considered inflation hedge

**Current Context (India):**
- RBI targets 4% inflation (+/- 2%)
- High inflation → RBI raises repo rate → affects interest rates
- Food & fuel prices major contributors

**Protecting Against Inflation:**
✓ Invest in equity for long-term
✓ Consider inflation-indexed bonds
✓ Diversify across asset classes
✓ Review investments regularly

💡 Your money needs to grow faster than inflation to maintain purchasing power!"""

        # Stocks queries
        if 'stock' in query_lower or 'share' in query_lower:
            return """**Stock Market Investment Guide:**

**What are Stocks?**
Ownership shares in a company. When company grows, stock value increases.

**Categories:**
- **Large Cap:** Established companies (₹20,000+ crore market cap)
- **Mid Cap:** Growing companies (₹5,000-20,000 crore)
- **Small Cap:** Emerging companies (<₹5,000 crore)

**Investment Approaches:**
1. **Direct Stocks:** Buy individual company shares
2. **Equity Mutual Funds:** Diversified stock portfolio
3. **Index Funds:** Track market indices (Nifty, Sensex)

**Key Concepts:**
- **Returns:** Capital gains + dividends
- **Risks:** Market volatility, company-specific risks
- **Time Horizon:** Minimum 5-7 years recommended

**Getting Started:**
✓ Open Demat account with broker
✓ Research companies fundamentally
✓ Start small, learn gradually
✓ Diversify across sectors

⚠️ Never invest based on tips. Do your research or consult advisor!"""

        # General fallback
        return """I can help you with questions about:

📈 **Investments:** Mutual funds, stocks, bonds, fixed deposits
💰 **Financial Planning:** Asset allocation, risk management, goal planning
📊 **Market Analysis:** Trends, outlook, economic indicators
💡 **Concepts:** Inflation, returns, diversification, portfolio building

Please ask me a specific question about any finance or investment topic!"""
    
    def rebuild_knowledge_base(self):
        """Rebuild the FAISS vector store from knowledge base files."""
        if self.retriever:
            self.retriever.rebuild_index()
            print("✅ Knowledge base rebuilt successfully!")
        else:
            print("❌ FAISS retriever not available")
