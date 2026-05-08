import time
import asyncio
import httpx
from datetime import datetime

API_BASE = "http://localhost:8000"

async def benchmark_api(endpoint: str, method: str = "GET", payload: dict = None):
    async with httpx.AsyncClient() as client:
        start_time = time.time()
        if method == "GET":
            response = await client.get(f"{API_BASE}{endpoint}")
        else:
            response = await client.post(f"{API_BASE}{endpoint}", json=payload)
        latency = time.time() - start_time
        return latency, response.status_code

async def run_benchmarks():
    print(f"--- LineageIQ Production Benchmark [{datetime.now()}] ---")
    
    # 1. Graph Traversal Benchmark
    latency, status = await benchmark_api("/api/graph/full")
    print(f"Graph Full Fetch: {latency:.4f}s [Status: {status}]")
    
    # 2. Impact Analysis Benchmark
    latency, status = await benchmark_api("/api/impact/analyze?name=orders&type=Table")
    print(f"Impact Analysis: {latency:.4f}s [Status: {status}]")
    
    # 3. AI Report Generation (Sync)
    latency, status = await benchmark_api("/api/ai/report", method="POST", payload={"node": "orders", "node_type": "Table"})
    print(f"AI Report Generation: {latency:.4f}s [Status: {status}]")
    
    # 4. Cache Performance
    latency, status = await benchmark_api("/api/ai/report", method="POST", payload={"node": "orders", "node_type": "Table"})
    print(f"Cached AI Report: {latency:.4f}s [Status: {status}]")

    print("--- Benchmark Complete ---")

if __name__ == "__main__":
    asyncio.run(run_benchmarks())
