# BÁO CÁO COURSEWORK

# Dự báo giá cổ phiếu AAPL bằng mạng LSTM

**LSTM-Based Stock Price Forecasting: A Case Study on AAPL**

**Nhóm thực hiện:** Nhóm 4  
**Chủ đề:** Topic 4 — Regression, Yahoo Finance, Stock Forecasting  
**Ngày tổng hợp:** 28/11/2026  
**Phiên bản báo cáo:** 1.0 — tổng hợp từ kết quả thực nghiệm và kiểm chứng hiện có

---

## Tóm tắt

Đồ án nghiên cứu bài toán dự báo giá đóng cửa đã điều chỉnh của cổ phiếu Apple (AAPL) từ chuỗi giá quá khứ bằng mạng Long Short-Term Memory (LSTM). Dữ liệu lấy từ Yahoo Finance, gồm 2.766 phiên giao dịch trong giai đoạn 2015–2025. Với mỗi thời điểm dự báo, mô hình sử dụng 30 phiên đã quan sát để dự báo phiên tiếp theo. Hai phần mở rộng được triển khai là dự báo trực tiếp năm phiên bằng LSTM và so sánh CNN 1D với LSTM trên cùng tập mẫu. Persistence, dự báo bằng giá quan sát cuối cùng, là đường cơ sở nhóm sử dụng để đối chiếu hiệu quả dự báo.

Pipeline được xây dựng từ thu thập, kiểm định dữ liệu, chia tập theo thời gian, chuẩn hóa bằng thống kê train, tạo cửa sổ, huấn luyện, lưu checkpoint đến đánh giá trên giá gốc USD. Các cấu hình cuối được chạy với ba seed cố định. Trên test 2024–2025, LSTM một bước gốc đạt MAE trung bình 10,896342 USD, CNN đạt 8,162562 USD, trong khi persistence đạt 2,476989 USD. Kết quả này cho thấy hai mạng gốc chưa vượt đường cơ sở trong điều kiện thực nghiệm đã chọn.

Sau khi phân tích kết quả test gốc, nhóm thực hiện một nhánh phát triển residual, dự báo thay đổi giá quanh giá cuối cửa sổ. LSTM residual đạt MAE 2,465892 USD ở một bước và 4,607636 USD ở năm bước trên chính giai đoạn test cũ. Mức cải thiện so với persistence nhỏ và việc phát triển đã diễn ra sau khi quan sát test; vì vậy, kết quả này được trình bày riêng, không coi là bằng chứng trên holdout độc lập mới.

Sản phẩm còn bao gồm API và giao diện AAPL Forecast Lab để quan sát dữ liệu, dự báo, metric, lịch sử thực nghiệm và trace LSTM. Đóng góp chính của đồ án là một quy trình thực nghiệm có thể truy vết, công bố cả kết quả bất lợi và một hệ thống demo đã kiểm chứng local; không phải khẳng định tìm được quy luật giá hoặc lợi nhuận giao dịch.

**Từ khóa:** dự báo chuỗi thời gian; LSTM; CNN 1D; persistence; AAPL; hồi quy; đánh giá theo thời gian.

## Mục lục

1. Giới thiệu và xác định bài toán
2. Cơ sở lý thuyết và phương pháp
3. Dữ liệu và khám phá dữ liệu
4. Tiền xử lý và kiểm soát rò rỉ dữ liệu
5. Thiết kế thực nghiệm và huấn luyện
6. Kết quả đánh giá các mô hình gốc
7. Phân tích lỗi và thử nghiệm residual
8. Tích hợp API và giao diện demo
9. Kiểm chứng, tái lập và tổ chức thực hiện
10. Thảo luận, giới hạn và kết luận
11. Tài liệu tham khảo
12. Phụ lục truy vết kết quả và mã nguồn

## 1. Giới thiệu và xác định bài toán

### 1.1. Bối cảnh và động cơ

Dự báo giá cổ phiếu là một bài toán hồi quy chuỗi thời gian: dữ liệu có thứ tự, mức giá thay đổi theo giai đoạn và sai số ở các thời điểm không nhất thiết độc lập. Một mô hình có thể bám khá sát đường giá nhưng vẫn kém phương pháp đơn giản là dùng giá phiên gần nhất. Vì vậy, đánh giá đồ án không chỉ dừng ở việc chạy được mạng hoặc vẽ được đường dự báo, mà phải đối chiếu sai số với baseline trên cùng tập mẫu và làm rõ thông tin nào được phép sử dụng tại thời điểm dự báo.

Topic 4 do giảng viên cung cấp yêu cầu sử dụng dữ liệu Yahoo Finance, xây dựng LSTM cho hồi quy dự báo giá phiên tiếp theo và mở rộng dự báo nhiều bước, so sánh CNN với LSTM. Nhóm lựa chọn AAPL, giá đóng cửa đã điều chỉnh, 30 phiên đầu vào và năm phiên đầu ra cho phần mở rộng. Những thông số này là thiết kế cụ thể của nhóm, không phải các điều kiện nguyên văn bắt buộc trong đề.

### 1.2. Phát biểu bài toán

Gọi Pₜ là giá đóng cửa đã điều chỉnh của AAPL tại phiên giao dịch t. Khi phiên t đã hoàn tất, thông tin đầu vào của mô hình chính là:

```text
Xₜ = [Pₜ₋₂₉, …, Pₜ₋₁, Pₜ]
Một bước:       Xₜ → P̂ₜ₊₁
Năm bước:       Xₜ → [P̂ₜ₊₁, P̂ₜ₊₂, P̂ₜ₊₃, P̂ₜ₊₄, P̂ₜ₊₅]
```

Chỉ số t đếm phiên trong dataset, không đếm ngày lịch. Nếu ngày gốc là thứ Sáu, phiên tiếp theo thường là thứ Hai hoặc phiên mở cửa kế tiếp sau ngày nghỉ. Ngày target được lấy theo thứ tự dataset, không được tự suy bằng cách cộng một hoặc năm ngày lịch.

Một đầu ra hoàn chỉnh phải có giá dự báo USD và thông tin đi kèm: phiên bản dữ liệu, ngày gốc, ngày target, phương pháp, horizon, seed hoặc phiên bản baseline, run/checkpoint và release. Giá thực tế và sai số chỉ được ghép sau khi hoàn tất inference.

### 1.3. Câu hỏi nghiên cứu và tiêu chí đánh giá

Đồ án tập trung trả lời bốn câu hỏi:

1. Có thể xây dựng pipeline dữ liệu → huấn luyện → inference → đánh giá có kiểm soát thời gian và truy vết artifacts hay không?
2. LSTM và CNN một bước có giảm MAE/RMSE so với persistence trên test đã khóa hay không?
3. Sai số của LSTM thay đổi như thế nào khi dự báo trực tiếp từ một đến năm phiên?
4. Khi mô hình gốc kém baseline, phân tích lỗi và biểu diễn residual cung cấp bằng chứng cải thiện nào, với giới hạn gì?

