#!/bin/zsh
set -e
echo "=== Thiết lập UFC Shop Django trên macOS (zsh / python3) ==="
echo "1. Tạo môi trường ảo venv..."
python3 -m venv venv
echo "2. Kích hoạt venv và cài đặt thư viện..."
source venv/bin/activate
python3 -m pip install --upgrade pip
pip install -r requirements.txt
echo "3. Khởi tạo cơ sở dữ liệu & nạp 25 sản phẩm + đánh giá..."
python3 manage.py makemigrations store orders chat
python3 manage.py migrate
python3 manage.py seed_ufc_data
echo "=== Hoàn tất! Chạy: source venv/bin/activate && python3 manage.py runserver ==="
