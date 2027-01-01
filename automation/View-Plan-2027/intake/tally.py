"""Read local validation receipts. Never uploads, changes a receipt or counts a dub."""
from pathlib import Path
import argparse, json, math, sys
from intake import read, need, data, digest, reserved_key, scan, CHANNEL, checksum

def report(reg, route):
    need(reg.is_dir() and not reg.is_symlink() and route in ('mixed','new','ai'), 'Check the registry and route')
    def state():
        need(not (reg/'.intake-lock').exists(), 'Registry busy')
        return {p.name:checksum(p) for p in reg.iterdir()}
    before = state()
    items = sorted(reg.glob('*.receipt.json'))
    rows = []
    if items:
        # scan checks every receipt, conflict, reservation, file name and review record.
        need(scan(reg,read(items[0])['entry']), 'Unexpected registry')
    else:
        snap = read(reg/'reserved.json')
        need(set(before)=={'reserved.json'} and snap['channel']==CHANNEL and snap['reviewed'] is True and isinstance(snap['rows'],list), 'Check reservations')
        for r in snap['rows']:reserved_key(r)
    for p in items:
        doc=read(p)
        e=doc['entry']
        need(doc['integrity']==digest(data(e)), 'Receipt changed')
        k=reserved_key(e,True)
        if not k['slot'].startswith('class-'):continue
        n=e['seconds']
        need(type(n) in (float,int) and math.isfinite(n) and .001<=n<=43200,'Check duration')
        rows.append(dict(slot=k['slot'],master=k['master'],milliseconds=round(1000*n)))
    need(before==state(), 'Registry changed while tallying')
    return dict(schema='mag-class-report-1',route=route,classes=rows)

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('route',choices=['mixed','new','ai'])
    a.add_argument('registry',type=Path)
    a.add_argument('output',type=Path)
    args=a.parse_args()
    try:
        need(not args.output.resolve().is_relative_to(args.registry.resolve()), 'Keep reports outside the registry')
        doc=report(args.registry,args.route)
        with args.output.open('xb') as f:f.write(data(doc))
        print(len(doc['classes']), 'local receipts. No publication or eligibility claim.')
    except (ValueError,TypeError,KeyError,OSError) as exc:sys.exit('HOLD '+str(exc))
