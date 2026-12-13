"""
Views for chatbot API endpoints using Hugging Face Inference API.
"""

import time
from datetime import datetime
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response

from .models import ChatLog
from .serializers import ChatQuerySerializer, ChatResponseSerializer, ChatLogSerializer
from .utils.rag_pipeline_gemini import RAGPipelineGemini


# Initialize RAG pipeline (singleton pattern)
_rag_pipeline = None

def get_rag_pipeline():
    """Get or create RAG pipeline instance."""
    global _rag_pipeline
    if _rag_pipeline is None:
        try:
            print("🔵 Initializing RAG Pipeline...")
            _rag_pipeline = RAGPipelineGemini()
            print("✅ RAG Pipeline initialized successfully with Google Gemini")
        except Exception as e:
            print(f"❌ Failed to initialize RAG pipeline: {str(e)}")
            import traceback
            traceback.print_exc()
            _rag_pipeline = None
    else:
        print("✅ Using existing RAG Pipeline instance")
    return _rag_pipeline


@api_view(['POST'])
@permission_classes([AllowAny])  # Allow both authenticated and anonymous users
def chat_ask(request):
    """
    Handle user queries and return AI-generated responses using Hugging Face.
    
    POST /api/chat/ask/
    Body: {"query": "What is inflation?", "session_id": "optional-session-id"}
    """
    # Validate input
    serializer = ChatQuerySerializer(data=request.data)
    if not serializer.is_valid():
        return Response(
            {'error': 'Invalid request', 'details': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    query = serializer.validated_data['query']
    session_id = serializer.validated_data.get('session_id', '')
    
    # Get conversation history for context (last 3 exchanges)
    conversation_history = []
    if session_id:
        recent_chats = ChatLog.objects.filter(
            session_id=session_id
        ).order_by('-timestamp')[:3]
        
        for chat in reversed(recent_chats):  # Oldest first
            conversation_history.append({
                'role': 'user',
                'content': chat.user_query
            })
            conversation_history.append({
                'role': 'assistant',
                'content': chat.bot_response
            })
    
    # Generate response using RAG pipeline with Hugging Face
    start_time = time.time()
    
    try:
        print(f"\n{'='*60}")
        print(f"📨 NEW CHAT REQUEST")
        print(f"Query: {query}")
        print(f"Session: {session_id}")
        print(f"{'='*60}")
        
        pipeline = get_rag_pipeline()
        if pipeline is None:
            print("❌ Pipeline is None!")
            return Response(
                {'error': 'AI service temporarily unavailable. Please try again later.'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )
        
        print(f"🔵 Calling pipeline.generate_response()...")
        # Call the Hugging Face RAG pipeline
        ai_response, is_relevant, sources = pipeline.generate_response(
            query,
            conversation_history=conversation_history if conversation_history else None
        )
        
        print(f"✅ Got response: {ai_response[:100]}...")
        print(f"Sources: {sources}")
        print(f"Is relevant: {is_relevant}")
        
        response_time_ms = int((time.time() - start_time) * 1000)
        
        # Log the conversation
        chat_log = ChatLog.objects.create(
            user=request.user if request.user.is_authenticated else None,
            user_query=query,
            bot_response=ai_response,
            is_relevant=is_relevant,
            response_time_ms=response_time_ms,
            session_id=session_id if session_id else None
        )
        
        # Prepare response
        response_data = {
            'response': ai_response,
            'is_relevant': is_relevant,
            'sources': list(set(sources)) if sources else [],
            'timestamp': timezone.now(),
            'response_time_ms': response_time_ms
        }
        
        response_serializer = ChatResponseSerializer(data=response_data)
        if response_serializer.is_valid():
            return Response(response_serializer.data, status=status.HTTP_200_OK)
        else:
            return Response(response_data, status=status.HTTP_200_OK)
    
    except Exception as e:
        print(f"Error in chat_ask: {str(e)}")
        return Response(
            {'error': 'An error occurred while processing your request. Please try again.'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def chat_logs(request):
    """
    Get chat history for the authenticated user.
    
    GET /api/chat/logs/
    Query params:
        - limit: Number of logs to return (default: 20)
        - session_id: Filter by session ID (optional)
    """
    limit = int(request.GET.get('limit', 20))
    session_id = request.GET.get('session_id', None)
    
    # Get user's chat logs
    logs = ChatLog.objects.filter(user=request.user)
    
    if session_id:
        logs = logs.filter(session_id=session_id)
    
    logs = logs.order_by('-timestamp')[:limit]
    
    serializer = ChatLogSerializer(logs, many=True)
    
    return Response({
        'count': len(serializer.data),
        'logs': serializer.data
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def rebuild_knowledge_base(request):
    """
    Rebuild the vector store from knowledge base files (admin only).
    
    POST /api/chat/rebuild/
    """
    # Check if user is staff/admin
    if not request.user.is_staff:
        return Response(
            {'error': 'Permission denied. Admin access required.'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    try:
        pipeline = get_rag_pipeline()
        if pipeline:
            pipeline.rebuild_knowledge_base()
            return Response(
                {'message': 'Knowledge base rebuilt successfully'},
                status=status.HTTP_200_OK
            )
        else:
            return Response(
                {'error': 'RAG pipeline not initialized'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )
    except Exception as e:
        return Response(
            {'error': f'Failed to rebuild knowledge base: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([AllowAny])
def chat_health(request):
    """
    Health check endpoint for chatbot service.
    
    GET /api/chat/health/
    """
    pipeline = get_rag_pipeline()
    
    return Response({
        'status': 'healthy' if pipeline else 'degraded',
        'service': 'MoneyMorph AI Chatbot',
        'rag_pipeline_ready': pipeline is not None,
        'timestamp': timezone.now()
    }, status=status.HTTP_200_OK)
