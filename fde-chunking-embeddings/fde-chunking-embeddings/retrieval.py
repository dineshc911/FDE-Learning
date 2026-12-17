"""Offline dense embeddings and BM25 lexical retrieval."""
from collections import Counter
import re
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import normalize

class LSAEmbedder:
    def __init__(self,training_texts,dimensions=64):
        self.vectorizer=TfidfVectorizer(ngram_range=(1,2),stop_words='english')
        matrix=self.vectorizer.fit_transform(training_texts)
        self.dimensions=min(dimensions,matrix.shape[0]-1,matrix.shape[1]-1)
        self.svd=TruncatedSVD(n_components=self.dimensions,random_state=42).fit(matrix)
    def encode(self,texts):
        return normalize(self.svd.transform(self.vectorizer.transform(texts))).astype(np.float32)

class NeuralEmbedder:
    def __init__(self):
        from sentence_transformers import SentenceTransformer
        self.model=SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
        self.dimensions=self.model.get_sentence_embedding_dimension()
    def encode(self,texts):
        return self.model.encode(texts,normalize_embeddings=True,convert_to_numpy=True)

def tokens(text):
    return re.findall(r'\b\w+\b',text.lower())

class BM25:
    def __init__(self,texts,k1=1.5,b=.75):
        self.counts=[Counter(tokens(t)) for t in texts]
        self.length=np.array([sum(c.values()) for c in self.counts],dtype=float)
        self.avg=max(float(self.length.mean()),1.)
        df=Counter(t for c in self.counts for t in c)
        n=len(texts)
        self.idf={t:np.log(1+(n-f+.5)/(f+.5)) for t,f in df.items()}
        self.k1=k1;self.b=b
    def score(self,query):
        scores=np.zeros(len(self.counts))
        norm=self.k1*(1-self.b+self.b*self.length/self.avg)
        for t in set(tokens(query)):
            if t not in self.idf: continue
            freq=np.array([c[t] for c in self.counts])
            scores+=self.idf[t]*freq*(self.k1+1)/(freq+norm)
        return scores

def rank(scores):
    return np.argsort(-scores,kind='stable')
