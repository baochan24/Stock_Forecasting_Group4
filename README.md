# Stock Forecasting Group 4

**Dự báo giá cổ phiếu AAPL bằng mạng LSTM**  
*LSTM-Based Stock Price Forecasting: A Case Study on AAPL*

Coursework Deep Learning — Topic 4: dùng chuỗi giá quá khứ để dự báo giá phiên tiếp theo bằng LSTM; mở rộng dự báo nhiều bước và so sánh CNN với LSTM.

**Cập nhật: 29/11/2026.** Pipeline nghiên cứu, API và giao diện **AAPL Forecast Lab** đã được kiểm chứng local. Cài dependencies vào môi trường mới và chạy nguồn giải nén riêng đã đạt trên cùng máy; chưa có biên bản nghiệm thu từ máy thành viên khác.

## Đọc nhanh

- **Báo cáo chính:** [PDF](reports/00_Coursework_Main_Report.pdf) · [Word](reports/00_Coursework_Main_Report.docx) · [Markdown](reports/00_Coursework_Main_Report.md) — PDF có 28 trang, 13 bảng, 6 hình.
- **Cài và chạy:** [hướng dẫn cho thành viên](docs/TV6_Member_Setup_and_Run.md).
- **Người nhận kiểm gói bàn giao:** [quy trình và biên bản](docs/TV6_Member_Acceptance.md).
- **Trình bày demo:** [kịch bản AAPL Forecast Lab](docs/TV6_Frontend_Demo.md).
- **Kết luận và bằng chứng:** [audit toàn bài toán](reports/audits/TV6_Item10_Final_Audit.md) · [hoàn thiện bàn giao](reports/audits/TV6_Closure_and_Handoff.md).

## Bài toán và sản phẩm

| Thành phần | Phạm vi đã triển khai |
|---|---|
| Dữ liệu | Yahoo Finance qua yfinance; AAPL, 2015–2025, 2.766 phiên |
| Feature và target | Giá đóng cửa đã điều chỉnh (`adjusted_close`), USD; một feature |
| Input | 30 phiên đã quan sát, shape `(B,30,1)` |
| LSTM một bước | Một giá cho phiên tiếp theo, output `(B,1)` |
| LSTM năm bước | Direct multi-output, output `(B,5)`; không recursive |
| CNN 1D | Dự báo một bước để so sánh với LSTM |
| Persistence | Dự báo bằng giá cuối input; H5 lặp lại giá đó năm lần |
| Đánh giá | MAE/RMSE USD, cùng cohort, từng seed/horizon và tổng hợp |
| Demo | API, dữ liệu lịch sử, dự báo, so sánh, lỗi, nhật ký và trace LSTM |

Horizon tính theo **phiên giao dịch trong dataset**, không cộng ngày lịch. Đây là hệ thống nghiên cứu lịch sử, không phải bảng giá live hoặc công cụ giao dịch. API/frontend dùng model đã train; bấm **Chạy dự báo** không train hoặc fit scaler lại.

### AAPL Forecast Lab

![AAPL Forecast Lab chạy API thật: ngày gốc 16/06/2025, một phiên, seed42.](reports/figures/coursework_main/06_forecast_lab.png)

Ảnh là một ví dụ inference từ snapshot, không thay đánh giá toàn tập. Giao diện hỗ trợ:

- Chọn ngày gốc hợp lệ, 1 hoặc 5 phiên, phương pháp và seed 42/123/456; H5 tự bỏ CNN.
- Xem 30 input, vùng dự báo, actual và error ghép sau inference; tải CSV của request.
- Đọc metric toàn split hoặc khoảng ngày gốc; phân biệt từng seed, từng horizon và overall.
- Xem config/loss history/audit của run và trace LSTM đã đối chiếu với PyTorch.
- Nhật ký giữ tối đa 20 request thành công trong tab; tải lại trang sẽ mất.

## Kết quả và cách hiểu

### Model gốc — test đã khóa 2024–2025

Mạng báo trung bình ba seed 42/123/456; persistence là một quy tắc xác định. H1 có 502 mẫu; H5 có 498 windows và 2.490 sai số cho overall.

