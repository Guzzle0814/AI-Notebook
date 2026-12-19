from pathlib import Path
import os,sys,json,time,hashlib,gc,traceback
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',TOKENIZERS_PARALLELISM='false')
import torch
from safetensors.torch import save_file
from diffusers import StableDiffusionPipeline,DPMSolverMultistepScheduler
from diffusers.pipelines.stable_diffusion.safety_checker import StableDiffusionSafetyChecker
from transformers import CLIPImageProcessor
from PIL.PngImagePlugin import PngInfo
torch.set_num_threads(3)
out=Path('../outputs/CheckpointTrial')
out.mkdir(exist_ok=True)
scenes=[
('hall','pixel art, 16-bit RPG game screenshot, high angle front view looking down into a cozy medieval tavern interior, horizontal wooden bar along back wall, little seated adventurers at separate oak tables, open floor in center, hanging amber lanterns, blue evening light through windows, warm timber beams, clear silhouettes',814),
('hall','pixel art, 16-bit RPG game screenshot, high angle front view looking down into a cozy medieval tavern interior, horizontal wooden bar along back wall, little seated adventurers at separate oak tables, open floor in center, hanging amber lanterns, blue evening light through windows, warm timber beams, clear silhouettes',4411),
('town','pixel art, detailed fantasy village, a welcoming timber framed tavern with glowing windows beside a winding stream, stone bridge, pink flowering trees, flower meadow, distant snowy mountains, blue shadows, warm peach sunset, layered landscape, crisp pixel clusters, 16 bit',814),
('town','pixel art, detailed fantasy village, a welcoming timber framed tavern with glowing windows beside a winding stream, stone bridge, pink flowering trees, flower meadow, distant snowy mountains, blue shadows, warm peach sunset, layered landscape, crisp pixel clusters, 16 bit',4411),
('street','pixel art, street view of a bustling medieval tavern storefront at sunset, timber framed inn, warm lanterns, market stall with apples and barrels under a red awning, long violet shadows on cobblestones, golden rim light, distant village, detailed 16 bit pixel art',814),
('room','pixel art, top down orthographic RPG map, medieval inn interior, wide rectangular room, long horizontal bar at the top, stone fireplace on left wall, scattered tables and stools, tiny chibi travelers sitting, wooden plank floor, clear central aisle, golden window light, potted plants, detailed SNES game graphics',2092)]
neg='photograph, 3d render, blurry, oil painting, text, logo, watermark, interface, close up, portrait, border, collage, split screen, modern cars, fisheye'
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for part in iter(lambda:f.read(2**23),b''):h.update(part)
 return h.hexdigest().upper()
def run(n):
 d=json.load(open(f'ckdata/{n}.json'));v=d['modelVersions'][0];f=v['files'][0];p=Path('ckweights')/f['name']
 assert sha(p)==f['hashes']['SHA256']
 if n==34:
  dest=p.with_suffix('.safetensors')
  if not dest.exists():
   data=torch.load(p,map_location='cpu',weights_only=True)
   state=data.get('state_dict',data)
   weights={k:t.contiguous() for k,t in state.items() if isinstance(t,torch.Tensor)}
   assert len(weights)>900
   save_file(weights,str(dest),metadata={'source_sha256':sha(p)})
   del weights,state,data
  p=dest
 checker=StableDiffusionSafetyChecker.from_pretrained('sd15/safety_checker',variant='fp16',torch_dtype=torch.float16,local_files_only=True)
 proc=CLIPImageProcessor.from_pretrained('sd15/feature_extractor',local_files_only=True)
 pipe=StableDiffusionPipeline.from_single_file(str(p),config=str(Path('sd15').resolve()),local_files_only=True,use_safetensors=True,torch_dtype=torch.float16,safety_checker=checker,feature_extractor=proc)
 pipe.scheduler=DPMSolverMultistepScheduler.from_config(pipe.scheduler.config,use_karras_sigmas=True,algorithm_type='dpmsolver++')
 pipe.to('cuda');pipe.set_progress_bar_config(disable=True)
 for i,(scene,prompt,seed) in enumerate(scenes):
  name=f'{n}-{i}'
  if (out/(name+'.png')).exists():continue
  if n==34:prompt='16bitscene, '+prompt
  assert len(pipe.tokenizer(prompt).input_ids)<=77
  params=dict(prompt=prompt,negative_prompt=neg,width=768,height=512,num_inference_steps=30,guidance_scale=6.5)
  result=pipe(**params,generator=torch.Generator(device='cpu').manual_seed(seed))
  if result.nsfw_content_detected[0]:print('skipped',name);continue
  meta=json.dumps(dict(mid=n,model=d['name'],version=v['id'],source_sha256=f['hashes']['SHA256'],scene=scene,seed=seed,params=params,scheduler='DPM++ 2M Karras',lora=[]))
  info=PngInfo();info.add_text('generation',meta)
  result.images[0].save(out/(name+'.png'),pnginfo=info)
  (out/(name+'.json')).write_text(meta)
  print('DONE',name,flush=True)
if __name__=='__main__':
 pending=set(map(int,sys.argv[1:])) or {34,129879,11031}
 end=time.time()+1000
 while pending and time.time()<end:
  for n in list(pending):
   file=json.load(open(f'ckdata/{n}.json'))['modelVersions'][0]['files'][0]['name']
   if (Path('ckweights')/file).exists():
    pending.remove(n);print('START',n,flush=True)
    try:run(n)
    except Exception:traceback.print_exc()
    gc.collect();torch.cuda.empty_cache()
  if pending:time.sleep(2)
