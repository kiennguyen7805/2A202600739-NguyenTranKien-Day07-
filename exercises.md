# Day 7 — Exercises
## Data Foundations: Embedding & Vector Store | Lab Worksheet

---

## Part 1 — Warm-up (Cá nhân)

### Exercise 1.1 — Cosine Similarity in Plain Language

**High cosine similarity nghĩa là gì?**

High cosine similarity nghĩa là hai câu/đoạn văn sau khi được chuyển thành vector embedding thì có hướng gần nhau trong không gian vector. Điều này cho thấy hai văn bản có nội dung hoặc ý nghĩa tương đồng cao.

**Ví dụ HIGH similarity:**

- Sentence A: Python là một ngôn ngữ lập trình.
- Sentence B: Python được dùng để viết phần mềm.
- Tại sao tương đồng: Cả hai câu đều nói về Python trong ngữ cảnh lập trình và phát triển phần mềm.

**Ví dụ LOW similarity:**

- Sentence A: Python là một ngôn ngữ lập trình.
- Sentence B: Hôm nay trời nắng đẹp.
- Tại sao khác: Một câu nói về lập trình, câu còn lại nói về thời tiết nên nội dung gần như không liên quan.

**Tại sao cosine similarity được ưu tiên hơn Euclidean distance cho text embeddings?**

Cosine similarity được ưu tiên hơn Euclidean distance vì nó tập trung vào hướng của vector thay vì khoảng cách tuyệt đối giữa hai vector. Với text embeddings, hướng của vector thường phản ánh ý nghĩa/ngữ nghĩa của văn bản tốt hơn độ lớn của vector.

---

### Exercise 1.2 — Chunking Math

**Document 10,000 ký tự, `chunk_size=500`, `overlap=50`. Bao nhiêu chunks?**

```text
num_chunks = ceil((doc_length - overlap) / (chunk_size - overlap))
num_chunks = ceil((10000 - 50) / (500 - 50))
num_chunks = ceil(9950 / 450)
num_chunks = ceil(22.11)
num_chunks = 23
```

**Đáp án:** 23 chunks.

**Nếu overlap tăng lên 100, chunk count thay đổi thế nào? Tại sao muốn overlap nhiều hơn?**

```text
num_chunks = ceil((10000 - 100) / (500 - 100))
num_chunks = ceil(9900 / 400)
num_chunks = ceil(24.75)
num_chunks = 25
```

Nếu overlap tăng lên 100, số chunks tăng từ 23 lên 25. Overlap nhiều hơn giúp giữ thêm ngữ cảnh giữa các chunk liền kề, nhưng cũng làm tăng số chunk cần lưu và tìm kiếm.

---

## Part 2 — Core Coding (Cá nhân)

Đã hoàn thành TODO trong:

- `src/chunking.py`
- `src/store.py`
- `src/agent.py`

Các phần đã implement:

- `SentenceChunker` — split on sentence boundaries, group into chunks
- `RecursiveChunker` — try separators in order, recurse on oversized pieces
- `compute_similarity` — cosine similarity formula with zero-magnitude guard
- `ChunkingStrategyComparator` — call built-in chunkers and compute stats
- `EmbeddingStore.__init__` — initialize in-memory store, optional Chroma fallback
- `EmbeddingStore.add_documents` — embed and store each document
- `EmbeddingStore.search` — embed query, rank by dot product
- `EmbeddingStore.get_collection_size` — return count
- `EmbeddingStore.search_with_filter` — filter by metadata, then search
- `EmbeddingStore.delete_document` — remove chunks for a `doc_id`
- `KnowledgeBaseAgent.answer` — retrieve context, build prompt, call LLM function

**Test result:**

```text
Ran 42 tests in 0.047s

OK
```

**Số tests pass:** 42 / 42

---

## Part 3 — So Sánh Retrieval Strategy (Nhóm)

### Exercise 3.0 — Chuẩn Bị Tài Liệu

**Domain:** Chính sách VinFast trên vinfastauto.com

Nhóm chọn domain chính sách VinFast vì các tài liệu có cấu trúc rõ ràng, nhiều điều khoản cụ thể và phù hợp để thử nghiệm retrieval. Đây cũng là use case thực tế: người dùng thường hỏi về đặt cọc, đổi trả, vận chuyển, thuê pin và bảo mật thanh toán.

### Data Inventory

| # | Tên tài liệu | Nguồn | Số ký tự | Metadata đã gán |
|---|--------------|-------|----------|-----------------|
| 1 | `baomatcanhan.md` | vinfastauto.com | 34,505 | `category=privacy`, `language=vi`, `source=vinfastauto.com` |
| 2 | `chinhsachthuepin.md` | vinfastauto.com | 19,422 | `category=battery_rental`, `language=vi`, `source=vinfastauto.com` |
| 3 | `dieukiensudung.md` | vinfastauto.com | 7,284 | `category=cookies`, `language=vi`, `source=vinfastauto.com` |
| 4 | `dieukhoandatcoc.md` | vinfastauto.com | 6,626 | `category=deposit`, `language=vi`, `source=vinfastauto.com` |
| 5 | `dieukhoan.md` | vinfastauto.com | 6,419 | `category=terms`, `language=vi`, `source=vinfastauto.com` |
| 6 | `chinhsachbaomat.md` | vinfastauto.com | 3,551 | `category=security`, `language=vi`, `source=vinfastauto.com` |
| 7 | `chinh_sach_san_pham.md` | vinfastauto.com | ~850 | `category=product_policy`, `language=vi`, `source=vinfastauto.com` |