Tiêu chí kỹ thuật là đúng dữ liệu, đúng shape/dtype, đúng liên kết checkpoint–scaler, nạp lại được và không cập nhật trọng số khi phục vụ. Tiêu chí dự báo là MAE/RMSE trên giá gốc USD, cùng tập mẫu, đầy đủ từng seed và horizon. Không đặt điều kiện LSTM phải thắng để kết quả nghiên cứu được coi là hợp lệ.

### 1.4. Phạm vi sản phẩm

Phạm vi gồm một cổ phiếu, một đặc trưng giá, CPU, LSTM một bước, CNN một bước, LSTM trực tiếp năm bước, persistence, các báo cáo và hệ thống web lịch sử. Sản phẩm phục vụ giảng viên, người học và nhóm thực nghiệm. Dữ liệu live, giá intraday, giao dịch, danh mục đầu tư và tài khoản người dùng không nằm trong phạm vi đã triển khai.

## 2. Cơ sở lý thuyết và phương pháp

### 2.1. Persistence baseline

Persistence dự báo mọi phiên tương lai bằng giá cuối cửa sổ đầu vào:

```text
P̂ₜ₊ₖ = Pₜ, với k = 1,…,H và H ∈ {1,5}.
```

Baseline này không có tham số cần học và không có checkpoint. Việc so sánh với persistence giúp xác định mạng học được lợi ích dự báo nào vượt việc giữ nguyên mức giá gần nhất. Baseline được tính trên cùng origin và target dates với mô hình tương ứng; không nhân bản thành ba run chỉ để tạo độ lệch chuẩn theo seed.

### 2.2. LSTM và cơ chế cổng

LSTM duy trì trạng thái bộ nhớ cₜ và trạng thái ẩn hₜ. Các cổng điều tiết việc nhận thông tin, giữ bộ nhớ và đưa thông tin ra đầu ra. Với xₜ là đầu vào của bước hiện tại, các phép tính có dạng:

```text
iₜ = σ(Wᵢₓxₜ + Wᵢₕhₜ₋₁ + bᵢ)
fₜ = σ(W𝒇ₓxₜ + W𝒇ₕhₜ₋₁ + b𝒇)
gₜ = tanh(W𝓰ₓxₜ + W𝓰ₕhₜ₋₁ + b𝓰)
oₜ = σ(Wₒₓxₜ + Wₒₕhₜ₋₁ + bₒ)
cₜ = fₜ ⊙ cₜ₋₁ + iₜ ⊙ gₜ
hₜ = oₜ ⊙ tanh(cₜ)
```

σ là sigmoid; ⊙ là phép nhân theo từng phần tử. Trong triển khai, hai nhóm bias của PyTorch tương đương bias gộp trong cách viết trên. Công thức và quy ước của `nn.LSTM` được đối chiếu với tài liệu PyTorch [1].

Nhóm dùng một lớp LSTM, input_size=1, hidden_size=32 và trạng thái h/c khởi tạo mới bằng 0 cho từng forward. Trạng thái ẩn ở phiên cuối đi qua lớp Linear. Mô hình một bước có 4.513 tham số; mô hình năm bước có 4.645 tham số và bộ trọng số riêng. Shape đầu vào là `(B,30,1)`; đầu ra là `(B,1)` hoặc `(B,5)`. Các phép toán dùng float64 trên CPU theo contract của project. Float64 giúp giữ độ chính xác số học giữa các module, không tự đảm bảo độ chính xác dự báo tốt hơn.

### 2.3. CNN 1D cho chuỗi giá

CNN 1D áp dụng các bộ lọc theo trục thời gian để tạo đặc trưng cục bộ [2]. Trong project, tensor `(B,30,1)` được chuyển thành `(B,1,30)` trước Conv1d; thứ tự mẫu và ý nghĩa feature không đổi. Kiến trúc đã chốt gồm:

| Thành phần | Thiết kế |
|---|---|
| Conv1d thứ nhất | 1 → 16 kênh, kernel 3, padding 1; ReLU |
| Conv1d thứ hai | 16 → 32 kênh, kernel 3, padding 1; ReLU |
| Giảm chiều | MaxPool1d kernel 2; chiều thời gian 30 → 15 |
| Đầu dự báo | Flatten 480; Dropout 0,1; Linear 480 → 32; ReLU; Linear 32 → 1 |
| Tổng tham số | 17.057 |

CNN là mô hình học để so sánh theo phần mở rộng của đề; persistence mới là baseline không học. CNN chỉ có một bước, không được hiển thị như mô hình năm bước trên giao diện.

### 2.4. Dự báo trực tiếp nhiều bước

LSTM năm bước sinh đồng thời năm đầu ra từ cùng một cửa sổ 30 phiên. Mô hình không dùng dự báo T+1 làm input để sinh T+2 và không nhận giá thực tế của các target trong quá trình này. Việc đánh giá phải tách riêng từng bước; một chỉ số overall duy nhất có thể che việc sai số tăng theo khoảng dự báo.

### 2.5. Hàm mất mát và chỉ số đánh giá

Huấn luyện dùng MSE trong thang biểu diễn của run, với Adam [3]. Đánh giá cuối dùng giá đã khôi phục về USD:

```text
eᵢ,ₖ = P̂ᵢ,ₖ − Pᵢ,ₖ
MAEₖ  = (1/N) Σᵢ |eᵢ,ₖ|
RMSEₖ = sqrt[(1/N) Σᵢ eᵢ,ₖ²]
```

MAE mô tả độ lớn sai số tuyệt đối trung bình. RMSE nhạy hơn với các sai số lớn do bình phương trước khi lấy trung bình. Đối với năm bước, overall được tính trên toàn bộ N× 5 sai số. Overall RMSE không phải trung bình số học của năm RMSE riêng. Mỗi seed được tính metric trước; sau đó báo trung bình và độ lệch chuẩn mẫu với ddof=1. Đây không phải ensemble trung bình các dự báo.

## 3. Dữ liệu và khám phá dữ liệu

### 3.1. Nguồn và bản dữ liệu cố định

Dữ liệu được lấy từ Yahoo Finance qua yfinance. Download sử dụng `auto_adjust=False`; trường `Adj Close` được chọn làm đặc trưng/target và đổi tên thành `adjusted_close`. Các trường OHLCV của bản raw được giữ phục vụ kiểm tra, nhưng không đưa vào model một feature. yfinance là công cụ mã nguồn mở; quyền sử dụng dữ liệu phải xem riêng theo điều khoản nguồn, không suy ra từ giấy phép thư viện [4].

