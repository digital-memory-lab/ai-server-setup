#!/usr/bin/env python3
"""
Benchmark script for the LLM server (text generation)
Tests throughput, latency, and concurrent request handling
"""

import asyncio
import aiohttp
import time
import json
import statistics
from concurrent.futures import ThreadPoolExecutor
import argparse

class LLMBenchmark:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
        self.results = []
    
    async def single_request(self, session, prompt, max_tokens=50):
        """Make a single API request and measure response time"""
        payload = {
            "model": "./models/qwen2.5-7b-instruct",
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens,
            "temperature": 0.7
        }
        
        start_time = time.time()
        try:
            async with session.post(f"{self.base_url}/v1/chat/completions", 
                                  json=payload) as response:
                result = await response.json()
                end_time = time.time()
                
                if response.status == 200:
                    latency = end_time - start_time
                    usage = result.get("usage", {})
                    completion_tokens = usage.get("completion_tokens", 0)
                    prompt_tokens = usage.get("prompt_tokens", 0)
                    
                    return {
                        "success": True,
                        "latency": latency,
                        "completion_tokens": completion_tokens,
                        "prompt_tokens": prompt_tokens,
                        "tokens_per_second": completion_tokens / latency if latency > 0 else 0
                    }
                else:
                    return {"success": False, "error": result}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def concurrent_benchmark(self, num_requests=10, max_tokens=50):
        """Run concurrent requests to test throughput"""
        prompts = [
            f"Write a short story about a robot learning to {action}."
            for action in ["dance", "paint", "cook", "sing", "garden", "read", "write", "swim", "fly", "dream"]
        ]
        
        connector = aiohttp.TCPConnector(limit=100, limit_per_host=50)
        timeout = aiohttp.ClientTimeout(total=300)
        
        async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
            tasks = []
            start_time = time.time()
            
            for i in range(num_requests):
                prompt = prompts[i % len(prompts)]
                tasks.append(self.single_request(session, prompt, max_tokens))
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            end_time = time.time()
            
            return results, end_time - start_time
    
    def analyze_results(self, results, total_time):
        """Analyze benchmark results"""
        successful = [r for r in results if isinstance(r, dict) and r.get("success")]
        failed = len(results) - len(successful)
        
        if not successful:
            return {"error": "No successful requests"}
        
        latencies = [r["latency"] for r in successful]
        tokens_per_sec = [r["tokens_per_second"] for r in successful]
        completion_tokens = [r["completion_tokens"] for r in successful]
        
        total_tokens = sum(completion_tokens)
        total_throughput = total_tokens / total_time if total_time > 0 else 0
        
        return {
            "total_requests": len(results),
            "successful_requests": len(successful),
            "failed_requests": failed,
            "success_rate": len(successful) / len(results) * 100,
            "total_time": total_time,
            "average_latency": statistics.mean(latencies),
            "median_latency": statistics.median(latencies),
            "p95_latency": statistics.quantiles(latencies, n=20)[18] if len(latencies) >= 20 else max(latencies),
            "p99_latency": statistics.quantiles(latencies, n=100)[98] if len(latencies) >= 100 else max(latencies),
            "min_latency": min(latencies),
            "max_latency": max(latencies),
            "average_tokens_per_second": statistics.mean(tokens_per_sec),
            "total_tokens_generated": total_tokens,
            "overall_throughput": total_throughput,
            "requests_per_second": len(successful) / total_time if total_time > 0 else 0
        }

async def main():
    parser = argparse.ArgumentParser(description='Benchmark LLM server')
    parser.add_argument('--requests', type=int, default=10, help='Number of requests to send')
    parser.add_argument('--tokens', type=int, default=50, help='Max tokens per request')
    parser.add_argument('--url', default='http://localhost:8000', help='Server URL')
    
    args = parser.parse_args()
    
    benchmark = LLMBenchmark(args.url)
    
    print(f"🚀 Starting LLM Benchmark")
    print(f"   Requests: {args.requests}")
    print(f"   Max tokens per request: {args.tokens}")
    print(f"   Server: {args.url}")
    print("-" * 50)
    
    # Run benchmark
    results, total_time = await benchmark.concurrent_benchmark(args.requests, args.tokens)
    stats = benchmark.analyze_results(results, total_time)
    
    # Print results
    print(f"📊 LLM BENCHMARK RESULTS")
    print(f"========================")
    print(f"Total Requests:           {stats['total_requests']}")
    print(f"Successful Requests:      {stats['successful_requests']}")
    print(f"Success Rate:             {stats['success_rate']:.1f}%")
    print(f"Total Time:               {stats['total_time']:.2f}s")
    print(f"Requests/Second:          {stats['requests_per_second']:.2f}")
    print(f"")
    print(f"LATENCY METRICS:")
    print(f"  Average:                {stats['average_latency']:.3f}s")
    print(f"  Median:                 {stats['median_latency']:.3f}s")
    print(f"  P95:                    {stats['p95_latency']:.3f}s")
    print(f"  Min:                    {stats['min_latency']:.3f}s")
    print(f"  Max:                    {stats['max_latency']:.3f}s")
    print(f"")
    print(f"THROUGHPUT METRICS:")
    print(f"  Avg Tokens/Second:      {stats['average_tokens_per_second']:.1f}")
    print(f"  Total Tokens Generated: {stats['total_tokens_generated']}")
    print(f"  Overall Throughput:     {stats['overall_throughput']:.1f} tokens/s")

if __name__ == "__main__":
    asyncio.run(main())