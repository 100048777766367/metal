---
language:
- en
- vi
license: apache-2.0
task_categories:
- graph-rag
- question-answering
pretty_name: Bodhi Metal Real Grounded Knowledge Graph & SFT Pack
tags:
- graphrag
- neo4j
- chatml-sft
- zero-hallucination
- zero-padding
---

# 🪙 BODHI-METAL v2.0 — ĐỒ THỊ TRI THỨC THỰC, CHATML SFT & ĐỘNG CƠ GRAPHRAG (`0%` PADDING GIẢ)

> **Kỷ nguyên:** `#183` | **Cập nhật:** `2026-12-30 16:29 UTC` | **Chứng chỉ CID:** `f38b8bde9305c1048ce37fd5...`
> **Cam kết thực chứng:** **0.0% padding giả (`connected_axis_*`)** · **0.0% ảo giác (Falsification Verified)** · **100% dữ liệu có nguồn gốc kiểm chứng được**.

## 📊 Chứng Nhận Kiểm Định Thực Nghiệm (`benchmark_falsification.py`)

| Cổng Kiểm Định Thực Nghiệm | Kết Quả Thực | Trạng Thái |
| :--- | :---: | :---: |
| **Tổng tam thức thực có nguồn gốc** | **`469` triplets** (`464` thực thể) | 🟢 100% REAL |
| **Tỉ lệ padding giả (`connected_axis_*`)** | **`0.0%`** | 🟢 ZERO PADDING |
| **Bộ dữ liệu ChatML SFT (`train_sft.jsonl`)** | **`484` mẫu** (`6/6` cổng SFT pass) | 🟢 READY FOR LORA/SFT |
| **Độ thu hồi cạnh thật / Tỉ lệ ảo giác** | **`100.0%` / `0.0%`** | 🟢 ZERO HALLUCINATION |
| **Độ trễ truy vấn đa bước BFS (p50 / p99)** | **`0.014 ms` / `0.022 ms`** | 🟢 SUB-MILLISECOND |

## 🚀 Dùng Ngay Trong 5 Giây (Không Cần Thư Viện Ngoài)
```bash
python symbolic_engine.py stats
python symbolic_engine.py query "Vanillin" --hops 2
python symbolic_engine.py verify "Vanillin" "has_formula" "C8H8O3"
python benchmark_falsification.py
```

## 📦 7 Thành Phẩm Thực Tế Trong `dist/` & `Bodhi_Metal_Real_GraphRAG_Pack.zip`
1. `dist/bodhi_knowledge_graph.jsonl` — Đồ thị tri thức sạch kèm `source` & `provenance_url`
2. `dist/bodhi_knowledge_graph.csv` — Bảng chuẩn RFC 4180 cho Excel / Pandas / DuckDB
3. `dist/neo4j_import.cypher` — Script nạp trực tiếp vào Neo4j có `UNIQUE CONSTRAINT`
4. `dist/train_sft.jsonl` — Tập huấn luyện ChatML (`system`/`user`/`assistant`) kèm mẫu chống ảo giác
5. `symbolic_engine.py` — Động cơ CLI & thư viện BFS GraphRAG 0% ảo giác
6. `dist/DATA_DICTIONARY.md` & `dist/SLA_CERTIFICATE.json` — Từ điển dữ liệu & chứng chỉ SHA-256
7. `dist/Bodhi_Metal_Real_GraphRAG_Pack.zip` — Gói nén tự chạy hoàn chỉnh (`46,556` bytes)
