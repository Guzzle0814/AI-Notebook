import os,json,random,time
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1')
import torch as t
from diffusers import StableDiffusionXLPipeline as XL, DDPMScheduler
from peft import LoraConfig,get_peft_model_state_dict
from diffusers.utils import convert_state_dict_to_diffusers
from PIL import Image
from pathlib import Path
import numpy as np
t.set_num_threads(1)
t.manual_seed(371)
random.seed(371)
p=XL.from_pretrained('sdxl',torch_dtype=t.float16,variant='fp16',use_safetensors=True,local_files_only=True,add_watermarker=False).to('cuda')
p.vae.to(dtype=t.float32)
sched=DDPMScheduler.from_config(p.scheduler.config)
assert sched.config.prediction_type=='epsilon'
data=[]
d=t.bfloat16
with t.no_grad():
 for key,caption in json.load(open('trainset.json')).items():
  im=Image.open('../outputs/tavern/'+key+'.png').convert('RGB')
  w,h=im.size
  x=t.from_numpy(np.asarray(im).copy()).permute(2,0,1)[None].cuda().float()/127.5-1
  z=p.vae.encode(x).latent_dist.sample()*p.vae.config.scaling_factor
  e,_,pooled,_=p.encode_prompt(prompt='amberhaven, pixel art, '+caption,device='cuda',do_classifier_free_guidance=False)
  data.append((z,e.to(d),dict(text_embeds=pooled.to(d),time_ids=t.tensor([[h,w,0,0,h,w]],device='cuda',dtype=d))))
  print('cached',key)
for m in (p.vae,p.text_encoder,p.text_encoder_2):m.cpu()
t.cuda.empty_cache()
u=p.unet.to(dtype=d)
u.requires_grad_(False)
u.add_adapter(LoraConfig(r=8,lora_alpha=8,init_lora_weights='gaussian',target_modules=['to_k','to_q','to_v','to_out.0']))
params=[x for x in u.parameters() if x.requires_grad]
for x in params:x.data=x.data.float()
u.train()
u.enable_gradient_checkpointing()
opt=t.optim.AdamW(params,lr=0.00008)
print('training',sum(x.numel() for x in params),time.ctime())
for i in range(1,121):
 if (i-1)%len(data)==0:random.shuffle(data)
 z,e,c=data[(i-1)%len(data)]
 ts=t.randint(0,1000,(1,),device='cuda')
 noise=t.randn_like(z)
 noisy=sched.add_noise(z,noise,ts)
 opt.zero_grad(set_to_none=True)
 with t.autocast('cuda',dtype=d):
  pred=u(noisy.to(d),ts,e,added_cond_kwargs=c).sample
  loss=t.nn.functional.mse_loss(pred.float(),noise.float())
 loss.backward()
 t.nn.utils.clip_grad_norm_(params,1,error_if_nonfinite=True)
 opt.step()
 if i%5==0:print(i,loss.item(),time.ctime())
 if i%40==0:
  XL.save_lora_weights('.',unet_lora_layers=convert_state_dict_to_diffusers(get_peft_model_state_dict(u)),weight_name=f'amber-{i}.safetensors',safe_serialization=True)
