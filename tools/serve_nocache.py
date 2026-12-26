# Локальный сервер без кеша: python tools/serve_nocache.py 8081
import http.server, sys, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(s): s.send_header('Cache-Control', 'no-store'); super().end_headers()
    def log_message(s, *a): pass
class S(http.server.ThreadingHTTPServer): request_queue_size = 64   # иначе при двух браузерах сразу Windows отказывает в соединении
S(('', int(sys.argv[1])), H).serve_forever()
