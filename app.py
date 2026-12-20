from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
import json, os, webbrowser, threading
from engine import analyze, DataError
ROOT=Path(__file__).resolve().parent
PORT=int(os.getenv('ATLAS_PORT','8765'))
class Handler(BaseHTTPRequestHandler):
    def reply(self,status,body,ctype='application/json; charset=utf-8'):
        self.send_response(status); self.send_header('Content-Type',ctype); self.send_header('Content-Length',str(len(body))); self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('X-Frame-Options','DENY'); self.send_header('Referrer-Policy','no-referrer'); self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"); self.end_headers(); self.wfile.write(body)
    def js(self,status,value): self.reply(status,json.dumps(value,allow_nan=False).encode())
    def allowed(self): return self.headers.get('Host','') in (f'127.0.0.1:{PORT}',f'localhost:{PORT}')
    def do_GET(self):
        if not self.allowed(): return self.js(403,{'error':'Invalid host'})
        assets={'/':('index.html','text/html'),'/style.css':('style.css','text/css'),'/ui.js':('ui.js','application/javascript')}
        if self.path=='/api/health': return self.js(200,{'ok':True,'llm_configured':bool(os.getenv('ATLAS_LLM') and os.getenv('ATLAS_MODEL'))})
        if self.path not in assets: return self.js(404,{'error':'Not found'})
        f,m=assets[self.path]; self.reply(200,(ROOT/f).read_bytes(),m+'; charset=utf-8')
    def do_POST(self):
        if not self.allowed() or self.headers.get('Origin','') not in ('',f'http://127.0.0.1:{PORT}',f'http://localhost:{PORT}'): return self.js(403,{'error':'Invalid origin'})
        if self.path!='/api/analyze': return self.js(404,{'error':'Not found'})
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=3_500_000: return self.js(413,{'error':'Invalid request size'})
            data=json.loads(self.rfile.read(n));
            if not isinstance(data,dict): raise DataError('Expected object.')
            self.js(200,analyze(data))
        except (DataError,ValueError) as e: self.js(400,{'error':str(e)[:250]})
        except Exception: self.js(500,{'error':'Analysis failed; no substitute data was used.'})
    def log_message(self,fmt,*args): print(fmt%args)
if __name__=='__main__':
    server=ThreadingHTTPServer(('127.0.0.1',PORT),Handler); url=f'http://127.0.0.1:{PORT}'; print('ATLAS running at',url)
    if os.getenv('ATLAS_NO_BROWSER')!='1': threading.Timer(.8,lambda:webbrowser.open(url)).start()
    try: server.serve_forever()
    except KeyboardInterrupt: server.server_close()
