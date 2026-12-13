"""
RAG (Retrieval-Augmented Generation) Pipeline for MoneyMorph AI Chatbot.
Uses Hugging Face Inference API with FAISS vector search for context-aware responses.
"""

import os
import re
from typing import Tuple, List, Dict, Optional
from pathlib import Path
from huggingface_hub import InferenceClient
from .retriever import FAISSRetriever


class RAGPipeline:
    """
    Complete RAG pipeline for MoneyMorph chatbot using Hugging Face models.
    Handles query relevance checking, retrieval, and response generation.
    """
    
    # Finance-related keywords for relevance checking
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
        
        # Financial Instruments & Services
        'mutual', 'fund', 'funds', 'scheme', 'banking', 'bank', 'insurance',
        'tax', 'taxation', 'income tax', 'capital gain', 'trading', 'brokerage',
        
        # Time & Duration
        'short term', 'long term', 'medium term', 'years', 'months', 'tenure',
        'upcoming', 'future', 'forecast', 'prediction', 'outlook', 'trend',
        
        # App Specific
        'moneymorph', 'allocate', 'calculate', 'compare', 'suggest', 'recommend'
    ]
    
    def __init__(self, hf_token: str = None, model: str = 'mistralai/Mistral-7B-Instruct-v0.2'):
        """
        Initialize RAG pipeline with Hugging Face Inference API.
        
        Args:
            hf_token: Hugging Face API token (reads from env if not provided)
            model: Hugging Face model to use (Mistral-7B-Instruct-v0.2)
        """
        self.hf_token = hf_token or os.getenv('HF_TOKEN')
        self.model = model
        
        if not self.hf_token or self.hf_token == 'your_huggingface_token_here':
            print("WARNING: HF_TOKEN not properly configured. Using fallback responses.")
            self.client = None
        else:
            try:
                self.client = InferenceClient(token=self.hf_token)
                print(f"Hugging Face client initialized with model: {self.model}")
            except Exception as e:
                print(f"Failed to initialize Hugging Face client: {str(e)}")
                self.client = None
        
        # Initialize FAISS retriever
        cache_dir = Path(__file__).parent.parent / 'vector_store'
        self.retriever = FAISSRetriever(cache_dir)
        print("FAISS retriever initialized")
    
    def is_finance_related(self, query: str) -> bool:
        """Check if query is related to finance/investments."""
        query_lower = query.lower()
        
        for keyword in self.FINANCE_KEYWORDS:
            if keyword in query_lower:
                return True
        
        if any(term in query_lower for term in ['moneymorph', 'my plan', 'allocation', 'portfolio']):
            return True
        
        return False
    
    def detect_response_length(self, query: str) -> str:
        """Detect if user wants short or detailed response."""
        query_lower = query.lower()
        
        short_indicators = ['in short', 'briefly', 'quick', 'summary', 'tldr', 'simple']
        if any(indicator in query_lower for indicator in short_indicators):
            return 'short'
        
        detailed_indicators = ['explain', 'why', 'how', 'detail', 'elaborate', 'example']
        if any(indicator in query_lower for indicator in detailed_indicators):
            return 'detailed'
        
        return 'moderate'
    
    def build_prompt(self, query: str, retrieved_docs: List[Tuple[str, float, str]], response_length: str) -> str:
        """
        Build complete prompt for Hugging Face model.
        
        Args:
            query: User's question
            retrieved_docs: Retrieved context documents
            response_length: Desired response length
            
        Returns:
            Formatted prompt string
        """
        # System instruction
        system_instruction = """You are MoneyMorph AI Advisor, an expert financial education assistant specializing in:
- Investment planning and asset allocation
- Mutual funds, stocks, bonds, and fixed deposits
- Market trends and economic indicators
- Inflation, returns, and risk management
- Indian financial markets (NSE, BSE, Sensex, Nifty)

YOUR EXPERTISE:
✓ Answer ALL finance and investment-related questions
✓ Provide market outlook and trend analysis
✓ Explain complex financial concepts in simple terms
✓ Use Indian context (₹, crore, lakh, Indian regulations)
✓ Support users during investment planning decisions
✓ Offer educational insights on market movements

IMPORTANT RULES:
- Provide accurate, well-reasoned financial education
- For market predictions, always add: "Past performance doesn't guarantee future results"
- Use examples and comparisons to clarify concepts
- Never give specific buy/sell recommendations for individual stocks
- Focus on education rather than personal advice
- If unsure, admit limitations honestly"""
        
        # Add response length instruction
        if response_length == 'short':
            system_instruction += "\n- Keep response very brief (2-3 sentences)"
        elif response_length == 'detailed':
            system_instruction += "\n- Provide detailed explanation with examples and bullet points"
        else:
            system_instruction += "\n- Provide balanced response (4-6 sentences)"
        
        # Build context from retrieved documents
        if retrieved_docs:
            context_text = "\n\n--- KNOWLEDGE BASE CONTEXT ---\n"
            for idx, (text, score, source) in enumerate(retrieved_docs, 1):
                context_text += f"\n[Source {idx}: {source}]\n{text}\n"
            context_text += "\n--- END OF CONTEXT ---\n"
        else:
            context_text = "\n\n--- NO RELEVANT CONTEXT FOUND ---\n"
        
        # Construct final prompt for Mistral format
        prompt = f"""<s>[INST] {system_instruction}

{context_text}

USER QUESTION: {query}

Provide a clear, accurate answer based on the context above. If the question is not finance-related, politely decline. [/INST]"""
        
        return prompt
    
    def generate_response(self, query: str, conversation_history: List[Dict] = None) -> Tuple[str, bool, List[str]]:
        """
        Generate AI response using RAG pipeline with Hugging Face.
        
        Args:
            query: User's question
            conversation_history: Previous messages for context (optional)
            
        Returns:
            Tuple of (response, is_relevant, sources)
        """
        # Step 1: Check relevance
        is_relevant = self.is_finance_related(query)
        
        if not is_relevant:
            out_of_scope_response = (
                "Sorry, I can only help with questions related to finance, investments, "
                "and MoneyMorph's allocation system. Please ask about topics like "
                "Fixed Deposits, Mutual Funds, Stocks, Gold, Inflation, or investment strategies."
            )
            return out_of_scope_response, False, []
        
        # Step 2: Detect response length preference
        response_length = self.detect_response_length(query)
        
        # Step 3: Retrieve relevant documents from FAISS
        try:
            retrieved_docs = self.retriever.retrieve_with_threshold(query, top_k=3, threshold=0.25)
            sources = [source for _, _, source in retrieved_docs]
        except Exception as e:
            print(f"FAISS retrieval error: {str(e)}")
            retrieved_docs = []
            sources = []
        
        # Step 4: Build prompt
        prompt = self.build_prompt(query, retrieved_docs, response_length)
        
        # Step 5: Call Hugging Face Inference API
        if not self.client:
            # Fallback response if HF client not initialized
            return self._get_fallback_response(query), True, sources
        
        try:
            # Determine max tokens based on response length
            max_tokens = {
                'short': 200,
                'moderate': 400,
                'detailed': 600
            }.get(response_length, 400)
            
            # Call Hugging Face API
            response = self.client.text_generation(
                prompt,
                model=self.model,
                max_new_tokens=max_tokens,
                temperature=0.7,
                top_p=0.9,
                repetition_penalty=1.1,
                do_sample=True
            )
            
            # Clean up the response
            ai_response = response.strip()
            
            # Remove any prompt artifacts
            if '[/INST]' in ai_response:
                ai_response = ai_response.split('[/INST]')[-1].strip()
            
            return ai_response, True, sources
            
        except Exception as e:
            error_msg = str(e)
            print(f"Hugging Face API Error: {error_msg}")
            
            # Check for specific errors
            if 'rate limit' in error_msg.lower() or '429' in error_msg:
                return (
                    "I'm experiencing high demand right now. Please try again in a moment.",
                    True,
                    sources
                )
            elif 'token' in error_msg.lower() or 'auth' in error_msg.lower():
                return (
                    "There's a configuration issue with the AI service. Please contact support.",
                    True,
                    sources
                )
            else:
                # Use fallback response
                return self._get_fallback_response(query), True, sources
    
    def _get_fallback_response(self, query: str) -> str:
        """
        Generate fallback response when HF API is unavailable.
        Uses keyword matching for basic responses.
        """
        query_lower = query.lower()
        
        if 'inflation' in query_lower:
            return ("**Inflation** reduces purchasing power over time. In India, it typically ranges from 4-6% annually. "
                   "Your investments should aim to beat inflation to maintain real value. Equity investments historically "
                   "provide better inflation-adjusted returns than fixed deposits.")
        
        elif 'mutual' in query_lower or 'mf' in query_lower:
            return ("**Mutual Funds** pool money from multiple investors to invest in stocks, bonds, or other securities. "
                   "They offer professional management, diversification, and are suitable for long-term wealth creation (5+ years). "
                   "Types include Large Cap, Mid Cap, and Small Cap funds with varying risk-return profiles.")
        
        elif 'stock' in query_lower or 'equity' in query_lower:
            return ("**Stocks** represent ownership in companies. They offer higher potential returns but come with market risk. "
                   "Blue-chip stocks (like Reliance, TCS, HDFC) are stable, while penny stocks are high-risk. "
                   "Recommended investment horizon: 5+ years.")
        
        elif 'fd' in query_lower or 'fixed deposit' in query_lower:
            return ("**Fixed Deposits** are safe investments offering guaranteed returns (currently 6-7.5% p.a. in India). "
                   "They provide capital protection and flexible tenures from 7 days to 10 years. "
                   "Best for conservative investors and emergency funds. Interest is taxable as per your income slab.")
        
        elif 'moneymorph' in query_lower or 'allocation' in query_lower:
            return ("**MoneyMorph** helps allocate your lump-sum investment across different asset classes based on your risk profile. "
                   "Safe profile focuses on FDs (60-70%), Moderate balances across FDs, MFs, and Stocks, "
                   "while Aggressive profile emphasizes equity (60%+) for higher growth potential.")
        
        elif any(word in query_lower for word in ['predict', 'forecast', 'future', 'will market']):
            return ("⚠️ **Market Prediction Disclaimer**: No one can accurately predict short-term market movements. "
                   "Instead of predicting, focus on diversification, long-term investing (5+ years), and aligning investments "
                   "with your risk tolerance. For specific market analysis, consult SEBI-registered financial advisors.")
        
        else:
            return ("I can help you with questions about Fixed Deposits, Mutual Funds, Stocks, Inflation, "
                   "and MoneyMorph's allocation strategies. Please ask a specific question about these topics!")
    
    def rebuild_knowledge_base(self):
        """Rebuild the FAISS vector store from knowledge base files."""
        self.retriever.rebuild_index()
        print("Knowledge base rebuilt successfully")


# Convenience function for quick testing
def test_query(query: str):
    """Test the RAG pipeline with a query."""
    pipeline = RAGPipeline()
    response, is_relevant, sources = pipeline.generate_response(query)
    
    print(f"\nQuery: {query}")
    print(f"Relevant: {is_relevant}")
    print(f"Sources: {', '.join(set(sources)) if sources else 'None'}")
    print(f"\nResponse:\n{response}")
    print("-" * 80)


if __name__ == "__main__":
    # Test queries
    test_query("What is inflation and how does it affect my investments?")
    test_query("Why should I invest in mutual funds?")
    test_query("What is the weather today?")  # Should be rejected
