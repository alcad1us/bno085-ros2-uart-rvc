# bno085_uart — ROS 2 Humble

Adafruit BNO085 breakout'u UART-RVC modunda okuyup ROS 2 topic'e basan minimal bir driver.
Jetson Orin veya herhangi bir Linux makine üzerinde çalışır.
---

direkt github linkini ai'a atın bilmeniz gereken her şeyi öğretir kodlar vs. de var

## Donanım Bağlantısı

BNO085'i UART-RVC moduna almak için PS0 ve PS1 pinlerini ayarlamak gerekiyor:

| BNO085 Pin | Bağlantı |
|------------|----------|
| PS0 | 3.3V |  
| PS1 | GND |
| SDA (TX) | USB-UART adaptör RX |
| 3V3 | USB-UART adaptör 3.3V |
| GND | USB-UART adaptör GND |
| SCL, RST, INT | bağlama |

Jetson Orin'de native UART kullanıyorsanız SDA'yı ilgili UART RX pinine bağlayın (USB adaptör gerekmez).

---

## Kurulum

```bash
# pyserial
pip install pyserial

# workspace
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
git clone <bu repo>
cd ~/ros2_ws
source /opt/ros/humble/setup.bash
colcon build --packages-select bno085_uart
```

Serial port izni (bir kez, logout/login gerektirir):
```bash
sudo usermod -a -G dialout $USER
```

---

## Çalıştırma

```bash
source /opt/ros/humble/setup.bash
source ~/ros2_ws/install/setup.bash

# direkt
ros2 run bno085_uart bno085_node

# launch file ile
ros2 launch bno085_uart bno085.launch.py
```

Port değiştirmek için (örn. Jetson native UART):
```bash
ros2 run bno085_uart bno085_node --ros-args -p port:=/dev/ttyTHS0
```

---

## Topic'ler

| Topic | Tip | İçerik |
|-------|-----|--------|
| `/imu/data` | `sensor_msgs/Imu` | Quaternion + linear acceleration |
| `/imu/euler` | `geometry_msgs/Vector3Stamped` | Roll/Pitch/Yaw (derece) |

Veriyi görmek için:
```bash
ros2 topic echo /imu/euler
ros2 topic echo /imu/data
```

---

## UART-RVC değil de tam UART protokolü istiyorsanız

Bu driver UART-RVC modunu kullanıyor. UART-RVC basit ve tek yönlü, sensör sadece yaw/pitch/roll + linear ivme gönderiyor. Gyro (angular velocity) verisi yok.

NOT: biz bunu kullanıyoruz çok detaylı,kapsamlı veriye ihtiyacımız olmadığı için bunun bağlantısı çok kısa ve basit gördüğünüz gibi zaten ama bundan dolayı pek veri vermiyo dümdüz euler açılarını veriyor eğer isterseniz düz UART,SPI öneririm onlarda tüm verilere erişebiliyorsunuz detaylarını ai den öğrenirsiniz. UART-RVC robot vacuum cleaner için yapılmış otonom araçlarda vs. kullanılıyo işte öyle yani

Eğer angular velocity lazımsa ya da sensörü yazılımdan yapılandırmak istiyorsanız tam UART protokolüne (SHTP) geçmeniz gerekiyor. Bunun için:

- PS0 ve PS1 pinlerini değiştirmeniz gerekiyor (tam UART modu için PS0=GND, PS1=GND)
- İki yönlü iletişim (TX + RX)
- Protokol çok daha karmaşık

O yönde gidecekseniz Adafruit'in Arduino kütüphanesine ve resmi BNO08x datasheet'ine bakın, ya da I2C/SPI kullanmayı düşünün — Linux'ta bunlar için hazır kütüphaneler daha olgun.

ek olarak bno080 mor olan kartı da denedim birebir aynı bağlantılarla aynı kodlarla tamamen uyumlu çalışıyor.

---

## Parametreler

| Parametre | Varsayılan | Açıklama |
|-----------|-----------|----------|
| `port` | `/dev/ttyUSB0` | Serial port |
| `frame_id` | `imu_link` | TF frame ismi |
