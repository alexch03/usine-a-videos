"""La maquette 3D devient un film. Il faut ComfyUI (gratuit) allumé sur cet ordinateur, et une carte graphique de 16 Go. Rien d'autre à installer que Python.

   python film.py modeles                                          ce qu'il faut télécharger, et où le ranger
   python film.py photo  <image de la maquette> <photo.png> "ce qu'on doit voir" [--graine 11]           la mise en place exacte, en vraie matière
   python film.py vrai   <photo.png> <vraie.png> "la même scène, décrite comme une photo" [--part 0.45]  la lumière, la saleté, le désordre d'un vrai lieu
   python film.py film   <profondeur.mp4> <film.mp4> "ce qui se passe" --cle <n° d'image> <vraie.png> [--cle <n°> <autre.png>]… [--graine 21] [--force 0.8]
   python film.py finir  <film.mp4> <grand.mp4>                     un tiers plus grand (1408 × 1056) et plus net ; le son reste

   ComfyUI ailleurs que sur cet ordinateur : COMFYUI=http://adresse:8188"""
import json, mimetypes, os, sys, time, urllib.error, urllib.parse, urllib.request, uuid
from pathlib import Path
C = os.environ.get("COMFYUI", "http://127.0.0.1:8188").rstrip("/"); A = sys.argv[1:]; opt = lambda k, d: type(d)(A[A.index(k) + 1]) if k in A else d
HF = "https://huggingface.co/"; H3, ZI, QE, QI, SV = [HF + x + "/resolve/main/" for x in ("Comfy-Org/MiniMax-H3", "Comfy-Org/z_image_turbo", "Comfy-Org/Qwen-Image-Edit_ComfyUI", "Comfy-Org/Qwen-Image_ComfyUI", "Comfy-Org/SeedVR2")]; S = "split_files/"
MODELES = {"photo": [("diffusion_models", QE + S + "diffusion_models/qwen_image_edit_2511_fp8mixed.safetensors"), ("text_encoders", QI + S + "text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors"), ("vae", QI + S + "vae/qwen_image_vae.safetensors"), ("loras", HF + "lightx2v/Qwen-Image-Edit-2511-Lightning/resolve/main/Qwen-Image-Edit-2511-Lightning-8steps-V1.0-bf16.safetensors")],
           "vrai": [("diffusion_models", ZI + S + "diffusion_models/z_image_turbo_bf16.safetensors"), ("text_encoders", ZI + S + "text_encoders/qwen_3_4b.safetensors"), ("vae", ZI + S + "vae/ae.safetensors")],
           "film": [("diffusion_models", H3 + "diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors"), ("text_encoders", H3 + "text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors"), ("vae", H3 + "vae/minimax_h3_video_vae_int8_convrot.safetensors"), ("vae", H3 + "vae/minimax_h3_audio_vae_fp32.safetensors"), ("model_patches", H3 + "model_patches/minimax_h3_fun_controlnet_union_2.0_pruned_int8_convrot.safetensors"), ("loras", HF + "lightx2v/Minimax-h3-Turbo/resolve/main/minimax_h3_fl2v_turbo_8step_v1.1_768p_comfyui_bf16.safetensors")],
           "finir": [("diffusion_models", SV + "diffusion_models/seedvr2_3b_int8_convrot.safetensors"), ("vae", SV + "vae/seedvr2_ema_vae_fp16.safetensors")]}
nom = lambda etape, n: MODELES[etape][n][1].rsplit("/", 1)[1]
N = lambda genre, **i: {"class_type": genre, "inputs": i}
def demande(chemin, corps=None, genre="application/json"):
    try: return urllib.request.urlopen(urllib.request.Request(C + chemin, data=corps, headers={"Content-Type": genre} if corps else {}), timeout=600).read()
    except urllib.error.HTTPError as e: sys.exit("ComfyUI refuse : " + e.read().decode("utf-8", "replace")[:1500] + "\nIl manque sûrement un modèle : python film.py modeles")
    except urllib.error.URLError: sys.exit(f"ComfyUI ne répond pas sur {C}. Ouvrez-le, puis recommencez.")
def envoie(f):
    f, b = Path(f), uuid.uuid4().hex; n = f"{f.stem}-{b[:6]}{f.suffix}"; t = mimetypes.guess_type(n)[0] or "application/octet-stream"
    demande("/upload/image", f'--{b}\r\nContent-Disposition: form-data; name="image"; filename="{n}"\r\nContent-Type: {t}\r\n\r\n'.encode() + f.read_bytes() + f"\r\n--{b}--\r\n".encode(), f"multipart/form-data; boundary={b}"); return n
