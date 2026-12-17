#!/usr/bin/env python3
"""General verifier: above judge, below Cabal. Final deterministic gate."""
import argparse,collections,datetime,hashlib,json,os,re,uuid
def main():
 p=argparse.ArgumentParser();p.add_argument('--task-file');p.add_argument('--output-file',required=True);p.add_argument('--judge');p.add_argument('--require');p.add_argument('--forbid');a=p.parse_args()
 issues=[];checks={}
 out=open(a.output_file,encoding='utf-8',errors='replace').read() if os.path.exists(a.output_file) else ''
 task=open(a.task_file,encoding='utf-8',errors='replace').read() if a.task_file and os.path.exists(a.task_file) else ''
 checks['judge']=a.judge;checks['sha256']=hashlib.sha256(out.encode()).hexdigest()[:16];checks['chars']=len(out)
 if not out.strip():issues.append('empty_output')
 if re.match(r'^\[\d+\]\s*$',out.strip()):issues.append('candidate_label_only')
 if re.match(r'^\[\d+\]',out.strip()):issues.append('candidate_label_leak')
 if 'FINAL:' in out:issues.append('final_marker_leak')
 # judge reasoning leak: candidate references or English meta-reasoning in cleaned output
 # (benchmark B task 74 passed because require matched 'nicht' inside leaked reasoning)
 if re.search(r'(?m)^\s*\[\d+\]\s*$',out) and not re.search(r'\[\d+\]',task):issues.append('candidate_reference_leak')
 if re.search(r"(?i)\b(but if i'?m being strict|i would correct|candidates themselves|if i output|the candidates frame|being strict about)\b",out):issues.append('reasoning_leak')
 if '```' in out and 'json' in task.lower() and 'nur json' in task.lower():issues.append('json_fence')
 if a.require and not re.search(a.require,out):issues.append('require_failed')
 if a.forbid and re.search(a.forbid,out):issues.append('forbid_failed')
 # markup/placeholder preservation when present in task source
 for pat in [r'§[A-Za-z]',r'§!',r'\$[A-Z_]+\$',r'\{\d+\}',r'\[[A-Z_]+\]',r'%d%%',r'\\n']:
  need=collections.Counter(re.findall(pat,task));got=collections.Counter(re.findall(pat,out))
  if need and got!=need:issues.append('markup_mismatch:'+pat)
 # only-value tasks must not be sentences
 if re.search(r'nur (zahl|name|buchstabe|wort|ergebnis|ausgabe)',task.lower()) and len(out.split())>3:issues.append('only_value_sentence')
 # structural: negation parity, length ratio, language binding (heuristic flags)
 neg=r'(?i)\b(nicht|kein\w*|ohne|nie|niemals|not|no|never|without)\b'
 checks['neg_task']=len(re.findall(neg,task));checks['neg_out']=len(re.findall(neg,out))
 if checks['neg_task'] and checks['neg_out']==0 and re.search(r'(?i)übersetz|negation|erhalt|bewahr',task) and len(out.split())>3:issues.append('negation_loss')
 checks['length_ratio']=round(len(out)/max(1,len(task)),2)
 if len(task)>400 and checks['length_ratio']>3:issues.append('length_ratio_excess')
 en=len(re.findall(r'(?i)\b(the|and|but|if|would|should|candidates|output|being|strict)\b',out));de=len(re.findall(r'(?i)\b(der|die|das|und|nicht|ist|für|mit)\b',out))
 checks['en_markers']=en;checks['de_markers']=de
 if de==0 and en>=4 and re.search(r'(?i)deutsch|übersetz',task):issues.append('language_mismatch')
 words=re.findall(r'\S+',out.lower());checks['repetition']=round(1-len(set(words))/len(words),3) if len(words)>20 else 0
 tw=re.findall(r'\S+',task.lower());trep=1-len(set(tw))/len(tw) if len(tw)>20 else 0;checks['task_repetition']=round(trep,3)
 if checks['repetition']>0.65 and checks['repetition']>trep+0.15:issues.append('repetition_collapse')

 # Discord/log headers (name — DD.MM.YYYY HH:MM) must survive translation exactly,
 # in order; only for translation/preservation tasks with at least 2 headers,
 # so summaries of a log are not forced to reproduce its headers.
 # (Test 2 chunk 6 passed 1.4 although a username was partly translated.)
 hdr=r'(?m)^.+ — \d{2}\.\d{2}\.\d{4} \d{2}:\d{2}[ \t]*$'
 th=re.findall(hdr,task);oh=re.findall(hdr,out)
 checks['headers_task']=len(th);checks['headers_out']=len(oh)
 if len(th)>=2 and re.search(r'(?i)übersetz|erhalt|bewahr',task) and oh!=th:issues.append('header_mismatch')
 # candidate references in word form, unless task itself uses them
 if re.search(r'(?i)\b(kandidat|candidate|option)\s*[A-Z0-9]\b',out) and not re.search(r'(?i)\b(kandidat|candidate|option)\b',task):issues.append('candidate_word_leak')
 # allowed labels named in task must match exactly, case-sensitive
 m=re.search(r'([A-ZÄÖÜ]{2,})(?:\s+oder\s+|/)([A-ZÄÖÜ]{2,})',task)
 if m:
  labels={m.group(1),m.group(2)}
  vals=[v.strip() for v in re.findall(r':\s*(\S+)',out)]
  if vals and any(v not in labels for v in vals):issues.append('label_format_mismatch')
 # coding tasks: output must at least parse as Python when code requested
 if re.search(r'(?i)python|funktion|klasse|code',task) and re.search(r'(?i)nur code|schreibe',task):
  code=re.sub(r'^```(?:python)?|```$','',out.strip(),flags=re.M)
  try:compile(code,'<out>','exec')
  except SyntaxError:issues.append('code_syntax_error')
 print(json.dumps({'ok':not issues,'role':'general_verifier','task_id':os.environ.get('TASK_ID','task-local'),'run_id':os.environ.get('RUN_ID',uuid.uuid4().hex[:12]),'attempt':int(os.environ.get('ATTEMPT','1')),'checker':'general-validator','checker_version':'1.5','ruleset_version':'1.5','output_sha256':hashlib.sha256(out.encode()).hexdigest(),'status':'PASS' if not issues else 'FAIL','timestamp':datetime.datetime.now(datetime.timezone.utc).isoformat(),'failed_checks':issues,'checks':checks,'issues':issues},ensure_ascii=False));return 0 if not issues else 1
if __name__=='__main__':raise SystemExit(main())
