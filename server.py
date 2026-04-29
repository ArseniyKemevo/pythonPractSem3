import socket
import threading

clients = []
client_lock = threading.Lock()

def broadcast(message, sender_socket=None):
    with client_lock:
        for client in clients:
            if client != sender_socket:
                try:
                    client.send(message)
                except:
                    pass

def handle_client(client_socket, client_addrs):
    print(f"Клиент {client_addrs} подключен")
    
    welcome_msg = "Добро пожаловать в чат!\n"
    client_socket.send(welcome_msg.encode("utf-8"))
    
    join_msg = f"Клиент {client_addrs} присоединился к чату.\n"
    broadcast(join_msg.encode("utf-8"), client_socket)

    while True:
        try:
            data = client_socket.recv(1024)
            if not data:
                break

            message_data = data.decode("utf-8")
            print(f"От {client_addrs}: {message_data}")

            broadcast_msg = f"[{client_addrs[1]}]: {message_data}"
            broadcast(broadcast_msg.encode("utf-8"), client_socket)

        except ConnectionResetError:
            break

    with client_lock:
        if client_socket in clients:
            clients.remove(client_socket)

    client_socket.close()
    print(f"Клиент {client_addrs} отключен")

    leave_msg = f"Клиент {client_addrs} покинул чат.\n"
    broadcast(leave_msg.encode("utf-8"))

socket_server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
socket_server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
socket_server.bind(("127.0.0.1", 5000))
socket_server.listen()

print("Сервер запущен. Ожидание подключений...")

while True:
    client_socket, client_addrs = socket_server.accept()
    
    with client_lock:
        clients.append(client_socket)

    thread = threading.Thread(target=handle_client, args=(client_socket, client_addrs), daemon=True)
    thread.start()