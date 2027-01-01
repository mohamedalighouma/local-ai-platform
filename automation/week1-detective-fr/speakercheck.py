import json,hashlib
from pathlib import Path
from piper_tts import PiperVoice
m=Path('fr_FR-tom-medium.onnx')
assert hashlib.sha256(m.read_bytes()).hexdigest()=='bf65074ccdeeeeaa832e75edb1c0a513c01c9a972bdf085ff8a6e71ea234fd41'
v=PiperVoice.load(str(m))
print('sample rate',v.config.sample_rate)
print('inference',json.loads(Path(str(m)+'.json').read_text())['inference'])
for ex in ["Byte. Baïte. Baïtte. Baille te. Baïtt. Baït.", "Du Python. Du Païton. Du Païthone. Du Païtonne. Du Païthon.", "Une option laïve. Un JSON. jésonne. une énumération. Qwèn. Kouène. Ollama.", "Le champ expected. Le champ ekspektède. Ri viou. Riçoupts. Rissits. Péïrole. Canoë.", "Ainsi, l'un des scans est un reçu. Ces deux fichiers ont le même nom."]:
 print(ex, [''.join(i) for i in v.phonemize(ex)])
