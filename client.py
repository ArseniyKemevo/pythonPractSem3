import socket
import threading
import sys
import os

def receive_messages(client_socket):
    while True:
        try:
            data = client_socket.recv(1024)
            if not data:
                print("\nСервер разорвал соединение.")
                break
            print(f"\n{data.decode('utf-8')}")
        except (ConnectionAbortedError, OSError, ConnectionResetError):
            print("\nСоединение с сервером потеряно.")
            break
            
    print("Нажмите Enter для выхода...")
    client_socket.close()
    os._exit(0)

def send_messages(client_socket):
    try:
        while True:
            message = input()
            if message.strip():
                client_socket.send(message.encode("utf-8"))
    except KeyboardInterrupt:
        print("\nВыход из чата...")
    except OSError:
        pass
    finally:
        client_socket.close()

client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

try:
    client_socket.connect(("127.0.0.1", 5000))
    print("Успешное подключение к серверу! Можно писать сообщения.")
except ConnectionRefusedError:
    print("Ошибка: Не удалось подключиться. Убедитесь, что сервер запущен.")
    sys.exit(1)

receive_thread = threading.Thread(target=receive_messages, args=(client_socket,), daemon=True)
receive_thread.start()

send_messages(client_socket)