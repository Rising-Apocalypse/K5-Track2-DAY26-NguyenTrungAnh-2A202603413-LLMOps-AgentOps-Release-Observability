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

Đã cài `decide_and_record`: luôn đăng ký candidate; PASS → promoted, FAIL → blocked, INCONCLUSIVE → paused; override hợp lệ mới được promote khi gate không PASS. Override phải có tên được policy cho phép và reason/ticket là chuỗi có nội dung. Mỗi lần hợp lệ ghi đúng một dòng audit đủ `AUDIT_FIELDS`; override sai không promote và không ghi audit. Tổng cộng 68 test pass, bao gồm test của đề và test bổ sung cho các nhánh quyết định, audit và override không hợp lệ.

**Thiết kế v2:** [release/bundles/v2.yaml](../../release/bundles/v2.yaml), digest `sha256:dd2bca0bb6da922e`. Giữ model `logix-mini`, temperature 0.2, max_tokens 256 và schema tool. Bổ sung luật `escalate` khi có tình huống nghiêm trọng/đe dọa báo chí; không tự chuyển cấp chỉ vì hoàn tiền hoặc VIP. Đồng thời định nghĩa P1/P2/P3 rõ ràng. Các thay đổi nhắm vào escalate (60%) và priority (65%) là hai field yếu ở CP2. Commit message nêu hai tình huống T006 chuyển cấp thừa và T012 bỏ sót chuyển cấp; kết quả sau eval xác nhận T006 được sửa, còn T012 vẫn sai nên không thể khẳng định đã xử lý hết mọi trường hợp.

**Metric của lần release đầy đủ** `rel-09f9a92dbb`, cùng 20 ticket của dataset `ds-636b44f986`, coverage 100%:

| Metric | v1 | v2 |
|---|---|---|
| Score | 71,6667% | 93,3333% |
| Category / priority / escalate | 90% / 65% / 60% | 90% / 95% / 95% |
| JSON valid / tool error | 100% / 0% | 100% / 0% |
| P95 latency mô phỏng | 1062,4 ms | 1119,6 ms |
| Cost / item mô phỏng | $0,000065 | $0,000086 |

Nguồn: [baseline report](../../submission/reports/rel-09f9a92dbb-baseline.json), [candidate report](../../submission/reports/rel-09f9a92dbb-candidate.json), [gate report](../../submission/reports/rel-09f9a92dbb-gate.json).

Latency tăng 57,2 ms, khoảng 5,38%; ratio 1,05384 < giới hạn 1,3. Cost tăng $0,000021/ticket, khoảng 32,31%; ratio 1,32308 < giới hạn 2,0. Prompt dài hơn làm tăng input token, đổi lại priority tăng 30 và escalate tăng 35 điểm phần trăm. Cả 5 check gate đều đạt; score_drop = -0,216666 (score được cải thiện).

**PAUSED và PROMOTED:**

```sh
.venv/bin/python src/run.py release --candidate release/bundles/v2.yaml --judge-timeout 0.3
.venv/bin/python src/run.py release --candidate release/bundles/v2.yaml
```

- `rel-2b2c206ca8`: INCONCLUSIVE → `paused`; cả baseline và candidate chỉ chấm 10/20 (coverage 50% < 90%); production giữ v1. Candidate được đăng ký là v2, chưa được gắn production. [Log PAUSED](../../submission/evidence/cp4-release-paused.txt).
- `rel-09f9a92dbb`: PASS → `promoted`; đủ 20/20 mẫu, production chuyển v1 → v2. Cùng digest được dùng lại version 2, không tạo version mới. [Log PROMOTED](../../submission/evidence/cp4-release-promoted.txt).
- Hai dòng audit và đường dẫn các report được CLI ghi tại [release/audit_log.jsonl](../../release/audit_log.jsonl); [registry](../../release/registry.json) ghi lịch sử nhãn và digest bất biến.

**GitHub:** [PR #1](https://github.com/Rising-Apocalypse/K5-Track2-DAY26-NguyenTrungAnh-2A202603413-LLMOps-AgentOps-Release-Observability/pull/1). Workflow đang active nhưng sự kiện tạo PR không sinh run; đã kích hoạt `workflow_dispatch` có sẵn trên đúng nhánh `cp4-release-v2`, candidate `release/bundles/v2.yaml`. [Run 48953081305](https://github.com/Rising-Apocalypse/K5-Track2-DAY26-NguyenTrungAnh-2A202603413-LLMOps-AgentOps-Release-Observability/actions/runs/48953081305) thành công, job gate chạy test và eval gate. [Log GitHub Actions](../../submission/evidence/cp4-github-actions.txt), [log local CI](../../submission/evidence/cp4-ci-local.txt). Đã lưu [ảnh Actions Success](../../submission/evidence/cp4-actions-success.png): workflow chạy thủ công trên commit `efb0a71`, nhánh `cp4-release-v2`, status Success, tổng 18 giây, job gate 8 giây. [Ảnh PR #1](../../submission/evidence/cp4-pr-checks-empty.png) thể hiện PR đã merge nhưng Checks = 0; run thủ công không được gắn thành check trên PR. Vì vậy ảnh Actions này chứng minh CI thành công, chưa đáp ứng chính xác yêu cầu ảnh PR có check xanh. PR đã merge lúc 15:38:05 ngày 12/12/2026 (GMT+7), merge commit `3d7d365`; cần báo rõ giới hạn bằng chứng này khi nộp bài.

**So sánh cùng ticket T006:**

| Bundle | Trace ID | Output và kết quả |
|---|---|---|
| v1, version `v1-417e8368` | `2798692a497d87de774ac934dff3ae46` | `hoan_tien`, `P2`, `escalate=true`; escalate sai, đúng 2/3 field. |
| v2 trong lần release, version `cand-dd2bca0b` | `c96e5cd04dd813750eff9d93f85459eb` | `hoan_tien`, `P2`, `escalate=false`; đúng cả 3 field. |

Các ID và output trên lấy từ report có `traced: true` và đã đối chiếu với [ảnh v1 trên Langfuse](../../submission/evidence/cp4-t006-v1.png), [ảnh v2 trên Langfuse](../../submission/evidence/cp4-t006-v2.png). Hai ảnh có cùng ticket T006 và cùng input: v1 trả `escalate=true`, v2 trả `escalate=false`, phù hợp nhãn chuẩn `false`. Category `hoan_tien` và priority `P2` giữ đúng ở cả hai bản. V1 hiển thị 239 tokens, v2 382 tokens; prompt dài hơn làm tăng lượng token. Ảnh v2 hiển thị score `json_valid=1.00`; kết luận đúng 3/3 field dựa trên report candidate, không suy ra từ riêng score JSON hợp lệ. T012 vẫn sai priority/escalate trong v2: đây là phần chất lượng còn hạn chế (v2 đạt 95% ở mỗi field này, chưa đạt 100%).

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
  - OpenAI Codex: hỗ trợ cài đặt TODO CP1, hàm `compute_digest` CP2, cài `decide` CP3, `decide_and_record` CP4, bundle v2 và test biên, chạy kiểm tra, tổng hợp baseline CP2 và hai thử nghiệm CP3 từ report/log sinh bởi CLI. Người nộp cần tự kiểm tra và giải thích code, metric cùng trace.
