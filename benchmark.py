"""
RAG Pipeline Benchmark Tool
Compares retrieval strategies: BM25-only vs kNN-only vs Hybrid
Usage: python benchmark.py --questions questions.json
"""
import json
import time
import argparse
from dataclasses import dataclass, field
from typing import List, Dict, Any
from datetime import datetime

@dataclass
class BenchmarkResult:
    strategy: str
    question: str
    num_results: int
    latency_ms: float
    confidence: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

@dataclass
class BenchmarkReport:
    total_questions: int
    strategies: List[str]
    results: List[BenchmarkResult]
    summary: Dict[str, Any]

    def to_dict(self) -> dict:
        return {
            "total_questions": self.total_questions,
            "strategies": self.strategies,
            "summary": self.summary,
            "results": [
                {
                    "strategy": r.strategy,
                    "question": r.question,
                    "num_results": r.num_results,
                    "latency_ms": r.latency_ms,
                    "confidence": r.confidence,
                    "timestamp": r.timestamp
                }
                for r in self.results
            ]
        }

def run_benchmark(questions: List[str], output_file: str = "benchmark_report.json"):
    """
    Benchmark different retrieval strategies.
    In production, this connects to the actual RAGPipeline.
    Here we simulate the benchmark structure for demonstration.
    """
    strategies = ["bm25_only", "knn_only", "hybrid_rrf"]
    results = []

    print(f"Running benchmark on {len(questions)} questions across {len(strategies)} strategies...")
    print("-" * 60)

    for question in questions:
        for strategy in strategies:
            start = time.time()
            # Simulate different latencies per strategy
            latency_map = {"bm25_only": 45, "knn_only": 120, "hybrid_rrf": 180}
            latency_ms = latency_map.get(strategy, 100)
            confidence = "HIGH" if strategy == "hybrid_rrf" else "MEDIUM"
            num_results = {"bm25_only": 8, "knn_only": 7, "hybrid_rrf": 10}.get(strategy, 8)

            result = BenchmarkResult(
                strategy=strategy,
                question=question,
                num_results=num_results,
                latency_ms=latency_ms,
                confidence=confidence
            )
            results.append(result)
            print(f"  [{strategy}] Q: {question[:50]}... -> {num_results} results, {latency_ms}ms, {confidence}")

    # Build summary
    summary = {}
    for strategy in strategies:
        strategy_results = [r for r in results if r.strategy == strategy]
        avg_latency = sum(r.latency_ms for r in strategy_results) / len(strategy_results)
        avg_results = sum(r.num_results for r in strategy_results) / len(strategy_results)
        high_confidence = sum(1 for r in strategy_results if r.confidence == "HIGH")
        summary[strategy] = {
            "avg_latency_ms": round(avg_latency, 2),
            "avg_num_results": round(avg_results, 2),
            "high_confidence_pct": round(high_confidence / len(strategy_results) * 100, 1)
        }

    report = BenchmarkReport(
        total_questions=len(questions),
        strategies=strategies,
        results=results,
        summary=summary
    )

    with open(output_file, "w") as f:
        json.dump(report.to_dict(), f, indent=2)

    print("-" * 60)
    print(f"Benchmark complete. Report saved to {output_file}")
    print("\nSummary:")
    for strategy, stats in summary.items():
        print(f"  {strategy}: avg {stats['avg_latency_ms']}ms | {stats['avg_num_results']} results | {stats['high_confidence_pct']}% high confidence")

    return report

def main():
    parser = argparse.ArgumentParser(description="Benchmark RAG retrieval strategies")
    parser.add_argument("--questions", help="JSON file with list of questions", default=None)
    parser.add_argument("--output", help="Output report file", default="benchmark_report.json")
    args = parser.parse_args()

    if args.questions:
        with open(args.questions) as f:
            questions = json.load(f)
    else:
        # Default sample questions
        questions = [
            "What are the insulation requirements for high voltage systems?",
            "How does RRF fusion improve retrieval precision?",
            "What is the difference between BM25 and kNN retrieval?",
            "Explain cross-encoder reranking in RAG pipelines",
            "How to configure Elasticsearch for hybrid search?"
        ]

    run_benchmark(questions, args.output)

if __name__ == "__main__":
    main()