Dataset sử dụng có định danh `aapl_2015_2025_acq_20261119T141302002415Z`, gồm 2.766 phiên từ 02/01/2015 đến 31/12/2025. Bản validated có bốn cột `date`, `ticker`, `adjusted_close`, `dataset_version`. Các file raw, metadata, validated và report kiểm định gắn SHA-256 để phát hiện thay đổi và chọn đúng phiên bản.

### 3.2. Kiểm định chất lượng

Pipeline kiểm schema, thứ tự ngày, trùng ngày, giá thiếu/không hữu hạn/không dương, sự nhất quán với raw và lịch phiên tham chiếu. Snapshot hiện tại có đủ 2.766 phiên theo kiểm lịch đã thực hiện. Những biến động lớn được gắn cờ để xem xét, không tự loại bỏ. Năm phiên có absolute daily return lớn hơn 10% đã được điều tra; chưa có bằng chứng cần sửa giá nên giữ nguyên dữ liệu. Bối cảnh sự kiện được ghi riêng, không gán thành nguyên nhân duy nhất của biến động.

### 3.3. Thống kê mô tả

<!-- BEGIN:AUTO:DATA_STATS -->
| Chỉ số | Giá trị |
|---|---|
| Số phiên | 2.766 |
| Giá nhỏ nhất (USD) | 20,532551 |
| Giá lớn nhất (USD) | 285,196411 |
| Giá trung bình (USD) | 105,955528 |
| Median (USD) | 88,164150 |
| Std mẫu của giá (USD) | 74,063170 |

<!-- END:AUTO:DATA_STATS -->

Chuỗi giá có mức giá khác nhau giữa các giai đoạn. Vì vậy, mô hình dự báo mức giá tuyệt đối cần được đánh giá cẩn thận ở giai đoạn giá nằm xa phân bố train. Quan sát này là mô tả dataset, chưa xác định quan hệ nhân quả hoặc chứng minh khả năng dự báo. Việc khám phá dữ liệu tổng thể cũng là một mức tiếp xúc với dữ liệu lịch sử cần công bố, không thể xem toàn bộ quá trình nghiên cứu là một thí nghiệm mù tuyệt đối.

![Hình 1. Giá adjusted close AAPL và các khoảng train, validation, test.](figures/coursework_main/01_data_split.png)

Hình 1 chỉ minh họa mức giá và phân đoạn theo thời gian. Màu của một đoạn không có nghĩa mô hình đã được phép dùng target của đoạn đó để huấn luyện.

### 3.4. Giới hạn point-in-time và quyền phân phối

Adjusted close được điều chỉnh hồi cứu theo dữ liệu tại thời điểm tải; chuỗi trong snapshot không nhất thiết bằng thông tin sẵn có nguyên trạng tại từng thời điểm lịch sử. Do đó, đồ án không được diễn giải như một backtest point-in-time hoàn hảo. Snapshot cố định giúp tái lập thực nghiệm khi nguồn tạm không truy cập được, nhưng không tự trở thành nguồn thay thế được cấp phép. Quyền phân phối công khai dataset vẫn chưa được xác nhận; chi tiết nằm trong `docs/TV6_Data_Use_and_Limits.md`.

## 4. Tiền xử lý và kiểm soát rò rỉ dữ liệu

### 4.1. Chia tập theo ngày target

| Tập | Khoảng target | Số phiên giá | Vai trò |
|---|---|---:|---|
| Train | 2015–2022 | 2.014 | Fit scaler và học trọng số |
| Validation | 2023 | 250 | Chọn cấu hình/checkpoint theo kế hoạch |
| Test | 2024–2025 | 502 | Đánh giá model gốc sau khi khóa |

Không chia ngẫu nhiên theo thời gian. Lịch sử đầu vào có thể đi từ cuối split trước sang đầu split sau vì đã được quan sát tại origin. Ví dụ, dự báo target đầu 2023 có thể dùng lịch sử cuối 2022; không cắt rời dữ liệu khiến mất 30 target đầu validation.

### 4.2. Chuẩn hóa

StandardScaler được fit trên 2.014 giá train, với mean=70,0884543582723 và scale=48,587429342498965. Đối với model gốc:

```text
z = (P − μ_train) / s_train
P̂ = μ_train + s_train × ẑ
```

Validation, test và inference chỉ dùng scaler đã lưu; không fit lại. Artifact scaler liên kết với dataset/version/source hashes. Raw USD và ngày vẫn được giữ trong các record để có thể đối chiếu phép biến đổi. Các fold phát triển residual có scaler riêng fit đúng train của fold; không ghi đè scaler gốc.

### 4.3. Cửa sổ và số mẫu

| Bộ cửa sổ | Train | Validation | Test |
|---|---:|---:|---:|
| H1, lookback 30 đầy đủ từ TV2 | 1.984 | 250 | 502 |
| H5, lookback 30 đầy đủ từ TV2 | 1.980 | 246 | 498 |
| H1, train dùng chung khi so lookback 10/30/60 | 1.954 | 250 | 502 khi đánh giá cuối |

Dòng cuối là khác biệt có chủ đích: thực nghiệm chọn lookback giữ cùng các origin đủ 60 phiên lịch sử để so sánh cấu hình trên cùng mẫu train. Nó không mâu thuẫn với 1.984 cửa sổ H1 đầy đủ của TV2. CNN một bước gốc cũng dùng 1.954 mẫu train để tương ứng thực nghiệm LSTM. Nhánh residual dùng cửa sổ lookback 30 đầy đủ trong các fold của nhánh đó; không được gọi đối chứng huấn luyện lại của nhánh residual là tái lập nguyên trạng model gốc.

Mỗi mẫu H5 phải có cả năm target trong cùng split. Bốn vị trí cuối 2023 không đủ năm target cùng validation bị loại theo chính sách; test có 498 windows và 2.490 cặp window–horizon. Đi qua ranh 2024→2025 được phép vì cả hai năm cùng test. Các target dates lấy từ dataset, không yêu cầu năm ngày liên tục.

### 4.4. Tách input và target

Forecast Input giữ `sample_id`, `dataset_version`, `forecast_origin`, `input_dates`, `input_values`, `lookback`, `forecast_length`. Target là record khác. Module inference không nhận target và chỉ xây tensor từ input đã kiểm. Khi đánh giá, predicted và actual phải khớp toàn bộ khóa origin/ID/ngày/horizon/phương pháp; dữ liệu thiếu hoặc trùng làm phép so sánh bị từ chối, không tự lấy giao để che mẫu lỗi.

Các kiểm tra đã thực hiện không phát hiện vi phạm contract train-only scaler hoặc target tương lai đi vào inference trong pipeline được kiểm. Điều đó không chứng minh không thể có mọi dạng rò rỉ ở ngoài quy trình. Việc nhóm quan sát test rồi phát triển residual được công bố như giới hạn của thiết kế nghiên cứu, tách khỏi kiểm tra rò rỉ dữ liệu trong code.

