from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator
import re


class profile(BaseModel):
    model_config = ConfigDict(extra="forbid")  # gặp khóa lạ thì báo ValidationError

    name: str | None = Field(default = None, description="Chép đầy đủ nội dung tên riêng, tên thì không chứa tiền tố xưng hô, không nhập thì để null")
    phone: str | None = Field(default= None, description="Số điện thoại lấy đúng số người dùng nhập không thêm bớt gì, không nhập thì để null")
    address: str | None = Field(default= None, description="Địa chỉ người dùng cung cấp, yêu cầu chép nguyên văn, không thêm hay lặp, không nhập thì để null")

    @field_validator("phone")
    @classmethod
    def normalize_phone(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cvalue = re.sub(r"\D","",value)
        if not cvalue:
            return None
        if cvalue.startswith("84"): 
            cvalue = "0" + cvalue[2:]
        if cvalue.startswith("0") is not True:
            print("Số điện thoại bắt đầu bằng 0")
            return None
        if len(cvalue) != 10:
            print("Số điện thoại phải đủ 10 số")
            return None
        return cvalue











if __name__ == "__main__":
    # Mỗi ca gồm: (tên ca, JSON đầu vào, kết quả mong đợi)
    cases = [
        ("A. Đủ 3 trường", '{"name": "Lan", "phone": "0912345678", "address": "Quận 7"}', "OK, đủ 3 trường"),
        ("B. Thiếu khóa address", '{"name": "Lan", "phone": "0912345678"}', "OK, address=None"),
        ("C. phone là số", '{"name": "Lan", "phone": 912345678, "address": "Quận 7"}', "bạn tự đoán"),
        ("D. Có dấu chấm", '{"name": "Lan", "phone": "0912.345.678", "address": "Quận 7"}', "phone=0912345678"),
        ("E. Đầu +84", '{"name": "Lan", "phone": "+84 912-345-678", "address": "Quận 7"}', "phone=0912345678"),
        ("F. phone null", '{"name": "Lan", "phone": null, "address": "Quận 7"}', "phone=None"),
        ("G. phone rỗng", '{"name": "Lan", "phone": "", "address": "Quận 7"}', "phone=None"),
        ("H. Thiếu chữ số", '{"name": "Lan", "phone": "0912.345", "address": "Quận 7"}', "theo thiết kế bạn chọn"),
    ]

    for label, raw, expected in cases:
        print(f"\n{label}")
        print("  Mong đợi:", expected)
        try:
            print("  Thực tế : OK ", repr(profile.model_validate_json(raw)))
        except ValidationError as exc:
            print("  Thực tế : LỖI", exc)
