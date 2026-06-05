from __future__ import annotations

from pathlib import Path

from src import ChunkingStrategyComparator


FILES = [
    "chinh_sach_san_pham.md",
    "chinhsachbaomat.md",
    "dieukhoandatcoc.md",
]

PRESERVES_CONTEXT = {
    "chinh_sach_san_pham.md": {
        "fixed_size": "Có, file ngắn nên ít bị cắt mất ý",
        "by_sentences": "Có, giữ ranh giới câu tốt",
        "recursive": "Có, giữ đoạn tương đối tự nhiên",
    },
    "chinhsachbaomat.md": {
        "fixed_size": "Trung bình, có thể cắt giữa ý",
        "by_sentences": "Có, giữ câu tốt hơn fixed-size",
        "recursive": "Có, chunk nhỏ và dễ đọc hơn",
    },
    "dieukhoandatcoc.md": {
        "fixed_size": "Trung bình, dễ cắt giữa điều khoản",
        "by_sentences": "Có, giữ câu tốt",
        "recursive": "Tốt, phù hợp tài liệu có điều khoản đánh số",
    },
}

def main() -> None:
    comparator = ChunkingStrategyComparator()

    print("| Tài liệu | Strategy | Chunk Count | Avg Length | Preserves Context? |")
    print("|-----------|----------|-------------|------------|-------------------|")

    for file_name in FILES:
        text = Path("data", file_name).read_text(encoding="utf-8")
        result = comparator.compare(text, chunk_size=500)

        for strategy, stats in result.items():
            preserves_context = PRESERVES_CONTEXT[file_name][strategy]
            print(
                f"| `{file_name}` | {strategy} | "
                f"{stats['count']} | {stats['avg_length']:.1f} | "
                f"{preserves_context} |"
            )


if __name__ == "__main__":
    main()
