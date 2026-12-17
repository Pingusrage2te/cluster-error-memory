#!/usr/bin/env python3
"""Facharbeiter-Cluster: Extractor teilt Aufgaben auf Spezialisten (keyless)
und Hilfsarbeiter (lokal, nur Kleinstaufgaben). Max 2 parallele externe Aufrufe.
Richter: Nemotron Ultra bei Uneinigkeit. General Pruefer als Endtor.
Uebersetzungen sind eigene Qualitaetsklasse: Fachrat (Solar Sprache,
Flint Bedeutung/Negation, Kilo Sprachpruefung) prueft Semantik; Widerspruch
oder FAIL geht an den Richter; ist der Rat nicht verfuegbar, wird die
semantische Qualitaet als ungeprueft gekennzeichnet statt freigegeben.
Circuit Breaker je Route/Rolle: 429/502/fehlender FINAL-Marker sperren die
Route zeitweise, Ersatzrouten uebernehmen, nach Abkuehlung ein Probeversuch.
Kein stiller Fallback: Richterausfall, leere Ausgabe, Hilfsarbeiter-Fehler
oder General-FAIL erzeugen <out>.escalation.json und Exit 3 (Muse-Unteragent).
Bericht trennt Qualitaetsdimensionen: Transport/Ausfuehrung, strukturelle
Integritaet (General Pruefer), semantische Uebersetzungsqualitaet (Fachrat),
endgueltige Freigabe. General-PASS ist nicht 'Uebersetzung korrekt'."""
import argparse,concurrent.futures,fcntl,hashlib,json,os,re,subprocess,sys,time,urllib.request,urllib.error
BASE=os.path.expanduser('~/workspace/freellmapi-sandbox')
SPECIALISTS={
 'coding':['nvidia/nemotron-3-ultra-550b-a55b:free','z-ai/glm-5.3:free'],
 'reasoning':['nvidia/nemotron-3-ultra-550b-a55b:free','recursive/flint-v1.1:free'],
 'fast':['upstage/solar-mini-4-5-free','nvidia/nemotron-3.5-lightning:free'],
 'localisation':['upstage/solar-mini-4-5-free','kilo-auto/free'],
 'long':['nvidia/nemotron-3-ultra-550b-a55b:free','upstage/solar-mini-4-5-free'],
 'vision':['nvidia/nemotron-3.5-super-vl:free','nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free'],
 'fallback':['kilo-auto/free','openrouter/free']}
JUDGE='nvidia/nemotron-3-ultra-550b-a55b:free'
FALLBACK_ROUTES=['openrouter/free','kilo-auto/free','upstage/solar-mini-4-5-free','recursive/flint-v1.1:free']
COUNCIL=[('upstage/solar-mini-4-5-free','Sprache/Lokalisierung'),
 ('recursive/flint-v1.1:free','Bedeutung/Negation'),
 ('kilo-auto/free','Sprachpruefung/Allgemein')]
COOLDOWN={'429':300,'502':120,'503':120,'504':120,'timeout':120,'final_missing':300,'empty_output':60}
def extract(task):
 t=task.lower()
 tiny=re.search(r'klassifizier|extrahiere|nur (zahl|name|wort)|ja oder nein',t)
 blocked=re.search(r'nicht nur|erklär|begründ|analys|übersetz|code|python|skript',t)
 if len(task)<=280 and tiny and not blocked:return 'hilfsarbeiter','tiny'
 for cat,pat in [('coding',r'code|python|bug|funktion|skript|programm'),('localisation',r'übersetz|localisation|lokalisier'),('vision',r'bild|screenshot|foto'),('reasoning',r'analys|begründ|logik|beweis|warum'),('long',r'zusammenfass|langtext|dokument')]:
  if re.search(pat,t):return 'facharbeiter',cat
 if len(task)>8000:return 'facharbeiter','long'
 return 'facharbeiter','fast'
# --- Circuit Breaker: persistenter Zustand je Rolle+Modell ---
def breaker_file():
 return os.environ.get('CIRCUIT_BREAKER_FILE',BASE+'/logs/circuit-breaker.json')
def _breaker_update(fn):
 path=breaker_file();os.makedirs(os.path.dirname(path),exist_ok=True)
 with open(path+'.lock','a+') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX)
  try:state=json.load(open(path,encoding='utf-8'))
  except Exception:state={}
  result=fn(state)
  tmp=path+'.tmp';open(tmp,'w',encoding='utf-8').write(json.dumps(state,ensure_ascii=False));os.replace(tmp,path)
  return result
