# Báo Cáo Lab 7: Embedding & Vector Store

**Họ tên:** Nguyễn Trần Kiên
**Nhóm:** VANFIST
**Ngày:** 05/06/2026

---

## 1. Warm-up (5 điểm)

### Cosine Similarity (Ex 1.1)
> Cosine similarity là cách đo mức độ tương đồng giữa các câu/đoạn văn bằng cách chuyển chúng thành vector embedding, rồi so sánh hướng của các vector đó. Công thức không chỉ dùng tích vô hướng, mà còn chia cho độ dài của hai vector để chuẩn hóa.

**High cosine similarity nghĩa là gì?**
> High cosine similarity nghĩa là hai câu sau khi được chuyển thành vector embedding thì có hướng gần nhau trong không gian vector, tức là hai câu có nội dung hoặc ý nghĩa tương đồng cao.

**Ví dụ HIGH similarity:**
- Sentence A: Python là một ngôn ngữ lập trình.
- Sentence B: Python được dùng để viết phần mềm.
- Tại sao tương đồng: Cả hai câu đều nói về Python trong ngữ cảnh lập trình và phát triển phần mềm.

**Ví dụ LOW similarity:**
- Sentence A: Python là một ngôn ngữ lập trình.
- Sentence B: Hôm nay trời nắng đẹp.
- Tại sao khác: Một câu nói về lập trình, câu còn lại nói về thời tiết nên nội dung gần như không liên quan.

**Tại sao cosine similarity được ưu tiên hơn Euclidean distance cho text embeddings?
**
> Cosine similarity được ưu tiên hơn Euclidean distance vì nó tập trung vào hướng của vector thay vì khoảng cách tuyệt đối giữa hai vector. Với text embeddings, hướng của vector thường phản ánh ý nghĩa/ngữ nghĩa của văn bản tốt hơn độ lớn của vector.

### Chunking Math (Ex 1.2)

**Document 10,000 ký tự, chunk_size=500, overlap=50. Bao nhiêu chunks?**
> *Trình bày phép tính:* `ceil((10000 - 50) / (500 - 50)) = ceil(9950 / 450) = ceil(22.11) = 23`
> *Đáp án:* 23 chunks

**Nếu overlap tăng lên 100, chunk count thay đổi thế nào? Tại sao muốn overlap nhiều hơn?**
> Nếu overlap tăng lên 100, số chunks là `ceil((10000 - 100) / (500 - 100)) = ceil(9900 / 400) = 25`, tức là nhiều hơn. Overlap nhiều hơn giúp giữ thêm ngữ cảnh giữa các chunk liền kề, nhưng cũng làm tăng số chunk cần lưu và tìm kiếm.

---

## 2. Document Selection — Nhóm (10 điểm)

### Domain & Lý Do Chọn

**Domain:** Chính sách VinFast trên vinfastauto.com

**Tại sao nhóm chọn domain này?**
> Domain chính sách pháp lý/thương mại điện tử có cấu trúc rõ ràng (điều khoản, khoản mục đánh số) và ngôn ngữ đặc thù, phù hợp để thử nghiệm các chunking strategy khác nhau. Bộ tài liệu đa dạng về độ dài (từ 260 đến 34,500 ký tự) giúp so sánh strategy rõ nét hơn. Đây cũng là use case thực tế: khách hàng thường tra cứu chính sách bảo hành, đặt cọc, hoàn tiền trước khi mua xe.

### Data Inventory

