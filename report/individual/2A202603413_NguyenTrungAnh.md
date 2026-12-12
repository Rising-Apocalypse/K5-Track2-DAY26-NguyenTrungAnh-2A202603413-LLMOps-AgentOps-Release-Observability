# Báo cáo cá nhân · Day26 Release gate — Nguyễn Trung Anh · 2A202603413

> Mọi nhận định phải dẫn bằng chứng của chính bạn: trace id, version/digest, metric trong report, dòng audit. Không đưa key hay dữ liệu cá nhân thật vào báo cáo.

## 1. Thông tin

- Họ tên: Nguyễn Trung Anh
- MSSV (trùng `student.yaml`): `2A202603413`
- Email: không cung cấp (trường có trong mẫu; tài liệu không nêu yêu cầu bắt buộc riêng).
- Link repository: https://github.com/Rising-Apocalypse/K5-Track2-DAY26-NguyenTrungAnh-2A202603413-LLMOps-AgentOps-Release-Observability
- Dataset version (in ra khi chạy `eval`): main `ds-636b44f986`; peak `ds-1e8f79304d`.
- Hệ điều hành / Python: macOS (Darwin), Python 3.15.2 trong `.venv`; CI dùng Python 3.11.

Bộ ticket và hotfix được chọn cố định theo MSSV để mỗi học viên có bằng chứng riêng. Mock LLM deterministic giúp coach chạy lại cùng bundle/ticket và đối chiếu report; không đổi MSSV giữa chừng.

## 2. CP1 — Trace agent ADK

Các trace bên dưới được ghi nhận ngày 12/12/2026, khoảng 14:49:37–14:49:43 (giờ Việt Nam). Example 1–3 có user ID `2A202603413`; cây span Example 4 nằm trong trace `adk-request` được tạo ID trước khi chạy agent.

| Ví dụ | Trace ID | Kết quả quan sát | Bằng chứng |
|---|---|---|---|
| 1 — Agent gọi tool | `cb1cdb594a4bba898a2c1e912402c0a7` | `hello_agent` có chuỗi `call_llm → say_hello → call_llm`; 134 tokens, 2,51 giây; session `demo-session`. | [Ảnh tool span](../../submission/evidence/cp1-example1-tool.png) |
| 2 — Trace có tên và thuộc tính | `1a5fa2b310431460cc99743013c91142` | Trace name `hello-agent-request`; tags `google-adk`, `cookbook`; metadata `example = named-trace`; 133 tokens, 1,14 giây; session `demo-session-2`. | [Ảnh tags và metadata](../../submission/evidence/cp1-example2-metadata.png), [ảnh tên trace](../../submission/evidence/cp1-trace-names.png) |
| 3 — Pipeline nhiều agent | `68cdaf95246d3ed0c7005c61f7dd482b` | Trace name `research-pipeline`; tags `google-adk`, `multi-agent`; `researcher` chạy 0,91 giây rồi `writer` chạy 0,83 giây, mỗi agent có span `call_llm` riêng; tổng 226 tokens, 1,75 giây. | [Ảnh cây span](../../submission/evidence/cp1-example3-agents.png), [ảnh output pipeline](../../submission/evidence/cp1-pipeline-output.png), [ảnh tên trace](../../submission/evidence/cp1-trace-names.png) |
| 4 — Phản hồi người dùng | `50e08e9eab29fe21712d5086c95cabfa` | Root span `adk-request` chứa toàn bộ lượt gọi `hello_agent` và tool; score `user-feedback = 1.00` gắn trên cùng trace; 133 tokens, 1,11 giây. Code gửi kiểu `NUMERIC`, comment `The answer was helpful.` | [Ảnh score và cây span](../../submission/evidence/cp1-example4-score.png) |