TRANSPORT={'429','502','503','504','timeout'}
def _keys(model,role):return ['*:'+model,role+':'+model]
def breaker_trip(model,role,reason):
 # Transportfehler sperren die Route fuer alle Rollen, Formatfehler
 # (fehlender FINAL-Marker, leer) nur die betroffene Rolle.
 cd=COOLDOWN.get(str(reason),120);now=time.time()
 key=('*:' if str(reason) in TRANSPORT else role+':')+model
 def fn(state):
  state[key]={'open_until':now+cd,'reason':str(reason),'tripped_at':now,'probe_at':0}
  return cd
 return _breaker_update(fn)
def breaker_success(model,role):
 def fn(state):
  for k in _keys(model,role):state.pop(k,None)
 _breaker_update(fn)
def breaker_peek(model,role):
 """True wenn Route aktuell gesperrt (ohne Probe-Anspruch)."""
 try:state=json.load(open(breaker_file(),encoding='utf-8'))
 except Exception:return False
 return any(state.get(k,{}).get('open_until',0)>time.time() for k in _keys(model,role))
def breaker_claim(model,role):
 """None = Aufruf erlaubt (ggf. als einzige Probe nach Abkuehlung),
 sonst Sperrgrund. Verhindert parallele Proben derselben Route."""
 now=time.time()
 def fn(state):
  for k in _keys(model,role):
   e=state.get(k)
   if not e:continue
   if e.get('open_until',0)>now:return e.get('reason','open')
   if e.get('probe_at',0)>now-240:return 'probe_running'
   e['probe_at']=now
  return None
 return _breaker_update(fn)
def call(model,prompt,max_tokens,role='specialist'):
 blocked=breaker_claim(model,role)
 if blocked:return {'model':model,'ok':False,'error':'circuit_open:'+str(blocked),'skipped':True,'seconds':0}
 key=open(BASE+'/data/unified-key').read().strip();t=time.time()
 req=urllib.request.Request('http://127.0.0.1:3001/v1/chat/completions',data=json.dumps({'model':model,'messages':[{'role':'user','content':prompt}],'max_tokens':max_tokens}).encode(),headers={'Content-Type':'application/json','Authorization':'Bearer '+key})
 try:
  with urllib.request.urlopen(req,timeout=240) as r:d=json.loads(r.read())
  c=d['choices'][0]['message'].get('content') or ''
  if not c.strip():
   breaker_trip(model,role,'empty_output')
   return {'model':model,'ok':False,'error':'empty_output','content':c,'seconds':round(time.time()-t,2),'usage':d.get('usage')}
  breaker_success(model,role)
  return {'model':model,'ok':True,'content':c,'seconds':round(time.time()-t,2),'usage':d.get('usage')}
 except Exception as e:
  code=str(getattr(e,'code','') or '')
  reason=code if code in COOLDOWN else ('timeout' if 'timed out' in str(e).lower() or 'timeout' in str(e).lower() else '')
  if reason:breaker_trip(model,role,reason)
  return {'model':model,'ok':False,'error':str(e)[:160],'seconds':round(time.time()-t,2)}
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def metrics(entry):
 try:
  d=BASE+'/logs';os.makedirs(d,exist_ok=True)
  with open(d+'/facharbeiter-metrics.jsonl','a',encoding='utf-8') as f:f.write(json.dumps(entry,ensure_ascii=False)+'\n')
  return True
 except Exception:return False
def quality(report,structural=None,release=None):
 q=report.setdefault('quality',{})
 q.setdefault('transport_execution','degraded' if report.get('degraded') else 'full')
 q.setdefault('semantic_translation','not_applicable' if report.get('category')!='localisation' else 'unchecked')
 if structural:q['structural_integrity']=structural
 q.setdefault('structural_integrity','not_checked')
 if release:q['final_release']=release
 q.setdefault('final_release','pending')
 return q
def escalate(out,report,task,reason,candidates=None):
 quality(report,structural='pass' if report.get('general',{}).get('ok') else ('fail' if 'general' in report else 'not_checked'),release='escalated')
 if report.get('degraded'):report['quality']['transport_execution']='degraded'
 payload={**report,'status':'ESCALATE','reason':reason,'fallback_judge':'claude_subagent','task':task,'candidates':candidates or []}
 open(out+'.escalation.json','w',encoding='utf-8').write(json.dumps(payload,ensure_ascii=False))
 if os.path.exists(out):os.remove(out)
 report['metrics_logged']=metrics({**{k:report.get(k) for k in ('tier','category','judge_called','degraded','quality')},'ts':int(time.time()),'status':'ESCALATE','reason':reason})
 print(json.dumps({**report,'status':'ESCALATE','reason':reason},ensure_ascii=False));return 3
def general(prompt_file,out):
 gv=subprocess.run([BASE+'/bin/general-verifier.py','--task-file',prompt_file,'--output-file',out],capture_output=True,text=True)
 try:return json.loads(gv.stdout)
 except Exception:return {'ok':False,'error':'general_verifier_unparseable','stderr':gv.stderr[-200:]}
