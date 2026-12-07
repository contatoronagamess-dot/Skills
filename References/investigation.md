# Contrato com AS-IS Mapper v2 e investigação

Use `mapping.json` quando disponível. Campos reais da v2: `scope`, `coverage`, `evidence`, `claims`, `gaps`.

- `scope.system`, `scope.environment`, `scope.revisions`: verificar correspondência com incidente e versão implantada. Se revisão não conhecida, declare.
- `claims[].id`, `type`, `statement`, `status`, `reachability`, `evidence_ids`, `related_ids`, `gap_ids`: encontre regras, operações, componentes, integrações, dados, estados e fluxos relevantes. Siga relações e IDs; verifique os pontos de decisão no código.
- `evidence[]`: `id`, `root_id`, `path`, `locator`, `kind`, e, quando existentes, `start_line`, `end_line`, `sha256`. Use caminho e intervalo/símbolo real. Não invente linhas; não copie segredos. `audit.json` é auditoria estrutural, não prova semântica, implantação ou execução em produção.
- `status`: implemented = comportamento implementado sob condições; observed = comportamento observado no caso; inferred/conflicting/unknown = não comprovado. `reachability`: reachable/unreachable/undetermined. Não tratar código sem alcance comprovado como ativo. `business_validation` não substitui validação operacional.
- `coverage` e `gaps`: localize lacunas relevantes. Não inferir inexistência de controle a partir de ausência de mapeamento.

Caso AS-IS falte, seja insuficiente ou esteja desatualizado, execute investigação pontual somente leitura sobre o código/configuração disponíveis. Opcionalmente acione AS-IS Mapper se instalada, para mapear o recorte do incidente, e registre saída separada. Não exigir AS-IS integral para começar triagem. Não alterar automaticamente documento ou código original.

## Evidências de incidente

Use identificadores locais distintos: `H-001` histórico, `M-001` referência AS-IS com claim/evidence originais, `C-001` código/configuração e `O-001` observação atual. Registre fonte, localização, instante/fuso/ambiente/revisão quando conhecidos e o que efetivamente demonstra. Marque relato sem comprovação. Mantenha referências sanitizadas e locais. Evite misturar identificadores iguais de diferentes raízes/sistemas.

Exemplos de verificações por mecanismo (não obrigatórias nem comandos): fila/backlog → consumidor ativo, taxa de entrada/saída, item bloqueante, DLQ se existente, estado persistido; autenticação → erro, validade/escopo e mudança de contrato, sem revelar token; máquina/processo → estado, recursos, dependências e logs; batch → janela, checkpoint, saída, registros já persistidos e efeitos externos; integração → disponibilidade, contrato, correlação, timeout e comportamento de retentativa. Escolha pelas evidências, não pela tecnologia.

## Teste discriminante

Para cada hipótese, escrever o que a diferencia de alternativas, qual evidência está disponível, o resultado esperado para confirmação/refutação e quem pode coletar em ambiente autorizado. Se uma consulta precisa ser executada em produção, especificar objetivo e escopo, não executá-la. Nunca concluir que uma hipótese é verdadeira apenas porque apareceu em incidente anterior.
