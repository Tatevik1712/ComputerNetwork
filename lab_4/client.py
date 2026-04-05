import socket
import argparse

# Константы для Linux (IP_MTU_DISCOVER)
IP_PMTUDISC_DONT = 0   # DF = 0 → разрешена фрагментация
IP_PMTUDISC_DO   = 2   # DF = 1 → фрагментация запрещена

def main():
    parser = argparse.ArgumentParser(description='UDP-клиент для исследования фрагментации IPv4')
    parser.add_argument('host', help='IP-адрес сервера')
    parser.add_argument('port', type=int, help='Порт сервера')
    parser.add_argument('-s', '--size', type=int, default=2000,
                        help='Размер payload в байтах (по умолчанию 2000)')
    parser.add_argument('--df', action='store_true',
                        help='Включить флаг DF (Dont Fragment)')
    args = parser.parse_args()

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    # Устанавливаем флаг DF
    if args.df:
        sock.setsockopt(socket.IPPROTO_IP, socket.IP_MTU_DISCOVER, IP_PMTUDISC_DO)
        print("✅ Флаг DF установлен = 1 (фрагментация ЗАПРЕЩЕНА)")
    else:
        sock.setsockopt(socket.IPPROTO_IP, socket.IP_MTU_DISCOVER, IP_PMTUDISC_DONT)
        print("✅ Флаг DF сброшен = 0 (фрагментация РАЗРЕШЕНА)")

    # Формируем данные произвольной длины
    data = b'A' * args.size

    try:
        bytes_sent = sock.sendto(data, (args.host, args.port))
        print(f"Отправлено {bytes_sent} байт на {args.host}:{args.port}")
    except OSError as e:
        print(f"❌ Ошибка отправки: {e}")
        print("   (Скорее всего, размер > MTU и DF=1 → пакет отброшен)")
    finally:
        sock.close()

if __name__ == "__main__":
    main()