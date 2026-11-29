# Báo cáo chính của coursework

Ngày28/11/2026. Báo cáo chính tổng hợp đề,phương pháp,dữ liệu,thực nghiệm,phân tích lỗi và demo của nhóm; không phải chỉ là nhật ký audit.

## File để đọc và chỉnh sửa

- [Word](../reports/00_Coursework_Main_Report.docx): bản chỉnh sửa khi cần bổ sung thông tin bìa hoặc định dạng của trường.
- [PDF](../reports/00_Coursework_Main_Report.pdf): bản đọc/in được xuất từ nội dung chính.
- [Markdown](../reports/00_Coursework_Main_Report.md): nguồn nội dung, bảng và liên kết trong repository.
- [HTML](../reports/00_Coursework_Main_Report.html): bản trung gian để xuất PDF, mở local cùng thư mục figures.

Bìa dùng “Nhóm 4” vì chưa có thông tin chính thức về tên trường,lớp,giảng viên và tên thành viên cho bản bìa. Không tự điền dữ liệu cá nhân. Các vai trò TV1–TV6 vẫn được mô tả trong phần phân công.

Báo cáo giữ kết quả model gốc tách khỏi residual sau phát triển trên test cũ. Các bảng tự động lấy từ CSV đã có provenance; hình dùng dữ liệu/logs/screenshot API thật. Không train lại hoặc thay metric để viết báo cáo. Thông tin máy khác/quyền dữ liệu chưa xác nhận vẫn được ghi đúng trạng thái.

## Tái xuất

Đọc Word/PDF không cần Python. Muốn xuất lại, dùng môi trường riêng cho công cụ trình bày để không thay dependencies model:

```powershell
py -3.13 -m venv .venv/tv6_report
.venv/tv6_report/Scripts/python.exe -m pip install -r scripts/requirements-report-lock.txt
```

Hình và bảng cần snapshot cùng các logs nghiên cứu gốc đã được nghiệm thu. Lệnh tham chiếu tại workspace hiện có:

```powershell
.venv/tv4_clean/Scripts/python.exe scripts/build_coursework_report_assets.py
.venv/tv6_report/Scripts/python.exe scripts/export_coursework_report.py --pdf
```

Lệnh đầu đọc data,CSV và history; không gọi training. Lệnh sau tạo Word/HTML và dùng Chrome headless đã cài để in PDF. Không cần Chrome nếu bỏ `--pdf`. Máy nhận chỉ có gói runtime web có thể thiếu research logs để dựng lại hình; các bản báo cáo đã xuất vẫn đọc được.

Nội dung giữa các marker `BEGIN:AUTO`/`END:AUTO` là bảng/số liệu sinh từ nguồn, không sửa tay để thay kết quả. Các đoạn văn ngoài marker có thể biên tập; sau đó xuất lại để Word/PDF khớp nguồn Markdown. Nếu bìa thay đổi, sửa Markdown rồi tái xuất.

Receipt nguồn/hình/export và các trang PDF dùng rà bố cục được lưu tại `logs/audit/tv6_report_20261128/`. Chưa tự commit/push bản báo cáo mới trong tác vụ viết báo cáo.
