# Deployment Guide

Complete step-by-step guide for deploying AI services on a Hetzner GEX44 GPU server (or similar).

## Prerequisites

- Ubuntu 24.04 LTS (or compatible)
- NVIDIA RTX 4000 SFF Ada (20GB VRAM) or equivalent GPU
- Root/sudo access
- Domain name (optional, for HTTPS)

## Step 1: System Preparation

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install build tools
sudo apt install -y build-essential python3-pip python3.12-venv

# Install NVIDIA drivers
sudo apt install -y nvidia-driver-575
sudo reboot

# After reboot, verify GPU
nvidia-smi

# Install CUDA toolkit
sudo apt install -y nvidia-cuda-toolkit
nvcc --version
```

## Step 2: Python Environment Setup

```bash
# Create virtual environment
python3 -m venv /root/server-setup/vllm-env
source /root/server-setup/vllm-env/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install vLLM and dependencies
pip install vllm sentence-transformers fastapi uvicorn huggingface-hub
```

## Step 3: Download Models

```bash
# Activate environment
source /root/server-setup/vllm-env/bin/activate

# Download LLM model (Qwen 2.5 7B recommended for 20GB VRAM)
mkdir -p /root/server-setup/models
huggingface-cli download Qwen/Qwen2.5-7B-Instruct --local-dir /root/server-setup/models/qwen2.5-7b-instruct

# Download embedding model
huggingface-cli download BAAI/bge-base-en-v1.5 --local-dir /root/server-setup/models/bge-base-en-v1.5
```

## Step 4: Generate API Key

```bash
# Generate a secure API key
python3 -c 'import secrets; print(secrets.token_urlsafe(32))'
# Save this key - you'll need it for both services
```

## Step 5: Configure Systemd Services

```bash
# Copy service files
sudo cp /root/server-setup/config/vllm.service /etc/systemd/system/
sudo cp /root/server-setup/config/embedding.service /etc/systemd/system/

# Edit service files to add your API key
sudo nano /etc/systemd/system/vllm.service
# Replace YOUR_API_KEY_HERE with your generated key

sudo nano /etc/systemd/system/embedding.service
# Replace YOUR_API_KEY_HERE with the same key

# Reload systemd
sudo systemctl daemon-reload

# Enable services to start on boot
sudo systemctl enable vllm embedding

# Start services
sudo systemctl start vllm
sudo systemctl start embedding

# Check status
sudo systemctl status vllm embedding
```

## Step 6: Test Services Locally

```bash
# Test LLM service (replace API_KEY with your key)
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -d '{
    "model": "./models/qwen2.5-7b-instruct",
    "messages": [{"role": "user", "content": "Hello!"}],
    "max_tokens": 50
  }'

# Test embedding service
curl -X POST http://localhost:8001/v1/embeddings \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -d '{
    "input": "Test text",
    "model": "bge-base-en-v1.5"
  }'
```

## Step 7: Configure HTTPS with Nginx (Optional)

```bash
# Install nginx and certbot
sudo apt install -y nginx certbot python3-certbot-nginx

# Copy nginx config template
sudo cp /root/server-setup/config/nginx-vllm.conf.template /etc/nginx/sites-available/YOUR_DOMAIN

# Edit the config - replace ${DOMAIN} with your actual domain
sudo nano /etc/nginx/sites-available/YOUR_DOMAIN

# Enable the site
sudo ln -s /etc/nginx/sites-available/YOUR_DOMAIN /etc/nginx/sites-enabled/

# Test nginx config
sudo nginx -t

# Reload nginx
sudo systemctl reload nginx

# Obtain SSL certificate
sudo certbot --nginx -d YOUR_DOMAIN
```

## Step 8: Configure IP Whitelisting

Edit the nginx config to add approved IP addresses:

```bash
sudo nano /etc/nginx/sites-available/YOUR_DOMAIN
```

Add IPs in the `geo $allowed_ip` block:
```nginx
geo $allowed_ip {
    default 0;
    YOUR_IP/32 1;             # Your IP
    PRODUCTION_SERVER/32 1;   # Production server
    # ... more IPs
}
```

Or use the whitelist script:
```bash
sudo ./whitelist-ip.sh add 1.2.3.4 "Description"
sudo ./whitelist-ip.sh list
```

## Service Management

```bash
# View logs
sudo journalctl -u vllm -f
sudo journalctl -u embedding -f

# Restart services
sudo systemctl restart vllm embedding

# Stop services
sudo systemctl stop vllm embedding

# Check GPU status
nvidia-smi
watch -n 1 nvidia-smi
```

## Monitoring

```bash
# GPU monitoring
nvidia-smi --query-gpu=timestamp,name,temperature.gpu,utilization.gpu,utilization.memory,memory.total,memory.used --format=csv -l 5

# Service health
curl https://YOUR_DOMAIN/health
curl https://YOUR_DOMAIN/embedding-health

# Run test suite
python /root/server-setup/test_ai_services.py

# Run benchmarks
python /root/server-setup/benchmark_llm.py --requests 10
python /root/server-setup/benchmark_embeddings.py --requests 20
```

## Troubleshooting

### GPU Not Detected
```bash
# Check NVIDIA modules
lsmod | grep nvidia

# Reinstall drivers if needed
sudo apt remove --purge nvidia-*
sudo apt install nvidia-driver-575
sudo reboot
```

### Out of VRAM
- Reduce `--gpu-memory-utilization` (default 0.9)
- Use a smaller model
- Reduce `--max-model-len`

### Service Won't Start
```bash
# Check logs
sudo journalctl -u vllm -n 100
sudo journalctl -u embedding -n 100

# Test manually
source /root/server-setup/vllm-env/bin/activate
python -m vllm.entrypoints.openai.api_server --model ./models/qwen2.5-7b-instruct --port 8000
```

### Certificate Issues
```bash
# Check certificate status
sudo certbot certificates

# Renew manually
sudo certbot renew --dry-run
```

## Security Notes

1. **API Keys**: Store API keys securely, never commit them to git
2. **IP Whitelisting**: Only allow trusted IPs in production
3. **Rate Limiting**: Adjust nginx rate limits based on expected traffic
4. **Updates**: Keep system and dependencies updated regularly
5. **Monitoring**: Set up alerts for service downtime and resource exhaustion
