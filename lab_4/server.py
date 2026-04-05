import socket


def main():
    HOST = '0.0.0.0'  # Слушаем на всех интерфейсах
    PORT = 12345  # Можно изменить

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((HOST, PORT))
    print(f"UDP-сервер запущен на {HOST}:{PORT}. Ожидаем пакеты...")

    while True:
        data, addr = sock.recvfrom(65535)  # Максимальный размер UDP
        print(f"Получено {len(data)} байт от {addr}")
        # При желании можно вывести данные: print(data[:200])


if __name__ == "__main__":
    main()