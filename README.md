# Hetzner GEX44 GPU Server Setup Plan for Open Access LLMs

## Server Hardware Specifications

**Hetzner GEX44 Dedicated Server**
- **CPU**: Intel Core i5-13500 (13th gen "Raptor Lake")
  - 14 physical cores (6 performance + 8 efficiency cores)
  - 20 logical cores with Hyper-Threading
  - Base: 2.4GHz, Max: 4.8GHz
  - Intel-VT virtualization support
- **RAM**: 64GB DDR4 (62GB available)
- **Storage**: 2x 1.92TB Gen3 NVMe SSDs (Datacenter Edition) - 1.7TB available in RAID
- **GPU**: NVIDIA RTX 4000 SFF Ada Generation
  - 20GB GDDR6 ECC memory
  - Ada Lovelace architecture
  - 70W TDP (power efficient)
  - 280 GB/s memory bandwidth
- **OS**: Ubuntu 24.04.2 LTS (Noble)

## Current System Status

**Installed Software**:
- Python 3.12.3
- pip3 (recently installed)
- Build tools and development environment

**Missing Components**:
- NVIDIA drivers (not installed)
- CUDA toolkit (not installed)
- GPU compute environment

**Available NVIDIA Driver Versions**:
- Latest: nvidia-driver-575 (recommended)
- Server options: nvidia-driver-575-server
- CUDA toolkit: version 12.0 available

## LLM Model Recommendations for RTX 4000 Ada (20GB VRAM)

### Optimal Model Categories

**Small Models (3-8B parameters)**:
- **Llama 3.2 8B**: ~4-5GB VRAM (4-bit quantized)
- **Mistral 7B**: ~3.4GB VRAM (4-bit quantized)
- **Qwen 2.5 7B**: ~3.5GB VRAM (4-bit quantized)

**Medium Models (13-20B parameters)**:
- **Llama 3.1/3.2 13B**: ~7-8GB VRAM (4-bit quantized)
- **Qwen 2.5 14B**: ~8-9GB VRAM (4-bit quantized)

**Large Models (30+ parameters)**:
- **Qwen 2.5 32B**: ~16-17GB VRAM (IQ4_XS quantization)
  - Performance: ~16.93 tokens/second
  - Excellent quality/performance balance
- **Llama 3.1 30B**: ~18-19GB VRAM (4-bit quantized)

### Performance Expectations