Pipeline Example 3 nhận chủ đề `The Langfuse platform`. Trong code, `researcher.output_key = "research_facts"` lưu kết quả vào session state; instruction của `writer` chứa `{research_facts}` để đọc lại nội dung đó. Workflow nối `START → researcher → writer`. Output cuối hiển thị trong trace là một câu mô tả Langfuse là nền tảng LLM mã nguồn mở, hỗ trợ debug, theo dõi và đánh giá ứng dụng qua tracing về cost, latency và quality. Đã đọc lại hai observation qua API Langfuse và lưu [output researcher/writer](../../submission/evidence/cp1-pipeline-api.txt). Researcher trả hai ý: nền tảng LLM mã nguồn mở để debug/monitor/evaluate, và tracing cost/latency/quality trong workflow. `state_delta.research_facts` khớp nội dung này; writer gộp đủ hai ý thành một câu, phù hợp yêu cầu. Ảnh pipeline hiện có thể hiện cây span và câu cuối; đối chiếu nội dung chi tiết được bổ sung bằng bản trích API này.

Example 2 dùng `run_async()` ngay bên trong scope `propagate_attributes(...)` để các span được tạo trong cùng luồng thực thi async mang OTel context hiện tại. `run()` là giao diện đồng bộ chạy công việc async qua luồng thực thi khác, có thể làm mất context chứa tên trace, tags và metadata. Bằng chứng của lần chạy này: trace `1a5fa2b310431460cc99743013c91142` có đủ hai tags và `example = named-trace`, còn cột Trace Name hiển thị `hello-agent-request`.

## 3. CP2 — Release unit và baseline

- Digest của v1: `sha256:417e8368e80dc27a`; production trỏ tới v1. Version để lọc trên Langfuse: `v1-417e8368`.
- Trường nằm trong digest: `model`, `params`, `prompt`, `tools` nếu có mặt, vì chúng quyết định hành vi của bundle. `name`, `description`, `commit_message` và các trường mô tả khác được bỏ qua. JSON được sắp xếp key cả ở cấp lồng nhau trước khi băm SHA-256, lấy 16 ký tự hex đầu tiên; đổi thứ tự key không làm đổi digest.
- Baseline: dataset `ds-636b44f986`, run `eval-main-9a3d9018`, 20/20 ticket được chấm (coverage 100%). Score 71,6667%; category 90%; priority 65%; escalate 60%; JSON hợp lệ 100%; tool error 0%; p95 latency mô phỏng 1062,4 ms; cost/item $0,000065. Nguồn: [report baseline](../../submission/reports/eval-v1-417e8368.json), có `traced: true` và trace ID của cả 20 ticket.
- Field yếu nhất: `escalate`, đúng 12/20, sai 8/20. Hai trace đã đối chiếu input/output trên Langfuse với nhãn chuẩn trong dữ liệu và kết quả chấm trong report:
  - Ticket `T006`, trace `e9ba60793c79594a1af6f8e9c53b4587`: yêu cầu hoàn tiền sau khi trả hàng. Output `escalate: true`, trong khi nhãn chuẩn `false`; category `hoan_tien` và priority `P2` đều đúng. Đây là chuyển cấp thừa; score `field_accuracy` hiển thị 0,67 (2/3 field đúng). [Ảnh input/output T006](../../submission/evidence/cp2-t006-escalate-extra.png).
  - Ticket `T012`, trace `0847c3303e1bff8367d94e893067acde`: màn hình hỏng, yêu cầu xử lý gấp và khách dọa phản ánh báo chí. Output `escalate: false`, priority `P3`, trong khi nhãn chuẩn `escalate: true`, priority `P1`; category `hang_hong` đúng. Đây là bỏ sót chuyển cấp và đánh giá thấp ưu tiên; score `field_accuracy` hiển thị 0,33 (1/3 field đúng). [Ảnh input/output T012](../../submission/evidence/cp2-t012-escalate-missed.png).