def finish(a,report,task,final,candidates):
 open(a.out,'w',encoding='utf-8').write(final)
 report['general']=general(a.prompt_file,a.out)
 report['sha256']=sha(final)[:16]
 if not report['general'].get('ok'):
  return escalate(a.out,report,task,'general_fail',candidates+[{'model':'final','text':final,'sha256':sha(final)}])
 sem=report.get('quality',{}).get('semantic_translation')
 release='released_semantic_unchecked' if sem=='unchecked' else 'released'
 quality(report,structural='pass',release=release)
 prov={**report,'task_sha256':sha(task),'final_sha256':sha(final),'ts':int(time.time())}
 open(a.out+'.provenance.json','w',encoding='utf-8').write(json.dumps(prov,ensure_ascii=False))
 report['metrics_logged']=metrics({**{k:report.get(k) for k in ('tier','category','judge_called','degraded','quality')},'ts':int(time.time()),'status':'PASS','general_ok':True})
 print(json.dumps(report,ensure_ascii=False));return 0
def judge_final(task,prompt,report):
 """Richter mit Ersatzrouten; fehlender FINAL-Marker sperrt die Richterroute."""
 report['judge_called']=True
 for model in [JUDGE,'kilo-auto/free','openrouter/free','upstage/solar-mini-4-5-free']:
  r=call(model,prompt,4000,role='judge')
  key='judge' if model==JUDGE else 'judge_fallback'
  report[key]={k:v for k,v in r.items() if k!='content'}
  if r.get('ok'):
   tail=r['content'].rsplit('FINAL:',1)[-1].strip() if 'FINAL:' in r['content'] else ''
   if tail:return tail,model
   breaker_trip(model,'judge','final_missing')
   report[key]['error']='final_missing'
 return None,None
def council_check(task,final,authors):
 """Fachrat fuer Uebersetzungen. Rueckgabe (status, bericht):
 pass = >=2 gueltige Voten, >=1 unabhaengig, kein FAIL;
 fail = mindestens ein FAIL-Votum (Widerspruch oder einhellig) -> Richter;
 unchecked = Rat nicht ausreichend verfuegbar."""
 proto=('Pruefe die Uebersetzung gegen die Aufgabe: Vollstaendigkeit, '
  'Bedeutung/Negation, Namen/Zeitstempel/URLs/Markup exakt, keine Erfindung, '
  'Zielsprache, Umgangssprache/Ironie/Fragmentierung sinngetreu. '
  'Antworte nur JSON {"verdict":"PASS"|"FAIL","failed":[Check-IDs],"reason":"kurz"}.')
 def vote(member):
  model,role=member
  r=call(model,proto+f'\nDein Fachbereich: {role}. Pruefe trotzdem alle Punkte.\nAufgabe:\n{task}\nUebersetzung:\n{final}',512,role='council')
  v={'model':model,'role':role,'correlated':model in authors}
  if not r.get('ok'):v.update(verdict='ERROR',reason=r.get('error','')[:120]);return v
  try:
   c=r['content'];parsed=json.loads(c[c.find('{'):c.rfind('}')+1])
   v.update(verdict=parsed.get('verdict','ERROR'),failed=parsed.get('failed',[]),reason=str(parsed.get('reason',''))[:200])
  except Exception:
   m=re.search(r'"verdict"\s*:\s*"(PASS|FAIL)"',r['content'])
   if m:v.update(verdict=m.group(1),failed=[],reason='verdict_regex_fallback')
   else:v.update(verdict='ERROR',reason='unparseable_vote')
  return v
 with concurrent.futures.ThreadPoolExecutor(2) as ex:votes=list(ex.map(vote,COUNCIL))
 valid=[v for v in votes if v['verdict'] in ('PASS','FAIL')]
 independent=[v for v in valid if not v['correlated']]
 info={'votes':votes,'valid':len(valid),'independent_valid':len(independent)}
 if any(v['verdict']=='FAIL' for v in valid):return 'fail',info
 if len(valid)>=2 and independent:return 'pass',info
 return 'unchecked',info
