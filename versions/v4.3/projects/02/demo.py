"""Local deterministic bookstore trace. Three loopback HTTP servers and an explicit in-process selection model."""
import json
from contextlib import ExitStack,closing
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler,HTTPServer
from threading import Thread
IP='127.0.0.1'

def run():
    events=[]
    results=[]
    def note(rid,hop,detail):
        events.append([rid,hop,detail])
    def fetch(port,path,rid):
        with closing(HTTPConnection(IP,port,timeout=4)) as client:
            client.request('GET',path,headers={'X-Request-ID':rid})
            response=client.getresponse()
            return response.status,response.read().decode('ascii')
    class Base(BaseHTTPRequestHandler):
        def log_message(self,*a): pass
        def reply(self,status,body):
            b=body.encode('ascii')
            self.send_response(status)
            self.send_header('Content-Length',str(len(b)))
            self.end_headers()
            self.wfile.write(b)
    class Catalog(Base):
        def do_GET(self):
            rid=self.headers['X-Request-ID']
            note(rid,self.server.label,self.path)
            self.reply(*( (200,'Atlas') if self.path=='/catalog/7' else (404,'book-missing') ))
    with ExitStack() as stack:
        def start(cls,label):
            server=stack.enter_context(HTTPServer((IP,0),cls))
            server.label=label
            t=Thread(target=server.serve_forever,args=(.01,),daemon=True)
            t.start()
            stack.callback(t.join)
            stack.callback(server.shutdown)
            return server.server_port
        endpoints={'A':start(Catalog,'A'),'B':start(Catalog,'B')}
        picks=[]
        def service(rid,path):
            who='AB'[len(picks)%2]
            picks.append(who)
            note(rid,'service',who)
            return fetch(endpoints[who],path,rid)
        class Gate(Base):
            def do_GET(self):
                rid=self.headers['X-Request-ID']
                note(rid,'proxy',self.path)
                if self.path.startswith('/catalog/'):
                    self.reply(*service(rid,self.path))
                else:
                    self.reply(404,'route-missing')
        gate_port=start(Gate,'proxy')
        def check(rid,path):
            note(rid,'client',path)
            status,book=(fetch(gate_port,path,rid) if rid.startswith('K') else service(rid,path))
            results.append([rid,status,book,(status,book)==(200,'Atlas')])
        check('S1','/catalog/7')
        check('K1','/books/7')
        check('K2','/catalog/7')
        check('S2','/catalog/7')
        check('K3','/catalog/8')
    assert [r[3] for r in results]==[True,False,True,True,False]
    assert picks==['A','B','A','B']
    assert [hop for rid,hop,x in events if rid=='K1']==['client','proxy']
    assert [hop for rid,hop,x in events if rid=='K2']==['client','proxy','service','B']
    return dict(events=events,results=results,choices=picks,smoke=dict(initial={'staff':results[0][-1],'kiosk':results[1][-1]},corrected={'staff':results[3][-1],'kiosk':results[2][-1]}))
if __name__=='__main__':print(json.dumps(run(),sort_keys=True))