| # | Tên tài liệu | Nguồn | Số ký tự | Metadata đã gán |
|---|--------------|-------|----------|-----------------|
| 1 | baomatcanhan.md | https://vinfastauto.com/vn_vi/dieu-khoan-phap-ly | 34,505 | category=privacy, chunk_strategy=by_section |
| 2 | chinhsachthuepin.md | https://vinfastauto.com/vn_vi/dieu-khoan-phap-ly | 19,422 | category=battery_rental, chunk_strategy=by_article |
| 3 | dieukiensudung.md | https://vinfastauto.com/vn_vi/dieu-khoan-phap-ly | 7,284 | category=cookies, chunk_strategy=by_section |
| 4 | dieukhoandatcoc.md | https://vinfastauto.com/vn_vi/dieu-khoan-phap-ly | 6,626 | category=deposit, chunk_strategy=by_numbered_clause |
| 5 | dieukhoan.md | https://vinfastauto.com/vn_vi/dieu-khoan-phap-ly | 6,419 | category=terms, chunk_strategy=fixed_size |
| 6 | chinhsachbaomat.md | https://vinfastauto.com/vn_vi/dieu-khoan-phap-ly | 3,551 | category=security, chunk_strategy=fixed_size |
| 7 | chinh_sach_san_pham.md | https://vinfastauto.com/vn_vi/dieu-khoan-phap-ly | ~850 | category=product_policy, chunk_strategy=fixed_size |

### Metadata Schema

| Trường metadata | Kiểu | Ví dụ giá trị | Tại sao hữu ích cho retrieval? |
|----------------|------|---------------|-------------------------------|
| category | string | deposit, privacy, security, battery_rental, cookies, terms, product_policy | Filter trước khi search để tránh retrieve nhầm sang file không liên quan |
| chunk_strategy | string | by_article, by_section, fixed_size | Ghi lại strategy đã dùng để debug và so sánh |
| source | string | vinfastauto.com | Traceability — biết chunk đến từ nguồn nào |
| language | string | vi | Hữu ích nếu sau này thêm tài liệu tiếng Anh |

---

## 3. Chunking Strategy — Cá nhân chọn, nhóm so sánh (15 điểm)

### Baseline Analysis

Chạy `ChunkingStrategyComparator().compare()` trên 2-3 tài liệu:

| Tài liệu | Strategy | Chunk Count | Avg Length | Preserves Context? |
|-----------|----------|-------------|------------|-------------------|
| `chinh_sach_san_pham.md` | FixedSizeChunker (`fixed_size`) | 2 | 425.0 | Có, file ngắn nên ít bị cắt mất ý |
| `chinhsachbaomat.md` | FixedSizeChunker (`fixed_size`) | 7 | 458.3 | Trung bình, có thể cắt giữa ý |
| `dieukhoandatcoc.md` | FixedSizeChunker (`fixed_size`) | 12 | 470.8 | Trung bình, dễ cắt giữa điều khoản |

### Strategy Của Tôi

**Loại:** FixedSizeChunker (`fixed_size`)

**Mô tả cách hoạt động:**
> Tôi dùng `FixedSizeChunker` với `chunk_size=500` và `overlap=50`. Strategy này cắt văn bản thành các đoạn có độ dài cố định khoảng 500 ký tự, đồng thời giữ lại 50 ký tự giao nhau giữa hai chunk liên tiếp. Overlap giúp chunk sau vẫn còn một phần ngữ cảnh từ chunk trước, tránh mất ý khi nội dung bị cắt ở ranh giới chunk.

**Tại sao tôi chọn strategy này cho domain nhóm?**
> Tôi chọn strategy này làm baseline vì nó đơn giản, dễ kiểm soát và dễ so sánh với các strategy khác. Với tài liệu chính sách VinFast, fixed-size hoạt động khá ổn trên các file ngắn hoặc các câu hỏi có metadata filter rõ ràng.

**Code snippet (nếu custom):**
```python
chunker = FixedSizeChunker(chunk_size=500, overlap=50)
chunks = chunker.chunk(text)
```

### So Sánh: Strategy của tôi vs Baseline

| Tài liệu | Strategy | Chunk Count | Avg Length | Retrieval Quality? |
|-----------|----------|-------------|------------|--------------------|
| `chinh_sach_san_pham.md` | **của tôi: FixedSizeChunker** | 2 | 425.0 | Tốt, query đổi trả/vận chuyển retrieve đúng |
| `chinhsachbaomat.md` | **của tôi: FixedSizeChunker** | 7 | 458.3 | Tốt, query bảo mật thẻ relevant trong top-3 |
| `dieukhoandatcoc.md` | **của tôi: FixedSizeChunker** | 12 | 470.8 | Khá tốt, query đặt cọc relevant trong top-3 |

