import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from openpyxl import Workbook, load_workbook
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from history_search import search

class HistoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.path = Path(self.tmp.name) / 'synthetic.xlsx'
        wb = Workbook(); ws = wb.active; ws.title = 'Base'
        ws.append(['Título']); ws.append(['Sistema','Descrição','Tratativa'])
        ws.append(['A','Fila parada','Correção não detalhada'])
        ws.append(['B','Fila parada','Verificar dependência'])
        ws.append([None,None,None]); ws.append(['A','Autenticação','Atualizar configuração'])
        ws.append(['A','Fila em processamento','=1+1']); ws.row_dimensions[7].hidden = True
        wb.save(self.path); wb.close()
        self.before = self.path.read_bytes()
        self.wb = load_workbook(self.path, read_only=True, data_only=False, keep_links=False)
        self.fields = {'incident':'B','system':'A','treatment':'C'}
    def tearDown(self):
        self.wb.close(); self.tmp.cleanup()
    def run_search(self, **kwargs):
        return search(self.wb,'Base',2,self.fields,**kwargs)
    def test_real_rows_and_blank(self):
        self.assertEqual([c['row'] for c in self.run_search(limit=0)['candidates']], [3,4,6,7])
    def test_system_priority_not_filter(self):
        self.assertEqual([c['row'] for c in self.run_search(query='fila',system='A')['candidates']], [3,7,4])
    def test_accents(self):
        self.assertEqual(self.run_search(query='autenticacao')['candidates'][0]['row'],6)
    def test_limit_and_counts(self):
        r=self.run_search(query='fila',limit=1); self.assertEqual((r['candidate_count'],r['returned']),(3,1))
    def test_formula_and_hidden(self):
        self.assertEqual(self.run_search(query='processamento')['candidates'][0]['values']['treatment'],'[FORMULA NÃO AVALIADA]')
    def test_no_match(self):
        self.assertEqual(self.run_search(query='inexistente')['candidate_count'],0)
    def test_read_only(self):
        self.run_search(); self.assertEqual(self.before,self.path.read_bytes())
    def test_invalid_limit(self):
        with self.assertRaises(ValueError): self.run_search(limit=-1)

if __name__ == '__main__': unittest.main()
