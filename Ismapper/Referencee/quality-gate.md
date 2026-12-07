# Quality gate — antes da entrega

## Revisão semântica (obrigatória, não automatizada)

- [ ] Escopo, revisão, ambiente e limites de acesso declarados; inventário reconciliado com cada raiz.
- [ ] Entradas e componentes examinados por fluxo; pendências e exclusões justificadas; arquivos grandes não marcados integralmente revisados após leitura parcial.
- [ ] Cada regra possui gatilho, condição, resultado, escopo, exceção/precedência quando demonstrados, vínculo ao fluxo e evidência suficiente. Não há generalizações indevidas.
- [ ] Cada condição foi relida em seu contexto, incluindo chamador, caminho alternativo, estado, dados e configuração; limites e unidades foram conferidos.
- [ ] Código inativo/alcance desconhecido, intenção documentada e comportamento observado estão separados. Não afirmar produção a partir de testes.
- [ ] Conflitos e dependências externas não resolvidas são lacunas; comportamento desconhecido não é inventado.
- [ ] Regras técnicas não foram apresentadas como política de negócio. Regras de negócio mantêm validação pendente quando não confirmadas.
- [ ] Diagramas, exemplos e resumo correspondem às afirmações registradas, sem introduzir fatos novos.
- [ ] Segunda passagem independente quando possível; se feita pelo mesmo agente, declarar que não é validação independente.
- [ ] Segurança: sem segredos, sem dados pessoais desnecessários, sem alterações nas fontes ou ações não autorizadas.

## Auditoria estrutural

Executar o validador local se disponível. Verificar erros e avisos, hashes, caminho, intervalo, revisão dos trechos e cobertura declarada. Se não disponível, declarar limitação; não substituir a execução por afirmação de sucesso. Avisos de evidência não verificável, alteração de arquivo, cobertura incompleta e lacunas abertas devem impedir status de prontidão quando relevantes; o script é conservador e recomenda PARCIAL para qualquer aviso.

Relatar separadamente: número de artefatos inventariados/revisados/parciais/pendentes/excluídos/indisponíveis, quantidade de afirmações por status, lacunas e resultado do gate. Percentual de artefatos revisados = revisados / inventariados (incluindo exclusões e indisponíveis); não é cobertura semântica. Se inventário vazio, percentual indefinido. Não estimar precisão ou recall sem gabarito.

## Critério de entrega

PARCIAL é uma entrega válida. PRONTO PARA VALIDACAO significa apenas que o escopo explicitado foi investigado e passou pelo gate; não que o sistema inteiro foi compreendido ou aprovado pelo negócio. Revisão por especialista independente e validação do negócio continuam necessárias.