### Metadata Schema

| Trường metadata | Kiểu | Ví dụ giá trị | Tại sao hữu ích cho retrieval? |
|----------------|------|---------------|-------------------------------|
| `category` | string | `deposit`, `security`, `battery_rental` | Filter trước khi search để tránh retrieve nhầm sang file không liên quan. |
| `chunk_strategy` | string | `fixed_size`, `by_article`, `by_section` | Ghi lại strategy đã dùng để debug và so sánh. |
| `source` | string | `vinfastauto.com` | Giúp truy vết nguồn tài liệu. |
| `language` | string | `vi` | Hữu ích nếu sau này dataset có nhiều ngôn ngữ. |

---

### Exercise 3.1 — Thiết Kế Retrieval Strategy

**Strategy cá nhân:** `FixedSizeChunker(chunk_size=500, overlap=50)`

Strategy này cắt văn bản thành các đoạn có độ dài cố định khoảng 500 ký tự, đồng thời giữ lại 50 ký tự overlap giữa hai chunk liền kề. Tôi chọn strategy này làm baseline vì đơn giản, dễ kiểm soát và dễ so sánh với các strategy khác.

### Baseline Analysis

Chạy `ChunkingStrategyComparator().compare()` trên 3 tài liệu:

| Tài liệu | Strategy | Chunk Count | Avg Length | Preserves Context? |
|-----------|----------|-------------|------------|-------------------|
| `chinh_sach_san_pham.md` | FixedSizeChunker (`fixed_size`) | 2 | 425.0 | Có, file ngắn nên ít bị cắt mất ý |
| `chinhsachbaomat.md` | FixedSizeChunker (`fixed_size`) | 7 | 458.3 | Trung bình, có thể cắt giữa ý |
| `dieukhoandatcoc.md` | FixedSizeChunker (`fixed_size`) | 12 | 470.8 | Trung bình, dễ cắt giữa điều khoản |

### So sánh trong nhóm

| Thành viên | Strategy | Retrieval Score | Điểm mạnh | Điểm yếu |
|-----------|----------|-----------------|-----------|----------|
| Vũ Thành Vinh | ArticleChunker | 3/10 | Tách tốt với tài liệu có cấu trúc điều/mục; Q5 trả về đúng chunk bảo mật thẻ ở TOP 1, Q4 có chunk đúng ở TOP 3 | Không dùng metadata filter và local `all-MiniLM-L6-v2` chưa ổn với benchmark tiếng Việt; Q1-Q3 retrieve lệch nội dung, Q4 chưa đưa đáp án đúng lên TOP 1 |
| Nguyễn Trần Kiên | FixedSizeChunker (`chunk_size=500`, `overlap=50`) | 8/10 | Đơn giản, chạy ổn, 4/5 query có relevant chunk trong top-3 | Có thể cắt giữa điều khoản, query thay pin SOH dưới 70% chưa retrieve đúng |
| Đoàn Công Phú | SentenceChunker | 9/10 | OpenAI embedding + metadata filter cho thấy top-3 retrieve đúng nguồn ở 5/5 câu hỏi | Q1 có chunk trả lời chính xác ở TOP 2; Q5 cần ghép nhiều chunk |
| Hoàng Đức Dũng | RecursiveChunker | 2/10 | Tách đoạn và câu chuẩn, giữ nguyên ý | Chunk size dao động nhiều |
| Đinh Văn Anh Khôi | FixedSizeChunker tuned (300, 100) | 8/10 | Giảm rách context nhờ overlap 100; chunk nhỏ cô đọng | Số lượng chunk nhiều, dễ bị nhiễu do lặp từ |

**Strategy tốt nhất:** `SentenceChunker` của Đoàn Công Phú, vì đạt Retrieval Score cao nhất (9/10), kết hợp OpenAI embedding và metadata filter nên top-3 retrieve đúng nguồn ở 5/5 query.

---

### Exercise 3.2 — Chuẩn Bị Benchmark Queries

5 benchmark queries được lấy từ `data/benchmark.md`.

