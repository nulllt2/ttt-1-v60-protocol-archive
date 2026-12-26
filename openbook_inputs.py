"""Create the preregistered OpenBookQA validation/test split."""
import json
from pathlib import Path
import numpy as np, pyarrow as pa, pyarrow.ipc as ipc

BASE=Path('/home/lt/.cache/huggingface/datasets/allenai___openbookqa/main/0.0.0/388097ea7776314e93a529163e0fea805b8a6454')
def read(name):
    with pa.memory_map(str(BASE/f'openbookqa-{name}.arrow'),'r') as f:
        return ipc.open_stream(f).read_all().to_pylist()
def normalize(row,rng,cal):
    choices=row['choices']; texts=list(choices['text']); labels=list(choices['label']); key=str(row['answerKey'])
    if key in labels: y=labels.index(key)
    elif key.upper() in 'ABCD': y='ABCD'.index(key.upper())
    else: return None
    if len(texts)!=4: return None
    words=str(row['question_stem']).replace('\n',' ').split()
    if len(words)<6: words=words+['<pad>']*(6-len(words))
    pieces=[' '.join(x.tolist()) for x in np.array_split(np.asarray(words[-48:],dtype=object),3)]
    order=rng.permutation(3); pieces=[pieces[int(i)] for i in order]
    return dict(cal=bool(cal),row=str(row['id']),question=str(row['question_stem']),choices=texts,y=int(y),chunks=pieces)
def main():
    rng=np.random.default_rng(60061)
    rows=[]
    for row in read('validation'):
        x=normalize(row,rng,True)
        if x is not None: rows.append(x)
    for row in read('test'):
        x=normalize(row,rng,False)
        if x is not None: rows.append(x)
    assert len(rows)==1000 and sum(x['cal'] for x in rows)==500
    Path('openbook.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1))
    print('rows',len(rows),'cal',sum(x['cal'] for x in rows),'test',sum(not x['cal'] for x in rows))
if __name__=='__main__': main()
