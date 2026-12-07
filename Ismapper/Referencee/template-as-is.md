# AS-IS — [Sistema]

> Status: PARCIAL / PRONTO PARA VALIDACAO. Revisão, ambiente, data, fontes e escopo. Documento do comportamento existente; não constitui aprovação do negócio.

## Parte I — Visão de negócio

1. **Resumo executivo:** propósito demonstrado, atores, entradas, saídas e limites. Separar inferências.
2. **Glossário:** termo, significado comprovado, fonte ou pergunta de validação.
3. **Mapa de processos:** ID, objetivo, ator, gatilho, pré-condições, passos, alternativas, exceções, estado final, evidências e lacunas. Diagramas opcionais vinculados a IDs.
4. **Catálogo de regras:** ID, enunciado em linguagem humana, quando/se/então/exceções, precedência, parâmetros/unidades, processo, alcance, situação da evidência e validação de negócio. Exemplo sintético apenas derivado das condições conhecidas, rotulado como exemplo. Mostrar IDs das evidências; detalhes técnicos no apêndice.
5. **Cenários para validação:** entradas/condições, resultado implementado ou observado, resultado esperado pelo negócio (pendente se desconhecido), IDs de regras, perguntas. Cobrir positivo, negativo, limite e exceção quando relevantes.
6. **Lacunas e divergências:** ID, questão, impacto, evidência faltante, responsável sugerido por papel (não inventar nomes), prioridade proposta.

## Parte II — Apêndice técnico

7. **Arquitetura existente:** componentes e relacionamentos com IDs, responsabilidades, fronteiras, revisão/ambiente, evidências.
8. **Integrações e interfaces:** origem/destino, direção, gatilho, protocolo/formato quando demonstrado, efeito, comportamento em falha, limite de conhecimento.
9. **Dados e estados:** entidade, origem/destino, chaves, transições, persistência, consistência e restrições demonstradas.
10. **Operação:** agendamento, reprocessamento, retries, logs e monitoração demonstrados; configuração por ambiente; incógnitas.
11. **Matriz de rastreabilidade:** ID de afirmação → IDs de evidência → raiz/revisão/arquivo/símbolo/linhas/hash (quando verificável). Evidências observacionais identificam ambiente e janela quando disponíveis. Sem valores sensíveis.
12. **Cobertura:** totais por raiz, disposição, entradas/fluxos investigados e pendentes, escopo excluído com motivo, limites de acesso/contexto, regras por status. Não inferir recall de negócio a partir do número de arquivos.
13. **Revisão e próximos passos de validação:** método, resultados do gate, limitações, questões abertas e registro de validação humana. Não incluir TO-BE.