| Nhiệm vụ | Phương pháp | MAE USD | RMSE USD |
|---|---|---:|---:|
| H1 | Persistence | 2,476989 | 3,654583 |
| H1 | LSTM gốc | 10,896342 | 14,031708 |
| H1 | CNN gốc | 8,162562 | 10,073087 |
| H5 overall | Persistence | 4,632497 | 6,707243 |
| H5 overall | LSTM gốc | 12,603942 | 16,155448 |

**Persistence tốt hơn các model gốc trên test này.** Không đặt điều kiện LSTM bắt buộc thắng baseline để kết quả nghiên cứu được coi là hợp lệ.

### Residual — đánh giá sau phát triển trên test cũ

Sau phân tích lỗi, nhóm phát triển LSTM với input tương đối quanh giá cuối cửa sổ và target thay đổi giá. Nhánh này được phát triển **sau khi đã xem test cũ**, không phải bằng chứng trên holdout độc lập mới.

| Nhiệm vụ | LSTM residual MAE / RMSE USD | Persistence MAE / RMSE USD |
|---|---:|---:|
| H1 | 2,465892 / 3,652078 | 2,476989 / 3,654583 |
| H5 overall | 4,607636 / 6,682840 | 4,632497 / 6,707243 |

Residual cải thiện rõ so với LSTM gốc nhưng chỉ nhỉnh nhẹ persistence trên test đã quan sát. Chưa khẳng định vượt baseline bền vững, có ý nghĩa thống kê hoặc đem lại lợi nhuận.

Chi tiết: [tổng hợp](reports/tables/TV6_Final_Comparison.csv), [từng horizon](reports/tables/TV6_Final_Per_Horizon.csv), [từng seed](reports/tables/TV6_Final_Per_Seed.csv), [hash nguồn](reports/tables/TV6_Final_Tables_Provenance.json) và [báo cáo chính](reports/00_Coursework_Main_Report.md).

## Cài đặt và chạy nhanh

### 1. Nhận source và đúng artifacts

```powershell
git clone https://github.com/baochan24/Stock_Forecasting_Group4.git
cd Stock_Forecasting_Group4
```

**Clone Git chưa đủ để chạy web.** Dataset, scaler, checkpoint, sidecar kết quả và ZIP không nằm trong Git. Nhận đúng bộ artifacts từ leader, giữ nguyên đường dẫn tương đối và kiểm hash theo [hướng dẫn thành viên](docs/TV6_Member_Setup_and_Run.md).

Cách thuận tiện để demo là nhận **gói runtime web TV6 và checksum**, giải nén vào thư mục riêng; gói này đã có source/API/frontend/artifacts tương ứng nên không cần clone thêm trong thư mục giải nén. Không giải đè lên checkout đang làm việc. Gói mới nhất đã kiểm local là `TV6_Web_Handoff_20261128T035907772403Z.zip`; chưa có link tải công khai được xác nhận.

Release demo là `aapl-research-residual-v1`: sáu checkpoint LSTM residual H1/H5, ba checkpoint CNN H1 gốc, persistence, snapshot và scaler tương ứng. Cần cả sidecar `artifacts/releases/aapl-research-residual-v1-api-data/` và registry API. ZIP inference mục7 không phải gói web đầy đủ.

### 2. Tạo môi trường riêng

Cấu hình đã kiểm: **Windows 64-bit, CPython 3.13.7, CPU float64**. Không cần GPU, Docker, npm install hoặc train lại để mở demo. Chạy từ gốc project; nếu môi trường cùng tên đã tồn tại, kiểm trước để không ghi đè công việc khác.

```powershell
py -3.13 -m venv .venv/tv6_demo
.venv/tv6_demo/Scripts/python.exe -m pip install -r scripts/requirements-tv6-api-lock.txt
.venv/tv6_demo/Scripts/python.exe -m pip check
```

Lock API tham chiếu `scripts/requirements-tv4-lock.txt`; giữ cả hai file. Gọi trực tiếp interpreter nên không cần Activate.ps1 hoặc đổi execution policy.

Kiểm release inference khi đã có artifacts:

```powershell
.venv/tv6_demo/Scripts/python.exe scripts/verify_tv6_release.py
```

Nếu dùng gói web có `TV6_WEB_HANDOFF.json`, kiểm toàn bộ gói và lưu biên bản mới:

```powershell
.venv/tv6_demo/Scripts/python.exe scripts/verify_tv6_web_handoff.py --http --output logs/member_acceptance_01.json
```

