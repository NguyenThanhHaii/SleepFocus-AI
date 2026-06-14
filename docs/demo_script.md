# SleepFocus-AI Demo Script

## 1. Mục tiêu demo

Demo này dùng để trình bày nhanh hệ thống SleepFocus-AI trong khoảng **3–5 phút**.

Mục tiêu của demo:

- Giới thiệu bài toán dự đoán `cognitive_performance_score`.
- Trình bày hệ thống backend + frontend đã triển khai.
- Minh họa quy trình nhập dữ liệu, chạy dự đoán và xem giải thích XAI.
- Nhấn mạnh hệ thống là **nguyên mẫu nghiên cứu**, không phải công cụ y tế.
- Giải thích vì sao hệ thống deploy model `deployable_feature` thay vì model `full_feature`.

---

## 2. Chuẩn bị trước khi demo

Trước khi bắt đầu demo, cần đảm bảo hệ thống đã chạy bằng Docker Compose.

Tại root project:

```powershell
cd D:\project-ml-engineering\SleepFocus-AI
docker compose up --build
```

Các địa chỉ cần mở sẵn:

```text
Frontend dashboard: http://localhost:8080
Backend API docs:   http://localhost:8000/docs
Backend health:     http://localhost:8000/health
Model info:         http://localhost:8000/model-info
```

Nên mở sẵn các tab:

1. `http://localhost:8080`
2. `http://localhost:8000/docs`
3. Terminal đang chạy `docker compose up --build`

---

## 3. Demo script 3–5 phút

### Phần 1 — Giới thiệu dự án

**Thời lượng:** 30–45 giây

**Nội dung nói:**

> Đây là hệ thống SleepFocus-AI, một nguyên mẫu nghiên cứu sử dụng machine learning để dự đoán điểm hiệu suất nhận thức ngày hôm sau dựa trên các thông tin về giấc ngủ, lối sống và một số yếu tố liên quan.
>
> Bài toán chính của dự án là bài toán regression, với target là `cognitive_performance_score`.
>
> Mục tiêu của dự án không phải là chẩn đoán y khoa, mà là đánh giá mô hình học máy, phân tích rủi ro rule leakage, giải thích mô hình bằng XAI và triển khai thành một prototype có backend, frontend và Docker deployment.

**Thao tác trên màn hình:**

- Mở frontend tại:

```text
http://localhost:8080
```

- Chỉ vào tiêu đề dashboard và phần disclaimer.

---

### Phần 2 — Giải thích model được deploy

**Thời lượng:** 45–60 giây

**Nội dung nói:**

> Trong quá trình benchmark, mô hình dùng bộ đặc trưng `full_feature` đạt kết quả tốt nhất, với Test MAE khoảng 4.62 và R² khoảng 0.932.
>
> Tuy nhiên, model đó có sử dụng `sleep_quality_score`, đây là biến có rủi ro rule leakage và không phù hợp để dùng làm input mặc định trong một ứng dụng người dùng nhập liệu.
>
> Vì vậy, hệ thống triển khai thực tế sử dụng model `deployable_feature`, với vai trò `prototype_candidate`.
>
> Model deployable có Test MAE khoảng 6.89, RMSE khoảng 8.64 và R² khoảng 0.849. Kết quả thấp hơn model benchmark, nhưng phù hợp hơn với mục tiêu triển khai có trách nhiệm.

**Thao tác trên màn hình:**

- Chỉ vào card “Trạng thái mô hình” hoặc “Model status”.
- Nếu cần, mở:

```text
http://localhost:8000/model-info
```

- Nhấn mạnh:

```text
model_role = prototype_candidate
scenario = deployable_feature
```

---

### Phần 3 — Nhập dữ liệu và chạy dự đoán

**Thời lượng:** 60–90 giây

**Nội dung nói:**

> Ở frontend, người dùng chỉ bắt buộc nhập ba thông tin chính: thời lượng ngủ, có tập thể dục trong ngày hay không, và mức stress.
>
> Các trường còn lại là optional. Nếu người dùng không nhập, backend vẫn xử lý bằng pipeline preprocessing đã được fit trong giai đoạn data preparation.
>
> Điều này giúp prototype dễ dùng hơn, đồng thời response vẫn thông báo chất lượng dữ liệu đầu vào và số lượng trường bị thiếu.

**Thao tác trên màn hình:**

- Có thể bấm nút **Dữ liệu mẫu** để demo nhanh.
- Hoặc nhập tay 3 trường bắt buộc:

```text
Thời lượng ngủ: 7.2
Tập thể dục trong ngày: Có
Mức stress: 4
```

- Bấm **Chạy dự đoán**.

**Nội dung nói sau khi có kết quả:**

> Kết quả trả về gồm điểm dự đoán, nhóm hiệu suất, sai số điển hình và khoảng điểm tham khảo.
>
> Sai số điển hình khoảng ±6.89 điểm, được lấy từ MAE của model deployable trên test set.
>
> Khoảng điểm này không phải là confidence interval thống kê, mà là một chỉ báo thực tế dựa trên sai số trung bình của mô hình.

---

