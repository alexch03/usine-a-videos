"""La maquette 3D devient un film. Il faut ComfyUI (gratuit) allumé sur cet ordinateur, et une carte graphique de 16 Go. Rien d'autre à installer que Python.

   python film.py modeles                                          ce qu'il faut télécharger, et où le ranger
   python film.py photo  <image de la maquette> <photo.png> "ce qu'on doit voir" [--graine 11]
   python film.py film   <profondeur.mp4> <photo.png> <film.mp4> "ce qui se passe" --cle <numéro de l'image devenue photo> [--graine 21]
   python film.py finir  <film.mp4> <grand.mp4>                     deux fois plus grand, avec de vrais détails

   ComfyUI ailleurs que sur cet ordinateur : COMFYUI=http://adresse:8188"""
import json, mimetypes, os, sys, time, urllib.error, urllib.parse, urllib.request, uuid
from pathlib import Path
C = os.environ.get("COMFYUI", "http://127.0.0.1:8188").rstrip("/"); A = sys.argv[1:]; opt = lambda k, d: type(d)(A[A.index(k) + 1]) if k in A else d
HF = "https://huggingface.co/"; W22, W21, QE, QI, SV = [HF + x + "/resolve/main/" for x in ("Comfy-Org/Wan_2.2_ComfyUI_Repackaged", "Comfy-Org/Wan_2.1_ComfyUI_repackaged", "Comfy-Org/Qwen-Image-Edit_ComfyUI", "Comfy-Org/Qwen-Image_ComfyUI", "Comfy-Org/SeedVR2")]; S = "split_files/"
MODELES = {"photo": [("diffusion_models", QE + S + "diffusion_models/qwen_image_edit_2511_fp8mixed.safetensors"), ("text_encoders", QI + S + "text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors"), ("vae", QI + S + "vae/qwen_image_vae.safetensors"), ("loras", HF + "lightx2v/Qwen-Image-Edit-2511-Lightning/resolve/main/Qwen-Image-Edit-2511-Lightning-8steps-V1.0-bf16.safetensors")],
           "film": [("diffusion_models", W22 + S + "diffusion_models/wan2.2_fun_vace_high_noise_14B_fp8_scaled.safetensors"), ("diffusion_models", W22 + S + "diffusion_models/wan2.2_fun_vace_low_noise_14B_fp8_scaled.safetensors"), ("loras", HF + "lightx2v/Wan2.2-Distill-Loras/resolve/main/wan2.2_t2v_A14b_high_noise_lora_rank64_lightx2v_4step_1217.safetensors"), ("loras", HF + "lightx2v/Wan2.2-Distill-Loras/resolve/main/wan2.2_t2v_A14b_low_noise_lora_rank64_lightx2v_4step_1217.safetensors"), ("text_encoders", W21 + S + "text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors"), ("vae", W22 + S + "vae/wan_2.1_vae.safetensors")],
           "finir": [("diffusion_models", SV + "diffusion_models/seedvr2_3b_int8_convrot.safetensors"), ("vae", SV + "vae/seedvr2_ema_vae_fp16.safetensors")]}
nom = lambda etape, n: MODELES[etape][n][1].rsplit("/", 1)[1]
VITE = "comfy kitchen attention"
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
def sauve(images, ips): return {"v": N("CreateVideo", images=images, fps=float(ips)), "s": N("SaveVideo", video=["v", 0], filename_prefix="maquette/film", format="auto", codec="auto")}
def photo(image, texte, graine):
    e = dict(clip=["c", 0], vae=["v", 0], image1=["r", 0]); return {"m": N("UNETLoader", unet_name=nom("photo", 0), weight_dtype="default"), "l": N("LoraLoaderModelOnly", model=["m", 0], lora_name=nom("photo", 3), strength_model=1.0), "d": N("ModelSamplingAuraFlow", model=["l", 0], shift=3.1), "n": N("CFGNorm", model=["d", 0], strength=1.0),
        "c": N("CLIPLoader", clip_name=nom("photo", 1), type="qwen_image", device="default"), "v": N("VAELoader", vae_name=nom("photo", 2)), "i": N("LoadImage", image=image), "r": N("FluxKontextImageScale", image=["i", 0]), "p": N("TextEncodeQwenImageEditPlus", prompt=texte, **e), "x": N("TextEncodeQwenImageEditPlus", prompt="", **e), "z": N("VAEEncode", pixels=["r", 0], vae=["v", 0]),
        "k": N("KSampler", model=["n", 0], positive=["p", 0], negative=["x", 0], latent_image=["z", 0], seed=graine, steps=8, cfg=1.0, sampler_name="euler", scheduler="simple", denoise=1.0), "o": N("VAEDecode", samples=["k", 0], vae=["v", 0]), "s": N("SaveImage", images=["o", 0], filename_prefix="maquette/photo")}
