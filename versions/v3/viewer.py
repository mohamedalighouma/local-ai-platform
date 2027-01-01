"""Build the bilingual local player, chapter nav and knowledge checks for this pilot."""
from pathlib import Path
import json,re
from complete import ms,read
T=read('mix/timing.json')
C=read('course.json')
S=read('lesson.json')
def transcript(lang):
    data=[]
    for part in Path('mix/'+lang+'.srt').read_text(encoding='utf8').strip().split('\n\n'):
        n,t,*txt=part.splitlines();a,b=(ms(x)/1000 for x in t.split(' --> '))
        data.append([a,b,' '.join(txt)])
    return data
fr=[
['Quel passage correspond au conteneur web ?','Mise à jour du répertoire','Environnement du processus','Montage d’un fichier','La valeur arrive par une variable d’environnement.'],
['Que prouve un seul relevé juste après la modification ?','Une panne irréversible','Une observation ponctuelle','Un rechargement réussi','Il faut plusieurs observations pour conclure à une panne durable.'],
['Les deux répliques répondent à 9 h 15. Quelle couleur ?','Toujours corail','Toujours bleu','Les deux sont possibles','Chaque processus conserve la couleur de son environnement initial.'],
['Pouvez-vous promettre une mise à jour en trente secondes ?','Oui, sans condition','Citer la première page','Demander des preuves','La mise à jour progressive ne garantit aucun délai précis.'],
['Quel nom désigne le ConfigMap source ?','paint','theme','web','paint fait référence au volume et web au conteneur.'],
['Quelle valeur l’application utilise-t-elle ?','La première entrée','La plus récente','Vérifier sa logique de lecture','Il faut établir la priorité des sources dans le programme.'],
['Que donne True == 1 en Python ?','Les valeurs sont égales','type(True) is int','La comparaison échoue','True est un booléen, même si sa valeur est égale à 1.'],
['Une réponse cite la bonne phrase pour un autre mode. Que faire ?','Accepter la page 1','Demander une vérification','Fusionner deux pages','Une citation fidèle peut concerner un autre chemin.'],
['Comment noter le septième ticket, sans chemin de configuration ?','Bonne page','Abstention justifiée','Réponse manquée','Une décision prudente demande la référence qui manque.'],
['Le fichier vient de A et la réponse de B. Peut-on les comparer ?','Se fier au libellé','Mesurer la même réplique','Redémarrer les deux Pods','Vérifiez le fichier et la réponse sur la même réplique.']]
data={'chapters':[[T[n-1]['begin'],en,f] for n,en,f in C['chapters']],'cues':[transcript('en'),transcript('fr')],'questions':[]}
for j,(i,q) in enumerate(C['quiz'].items()):
    k=int(i)-1;r=S[k];en=[r['title']]+[re.sub(r'^[ABC]   +','',a) for a in r['items']]+[re.sub(r'^[ABC]   +','',r['take'])]
    data['questions'].append([T[k]['begin'],q[0],en,fr[j]])
page=Path('player.tmpl').read_text(encoding='utf8')
Path('Watch.html').write_text(page.replace('STUDIO_DATA',json.dumps(data,ensure_ascii=False).replace('</','<\\/')),encoding='utf8')
