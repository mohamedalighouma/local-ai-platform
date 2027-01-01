"""Isolated paired checks against one real loopback proxy and one unchanged upstream.
The small desired/applied comparison is an exercise, with no cluster or Git connection.
"""
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler,HTTPServer
import socket,json
from contextlib import ExitStack,closing
from threading import Thread

IP='127.0.0.1'
def fetch(port,label):
    with closing(HTTPConnection(IP,port,timeout=4)) as c:
        c.request('GET','/estimate',headers={'X-Request-ID':label})
        r=c.getresponse()
        return [r.status,r.read().decode('ascii')]
def run():
    visits=[]
    upstream=[]
    trials=[]
    applied={}
    class Base(BaseHTTPRequestHandler):
        def log_message(self,*a):pass
        def reply(self,status,txt):
            data=txt.encode('ascii')
            self.send_response(status)
            self.send_header('Content-Length',str(len(data)))
            self.end_headers()
            self.wfile.write(data)
    class Estimate(Base):
        def do_GET(self):
            visits.append(self.headers['X-Request-ID'])
            if self.path=='/estimate':self.reply(200,'pickup-Friday')
            else:self.reply(404,'missing')
    class Proxy(Base):
        def do_GET(self):
            rid=self.headers['X-Request-ID']
            assert self.path=='/estimate'
            port=applied['upstream']
            try:
                status,body=fetch(port,rid)
                state='ANSWER'
            except ConnectionRefusedError:
                status,body,state=502,'gateway-refused','REFUSED'
            upstream.append([rid,port,state])
            self.reply(status,body)
    with ExitStack() as stack:
        def start(cls,port):
            s=stack.enter_context(HTTPServer((IP,port),cls))
            t=Thread(target=s.serve_forever,args=(.01,),daemon=True)
            t.start()
            stack.callback(t.join)
            stack.callback(s.shutdown)
            return s.server_port
        server=start(Estimate,8180)
        proxy=start(Proxy,0)
        dead=stack.enter_context(socket.socket())
        dead.bind((IP,8181))
        expected=[200,'pickup-Friday']
        for phase,port in [('control',8180),('fault',8181),('restore',8180),('replay',8181),('final',8180)]:
            desired={'upstream':port}
            applied.update(desired)
            inside=fetch(server,phase+'-I')
            outside=fetch(proxy,phase+'-E')
            trials.append(dict(phase=phase,configured=port,applied=applied['upstream'],match=desired==applied,
                               direct=inside,via_proxy=outside,passed=(inside==expected and outside==expected)))
    assert all(t['direct']==expected and t['match'] for t in trials)
    assert [t['passed'] for t in trials]==[True,False,True,False,True]
    assert [t['via_proxy'][0] for t in trials]==[200,502,200,502,200]
    assert 'fault-E' not in visits and 'replay-E' not in visits and len(visits)==8
    return dict(trials=trials,proxy=upstream,backend=visits,counts=dict(pairs=len(trials),visits=len(visits),proxy_calls=len(upstream),pair_success=sum(t['passed'] for t in trials)))
if __name__=='__main__':print(json.dumps(run(),sort_keys=True))