### So Sánh Với Thành Viên Khác

| Thành viên | Strategy | Retrieval Score | Điểm mạnh | Điểm yếu |
|-----------|----------|----------------------|-----------|----------|
| Vũ Thành Vinh | ArticleChunker | 3/10 | Tách tốt với tài liệu có cấu trúc điều/mục; Q5 trả về đúng chunk bảo mật thẻ ở TOP 1, Q4 có chunk đúng ở TOP 3 | Không dùng metadata filter và local `all-MiniLM-L6-v2` chưa ổn với benchmark tiếng Việt; Q1-Q3 retrieve lệch nội dung, Q4 chưa đưa đáp|
| Nguyễn Trần Kiên | FixedSizeChunker (`chunk_size=500`, `overlap=50`) | 8/10 | Đơn giản, chạy ổn, 4/5 query có relevant chunk trong top-3 | Có thể cắt giữa điều khoản, query thay pin SOH dưới 70% chưa retrieve đúng |
| Đoàn Công Phú | SentenceChunker | 9/10 | Benchmark thật bằng OpenAI embedding + metadata filter cho thấy top-3 retrieve đúng nguồn ở 5/5 câu hỏi; Q2, Q3, Q4 có câu trả lời đúng ngay TOP 1 | Q1 có chunk trả lời chính xác ở TOP 2 chứ chưa phải TOP 1; Q5 cần ghép nhiều chunk để đủ cả thẻ quốc tế và thẻ nội địa |
| Hoàng Đức Dũng | Strategy 3 (RecursiveChunker) | 2/10 | Tách đoạn và câu chuẩn, giữ nguyên ý | Chunk size dao động nhiều |
| Đinh Văn Anh Khôi | FixedSize Chunker tuned (300, 100) | 8/10 | Giảm rách context ở ranh giới tốt nhờ overlap 100; chunk nhỏ cô đọng | Số lượng chunk nhiều (gây tốn token), dễ bị nhiễu do lặp từ |

**Strategy nào tốt nhất cho domain này? Tại sao?**
> `SentenceChunker` của Đoàn Công Phú là strategy tốt nhất trong nhóm vì đạt Retrieval Score cao nhất (9/10). Strategy này kết hợp OpenAI embedding và metadata filter nên top-3 retrieve đúng nguồn ở 5/5 query, phù hợp với tài liệu chính sách tiếng Việt có nhiều câu và điều khoản dài. Tuy nhiên, một số câu vẫn cần cải thiện ranking hoặc ghép nhiều chunk để câu trả lời đầy đủ hơn.

---

## 4. My Approach — Cá nhân (10 điểm)

Giải thích cách tiếp cận của bạn khi implement các phần chính trong package `src`.

### Chunking Functions

**`SentenceChunker.chunk`** — approach:
> Tôi dùng regex `(?<=[.!?])\s+` để tách văn bản theo ranh giới câu sau dấu `.`, `!`, hoặc `?`. Sau đó tôi bỏ khoảng trắng thừa, bỏ câu rỗng và gom tối đa `max_sentences_per_chunk` câu vào một chunk.

**`RecursiveChunker.chunk` / `_split`** — approach:
> Tôi triển khai recursive splitting theo thứ tự separator ưu tiên: đoạn văn, dòng, câu, khoảng trắng, rồi cuối cùng cắt theo ký tự. Base case là khi đoạn hiện tại đã nhỏ hơn hoặc bằng `chunk_size`; nếu đoạn vẫn quá dài thì tiếp tục split với separator tiếp theo.

### EmbeddingStore

**`add_documents` + `search`** — approach:
> Khi thêm document, tôi tạo record gồm `id`, `doc_id`, `content`, `metadata` và embedding của nội dung. Khi search, tôi embed query, tính dot product giữa query embedding và embedding của từng record, sort giảm dần theo score rồi trả về top-k.