- **Power Efficiency**: 70W TDP makes it ideal for 24/7 operation
- **Memory Bandwidth**: Lower than consumer GPUs (280 GB/s vs 3090's 936 GB/s)
- **Token Generation**: ~50% of 3090 speed but excellent power efficiency
- **Concurrent Users**: 1-5 users simultaneously for 8B models, 1-2 for 32B models

## Setup Implementation Plan

### Phase 1: System Preparation

1. **Install NVIDIA Drivers**
   ```bash
   sudo apt update
   sudo apt install nvidia-driver-575
   sudo reboot
   ```

2. **Install CUDA Toolkit**
   ```bash
   sudo apt install nvidia-cuda-toolkit
   ```

3. **Verify GPU Setup**
   ```bash
   nvidia-smi
   nvcc --version
   ```

### Phase 2: vLLM Installation

1. **Create Virtual Environment**
   ```bash
   python3 -m venv vllm-env
   source vllm-env/bin/activate
   pip install --upgrade pip
   ```

2. **Install vLLM (CUDA 12.1 default)**
   ```bash
   pip install vllm
   ```

3. **Alternative: Install with specific CUDA version**
   ```bash
   # For CUDA 11.8 if needed
   export VLLM_VERSION=0.4.0
   export PYTHON_VERSION=310
   pip install https://github.com/vllm-project/vllm/releases/download/v${VLLM_VERSION}/vllm-${VLLM_VERSION}+cu118-cp${PYTHON_VERSION}-cp${PYTHON_VERSION}-manylinux1_x86_64.whl --extra-index-url https://download.pytorch.org/whl/cu118
   ```

### Phase 3: Model Deployment

1. **Download Recommended Model** (Qwen 2.5 32B)
   ```bash
   # Using Hugging Face
   pip install huggingface-hub
   huggingface-cli download Qwen/Qwen2.5-32B-Instruct-GGUF --local-dir ./models/qwen2.5-32b
   ```

2. **Start vLLM Server**
   ```bash
   python -m vllm.entrypoints.openai.api_server \
     --model Qwen/Qwen2.5-32B-Instruct \
     --gpu-memory-utilization 0.9 \
     --max-model-len 8192 \
     --host 0.0.0.0 \
     --port 8000
   ```

### Phase 4: Configuration & Optimization

1. **Memory Optimization**
   - Set `--gpu-memory-utilization 0.9` for maximum VRAM usage
   - Use `--quantization awq` or `--quantization gptq` for larger models
   - Enable `--enable-prefix-caching` for improved performance

2. **Network Configuration**
   - Configure firewall for port 8000 (or chosen port)
   - Set up reverse proxy (nginx) for production
   - Configure SSL/TLS certificates for secure access

3. **Monitoring Setup**
   ```bash
   # Install monitoring tools
   pip install nvidia-ml-py3 psutil
   ```

## Hardware Constraints & Considerations

### Memory Limitations
- **Total VRAM**: 20GB (theoretical maximum model size ~18GB with quantization)
- **System RAM**: 62GB (sufficient for large model loading and preprocessing)
- **Context Length**: Limited by VRAM; recommend 4K-8K tokens for 32B models

### Performance Characteristics
- **Inference Speed**: 15-20 tokens/second for 32B models
- **Concurrent Users**: 1-2 for large models, 3-5 for smaller models
- **Startup Time**: 2-5 minutes for large model loading

### Power & Thermal
- **Power Draw**: 70W GPU + ~100W system = ~170W total
- **Cooling**: Adequate in datacenter environment
- **24/7 Operation**: Designed for continuous operation

## Alternative Serving Frameworks

### Ollama (Simpler Alternative)
```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama serve
ollama run qwen2.5:32b
```

### Text Generation Inference (TGI)
```bash
docker run --gpus all --shm-size 1g -p 8080:80 \
  -v $PWD/data:/data ghcr.io/huggingface/text-generation-inference:latest \
  --model-id Qwen/Qwen2.5-32B-Instruct
```

## Security Considerations

1. **Network Access**: Restrict to necessary IP ranges
2. **Authentication**: Implement API key authentication
3. **Rate Limiting**: Prevent abuse and resource exhaustion
4. **Model Safety**: Use content filtering for public access
5. **Updates**: Regular security updates for OS and dependencies

## Estimated Costs & ROI

**Operating Costs**:
- Power: ~170W * 24h * 30d * $0.10/kWh = ~$12.24/month
- Very efficient compared to higher-end GPUs

**Performance Comparison**:
- Significantly more power-efficient than RTX 4090/3090
- Suitable for production workloads requiring moderate throughput
- Excellent for development, research, and small-scale deployments

## Maintenance Commands

```bash
# Check GPU status
nvidia-smi

# Monitor GPU memory usage
watch -n 1 nvidia-smi

# Check vLLM server status
curl http://localhost:8000/v1/models

# Update system
sudo apt update && sudo apt upgrade

# Backup model configurations
tar -czf models-backup.tar.gz ./models/
```

## Troubleshooting

**Common Issues**:
1. **Out of Memory**: Reduce model size or context length
2. **Slow Performance**: Check GPU utilization with `nvidia-smi`
3. **Network Issues**: Verify firewall and port configuration
4. **Model Loading Errors**: Ensure sufficient disk space and correct model format

This setup provides an excellent balance of performance, efficiency, and cost for serving open-source LLMs in a production environment.