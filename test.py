from __future__ import annotations

from run_strategy_benchmark import STRATEGIES, run_strategy


def main() -> None:
    print("=== Strategy Benchmark ===")
    print("Data: data/*.md VinFast policy documents")
    print("Queries: data/benchmark.md")
    print("Embedding: _mock_embed\n")

    results = [run_strategy(name, chunker) for name, chunker in STRATEGIES]

    print("SUMMARY")
    print("-" * 78)
    print(f"{'Strategy':30} {'Chunks':>8} {'Avg length':>12} {'Top-3 relevant':>16}")
    print("-" * 78)
    for result in results:
        top3 = f"{result['top3_relevant']} / 5"
        print(
            f"{result['name']:30} "
            f"{result['chunk_count']:>8} "
            f"{result['avg_length']:>12.1f} "
            f"{top3:>16}"
        )

    print("\nDETAILS")
    for result in results:
        print("\n" + "=" * 78)
        print(result["name"])
        print("=" * 78)
        for row in result["rows"]:
            print(
                f"{row['id']}: source={row['source']} | "
                f"score={row['score']:.4f} | "
                f"top3_relevant={row['relevant']}"
            )
            print(f"    preview: {row['preview']}")


if __name__ == "__main__":
    main()
