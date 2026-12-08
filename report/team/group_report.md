# Báo cáo nhóm Day 22 OMS

## Seat map và bộ dữ liệu

- **Ca và gói:** ca sáng `class-a`, gói `class-a-student`, 20 ảnh `d22_wa01.jpg`–`d22_wa20.jpg` (kích thước 960×640). Gói được cài bằng `install-pack`; `qc/pack_manifest.jsonl` giữ nguyên như lệnh tạo.
- **Phạm vi:** OMS trên 20 ảnh; Pose 17 trên 8 ảnh `pose_required=true`: `d22_wa01`, `d22_wa03`, `d22_wa04`, `d22_wa05`, `d22_wa08`, `d22_wa09`, `d22_wa13`, `d22_wa20`. Prelabel `work_noisy.xml` chỉ dùng làm điểm xuất phát cho `d22_wa11`–`d22_wa20`.
- **Seat map:** `config/seat_maps/zoe_rear.json` (`zoe_rear_v1`, camera hàng sau Renault Zoe). Trái ảnh = `S3`, giữa = `S4`, phải ảnh = `S5`; `S1`/`S2` là `not_present`. Ghế gán theo chỗ hông đặt trên bệ ghế. Trong 20 ảnh không có người ngồi giữa nên bản cuối chỉ dùng `S3` và `S5`.
- **Giấy phép:** ảnh render tổng hợp SVIRO, `CC-BY-NC-SA-4.0` (`data/licenses/SVIRO.md`, `docs/DATA_USAGE.md`). Ảnh lớp, gói ZIP và prelabel giữ trên máy, không đưa vào fork.

## Before/after và ca khó

**Bản before** = lượt gán đầu của A (`d22_wa01`–`05`), B (`d22_wa06`–`10`, pose `wa08`, `wa09`, `wa13`, `wa20`) và C (`d22_wa11`–`20`), ghép nguyên trạng. **Bản after** = before sau khi reviewer (E) sửa theo `qc/review_log.csv`.

| | n_images | n_boxes | n_poses | ERROR | REVIEW |
|---|---:|---:|---:|---:|---:|
| `reports/noisy` (prelabel) | 10 | 19 | 0 | 3 | 1 |
| `reports/before` | 20 | 41 | 9 | 2 | 8 |
| `reports/after` | 20 | 41 | 9 | **0** | 8 |

- ERROR ở before: `E_SEAT_LAYOUT` `d22_wa11.jpg` (`865da63d190cf090-b2`, seat `S1` còn sót từ prelabel → `S3`) và `E_POSE_GEOM` `d22_wa09.jpg` (`bfbfd55b1e3ce714-p1`, điểm 14 y=640.03 → 639.50).
- REVIEW ở before: 6 `R_CHILD_REVIEW_FLAG` (`wa08`, `wa13`, `wa15`, `wa17`, `wa18`, `wa20`) đã bật `can_review`. 8 REVIEW còn lại ở after đều là `R_PENDING` của 8 box trẻ, đúng chủ đích.
- **Gán độc lập lần hai (D):** OMS trên `wa08`, `wa11`, `wa13`, `wa15`, `wa17` (14 box) và Pose trên `wa08`, `wa13`, `wa20` (4 skeleton). Cả 14 box ghép được với lượt 1 (IoU 0.94–1.00), lớp và `age` khớp 100%. Bất đồng chính: D đảo `S3`/`S5` trên toàn bộ 14 box và trên skeleton `wa08` (2) và `wa20`. Lỗi này có hệ thống (D đặt ghế theo trái/phải của người ngồi chứ không theo phía ảnh). Reviewer chốt ghế theo seat map, giữ bản lượt 1. Pose B và D lệch trung bình 7.5–23.8 px trên các điểm visible.
- **Prelabel đã sửa (C):** `wa12`, `wa16`, `wa19` có vật bị gán `person` → `item`; `wa15` trẻ bị gán adult → child; `wa14` box person thừa bị xóa; `wa18`, `wa20` bổ sung trẻ bị thiếu.
- **Belt:** không ảnh nào thấy dây chéo vai–hông. Reviewer đổi `wa09` và `wa12` (thân trên trong bóng tối) sang `unknown`.
- **Pose chưa đủ scope:** `d22_wa05.jpg`. Trẻ trong nôi chìm trong bóng tối, không thấy mốc đầu ID 1–5 và dưới 6 điểm visible → `OUT_OF_SCOPE`. Giữ box OMS (`ccd364e53932983f-b2`), không vẽ skeleton. `d22_wa03` người trái ảnh cúi gập chỉ đạt đúng 6 visible (`IN_SCOPE` sát ngưỡng) nên vẫn giữ skeleton.

## QC và quyết định bàn giao

- Phiếu QC: [`qc/qc_form.csv`](../../qc/qc_form.csv). Cả 8 mục đều `yes`, kèm ảnh và mã annotation.
- Review log: [`qc/review_log.csv`](../../qc/review_log.csv). 26 dòng gồm lỗi checker, bất đồng giữa hai lượt gán, sửa prelabel và ca pose ngoài scope.
- **Đề xuất: Release.** Căn cứ: bản after 0 ERROR và qua `verify-submission`. Lượt gán độc lập cho thấy box, lớp và tuổi ổn định (14/14 cặp IoU ≥ 0.94). Bất đồng duy nhất là ghế bị đảo, đã giải quyết bằng seat map. Mọi trẻ đã có box và `can_review`. Phiếu QC đủ bằng chứng.
- **Rủi ro còn lại:** `belt` chỉ dựa trên quan sát vì gold chưa có nhãn belt; ảnh tối (`wa05`, `wa09`, `wa12`, `wa16`) có thể lệch IoU so với gold. Nếu Coach đối chiếu gold thấy tỷ lệ lỗi box > 5% hoặc thuộc tính < 98%, nhóm chuyển sang Hold/Rework theo RUBRIC.

## Phân công và lệnh chạy lại

Phân công: [TEAM.md](../../TEAM.md). Bản after được ghép và sửa bằng `src/merge_review.py` từ các export CVAT của từng thành viên (thư mục export riêng, không nộp). Mọi thay đổi in ra màn hình và được ghi lại trong review log.

```text
python -m pip install -r requirements.txt
python -m pytest -q
python -m oms_lab preflight --config config/lab.yaml
python -m oms_lab install-pack --pack "../class-a-student"
python src/merge_review.py <thu_muc_export_thanh_vien> .

python -m oms_lab normalize --input data/prelabels/work_noisy.xml --manifest work/images.jsonl --out work/noisy
python -m oms_lab check --input work/noisy --out reports/noisy --config config/lab.yaml
python -m oms_lab normalize --input exports/before --manifest work/images.jsonl --out work/before
python -m oms_lab check --input work/before --out reports/before --config config/lab.yaml
python -m oms_lab normalize --input exports/after --manifest work/images.jsonl --out work/after
python -m oms_lab check --input work/after --out reports/after --config config/lab.yaml --fail-on-confirmed-errors
python -m oms_lab compare --before reports/before --after reports/after --out reports/compare

python -m oms_lab strip-metadata
python -m oms_lab verify-submission
```