## 5. Thiết kế thực nghiệm và huấn luyện

### 5.1. Pipeline và cấu hình chung

![Hình 2. Luồng nghiên cứu và luồng phục vụ dự báo được tách biệt.](figures/coursework_main/02_pipeline.png)

Huấn luyện thực hiện offline; API chỉ nạp bộ đã khóa và thực hiện inference hoặc đọc kết quả. LSTM và CNN dùng shared training loop, cùng quy tắc checkpoint và cùng hệ thống quản lý run.

| Tham số | Cấu hình chính |
|---|---|
| Môi trường tham chiếu | Windows 64-bit, Python 3.13.7, PyTorch 2.14.1 CPU |
| Dtype và thiết bị | float64, CPU, một Torch thread |
| Seeds | 42, 123, 456, định trước |
| Optimizer | Adam |
| Learning rate | 0,001 |
| Batch size | 32; giữ batch cuối |
| Loss | MSE; H5 trung bình đều các đầu ra |
| Ngân sách | Tối đa 100 epoch/run |
| Early stopping | Patience 10 theo validation loss; lưu best checkpoint |
| Gradient clipping | Tắt trong cấu hình LSTM chính thức |

Training loop chuyển `train()` ở train và `eval()`/`no_grad()` ở validation. Loss tổng hợp theo số phần tử thay vì trung bình ngang các batch có kích thước khác nhau. Model tốt nhất được nạp lại và kiểm trên toàn validation; không mặc định chọn weights ở epoch cuối. Checkpoint lưu cấu hình, seed, best epoch, version dữ liệu/scaler và hash nguồn.

### 5.2. Chọn lookback cho LSTM một bước

Ba lookback 10/30/60 được đánh giá trên validation 2023 với cùng 1.954 mẫu train và ba seed. Quy tắc chọn là MSE validation trung bình thấp nhất; không dùng test để chọn lookback.

| Lookback | Validation MSE trung bình | Std mẫu |
|---|---:|---:|
| 10 | 0,012245378 | 0,016262211 |
| 30 | 0,003265939 | 0,001118952 |
| 60 | 0,003563105 | 0,000768613 |

Lookback 30 được chọn. Lookback 60 có độ phân tán nhỏ hơn trong ba run này nhưng mean MSE cao hơn. Tổng chín run thực hiện 775 epoch; một số run chạm trần 100 epoch, nên không có đủ bằng chứng để kết luận tất cả đã hội tụ hoàn toàn. Best epoch của lookback 30 theo seed 42/123/456 lần lượt 97/97/75.

### 5.3. LSTM năm bước và CNN

LSTM H5 dùng lookback 30,1.980 mẫu train và 246 mẫu validation. Ba run đều chạy 100 epoch, best ở epoch 100, MSE validation trung bình 0,007692942 và std 0,000146946. Kết quả này cho biết checkpoint tốt nhất trong ngân sách đã chạy; không chứng minh tối ưu hoặc hội tụ ngoài ngân sách.

CNN dùng phương án kiến trúc A cố định trước thực nghiệm chính thức,1.954 mẫu train và 250 mẫu validation. Ba seed chạy 42/51/53 epoch, best ở 32/41/43, tổng 146/300 epoch tối đa. Validation MSE trung bình 0,008052840, std 0,001261214. Loop ghi nhận tổng khoảng 46,68 giây trên máy thực nghiệm; số liệu thời gian không được suy thành benchmark phổ quát. Peak RAM lịch sử chưa đo. LSTM có tìm lookback còn CNN cố định một kiến trúc, nên so sánh không phải tối ưu hai họ mô hình với ngân sách tìm kiếm ngang nhau.

![Hình 3. Đường học của ba run gốc đại diện, seed 42; vạch đứng đánh dấu best epoch.](figures/coursework_main/03_training_curves.png)

Hình 3 lấy từ log đã hoàn tất, không kích hoạt training mới. Các panel là nhiệm vụ khác nhau; loss scaled chỉ có ý nghĩa trong biểu diễn và target tương ứng. Không dùng hình này thay cho so sánh MAE/RMSE USD trên cùng cohort.

### 5.4. Protocol đánh giá cuối

Trước khi đánh giá test gốc, nhóm khóa danh mục chín checkpoint: ba seed cho LSTM H1, CNN H1 và LSTM H5, cùng scaler và tập mẫu. Khi origin di chuyển trong test, model có thể dùng các giá test quá khứ đã thực sự quan sát trước origin đó, nhưng không cập nhật weights/scaler. Đây là đánh giá rolling history với model cố định; không phải một forecast duy nhất dự báo toàn bộ hai năm.

Seed 42 dùng mặc định cho demo được xác định trước kết quả test. Báo cáo nghiên cứu giữ cả ba seed, không lựa seed có test đẹp nhất. H1 và H5 có population khác nhau, vì vậy không diễn giải trực tiếp chênh lệch overall của hai nhiệm vụ như cùng một tập lỗi.

## 6. Kết quả đánh giá các mô hình gốc

### 6.1. Validation và lựa chọn cấu hình

Trên 250 mẫu validation 2023 của bài toán một bước, persistence có MAE/RMSE 1,636779/2,120593 USD. LSTM mean ba seed đạt 2,249421/2,751112 USD; CNN đạt 3,366034/4,350735 USD. Validation đã dùng chọn checkpoint/lookback, nên không được trình bày như một tập đánh giá độc lập chưa tham gia phát triển.

### 6.2. Test một bước — kết quả chính của model gốc

<!-- BEGIN:AUTO:ORIGINAL_H1 -->
| Phương pháp | Mẫu | MAE mean ± std (USD) | RMSE mean ± std (USD) |
|---|---|---|---|
| Persistence | 502 | 2,476989 | 3,654583 |
| LSTM gốc | 502 | 10,896342 ± 1,604931 | 14,031708 ± 1,741287 |
| CNN gốc | 502 | 8,162562 ± 0,965098 | 10,073087 ± 1,111229 |

<!-- END:AUTO:ORIGINAL_H1 -->

Mỗi mạng được tính MAE/RMSE riêng theo seed rồi tổng hợp mean ± std mẫu. Baseline có một bộ kết quả xác định, không có std theo seed. Trên test này, CNN gốc có sai số nhỏ hơn LSTM gốc, nhưng cả hai kém persistence. Vì vậy, kết luận “CNN tốt hơn LSTM” chỉ đúng trong các cấu hình và giai đoạn đã đo; không phải kết luận phổ quát về hai kiến trúc.

![Hình 4. Sai số test H1 của các mô hình gốc; error bar là std giữa ba seed, không phải khoảng tin cậy thống kê.](figures/coursework_main/04_original_h1.png)

