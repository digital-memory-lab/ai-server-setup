#!/usr/bin/env python3
"""
CPU-based Embedding Server using Sentence Transformers
Runs on port 8001 to complement the vLLM server on port 8000
"""

from fastapi import FastAPI, HTTPException, Depends, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import List, Union, Optional
import torch
from sentence_transformers import SentenceTransformer
import uvicorn
import time
import numpy as np
import os

# Force CPU usage even if CUDA is available
torch.cuda.is_available = lambda: False

app = FastAPI(title="Embedding API Server")

# Security configuration
API_KEY = os.getenv("EMBEDDING_API_KEY")
security = HTTPBearer() if API_KEY else None

def verify_api_key(credentials: HTTPAuthorizationCredentials = Security(security)) -> str:
    if not API_KEY:
        return "no-auth-required"
    if not credentials or credentials.credentials != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return credentials.credentials

# Load model on startup
model = None

class EmbeddingRequest(BaseModel):
    input: Union[str, List[str]]
    model: Optional[str] = "bge-base-en-v1.5"
    encoding_format: Optional[str] = "float"

class EmbeddingResponse(BaseModel):
    object: str = "list"
    data: List[dict]
    model: str
    usage: dict

@app.on_event("startup")
async def load_model():
    global model
    print("Loading embedding model on CPU...")
    # Use the local model we downloaded
    model = SentenceTransformer('./models/bge-base-en-v1.5', device='cpu')
    print(f"Model loaded successfully on CPU")

@app.get("/")
async def root():
    return {"message": "Embedding API Server", "endpoint": "/v1/embeddings"}

@app.get("/v1/models")
async def list_models():
    return {
        "object": "list",
        "data": [
            {
                "id": "bge-base-en-v1.5",
                "object": "model",
                "created": int(time.time()),
                "owned_by": "BAAI"
            }
        ]
    }

@app.post("/v1/embeddings")
async def create_embeddings(request: EmbeddingRequest, api_key: str = Depends(verify_api_key)):
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    # Handle both single string and list of strings
    if isinstance(request.input, str):
        texts = [request.input]
    else:
        texts = request.input
    
    try:
        # Generate embeddings on CPU
        embeddings = model.encode(texts, convert_to_tensor=False, show_progress_bar=False)
        
        # Convert to list format expected by OpenAI API
        data = []
        for i, embedding in enumerate(embeddings):
            if request.encoding_format == "base64":
                # For base64 encoding (not implemented here)
                embedding_list = embedding.tolist()
            else:
                # Default float format
                embedding_list = embedding.tolist()
            
            data.append({
                "object": "embedding",
                "index": i,
                "embedding": embedding_list
            })
        
        # Calculate token usage (approximate)
        total_tokens = sum(len(text.split()) * 1.3 for text in texts)  # Rough estimate
        
        return EmbeddingResponse(
            data=data,
            model=request.model,
            usage={
                "prompt_tokens": int(total_tokens),
                "total_tokens": int(total_tokens)
            }
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health():
    return {"status": "healthy", "model_loaded": model is not None}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)