Verifier từ chối ghi đè output cũ. Health200 riêng lẻ chưa chứng minh bộ model dùng được; readiness phải đạt. Không sửa manifest/hash hoặc tải dữ liệu mới để thay artifact thiếu.

### 3. Chạy API và frontend

Giữ hai terminal riêng mở, cùng ở gốc project:

```powershell
# Terminal1: API
.venv/tv6_demo/Scripts/python.exe scripts/run_tv6_api.py
```

```powershell
# Terminal2: frontend và proxy API local
.venv/tv6_demo/Scripts/python.exe scripts/run_tv6_frontend.py
```

- Giao diện: **http://127.0.0.1:5173**.
- Swagger: **http://127.0.0.1:8000/docs**.
- Health/readiness: `/api/v1/health`, `/api/v1/readiness` trên API8000.

Chờ nhãn **API sẵn sàng**, chọn ngày `2025-06-16`, H1 và cả ba phương pháp: có 3 dòng target `2025-06-17`. Chuyển H5 còn LSTM/persistence: có 10 dòng. Giá thẻ đầu là adjusted close tại ngày gốc, không phải giá thị trường hiện tại.

Không mở index.html bằng file:// hoặc Live Server; frontend cần proxy của script. Dừng bằng Ctrl+C; sau đổi source, khởi động lại và tải lại trang. Địa chỉ127.0.0.1 chỉ dùng trên máy đang chạy, chưa phải website triển khai Internet/LAN.

Port khác, lỗi NumPy/kernel và nhận artifacts: [setup đầy đủ](docs/TV6_Member_Setup_and_Run.md). Endpoints/schema: [API thực tế](docs/TV6_API_Setup_and_Contract.md).

## Thiết kế thực nghiệm

| Tập | Ngày target | Vai trò |
|---|---|---|
| Train | 2015–2022 | Fit scaler và học trọng số |
| Validation | 2023 | Chọn cấu hình/checkpoint theo kế hoạch |
| Test gốc | 2024–2025 | Đánh giá sau khi khóa model gốc |

- Split theo thời gian và **ngày target**; không random split.
- Scaler chỉ fit train. Input có thể dùng lịch sử đã quan sát từ split trước.
- Cả năm target của H5 cùng split; ngày lấy theo phiên dataset.
- Checkpoint chọn khi validation loss cải thiện, không mặc định lấy epoch cuối: [trainer.py](backend/training/trainer.py).
- Giữ ba seed 42/123/456; không chọn seed thắng test. Demo mặc định42 đã chốt trước test gốc.
- MAE/RMSE trên USD, cùng cohort; H5 báo từng horizon và overall. Overall RMSE không lấy trung bình năm RMSE.
- Inference không nhận target, không train/refit hoặc tự chọn checkpoint mới nhất.
- Residual sau khi xem test có version/phase riêng; không thay hoặc gắn lại nhãn kết quả test gốc.

Chi tiết: [data contract](docs/04_Data_Flow_and_Contracts.md), [protocol gốc](docs/TV6_Final_Evaluation_Protocol.md), [residual development](docs/TV6_Residual_Development_v1.md).

## Kiểm thử và tái lập

Lượt hoàn thiện 28/11/2026 ghi nhận: **85 pins khớp/pip check sạch, 62 tests API/handoff, 14 checks Chrome/API thật và 5 tests JavaScript đạt** trên venv mới ở cùng máy. Không train thêm model nghiên cứu.

Các lệnh cần đúng dependencies/artifacts. Node22+ và Chrome/Edge chỉ cần cho kiểm browser, không cần để chạy API/frontend thông thường.

```powershell
.venv/tv6_demo/Scripts/python.exe -m pytest tests/api/test_tv6_api.py tests/integration/test_tv6_web_handoff.py -q -p no:cacheprovider
node --test tests/frontend/test_ui_contract.mjs
node scripts/check_tv6_frontend.mjs --python ".venv/tv6_demo/Scripts/python.exe" --browser "C:/Program Files/Google/Chrome/Application/chrome.exe"
```

Các suite dữ liệu/huấn luyện/nghiên cứu còn cần dependencies TV1 hoặc artifacts/logs riêng. Không mặc định clone source là có thể RunAll mọi notebook. Gói runtime web chứa notebook saved outputs; tái tạo toàn nghiên cứu cần bộ research artifacts bổ sung.