### 6.3. Test năm bước

<!-- BEGIN:AUTO:ORIGINAL_H5 -->
| Bước | LSTM MAE | Persistence MAE | LSTM RMSE | Persistence RMSE |
|---|---|---|---|---|
| 1 | 9,600981 | 2,491542 | 12,577658 | 3,668619 |
| 2 | 11,499732 | 3,763667 | 14,827037 | 5,379357 |
| 3 | 12,434738 | 4,793967 | 15,754528 | 6,795413 |
| 4 | 13,845379 | 5,654790 | 17,305831 | 7,830747 |
| 5 | 15,638879 | 6,458521 | 19,288934 | 8,662624 |
| Overall | 12,603942 | 4,632497 | 16,155448 | 6,707243 |

<!-- END:AUTO:ORIGINAL_H5 -->

Sai số trung bình của LSTM gốc và persistence đều tăng theo horizon trong đợt đánh giá này. Persistence tốt hơn LSTM ở cả năm bước và overall. N=498 là số windows; overall có 2.490 sai số vì mỗi window sinh năm target. Các windows chồng lấn nên các sai số không thể tự coi là các quan sát độc lập cho một kiểm định thống kê.

### 6.4. Trả lời câu hỏi nghiên cứu về model gốc

Đã xây dựng được mô hình dự báo theo đúng đầu vào/đầu ra và thực hiện được hai phần mở rộng. Tuy nhiên, giả thuyết rằng model gốc giảm sai số so với persistence không được hỗ trợ trên test đã khóa. Đây là kết quả nghiên cứu cần giữ trong báo cáo, không phải lý do sửa tập test, loại seed hoặc chỉ công bố vài phiên dự báo đẹp.

## 7. Phân tích lỗi và thử nghiệm residual

### 7.1. Phát hiện từ phân tích lỗi

LSTM dự báo mức giá tuyệt đối có bias âm và lỗi tăng ở các vùng giá cao. Phân tích mô tả cho thấy vấn đề không chỉ tập trung ở một vài phiên có biến động lớn. Ngay trong 482/502 phiên test không vượt ngưỡng 95% absolute return của train, MAE H1 của LSTM mean ba seed vẫn khoảng 10,801 USD, so với persistence khoảng 2,112 USD. Các subset này dùng để chẩn đoán sau test, không thay kết quả toàn tập và không phải feature dự báo.

Một cách giải thích phù hợp với bằng chứng là model absolute gặp khó khi mức giá mới khác vùng giá train. Đây là suy luận kỹ thuật từ bias/phân đoạn, chưa chứng minh nguyên nhân duy nhất. Không quy toàn bộ sai số cho overfitting hoặc một sự kiện kinh tế cụ thể khi chưa có thiết kế kiểm chứng tương ứng.

### 7.2. Biểu diễn residual và cơ chế khôi phục giá

Trong nhánh phát triển riêng, anchor là Pₜ lấy từ phần tử cuối input; s_train là độ lệch chuẩn giá train của fold:

```text
X_relative = (history − Pₜ) / s_train
y_delta    = (future − Pₜ) / s_train
P̂ₜ₊ₖ      = Pₜ + s_train × deltâₖ
```

Đầu ra Linear được khởi tạo bằng 0 để mô hình bắt đầu tại persistence. Với H5, năm delta đều dựa trên cùng anchor, không cộng dồn. Scaler mean không được cộng vào delta. Cấu trúc core và số tham số LSTM không thay đổi; các checkpoint/scaler của nhánh residual có version riêng và không ghi đè artifacts gốc.

Đây là gói thay đổi gồm relative input, delta target và zero head, không phải ablation chỉ thay một thành phần. Không được quy toàn bộ cải thiện cho riêng một phép đổi target.

### 7.3. Thực nghiệm phát triển và tính hợp lệ

Nhánh phát triển chạy hai fold: train 2015–2021/validation 2022 và train 2015–2022/validation 2023. Mỗi fold có ba task LSTM H1, CNN H1, LSTM H5; hai biểu diễn absolute control/residual; ba seed, tổng 36 run. Các control của nhánh này được huấn luyện ghép cặp với residual bằng cùng mẫu, sampler và ngân sách. Minibatch chỉ shuffle bên trong train; split theo thời gian và validation giữ nguyên thứ tự.

Do nhánh mới dùng cửa sổ lookback 30 đầy đủ và shuffle train, control mới không phải phép tái lập nguyên trạng model gốc common 60/shuffle=False. So sánh ghép cặp cho thấy residual giảm MAE khoảng 21–42% so với các control mới trên sáu task/fold. Tuy nhiên, so persistence thì lợi thế nhỏ và H5 validation 2022 còn kém baseline. Hai năm validation ở đây là development, không phải test tương lai độc lập.

### 7.4. Đánh giá residual trên test cũ sau phát triển

Sau khi khóa ứng viên residual, nhóm đánh giá trên giai đoạn 2024–2025 đã được xem trước đó. Kết quả dưới đây **chỉ là đánh giá sau phát triển trên test cũ**, không phải lần đánh giá held-out độc lập mới.

<!-- BEGIN:AUTO:RESIDUAL -->
| H | Phương pháp | Mẫu | MAE mean ± std (USD) | RMSE mean ± std (USD) |
|---|---|---|---|---|
| 1 | LSTM residual | 502 | 2,465892 ± 0,000741 | 3,652078 ± 0,000340 |
| 5 | LSTM residual | 498 | 4,607636 ± 0,001169 | 6,682840 ± 0,005690 |
| 1 | Persistence | 502 | 2,476989 | 3,654583 |
| 5 | Persistence | 498 | 4,632497 | 6,707243 |

<!-- END:AUTO:RESIDUAL -->

<!-- BEGIN:AUTO:GAIN_TEXT -->
Ở H1, MAE giảm 0,011098 USD, tương đương 0,448%; RMSE giảm 0,002504 USD, tương đương 0,069% so với persistence.

Ở H5, MAE giảm 0,024861 USD, tương đương 0,537%; RMSE giảm 0,024403 USD, tương đương 0,364% so với persistence.
<!-- END:AUTO:GAIN_TEXT -->

Mức giảm lỗi so với LSTM gốc lớn hơn nhiều mức giảm lỗi so với persistence. Hai phát biểu đó cần tách biệt: tránh lỗi của model absolute không tự có nghĩa học được tín hiệu vượt baseline mạnh. Ba seed residual có std nhỏ chỉ mô tả độ phân tán trong cấu hình đã chạy, không loại bỏ giới hạn test exposure hoặc tạo một khoảng tin cậy theo thời gian.

![Hình 5. RMSE theo horizon H5; model gốc và residual sau phát triển được đặt ở hai panel riêng.](figures/coursework_main/05_h5_phases.png)

