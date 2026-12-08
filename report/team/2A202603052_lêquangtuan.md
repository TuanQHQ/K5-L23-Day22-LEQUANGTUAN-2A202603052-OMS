# Báo cáo cá nhân Day 22 OMS

- **Họ tên:** Lê Quang Tuân
- **MSSV / MSHV:** 2A202603052
- **Nhóm:** t054
- **Ca thực hành:** Ca sáng `class-a`
- **Phạm vi công việc:** Gán nhãn OMS và Pose 17, gán độc lập lần hai, kiểm chéo và chốt QC.

## Phần việc phụ trách

Tôi thiết lập môi trường `.venv`, chạy `pytest` và `oms_lab preflight`, rồi cài gói ảnh bằng `install-pack`. Khi phát hiện manifest của starter bị ghi đè lúc giải nén gói, tôi khôi phục `data/manifests/images.jsonl` từ Git và chạy lại lệnh để tạo `work/images.jsonl` và `qc/pack_manifest.jsonl`.

| Hạng mục | Phạm vi |
| --- | --- |
| OMS lượt đầu | 20 ảnh, từ `d22_wa01.jpg` đến `d22_wa20.jpg`. Riêng 5 ảnh đầu có 8 box, gồm 6 `person` và 2 `child_seat`. |
| Pose 17 lượt đầu | 8 ảnh trong phạm vi xử lý: `wa01`, `wa03`, `wa04`, `wa05`, `wa08`, `wa09`, `wa13`, `wa20`. Đánh giá từng người để xác định có đủ điều kiện gán skeleton hay không. |
| OMS độc lập lần hai | `wa08`, `wa11`, `wa13`, `wa15`, `wa17`. Tổng cộng 14 box, gồm 8 `person`, 5 `child_seat` và 1 `item`. |
| Pose 17 độc lập lần hai | `wa08`, `wa13`, `wa20`, tổng cộng 4 skeleton. |

## Đóng góp và kiểm chéo

Tôi đối chiếu box, lớp đối tượng, các thuộc tính `seat`, `age`, `belt`, `can_review` và các điểm Pose 17 cùng cờ `outside`/`occluded`. Cả 14 box của lượt độc lập đều ghép được với lượt đầu (IoU 0,94–1,00), lớp và `age` khớp hoàn toàn. Hai lượt Pose lệch trung bình 7,5–23,8 px trên các điểm nhìn thấy.

Ở lượt độc lập, tôi đã dùng trái/phải của người ngồi nên đảo `S3` và `S5` trên cả 14 box và 3 skeleton. Khi kiểm chéo, tôi rà lại 41 box và 9 skeleton theo `config/seat_maps/zoe_rear.json`. Seat map quy định `S3` ở bên trái ảnh, `S4` ở giữa và `S5` ở bên phải ảnh. Tôi lấy seat map làm căn cứ chốt nhãn ghế và giữ bản Pose lượt đầu.

- **`d22_wa03.jpg`:** Kiểm tra lại vai, hông và các mốc đầu của người đang cúi gập. Giữ skeleton ở trạng thái `IN_SCOPE` với 6 điểm nhìn thấy, 5 điểm bị che và 6 điểm ngoài khung.
- **`d22_wa04.jpg`:** Gán riêng `child_seat` và `person` với `age=child`, bật `can_review=true` và đối chiếu skeleton với box người tại ghế `S3`.
- **`d22_wa05.jpg`:** Tăng sáng để nhận diện trẻ trong nôi quay ngược ở `S3`. Giữ box `person` và `child_seat`. Pose của trẻ được ghi `OUT_OF_SCOPE` vì không thấy mốc đầu và có dưới 6 điểm nhìn thấy.
- **`d22_wa09.jpg`:** Giữ nhãn `child_seat` cho ghế trẻ em còn nhận diện được trong vùng tối và sửa lỗi tọa độ một điểm Pose.
- **`d22_wa11.jpg`:** Sửa nhãn ghế từ `S1` thành `S3` dựa trên vị trí hông ở bên trái ảnh. Bỏ cờ `occluded` vì người bị cắt bởi mép ảnh.
- **`d22_wa13.jpg`:** Gán ba đối tượng riêng biệt là trẻ (`person`), ghế trẻ em (`child_seat`) và vật dụng ở ghế bên cạnh (`item`).

## QC và bàn giao

Tôi ghép các bản xuất lượt đầu thành `exports/before/`, sau đó dùng `src/merge_review.py` để áp dụng các chỉnh sửa đã chốt và tạo `exports/after/`. Tôi chạy `normalize`, `check` và `compare` để kiểm tra kết quả.

| Chỉ số | Before | After |
| --- | ---: | ---: |
| Ảnh OMS | 20 | 20 |
| Box OMS | 41 | 41 |
| Skeleton Pose 17 | 9 | 9 |
| ERROR | 2 | 0 |
| REVIEW | 8 | 8 |

Tôi điền phiếu QC với 8 mục `yes` có bằng chứng và ghi 26 dòng trong nhật ký review. Tôi đề xuất **Release** vì bản cuối có 0 ERROR và cả 8 cờ REVIEW còn lại đều là `R_PENDING` của các box trẻ đã bật `can_review`.

## Bằng chứng

- Bản xuất trước và sau review: `exports/before/oms.xml`, `exports/before/pose.xml`, `exports/after/oms.xml`, `exports/after/pose.xml`.
- Kết quả checker: `reports/before/issues.csv`, `reports/after/issues.csv`.
- Hồ sơ QC: `qc/qc_form.csv`, `qc/review_log.csv`, `qc/pack_manifest.jsonl`.
- Mã annotation tiêu biểu: `865da63d190cf090-b2` (ghế tại `wa11`), `bfbfd55b1e3ce714-p1` (tọa độ Pose tại `wa09`), `7fceb871ac636a18-b2` (box trẻ tại `wa04`), `ccd364e53932983f-b2` (box trẻ tại `wa05`).