**`search_with_filter` + `delete_document`** — approach:
> `search_with_filter` lọc metadata trước rồi mới search trên tập candidate đã lọc để tăng precision. `delete_document` xóa tất cả record có `doc_id` tương ứng và trả về `True` nếu có xóa, `False` nếu không tìm thấy.

### KnowledgeBaseAgent

**`answer`** — approach:
> `KnowledgeBaseAgent.answer` lấy top-k chunk liên quan từ vector store, ghép các chunk vào phần `Context` trong prompt, sau đó thêm câu hỏi người dùng. Cuối cùng agent gọi `llm_fn(prompt)` để tạo câu trả lời dựa trên context đã retrieve.

### Test Results

```
Ran 42 tests in 0.047s

OK
```

**Số tests pass:** 42 / 42

---

## 5. Similarity Predictions — Cá nhân (5 điểm)

| Pair | Sentence A | Sentence B | Dự đoán | Actual Score | Đúng? |
|------|-----------|-----------|---------|--------------|-------|
| 1 | Python là một ngôn ngữ lập trình. | Python được dùng để viết phần mềm. | high | 0.1036 | Có |
| 2 | Vector database lưu trữ embeddings để tìm kiếm tương đồng. | Embedding store giúp truy xuất các đoạn văn bản tương tự. | high | 0.0696 | Có |
| 3 | Hôm nay trời nắng đẹp. | Machine learning học pattern từ dữ liệu. | low | -0.0411 | Có |
| 4 | Chó là loài vật nuôi trung thành. | Một chú chó là thú cưng thân thiết. | high | 0.1089 | Có |
| 5 | Tôi nấu cơm cho bữa tối. | Công ty phát hành một vector database mới. | low | -0.0526 | Có |

**Kết quả nào bất ngờ nhất? Điều này nói gì về cách embeddings biểu diễn nghĩa?**
> Kết quả hơi bất ngờ là các cặp high similarity chỉ có score dương nhẹ, không cao rõ rệt. Điều này cho thấy `_mock_embed` trong lab chủ yếu dùng để test code ổn định, chưa phản ánh ngữ nghĩa mạnh như embedding model thật.

---

## 6. Results — Cá nhân (10 điểm)

Chạy 5 benchmark queries của nhóm trên implementation cá nhân của bạn trong package `src`. **5 queries phải trùng với các thành viên cùng nhóm.**

### Benchmark Queries & Gold Answers (nhóm thống nhất)

| # | Query | Gold Answer |
|---|-------|-------------|
| 1 | Nếu khách hàng không đến ký hợp đồng mua bán đúng hạn, tiền đặt cọc sẽ được xử lý như thế nào? | Tiền đặt cọc thuộc về VinFast, và VinFast có toàn quyền quyết định việc xử lý tiền đó. |
| 2 | Tôi có thể đổi hoặc trả xe sau khi mua không? | Không. Sản phẩm không áp dụng đổi, trả. Sản phẩm được bảo hành tại hệ thống Showroom và Xưởng dịch vụ của Đại lý phân phối chính hãng VinFast theo chính sách bảo hành. |
| 3 | VinFast có giao xe trực tiếp đến nhà tôi không? | Không. Sản phẩm được phân phối qua hệ thống Showroom của Đại lý phân phối chính hãng VinFast trên toàn quốc. VinFast không áp dụng chính sách vận chuyển trực tiếp đến khách hàng mua qua vinfastauto.com. |
| 4 | Khách hàng có quyền yêu cầu thay pin khi nào? | Khi dung lượng pin tối đa (SOH) xuống dưới 70%. Việc thay pin phải được thực hiện tại showroom hoặc xưởng dịch vụ của VinFast Trading hoặc nhà phân phối ô tô VinFast chính hãng. |
| 5 | Thông tin thẻ thanh toán của khách hàng có được lưu trên hệ thống Vinfastauto.com không? | Không. Vinfastauto.com không trực tiếp lưu trữ thông tin thẻ khách hàng. Đối với thẻ quốc tế, thông tin thẻ không được lưu trên hệ thống của Vinfastauto.com mà được Đối Tác Cổng Thanh Toán lưu trữ và bảo mật. Đối với thẻ nội địa, chỉ lưu mã đơn hàng, mã giao dịch và tên ngân hàng. |