Ở H5 T+1, residual có RMSE hơi cao hơn persistence dù MAE hơi thấp hơn; không thể nói mọi metric ở mọi bước đều cải thiện. Việc tổng hợp overall không được dùng để che các trade-off riêng từng horizon.

### 7.5. Kiểm tra đóng góp của lịch sử và đường học

Nhóm kiểm checkpoint với các input đối chứng như lịch sử phẳng, đồng thời kiểm gradient trên bản sao checkpoint. Ở fold 2023 H1, MAE real history khoảng 1,619409 USD và flat history 1,619649 USD; chênh lệch dự báo trung bình khoảng 0,003708 USD. Delta dự báo gần một hiệu chỉnh hằng số. Bằng chứng này cho thấy ảnh hưởng của lịch sử cũ còn yếu trong trường hợp đã kiểm, chưa cho phép kết luận chung rằng mọi LSTM đều bỏ qua lịch sử.

Các probe xác nhận gradient core không bằng 0 và weights đã thay đổi so với khởi tạo; chưa phát hiện đường backprop bị đứt. Một ablation mean readout thay last readout được chạy sáu run H1 trên hai fold, nhưng không cải thiện nhất quán nên không chọn. Gradient lớn hơn hoặc cấu trúc phức tạp hơn không được dùng như tiêu chí thay thế metric USD. Các chi tiết này giúp phân biệt lỗi triển khai với giới hạn tín hiệu/phương pháp.

## 8. Tích hợp API và giao diện demo

### 8.1. Bộ phát hành và trách nhiệm module

Release `aapl-research-residual-v1` liên kết snapshot, scaler, config, checkpoint và representation. Bộ hiện tại có sáu checkpoint LSTM residual cho H1/H5 × ba seed, ba checkpoint CNN H1 gốc và persistence. CNN residual trong thực nghiệm 36 run không được thay vào release này. Manifest lựa đúng cách encode/decode theo từng model, không tìm checkpoint có thời gian mới nhất trên đĩa.

Model, baseline và transforms không phụ thuộc frontend. Inference chỉ đọc weights và không cập nhật chúng. Evaluation sở hữu MAE/RMSE. API xác thực request và gọi các service; frontend chỉ gọi API, không viết lại metric hoặc logic model. Hashes kiểm toàn vẹn của bộ local, không phải chữ ký xác thực nguồn dữ liệu bên ngoài.

### 8.2. API phục vụ nghiên cứu lịch sử

FastAPI/Uvicorn triển khai 12 route cho health/readiness, release, ngày gốc, giá lịch sử, predictions, results, metrics, experiments/audits và model trace. Request dự báo chỉ chứa release, origin, horizon, methods, seed. Server xây input từ snapshot; client không gửi target hoặc checkpoint/scaler path.

Health cho biết tiến trình còn sống; readiness kiểm bộ artifacts và model dùng được. Khi thiếu đầu ra cho method/horizon, API trả lỗi, không báo hoàn tất hoặc tự so trên một tập con. Results là dữ liệu dự báo đã lưu; predictions thực hiện forward. Metrics phân biệt toàn split với khoảng origin được chọn. Trace LSTM được tái tính và đối chiếu với forward PyTorch trước khi trả về; các cổng trung bình trên hidden 32 không phải diễn giải nguyên nhân kinh tế.

### 8.3. AAPL Forecast Lab

![Hình 6. Giao diện chạy API thật, ngày gốc 16/06/2025, H1, seed 42; đây là một ví dụ, không thay metric toàn tập.](figures/coursework_main/06_forecast_lab.png)

Giao diện có các màn: Dữ liệu AAPL; Dự báo; So sánh mô hình; Phân tích lỗi; Nhật ký; Khám phá LSTM. Chọn H5 tự bỏ CNN và xóa output không còn khớp. Actual/error hiển thị riêng sau inference. Bảng sai số phân trang 100 dòng, sắp absolute error trong trang, không quảng cáo là top lỗi toàn dataset. Nhật ký giữ tối đa 20 request thành công trong tab hiện tại; ngày chạy demo khác ngày gốc lịch sử.

Các thẻ giá và số liệu lấy từ snapshot/release thật, có nhãn historical. Mô hình được nạp để chạy, không train lại khi bấm nút. Hệ thống không cung cấp dữ liệu live hoặc tự cải thiện độ chính xác vì có thêm frontend.

## 9. Kiểm chứng, tái lập và tổ chức thực hiện

### 9.1. Các lớp kiểm chứng

Các kiểm tra gồm chất lượng/hash dữ liệu, thống kê scaler train, ranh giới cửa sổ, contract input-only, dtype/shape, checkpoint reload, metric đối chiếu raw actual và scalar math, API error/readiness, browser desktop/mobile và lỗi mất backend. Test dùng fixture tổng hợp được phân biệt với kiểm trên artifacts thật.

Ở audit toàn pipeline, JUnit ghi 664 cases gồm subtests,0 failures/0 errors và 7 ca skip do chưa khai dataset version. Các ca artifact/handoff TV1 được chạy lại với version cụ thể và 10 ca đạt; hai suite acquisition offline đạt 9/9 trên môi trường TV1 có yfinance. Không cộng các số này thành tổng unique tests vì có ca được chạy lại và cách đếm subtests khác test functions.

Ở lượt hoàn thiện bàn giao, một venv mới được cài từ lock, không dùng system-site-packages. Cả 85 phiên bản được đối chiếu và pip check sạch;62 tests API/handoff,14 checks Chrome/API thật và 5 tests JavaScript đạt. Các biên bản có hash nguồn và gói ZIP cụ thể. Kết quả kỹ thuật đó không phải bằng chứng thống kê về hiệu quả dự báo.

### 9.2. Cài đặt và chạy demo

Máy tham chiếu dùng Windows 64-bit/Python 3.13.7. Người nhận tạo môi trường riêng, cài `scripts/requirements-tv6-api-lock.txt` và nhận đúng source cùng artifacts; clone Git đơn thuần không đủ. Không cần Docker, GPU, npm install hoặc train lại để dùng demo.

```powershell
# Từ gốc project; tạo môi trường riêng cho máy người nhận
py -3.13 -m venv .venv/tv6_demo
.venv/tv6_demo/Scripts/python.exe -m pip install -r scripts/requirements-tv6-api-lock.txt
.venv/tv6_demo/Scripts/python.exe -m pip check

# Trong gói web có manifest, chạy kiểm trước
.venv/tv6_demo/Scripts/python.exe scripts/verify_tv6_web_handoff.py --http --output logs/member_acceptance_01.json
```

Sau đó chạy API và frontend ở hai terminal riêng:

```powershell
# Terminal1
.venv/tv6_demo/Scripts/python.exe scripts/run_tv6_api.py

# Terminal2
.venv/tv6_demo/Scripts/python.exe scripts/run_tv6_frontend.py
```

