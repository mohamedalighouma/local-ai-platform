"""One local HTTP app, a bound non-listening control and a small in-memory lookup table."""
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread
from contextlib import closing
import socket, json

IP='127.0.0.1'
def run():
    hits=[]
    class Cart(BaseHTTPRequestHandler):
        def do_GET(self):
            hits.append(self.path)
            success=self.path=='/cart'
            body=b'cart-v7' if success else b'unknown'
            self.send_response(200 if success else 404)
            self.send_header('Content-Length',str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        def log_message(self,*a): pass
    with HTTPServer((IP,8080),Cart) as server, socket.socket() as vacant:
        vacant.bind((IP,8081))
        worker=Thread(target=server.serve_forever,args=(.02,),daemon=True)
        worker.start()
        known=server.server_address[1]
        notes=['shop / cart / listener 8080','stage / cart / listener 8081']
        records=[]
        def case(name,ns='shop',target=8080,listener=known,path='/cart'):
            row=dict(case=name,namespace=ns,client_port=80,target=target,path=path,calls=0)
            if ns!='shop':
                row.update(verdict='UNKNOWN_NAMESPACE')
            elif listener is None:
                row.update(verdict='HOLD')
            else:
                row['calls']=1
                with closing(HTTPConnection(IP,target,timeout=3)) as c:
                    try:
                        c.request('GET',path)
                        response=c.getresponse()
                        body=response.read().decode()
                        row.update(status=response.status,body=body,verdict='PASS' if (response.status,body)==(200,'cart-v7') else 'WRONG_PATH')
                    except ConnectionRefusedError:
                        row.update(verdict='REFUSED')
            records.append(row)
        try:
            case('baseline')
            case('wrong-port',target=8081)
            case('repair')
            case('wrong-namespace',ns='shops')
            case('no-listener',listener=None)
            case('wrong-path',path='/cash')
        finally:
            server.shutdown()
            worker.join()
    assert [r['verdict'] for r in records]==['PASS','REFUSED','PASS','UNKNOWN_NAMESPACE','HOLD','WRONG_PATH']
    assert hits==['/cart','/cart','/cash']
    return dict(records=records,hits=hits,calls=sum(r['calls'] for r in records),
                text_search=[x for x in notes if 'cart' in x],scoped=[x for x in notes if x.startswith('shop / cart /')])
if __name__=='__main__': print(json.dumps(run(),sort_keys=True))
