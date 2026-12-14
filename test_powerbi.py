"""Contrôles structurels. Aucun moteur de calcul DAX n'est requis."""
import base64
import json
import re
import unittest
import zlib
from bi_project import POWER
from io_local import OUT,read


def decode(path):
    return json.loads(path.read_text(encoding='utf-8'))


def fixture(table):
    expression=table['partitions'][0]['source']['expression']
    compressed=re.search(r'Binary.FromText\("([^"]+)"',expression[1]).group(1)
    return json.loads(zlib.decompress(base64.b64decode(compressed),-15).decode('utf-8'))


class ProjetBI(unittest.TestCase):
    def setUp(self):
        pbip=next(POWER.glob('*.pbip'))
        self.report=POWER/decode(pbip)['artifacts'][0]['report']['path']
        model=self.report/decode(self.report/'definition.pbir')['datasetReference']['byPath']['path']
        self.model=decode(model/'model.bim')['model']
        self.tables={t['name']:t for t in self.model['tables']}
        self.rows={k:fixture(t) for k,t in self.tables.items()}

    def test_colonnes_et_relations(self):
        for name,t in self.tables.items():
            cols=[x['name'] for x in t['columns']]
            for row in self.rows[name]:
                self.assertEqual(list(row),cols)
        for link in self.model['relationships']:
            primary=[x[link['toColumn']] for x in self.rows[link['toTable']]]
            self.assertEqual(len(primary),len(set(primary)))
            self.assertTrue(all(x[link['fromColumn']] in primary for x in self.rows[link['fromTable']]))

    def test_visuels(self):
        base=self.report/'definition'/'pages'
        order=decode(base/'pages.json')['pageOrder']
        self.assertEqual(len(order),3)
        for page in order:
            folder=base/page
            self.assertEqual(decode(folder/'page.json')['name'],page)
            visuals=list(folder.glob('visuals/*/visual.json'))
            self.assertGreaterEqual(len(visuals),10)
            for path in visuals:
                visual=decode(path)
                self.assertEqual(path.parent.name,visual['name'])
                for role in visual['visual'].get('query',{}).get('queryState',{}).values():
                    for proj in role['projections']:
                        kind,definition=next(iter(proj['field'].items()))
                        entity=definition['Expression']['SourceRef']['Entity']
                        names=[x['name'] for x in self.tables[entity][kind.lower()+'s']]
                        self.assertIn(definition['Property'],names)

    def test_temoin_embarque(self):
        if 'Faits' in self.rows:
            rows=self.rows['Faits']
            self.assertEqual(sum(r['V2'] for r in rows),894185600)
            self.assertEqual(sum(r['budget'] for r in rows),868862400)
            self.assertEqual(len(rows),len(read('pilotage_centimes',OUT)))
        else:
            rows=[r for r in self.rows['Interventions'] if r['mois']=='2026-03' and r['arret']=='Fin de mois']
            self.assertEqual(sum(r['du'] for r in rows),20)
            self.assertEqual(sum(r['ponctuel'] for r in rows),18)
            self.assertEqual(len(self.rows['Controles']),len(read('cas_a_traiter',OUT)))