Mở `http://127.0.0.1:5173`; Swagger ở `http://127.0.0.1:8000/docs`. Gói web local mới có 192 payload files, đã kiểm bằng Python isolated từ nguồn giải nén riêng, đúng môi trường vừa cài và HTTP thật. ZIP inference mục 7 không có đầy đủ API/frontend/sidecar nên không được nhầm với gói runtime web sau đó.

### 9.3. Trạng thái bàn giao và phân công

Kiểm cài mới vẫn diễn ra trên cùng máy vật lý. Chưa có biên bản một thành viên khác chạy thành công trên máy của họ, do đó điều kiện này chưa được đánh dấu đạt. Gói runtime có notebook saved outputs; muốn RunAll toàn bộ nghiên cứu hoặc tái tạo training phải có thêm prepared/research logs gốc. Dataset, checkpoint, logs và venv không tự đưa lên Git; artifact được nhận riêng kèm checksum.

| Thành viên | Trách nhiệm chính |
|---|---|
| TV1 | Thu thập, kiểm định, khám phá và quản lý snapshot |
| TV2 | Chia tập, scaler, windowing, contract và audit temporal leakage |
| TV3 | LSTM H1/H5, adapter, trace và kiểm model |
| TV4 | Shared training loop, thực nghiệm LSTM, checkpoint và logs |
| TV5 | CNN H1, thực nghiệm và so sánh theo cùng pipeline |
| TV6 — nhóm trưởng | Baseline, inference, evaluation, error analysis, release, API/frontend và tổng hợp báo cáo |

Sáu notebook tương ứng lưu quá trình làm việc. Notebook TV6 hiện có 58 cells/29 code cells với output thực thi. Báo cáo này tổng hợp kết quả của nhóm, không thay thế các biên bản chuyên môn hoặc xác nhận cá nhân của người nhận.

## 10. Thảo luận, giới hạn và kết luận

### 10.1. Bài toán đã được giải quyết ở mức nào?

Ở mức xây dựng hệ thống, nhóm đã thực hiện được đầu vào chuỗi giá, model LSTM regression một bước, hai phần mở rộng, dự báo USD, đánh giá baseline và demo tương tác. Các đầu ra này đáp ứng hướng kỹ thuật của Topic 4. Việc dự báo giá thực hiện được không đồng nghĩa dự báo hiệu quả hơn baseline hoặc đủ dùng giao dịch.

Ở mức hiệu quả dự báo, model gốc không đạt ưu thế so với persistence trên test đã khóa. Nhánh residual là cải tiến có ghi nhận, nhưng mức nhỉnh baseline nhỏ và không còn một test mới độc lập sau phát triển. Vì vậy, câu trả lời trung thực là đã có hệ thống và bằng chứng thực nghiệm, nhưng chưa chứng minh lợi thế dự báo bền vững của LSTM.

### 10.2. Các giới hạn chính

1. **Dữ liệu:** một ticker, một feature và adjusted close hồi cứu; khả năng khái quát sang cổ phiếu, nguồn dữ liệu hoặc thời kỳ khác chưa được kiểm.
2. **Thiết kế phát triển:** validation được dùng chọn model; test cũ đã được quan sát trước nhánh residual. Không được tái gắn nhãn thành holdout độc lập.
3. **Ngân sách:** LSTM tìm lookback còn CNN dùng một kiến trúc cố định; một số run chạm trần epoch. Chưa chứng minh hội tụ hoặc tối ưu hai họ model.
4. **Độ phụ thuộc của mẫu:** cửa sổ H5 chồng lấn; ba seed đo biến thiên khởi tạo trong cùng dữ liệu, không đại diện ba thị trường độc lập.
5. **Độ mạnh bằng chứng:** chưa khóa ngưỡng cải thiện thực tiễn hoặc kiểm định ý nghĩa thống kê. Lợi thế vài phần nghìn USD RMSE ở H1 không tự là lợi ích sử dụng.
6. **Giải thích:** gates/gradient/history probes mô tả phép tính và độ nhạy trong phạm vi kiểm, không xác định quan hệ nhân quả kinh tế.
7. **Sản phẩm và bàn giao:** đã kiểm local, cài mới và giải nén riêng cùng máy; chưa xác nhận máy thành viên khác, triển khai Internet hoặc load test. Quyền phân phối dữ liệu còn chờ làm rõ.

### 10.3. Hướng tiếp tục có kiểm soát

Trước hết cần hoàn tất biên bản người nhận, quyền dữ liệu và yêu cầu định dạng nộp. Nếu nghiên cứu hiệu quả dự báo tiếp tục trong tương lai, cần chốt protocol và một giai đoạn chưa quan sát trước mọi thay đổi mới; không dùng lại test cũ để tạo cảm giác kiểm định độc lập. Mọi thay đổi scope, data hoặc model phải được nhóm/giảng viên chấp thuận và ghi version mới. Báo cáo không đề nghị train thêm như điều kiện để làm đẹp kết quả hiện tại.

### 10.4. Kết luận

Đồ án đã xây dựng một pipeline dự báo adjusted close AAPL có quản lý dữ liệu và artifacts, triển khai LSTM một bước, LSTM năm bước, CNN một bước, persistence và hệ thống API/frontend để trình diễn. Thực nghiệm gốc cho thấy mạng phức tạp hơn chưa chắc vượt baseline đơn giản. Nhánh residual khắc phục đáng kể lỗi dự báo mức giá của model gốc, nhưng lợi thế so persistence nhỏ và không phải bằng chứng trên holdout mới.

Kết quả quan trọng của đồ án là quá trình xây dựng và kiểm chứng minh bạch: báo đầy đủ seed/horizon, giữ kết quả bất lợi, phân tích giới hạn và tách chất lượng phần mềm khỏi chất lượng dự báo. Nhóm không khẳng định LSTM luôn thắng, đã tìm được quy luật giá hoặc đem lại lợi nhuận đầu tư.

## 11. Tài liệu tham khảo

