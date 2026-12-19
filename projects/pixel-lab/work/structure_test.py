"""Run under lab Python with --check to validate locally, or without flags for six images."""
import os, argparse, json, hashlib, time, re
from pathlib import Path
os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", TOKENIZERS_PARALLELISM="false")
from PIL import Image
from PIL.PngImagePlugin import PngInfo

root = Path(__file__).resolve().parent
out = root.parent / "outputs" / "tavern"
adapters = {"rw": "114334.safetensors", "shift80": "shift-80.safetensors"}
variants = {"base": {}, "rw": {"rw": .52}, "mix": {"rw": .52, "shift80": .76}}
prompt = ("innshift, pixelart, top down orthographic RPG gameplay, horizontal tavern bar, "
          "tiny chibi customers sitting at wooden tables, clear aisles, innkeeper serving stew, "
          "warm amber lighting, oak floor, teal accents, 16 bit pixel art")
negative = ("side scrolling, side view, portrait, giant heads, empty room, low angle, "
            "isometric, vanishing point, tilted walls, text, watermark, interface, blurry")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--source", default="play0-9")
    parser.add_argument("--seed", type=int, default=2287)
    args = parser.parse_args()
    if not re.fullmatch(r"(play|hall|room|floor|more)[0-9]+-[0-9]+", args.source):
        parser.error("Only generated tavern frames supported")
    src = out / (args.source + ".png")
    original = json.loads(src.with_suffix(".json").read_text(encoding="utf-8"))
    with Image.open(src) as raw:
        if json.loads(raw.info["generation"]) != original or original["job"]["name"] != args.source:
            raise ValueError("Source generation metadata mismatch")
        image = raw.convert("RGB")
    w, h = image.size
    if w % 8 or h % 8:
        raise ValueError("Expected unmodified source dimensions")
    reference = dict(image=src.name, sha256=hashlib.sha256(src.read_bytes()).hexdigest(),
                     seed=original["seed"], metadata=src.with_suffix(".json").name)
    for f in [*adapters.values(), "sdxl/model_index.json"]:
        if not (root / f).is_file():
            raise FileNotFoundError(f)
    jobs = []
    for pct in (35, 55):
        for label, weights in variants.items():
            suffix = "" if args.seed == 2287 else f"-s{args.seed}"
            name = f"lock-{src.stem}-{pct}-{label}{suffix}"
            params = dict(prompt=prompt, negative_prompt=negative, strength=pct/100,
                          num_inference_steps=40, guidance_scale=5.5,
                          original_size=[h,w], target_size=[h,w])
            job = dict(name=name, weights=weights, scene=prompt, seed=args.seed, w=w, h=h)
            meta = dict(job=job, params=params, seed=args.seed, reference=reference,
                        model=original["model"], pipeline="StableDiffusionXLImg2ImgPipeline",
                        scheduler="EulerAncestralDiscreteScheduler", files=[adapters[k] for k in weights])
            dest = out / (name+".png")
            if dest.exists() or dest.with_suffix(".json").exists():
                existing = json.loads(dest.with_suffix(".json").read_text(encoding="utf-8"))
                if not dest.exists() or any(existing[k] != v for k,v in meta.items()):
                    raise FileExistsError(dest)
                continue
            jobs.append((dest, meta))
            print(name, w, h, weights)
    if args.check or not jobs:
        return

    import torch
    from diffusers import StableDiffusionXLImg2ImgPipeline, EulerAncestralDiscreteScheduler
    torch.set_num_threads(1)
    pipe = StableDiffusionXLImg2ImgPipeline.from_pretrained(
        str(root / "sdxl"), local_files_only=True, variant="fp16", torch_dtype=torch.float16,
        use_safetensors=True, add_watermarker=False).to("cuda")
    config = pipe.scheduler.config
    pipe.set_progress_bar_config(disable=True)
    for key, fn in adapters.items():
        pipe.load_lora_weights(str(root), weight_name=fn, adapter_name=key,
                               local_files_only=True, use_safetensors=True)
    for dest, meta in jobs:
        weights = meta["job"]["weights"]
        if weights:
            pipe.enable_lora()
            pipe.set_adapters(list(weights), adapter_weights=list(weights.values()))
        else:
            pipe.disable_lora()
        pipe.scheduler = EulerAncestralDiscreteScheduler.from_config(config)
        g = torch.Generator(device="cpu").manual_seed(args.seed)
        t = time.perf_counter()
        params = dict(meta["params"], original_size=(h,w), target_size=(h,w))
        result = pipe(image=image.copy(), generator=g, **params).images[0]
        if result.size != (w,h) or max(high for _,high in result.getextrema()) < 10:
            raise RuntimeError("Unexpected output " + dest.name)
        meta["seconds"] = time.perf_counter() - t
        details = json.dumps(meta, indent=2)
        info = PngInfo()
        info.add_text("generation", details)
        result.save(dest, pnginfo=info)
        dest.with_suffix(".json").write_text(details, encoding="utf-8")
        print("done", dest.name, round(meta["seconds"], 2))

if __name__ == "__main__":
    main()

