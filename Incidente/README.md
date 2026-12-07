# Incident Resolver v1.0.0

Skill agnóstica de tecnologia, companheira da AS-IS Mapper v2. Instale a pasta `incident-resolver` no diretório de skills suportado pelo agente autorizado (por exemplo `.github/skills/incident-resolver` quando suportado). Confirme permissões e disponibilidade de leitura local; o ambiente de execução específico não foi validado.

Prompt: "Use a skill incident-resolver para investigar este incidente. Consulte o histórico autorizado, o AS-IS e as evidências atuais. Entregue diagnóstico, próximos passos, riscos, tratativa e critérios de validação. Não execute alterações."

Arquivos: `SKILL.md` instruções; `references/history.md` leitura do histórico; `references/investigation.md` contrato AS-IS v2; `references/report.md` modelo; `scripts/history_search.py` leitor lexical opcional XLSX (Python + openpyxl); `evaluation/` testes e plano de avaliação.

A estrutura do Excel real ainda não foi verificada: informe aba, cabeçalho e mapeamento quando executar. O leitor não interpreta semanticamente, não avalia fórmulas e não processa figuras, cabeçalhos complexos ou células mescladas. Use ferramenta autorizada alternativa se necessário. Nenhum dado da imagem ou da empresa foi incorporado ao pacote. Não disponibilize a planilha interna a ambientes não autorizados.

O contrato foi conferido contra o SKILL.md e mapping-contract.md da AS-IS Mapper v2. Os testes automatizados são apenas do leitor; testes semânticos e piloto real pendentes. Não há garantia de identificação de causa ou resolução automática.