[1] PyTorch. [*LSTM — PyTorch 2.14 documentation*](https://docs.pytorch.org/docs/2.14/generated/torch.nn.LSTM.html). Công thức và interface `nn.LSTM`. Truy cập 28/11/2026.

[2] PyTorch. [*Conv1d — PyTorch 2.14 documentation*](https://docs.pytorch.org/docs/2.14/generated/torch.nn.Conv1d.html). Interface và phép convolution theo một chiều. Truy cập 28/11/2026.

[3] Kingma, D.P.; Ba, J. [*Adam: A Method for Stochastic Optimization*](https://arxiv.org/abs/1412.6980). ICLR 2015; arXiv:1412.6980. Truy cập 28/11/2026.

[4] yfinance. [*README và Legal Stuff*](https://github.com/ranaroussi/yfinance#readme). Truy cập 28/11/2026. Thư viện và quyền đối với dữ liệu Yahoo cần được phân biệt.

[5] Nhóm 4. *Đề gốc và mẫu đăng ký coursework*. Tài liệu nội bộ `docs/đề_yêu_cầu.md`, `docs/yêu_cầu_mẫu_đề_tài.md`.

[6] Nhóm 4. *Protocol đánh giá cuối và contract luồng dữ liệu*. `docs/TV6_Final_Evaluation_Protocol.md`, `docs/04_Data_Flow_and_Contracts.md`.

[7] Nhóm 4. *Kết quả thực nghiệm và bảng báo cáo đã đối chiếu*. `reports/tables/TV6_Final_Comparison.csv`, `TV6_Final_Per_Horizon.csv`, `TV6_Final_Per_Seed.csv`, kèm `TV6_Final_Tables_Provenance.json`.

[8] Nhóm 4. *Báo cáo phát triển residual và hoàn thiện bàn giao*. `reports/audits/TV6_Residual_Development_Results.md`, `TV6_LSTM_Candidate_Completion.md`, `TV6_Item10_Final_Audit.md`, `TV6_Closure_and_Handoff.md`.

Mã nguồn tham chiếu: https://github.com/baochan24/Stock_Forecasting_Group4. Commit `5684afc` đã công bố phần hoàn thiện TV6 trước khi tổng hợp báo cáo chính này. Không mặc định nội dung mới của báo cáo đã được commit hoặc push.

## 12. Phụ lục truy vết kết quả và mã nguồn

### 12.1. Đối chiếu yêu cầu đề với đầu ra

| Yêu cầu | Đầu ra và nơi kiểm chứng |
|---|---|
| Yahoo Finance và chuỗi quá khứ | Snapshot/version/metadata; notebook 01–02 |
| LSTM dự báo phiên tiếp theo | `backend/models/lstm_one_step/`; API predictions; màn Dự báo H1 |
| Mở rộng nhiều bước | `backend/models/lstm_multi_step/`; metric H5; màn Dự báo 5 phiên |
| CNN vs.LSTM | `backend/models/cnn_one_step/model.py`; bảng kết quả cùng cohort |
| Mã nguồn/cài đặt/demo | Backend/frontend/scripts; mục 8–9 của báo cáo; hướng dẫn thành viên |
| So sánh baseline | Persistence và MAE/RMSE theo seed/horizon/phase |
| Phân tích lỗi/giới hạn | Mục 7 và 10; notebook 06; audit chuyên môn |

### 12.2. Bản đồ mã nguồn chính

| Phần | Thư mục/file |
|---|---|
| Thu thập và kiểm định | `backend/data/acquisition/`, `backend/data/validation/` |
| Preprocessing và scaler | `backend/data/preparation/`, `backend/data/transforms/`, `backend/artifacts/` |
| LSTM/CNN | `backend/models/lstm_one_step/`, `lstm_multi_step/`, `cnn_one_step/` |
| Training và thí nghiệm | `backend/training/`, `backend/experiments/runner/` |
| Baseline/inference/metric | `backend/baselines/`, `backend/inference/`, `backend/evaluation/` |
| Trace và phân tích lỗi | `backend/model_trace/`, `backend/error_analysis/` |
| API và UI | `backend/api/`, `backend/services/`, `frontend/` |
| Handoff verifier | `scripts/verify_tv6_web_handoff.py`; nhận `--http`, `--reviewer`, `--output` |
| Browser checker | `scripts/check_tv6_frontend.mjs`; nhận `--python`, `--browser` |

### 12.3. Các định danh phục vụ tái lập

Dataset: `aapl_2015_2025_acq_20261119T141302002415Z`. Scaler gốc: `aapl_scaler_20261120T124720810874Z`. Release demo: `aapl-research-residual-v1`. Semantic SHA release: `a4b04a50c3e499b95407a5a8f9de379a40f6371bbb532cc01df90fdb2b5719a3`.

Gói runtime web đã kiểm: `TV6_Web_Handoff_20261128T035907772403Z.zip`; SHA-256 `94c5505cbd25711486f5eba89013deb04b8ce9ed65084e5a84c29dfda1c8eefd`. Đây là định danh gói được kiểm tại thời điểm báo cáo, không hàm ý gói đã chứa bản báo cáo chính mới hoặc đã được phân phối công khai.

### 12.4. Số liệu từng seed để đối chiếu

<!-- BEGIN:AUTO:PER_SEED -->
| Giai đoạn | Mô hình | H | Seed | MAE USD | RMSE USD |
|---|---|---|---|---|---|
| Gốc | LSTM gốc | 1 | 42 | 9,977535 | 13,404994 |
| Gốc | CNN gốc | 1 | 42 | 8,603183 | 10,574624 |
| Gốc | Persistence | 1 | — | 2,476989 | 3,654583 |
| Gốc | LSTM gốc | 1 | 123 | 9,961957 | 12,690525 |
| Gốc | CNN gốc | 1 | 123 | 7,055796 | 8,799492 |
| Gốc | LSTM gốc | 1 | 456 | 12,749535 | 15,999605 |
| Gốc | CNN gốc | 1 | 456 | 8,828708 | 10,845147 |
| Gốc | LSTM gốc | 5 | 42 | 12,377786 | 15,786798 |
| Gốc | Persistence | 5 | — | 4,632497 | 6,707243 |
| Gốc | LSTM gốc | 5 | 123 | 12,823756 | 16,324077 |
| Gốc | LSTM gốc | 5 | 456 | 12,610284 | 16,355468 |
| Sau phát triển/test cũ | Persistence | 1 | — | 2,476989 | 3,654583 |
| Sau phát triển/test cũ | LSTM residual | 1 | 42 | 2,465605 | 3,652406 |
| Sau phát triển/test cũ | LSTM residual | 1 | 123 | 2,465336 | 3,652103 |
| Sau phát triển/test cũ | LSTM residual | 1 | 456 | 2,466734 | 3,651726 |
| Sau phát triển/test cũ | Persistence | 5 | — | 4,632497 | 6,707243 |
| Sau phát triển/test cũ | LSTM residual | 5 | 42 | 4,606944 | 6,676341 |
| Sau phát triển/test cũ | LSTM residual | 5 | 123 | 4,608985 | 6,686925 |
| Sau phát triển/test cũ | LSTM residual | 5 | 456 | 4,606980 | 6,685254 |

<!-- END:AUTO:PER_SEED -->

Các dòng ở phụ lục chỉ chọn H1 và H 5 overall để giữ bảng ngắn. File `reports/tables/TV6_Final_Per_Seed.csv` có đủ 59 dòng bao gồm các horizon. Không bỏ seed do kết quả bất lợi; baseline không có seed học.
