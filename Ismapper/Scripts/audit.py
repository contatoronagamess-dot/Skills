#!/usr/bin/env python3
"""Local, standard-library-only inventory and structural evidence audit. No code execution."""
import argparse, hashlib, json, os, sys
from pathlib import Path

MAX_TEXT = 16 * 1024 * 1024

def sha(data): return hashlib.sha256(data).hexdigest()
def read_json(path): return json.loads(Path(path).read_text(encoding='utf-8'))
def emit(data, path=None):
    output = json.dumps(data, ensure_ascii=False, indent=2) + '\n'
    if path:
        target = Path(path); target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(output, encoding='utf-8')
    else: print(output, end='')
def within(root, rel):
    p = Path(rel)
    if p.is_absolute() or '..' in p.parts or not rel or p.as_posix() != rel: raise ValueError('caminho inválido')
    root = Path(root).resolve(strict=True)
    q = root
    for part in p.parts:
        q = q / part
        if q.is_symlink(): raise ValueError('link simbólico não permitido')
    if not q.resolve(strict=True).is_relative_to(root) or not q.is_file(): raise ValueError('fora da raiz ou não é arquivo')
    return q

def lines_of(data):
    if b'\x00' in data: raise ValueError('formato não textual UTF-8')
    return data.decode('utf-8-sig').splitlines()

def file_info(p):
    if p.is_symlink(): return {'kind':'symlink','reason':'link não seguido'}
    if not p.is_file(): return {'kind':'unavailable','reason':'não é arquivo regular'}
    try:
        h=hashlib.sha256(); size=0; chunks=[]
        with p.open('rb') as f:
            while True:
                b=f.read(1024*1024)
                if not b: break
                h.update(b); size+=len(b)
                if size<=MAX_TEXT: chunks.append(b)
        info={'kind':'opaque','size':size,'sha256':h.hexdigest()}
        if size<=MAX_TEXT:
            try: info.update(kind='text',lines=len(lines_of(b''.join(chunks))))
            except (UnicodeError,ValueError): pass
        else: info['reason']='maior que limite de leitura textual do auditor'
        return info
    except OSError as e: return {'kind':'unavailable','reason':type(e).__name__}

def inventory(root, root_id):
    root=Path(root).resolve(strict=True)
    if not root.is_dir(): raise ValueError('raiz não é diretório')
    items=[]; scan_errors=[]
    def onerror(e): scan_errors.append({'path':os.path.relpath(e.filename,root) if e.filename else '.', 'reason':type(e).__name__})
    for dirpath, dirs, files in os.walk(root,followlinks=False,onerror=onerror):
        base=Path(dirpath)
        for d in sorted(dirs[:]):
            p=base/d
            if d=='.git':
                items.append({'path':p.relative_to(root).as_posix(),'kind':'excluded_tree','reason':'metadados internos Git'}); dirs.remove(d)
            elif p.is_symlink():
                items.append({'path':p.relative_to(root).as_posix(),**file_info(p)}); dirs.remove(d)
        for f in sorted(files):
            p=base/f; items.append({'path':p.relative_to(root).as_posix(),**file_info(p)})
    return {'root_id':root_id,'items':sorted(items,key=lambda i:i['path']),'scan_errors':scan_errors,'text_limit_bytes':MAX_TEXT}

def evidence(root, rel, start, end):
    p=within(root,rel)
    if p.stat().st_size>MAX_TEXT: raise ValueError('arquivo acima do limite textual')
    lines=lines_of(p.read_bytes())
    if not 1<=start<=end<=len(lines): raise ValueError('intervalo fora do arquivo')
    return {'path':rel,'start_line':start,'end_line':end,'sha256':sha('\n'.join(lines[start-1:end]).encode('utf-8'))}

