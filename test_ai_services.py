#!/usr/bin/env python3
"""
AI Services Test Client
Tests all three endpoints: health, chat completions, and embeddings
Copy this file to your laptop and run: python test_ai_services.py
"""

import json
import time
import requests
from openai import OpenAI

# Configuration
BASE_URL = "https://vl.jamesalvarez.co.uk"
API_KEY = "hGPDZFR1hPCx-N009-h_zsZnG3hWxZFzpGXEPaI-YMY"

def test_health_endpoint():
    """Test the basic health endpoint (no auth required)"""
    print("🏥 Testing Health Endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/", timeout=10)
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.text}")
        if response.status_code == 200:
            print("   ✅ Health endpoint working!")
        else:
            print("   ❌ Health endpoint failed!")
        print()
        return response.status_code == 200
    except Exception as e:
        print(f"   ❌ Health endpoint error: {e}")
        print()
        return False

def test_llm_service():
    """Test the LLM chat completions endpoint"""
    print("🤖 Testing LLM Service (Text Generation)...")
    try:
        client = OpenAI(
            api_key=API_KEY,
            base_url=f"{BASE_URL}/v1"
        )
        
        start_time = time.time()
        response = client.chat.completions.create(
            model="./models/qwen2.5-7b-instruct",
            messages=[
                {"role": "user", "content": "Write a haiku about artificial intelligence."}
            ],
            max_tokens=50,
            temperature=0.7
        )
        end_time = time.time()
        
        print(f"   Status: Success")
        print(f"   Model: {response.model}")
        print(f"   Tokens: {response.usage.completion_tokens} generated, {response.usage.prompt_tokens} prompt")
        print(f"   Time: {end_time - start_time:.2f} seconds")
        print(f"   Speed: {response.usage.completion_tokens / (end_time - start_time):.1f} tokens/sec")
        print(f"   Response: {response.choices[0].message.content}")
        print("   ✅ LLM service working!")
        print()
        return True
    except Exception as e:
        print(f"   ❌ LLM service error: {e}")
        print()
        return False

def test_embedding_service():
    """Test the embedding service endpoint"""
    print("🔢 Testing Embedding Service...")
    try:
        client = OpenAI(
            api_key=API_KEY,
            base_url=f"{BASE_URL}/v1"
        )
        
        test_texts = [
            "Machine learning is transforming technology.",
            "Artificial intelligence enables new possibilities.",
            "Deep learning models process complex patterns."
        ]
        
        start_time = time.time()
        response = client.embeddings.create(
            model="bge-base-en-v1.5",
            input=test_texts
        )
        end_time = time.time()
        
        print(f"   Status: Success")
        print(f"   Model: {response.model}")
        print(f"   Texts processed: {len(test_texts)}")
        print(f"   Embedding dimension: {len(response.data[0].embedding)}")
        print(f"   Time: {end_time - start_time:.2f} seconds")
        print(f"   Speed: {len(test_texts) / (end_time - start_time):.1f} texts/sec")
        print(f"   Tokens used: {response.usage.total_tokens}")
        
        # Show similarity between first two embeddings
        emb1 = response.data[0].embedding
        emb2 = response.data[1].embedding
        
        # Simple cosine similarity
        import math
        dot_product = sum(a * b for a, b in zip(emb1, emb2))
        magnitude1 = math.sqrt(sum(a * a for a in emb1))
        magnitude2 = math.sqrt(sum(b * b for b in emb2))
        similarity = dot_product / (magnitude1 * magnitude2)
        
        print(f"   Similarity (first two texts): {similarity:.3f}")
        print("   ✅ Embedding service working!")
        print()
        return True
    except Exception as e:
        print(f"   ❌ Embedding service error: {e}")
        print()
        return False

