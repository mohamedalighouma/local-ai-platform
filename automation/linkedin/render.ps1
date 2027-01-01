$src="$env:LOCALAPPDATA\Kubernetes-Motion-2027"
docker run --rm --cpus=1.5 --network mag-k8s-ai -v "${PWD}/extension:/work"  -v "${src}/review_v3.py:/work/review_v3.py:ro" mag-kubernetes-motion:2027 sh -ec 'python create.py && python studio/render.py --jobs 1 --replace && python check.py'

