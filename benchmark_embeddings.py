#!/usr/bin/env python3
"""
Benchmark script for the Embedding server
Tests throughput, latency, and concurrent request handling
"""

import asyncio
import aiohttp
import time
import json
import statistics
import argparse

class EmbeddingBenchmark:
    def __init__(self, base_url="http://localhost:8001"):
        self.base_url = base_url
        self.results = []
    
    async def single_request(self, session, text):
        """Make a single embedding API request and measure response time"""
        payload = {
            "input": text,
            "model": "bge-base-en-v1.5"
        }
        
        start_time = time.time()
        try:
            async with session.post(f"{self.base_url}/v1/embeddings", 
                                  json=payload) as response:
                result = await response.json()
                end_time = time.time()
                
                if response.status == 200:
                    latency = end_time - start_time
                    embedding_dim = len(result["data"][0]["embedding"]) if result.get("data") else 0
                    
                    return {
                        "success": True,
                        "latency": latency,
                        "text_length": len(text),
                        "embedding_dimension": embedding_dim,
                        "chars_per_second": len(text) / latency if latency > 0 else 0
                    }
                else:
                    return {"success": False, "error": result}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def concurrent_benchmark(self, num_requests=20):
        """Run concurrent requests to test throughput"""
        test_texts = [
            "The quick brown fox jumps over the lazy dog.",
            "Machine learning is transforming how we process information.",
            "Embeddings capture semantic meaning in high-dimensional vectors.",
            "Natural language processing enables computers to understand text.",
            "Deep learning models can learn complex patterns from data.",
            "Artificial intelligence is revolutionizing many industries.",
            "Vector databases enable efficient similarity search at scale.",
            "Transformers have become the backbone of modern NLP.",
            "Semantic search provides more relevant results than keyword matching.",
            "Large language models demonstrate emergent capabilities.",
            "Computer vision applications are expanding rapidly across sectors.",
            "Reinforcement learning agents can master complex strategic games.",
            "Neural networks approximate complex mathematical functions efficiently.",
            "Data preprocessing is crucial for machine learning model performance.",
            "Feature engineering remains important despite automated approaches.",
            "Cross-validation helps prevent overfitting in predictive models.",
            "Ensemble methods often outperform single model approaches.",
            "Hyperparameter tuning significantly impacts model effectiveness.",
            "Interpretable AI helps build trust in automated decision systems.",
            "Edge computing brings AI capabilities closer to data sources."
        ]
        
        connector = aiohttp.TCPConnector(limit=100, limit_per_host=50)
        timeout = aiohttp.ClientTimeout(total=120)
        
        async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
            tasks = []
            start_time = time.time()
            
            for i in range(num_requests):
                text = test_texts[i % len(test_texts)]
                tasks.append(self.single_request(session, text))
            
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
        chars_per_sec = [r["chars_per_second"] for r in successful]
        text_lengths = [r["text_length"] for r in successful]
        
        total_chars = sum(text_lengths)
        total_throughput = total_chars / total_time if total_time > 0 else 0
        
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
            "average_chars_per_second": statistics.mean(chars_per_sec),
            "total_characters_processed": total_chars,
            "overall_throughput": total_throughput,
            "requests_per_second": len(successful) / total_time if total_time > 0 else 0,
            "embedding_dimension": successful[0]["embedding_dimension"] if successful else 0
        }

async def main():
    parser = argparse.ArgumentParser(description='Benchmark Embedding server')
    parser.add_argument('--requests', type=int, default=20, help='Number of requests to send')
    parser.add_argument('--url', default='http://localhost:8001', help='Server URL')
    
    args = parser.parse_args()
    
    benchmark = EmbeddingBenchmark(args.url)
    
    print(f"🚀 Starting Embedding Benchmark")
    print(f"   Requests: {args.requests}")
    print(f"   Server: {args.url}")
    print("-" * 50)
    
    # Run benchmark
    results, total_time = await benchmark.concurrent_benchmark(args.requests)
    stats = benchmark.analyze_results(results, total_time)
    
    # Print results
    print(f"📊 EMBEDDING BENCHMARK RESULTS")
    print(f"==============================")
    print(f"Total Requests:           {stats['total_requests']}")
    print(f"Successful Requests:      {stats['successful_requests']}")
    print(f"Success Rate:             {stats['success_rate']:.1f}%")
    print(f"Total Time:               {stats['total_time']:.2f}s")
    print(f"Requests/Second:          {stats['requests_per_second']:.2f}")
    print(f"Embedding Dimension:      {stats['embedding_dimension']}")
    print(f"")
    print(f"LATENCY METRICS:")
    print(f"  Average:                {stats['average_latency']:.3f}s")
    print(f"  Median:                 {stats['median_latency']:.3f}s")
    print(f"  P95:                    {stats['p95_latency']:.3f}s")
    print(f"  Min:                    {stats['min_latency']:.3f}s")
    print(f"  Max:                    {stats['max_latency']:.3f}s")
    print(f"")
    print(f"THROUGHPUT METRICS:")
    print(f"  Avg Chars/Second:       {stats['average_chars_per_second']:.1f}")
    print(f"  Total Chars Processed:  {stats['total_characters_processed']}")
    print(f"  Overall Throughput:     {stats['overall_throughput']:.1f} chars/s")

if __name__ == "__main__":
    asyncio.run(main())