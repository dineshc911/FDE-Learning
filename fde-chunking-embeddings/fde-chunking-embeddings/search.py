"""Try a new query and inspect the source page and retrieved text."""
import argparse
from pathlib import Path
from chunking import load_pages,fixed_chunks,semantic_chunks
from retrieval import LSAEmbedder,NeuralEmbedder,BM25,rank

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('question');parser.add_argument('--method',choices=['fixed','overlap','semantic'],default='overlap')
    parser.add_argument('--retrieval',choices=['dense','bm25'],default='dense');parser.add_argument('--model',choices=['lsa','neural'],default='lsa')
    args=parser.parse_args();pages=load_pages(Path(__file__).resolve().parent/'data/policy_manual.pdf')
    model=LSAEmbedder([s for _,parts in pages for s in parts]) if args.model=='lsa' else NeuralEmbedder()
    chunks=semantic_chunks(pages,model) if args.method=='semantic' else fixed_chunks(pages,overlap=15 if args.method=='overlap' else 0)
    texts=[c.text for c in chunks]
    scores=BM25(texts).score(args.question) if args.retrieval=='bm25' else model.encode(texts)@model.encode([args.question])[0]
    for i,j in enumerate(rank(scores)[:3],1):
        print(f'\nRank {i} | PDF page {chunks[j].page} | score {scores[j]:.4f}\n{chunks[j].text}')
