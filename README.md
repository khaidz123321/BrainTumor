## Modify
1. **Kiến trúc Microservices**: 
   - **Backend Web (Django)**: Quản lý người dùng, lịch sử chẩn đoán + giao diện.
   - **AI Engine (FastAPI)**: Chuyên xử lý model. Giảm tải cho Web Server + dễ update model.

2. **Cơ sở dữ liệu**: Chuyển SQLite sang PostGreSQL. 

3. **Bảo mật**: Áp dụng biến môi trường (.env) để bảo vệ mã khóa Secret Key và thông tin Database.

4. **Cấu trúc .env**: Anh em tạo file .env theo form sau nhé: 
# Thông tin PostgreSQL
DB_NAME=ten_dtb
DB_USER=postgres
DB_PASSWORD=pass_postgre
DB_HOST=127.0.0.1
DB_PORT=5432
# Thông tin bảo mật Django
SECRET_KEY="key_cua_ae"
DEBUG=True

5. **Cách chạy**: Sử dụng file `run.bat`. Chi tiết thì ae ấn vào file .bat nhé.