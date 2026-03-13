import sqlite3
import webbrowser
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

def init_db():
    conn = sqlite3.connect('school.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            grade_level INTEGER,
            gpa REAL
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS teachers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            subject TEXT NOT NULL
        )
    ''')
    
    # Refresh data
    cursor.execute('DELETE FROM students')
    cursor.execute('DELETE FROM teachers')
    
    students = [
        ('Alice', 'Smith', 10, 3.8),
        ('Bob', 'Johnson', 11, 3.2),
        ('Charlie', 'Brown', 9, 3.5),
        ('Diana', 'Prince', 12, 4.0),
        ('Evan', 'Wright', 10, 2.9)
    ]
    teachers = [
        ('Mr. Anderson', 'Math'),
        ('Mrs. Davis', 'History'),
        ('Ms. Garcia', 'Science')
    ]
    
    cursor.executemany('INSERT INTO students (first_name, last_name, grade_level, gpa) VALUES (?, ?, ?, ?)', students)
    cursor.executemany('INSERT INTO teachers (name, subject) VALUES (?, ?)', teachers)
    conn.commit()
    conn.close()
    print("Database built and seeded successfully.")

class RequestHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Suppress logging to keep console clean
        pass
        
    def do_GET(self):
        if self.path == '/shutdown':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(b"<h1>Server shutting down...</h1><p>You can close this tab now.</p>")
            threading.Thread(target=self.server.shutdown).start()
            return
            
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        
        conn = sqlite3.connect('school.db')
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM students')
        students = cursor.fetchall()
        cursor.execute('SELECT * FROM teachers')
        teachers = cursor.fetchall()
        conn.close()
        
        html = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Fake School Database</title>
            <style>
                body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 40px; background-color: #f8f9fa; color: #333; }
                .container { max-width: 800px; margin: auto; background: white; padding: 30px; border-radius: 12px; box-shadow: 0 10px 15px rgba(0,0,0,0.1); }
                h1 { color: #2c3e50; text-align: center; margin-bottom: 5px; }
                .subtitle { text-align: center; color: #7f8c8d; margin-top: 0; margin-bottom: 30px; font-size: 14px; }
                h2 { color: #34495e; border-bottom: 2px solid #3498db; padding-bottom: 5px; margin-top: 30px; }
                table { width: 100%; border-collapse: collapse; margin-top: 15px; }
                th, td { padding: 12px 15px; text-align: left; border-bottom: 1px solid #eee; }
                th { background-color: #3498db; color: white; font-weight: 600; }
                tr:last-child td { border-bottom: none; }
                tr:hover { background-color: #f1f5f9; }
                .shutdown-btn { display: block; width: 160px; margin: 40px auto 10px; padding: 12px; text-align: center; background-color: #e74c3c; color: white; text-decoration: none; border-radius: 6px; font-weight: bold; font-size: 14px; transition: background 0.3s ease; }
                .shutdown-btn:hover { background-color: #c0392b; }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>Fake School Database Viewer</h1>
                <p class="subtitle">Data loaded directly from local SQLite instance (school.db)</p>
                
                <h2>Students Database</h2>
                <table>
                    <tr><th>ID</th><th>First Name</th><th>Last Name</th><th>Grade Level</th><th>GPA</th></tr>
        """
        for s in students:
            html += f"<tr><td>{s[0]}</td><td>{s[1]}</td><td>{s[2]}</td><td>{s[3]}</td><td>{s[4]}</td></tr>"
            
        html += """
                </table>
                
                <h2>Teachers Database</h2>
                <table>
                    <tr><th>ID</th><th>Name</th><th>Subject</th></tr>
        """
        for t in teachers:
            html += f"<tr><td>{t[0]}</td><td>{t[1]}</td><td>{t[2]}</td></tr>"
            
        html += """
                </table>
                
                <a href="/shutdown" class="shutdown-btn">Shutdown Server</a>
            </div>
        </body>
        </html>
        """
        self.wfile.write(html.encode('utf-8'))

def open_browser():
    time.sleep(1.5)
    webbrowser.open('http://localhost:8080')

def run():
    init_db()
    server_address = ('', 8080)
    
    # Allow port reuse if possible
    HTTPServer.allow_reuse_address = True
    httpd = HTTPServer(server_address, RequestHandler)
    
    threading.Thread(target=open_browser).start()
    
    print('Starting local web server on http://localhost:8080...')
    print('A browser window will open shortly to display the database.')
    print('Press Ctrl+C to stop the server manually, or click the Shutdown button in the browser.')
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    print('\nServer stopped.')

if __name__ == '__main__':
    run()
