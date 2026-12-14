import tempfile
import unittest
from pathlib import Path
from io_local import read, write, OUT
from interventions import analyse, summary, MANDATORY, CUTOFF


class Bilan(unittest.TestCase):
    def setUp(self):
        self.model = analyse()

    def test_temoins(self):
        m=summary(self.model,'2026-03',CUTOFF)
        self.assertEqual((m['dus'],m['a_temps'],m['sla']),(20,18,90))
        self.assertEqual(len(read('interventions')),501)
        self.assertEqual(len(self.model['ot']),497)
        self.assertEqual(len({x['id_ot'] for x in self.model['ot']}),497)
        self.assertIn('Doublon exact',{r['motif'] for r in self.model['rejets']})

    def test_frontiere(self):
        self.assertEqual(summary(self.model,'2026-03','2026-03-01')['arriere'],1)
        self.assertEqual(summary(self.model,'2026-03','2026-03-01')['dus'],1)
        self.assertEqual(summary(self.model,'2026-03','2026-03-15')['dus'],10)
        self.assertFalse(any(not row['echeance'] for row in self.model['ot']))

    def test_anomalies(self):
        causes={r['motif'] for r in self.model['rejets']}
        self.assertTrue({'Heures orphelines','Site inconnu','Statut contradictoire',
                         'Échéance ou champ invalide'} <= causes)
        self.assertNotEqual(self.model['etat'],'Validé')

    def test_rejeu(self):
        self.assertEqual(self.model,analyse())

    def test_export(self):
        self.assertEqual(self.model['rejets'],read('cas_a_traiter',OUT))
        self.assertEqual(len(self.model['ot']),len(read('fait_ot',OUT)))
        self.assertEqual(int(read('clotures',OUT)[2]['dus']),20)

    def test_perimetre(self):
        def m(c,s=''):
            return summary(self.model,'2026-03',CUTOFF,c,s)['dus']
        self.assertEqual(m('Est')+m('Ouest'),20)
        self.assertEqual(m('Est','Orme'),3)
        self.assertEqual(m('Ouest','Orme'),0)

    def test_blocage(self):
        with tempfile.TemporaryDirectory() as d:
            for n in MANDATORY:
                if n!='heures': write(n,read(n),Path(d))
            model=analyse(Path(d))
            self.assertEqual(model['etat'],'Bloqué')
            self.assertEqual(model['manque'],['heures'])