def film(guide, image, texte, cle, graine, n=81, w=832, h=624):
    non = "blurry, low quality, jpeg artifacts, oversaturated, still image, grey flat shading, wireframe, 3d render, 3d placeholder shapes, plastic, toy, cartoon, subtitles, text, watermark, logo, deformed, extra limbs"
    g = {"5": N("CLIPLoader", clip_name=nom("film", 4), type="wan", device="default"), "6": N("VAELoader", vae_name=nom("film", 5)), "7": N("CLIPTextEncode", clip=["5", 0], text=texte), "8": N("CLIPTextEncode", clip=["5", 0], text=non), "9": N("LoadVideo", file=guide), "g": N("GetVideoComponents", video=["9", 0]), "i": N("LoadImage", image=image)}
    vite = VITE in demande("/object_info/ModelAttentionBackend").decode()          # un calcul plus rapide, dans les ComfyUI récents
    for q, (m, l) in (("h", (0, 2)), ("b", (1, 3))): g |= {q + "1": N("UNETLoader", unet_name=nom("film", m), weight_dtype="default"), q + "2": N("LoraLoaderModelOnly", model=[q + "1", 0], lora_name=nom("film", l), strength_model=1.0), q + "3": N("ModelSamplingSD3", model=[q + "2", 0], shift=5.0)} | ({q + "4": N("ModelAttentionBackend", model=[q + "2", 0], attention=VITE)} if vite else {})
    if vite: g["h3"]["inputs"]["model"], g["b3"]["inputs"]["model"] = ["h4", 0], ["b4", 0]
    # la photo prend la place de son image dans la profondeur : l'IA la garde telle quelle et peint les 80 autres autour
    bout = lambda a, b: N("ImageBatch", image1=[a, 0], image2=[b, 0]); masque = lambda v: N("SolidMask", value=v, width=w, height=h)
    g |= {"p": N("ImageScale", image=["i", 0], upscale_method="lanczos", width=w, height=h, crop="center"), "a": N("ImageFromBatch", image=["g", 0], batch_index=0, length=cle), "z": N("ImageFromBatch", image=["g", 0], batch_index=cle + 1, length=n - cle - 1), "e": bout("a", "p"), "f": bout("e", "z"),
          "m1": masque(1.0), "m0": masque(0.0), "n1": N("MaskToImage", mask=["m1", 0]), "n0": N("MaskToImage", mask=["m0", 0]), "ra": N("RepeatImageBatch", image=["n1", 0], amount=cle), "rz": N("RepeatImageBatch", image=["n1", 0], amount=n - cle - 1), "ma": bout("ra", "n0"), "mb": bout("ma", "rz"), "mm": N("ImageToMask", image=["mb", 0], channel="red"),
          "w": N("WanVaceToVideo", positive=["7", 0], negative=["8", 0], vae=["6", 0], width=w, height=h, length=n, batch_size=1, strength=1.0, control_video=["f", 0], control_masks=["mm", 0], reference_image=["i", 0])}
    k = dict(noise_seed=graine, steps=4, cfg=1.0, sampler_name="euler", scheduler="simple", positive=["w", 0], negative=["w", 1])
    return g | {"k1": N("KSamplerAdvanced", model=["h3", 0], add_noise="enable", latent_image=["w", 2], start_at_step=0, end_at_step=2, return_with_leftover_noise="enable", **k), "k2": N("KSamplerAdvanced", model=["b3", 0], add_noise="disable", latent_image=["k1", 0], start_at_step=2, end_at_step=10000, return_with_leftover_noise="disable", **k), "t": N("TrimVideoLatent", samples=["k2", 0], trim_amount=["w", 3]), "o": N("VAEDecode", samples=["t", 0], vae=["6", 0])} | sauve(["o", 0], 16)
def finir(f):
    t = dict(tile_size=512, overlap=64, temporal_size=64, temporal_overlap=8); return {"1": N("LoadVideo", file=f), "2": N("GetVideoComponents", video=["1", 0]), "3": N("ResizeImageMaskNode", **{"input": ["2", 0], "resize_type": "scale by multiplier", "resize_type.multiplier": 2.0, "scale_method": "lanczos"}), "4": N("SeedVR2Preprocess", resized_images=["3", 0]), "5": N("VAELoader", vae_name=nom("finir", 1)), "6": N("VAEEncodeTiled", pixels=["4", 0], vae=["5", 0], **t),
        "7": N("UNETLoader", unet_name=nom("finir", 0), weight_dtype="default"), "8": N("SeedVR2Conditioning", model=["7", 0], vae_conditioning=["6", 0]), "9": N("KSampler", model=["7", 0], positive=["8", 0], negative=["8", 1], latent_image=["6", 0], seed=7, steps=1, cfg=1.0, sampler_name="euler", scheduler="simple", denoise=1.0), "10": N("VAEDecodeTiled", samples=["9", 0], vae=["5", 0], **t), "11": N("SeedVR2PostProcessing", images=["10", 0], original_resized_images=["3", 0], color_correction_method="lab")} | sauve(["11", 0], 16)
if A[:1] == ["modeles"]: [print(f"\n{e} :\n" + "\n".join(f"  ComfyUI/models/{d}/   {u}" for d, u in L)) for e, L in MODELES.items()]
elif A[:1] == ["photo"] and len(A) > 3: fais(photo(envoie(A[1]), A[3], opt("--graine", 11)), A[2])
elif A[:1] == ["film"] and len(A) > 4: fais(film(envoie(A[1]), envoie(A[2]), A[4], opt("--cle", 40), opt("--graine", 21)), A[3])
elif A[:1] == ["finir"] and len(A) > 2: fais(finir(envoie(A[1])), A[2])
else: print(__doc__)
