import json,unittest
from pathlib import Path
import numpy as np
from chunking import load_pages,fixed_chunks,semantic_chunks
from retrieval import LSAEmbedder,BM25,rank
from compare import evaluate
ROOT=Path(__file__).resolve().parents[1]

class PracticeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages=load_pages(ROOT/'data/policy_manual.pdf')
        cls.queries=json.loads((ROOT/'data/questions.json').read_text())
    def test_manual(self):
        self.assertEqual(len(self.pages),200)
        self.assertTrue(all(len(p)==4 for _,p in self.pages))
        for q in self.queries:
            self.assertIn(q['evidence'].lower(),' '.join(self.pages[q['page']-1][1]).lower())
    def test_fixed_and_overlap(self):
        pages=[(1,['a b c d e f g h i'])]
        self.assertEqual([c.text for c in fixed_chunks(pages,4)],['a b c d','e f g h','i'])
        self.assertEqual([c.text for c in fixed_chunks(pages,4,2)],['a b c d','c d e f','e f g h','g h i'])
        with self.assertRaises(ValueError): fixed_chunks(pages,4,4)
    def test_semantic_boundary(self):
        class FakeEmbedder:
            def encode(self,texts): return np.array([[1.,0.],[1.,0.],[0.,1.]])
        chunks=semantic_chunks([(7,['same topic','similar topic','different subject'])],FakeEmbedder())
        self.assertEqual([c.text for c in chunks],['same topic similar topic','different subject'])
        self.assertTrue(all(c.page==7 for c in chunks))
    def test_bm25(self):
        self.assertEqual(rank(BM25(['password rotation','travel approval']).score('password'))[0],0)
    def test_embedding_shape(self):
        model=LSAEmbedder(['password renewal','travel approval','password security','fire drill'],2)
        v=model.encode(['password renewal','travel approval'])
        self.assertEqual(v.shape,(2,2));np.testing.assert_allclose(np.linalg.norm(v,axis=1),1,atol=1e-6)
    def test_metrics_require_evidence(self):
        from chunking import Chunk
        chunks=[Chunk(1,'password renewal'),Chunk(2,'password renewal is 5 days')]
        q=[{'question':'password renewal','page':1,'evidence':'5 days'}]
        s,_=evaluate(chunks,q,None,'fixed','bm25');self.assertEqual(s['hit_at_3'],0)

if __name__=='__main__': unittest.main()
