# AI Services API Access Guide

## 🔒 Secure Token-Based Access

Both AI services now run with API key authentication for production security.

**API Key**: `hGPDZFR1hPCx-N009-h_zsZnG3hWxZFzpGXEPaI-YMY`

## 📡 Service Endpoints

### **LLM Service (Text Generation)**
- **URL**: `http://<server-ip>:8000/v1/chat/completions`  
- **Authentication**: Bearer token in Authorization header
- **Model**: Qwen 2.5 7B-Instruct
- **Performance**: 18.2 tokens/sec, 2.75s latency

### **Embedding Service**  
- **URL**: `http://<server-ip>:8001/v1/embeddings`
- **Authentication**: Bearer token in Authorization header  
- **Model**: BGE-base-en-v1.5
- **Performance**: 63.6 requests/sec, 297ms latency

## 💻 Usage Examples

### **Python (OpenAI Client)**
```python
from openai import OpenAI

# LLM Client
llm_client = OpenAI(
    api_key="hGPDZFR1hPCx-N009-h_zsZnG3hWxZFzpGXEPaI-YMY",
    base_url="http://<server-ip>:8000/v1"
)

response = llm_client.chat.completions.create(
    model="./models/qwen2.5-7b-instruct",
    messages=[{"role": "user", "content": "Hello!"}],
    max_tokens=100
)
print(response.choices[0].message.content)

# Embedding Client  
embed_client = OpenAI(
    api_key="hGPDZFR1hPCx-N009-h_zsZnG3hWxZFzpGXEPaI-YMY",
    base_url="http://<server-ip>:8001/v1"
)

embeddings = embed_client.embeddings.create(
    model="bge-base-en-v1.5",
    input="Text to embed"
)
print(embeddings.data[0].embedding[:5])  # First 5 dimensions
```

### **cURL Commands**
```bash
# Text Generation
curl -X POST http://<server-ip>:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer hGPDZFR1hPCx-N009-h_zsZnG3hWxZFzpGXEPaI-YMY" \
  -d '{
    "model": "./models/qwen2.5-7b-instruct",
    "messages": [{"role": "user", "content": "Hello!"}],
    "max_tokens": 100
  }'

# Text Embeddings
curl -X POST http://<server-ip>:8001/v1/embeddings \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer hGPDZFR1hPCx-N009-h_zsZnG3hWxZFzpGXEPaI-YMY" \
  -d '{
    "input": "Text to embed",
    "model": "bge-base-en-v1.5"
  }'
```

### **JavaScript/Node.js**
```javascript
import { OpenAI } from 'openai';

// LLM Client
const llm = new OpenAI({
  apiKey: 'hGPDZFR1hPCx-N009-h_zsZnG3hWxZFzpGXEPaI-YMY',
  baseURL: 'http://<server-ip>:8000/v1',
});

const completion = await llm.chat.completions.create({
  model: './models/qwen2.5-7b-instruct',
  messages: [{ role: 'user', content: 'Hello!' }],
  max_tokens: 100,
});
console.log(completion.choices[0].message.content);

// Embedding Client
const embed = new OpenAI({
  apiKey: 'hGPDZFR1hPCx-N009-h_zsZnG3hWxZFzpGXEPaI-YMY', 
  baseURL: 'http://<server-ip>:8001/v1',
});

const embeddings = await embed.embeddings.create({
  model: 'bge-base-en-v1.5',
  input: 'Text to embed',
});
console.log(embeddings.data[0].embedding.slice(0, 5));
```

## 🛡️ Security Features

### **API Key Authentication**
- Both services require Bearer token authentication
- Requests without valid API key return 401/403 errors
- Single shared key for both services for simplicity

### **Access Control**  
- Services bind to `0.0.0.0` (all interfaces) for remote access
- No rate limiting implemented (add nginx proxy for production)
- No request logging (add middleware if needed)

## 🌐 Remote Access Options

### **1. Direct Access (Current Setup)**
- Services accessible on all network interfaces
- Requires firewall configuration for ports 8000/8001
- Use API key for authentication

### **2. SSH Tunnel (Recommended for Laptops)**
```bash
# Forward ports through SSH tunnel
ssh -L 8000:localhost:8000 -L 8001:localhost:8001 user@<server-ip>

# Then use localhost in your applications
base_url="http://localhost:8000/v1"  # LLM service
base_url="http://localhost:8001/v1"  # Embedding service
```

### **3. VPN Access**
- Set up WireGuard/OpenVPN on server
- Access services via VPN IP address
- Most secure for production environments

### **4. Reverse Proxy (Production)**
```nginx
server {
    listen 443 ssl;
    server_name ai.yourdomain.com;
    
    location /v1/chat {
        proxy_pass http://localhost:8000;
        proxy_set_header Authorization $http_authorization;
    }
    
    location /v1/embeddings {
        proxy_pass http://localhost:8001;
        proxy_set_header Authorization $http_authorization;
    }
}
```

## 📊 Service Status

### **Health Checks**
```bash
# Check LLM service
curl -H "Authorization: Bearer hGPDZFR1hPCx-N009-h_zsZnG3hWxZFzpGXEPaI-YMY" \
     http://<server-ip>:8000/health

# Check embedding service  
curl -H "Authorization: Bearer hGPDZFR1hPCx-N009-h_zsZnG3hWxZFzpGXEPaI-YMY" \
     http://<server-ip>:8001/health
```

### **Available Models**
```bash
# List LLM models
curl -H "Authorization: Bearer hGPDZFR1hPCx-N009-h_zsZnG3hWxZFzpGXEPaI-YMY" \
     http://<server-ip>:8000/v1/models

# List embedding models
curl -H "Authorization: Bearer hGPDZFR1hPCx-N009-h_zsZnG3hWxZFzpGXEPaI-YMY" \
     http://<server-ip>:8001/v1/models
```

## ⚡ Performance Optimization

### **For Production Machines**
- Use persistent connections with connection pooling
- Batch multiple requests when possible
- Implement client-side retries with exponential backoff
- Monitor token usage and request latencies

### **For Development/Laptops**
- SSH tunneling provides secure, encrypted access
- Cache embeddings locally to reduce API calls
- Use smaller max_tokens for faster responses during development

---

**Security Note**: The API key shown here should be rotated regularly in production environments. Consider using environment-specific keys for different deployment stages.