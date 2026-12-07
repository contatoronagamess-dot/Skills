# Leitura da base histórica

## Descoberta da estrutura

Identifique a fonte, versão/data se conhecida, abas, cabeçalhos (inclusive múltiplas linhas), colunas relevantes e limites. A base pode conter textos extensos em células, classificações em colunas diferentes, fórmulas, filtros, células mescladas e linhas ocultas. Não assumir que linhas visíveis em uma fotografia representam toda a base. Não usar dashboards como se fossem incidentes individuais. Preservar números reais de linha, e registrar se filtros ou seleção restringiram a análise. Não preencher células vazias a partir da linha anterior sem comprovar a estrutura.

Mapeie, quando presentes, campos canônicos: `incident`, `system`, `component`, `treatment`, `category`, `cause_reported`, `result_reported`, `date`, `incident_id`, `resolution_type`. Os nomes não são exigências do Excel. Uma coluna de tratativa pode conter vários desses conceitos. Preserve texto original autorizado localmente; gere resumo sanitizado com referência. Um registro pode indicar "correção na causa raiz" sem descrever a causa técnica ou comprovar sua efetividade. Não promover classificação a evidência técnica.

## Recuperação

Faça consultas variadas por palavras do relato, siglas comprovadas, mensagens, estados, operações, componentes, erros e categorias. Pesquise sistema alvo antes de ampliar; avalie candidatos transversais por mecanismo, não apenas texto. Procure também casos de mesmo sintoma com causas diferentes. Documente consultas, universo lido e limites da busca. Se volume exceder contexto, use ferramenta local e leia os resultados por lotes. Não assumir que ausência de retorno lexical significa inexistência de caso relacionado.

### Leitor opcional de XLSX

Se Python e openpyxl estiverem disponíveis em ambiente autorizado, `scripts/history_search.py` permite inspecionar cabeçalhos de uma aba e pesquisar candidatos lexicais sem alterar o arquivo. Confirme a aba, linha de cabeçalho e letras das colunas antes da pesquisa. Para cabeçalhos mesclados/complexos use ferramenta apropriada e mapeamento manual. Não instala dependências automaticamente. O resultado é local e pode conter informações sensíveis; não copie saída integral para serviços externos ou logs compartilhados.

```sh
python scripts/history_search.py base.xlsx --list-sheets
python scripts/history_search.py base.xlsx --sheet Base --header-row 1 --headers
python scripts/history_search.py base.xlsx --sheet Base --header-row 1 --field incident=A --field system=B --field treatment=C --query 'fila processamento' --system 'Sistema X' --limit 20
```

As letras e a linha acima são ilustrativas, não inferidas da amostra. Aceita campos adicionais (ex.: `category=D`). `--system` é prioridade lexical, não filtro obrigatório. Faça buscas sem esse parâmetro para ampliar. `--query` vazio retorna amostra ordenada por linha (ou prioridade do sistema); para ler todos os candidatos use `--limit 0` somente se autorizado. Resultado contém fórmulas como marcador, não calcula nem interpreta fórmulas. Não interpreta células mescladas, figuras, hyperlinks ou semântica; pode incluir linhas ocultas/filtradas. Não é mecanismo de IA nem valida causa.

## Registro de candidato

- Referência: fonte, aba, linha, colunas utilizadas ou ID real.
- Sistema e componente conforme fonte.
- Sintomas, causa relatada, tratamento e resultado separados; faltantes como desconhecido.
- Similaridade forte/parcial/fraca e motivos; diferenças materiais de versão, ambiente, fluxo e sintomas.
- Evidência atual necessária para testar aplicabilidade. Não reutilizar tratamento sem a análise de risco.
