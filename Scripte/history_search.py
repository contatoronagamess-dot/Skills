#!/usr/bin/env python3
"""Read-only XLSX lexical candidate retrieval. No semantic or causal claims."""
import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path


def tokens(value):
    text = unicodedata.normalize('NFKD', str(value or '').casefold())
    text = ''.join(c for c in text if not unicodedata.combining(c))
    return set(re.findall(r'[^\W_]+', text, re.UNICODE))


def cell_value(cell):
    if cell.data_type == 'f':
        return '[FORMULA NÃO AVALIADA]'
    return '' if cell.value is None else str(cell.value)


def search(workbook, sheet, header, fields, query='', system='', limit=20):
    from openpyxl.utils.cell import column_index_from_string
    ws = workbook[sheet]
    cols = {k: column_index_from_string(v.upper()) for k, v in fields.items()}
    if not cols or min(cols.values()) < 1 or max(cols.values()) > 16384:
        raise ValueError('Mapeamento de colunas inválido')
    if header < 0 or limit < 0:
        raise ValueError('Cabeçalho e limite devem ser não negativos')
    q, s = tokens(query), tokens(system)
    candidates = []
    scanned = records = 0
    for rownum, cells in enumerate(ws.iter_rows(min_row=header+1, max_col=max(cols.values())), header+1):
        scanned += 1
        values = {k: cell_value(cells[i-1]) for k,i in cols.items()}
        if not any(v.strip() for v in values.values()):
            continue
        records += 1
        match = q & tokens(' '.join(values.values()))
        system_match = s & tokens(values.get('system', ''))
        if q and not match:
            continue
        candidates.append({'row': rownum, 'values': values, 'columns': fields,
                           'matched_tokens': sorted(match), 'system_matched_tokens': sorted(system_match)})
    candidates.sort(key=lambda c: (-len(c['system_matched_tokens']), -len(c['matched_tokens']), c['row']))
    return {'sheet': sheet, 'header_row': header, 'rows_scanned': scanned,
            'nonempty_records': records, 'candidate_count': len(candidates),
            'returned': min(limit, len(candidates)) if limit else len(candidates),
            'method': 'lexical; system token overlap first, query token overlap second; not semantic or diagnostic confidence',
            'includes_hidden_or_filtered_rows': True,
            'candidates': candidates[:limit] if limit else candidates}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('file', type=Path)
    p.add_argument('--list-sheets', action='store_true')
    p.add_argument('--sheet')
    p.add_argument('--header-row', type=int, default=1)
    p.add_argument('--headers', action='store_true')
    p.add_argument('--field', action='append', default=[])
    p.add_argument('--query', default='')
    p.add_argument('--system', default='')
    p.add_argument('--limit', type=int, default=20)
    args = p.parse_args()
    if args.file.suffix.lower() != '.xlsx':
        p.error('Somente XLSX neste leitor opcional')
    try:
        from openpyxl import load_workbook
        from openpyxl.utils.cell import get_column_letter
    except ImportError:
        p.error('openpyxl indisponível; use leitor autorizado ou solicite instalação aprovada')
    wb = load_workbook(args.file, read_only=True, data_only=False, keep_links=False)
    try:
        if args.list_sheets:
            result = {'sheets': wb.sheetnames}
        else:
            if not args.sheet or args.sheet not in wb.sheetnames:
                p.error('Informe aba existente com --sheet')
            if args.header_row < 0:
                p.error('Linha de cabeçalho inválida')
            if args.headers:
                if not args.header_row:
                    p.error('Cabeçalho deve ser >= 1 para inspeção')
                row = next(wb[args.sheet].iter_rows(min_row=args.header_row, max_row=args.header_row), ())
                result = {'sheet': args.sheet, 'row': args.header_row,
                          'headers': {get_column_letter(i): cell_value(c) for i,c in enumerate(row,1)}}
            else:
                fields = {}
                for item in args.field:
                    k, sep, v = item.partition('=')
                    if not sep or not k or not re.fullmatch('[A-Za-z]{1,3}', v) or k in fields:
                        p.error('Use --field nome=LETRA, sem repetir nome')
                    fields[k] = v.upper()
                if not {'incident','treatment'} <= fields.keys():
                    p.error('Mapeie incident e treatment; se não existirem separadamente use ferramenta alternativa')
                result = search(wb, args.sheet, args.header_row, fields, args.query, args.system, args.limit)
        result['file'] = args.file.name
        print(json.dumps(result, ensure_ascii=False, indent=2))
    finally:
        wb.close()


if __name__ == '__main__':
    main()
