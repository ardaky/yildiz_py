# yildiz_py — Kaplumbağayla Yıldız Çizme

ROS 2 Humble + turtlesim ile 5 köşeli yıldız çizen Python paketi.

1. Kaplumbağa `go_to_goal` ile **(3.0, 3.0)** noktasına gider ve yönünü **0°** yapar.
2. **Bonus:** Çizime başlamadan önce `/clear` servisi çağrılır (ekran temizlenir).
3. **5 kez:** `kenar` birim ileri git, **144° sola** dön → yıldız.
4. Kenar uzunluğu `kenar` parametresiyle ayarlanır (varsayılan **4.0**).

![Turtlesim ekran görüntüsü](turtlesim_yildiz.png)

## Paket oluşturma

```bash
cd ~/ros2_ws/src
ros2 pkg create --build-type ament_python yildiz_py \
  --dependencies rclpy geometry_msgs turtlesim std_srvs
```

## Derleme

```bash
cd ~/ros2_ws
colcon build --packages-select yildiz_py
source install/setup.bash
```

## Çalıştırma

**Yöntem 1: İki terminal**

```bash
# Terminal 1
ros2 run turtlesim turtlesim_node

# Terminal 2 (varsayılan kenar = 4.0)
ros2 run yildiz_py yildiz

# Farklı kenar uzunluğu ile
ros2 run yildiz_py yildiz --ros-args -p kenar:=3.0
```

**Yöntem 2: Launch dosyası (turtlesim + yıldız düğümü birlikte)**

```bash
ros2 launch yildiz_py yildiz.launch.py
ros2 launch yildiz_py yildiz.launch.py kenar:=3.0
```

> Not: `kenar` ondalıklı sayı (double) olmalı: `3` değil `3.0` yazın.

## Kullanılan topic / servisler

| Ad | Tür | Görev |
|----|-----|-------|
| `/turtle1/cmd_vel` | `geometry_msgs/msg/Twist` (publisher) | Hız komutu gönderir |
| `/turtle1/pose` | `turtlesim/msg/Pose` (subscriber) | Konum ve yönü okur |
| `/clear` | `std_srvs/srv/Empty` (client) | Ekranı temizler |
