import json

from openai import OpenAI
from pydantic import ValidationError

from extract import profile
from main import create_client


def extract_info(client: OpenAI, model: str, text: str) -> profile | None:
    system_prompt = "Chỉ trích thông tin có trong văn bản, không có thì null"
    schema_text = json.dumps(profile.model_json_schema(), ensure_ascii=False)

    # Tạo NGOÀI vòng lặp để các lần thử sau còn giữ được lỗi của lần trước
    messages = [
        {"role": "system", "content": f"{system_prompt}, Trả về duy nhất JSON khớp schema sau:\n{schema_text}"},
        {"role": "user", "content": text},
    ]

    for attempt in range(3):  # 1 lần đầu + 2 lần thử lại
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0.0,
            response_format={"type": "json_object"},
        )
        raw_json = response.choices[0].message.content or ""

        try:
            return profile.model_validate_json(raw_json)  # thành công thì thoát hàm luôn
        except ValidationError as exc:
            print(f"Lần {attempt + 1} lỗi: {exc}")
            # Gửi lại câu trả lời hỏng kèm lỗi để LLM biết đường sửa
            messages.append({"role": "assistant", "content": raw_json})
            messages.append({"role": "user", "content": f"JSON bị lỗi: {exc}. Hãy sửa lại, chỉ trả về JSON."})

    return None  # hết 3 lần vẫn lỗi


if __name__ == "__main__":
    client, model = create_client()
    print(extract_info(client, model, "Anh Minh đặt 1 quần, giao Quận 7"))