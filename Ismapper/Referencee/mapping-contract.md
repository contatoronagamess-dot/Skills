# Contrato de mapping.json

JSON UTF-8, objeto com `scope`, `coverage`, `evidence`, `claims`, `gaps`. IDs únicos por coleção, estáveis e sem dados sensíveis. Inventário separado produzido pelo script ou equivalente; registrar revisão por raiz em `scope.revisions`. Exemplo ilustrativo (hash omitido neste texto; para auditoria de texto é obrigatório):

```json
{
  "scope": {"system":"Sistema", "description":"Escopo", "environment":"desconhecido", "revisions":{"repo":"desconhecida"}},
  "coverage": [{"root_id":"repo","path":"rules.txt","status":"reviewed","reason":"Leitura integral","ranges":[[1,3]]}],
  "evidence": [{"id":"EV-001","root_id":"repo","path":"rules.txt","kind":"source","locator":"regra X","start_line":1,"end_line":3,"sha256":"HASH_DO_TRECHO"}],
  "claims": [{"id":"RN-001","type":"business_rule","title":"Regra X","statement":"Quando X, se Y, então Z.","status":"implemented","reachability":"undetermined","evidence_ids":["EV-001"],"related_ids":[],"gap_ids":["G-001"],"business_validation":"pending"}],
  "gaps": [{"id":"G-001","description":"Entrada ativa desconhecida","impact":"high","needed_evidence":"Configuração de execução","status":"open"}]
}
```

- `scope`: system, description, environment, revisions (mapa raiz → revisão); desconhecido é aceitável e precisa ser sinalizado no documento. Registrar data, ferramentas e limitações como campos adicionais.
- `coverage`: root_id/path exatamente como inventário; status reviewed/partial/pending/excluded/unavailable; reason não vazio; ranges são intervalos inclusivos efetivamente examinados (usar [] se não textual ou não lido). Para reviewed textual, cobrir todas as linhas; para demais formatos registrar método em reason. A disposição de revisão é declaração do analista, não prova de leitura.
- `evidence`: kind source/config/schema/test/document/runtime/interview/other; locator identifica símbolo, seção, evento, registro ou artefato. Para UTF-8 textual, start_line/end_line (1-based inclusivos) e sha256 do trecho são obrigatórios. Canonicalização: decodificar UTF-8 com BOM opcional, splitlines(), juntar linhas com LF sem LF final; SHA-256 do UTF-8. Obter sem copiar o trecho com `python <skill>/scripts/audit.py evidence <raiz> <path> <inicio> <fim>`. Para outros formatos usar `locator`, omitir linhas/hash, registrar lacuna de verificação e não declarar auditoria completa. Runtime/interview devem ter ambiente/data quando conhecidos; usar exportação local autorizada e mascarada.
- `claims`: type business_rule/technical_rule/flow/component/integration/data/state/operation/finding. title e statement claros; status implemented/observed/inferred/conflicting/unknown; reachability reachable/unreachable/undetermined; evidence_ids, related_ids e gap_ids são arrays de IDs. Todo implemented/observed requer evidência, e observed requer evidência runtime; inferred/conflicting/unknown e alcance undetermined requerem lacuna. Regras de negócio exigem business_validation pending/confirmed/rejected; confirmação/rejeição exige `validation_evidence_id` de entrevista/documento com confirmação explícita. `related_ids` vincula afirmações a processos, regras relacionadas e precedência; opcionalmente usar campos estruturados `trigger`, `condition`, `outcome`, `exceptions`, `parameters`, `steps`, `alternatives`, `precedence`, `examples` para preservar semântica. Cada passo do fluxo pode conter seus próprios evidence_ids.
- `gaps`: description, impact high/medium/low/unknown, needed_evidence, status open/resolved; lacuna resolvida precisa de `resolution_evidence_ids` não vazio. Não esconder desconhecidos.
- O script verifica estrutura e integridade textual; não valida se a interpretação corresponde ao código, se os IDs do Markdown estão corretos ou se a revisão/ambiente informado é verdadeiro. O agente deve revisar esses pontos separadamente.
