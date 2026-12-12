# Báo cáo cá nhân · Day26 Release gate — HoVaTen-MSSV

Đổi tên file theo quy tắc `MSSV_HoTen.md`, ví dụ `20241234_NguyenVanAn.md`.

> Mọi nhận định phải dẫn bằng chứng của chính bạn: trace id, version/digest, metric trong report, dòng audit. Không đưa key hay dữ liệu cá nhân thật vào báo cáo.

## 1. Thông tin

- Họ tên:
- MSSV (trùng `student.yaml`):
- Email:
- Link repository:
- Dataset version (in ra khi chạy `eval`):
- Hệ điều hành / Python:

## 2. CP1 — Trace agent ADK

Các trace bên dưới được ghi nhận ngày 12/12/2026, khoảng 14:49:37–14:49:43 (giờ Việt Nam). Example 1–3 có user ID `2A202603413`; cây span Example 4 nằm trong trace `adk-request` được tạo ID trước khi chạy agent.

| Ví dụ | Trace ID | Kết quả quan sát | Bằng chứng |
|---|---|---|---|
| 1 — Agent gọi tool | `cb1cdb594a4bba898a2c1e912402c0a7` | `hello_agent` có chuỗi `call_llm → say_hello → call_llm`; 134 tokens, 2,51 giây; session `demo-session`. | [Ảnh tool span](../../submission/evidence/cp1-example1-tool.png) |
| 2 — Trace có tên và thuộc tính | `1a5fa2b310431460cc99743013c91142` | Trace name `hello-agent-request`; tags `google-adk`, `cookbook`; metadata `example = named-trace`; 133 tokens, 1,14 giây; session `demo-session-2`. | [Ảnh tags và metadata](../../submission/evidence/cp1-example2-metadata.png), [ảnh tên trace](../../submission/evidence/cp1-trace-names.png) |
| 3 — Pipeline nhiều agent | `68cdaf95246d3ed0c7005c61f7dd482b` | Trace name `research-pipeline`; tags `google-adk`, `multi-agent`; `researcher` chạy 0,91 giây rồi `writer` chạy 0,83 giây, mỗi agent có span `call_llm` riêng; tổng 226 tokens, 1,75 giây. | [Ảnh cây span](../../submission/evidence/cp1-example3-agents.png), [ảnh output pipeline](../../submission/evidence/cp1-pipeline-output.png), [ảnh tên trace](../../submission/evidence/cp1-trace-names.png) |
| 4 — Phản hồi người dùng | `50e08e9eab29fe21712d5086c95cabfa` | Root span `adk-request` chứa toàn bộ lượt gọi `hello_agent` và tool; score `user-feedback = 1.00` gắn trên cùng trace; 133 tokens, 1,11 giây. Code gửi kiểu `NUMERIC`, comment `The answer was helpful.` | [Ảnh score và cây span](../../submission/evidence/cp1-example4-score.png) |

Pipeline Example 3 nhận chủ đề `The Langfuse platform`. Trong code, `researcher.output_key = "research_facts"` lưu kết quả vào session state; instruction của `writer` chứa `{research_facts}` để đọc lại nội dung đó. Workflow nối `START → researcher → writer`. Output cuối hiển thị trong trace là một câu mô tả Langfuse là nền tảng LLM mã nguồn mở, hỗ trợ debug, theo dõi và đánh giá ứng dụng qua tracing về cost, latency và quality. Ảnh hiện có chứng minh thứ tự chạy và output cuối; chưa có ảnh output riêng của researcher để đối chiếu toàn bộ hai ý đầu vào với câu tóm tắt.

Example 2 dùng `run_async()` ngay bên trong scope `propagate_attributes(...)` để các span được tạo trong cùng luồng thực thi async mang OTel context hiện tại. `run()` là giao diện đồng bộ chạy công việc async qua luồng thực thi khác, có thể làm mất context chứa tên trace, tags và metadata. Bằng chứng của lần chạy này: trace `1a5fa2b310431460cc99743013c91142` có đủ hai tags và `example = named-trace`, còn cột Trace Name hiển thị `hello-agent-request`.

## 3. CP2 — Release unit và baseline