- Thử sửa temperature từ 0.2 sang 0.3 sau khi đăng ký: CLI từ chối nạp production vì digest khác registry, yêu cầu hoàn tác và tạo bundle mới. Đã kiểm tra trên bản sao trong thư mục tạm, không sửa v1 gốc; log: [cp2-verification.txt](../../submission/evidence/cp2-verification.txt). Cơ chế này giữ version bất biến để rollback lấy đúng cấu hình đã chạy. Nhãn `production` có thể di chuyển giữa các version qua registry.
- Đã có ảnh input/output của cả hai trace T006 và T012, cùng [ảnh danh sách trace lọc theo version v1](../../submission/evidence/cp2-version-filter.png). Ảnh thể hiện `v1-417e8368` được chọn trong bộ lọc Version và danh sách các lượt triage/baseline. Các lượt baseline của CP4 cũng dùng cùng version v1, nên ảnh có thể chứa nhiều lần chạy, không chỉ riêng 20 ticket của baseline CP2; số liệu CP2 lấy từ report `eval-main-9a3d9018` ở trên.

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

**GitHub:** [PR #1](https://github.com/Rising-Apocalypse/K5-Track2-DAY26-NguyenTrungAnh-2A202603413-LLMOps-AgentOps-Release-Observability/pull/1). Workflow đang active nhưng sự kiện tạo PR không sinh run; đã kích hoạt `workflow_dispatch` có sẵn trên đúng nhánh `cp4-release-v2`, candidate `release/bundles/v2.yaml`. [Run 48953081305](https://github.com/Rising-Apocalypse/K5-Track2-DAY26-NguyenTrungAnh-2A202603413-LLMOps-AgentOps-Release-Observability/actions/runs/48953081305) thành công, job gate chạy test và eval gate. [Log GitHub Actions](../../submission/evidence/cp4-github-actions.txt), [log local CI](../../submission/evidence/cp4-ci-local.txt). Đã lưu [ảnh Actions Success](../../submission/evidence/cp4-actions-success.png): workflow chạy thủ công trên commit `efb0a71`, nhánh `cp4-release-v2`, status Success, tổng 18 giây, job gate 8 giây. [Ảnh PR #1](../../submission/evidence/cp4-pr-checks-empty.png) thể hiện PR đã merge nhưng Checks = 0; run thủ công không được gắn thành check trên PR. Vì vậy ảnh Actions này chứng minh CI thành công, chưa đáp ứng chính xác yêu cầu ảnh PR có check xanh. PR đã merge lúc 15:38:05 ngày 12/12/2026 (GMT+7), merge commit `3d7d365`; cần báo rõ giới hạn bằng chứng này khi nộp bài. Rà soát bổ sung: đã chạy lại workflow trên commit cuối `21db48c` của nhánh CP4; [run 48956563041](https://github.com/Rising-Apocalypse/K5-Track2-DAY26-NguyenTrungAnh-2A202603413-LLMOps-AgentOps-Release-Observability/actions/runs/48956563041) thành công sau merge ([log](../../submission/evidence/cp4-final-head-check.txt)), nhưng API PR #1 vẫn trả danh sách check rỗng. Do đó chưa thể quy nguyên nhân chỉ cho việc chạy trên commit cũ và không coi run bổ sung là bằng chứng PR check xanh trước merge.

**So sánh cùng ticket T006:**

| Bundle | Trace ID | Output và kết quả |
|---|---|---|
| v1, version `v1-417e8368` | `2798692a497d87de774ac934dff3ae46` | `hoan_tien`, `P2`, `escalate=true`; escalate sai, đúng 2/3 field. |
| v2 trong lần release, version `cand-dd2bca0b` | `c96e5cd04dd813750eff9d93f85459eb` | `hoan_tien`, `P2`, `escalate=false`; đúng cả 3 field. |

Các ID và output trên lấy từ report có `traced: true` và đã đối chiếu với [ảnh v1 trên Langfuse](../../submission/evidence/cp4-t006-v1.png), [ảnh v2 trên Langfuse](../../submission/evidence/cp4-t006-v2.png). Hai ảnh có cùng ticket T006 và cùng input: v1 trả `escalate=true`, v2 trả `escalate=false`, phù hợp nhãn chuẩn `false`. Category `hoan_tien` và priority `P2` giữ đúng ở cả hai bản. V1 hiển thị 239 tokens, v2 382 tokens; prompt dài hơn làm tăng lượng token. Ảnh v2 hiển thị score `json_valid=1.00`; kết luận đúng 3/3 field dựa trên report candidate, không suy ra từ riêng score JSON hợp lệ. T012 vẫn sai priority/escalate trong v2: đây là phần chất lượng còn hạn chế (v2 đạt 95% ở mỗi field này, chưa đạt 100%).

## 6. CP5 — Báo cáo sự cố hotfix

Ticket diễn tập: `INC-20261212-005`. Đây là sự cố giả lập trên mock LLM của lab; thời gian dưới đây là giờ thực hiện, không phải 23h trong tình huống đề bài. Dataset `ds-636b44f986`, 20 ticket được chấm đầy đủ, coverage 100%.

### Timeline (GMT+7, ngày 12/12/2026)

| Thời điểm | Sự kiện | Bằng chứng |
|---|---|---|
| Trước 15:52 | `make-fault` sinh v3-hotfix từ production v2; diff chỉ ra temperature 0.2 → 1.3. Mở PR #2, không merge. | [Log make-fault](../../submission/evidence/cp5-make-fault.txt), [diff](../../submission/evidence/cp5-diff.txt) |
| 15:52:01 | Workflow trên nhánh hotfix thất bại ở bước eval gate; test vẫn pass. | [Run 48954532830](https://github.com/Rising-Apocalypse/K5-Track2-DAY26-NguyenTrungAnh-2A202603413-LLMOps-AgentOps-Release-Observability/actions/runs/48954532830), [log CI](../../submission/evidence/cp5-github-actions.txt) |
| 15:52:05 | FAIL → BLOCKED, `rel-731ac6c1f5`; candidate đăng ký v3, production giữ v2. | [Log BLOCKED](../../submission/evidence/cp5-release-blocked.txt) |
| 15:53:09 | FAIL + override hợp lệ → OVERRIDE-PROMOTED, `rel-23978cf9f5`; production tạm chuyển v3. | [Log override](../../submission/evidence/cp5-release-override.txt) |
| Khoảng 15:53:09–15:53:12 | Eval production v3 xác nhận regression, score 63,3333%. | [Report production](../../submission/reports/cp5-production-regression.json), [log quan sát](../../submission/evidence/cp5-production-regression.txt) |
| 15:53:12 | ROLLBACK → rolled-back, `rel-95c769011b`; production về v2. | [Log rollback](../../submission/evidence/cp5-rollback.txt), [audit](../../release/audit_log.jsonl) |

### Nguyên nhân và tác động

`make-fault` sinh [v3-hotfix.yaml](../../release/bundles/v3-hotfix.yaml), commit message “Tăng độ sáng tạo cho phần summary gửi khách”, digest `sha256:6d9846eb57c8fd3e`. Đối chiếu với v2 (`sha256:dd2bca0bb6da922e`), trường pinned khác duy nhất là `params.temperature`: **0.2 → 1.3**; max_tokens vẫn 256, model/prompt/tool schema giữ nguyên. Do đó lời mô tả “tăng sáng tạo summary” đã làm thay đổi cả kết quả phân loại của cấu hình này, không chỉ summary.

| Metric | v2 baseline | v3 hotfix |
|---|---|---|
| Score | 93,3333% | 63,3333% |
| Category | 90% | 60% |
| Priority | 95% | 65% |
| Escalate | 95% | 65% |
| JSON valid | 100% | 100% |
| Tool error | 0% | 0% |
| P95 latency mô phỏng | 1119,6 ms | 1119,6 ms |
| Cost/item mô phỏng | $0,000086 | $0,000086 |

Nguồn: [baseline lúc block](../../submission/reports/rel-731ac6c1f5-baseline.json), [candidate lúc block](../../submission/reports/rel-731ac6c1f5-candidate.json), [gate lúc block](../../submission/reports/rel-731ac6c1f5-gate.json). Candidate mất 30 điểm phần trăm ở mỗi field và score tổng; số field dự đoán đúng giảm 56/60 → 38/60. Gate tính đủ 5 check: chỉ `score_drop=0.3 > 0.02` hỏng; JSON/tool/latency/cost đều đạt. `json_valid=100%` không có nghĩa nội dung phân loại đúng. Với dữ liệu lần chạy này, temperature cao chưa làm hỏng JSON nhưng đã gây regression nội dung.

Hai chuỗi bằng chứng trace từ lần BLOCKED, lọc version `cand-6d9846eb` và metadata bundle digest tương ứng:

| Ticket | Trace v2 baseline | Trace v3 candidate | Biểu hiện |
|---|---|---|---|
| T006 | `2e9b122363bf591878d67d68b2282fc8` | `089246d910a988409670a303dbcc823b` | Yêu cầu hoàn tiền: v2 `hoan_tien/P2/escalate=false` đúng cả ba field; v3 đổi escalate thành true, chuyển cấp thừa. |
| T025 | `b23319b0032b8d8d1b59fc045f8b1612` | `27d625b408196fc60380f654a92c71f8` | Sai địa chỉ: v2 `sai_dia_chi/P2/escalate=false` đúng cả ba; v3 `hang_hong/P1/escalate=true` sai cả ba. |

Các trace ID/output và kết quả chấm lấy từ report có `traced: true`. Chọn T006 và T025 vì v2 đúng cả ba field ở hai ticket này, còn hotfix tạo lỗi mới: T006 chuyển cấp thừa, T025 sai cả loại sự cố, ưu tiên và chuyển cấp. Chúng minh họa regression do thay đổi bundle trên cùng input, không thay thế thống kê toàn bộ 20 ticket. Sau override, production dùng version `v3-6d9846eb`; trace T006 `8b970c8439d2ba0dc25ac13b5f480afb`, T025 `9d7707229e26deb4c5c5acd73b4f3f89` trong report production tái hiện cùng lỗi. Đã có [ảnh production T006](../../submission/evidence/cp5-production-t006.png) và [ảnh production T025](../../submission/evidence/cp5-production-t025.png), khớp hai ID production này. T025 hiển thị `field_accuracy=0.00`; T006 hiển thị `json_valid=1.00`, chỉ xác nhận JSON hợp lệ, còn lỗi escalate được đối chiếu với nhãn chuẩn/report.

### Policy, override và rollback

Nếu chỉ giữ hai ngưỡng tuyệt đối hiện có trong policy (`json_valid_rate ≥ 0.95`, `tool_error_rate ≤ 0.05`) thì hotfix này **không bị bắt**: JSON 1.0, tool error 0.0. Hai ratio latency/cost cũng bằng 1.0. Check score tương đối mới phát hiện giảm 30 điểm phần trăm; không giả định thêm ngưỡng score tuyệt đối mà policy chưa có.

Override dùng tên được policy cho phép `emergency-promotion-v1`, ticket `INC-20261212-005`, reason: `CP5 simulated sales emergency: temporarily promote reviewed hotfix under INC-20261212-005; monitor and rollback on known regression`. Gate vẫn ghi FAIL, action chuyển thành `override-promoted`, không làm giả kết quả gate thành PASS. Cần giới hạn người được override, lý do/ticket bắt buộc, người duyệt độc lập, thời hạn áp dụng, theo dõi metric và điều kiện rollback cụ thể. Đây là đề xuất kiểm soát vận hành; code lab chỉ thực hiện kiểm tra name/reason/ticket và audit.

```sh
.venv/bin/python src/run.py release --candidate release/bundles/v3-hotfix.yaml
.venv/bin/python src/run.py release --candidate release/bundles/v3-hotfix.yaml --override emergency-promotion-v1 --reason "CP5 simulated sales emergency: temporarily promote reviewed hotfix under INC-20261212-005; monitor and rollback on known regression" --ticket INC-20261212-005
.venv/bin/python src/run.py eval --label production --out submission/reports/cp5-production-regression.json
.venv/bin/python src/run.py rollback --to-version 2 --reason "CP5: observed score 63.33% versus v2 93.33%; restore known-good immutable v2 bundle" --ticket INC-20261212-005
```

Rollback đo bằng wall clock của tiến trình CLI: **0,734 giây**, bao gồm khởi động Python và cập nhật nhãn Langfuse. Chỉ cần registry có version đích, bundle v2 nguyên vẹn, reason và ticket; không sửa bundle, không build/deploy lại code và không chạy eval trong bước rollback. Production cuối là v2 với digest gốc `sha256:dd2bca0bb6da922e`. Các dòng audit cũ được giữ nguyên, bổ sung đúng `blocked`, `override-promoted`, `rolled-back`.

Phòng ngừa: review thay đổi decoding như thay đổi hành vi release; giữ eval gate so với baseline, kiểm đủ mẫu/coverage, xem metric từng field và các ticket nhạy cảm; bắt buộc check CI trước merge; giữ registry/version bất biến và diễn tập rollback. Không bỏ qua suy giảm chất lượng chỉ vì JSON còn hợp lệ hoặc cost không tăng.

**PR hotfix:** [PR #2 — không merge](https://github.com/Rising-Apocalypse/K5-Track2-DAY26-NguyenTrungAnh-2A202603413-LLMOps-AgentOps-Release-Observability/pull/2). Run `48954532830` được kích hoạt bằng workflow_dispatch, có check run `gate` kết luận failure trên commit `bbf181d`; API check suite ghi liên quan PR #2. Khi rà soát cuối, PR #2 đã có check `gate` với conclusion FAILURE trên HEAD `46ea52e`; [run 48955453714](https://github.com/Rising-Apocalypse/K5-Track2-DAY26-NguyenTrungAnh-2A202603413-LLMOps-AgentOps-Release-Observability/actions/runs/48955453714) có event `pull_request`. Đã lưu [log check PR](../../submission/evidence/cp5-pr-check-failure.txt). Trước đó check chưa hiện trong CLI; nay đã xác nhận qua API, và đã có [ảnh giao diện PR check đỏ](../../submission/evidence/cp5-pr-red-check.png). Ảnh thể hiện PR #2 Open và `eval-gate / gate (pull_request)` failing trên commit `46ea52e`. Cảnh báo conflict ở file báo cáo là trạng thái riêng phát sinh khi main đã đổi tên báo cáo, không phải nguyên nhân của regression/gate FAIL được ghi trong log run. Đã có [ảnh danh sách Actions](../../submission/evidence/cp5-actions-failure.png) thể hiện hai run đỏ của nhánh hotfix và run xanh CP4. Ảnh này không phải giao diện Checks của PR; đã bổ sung ảnh PR check đỏ ở trên và [ảnh lọc version candidate](../../submission/evidence/cp5-candidate-version-filter.png), thể hiện `cand-6d9846eb` được chọn với danh sách `triage:candidate`. Danh sách có các lần candidate eval của BLOCKED và override; số liệu cụ thể và ID từng lần được đối chiếu theo report/audit.

## 7. Bonus

### B1 — Canary giữ cohort theo session

Đã cài `StickyRouter.assign` và `abort` trong [canary.py](../../src/lab/canary.py). Session mới được gán theo bucket hash và tỷ lệ hiện tại, rồi lưu vào `assignments`. Các lượt sau luôn đọc assignment cũ, kể cả sau khi tăng tỷ lệ hoặc abort. `abort()` đánh dấu dừng, đặt tỷ lệ về 0 và trả danh sách session canary đang mở đã sắp xếp để bên vận hành drain. `end_session()` giải phóng assignment khi ticket đóng. Không xóa assignment của session canary ngay lúc abort vì sẽ đổi cohort giữa hội thoại.

[Test riêng](../../tests/test_my_canary.py) có 4 test:

- Tăng tỷ lệ 5% → 25% → 50%, rồi giảm 0%/tăng 100%: session đã mở không đổi cohort. Chọn cả session có bucket trong khoảng 5–24 và 25–49 để bắt lỗi xét lại tỷ lệ mỗi lượt.
- Bucket đúng bằng tỷ lệ được gán stable (điều kiện là `<`); sau khi đóng session, lượt mở lại được gán theo tỷ lệ mới.
- Abort trả drain list sắp xếp, bỏ session đã đóng; giữ cohort canary của session đang mở, session mới luôn stable dù đặt tỷ lệ cao lại khi cờ aborted còn bật; drain giảm khi session kết thúc.
- Lượt tiếp theo của cùng session không được tính lại bucket.

Đã kiểm tra test tăng tỷ lệ thực sự thất bại nếu thay `assign` trong bộ nhớ bằng cách xét bucket theo tỷ lệ ở mỗi lượt, sau đó khôi phục hàm thật. [Log canary](../../submission/evidence/bonus-canary.txt): 100 session giả lập ở tỷ lệ 5% có 5 session canary; tăng lên 25% và 50% làm **0 session cũ đổi cohort**; abort trả 5 session để drain, session mới vào stable. Đây là phép thử router trong bộ nhớ, không phát hành bundle hay tạo audit release mới.

Hash ổn định chỉ đảm bảo bucket không đổi, chưa đảm bảo cohort không đổi: session có bucket 17 ở tỷ lệ 5% là stable nhưng ở tỷ lệ 25% sẽ thành canary nếu tính lại mỗi lượt. Lưu cohort một lần mới bảo đảm yêu cầu sticky. Router của lab lưu cohort trong một tiến trình; triển khai thực tế cần lưu assignment bền vững/chia sẻ giữa các worker và giữ mapping cohort → bundle nhất quán trong thời gian session còn mở.

### B2 — Drift đầu vào

Đã cài `psi` trong [drift.py](../../src/lab/drift.py): lấy hợp key của hai phân bố, category thiếu coi là 0, áp sàn epsilon `1e-4` trước khi tính `(actual - expected) * ln(actual / expected)`. Không tự chuẩn hóa lại sau khi áp sàn, đúng đặc tả. [Test PSI](../../tests/test_my_drift.py) kiểm phân bố giống nhau cho PSI 0, công thức với một thay đổi biết trước, tính đối xứng, category thiếu/giá trị 0 và các mốc phân loại stable/watch/drift.

```sh
.venv/bin/python src/run.py drift
.venv/bin/python src/run.py eval --label production --dataset peak --out submission/reports/bonus-v2-peak.json
```

[Log drift](../../submission/evidence/bonus-drift.txt) cho **PSI = 0,5499594547 → drift**, lớn hơn 0,2:

| Category | Bộ main cá nhân | Toàn bộ peak |
|---|---|---|
| giao_tre | 40% | 57,5% |
| hang_hong | 30% | 5% |
| sai_dia_chi | 15% | 17,5% |
| hoan_tien | 10% | 10% |
| khac | 5% | 10% |

Lệnh `drift` có sẵn so **20 ticket main cá nhân với toàn bộ 40 ticket peak**, dùng category gold. Lệnh eval peak chọn **20 ticket peak theo MSSV**, dataset `ds-1e8f79304d`; do đó không được coi bảng phân bố drift là phân bố của đúng 20 ticket eval peak.

Giữ nguyên production v2, digest `sha256:dd2bca0bb6da922e`, so sánh [baseline v2 main](../../submission/reports/rel-731ac6c1f5-baseline.json) với [report peak](../../submission/reports/bonus-v2-peak.json), mỗi eval 20 mẫu và coverage 100%:

| Metric | Main | Peak |
|---|---|---|
| Score | 93,3333% | 83,3333% |
| Category / priority / escalate | 90% / 95% / 95% | 85% / 80% / 85% |
| JSON valid | 100% | 95% |
| Tool error | 0% | 0% |
| P95 latency mô phỏng | 1119,6 ms | 1133,2 ms |
| Cost/item mô phỏng | $0,000086 | $0,000086 |

Report peak có `traced: true`, version `v2-dd2bca0b` và trace ID từng ticket. [Tóm tắt peak đọc từ report](../../submission/evidence/bonus-peak-summary.txt). Score giảm **10 điểm phần trăm dù bundle không đổi**: tập ticket và phân bố đầu vào khác, nên metric theo tập cũng khác. Trong mock LLM, kết quả cố định theo ticket; dữ liệu peak dùng ticket khác. Không thể chỉ từ PSI kết luận drift là nguyên nhân duy nhất của mức giảm 10 điểm hoặc suy ra quan hệ nhân quả cho hệ thống thực tế.

Đề xuất cảnh báo: PSI < 0,1 là stable; 0,1–0,2 là watch; > 0,2 là drift theo quy ước lab (đúng 0,2 vẫn watch). Trong vận hành, dùng cửa sổ có đủ mẫu, so với baseline cùng mùa/khung giờ, yêu cầu lệch kéo dài qua ít nhất hai cửa sổ trước khi báo động để giảm nhiễu từ mẫu nhỏ. Kết hợp cảnh báo PSI với score/accuracy từng field, JSON valid và coverage; score giảm hơn 2 điểm phần trăm là ngưỡng tham chiếu theo policy lab. Tăng mẫu để xác nhận thay vì tự rollback chỉ do PSI cao. Phân bố gold của lab cần nhãn; hệ thống thật phải tính đến độ trễ gán nhãn hoặc dùng đặc trưng đầu vào quan sát được.

Kiểm tra cuối: **80 test pass** gồm test công khai và test tự viết; [log test](../../submission/evidence/bonus-tests.txt). Kết quả test ẩn do coach chạy, chưa được xác nhận tại đây.

## 8. Khó khăn và cách xử lý

- Lỗi đã gặp (log đã che key), nguyên nhân, cách xử lý:
  - CP1: lần chạy trước gặp `429 RESOURCE_EXHAUSTED` từ Gemini. Chưa lưu được log đầy đủ nên chưa kết luận giới hạn theo phút hay theo ngày. Lần chạy thành công sau đó dùng `gemini-3.5-flash-lite` (thể hiện ở output trong ảnh danh sách trace) và tạo được bốn trace lúc khoảng 14:49 ngày 12/12/2026. Chưa có bằng chứng đủ để kết luận nguyên nhân lỗi quota đã hết.

## 9. Tự đánh giá

- Tự đánh giá theo C1–C6 và bonus: đã thực hiện CP1–CP5 và B1/B2, 80 test cục bộ pass; report eval được kiểm tra tái lập. Chưa chốt điểm số vì còn thiếu một số ảnh theo rubric và chưa biết kết quả test ẩn; xem [checklist cuối](../../submission/evidence/submission-review.md). Về mức độ hiểu, tôi hiểu luồng chính nhưng cần ôn code và các trường hợp biên, chưa tự nhận đã giải thích thành thạo mọi phần.
- Điều tôi học được: toàn bộ nội dung của lab đều mới với tôi, đặc biệt đây là lần đầu tôi biết đến Google ADK. Qua lab, tôi bước đầu hiểu luồng tạo trace, đánh giá một phiên bản, chặn bản lỗi và rollback. Tôi cần tiếp tục đọc lại code và thử các trường hợp biên để hiểu chắc hơn.

## 10. Tài liệu tham khảo

- Tài liệu đã dùng: README.md, CHECKPOINTS.md, RULES.md, RUBRIC.md, SUBMISSION.md, src/README.md và docstring các hàm trong repo; [Langfuse Google ADK cookbook/integration](https://langfuse.com/integrations/frameworks/google-adk).
- Công cụ AI đã dùng, dùng cho phần nào:
  - OpenAI Codex: hỗ trợ cài đặt TODO CP1, hàm `compute_digest` CP2, cài `decide` CP3, `decide_and_record` CP4, bundle v2 và test biên, hỗ trợ chạy diễn tập CP5 và tổng hợp báo cáo sự cố từ diff/report/audit, cài canary/PSI và viết test bonus, chạy kiểm tra, tổng hợp baseline CP2 và hai thử nghiệm CP3 từ report/log sinh bởi CLI. Người nộp cần tự kiểm tra và giải thích code, metric cùng trace.
