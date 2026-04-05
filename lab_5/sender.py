import socket
import struct
import time
import sys
import os

def main():
    if len(sys.argv) < 5:
        print("Использование: sudo python3 sender.py <dest_ip> <payload_size> <ttl> <df_1or0> [port]")
        print("Пример: sudo python3 sender.py 192.168.10.10 1400 64 1")
        sys.exit(1)

    dest_ip = sys.argv[1]
    payload_size = int(sys.argv[2])
    ttl = int(sys.argv[3])
    df_flag = int(sys.argv[4])
    port = int(sys.argv[5]) if len(sys.argv) > 5 else 33434

    # UDP-сокет
    udp_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_sock.setsockopt(socket.IPPROTO_IP, socket.IP_TTL, ttl)

    if df_flag:
        udp_sock.setsockopt(socket.IPPROTO_IP, socket.IP_MTU_DISCOVER, socket.IP_PMTUDISC_DO)
        df_str = "ВКЛ (DF=1)"
    else:
        udp_sock.setsockopt(socket.IPPROTO_IP, socket.IP_MTU_DISCOVER, socket.IP_PMTUDISC_DONT)
        df_str = "ВЫКЛ (DF=0)"

    print(f"\n=== Отправка UDP-пакета ===")
    print(f"Назначение     : {dest_ip}:{port}")
    print(f"Payload size   : {payload_size} байт")
    print(f"TTL            : {ttl}")
    print(f"DF флаг        : {df_str}")

    # Формируем payload нужного размера
    payload = b'PMTUD_LAB_TEST_' + (b'A' * max(0, payload_size - 16))

    start_time = time.time()

    try:
        sent = udp_sock.sendto(payload, (dest_ip, port))
        print(f"Отправлено {sent} байт (payload)")
    except OSError as e:
        print(f"ОШИБКА отправки: {e}")
        if e.errno == 90:
            print("Локальный MTU интерфейса меньше размера пакета!")
        udp_sock.close()
        return

    # Таймаут ожидания ответа
    udp_sock.settimeout(3.0)
    icmp_sock = None
    try:
        icmp_sock = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_ICMP)
        icmp_sock.settimeout(3.0)
    except PermissionError:
        print("Нужны права root (sudo) для RAW ICMP-сокета!")
        udp_sock.close()
        return

    responded = False
    while time.time() - start_time < 5:
        # Проверяем UDP-ответ
        try:
            data, addr = udp_sock.recvfrom(4096)
            rtt = (time.time() - start_time) * 1000
            print(f"\nУСПЕХ! Пакет дошёл до приёмника.")
            print(f"RTT = {rtt:.2f} мс | Ответ от {addr[0]}")
            responded = True
            break
        except socket.timeout:
            pass

        # Проверяем ICMP
        try:
            data, addr = icmp_sock.recvfrom(4096)
            rtt = (time.time() - start_time) * 1000
            ip_hlen = (data[0] & 0x0F) * 4
            icmp = data[ip_hlen:]

            icmp_type = icmp[0]
            icmp_code = icmp[1]

            if icmp_type == 3 and icmp_code == 4:          # Fragmentation Needed
                mtu = struct.unpack('!H', icmp[6:8])[0]
                print(f"\nICMP: Fragmentation Needed (MTU = {mtu})")
                print(f"Источник ICMP: {addr[0]} | RTT = {rtt:.2f} мс")
                print("→ Это limiting MTU на пути до данного хопа!")
            elif icmp_type == 3:                            # другие Unreachable
                print(f"ICMP Unreachable (code={icmp_code}) от {addr[0]}")
            elif icmp_type == 11:
                print(f"ICMP Time Exceeded (TTL исчерпан) от {addr[0]}")
            else:
                print(f"Другое ICMP: type={icmp_type} code={icmp_code} от {addr[0]}")
            responded = True
            break
        except socket.timeout:
            continue
        except Exception as e:
            print("Ошибка разбора ICMP:", e)
            break

    if not responded:
        print("\nТаймаут — пакет потерян без ответа.")

    udp_sock.close()
    if icmp_sock:
        icmp_sock.close()

if __name__ == "__main__":
    main()