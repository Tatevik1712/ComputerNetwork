import socket
import time
import sys

def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 33434
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(('0.0.0.0', port))
    print(f"UDP Receiver запущен на порту {port}. Ожидание пакетов...")

    while True:
        try:
            data, addr = sock.recvfrom(65507)
            print(f"[{time.strftime('%H:%M:%S')}] Получено {len(data)} байт от {addr[0]}")
            # Отправляем ACK обратно (для измерения RTT)
            sock.sendto(f"ACK: {len(data)} bytes received".encode(), addr)
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(e)

if __name__ == "__main__":
    main()