### Phần 4 — Diễn giải kết quả và hướng cải thiện

**Thời lượng:** 45–60 giây

**Nội dung nói:**

> Phần diễn giải kết quả giúp người dùng hiểu score đang nằm ở mức nào và nên đọc kết quả như thế nào.
>
> Nếu điểm thấp hoặc trung bình, hệ thống không đưa ra kết luận y tế. Thay vào đó, chỉ gợi ý các hướng cải thiện sức khỏe tổng quát như ngủ đủ hơn, giảm stress, hạn chế caffeine hoặc rượu trước khi ngủ, và duy trì vận động hợp lý.
>
> Các gợi ý này chỉ mang tính tham khảo và không thay thế tư vấn chuyên môn.

**Thao tác trên màn hình:**

- Cuộn tới phần **Diễn giải kết quả**.
- Chỉ vào các nội dung:

```text
- predicted score
- performance band
- estimated score range
- input quality
- warnings
```

---

### Phần 5 — Giải thích XAI bằng SHAP

**Thời lượng:** 45–60 giây

**Nội dung nói:**

> Sau khi dự đoán, frontend tự động gọi thêm endpoint `/explain` để lấy giải thích cho prediction.
>
> Hệ thống sử dụng SHAP để chỉ ra các yếu tố đang làm tăng hoặc làm giảm dự đoán của model cho trường hợp cụ thể này.
>
> Ví dụ, một số yếu tố có thể đóng góp dương vào score, trong khi một số yếu tố khác đóng góp âm.
>
> Tuy nhiên, cần lưu ý rằng SHAP chỉ giải thích hành vi của mô hình. SHAP không chứng minh quan hệ nhân quả. Nghĩa là một yếu tố làm tăng prediction không đồng nghĩa chắc chắn rằng thay đổi yếu tố đó sẽ làm tăng hiệu suất nhận thức trong thực tế.

**Thao tác trên màn hình:**

- Chỉ vào panel XAI.
- Nói rõ hai nhóm:

```text
Yếu tố làm tăng dự đoán
Yếu tố làm giảm dự đoán
```

---

### Phần 6 — Backend API và deployment

**Thời lượng:** 45–60 giây

**Nội dung nói:**

> Phần backend được xây dựng bằng FastAPI. Backend có các endpoint chính gồm `/health`, `/model-info`, `/predict` và `/explain`.
>
> Frontend React gọi trực tiếp các endpoint này để chạy dự đoán và lấy giải thích.
>
> Toàn bộ hệ thống đã được đóng gói bằng Docker Compose, gồm hai service: backend FastAPI và frontend React được serve bằng Nginx.
>
> Điều này giúp hệ thống có thể chạy lại bằng một lệnh `docker compose up --build`, phù hợp cho demo và triển khai local.

**Thao tác trên màn hình:**

- Mở tab:

```text
http://localhost:8000/docs
```

- Chỉ vào các endpoint:

```text
GET /health
GET /model-info
POST /predict
POST /explain
```

- Quay lại terminal Docker Compose và chỉ ra backend + frontend đang chạy.

---

### Phần 7 — Kết luận demo

**Thời lượng:** 20–30 giây

**Nội dung nói:**

> Tóm lại, SleepFocus-AI đã hoàn thiện pipeline từ data audit, modeling, leakage analysis, XAI cho đến backend, frontend và Docker deployment.
>
> Điểm quan trọng nhất của dự án không chỉ là chọn model có metric cao nhất, mà là phân biệt giữa model benchmark và model deployable.
>
> Vì vậy, hệ thống triển khai dùng model `deployable_feature` để cân bằng giữa hiệu năng, khả năng giải thích và tính phù hợp khi đưa vào prototype người dùng.

---

## 4. Checklist khi demo trực tiếp

Trước khi trình bày:

```text
[ ] Docker Desktop đang chạy
[ ] docker compose up --build chạy thành công
[ ] Frontend mở được tại http://localhost:8080
[ ] Backend mở được tại http://localhost:8000/docs
[ ] /health trả về OK
[ ] /model-info hiển thị model deployable
[ ] Bấm Dữ liệu mẫu trên frontend hoạt động
[ ] Bấm Chạy dự đoán có kết quả
[ ] XAI panel tự động hiển thị
[ ] Không có lỗi CORS
[ ] Không có lỗi layout
```

---

## 5. Nếu gặp lỗi khi demo

### Frontend không gọi được backend

Kiểm tra backend:

```powershell
Invoke-RestMethod http://localhost:8000/health
```

Kiểm tra Docker:

```powershell
docker compose ps
```

### CORS error

Kiểm tra backend đã cho phép:

```text
http://localhost:8080
http://127.0.0.1:8080
```

### Port bị chiếm

Dừng container cũ:

```powershell
docker compose down
```

Chạy lại:

```powershell
docker compose up --build
```

---

## 6. Câu nói ngắn để kết thúc

> SleepFocus-AI là một prototype AI có trách nhiệm: không chỉ dự đoán, mà còn phân tích leakage, báo sai số, giải thích bằng XAI và nêu rõ giới hạn sử dụng.
