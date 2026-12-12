# Rà soát trước khi nộp

Đã kiểm tra: 80 test pass; 13 report eval chạy lại khớp metric/output; gate release chạy lại khớp; digest registry đúng; hotfix đúng theo MSSV; production cuối v2; đủ 5 trạng thái audit; file đề được bảo vệ giữ nguyên; `.env` không được track. Chi tiết tại `final-verification.txt` và `bonus-tests.txt`.

Báo cáo: `report/individual/2A202603413_NguyenTrungAnh.md`.

## Còn cần học viên hoàn thiện

- Đã bổ sung nhận xét cá nhân do học viên cung cấp: mọi nội dung đều mới, lần đầu biết Google ADK; hiểu luồng chính và cần ôn code/trường hợp biên. Chưa chốt điểm tự chấm bằng số vì bằng chứng còn thiếu. Email không cung cấp; tài liệu không quy định đây là mục bắt buộc riêng.
- CP2: đã bổ sung ảnh danh sách Langfuse lọc version `v1-417e8368` tại `cp2-version-filter.png`; không còn thiếu ảnh này.
- CP4: ảnh PR có check xanh vẫn thiếu. PR #1 Checks=0; ảnh Actions Success và log đã có. Chạy lại trên HEAD cuối 21db48c cũng Success (run 48956563041) sau merge nhưng PR vẫn không hiện check; đây là giới hạn bằng chứng cần báo coach.
- CP5: đã có ảnh PR #2 Open với check đỏ `eval-gate / gate (pull_request)` tại `cp5-pr-red-check.png`. Conflict báo cáo là trạng thái riêng, không phải nguyên nhân gate FAIL; PR này không dùng để merge.
- CP5: đã có ảnh lọc candidate version `cand-6d9846eb` tại `cp5-candidate-version-filter.png`. Hai trace candidate minh họa lỗi được ghi trong report: T006 `089246d910a988409670a303dbcc823b`, T025 `27d625b408196fc60380f654a92c71f8`; ảnh input/output riêng đang có là production sau override. Có thể bổ sung ảnh riêng hai candidate trace để bằng chứng trực tiếp hơn.
- Tự nộp link repo trên LMS; chưa xác nhận đã nộp. Deadline 23:59 GMT+7 ngày học Day26 theo LMS; ảnh LMS người dùng cung cấp ghi cùng quy tắc.

## Ghi chú lưu bài trên main

Người dùng đã xác nhận đưa CP5 và bonus lên main để nộp, bao gồm hotfix làm hiện vật tái lập. Đây là lưu sản phẩm bài lab; registry vẫn giữ production v2. PR hotfix #2 không được merge. Không sửa JSON do CLI sinh hoặc nội dung bundle đã đăng ký.

Ảnh trace là một phương án chia sẻ cho coach theo SUBMISSION.md; các trace bổ sung chưa có ảnh/public link riêng nên cần bảo đảm coach xem được bằng chứng cần chấm.
