import asyncio
import websockets
import socket
import threading
from http.server import SimpleHTTPRequestHandler
from socketserver import ThreadingTCPServer
from datetime import datetime
import webbrowser
import qrcode

WS_PORT = 8765
HTTP_PORT = 8000

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "無法取得 IP"

def start_http_server():
    class QuietHandler(SimpleHTTPRequestHandler):
        def log_message(self, format, *args):
            pass  # 可移除這行以顯示HTTP請求log

    server = ThreadingTCPServer(("", HTTP_PORT), QuietHandler)
    server.allow_reuse_address = True
    print(f"✅ HTTP 伺服器啟動成功：http://{get_local_ip()}:{HTTP_PORT}/controller_p1.html")
    server.serve_forever()

connected = set()
async def ws_handler(websocket):
    connected.add(websocket)
    print(f"👤 新連線，目前連線數：{len(connected)}")
    try:
        async for message in websocket:
            print(f"📨 收到訊息：{message}")
            for conn in connected:
                if conn != websocket:
                    await conn.send(message)
    except websockets.exceptions.ConnectionClosed:
        pass
    finally:
        connected.remove(websocket)
        print(f"❌ 連線關閉，目前連線數：{len(connected)}")
        
def generate_qrcode(url):
    qr = qrcode.QRCode(box_size=8, border=4)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    img.show()  # 用預設圖像檢視器開啟
    #img.save("controller_qrcode.png")
    print("📱 已生成 QR Code：controller_qrcode.png")

async def main():
    ip = get_local_ip()
    version = datetime.now().strftime("%Y%m%d%H%M")
    print("====== WebSocket Server 啟動中 ======")
    print(f"在手機瀏覽器開啟控制器網頁： http://{ip}:{HTTP_PORT}/controller_p1.html?v={version}")

    # 啟動 HTTP server
    http_thread = threading.Thread(target=start_http_server, daemon=True)
    http_thread.start()
    
    controller_p1_url = f"http://{ip}:{HTTP_PORT}/controller_p1.html?v={version}"
    controller_p2_url = f"http://{ip}:{HTTP_PORT}/controller_p2.html?v={version}"
    
    url = f"http://{ip}:{HTTP_PORT}/run.html"
    webbrowser.open(url)
    generate_qrcode(controller_p1_url)
    
    

    # 啟動 WebSocket server
    async with websockets.serve(ws_handler, "0.0.0.0", WS_PORT):
        await asyncio.Future()  # run forever

asyncio.run(main())
