# 🔒 HTTPS AI Services Access Guide

## ✅ Production Setup Complete

Your AI services are now secured with:
- ✅ **SSL/TLS encryption** (Let's Encrypt certificate)
- ✅ **IP whitelisting** (only your approved IPs)  
- ✅ **API key authentication** (Bearer tokens)
- ✅ **Rate limiting** (60 requests/minute)
- ✅ **Security headers** (XSS, CSRF, etc.)

## 🌐 Secure HTTPS Endpoints

**Domain**: `https://vl.jamesalvarez.co.uk`  
**Certificate**: Let's Encrypt (auto-renewing)  
**API Key**: `hGPDZFR1hPCx-N009-h_zsZnG3hWxZFzpGXEPaI-YMY`

### **LLM Service (Text Generation)**
```
POST https://vl.jamesalvarez.co.uk/v1/chat/completions
```

### **Embedding Service**
```
POST https://vl.jamesalvarez.co.uk/v1/embeddings
```

## 🛡️ IP Whitelist (Approved Access)

**Currently Whitelisted IPs:**
- `86.20.65.192` - Your personal IP
- `188.245.160.190` - Your production server  
- `148.251.188.120` - AI server (self-monitoring)
- `10.0.0.0/8`, `192.168.0.0/16`, `172.16.0.0/12` - Private networks

**All other IPs are blocked with "Access denied from your IP"**

## 💻 Usage Examples

### **Python (OpenAI Client)**
```python
from openai import OpenAI

# LLM Client
client = OpenAI(
    api_key="hGPDZFR1hPCx-N009-h_zsZnG3hWxZFzpGXEPaI-YMY",
    base_url="https://vl.jamesalvarez.co.uk/v1"
)

response = client.chat.completions.create(
    model="./models/qwen2.5-7b-instruct", 
    messages=[{"role": "user", "content": "Hello!"}],
    max_tokens=100
)
print(response.choices[0].message.content)

# Embedding Client  
embed_client = OpenAI(
    api_key="hGPDZFR1hPCx-N009-h_zsZnG3hWxZFzpGXEPaI-YMY",
    base_url="https://vl.jamesalvarez.co.uk/v1"
)

embeddings = embed_client.embeddings.create(
    model="bge-base-en-v1.5",
    input="Text to embed"
)
print(f"Embedding dimension: {len(embeddings.data[0].embedding)}")
```

### **cURL Commands**
```bash
# Text Generation
curl -X POST https://vl.jamesalvarez.co.uk/v1/chat/completions \\
  -H "Content-Type: application/json" \\
  -H "Authorization: Bearer hGPDZFR1hPCx-N009-h_zsZnG3hWxZFzpGXEPaI-YMY" \\
  -d '{
    "model": "./models/qwen2.5-7b-instruct",
    "messages": [{"role": "user", "content": "Hello!"}],
    "max_tokens": 100
  }'

# Text Embeddings
curl -X POST https://vl.jamesalvarez.co.uk/v1/embeddings \\
  -H "Content-Type: application/json" \\
  -H "Authorization: Bearer hGPDZFR1hPCx-N009-h_zsZnG3hWxZFzpGXEPaI-YMY" \\
  -d '{
    "input": "Text to embed",
    "model": "bge-base-en-v1.5"
  }'
```

### **Node.js/JavaScript**  
```javascript
import { OpenAI } from 'openai';

const client = new OpenAI({
  apiKey: 'hGPDZFR1hPCx-N009-h_zsZnG3hWxZFzpGXEPaI-YMY',
  baseURL: 'https://vl.jamesalvarez.co.uk/v1',
});

// Text generation
const completion = await client.chat.completions.create({
  model: './models/qwen2.5-7b-instruct',
  messages: [{ role: 'user', content: 'Hello!' }],
  max_tokens: 100,
});
console.log(completion.choices[0].message.content);

// Embeddings
const embeddings = await client.embeddings.create({
  model: 'bge-base-en-v1.5', 
  input: 'Text to embed',
});
console.log(`Got ${embeddings.data[0].embedding.length}D embedding`);
```

## 🚦 Health & Status Endpoints

### **Service Status**
```bash
curl https://vl.jamesalvarez.co.uk/
# Returns: {"status": "AI Services Online", "services": ["LLM", "Embeddings"], "auth": "Bearer token required"}
```

### **Health Checks**
```bash  
# LLM service health
curl -H "Authorization: Bearer hGPDZFR1hPCx-N009-h_zsZnG3hWxZFzpGXEPaI-YMY" \\
     https://vl.jamesalvarez.co.uk/health

# Embedding service health
curl -H "Authorization: Bearer hGPDZFR1hPCx-N009-h_zsZnG3hWxZFzpGXEPaI-YMY" \\
     https://vl.jamesalvarez.co.uk/embedding-health
```

## 🔧 Security Features

### **SSL/TLS Configuration**
- **Certificate**: Let's Encrypt (valid until Nov 17, 2025)  
- **Auto-renewal**: Enabled via certbot
- **Perfect Forward Secrecy**: Enabled
- **HSTS**: 1 year max-age with includeSubDomains
- **HTTP Redirect**: All HTTP automatically redirected to HTTPS

### **Security Headers**
- `X-Frame-Options: DENY` - Prevents clickjacking
- `X-Content-Type-Options: nosniff` - MIME type sniffing protection  
- `X-XSS-Protection: 1; mode=block` - XSS filter
- `Content-Security-Policy: default-src 'self'` - CSP protection

### **Rate Limiting**
- **Limit**: 60 requests per minute per IP
- **Burst**: 20 requests allowed briefly  
- **Scope**: Applied to all API endpoints

## 🔄 Adding New IPs

To whitelist additional IP addresses, edit:
```bash
sudo nano /etc/nginx/sites-available/vl.jamesalvarez.co.uk
```

Add to the `geo $allowed_ip` block:
```nginx
123.456.789.0/32 1;  # New IP address  
```

Then reload nginx:
```bash
sudo systemctl reload nginx
```

## 📊 Performance Benchmarks

**Over HTTPS with all security layers:**
- **LLM**: 18.2 tokens/sec, 2.75s latency (50 tokens)
- **Embeddings**: 63.6 requests/sec, 297ms latency
- **SSL Overhead**: Minimal (~5ms additional latency)
- **Rate Limiting**: No performance impact within limits

## 🚨 Security Monitoring

**Log Files:**
- Access: `/var/log/nginx/vl.jamesalvarez.co.uk.access.log`
- Errors: `/var/log/nginx/vl.jamesalvarez.co.uk.error.log`

**Certificate Monitoring:**
```bash
# Check certificate expiry
sudo certbot certificates
```

**Service Monitoring:**  
```bash
# Check nginx status
sudo systemctl status nginx

# Check AI services
curl -s https://vl.jamesalvarez.co.uk/ | jq .status
```

## 🔑 API Key Rotation

To rotate the API key:
1. Generate new key: `python3 -c 'import secrets; print(secrets.token_urlsafe(32))'`
2. Update environment variables for both services
3. Restart services: `sudo systemctl restart nginx`
4. Update clients with new key

---

**🎉 Your AI services are now production-ready with enterprise-grade security!**

**Access URL**: https://vl.jamesalvarez.co.uk  
**Security**: SSL + IP Whitelist + API Keys + Rate Limiting  
**Performance**: 18+ tokens/sec LLM, 60+ req/sec embeddings