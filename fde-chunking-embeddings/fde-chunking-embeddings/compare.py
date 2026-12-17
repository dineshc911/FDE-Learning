"""Run retrieval evaluation; a hit needs the correct page AND the answer evidence."""
import argparse,csv,json
from pathlib import Path
import numpy as np
from chunking import load_pages,fixed_chunks,semantic_chunks
from retrieval import LSAEmbedder,NeuralEmbedder,BM25,rank
ROOT=Path(__file__).resolve().parent

def evaluate(chunks,queries,embedder,method,backend):
    texts=[c.text for c in chunks]
    if backend=='dense':
        vectors=embedder.encode(texts); qvec=embedder.encode([q['question'] for q in queries])
        score_rows=qvec@vectors.T
        storage=vectors.nbytes
    else:
        bm=BM25(texts);score_rows=[bm.score(q['question']) for q in queries];storage=None
    details=[]
    for q,scores in zip(queries,score_rows):
        indices=rank(scores)
        matches=[i+1 for i,j in enumerate(indices) if chunks[j].page==q['page'] and q['evidence'].lower() in chunks[j].text.lower()]
        first=matches[0] if matches else 0
        details.append({'method':method,'retrieval':backend,'question':q['question'],'expected_page':q['page'],'evidence':q['evidence'],'first_relevant_rank':first,'top_pages':' '.join(str(chunks[j].page) for j in indices[:3]),'top_chunk':chunks[indices[0]].text})
    ranks=[r['first_relevant_rank'] for r in details];n=len(ranks)
    summary={'method':method,'retrieval':backend,'chunks':len(chunks),'dimensions':embedder.dimensions if backend=='dense' else None,'hit_at_1':round(sum(r==1 for r in ranks)/n,4),'hit_at_3':round(sum(0<r<=3 for r in ranks)/n,4),'mrr':round(sum(1/r for r in ranks if r)/n,4),'dense_vector_bytes':storage,'queries':n}
    return summary,details

def main():
    p=argparse.ArgumentParser();p.add_argument('--model',choices=['lsa','neural'],default='lsa');p.add_argument('--dimensions',type=int,default=64);p.add_argument('--overlap',type=int,default=15);p.add_argument('--threshold',type=float,default=.35);args=p.parse_args()
    pages=load_pages(ROOT/'data/policy_manual.pdf');queries=json.loads((ROOT/'data/questions.json').read_text())
    embedder=LSAEmbedder([s for _,parts in pages for s in parts],args.dimensions) if args.model=='lsa' else NeuralEmbedder()
    methods={'fixed':fixed_chunks(pages),'overlap':fixed_chunks(pages,overlap=args.overlap),'semantic':semantic_chunks(pages,embedder,threshold=args.threshold)}
    summaries=[];details=[]
    for name,chunks in methods.items():
        for backend in ['dense','bm25']:
            s,d=evaluate(chunks,queries,embedder,name,backend);summaries.append(s);details.extend(d)
    output=ROOT/'results';output.mkdir(exist_ok=True)
    tag=f'{args.model}_{embedder.dimensions}_o{args.overlap}_t{args.threshold:g}'
    for name,rows in [('summary',summaries),('queries',details)]:
        with (output/f'{tag}_{name}.csv').open('w',newline='',encoding='utf-8') as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    print(f'{len(pages)} pages | {len(queries)} queries | {args.model} {embedder.dimensions} dimensions')
    for s in summaries: print(f"{s['method']:10} {s['retrieval']:5} chunks={s['chunks']:4} hit@1={s['hit_at_1']:.2%} hit@3={s['hit_at_3']:.2%} MRR={s['mrr']:.4f}")
    dense=[s for s in summaries if s['retrieval']=='dense']; best=max(dense,key=lambda s:(s['hit_at_3'],s['mrr'],-s['chunks']))
    print('Recommended dense method (Hit@3, then MRR, then fewer chunks):',best['method'])

if __name__=='__main__': main()