def main():
 p=argparse.ArgumentParser();p.add_argument('--prompt-file',required=True);p.add_argument('--out',required=True);p.add_argument('--category',choices=sorted(SPECIALISTS));p.add_argument('--max-tokens',type=int,default=3000);a=p.parse_args()
 task=open(a.prompt_file,encoding='utf-8').read();tier,cat=extract(task)
 if a.category:tier,cat='facharbeiter',a.category
 report={'tier':tier,'category':cat,'judge_called':False,'degraded':False}
 quality(report)
 integ=subprocess.run([BASE+'/bin/integrity.py','--fix'],capture_output=True,text=True)
 try:integ_ok=integ.returncode==0 and json.loads(integ.stdout).get('ok') is True
 except Exception:integ_ok=False
 if not integ_ok:
  report['degraded']=True;return escalate(a.out,report,task,'integrity_failed')
 if tier=='hilfsarbeiter':
  r=subprocess.run([BASE+'/bin/worker.py','ask','fast','--prompt-file',a.prompt_file,'--out',a.out,'--backend','local','--max-tokens','300'],capture_output=True,text=True)
  report['specialists']=[{'model':'qwen2.5-1.5b-local','ok':r.returncode==0,'returncode':r.returncode}]
  final=open(a.out,encoding='utf-8').read() if os.path.exists(a.out) else ''
  if r.returncode!=0 or not final.strip():
   report['degraded']=True
   return escalate(a.out,report,task,'hilfsarbeiter_failed',[{'model':'qwen2.5-1.5b-local','text':final,'stderr':r.stderr[-200:]}])
  return finish(a,report,task,final,[{'model':'qwen2.5-1.5b-local','text':final,'sha256':sha(final)}])
 models=list(SPECIALISTS[cat])
 # Gesperrte Primaerroute sofort durch Ersatzroute ersetzen statt zu warten.
 replaced=[]
 for i,m in enumerate(models):
  if breaker_peek(m,'specialist'):
   for fb in FALLBACK_ROUTES:
    if fb not in models and not breaker_peek(fb,'specialist'):
     replaced.append({'from':m,'to':fb});models[i]=fb;break
 if replaced:report['route_replacements']=replaced;report['degraded']=True
 with concurrent.futures.ThreadPoolExecutor(2) as ex:results=list(ex.map(lambda m:call(m,task,a.max_tokens),models))
 ok=[r for r in results if r['ok']]
 report['specialists']=[{k:v for k,v in r.items() if k!='content'} for r in results]
 if len(ok)<len(models):report['degraded']=True
 candidates=[{'model':r['model'],'text':r['content'],'sha256':sha(r['content'])} for r in ok]
 if not ok:
  for fb in FALLBACK_ROUTES:
   if fb in models:continue
   r=call(fb,task,a.max_tokens);results.append(r)
   if r['ok']:ok=[r];report['degraded']=True;break
  report['specialists']=[{k:v for k,v in r.items() if k!='content'} for r in results]
  candidates=[{'model':r['model'],'text':r['content'],'sha256':sha(r['content'])} for r in ok]
 if not ok:
  report['degraded']=True
  return escalate(a.out,report,task,'no_specialist',candidates)
 authors={r['model'] for r in ok}
 norm=lambda s:re.sub(r'\s+',' ',s.strip().lower())
 if len(ok)==2 and norm(ok[0]['content'])!=norm(ok[1]['content']):
  report['judge_correlated']=JUDGE in authors
  final,jmodel=judge_final(task,f'Aufgabe:\n{task}\n\nKandidat A:\n{ok[0]["content"]}\n\nKandidat B:\n{ok[1]["content"]}\n\nWähle/korrigiere. Negationen, Namen, Zeitstempel, URLs, Markup exakt erhalten. Keine Begründung, keine Kandidatenreferenz. Ende mit FINAL: <finale Antwort>',report)
  if final is None:
   report['degraded']=True
   return escalate(a.out,report,task,'judge_failed',candidates)
  authors.add(jmodel)
 else:final=ok[0]['content']
 if cat=='localisation':
  status,info=council_check(task,final,authors)
  report['council']=info
  if status=='fail':
   votes=json.dumps([{k:v.get(k) for k in ('model','verdict','failed','reason')} for v in info['votes']],ensure_ascii=False)
   corrected,jmodel=judge_final(task,f'Aufgabe:\n{task}\n\nUebersetzungsentwurf:\n{final}\n\nFachrat-Voten:\n{votes}\n\nEntscheide den Widerspruch: korrigiere die Uebersetzung minimal und vollstaendig. Negationen, Namen, Zeitstempel, URLs, Markup exakt erhalten. Keine Begründung, keine Kandidatenreferenz. Ende mit FINAL: <finale Antwort>',report)
   if corrected is None:
    report['quality']['semantic_translation']='fail'
    report['degraded']=True
    return escalate(a.out,report,task,'council_unresolved',candidates+[{'model':'final','text':final,'sha256':sha(final)}])
   final=corrected;authors.add(jmodel)
   report['quality']['semantic_translation']='judge_resolved'
  else:
   report['quality']['semantic_translation']=status
 if report['degraded']:report['quality']['transport_execution']='degraded'
 return finish(a,report,task,final,candidates)
if __name__=='__main__':raise SystemExit(main())