| # | Query | Gold Answer | Chunk nào chứa thông tin? |
|---|-------|-------------|--------------------------|
| 1 | Nếu khách hàng không đến ký hợp đồng mua bán đúng hạn, tiền đặt cọc sẽ được xử lý như thế nào? | Tiền đặt cọc thuộc về VinFast, và VinFast có toàn quyền quyết định việc xử lý tiền đó. | Điều 5.2 — `dieukhoandatcoc.md` |
| 2 | Tôi có thể đổi hoặc trả xe sau khi mua không? | Không. Sản phẩm không áp dụng đổi, trả. Sản phẩm được bảo hành tại hệ thống Showroom và Xưởng dịch vụ của Đại lý phân phối chính hãng VinFast. | Đoạn đầu — `chinh_sach_san_pham.md` |
| 3 | VinFast có giao xe trực tiếp đến nhà tôi không? | Không. Sản phẩm được phân phối qua hệ thống Showroom chính hãng; VinFast không áp dụng vận chuyển trực tiếp đến khách hàng mua qua website. | Toàn bộ nội dung — `chinh_sach_san_pham.md` |
| 4 | Khách hàng có quyền yêu cầu thay pin khi nào? | Khi dung lượng pin tối đa (SOH) xuống dưới 70%. Việc thay pin phải được thực hiện tại showroom hoặc xưởng dịch vụ chính hãng. | Điều 2.1 — `chinhsachthuepin.md` |
| 5 | Thông tin thẻ thanh toán của khách hàng có được lưu trên hệ thống Vinfastauto.com không? | Không. Vinfastauto.com không trực tiếp lưu trữ thông tin thẻ khách hàng; đối tác cổng thanh toán lưu trữ và bảo mật. | Mục 2 — `chinhsachbaomat.md` |

---

### Exercise 3.3 — Cosine Similarity Predictions

| Pair | Sentence A | Sentence B | Dự đoán | Actual Score | Đúng? |
|------|-----------|-----------|---------|--------------|-------|
| 1 | Python là một ngôn ngữ lập trình. | Python được dùng để viết phần mềm. | high | 0.1036 | Có |
| 2 | Vector database lưu trữ embeddings để tìm kiếm tương đồng. | Embedding store giúp truy xuất các đoạn văn bản tương tự. | high | 0.0696 | Có |
| 3 | Hôm nay trời nắng đẹp. | Machine learning học pattern từ dữ liệu. | low | -0.0411 | Có |
| 4 | Chó là loài vật nuôi trung thành. | Một chú chó là thú cưng thân thiết. | high | 0.1089 | Có |
| 5 | Tôi nấu cơm cho bữa tối. | Công ty phát hành một vector database mới. | low | -0.0526 | Có |

Kết quả hơi bất ngờ là các cặp high similarity chỉ có score dương nhẹ, không cao rõ rệt. Điều này cho thấy `_mock_embed` trong lab chủ yếu dùng để test code ổn định, chưa phản ánh ngữ nghĩa mạnh như embedding model thật.

---

### Exercise 3.4 — Chạy Benchmark & So Sánh Trong Nhóm

Strategy cá nhân: `FixedSizeChunker(chunk_size=500, overlap=50)`.

| # | Query | Top-1 Retrieved Chunk (tóm tắt) | Score | Relevant? |
|---|-------|--------------------------------|-------|-----------|
| 1 | Nếu khách hàng không đến ký hợp đồng mua bán đúng hạn, tiền đặt cọc sẽ được xử lý như thế nào? | `dieukhoandatcoc.md` — điều kiện và điều khoản đặt cọc mua xe | 0.1695 | Có |
| 2 | Tôi có thể đổi hoặc trả xe sau khi mua không? | `chinh_sach_san_pham.md` — đoạn chính sách đổi trả/bảo hành | 0.0464 | Có |
| 3 | VinFast có giao xe trực tiếp đến nhà tôi không? | `chinh_sach_san_pham.md` — chính sách đổi trả và vận chuyển sản phẩm | -0.0356 | Có |
| 4 | Khách hàng có quyền yêu cầu thay pin khi nào? | `chinhsachthuepin.md` — chunk retrieve nói về hoàn trả/thu hồi pin, chưa đúng điều SOH dưới 70% | 0.2306 | Không |
| 5 | Thông tin thẻ thanh toán của khách hàng có được lưu trên hệ thống Vinfastauto.com không? | `chinhsachbaomat.md` — chính sách bảo mật thanh toán | 0.1216 | Có |

**Kết quả:** 4 / 5 queries trả về relevant chunk trong top-3.

---

### Exercise 3.5 — Failure Analysis

**Failure case:** Query 4 — “Khách hàng có quyền yêu cầu thay pin khi nào?”

**Kỳ vọng:** Retrieve đúng Điều 2.1 trong `chinhsachthuepin.md`, nói rằng khách hàng có quyền yêu cầu sửa chữa/thay thế pin khi dung lượng pin tối đa (SOH) dưới 70%.

**Kết quả thực tế:** FixedSizeChunker retrieve một chunk khác trong cùng file `chinhsachthuepin.md`, liên quan đến hoàn trả/thu hồi pin chứ chưa đúng đoạn SOH dưới 70%.

**Nguyên nhân:** FixedSizeChunker cắt theo số ký tự nên có thể cắt giữa điều khoản hoặc làm ranking bị nhiễu. Ngoài ra `_mock_embed` không hiểu tốt ngữ nghĩa tiếng Việt như embedding model thật.

**Cải thiện:** Dùng metadata filter kết hợp chunking theo điều khoản/heading, hoặc dùng embedding thật như OpenAI embedding để cải thiện semantic matching.

---

## Submission Checklist

- [x] All tests pass: `42 / 42`
- [x] `src/` updated
- [x] Report completed: `report/REPORT.md`