def validate(mapping, inventories, roots):
    errors=[]; warnings=[]
    def err(s): errors.append(s)
    def warn(s): warnings.append(s)
    def string(x): return isinstance(x,str) and bool(x.strip())
    def arr(x): return isinstance(x,list)
    def collection(name):
        result={}; entries=mapping.get(name)
        if not arr(entries): err(f'{name}: lista obrigatória'); return result
        for x in entries:
            if not isinstance(x,dict) or not string(x.get('id')): err(f'{name}: item/ID inválido'); continue
            if x['id'] in result: err(f'{name}: ID duplicado {x["id"]}')
            result[x['id']]=x
        return result
    inv={}; seen_roots=set()
    if not inventories: err('inventário obrigatório')
    for v in inventories:
        rid=v['root_id']
        if rid in seen_roots: err(f'inventário duplicado {rid}')
        seen_roots.add(rid)
        if rid not in roots: err(f'raiz ausente {rid}'); continue
        if v.get('scan_errors'): warn(f'{rid}: erros de descoberta')
        old={i['path']:i for i in v['items']}; now=inventory(roots[rid],rid)
        if now.get('scan_errors'): warn(f'{rid}: erros de redescoberta')
        if old!={i['path']:i for i in now['items']}: err(f'{rid}: inventário divergente da fonte atual')
        for p,i in old.items(): inv[(rid,p)]=i
    if set(roots)!=seen_roots: err('raízes e inventários não coincidem')
    if not inv: warn('inventário vazio')
    scope=mapping.get('scope',{})
    for f in ('system','description','environment'):
        if not isinstance(scope,dict) or not string(scope.get(f)): err(f'scope.{f} obrigatório')
    revisions=scope.get('revisions',{}) if isinstance(scope,dict) else {}
    if not isinstance(revisions,dict) or set(revisions)!=seen_roots or not all(string(x) for x in revisions.values()): err('scope.revisions deve identificar cada raiz')
    elif any(x.lower() in ('desconhecida','desconhecido','unknown') for x in revisions.values()): warn('revisão não confirmada')
    if isinstance(scope,dict) and str(scope.get('environment','')).lower() in ('desconhecido','unknown'): warn('ambiente não confirmado')
    covered={}; counts={s:0 for s in ('reviewed','partial','pending','excluded','unavailable')}
    cov=mapping.get('coverage')
    if not arr(cov): err('coverage: lista obrigatória'); cov=[]
    for c in cov:
        if not isinstance(c,dict): err('coverage: item inválido'); continue
        key=(c.get('root_id'),c.get('path')); status=c.get('status')
        if key in covered: err(f'cobertura duplicada {key}')
        covered[key]=c
        if key not in inv: err(f'cobertura fora do inventário {key}'); continue
        if status not in counts: err(f'{key}: disposição inválida'); continue
        counts[status]+=1
        if not string(c.get('reason')): err(f'{key}: motivo obrigatório')
        i=inv[key]; ranges=c.get('ranges'); valid=[]
        if not arr(ranges): err(f'{key}: ranges deve ser lista'); ranges=[]
        for r in ranges:
            if not arr(r) or len(r)!=2 or any(type(n)!=int for n in r) or not 1<=r[0]<=r[1]<=i.get('lines',0): err(f'{key}: intervalo de cobertura inválido'); continue
            valid.append(r)
        if status=='reviewed':
            if i['kind']=='text':
                end=0
                for a,b in sorted(valid):
                    if a>end+1: break
                    end=max(end,b)
                if end!=i['lines']: err(f'{key}: revisão textual incompleta')
            else: warn(f'{key}: revisão não textual não verificável')
        elif status!='excluded': warn(f'{key}: {status}')
        if i['kind'] in ('symlink','unavailable','excluded_tree') and status=='reviewed': err(f'{key}: artefato não disponível para revisão')
        if status=='excluded' and i['kind']!='excluded_tree': warn(f'{key}: exclusão declarada; relevância requer revisão')
    for key in inv.keys()-covered.keys(): err(f'artefato sem disposição {key}')
    ev=collection('evidence'); claims=collection('claims'); gaps=collection('gaps')
    def refs(obj, field, target, required=False):
        values=obj.get(field); ident=obj.get('id','?')
        if not arr(values) or (required and not values): err(f'{ident}: {field} inválido/vazio'); return []
        for v in values:
            if not string(v) or v not in target: err(f'{ident}: referência inválida {field} {v}')
        return [v for v in values if string(v) and v in target]
    for k,e in ev.items():
        key=(e.get('root_id'),e.get('path'))
        if key not in inv: err(f'{k}: fonte ausente do inventário'); continue
        if not string(e.get('locator')): err(f'{k}: locator obrigatório')
        if e.get('kind') not in ('source','config','schema','test','document','runtime','interview','other'): err(f'{k}: kind inválido')
        c=covered.get(key,{})
        if c.get('status') not in ('reviewed','partial'): err(f'{k}: evidência de fonte não revisada')
        if inv[key]['kind']=='text':
            a,b=e.get('start_line'),e.get('end_line')
            try:
                if type(a)!=int or type(b)!=int: raise ValueError('linhas obrigatórias')
                got=evidence(roots[key[0]],key[1],a,b)
                if got['sha256']!=e.get('sha256'): err(f'{k}: hash de trecho divergente')
                ranges=c.get('ranges',[]); end=a-1
                for r in sorted([r for r in ranges if isinstance(r,list) and len(r)==2 and all(type(x)==int for x in r)]):
                    if r[0]>end+1: break
                    end=max(end,r[1])
                if end<b: err(f'{k}: trecho fora da cobertura declarada')
            except (ValueError,OSError,UnicodeError) as ex: err(f'{k}: {ex}')
        else: warn(f'{k}: evidência não textual sem verificação de trecho')
    statuses={s:0 for s in ('implemented','observed','inferred','conflicting','unknown')}
    for k,c in claims.items():
        for f in ('title','statement'):
            if not string(c.get(f)): err(f'{k}: {f} obrigatório')
        if c.get('type') not in ('business_rule','technical_rule','flow','component','integration','data','state','operation','finding'): err(f'{k}: type inválido')
        s=c.get('status'); reach=c.get('reachability')
        if s not in statuses: err(f'{k}: status inválido')
        else: statuses[s]+=1
        if reach not in ('reachable','unreachable','undetermined'): err(f'{k}: alcance inválido')
        es=refs(c,'evidence_ids',ev,s in ('implemented','observed','conflicting'))
        refs(c,'related_ids',claims)
        refs(c,'gap_ids',gaps,s in ('inferred','conflicting','unknown') or reach=='undetermined')
        if s=='implemented' and not any(ev[x].get('kind') in ('source','config','schema') for x in es): err(f'{k}: implementação sem artefato implementador')
        if s=='observed' and not any(ev[x].get('kind')=='runtime' for x in es): err(f'{k}: observação sem runtime')
        if s=='conflicting' and len(set(es))<2: err(f'{k}: conflito requer duas evidências')
        if s in ('inferred','conflicting','unknown') or reach=='undetermined': warn(f'{k}: incerteza declarada')
        if c.get('type')=='business_rule':
            bv=c.get('business_validation')
            if bv not in ('pending','confirmed','rejected'): err(f'{k}: validação de negócio inválida')
            if bv in ('confirmed','rejected'):
                ve=c.get('validation_evidence_id')
                if ve not in ev or ev[ve].get('kind') not in ('document','interview'): err(f'{k}: confirmação/rejeição sem fonte apropriada')
    if not claims: warn('nenhuma afirmação registrada')
    for k,g in gaps.items():
        for f in ('description','needed_evidence'):
            if not string(g.get(f)): err(f'{k}: {f} obrigatório')
        if g.get('impact') not in ('high','medium','low','unknown'): err(f'{k}: impacto inválido')
        if g.get('status')=='resolved': refs(g,'resolution_evidence_ids',ev,True)
        elif g.get('status')=='open': warn(f'{k}: lacuna aberta')
        else: err(f'{k}: status inválido')
    return {'structural_pass':not errors,'recommended_status':'PARCIAL' if errors or warnings else 'PRONTO PARA VALIDACAO (sujeito à revisão semântica)', 'errors':errors,'warnings':warnings,'counts':{'inventoried':len(inv),'coverage':counts,'claims_by_status':statuses,'business_rules':sum(c.get('type')=='business_rule' for c in claims.values()),'gaps':len(gaps)},'limitations':['Não verifica interpretação semântica, leitura real, produção, revisão Git ou completude das regras.','Não analisa conteúdo do Markdown nem substitui revisão humana.']}

