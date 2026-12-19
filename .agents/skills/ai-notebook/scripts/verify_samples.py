"""Check the December 2026 experiment snapshot, without loading models or executing the old scripts."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import struct
from zipfile import ZipFile

def require(ok, hint):
    if not ok:
        raise ValueError(str(hint))

def load(path):
    return json.loads(path.read_text('utf-8-sig'))

def verify(root, weights=None):
    lab=root/'projects/pixel-lab'
    tav=lab/'outputs/tavern'
    files=list((lab/'outputs').glob('*/*.png'))
    pairs={f.with_suffix('.json') for f in files}
    require(len(files)==58 and pairs==set((lab/'outputs').glob('*/*.json')), 'Unpaired image or record')
    gallery=(root/'projects/pixel-lab.md').read_text('utf-8-sig')
    for f in files:
        j=f.with_suffix('.json')
        for image in (f,j):
            require('('+image.relative_to(root/'projects').as_posix()+')' in gallery, 'Missing in gallery '+str(image))
        d=load(j)
        with f.open('rb') as stream:
            header=stream.read(24)
        require(header[:8]==b'\x89PNG\r\n\x1a\n' and header[12:16]==b'IHDR',f)
        job=d.get('job',{})
        params=d['params']
        size=(job.get('w',params.get('width')),job.get('h',params.get('height')))
        require(size==struct.unpack('>II',header[16:24]),'Size mismatch '+f.name)
        require(d['seed']==job.get('seed',d['seed']) and params['prompt'],j)
        if f.name.startswith('lock-'):
            r=d['reference']
            src=tav/r['image']
            require(src in files and r['metadata']==src.with_suffix('.json').name, 'Unknown reference')
            require(sha256(src.read_bytes()).hexdigest()==r['sha256'],j)
            require(load(src.with_suffix('.json'))['seed']==r['seed'],j)
    for name,count in [('service',12),('trainset',8)]:
        samples=load(lab/'work'/(name+'.json'))
        require(len(samples)==count and all((tav/(k+'.png')) in files for k in samples),name)
        if name=='service':
            require(len(set(samples.values()))==3, 'Indoor captions')
    hall=[load(tav/(k+'.json')) for k in ['hall0-02','hall1-02']]
    require(hall[0]['seed']==hall[1]['seed'] and hall[0]['job']['weights']==hall[1]['job']['weights'],'Day/night')
    trials=lab/'outputs/CheckpointTrial'
    baseline=None
    for model in ('34','129879','11031'):
        rows=[load(trials/(model+'-'+str(n)+'.json')) for n in range(6)]
        require(all(str(r['mid'])==model for r in rows),model)
        settings=[(d['scene'],d['seed'],d['params']['prompt'].removeprefix('16bitscene, ')) for d in rows]
        if baseline is None:
            baseline=settings
        require(settings==baseline,'Different prompts or seeds '+model)
    with ZipFile(root/'projects/early/Unity-sources.zip') as z:
        records=list((lab/'ArtRecords').glob('*.json'))
        require(len(records)==4,'ArtRecords')
        for f in records:
            require(z.read('Lantern/ArtRecords/'+f.name)==f.read_bytes(),f)
            require(load(f)['mid']==129879 and load(f)['version']==142421,f.name)
    print('PASS · 58 PNG/JSON pairs, 20 training examples, 3 x 6 comparisons, 4 game records')
    if weights:
        manifest=(lab/'LoRA-SHA256SUMS').read_bytes()
        records=dict(line.split('  ',1)[::-1] for line in manifest.decode().splitlines())
        require(set(records)=={f'{n}-{i}.safetensors' for n in ['amber','shift'] for i in [40,80,120]}, 'LoRA manifest')
        with ZipFile(weights) as z:
            require(Counter(z.namelist())==Counter([*records,'LoRA-SHA256SUMS']), 'LoRA members')
            require(z.read('LoRA-SHA256SUMS')==manifest, 'LoRA index mismatch')
            for name,expected in records.items():
                require(sha256(z.read(name)).hexdigest()==expected, name)
        print('PASS · 6 optional LoRA files read back')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[4])
    parser.add_argument('--lora',type=Path)
    args=parser.parse_args()
    verify(args.root,args.lora)
