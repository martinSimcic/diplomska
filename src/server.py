"""Local-only dashboard server. No external services, accounts or uploads."""
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from urllib.parse import urlparse,parse_qs
import argparse
import json
import math
import numpy as np
from .data import ROOT
from .scenarios import summarize,condition,uniform_threshold,paths,turnout_share

def load():
    data={}
    for office in ['president','house','senate']:
        report=json.loads((ROOT/f'outputs/{office}.json').read_text(encoding='utf8'))
        margins=np.load(ROOT/f'outputs/{office}_draws.npz')['margins']
        data[office]=(report,margins)
    return data

def handler(data):
    class Handler(BaseHTTPRequestHandler):
        def respond(self,status,body,content_type='application/json; charset=utf-8'):
            payload=json.dumps(body,ensure_ascii=False,allow_nan=False).encode('utf8') if isinstance(body,(dict,list)) else body
            self.send_response(status);self.send_header('Content-Type',content_type)
            self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(payload)))
            self.end_headers();self.wfile.write(payload)

        def do_GET(self):
            try:
                u=urlparse(self.path);q=parse_qs(u.query)
                if u.path=='/':
                    return self.respond(200,(ROOT/'dashboard/index.html').read_bytes(),'text/html; charset=utf-8')
                if u.path=='/api/meta':
                    return self.respond(200,{k:v[0] for k,v in data.items()})
                if u.path!='/api/forecast':
                    return self.respond(404,{'error':'Unknown route'})
                office=q.get('office',['president'])[0]
                if office not in data:
                    raise ValueError('Unknown election model')
                report,original=data[office]
                swing=float(q.get('swing',['0'])[0])
                if not math.isfinite(swing) or abs(swing)>30:
                    raise ValueError('Swing must be between -30 and +30 margin points')
                m=np.clip(original+swing,-100,100)
                constraints=json.loads(q.get('conditions',['{}'])[0])
                if not isinstance(constraints,dict):
                    raise ValueError('Conditions must map electoral units to D/R')
                index={report['units'].index(k):v for k,v in constraints.items()}
                event=None
                if index:
                    m,event=condition(m,index)
                    if m is None:
                        return self.respond(200,{'conditional_event':event,'unavailable':True,
                                                 'message':'Too few draws for a reliable conditional estimate; simplify the conditions.'})
                weights=np.array(report['weights']);held=report['held_dem'];threshold=report['threshold']
                summary=summarize(m,weights,threshold,held,report['held_rep'])
                totals=held+(m>0)@weights
                counts,edges=np.histogram(totals,bins=25,range=(0,report['total']))
                return self.respond(200,{'summary':summary,'uniform_swing':uniform_threshold(m,weights,threshold,held),
                                         'paths_dem':paths(m,report['units'],weights,threshold,held,'D'),
                                         'paths_rep':paths(m,report['units'],weights,50 if office=='senate' else threshold,report['held_rep'],'R'),
                                         'conditional_event':event,'histogram':{'counts':counts.tolist(),'edges':edges.tolist()}})
            except (ValueError,TypeError,KeyError) as exc:
                self.respond(400,{'error':str(exc)})

        def do_POST(self):
            try:
                if self.path!='/api/turnout':
                    return self.respond(404,{'error':'Unknown route'})
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<=100000:
                    raise ValueError('Request is empty or too large')
                body=json.loads(self.rfile.read(length))
                self.respond(200,turnout_share(body['cells']))
            except (ValueError,TypeError,KeyError) as exc:
                self.respond(400,{'error':str(exc)})
    return Handler

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8765)
    args=p.parse_args();server=ThreadingHTTPServer(('127.0.0.1',args.port),handler(load()))
    print(f'Open http://127.0.0.1:{args.port} — Ctrl+C stops the server',flush=True)
    server.serve_forever()
