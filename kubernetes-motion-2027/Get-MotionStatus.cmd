@echo off
setlocal
cd /d "%~dp0"
echo Kubernetes Motion 2027 - live status
docker exec mag-kubernetes-review-v3 python /work/state/audit_campaign.py
docker exec mag-kubernetes-review-v3 python -c "import json,pathlib,collections; s=pathlib.Path('/work/state'); c=[json.loads(p.read_text(encoding='utf-8')) for p in (s/'ollama-review').glob('*.json')]; v=[p for p in c if p.get('review_version')==3 and p.get('model')=='qwen3:8b']; print('260 videos | reviewed:',len(v),'|',dict(collections.Counter(p['status'] for p in v)),'| pending:',260-len(v),'| repaired:',sum(p.get('revised',False) for p in v)); f=s/'review-calibration.json'; print('Calibration:',json.loads(f.read_text())['passed'] if f.exists() else 'pending')"
docker ps --filter name=kubernetes-motion-2027-writer --filter name=mag-kubernetes-review-v3 --filter name=mag-kubernetes-ollama --format "{{.Names}} {{.Status}}"
docker logs --tail 8 mag-kubernetes-review-v3
docker logs --tail 10 kubernetes-motion-2027-writer-1