Biên bản: [audit cuối](reports/audits/TV6_Item10_Final_Audit.md), [cài mới/bàn giao](reports/audits/TV6_Closure_and_Handoff.md), [xác nhận máy thành viên](docs/TV6_Member_Acceptance.md).

## Notebook và phân công

| Thành viên | Trách nhiệm | Notebook |
|---|---|---|
| TV1 | Thu thập, kiểm định, EDA và snapshot | [01 — Data Exploration](notebooks/01_AAPL_Data_Exploration.ipynb) |
| TV2 | Split, scaler, windowing và contract | [02 — Preprocessing](notebooks/02_TV2_Preprocessing_and_Audit.ipynb) |
| TV3 | LSTM H1/H5, adapter và trace | [03 — LSTM Development](notebooks/03_TV3_LSTM_Development_and_Tests.ipynb) |
| TV4 | Shared training và thực nghiệm LSTM | [04 — Training](notebooks/04_TV4_Training_and_Experiments.ipynb) |
| TV5 | CNN và thực nghiệm so sánh | [05 — CNN](notebooks/05_TV5_CNN_Development_and_Experiments.ipynb) |
| TV6 — leader | Baseline, evaluation, release, API/frontend và báo cáo | [06 — Integration, Evaluation and Demo](notebooks/06_TV6_Integration_Evaluation_and_Demo.ipynb) |

Notebook TV6 có 58 cells/29 code cells đã lưu output tại thời điểm hoàn thiện. Chi tiết: [phân công](docs/12_Team_Assignment.md).

## Tài liệu và cấu trúc

| Vị trí | Nội dung |
|---|---|
| `backend/` | Data, models, baseline, training, inference, evaluation, trace, artifacts, audit, API |
| `frontend/` | AAPL Forecast Lab bằng HTML/CSS/ES modules, chỉ gọi API |
| `experiments/` | YAML, protocol, registry và quản lý run |
| `data/`, `artifacts/`, `logs/` | Dữ liệu/model/scaler/release/logs nhận riêng, ngoài Git theo rule |
| `tests/`, `scripts/` | Tests, entrypoints, verifier và công cụ xuất báo cáo |
| `notebooks/` | Quá trình làm việc và output của từng thành viên |
| `docs/`, `reports/` | Thiết kế, hướng dẫn, báo cáo chính, bảy phần chuyên đề, hình/bảng và audit |

Bảy phần coursework: [vấn đề](reports/01_Problem_and_Scope.md), [dữ liệu](reports/02_Data_Description.md), [triển khai](reports/03_Implementation.md), [cài chạy](reports/04_Setup_and_Run.md), [demo](reports/05_System_Demonstration.md), [so sánh](reports/06_Baseline_and_Model_Comparison.md), [lỗi/giới hạn](reports/07_Error_Analysis_and_Limitations.md).

Tài liệu nền: [project description](docs/01_Project_Description_and_Foundation.md), [architecture](docs/02_System_Architecture.md), [module boundaries](docs/03_Module_Boundaries.md), [Decision Log](docs/11_Decision_Log.md), [biên tập báo cáo chính](docs/TV6_Main_Report_Guide.md), [FILE_STRUCTURE](FILE_STRUCTURE.md).

## Giới hạn và bàn giao

- Adjusted close có điều chỉnh hồi cứu; không phải dữ liệu point-in-time hoặc giá live.
- Một ticker/một feature, ngân sách tìm kiếm LSTM/CNN khác nhau; chưa chứng minh lợi thế thống kê/thực tiễn bền vững.
- Test cũ đã được quan sát trước phát triển residual; không có holdout độc lập mới.
- Kiểm cài mới và nguồn giải nén riêng vẫn cùng máy; **chưa có xác nhận từ máy thành viên khác**.
- Quyền phân phối dataset/nguồn thay thế còn mở: [data use and limits](docs/TV6_Data_Use_and_Limits.md). Không mặc định được public data vì thư viện mã nguồn mở.
- Chưa nghiệm thu load test/triển khai Internet; thủ tục và định dạng nộp cuối cần xác nhận với giảng viên.

Git lưu source/docs/config và báo cáo có chủ đích; không commit dataset, checkpoint, scaler, logs, ZIP, venv hoặc secrets. Đọc [rule.md](rule.md) trước khi sửa code/thực nghiệm/cấu trúc. Không suy trạng thái từ checkout lồng hoặc ghi đè run/snapshot đã khóa.