def test_service_health_endpoints():
    """Test the authenticated health endpoints"""
    print("🩺 Testing Authenticated Health Endpoints...")
    try:
        headers = {"Authorization": f"Bearer {API_KEY}"}
        
        # Test LLM health
        response1 = requests.get(f"{BASE_URL}/health", headers=headers, timeout=10)
        print(f"   LLM Health: {response1.status_code} - {response1.text}")
        
        # Test Embedding health
        response2 = requests.get(f"{BASE_URL}/embedding-health", headers=headers, timeout=10)
        print(f"   Embedding Health: {response2.status_code} - {response2.text}")
        
        success = response1.status_code == 200 and response2.status_code == 200
        if success:
            print("   ✅ Health endpoints working!")
        else:
            print("   ❌ Some health endpoints failed!")
        print()
        return success
    except Exception as e:
        print(f"   ❌ Health endpoints error: {e}")
        print()
        return False

def benchmark_performance():
    """Run a quick performance benchmark"""
    print("⚡ Quick Performance Benchmark...")
    try:
        client = OpenAI(
            api_key=API_KEY,
            base_url=f"{BASE_URL}/v1"
        )
        
        # LLM benchmark
        print("   LLM Benchmark (3 requests):")
        llm_times = []
        llm_tokens = []
        
        for i in range(3):
            start = time.time()
            response = client.chat.completions.create(
                model="./models/qwen2.5-7b-instruct",
                messages=[{"role": "user", "content": f"Count from 1 to {5 + i*2}."}],
                max_tokens=20
            )
            end = time.time()
            
            duration = end - start
            tokens = response.usage.completion_tokens
            llm_times.append(duration)
            llm_tokens.append(tokens)
            print(f"     Request {i+1}: {tokens} tokens in {duration:.2f}s ({tokens/duration:.1f} tok/s)")
        
        avg_llm_time = sum(llm_times) / len(llm_times)
        avg_llm_tokens = sum(llm_tokens) / len(llm_tokens)
        avg_llm_speed = avg_llm_tokens / avg_llm_time
        
        print(f"   Average LLM: {avg_llm_speed:.1f} tokens/sec")
        
        # Embedding benchmark
        print("   Embedding Benchmark (5 requests):")
        embed_times = []
        
        for i in range(5):
            start = time.time()
            client.embeddings.create(
                model="bge-base-en-v1.5",
                input=f"This is test sentence number {i+1} for benchmarking."
            )
            end = time.time()
            
            duration = end - start
            embed_times.append(duration)
            print(f"     Request {i+1}: {duration:.3f}s")
        
        avg_embed_time = sum(embed_times) / len(embed_times)
        avg_embed_rps = 1 / avg_embed_time
        
        print(f"   Average Embedding: {avg_embed_rps:.1f} requests/sec")
        print("   ✅ Performance benchmark complete!")
        print()
        return True
    except Exception as e:
        print(f"   ❌ Benchmark error: {e}")
        print()
        return False

def main():
    print("🚀 AI Services Test Suite")
    print("=" * 50)
    print(f"Base URL: {BASE_URL}")
    print(f"API Key: {API_KEY[:20]}...{API_KEY[-5:]}")
    print("=" * 50)
    print()
    
    # Run all tests
    results = []
    results.append(("Health Endpoint", test_health_endpoint()))
    results.append(("LLM Service", test_llm_service()))
    results.append(("Embedding Service", test_embedding_service()))
    results.append(("Auth Health Endpoints", test_service_health_endpoints()))
    results.append(("Performance Benchmark", benchmark_performance()))
    
    # Summary
    print("📊 Test Results Summary")
    print("=" * 30)
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:<25} {status}")
        if result:
            passed += 1
    
    print(f"\nPassed: {passed}/{len(results)} tests")
    
    if passed == len(results):
        print("\n🎉 All tests passed! Your AI services are working perfectly.")
        print("\n💡 You can now use these services in your applications:")
        print(f"   Base URL: {BASE_URL}/v1")
        print(f"   API Key: {API_KEY}")
        print("   Models: ./models/qwen2.5-7b-instruct (LLM), bge-base-en-v1.5 (embeddings)")
    else:
        print(f"\n⚠️  {len(results) - passed} test(s) failed. Check the error messages above.")
    
    print("\n" + "=" * 50)

if __name__ == "__main__":
    main()