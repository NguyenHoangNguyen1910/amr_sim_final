# Chạy mô phỏng Reeman 8020 từ repo

Cần Docker Engine với Docker Compose trên máy Linux x86-64 hoặc Docker Desktop ở chế độ Linux containers trên Windows.

Chạy từ thư mục repo.

```bash
docker compose -f docker-compose.reeman.yml up -d --build --wait
```

Mở [dashboard 8020](http://127.0.0.1:8020/). Lần build đầu cần Internet để tải các base Ubuntu, uv, gói APT và các dependency Python trong `uv.lock`. Compose build hai service từ repo. Các gói runtime trong `vendor/reeman/linux-amd64/` đã có sẵn khi checkout. Luồng này không tải `noetic-8020` hoặc `gazebo-8020` của Reeman và không cần file TAR gốc trên máy chạy.

## Các thành phần

| Phần | Nguồn |
|---|---|
| Mô phỏng Gazebo, bridge và dashboard | `src/reeman/`, `src/sim/` và `Dockerfile`. |
| Node Reeman, Cartographer, ROS Noetic và thư viện ABI cũ | Các gói runtime trong `vendor/reeman/linux-amd64/`. Dockerfile Noetic xác minh SHA-256 trước khi giải nén để giữ quyền thực thi và symlink trên Linux. |
| Driver depth mô phỏng | `src/reeman/gazebo_depth.cpp` được build với header và `libOpenNI2.so` gốc. |
| Dependency hệ thống Noetic | Ubuntu Focal và danh sách APT trong `src/reeman/docker/noetic-apt.txt`. |

Compose mặc định chạy world `room`. Đặt biến môi trường `REEMAN_WORLD=map` để chạy bản đồ mặc định đi kèm. Hai service dùng chung `reeman-run` cho socket và file phiên chạy, còn `reeman-data` giữ bản đồ và tuyến đường qua các lần khởi động. Profile `reeman` trong `docker-compose.yml` dùng chung cấu hình này. Để chạy nhiều bản song song, dùng tên project riêng qua `-p` và đặt hai biến cổng host `REEMAN_HTTP_HOST_PORT` và `REEMAN_GZ_HOST_PORT`.

## Kiểm tra mô phỏng

Chạy smoke test sau khi cả hai service đã báo healthy. Luồng 8020 dùng driver IMU gốc, phát `/imu` với frame `base_link`.

```bash
docker compose -f docker-compose.reeman.yml exec -T reeman-noetic bash -c '
  source /opt/ros/noetic/setup.bash &&
  source /home/reeman/catkin_ws/install_isolated/setup.bash &&
  source /home/reeman/reeman_ws/install/setup.bash &&
  python3 /sim/smoke.py --imu-frame base_link --plan
'
```

Dừng mô phỏng bằng `docker compose -f docker-compose.reeman.yml down`.

## Tạo lại gói runtime từ backup

Cần Python 3.11+. Lệnh này dành cho việc cập nhật runtime từ bản backup đã có.

```bash
python src/reeman/docker/vendor_runtime.py ubuntu_root_full-001.tar vendor/reeman/linux-amd64
```

Nguồn của các binary và bản đồ là `ubuntu_root_full-001.tar` (Ubuntu 20.04.6 và ROS Noetic, Linux amd64). Các cây cài đặt chứa binary Reeman đã biên dịch. Rà soát quyền phân phối binary và dữ liệu bản đồ trước khi công khai repo.