def main():
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest='command',required=True)
    i=sub.add_parser('inventory'); i.add_argument('root'); i.add_argument('--root-id',default='repo'); i.add_argument('--output')
    e=sub.add_parser('evidence'); e.add_argument('root'); e.add_argument('path'); e.add_argument('start',type=int); e.add_argument('end',type=int)
    v=sub.add_parser('validate'); v.add_argument('mapping'); v.add_argument('--inventory',action='append',required=True); v.add_argument('--root',action='append',required=True); v.add_argument('--output')
    a=p.parse_args()
    try:
        if a.command=='inventory':
            if a.output and Path(a.output).resolve().is_relative_to(Path(a.root).resolve()): raise ValueError('saída deve estar fora da raiz analisada')
            emit(inventory(a.root,a.root_id),a.output)
        elif a.command=='evidence': emit(evidence(a.root,a.path,a.start,a.end))
        else:
            roots=dict(x.split('=',1) for x in a.root)
            if len(roots)!=len(a.root): raise ValueError('IDs de raiz duplicados')
            if a.output and any(Path(a.output).resolve().is_relative_to(Path(r).resolve()) for r in roots.values()): raise ValueError('saída deve estar fora das raízes')
            out=validate(read_json(a.mapping),[read_json(x) for x in a.inventory],roots); emit(out,a.output); return 0 if out['structural_pass'] else 1
    except (ValueError,KeyError,TypeError,AttributeError,OSError,UnicodeError) as ex:
        print(f'Falha de auditoria: {type(ex).__name__}: {ex}',file=sys.stderr); return 2
    return 0
if __name__=='__main__': sys.exit(main())