### Kết Quả Của Tôi

| # | Query | Top-1 Retrieved Chunk (tóm tắt) | Score | Relevant? | Agent Answer (tóm tắt) |
|---|-------|--------------------------------|-------|-----------|------------------------|
| 1 | Nếu khách hàng không đến ký hợp đồng mua bán đúng hạn, tiền đặt cọc sẽ được xử lý như thế nào? | `dieukhoandatcoc.md` - điều kiện và điều khoản đặt cọc mua xe | 0.1695 | Có | Tiền đặt cọc thuộc về VinFast nếu khách hàng không ký hợp đồng/bàn giao đúng hạn. |
| 2 | Tôi có thể đổi hoặc trả xe sau khi mua không? | `chinh_sach_san_pham.md` - đoạn chính sách đổi trả/bảo hành | 0.0464 | Có | Không áp dụng đổi trả; sản phẩm được bảo hành tại hệ thống chính hãng. |
| 3 | VinFast có giao xe trực tiếp đến nhà tôi không? | `chinh_sach_san_pham.md` - chính sách đổi trả và vận chuyển sản phẩm | -0.0356 | Có | Không giao trực tiếp đến khách hàng mua qua website; sản phẩm phân phối qua showroom chính hãng. |
| 4 | Khách hàng có quyền yêu cầu thay pin khi nào? | `chinhsachthuepin.md` - chunk retrieve nói về hoàn trả/thu hồi pin, chưa đúng điều SOH dưới 70% | 0.2306 | Không | Kết quả chưa đủ đúng; cần retrieve Điều 2.1 về SOH dưới 70%. |
| 5 | Thông tin thẻ thanh toán của khách hàng có được lưu trên hệ thống Vinfastauto.com không? | `chinhsachbaomat.md` - chính sách bảo mật thanh toán | 0.1216 | Có | Vinfastauto.com không trực tiếp lưu thông tin thẻ; đối tác thanh toán lưu và bảo mật. |

**Bao nhiêu queries trả về chunk relevant trong top-3?** 4 / 5

---

## 7. What I Learned (5 điểm — Demo)

**Điều hay nhất tôi học được từ thành viên khác trong nhóm:**
> Tôi học được rằng metadata filter rất quan trọng khi các tài liệu có nhiều nội dung giống nhau về điều khoản/chính sách. Nếu không filter theo category, search dễ retrieve nhầm tài liệu dù query có vẻ đúng chủ đề.

**Điều hay nhất tôi học được từ nhóm khác (qua demo):**
> Tôi học được cách thiết kế benchmark query đa dạng hơn, gồm câu hỏi factual, câu hỏi cần filter và câu hỏi dùng cách diễn đạt khác với tài liệu gốc. Như vậy việc đánh giá retrieval sát thực tế hơn.

**Nếu làm lại, tôi sẽ thay đổi gì trong data strategy?**
> Nếu làm lại, tôi sẽ thử chunk theo điều khoản hoặc heading thay vì chỉ dùng fixed-size. Cách này có thể giúp query về thay pin SOH dưới 70% retrieve đúng đoạn Điều 2.1 hơn.

---

## Tự Đánh Giá

| Tiêu chí | Loại | Điểm tự đánh giá |
|----------|------|-------------------|
| Warm-up | Cá nhân | 5 / 5 |
| Document selection | Nhóm | 9 / 10 |
| Chunking strategy | Nhóm | 13 / 15 |
| My approach | Cá nhân | 10 / 10 |
| Similarity predictions | Cá nhân | 5 / 5 |
| Results | Cá nhân | 8 / 10 |
| Core implementation (tests) | Cá nhân | 30 / 30 |
| Demo | Nhóm | 4 / 5 |
| **Tổng** | | **84 / 100** |