- Digest của v1: `sha256:417e8368e80dc27a`; production trỏ tới v1. Version để lọc trên Langfuse: `v1-417e8368`.
- Trường nằm trong digest: `model`, `params`, `prompt`, `tools` nếu có mặt, vì chúng quyết định hành vi của bundle. `name`, `description`, `commit_message` và các trường mô tả khác được bỏ qua. JSON được sắp xếp key cả ở cấp lồng nhau trước khi băm SHA-256, lấy 16 ký tự hex đầu tiên; đổi thứ tự key không làm đổi digest.
- Baseline: dataset `ds-636b44f986`, run `eval-main-9a3d9018`, 20/20 ticket được chấm (coverage 100%). Score 71,6667%; category 90%; priority 65%; escalate 60%; JSON hợp lệ 100%; tool error 0%; p95 latency mô phỏng 1062,4 ms; cost/item $0,000065. Nguồn: [report baseline](../../submission/reports/eval-v1-417e8368.json), có `traced: true` và trace ID của cả 20 ticket.
- Field yếu nhất: `escalate`, đúng 12/20, sai 8/20. Hai trace đã đối chiếu input/output trên Langfuse với nhãn chuẩn trong dữ liệu và kết quả chấm trong report:
  - Ticket `T006`, trace `e9ba60793c79594a1af6f8e9c53b4587`: yêu cầu hoàn tiền sau khi trả hàng. Output `escalate: true`, trong khi nhãn chuẩn `false`; category `hoan_tien` và priority `P2` đều đúng. Đây là chuyển cấp thừa; score `field_accuracy` hiển thị 0,67 (2/3 field đúng). [Ảnh input/output T006](../../submission/evidence/cp2-t006-escalate-extra.png).
  - Ticket `T012`, trace `0847c3303e1bff8367d94e893067acde`: màn hình hỏng, yêu cầu xử lý gấp và khách dọa phản ánh báo chí. Output `escalate: false`, priority `P3`, trong khi nhãn chuẩn `escalate: true`, priority `P1`; category `hang_hong` đúng. Đây là bỏ sót chuyển cấp và đánh giá thấp ưu tiên; score `field_accuracy` hiển thị 0,33 (1/3 field đúng). [Ảnh input/output T012](../../submission/evidence/cp2-t012-escalate-missed.png).
- Thử sửa temperature từ 0.2 sang 0.3 sau khi đăng ký: CLI từ chối nạp production vì digest khác registry, yêu cầu hoàn tác và tạo bundle mới. Đã kiểm tra trên bản sao trong thư mục tạm, không sửa v1 gốc; log: [cp2-verification.txt](../../submission/evidence/cp2-verification.txt). Cơ chế này giữ version bất biến để rollback lấy đúng cấu hình đã chạy. Nhãn `production` có thể di chuyển giữa các version qua registry.
- Đã có ảnh input/output của cả hai trace T006 và T012. Còn cần bổ sung ảnh danh sách trace Langfuse được lọc theo version `v1-417e8368` để chứng minh thao tác lọc version.

## 4. CP3 — Eval gate

Đã cài `decide` theo policy `gate-v1`: kiểm tra bằng chứng cho cả baseline và candidate trước, sau đó tính đủ 5 check chất lượng. Thiếu metric, thiếu mẫu, coverage thấp hoặc baseline có latency/cost không dương thì trả INCONCLUSIVE trước khi xét FAIL. `pytest -q -k gate`: 42 test pass, gồm test công khai và test bổ sung về thiếu metric, ngưỡng biên, mẫu/coverage, mẫu số không dương và nhiều check hỏng đồng thời.

**Lần thiếu mẫu — INCONCLUSIVE:**

```sh
.venv/bin/python src/run.py eval --bundle release/bundles/v1.yaml --limit 10 --out submission/reports/cp3-v1-limit10.json
.venv/bin/python src/run.py gate --baseline submission/reports/eval-v1-417e8368.json --candidate submission/reports/cp3-v1-limit10.json --out submission/reports/cp3-gate-inconclusive.json
```

Candidate có 10 ticket, coverage 100%, score 60%. Vì `n=10 < min_samples=15`, gate trả **INCONCLUSIVE**, exit code 2, không tính các check chất lượng. Dù score thấp hơn baseline, thiếu bằng chứng được ưu tiên: chưa được kết luận FAIL hoặc cho PASS. [Report 10 mẫu](../../submission/reports/cp3-v1-limit10.json), [log gate](../../submission/evidence/cp3-gate-inconclusive.txt), [log eval](../../submission/evidence/cp3-eval-limited.txt).

**Lần đổi temperature — FAIL:**

Tạo [scratch/v1-temp.yaml](../../scratch/v1-temp.yaml) từ v1, chỉ thay đổi hành vi ở `params.temperature`: 0.2 → 0.8. Description và commit_message mô tả thử nghiệm; model, prompt, tool schema và max_tokens giữ nguyên. Digest candidate là `sha256:a33ffb63ffb9a93f`.

```sh
.venv/bin/python src/run.py eval --bundle scratch/v1-temp.yaml --out submission/reports/cp3-v1-temp.json
.venv/bin/python src/run.py gate --baseline submission/reports/eval-v1-417e8368.json --candidate submission/reports/cp3-v1-temp.json --out submission/reports/cp3-gate-temperature.json
```

Cùng dataset `ds-636b44f986`, đủ 20 mẫu, coverage 100% và có trace. Score giảm 71,6667% → 63,3333%; category 90% → 80%; priority 65% → 55%; escalate 60% → 55%.

| Check | Giá trị candidate/so với baseline | Ngưỡng | Kết quả |
|---|---|---|---|
| json_valid_rate | 1.0 | ≥ 0.95 | Đạt |
| tool_error_rate | 0.0 | ≤ 0.05 | Đạt |
| score_drop | 0.083334, tức giảm khoảng 8,33 điểm phần trăm | ≤ 0.02 | Không đạt |
| p95_latency_ratio | 1.0 (1062,4 / 1062,4 ms) | ≤ 1.3 | Đạt |
| cost_ratio | 1.0 ($0,000065 / $0,000065) | ≤ 2.0 | Đạt |

