import review_v3 as r,json
for p in json.loads((r.MOTION/'copy.json').read_text()):r.process(p,False)