def fais(g, sortie):
    t = time.time(); q = json.loads(demande("/prompt", json.dumps({"prompt": g}).encode()))["prompt_id"]; print("en cours…", flush=True)
    while True:
        h = json.loads(demande(f"/history/{q}")).get(q)
        if h and h["status"].get("status_str") == "error": sys.exit("raté : " + next((m[1].get("exception_message", "") for m in h["status"]["messages"] if m[0] == "execution_error"), "")[:800])
        if h and h["status"].get("completed"): break
        time.sleep(2)
    x = next(x for o in h["outputs"].values() for v in o.values() if isinstance(v, list) for x in v if isinstance(x, dict) and x.get("type") == "output"); Path(sortie).write_bytes(demande("/view?" + urllib.parse.urlencode({k: x[k] for k in ("filename", "subfolder", "type")}))); print(sortie, round(time.time() - t), "s")
def sauve(images, ips, son): return {"v": N("CreateVideo", images=images, fps=ips, audio=son), "s": N("SaveVideo", video=["v", 0], filename_prefix="maquette/film", format="auto", codec="auto")}
def photo(image, texte, graine):
    e = dict(clip=["c", 0], vae=["v", 0], image1=["r", 0]); return {"m": N("UNETLoader", unet_name=nom("photo", 0), weight_dtype="default"), "l": N("LoraLoaderModelOnly", model=["m", 0], lora_name=nom("photo", 3), strength_model=1.0), "d": N("ModelSamplingAuraFlow", model=["l", 0], shift=3.1), "n": N("CFGNorm", model=["d", 0], strength=1.0),
        "c": N("CLIPLoader", clip_name=nom("photo", 1), type="qwen_image", device="default"), "v": N("VAELoader", vae_name=nom("photo", 2)), "i": N("LoadImage", image=image), "r": N("FluxKontextImageScale", image=["i", 0]), "p": N("TextEncodeQwenImageEditPlus", prompt=texte, **e), "x": N("TextEncodeQwenImageEditPlus", prompt="", **e), "z": N("VAEEncode", pixels=["r", 0], vae=["v", 0]),
        "k": N("KSampler", model=["n", 0], positive=["p", 0], negative=["x", 0], latent_image=["z", 0], seed=graine, steps=8, cfg=1.0, sampler_name="euler", scheduler="simple", denoise=1.0), "o": N("VAEDecode", samples=["k", 0], vae=["v", 0]), "s": N("SaveImage", images=["o", 0], filename_prefix="maquette/photo")}
def vrai(image, texte, part, graine, w=1344, h=1008):          # au-delà de 0.5, l'IA change le décor et ajoute des meubles que la maquette n'a pas
    return {"u": N("UNETLoader", unet_name=nom("vrai", 0), weight_dtype="default"), "d": N("ModelSamplingAuraFlow", model=["u", 0], shift=3.0), "c": N("CLIPLoader", clip_name=nom("vrai", 1), type="lumina2", device="default"), "v": N("VAELoader", vae_name=nom("vrai", 2)), "i": N("LoadImage", image=image), "r": N("ImageScale", image=["i", 0], upscale_method="lanczos", width=w, height=h, crop="center"), "e": N("VAEEncode", pixels=["r", 0], vae=["v", 0]),
        "p": N("CLIPTextEncode", clip=["c", 0], text=texte), "x": N("ConditioningZeroOut", conditioning=["p", 0]), "k": N("KSampler", model=["d", 0], positive=["p", 0], negative=["x", 0], latent_image=["e", 0], seed=graine, steps=10, cfg=1.0, sampler_name="euler", scheduler="simple", denoise=part), "o": N("VAEDecode", samples=["k", 0], vae=["v", 0]), "s": N("SaveImage", images=["o", 0], filename_prefix="maquette/vraie")}
