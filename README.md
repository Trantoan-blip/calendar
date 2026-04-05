## Cài đặt môi trường

``bash
python -m pip install fastapi uvicorn sqlalchemy pydantic "pydantic[email]" google-api-python-client google-auth python-multipart
``


## Vào config.py sửa :
`` bash
GOOGLE_CALENDAR_ID = "your-calendar@gmail.com"
``

** Thành email Google Calendar của bạn. ** 



## Thêm file service_account.json

### Cách lấy service_account.json
**Bước 1**

-Vào Google Cloud Console

**Bước 2**

-Chọn project của bạn

**Bước 3**
Vào:

-IAM & Admin
-Service Accounts

**Bước 4**

Tạo service account hoặc chọn service account đã có

**Bước 5**

-Vào tab Keys
-Chọn Add Key
-Chọn Create new key
-Chọn JSON

-Google sẽ tải về 1 file .json


**Bước 6**

Đổi tên file đó thành: service_account.json

rồi chép vào thư mục:


## Trên máy tính, bạn mở như này:


**Bước 1:**

-Vào Google Calendar.

-Nhìn cột bên trái, tìm phần “Lịch của tôi”.

-Di chuột vào đúng lịch bạn muốn dùng

-Bấm biểu tượng ba chấm cạnh tên lịch.

-Chọn “Settings and sharing” / “Cài đặt và chia sẻ”.


### Trong trang đó, để share cho service account:

-Tìm mục “Share with specific people or groups” / “Chia sẻ với những người hoặc nhóm cụ thể”

-Bấm Add people and groups

-Dán email service account (client_email) lấy từ service_account.json

-Cấp quyền “Make changes to events” hoặc cao hơn nếu cần. Google cho phép bạn chọn mức quyền khi chia sẻ lịch.

## Chạy backend

``bash
python -m uvicorn main:app --reload
``
