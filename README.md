# llm-api — Dịch vụ LLM tiếng Việt: Chat, Trích xuất thông tin & Tool calling

Dịch vụ backend nhỏ gọn bọc LLM API theo chuẩn **OpenAI-compatible**, tập trung vào **dữ liệu tiếng Việt**. Dự án gồm 3 năng lực cốt lõi của một ứng dụng LLM thực tế, đóng gói thành REST API bằng **FastAPI** và chạy bằng **Docker**:

| Năng lực | Mô tả |
|---|---|
| 💬 **Chat có streaming** | Hội thoại nhiều lượt, trả lời từng phần theo thời gian thực, giữ lịch sử hội thoại theo cửa sổ trượt để kiểm soát số token. |
| 🧾 **Trích xuất có cấu trúc** | Từ một đoạn văn tiếng Việt tự do (tin nhắn đặt hàng, ghi chú khách hàng...) trích ra **tên, số điện thoại, địa chỉ** dưới dạng JSON đúng schema, kiểm tra và chuẩn hóa bằng **Pydantic v2**, tự retry khi LLM trả sai. |
| 🛠️ **Tool calling** | LLM tự quyết định gọi hàm Python (máy tính, tra tỷ giá) để trả lời chính xác thay vì tự đoán. |

> 🚧 Dự án đang được xây dựng; README mô tả phạm vi khi hoàn thành.

---

## Kiến trúc

```mermaid
flowchart LR
    U["Client<br/>(curl / frontend)"] -->|HTTP| API["FastAPI"]
    API -->|/chat| CHAT["Chat + streaming<br/>+ lịch sử hội thoại"]
    API -->|/extract| EXT["Trích xuất JSON<br/>+ Pydantic validate + retry"]
    CHAT --> TOOLS["Tool calling<br/>(máy tính, tỷ giá)"]
    CHAT --> LLM["LLM API<br/>OpenAI-compatible"]
    EXT --> LLM
    TOOLS --> LLM
```

**Điểm thiết kế chính**
- **Không khóa nhà cung cấp:** dùng SDK `openai` chính thức, cấu hình hoàn toàn qua biến môi trường → chuyển giữa OpenAI, OpenRouter, Ollama hay gateway bất kỳ chỉ bằng cách đổi `.env`, không sửa code.
- **Không tin output của LLM:** mọi JSON từ LLM đều đi qua Pydantic (kiểu dữ liệu + quy tắc nghiệp vụ như chuẩn hóa số điện thoại Việt Nam `+84 912-345-678` → `0912345678`); nếu sai, gửi lại lỗi cụ thể để LLM tự sửa, giới hạn số lần thử để kiểm soát chi phí.
- **Chống bịa thông tin:** trường không có trong văn bản trả về `null` thay vì để LLM tự điền; `temperature=0` cho tác vụ trích xuất.
- **Xử lý lỗi API rõ ràng:** timeout, lỗi kết nối, sai API key, rate limit được bắt riêng, không làm hỏng lịch sử hội thoại.

---

## Công nghệ

Python 3.14 · [uv](https://docs.astral.sh/uv/) · `openai` SDK · Pydantic v2 · FastAPI · Docker · python-dotenv

---

## Cài đặt & chạy

### 1. Cấu hình
```bash
cp .env.example .env
```
Điền vào `.env`:

| Biến | Ý nghĩa | Ví dụ |
|---|---|---|
| `LLM_BASE_URL` | Endpoint OpenAI-compatible | `https://api.openai.com/v1` |
| `LLM_API_KEY` | API key của nhà cung cấp | `sk-...` |
| `LLM_MODEL` | Tên model | `gpt-4o-mini` |

### 2. Chạy local
```bash
uv sync
uv run python main.py          # chatbot dòng lệnh (gõ /reset để xóa lịch sử, exit để thoát)
```

### 3. Chạy bằng Docker
```bash
docker build -t llm-api .
docker run --env-file .env -p 8000:8000 llm-api
```

---

## API

### `POST /chat`
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "1 USD đổi được bao nhiêu VND?"}'
```

### `POST /extract`
```bash
curl -X POST http://localhost:8000/extract \
  -H "Content-Type: application/json" \
  -d '{"text": "Chị Lan đặt 2 áo, sđt 0912.345.678, giao 12 Nguyễn Huệ, Q1"}'
```
Kết quả:
```json
{
  "name": "Lan",
  "phone": "0912345678",
  "address": "12 Nguyễn Huệ, Q1"
}
```

Tài liệu API tương tác (Swagger UI) tại `http://localhost:8000/docs` khi server đang chạy.
