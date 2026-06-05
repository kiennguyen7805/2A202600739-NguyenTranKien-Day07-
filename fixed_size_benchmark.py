from __future__ import annotations

from pathlib import Path

from src import Document, EmbeddingStore, FixedSizeChunker, _mock_embed


DATA_FILES = {
    "dieukhoandatcoc.md": "deposit",
    "chinh_sach_san_pham.md": "product_policy",
    "chinhsachthuepin.md": "battery_rental",
    "chinhsachbaomat.md": "security",
}

QUERIES = [
    {
        "id": "Q1",
        "query": "Nếu khách hàng không đến ký hợp đồng mua bán đúng hạn, tiền đặt cọc sẽ được xử lý như thế nào?",
        "gold_answer": "Tiền đặt cọc thuộc về VinFast, và VinFast có toàn quyền quyết định việc xử lý tiền đó.",
        "filter": {"category": "deposit"},
        "needles": ["5.2", "Tiền Đặt Cọc thuộc về VinFast"],
    },
    {
        "id": "Q2",
        "query": "Tôi có thể đổi hoặc trả xe sau khi mua không?",
        "gold_answer": "Không. Sản phẩm không áp dụng đổi, trả.",
        "filter": {"category": "product_policy"},
        "needles": ["không áp dụng đổi, trả"],
    },
    {
        "id": "Q3",
        "query": "VinFast có giao xe trực tiếp đến nhà tôi không?",
        "gold_answer": "Không. VinFast không áp dụng chính sách vận chuyển trực tiếp tới khách hàng mua qua vinfastauto.com.",
        "filter": {"category": "product_policy"},
        "needles": ["không áp dụng chính sách vận chuyển trực tiếp"],
    },
    {
        "id": "Q4",
        "query": "Khách hàng thuê pin VinFast được quyền yêu cầu thay pin khi nào?",
        "gold_answer": "Khi dung lượng pin tối đa (SOH) dưới 70%.",
        "filter": {"category": "battery_rental"},
        "needles": ["SOH", "dưới 70%"],
    },
    {
        "id": "Q5",
        "query": "Vinfastauto.com có lưu trữ thông tin thẻ ngân hàng của tôi không?",
        "gold_answer": "Không. Vinfastauto.com không trực tiếp lưu trữ thông tin thẻ khách hàng.",
        "filter": {"category": "security"},
        "needles": ["không trực tiếp lưu trữ thông tin thẻ", "không được lưu trên hệ thống"],
    },
]


def is_relevant(text: str, needles: list[str]) -> bool:
    lowered = text.lower()
    return any(needle.lower() in lowered for needle in needles)


def build_store() -> EmbeddingStore:
    chunker = FixedSizeChunker(chunk_size=500, overlap=50)
    store = EmbeddingStore(collection_name="fixed_size_benchmark", embedding_fn=_mock_embed)
    documents: list[Document] = []

    for file_name, category in DATA_FILES.items():
        text = Path("data", file_name).read_text(encoding="utf-8")
        chunks = chunker.chunk(text)

        for index, chunk in enumerate(chunks, start=1):
            documents.append(
                Document(
                    id=f"{file_name}-{index}",
                    content=chunk,
                    metadata={
                        "doc_id": file_name,
                        "source": file_name,
                        "category": category,
                        "language": "vi",
                        "chunk_strategy": "fixed_size",
                        "chunk_size": 500,
                        "overlap": 50,
                    },
                )
            )

    store.add_documents(documents)
    return store


def main() -> None:
    store = build_store()
    relevant_count = 0

    print("FixedSizeChunker benchmark")
    print("chunk_size=500, overlap=50")
    print(f"Total chunks: {store.get_collection_size()}\n")

    print("| # | Query | Top-1 Retrieved Chunk (tóm tắt) | Score | Relevant? |")
    print("|---|-------|--------------------------------|-------|-----------|")

    for item in QUERIES:
        results = store.search_with_filter(item["query"], top_k=3, metadata_filter=item["filter"])
        top_result = results[0]
        relevant = any(is_relevant(result["content"], item["needles"]) for result in results)
        relevant_count += int(relevant)
        preview = " ".join(top_result["content"].split())[:120].replace("|", "\\|")

        print(
            f"| {item['id']} | {item['query']} | "
            f"`{top_result['metadata']['source']}` - {preview} | "
            f"{top_result['score']:.4f} | {'Có' if relevant else 'Không'} |"
        )

    print(f"\nBao nhiêu queries trả về chunk relevant trong top-3? {relevant_count} / 5")


if __name__ == "__main__":
    main()
