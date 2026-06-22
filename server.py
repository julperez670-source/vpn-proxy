import socket, threading, struct, os

PORT = int(os.environ.get("PORT", 10000))

def handle(client, addr):
    try:
        data = client.recv(4096)
        if not data: return
        client.send(b"\x05\x00")
        data = client.recv(4096)
        if len(data) < 10: return
        atyp = data[3]
        if atyp == 3:
            dlen = data[4]
            host = data[5:5+dlen].decode()
            port = struct.unpack(">H", data[5+dlen:7+dlen])[0]
        elif atyp == 1:
            host = socket.inet_ntoa(data[4:8])
            port = struct.unpack(">H", data[8:10])[0]
        else: return
        
        print(f"[*] -> {host}:{port}")
        remote = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        remote.settimeout(10)
        remote.connect((host, port))
        client.send(b"\x05\x00\x00\x01\x00\x00\x00\x00" + struct.pack(">H", port))
        
        def fwd(src, dst):
            try:
                while True:
                    d = src.recv(8192)
                    if not d: break
                    dst.send(d)
            except: pass
        
        t1 = threading.Thread(target=fwd, args=(client, remote), daemon=True)
        t2 = threading.Thread(target=fwd, args=(remote, client), daemon=True)
        t1.start(); t2.start()
        t1.join(timeout=60)
    except Exception as e:
        print(f"Error: {e}")
    finally:
        client.close()

print(f"VPN SOCKS5 iniciado en puerto {PORT}")
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(("0.0.0.0", PORT))
s.listen(100)
while True:
    c, a = s.accept()
    threading.Thread(target=handle, args=(c, a), daemon=True).start()