def film(guide, cles, texte, graine, force, n=124, w=1024, h=768):          # n : 124 images, 5 secondes à 24 par seconde (ce modèle compte par 17 : 107, 124, 141…)
    g = {"u": N("UNETLoader", unet_name=nom("film", 0), weight_dtype="default"), "l": N("LoraLoaderModelOnly", model=["u", 0], lora_name=nom("film", 5), strength_model=1.0), "c": N("CLIPLoader", clip_name=nom("film", 1), type="minimax", device="default"), "vv": N("VAELoader", vae_name=nom("film", 2)), "av": N("VAELoader", vae_name=nom("film", 3)),
         "lv": N("LoadVideo", file=guide), "gv": N("GetVideoComponents", video=["lv", 0]), "mp": N("ModelPatchLoader", name=nom("film", 4)), "cn": N("MiniMaxH3FunControlNetApply", model=["l", 0], model_patch=["mp", 0], vae=["vv", 0], strength=force, start_percent=0.0, end_percent=0.8, control_video=["gv", 0]), "p": N("MiniMaxH3ImageToVideo", clip=["c", 0], vae=["vv", 0], prompt=texte, width=w, height=h, length=n)}
    p = ["p", 0]
    for k, (i, f) in enumerate(cles): g |= {f"i{k}": N("LoadImage", image=f), f"a{k}": N("MiniMaxH3AddGuide", positive=p, latent=["p", 1], frame_idx=i, vae=["vv", 0], image=[f"i{k}", 0])}; p = [f"a{k}", 0]          # chaque photo prend la place de son image ; l'IA peint les autres autour
    return g | {"no": N("RandomNoise", noise_seed=graine), "bg": N("BasicGuider", model=["cn", 0], conditioning=p), "ks": N("KSamplerSelect", sampler_name="res_multistep"), "si": N("BasicScheduler", model=["cn", 0], scheduler="simple", steps=8, denoise=1.0), "sa": N("SamplerCustomAdvanced", noise=["no", 0], guider=["bg", 0], sampler=["ks", 0], sigmas=["si", 0], latent_image=["p", 1]),
        "dv": N("VAEDecodeTiled", samples=["sa", 0], vae=["vv", 0], tile_size=512, overlap=64, temporal_size=32, temporal_overlap=8), "da": N("VAEDecodeAudio", samples=["sa", 0], vae=["av", 0])} | sauve(["dv", 0], 24.0, ["da", 0])
def finir(f):
    t = dict(tile_size=512, overlap=64, temporal_size=64, temporal_overlap=8); return {"1": N("LoadVideo", file=f), "2": N("GetVideoComponents", video=["1", 0]), "3": N("ResizeImageMaskNode", **{"input": ["2", 0], "resize_type": "scale by multiplier", "resize_type.multiplier": 1.375, "scale_method": "lanczos"}), "4": N("SeedVR2Preprocess", resized_images=["3", 0]), "5": N("VAELoader", vae_name=nom("finir", 1)), "6": N("VAEEncodeTiled", pixels=["4", 0], vae=["5", 0], **t),
        "7": N("UNETLoader", unet_name=nom("finir", 0), weight_dtype="default"), "8": N("SeedVR2Conditioning", model=["7", 0], vae_conditioning=["6", 0]), "9": N("KSampler", model=["7", 0], positive=["8", 0], negative=["8", 1], latent_image=["6", 0], seed=7, steps=1, cfg=1.0, sampler_name="euler", scheduler="simple", denoise=1.0), "10": N("VAEDecodeTiled", samples=["9", 0], vae=["5", 0], **t), "11": N("SeedVR2PostProcessing", images=["10", 0], original_resized_images=["3", 0], color_correction_method="lab")} | sauve(["11", 0], ["2", 2], ["2", 1])
if A[:1] == ["modeles"]: [print(f"\n{e} :\n" + "\n".join(f"  ComfyUI/models/{d}/   {u}" for d, u in L)) for e, L in MODELES.items()]
elif A[:1] == ["photo"] and len(A) > 3: fais(photo(envoie(A[1]), A[3], opt("--graine", 11)), A[2])
elif A[:1] == ["vrai"] and len(A) > 3: fais(vrai(envoie(A[1]), A[3], opt("--part", 0.45), opt("--graine", 5)), A[2])
elif A[:1] == ["film"] and len(A) > 3 and "--cle" in A: fais(film(envoie(A[1]), [(int(A[i + 1]), envoie(A[i + 2])) for i, a in enumerate(A) if a == "--cle"], A[3], opt("--graine", 21), opt("--force", 0.8)), A[2])
elif A[:1] == ["finir"] and len(A) > 2: fais(finir(envoie(A[1])), A[2])
else: print(__doc__)