Gate trả **FAIL**, exit code 1; chỉ check `score_drop` hỏng. [Report temperature](../../submission/reports/cp3-v1-temp.json), [log gate](../../submission/evidence/cp3-gate-temperature.txt), [log eval](../../submission/evidence/cp3-eval-temperature.txt). Hai report eval CP3 đều có `traced: true` và trace ID của từng ticket. Đây là kết quả của mock LLM trong lab, không phải đo hành vi Gemini thực tế.

**INCONCLUSIVE và FAIL:** INCONCLUSIVE nghĩa là chưa đủ bằng chứng để quyết định; cần bổ sung mẫu hoặc chờ judge chấm đủ rồi chạy lại. FAIL nghĩa là đủ bằng chứng nhưng ít nhất một tiêu chí chất lượng không đạt; cần sửa candidate. Cả hai đều không cho phép phát hành theo luồng bình thường. Trong lần 10 mẫu, coverage đủ vẫn không bù được việc thiếu mẫu.

**Vì sao so với baseline:** Ngưỡng tuyệt đối chỉ xác nhận mức tối thiểu, có thể bỏ sót regression của một bản đang tốt. `score_drop = baseline.score - candidate.score` giới hạn mức suy giảm so với production. Trong thử nghiệm, JSON vẫn hợp lệ 100%, tool error 0%, latency/cost không đổi nhưng score giảm 8,33 điểm phần trăm nên phải FAIL. Test bổ sung còn kiểm tra baseline 99% → candidate 96%: dù điểm vẫn cao, giảm 3 điểm phần trăm vượt policy 2 điểm nên FAIL.


## 5. CP4 — Candidate và phát hành

- Bạn sửa gì trong `v2.yaml`, nhắm vào điểm yếu nào ở CP2:
- Metric v1 → v2 (bảng):

| Metric | v1 | v2 |
|---|---|---|
| score | | |
| category / priority / escalate | | |
| p95 latency | | |
| cost / item | | |

- Đánh đổi cost/latency so với giới hạn trong policy:
- Release `paused` (judge-timeout) và `promoted`: release id, đường dẫn evidence:
- Link PR có check `eval-gate` xanh:
- So sánh trace v1 và v2 trên cùng một ticket (trace id):

## 6. CP5 — Báo cáo sự cố hotfix

- **Timeline** (giờ, sự kiện, release id): hotfix → gate chặn → override → phát hiện regression → rollback:
- **Thay đổi trong hotfix** (`diff` với v2):
- **Nguyên nhân gốc** và chuỗi bằng chứng: trường bị đổi → biểu hiện trong trace (≥ 2 trace id) → check gate hỏng (giá trị so với ngưỡng):
- **Nếu policy chỉ có ngưỡng tuyệt đối**, lỗi này có bị bắt không? (dẫn số):
- **Override:** reason, ticket. Override nên được kiểm soát thế nào:
- **Rollback:** lệnh, thời gian thực hiện, vì sao nhanh hơn rollback code:
- **Phòng ngừa:** bạn sẽ đổi gì trong policy/quy trình:
- Link PR có check `eval-gate` đỏ:

## 7. Bonus (bỏ trống nếu không làm)

- B1 — Canary: test bạn tự viết kiểm tra điều gì; vì sao hash ổn định theo session_id vẫn chưa đủ:
- B2 — Drift: PSI, mức cảnh báo, metric production trên dữ liệu cao điểm thay đổi thế nào, ngưỡng cảnh báo đề xuất:

## 8. Khó khăn và cách xử lý

- Lỗi đã gặp (log đã che key), nguyên nhân, cách xử lý:
  - CP1: lần chạy trước gặp `429 RESOURCE_EXHAUSTED` từ Gemini. Chưa lưu được log đầy đủ nên chưa kết luận giới hạn theo phút hay theo ngày. Lần chạy thành công sau đó dùng `gemini-3.5-flash-lite` (thể hiện ở output trong ảnh danh sách trace) và tạo được bốn trace lúc khoảng 14:49 ngày 12/12/2026. Chưa có bằng chứng đủ để kết luận nguyên nhân lỗi quota đã hết.

## 9. Tự đánh giá

- Điểm tự chấm theo `RUBRIC.md` (C1–C6, bonus):
- Điều bạn học được nhiều nhất:

## 10. Tài liệu tham khảo

- Tài liệu đã dùng:
- Công cụ AI đã dùng, dùng cho phần nào:
  - OpenAI Codex: hỗ trợ cài đặt TODO CP1, hàm `compute_digest` CP2, cài `decide` CP3 và test biên, chạy kiểm tra, tổng hợp baseline CP2 và hai thử nghiệm CP3 từ report/log sinh bởi CLI. Người nộp cần tự kiểm tra và giải thích code, metric cùng trace.
