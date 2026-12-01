# Chạy mô phỏng Reeman 8020 từ repo

Cần Docker Engine với Docker Compose trên máy Linux x86-64 hoặc Docker Desktop ở chế độ Linux containers trên Windows.

Chạy từ thư mục repo.

```bash
docker compose -f docker-compose.reeman.yml up -d --build --wait
```

Mở [dashboard 8020](http://127.0.0.1:8020/). Lần build đầu cần Internet để tải các base Ubuntu, uv, gói APT và các dependency Python trong `uv.lock`. Compose build hai service từ repo. Các file runtime đã chọn nằm trong `vendor/reeman/linux-amd64/runtime/` và có sẵn khi checkout. Luồng này không tải `noetic-8020` hoặc `gazebo-8020` của Reeman và không cần file TAR gốc trên máy chạy.

## Các thành phần

| Phần | Nguồn |
|---|---|
| Mô phỏng Gazebo, bridge và dashboard | `src/reeman/`, `src/sim/` và `Dockerfile`. |
| Node Reeman, Cartographer, ROS Noetic và thư viện ABI cũ | Các file riêng lẻ trong `vendor/reeman/linux-amd64/runtime/`. Dockerfile Noetic chỉ cài file có trong `runtime-files.txt`, kiểm tra SHA-256 và đặt lại quyền Linux trước khi chạy. |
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

## Các file runtime trong repo

Danh sách `vendor/reeman/linux-amd64/runtime-files.txt` ghi quyền Linux, SHA-256 và đường dẫn của từng file. File được chọn từ bản cài Reeman và Cartographer, ROS Noetic, ba thư viện tương thích ABI và bộ bản đồ mặc định. Các node Reeman dùng binary đã biên dịch nguyên bản từ backup Ubuntu 20.04.6.

Khi cập nhật binary hoặc cấu hình, đặt file đúng đường dẫn trong `runtime/` và cập nhật mục tương ứng trong manifest. Sau đó build lại và kiểm tra cả hai chế độ `room` và `map`.
