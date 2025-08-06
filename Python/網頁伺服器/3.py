import socketserver
from http.server import SimpleHTTPRequestHandler
import webbrowser
import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(BASE_DIR, 'data.json')

def read_json(file_path):
    with open(file_path, 'r', encoding='utf-8') as reader:
        return json.load(reader)

def write_json(file_path, data):
    with open(file_path, 'w', encoding='utf-8') as writer:
        json.dump(data, writer, ensure_ascii=False, indent=4)

class MyHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        data = read_json(file_path)
        task2 = data['數位生活']['任務']['任務2']['項目']
        task3 = data['數位生活']['任務']['任務3']['項目']

        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()

        output = f'''
        <html>
            <head>
                <meta charset="UTF-8">
                <title>網頁伺服器0.2.0</title>
            </head>
            <body>
                <div align="center">
                    <p id='content_任務2'>任務2項目：{task2}</p>
                    <p id='content_任務3'>任務3項目：{task3}</p>
                    
                    <input type="text" id="input_任務2" placeholder="輸入內容">
                    <button onclick="modifyTask('任務2')">修改任務2</button>
                    <br>
                    <input type="text" id="input_任務3" placeholder="輸入內容">
                    <button onclick="modifyTask('任務3')">修改任務3</button>
                    <br><br>

                    <button onclick="openFile()">打開 data.json</button>
                </div>

                <script>
                    function modifyTask(taskId) {{
                        const inputValue = document.getElementById('input_' + taskId).value;
                        let xhr = new XMLHttpRequest();
                        xhr.open('POST', '/modify', true);
                        xhr.setRequestHeader('Content-Type', 'application/json;charset=UTF-8');
                        xhr.onreadystatechange = function () {{
                            if (xhr.readyState == 4 && xhr.status == 200) {{
                                document.getElementById('content_' + taskId).innerHTML = xhr.responseText;
                            }}
                        }};
                        xhr.send(JSON.stringify({{ task_id: taskId, new_value: inputValue }}));
                    }}

                    function openFile() {{
                        let xhr = new XMLHttpRequest();
                        xhr.open('POST', '/open', true);
                        xhr.send();
                    }}

                    setInterval(() => {{
                        fetch('/ping').catch(() => {{
                            window.open('', '_self');
                            window.close();
                        }});
                    }}, 2000);
                </script>
            </body>
        </html>
        '''
        self.wfile.write(output.encode('utf-8'))

    def do_POST(self):
        if self.path == '/modify':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            post_json = json.loads(post_data.decode('utf-8'))
            task_id = post_json.get('task_id')
            new_value = post_json.get('new_value', '')

            data = read_json(file_path)
            if task_id in data['數位生活']['任務']:
                data['數位生活']['任務'][task_id]['項目'] = new_value
                write_json(file_path, data)

                self.send_response(200)
                self.send_header("Content-type", "text/plain")
                self.end_headers()
                self.wfile.write(f'{task_id}項目：{new_value}'.encode('utf-8'))
            else:
                self.send_error(400, '任務 ID 無效')

        elif self.path == '/open':
            os.startfile(file_path)
            self.send_response(200)
            self.end_headers()

        elif self.path == '/ping':
            self.send_response(200)
            self.end_headers()

port = 1234
url = f'http://localhost:{port}'
webbrowser.open_new(url)

try:
    with socketserver.TCPServer(('127.0.0.1', port), MyHandler) as httpd:
        print(f"✅ 伺服器已啟動：{url}")
        httpd.serve_forever()
except KeyboardInterrupt:
    print("\n🛑 伺服器關閉中，請稍候...")
    print("✅ 已正常結束")
