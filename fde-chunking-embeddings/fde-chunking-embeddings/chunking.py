"""Extract policy sections and compare three page-preserving chunking strategies."""
from dataclasses import dataclass
import re
from pypdf import PdfReader

@dataclass(frozen=True)
class Chunk:
    page: int
    text: str

def load_pages(path):
    pages=[]
    for number,page in enumerate(PdfReader(path).pages,1):
        raw=page.extract_text()
        body=raw[raw.index('POLICY:'):raw.index('Fictional example only')]
        parts=re.split(r'(?=POLICY:|PROCEDURE:|RECORDS:|EXCEPTION:)',body)
        paragraphs=[' '.join(x.split()) for x in parts if x.strip()]
        pages.append((number,paragraphs))
    return pages

def fixed_chunks(pages,size=65,overlap=0):
    if not 0<=overlap<size:
        raise ValueError('Require 0 <= overlap < size')
    output=[]
    for page,paragraphs in pages:
        words=' '.join(paragraphs).split()
        for start in range(0,len(words),size-overlap):
            output.append(Chunk(page,' '.join(words[start:start+size])))
            if start+size>=len(words): break
    return output

def semantic_chunks(pages,embedder,threshold=.35,max_words=110):
    # Split when adjacent paragraph vectors are dissimilar or size cap is reached.
    all_paragraphs=[p for _,parts in pages for p in parts]
    vectors=embedder.encode(all_paragraphs)
    output=[]; offset=0
    for page,parts in pages:
        group=[]; count=0
        for i,p in enumerate(parts):
            n=len(p.split())
            similar=i>0 and float(vectors[offset+i-1]@vectors[offset+i])>=threshold
            if group and (not similar or count+n>max_words):
                output.append(Chunk(page,' '.join(group)));group=[];count=0
            # Split an oversized paragraph instead of silently exceeding the cap.
            if n>max_words:
                words=p.split()
                output.extend(Chunk(page,' '.join(words[j:j+max_words])) for j in range(0,n,max_words))
            else:
                group.append(p);count+=n
        if group: output.append(Chunk(page,' '.join(group)))
        offset+=len(parts)
    return output
