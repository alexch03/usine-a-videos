"""La maquette 3D devient un film. Il faut ComfyUI (gratuit) allumé sur cet ordinateur, et une carte graphique de 16 Go. Rien d'autre à installer que Python.

   python film.py modeles                                          ce qu'il faut télécharger, et où le ranger
   python film.py photo  <image de la maquette> <photo.png> "ce qu'on doit voir" [--graine 11]           la mise en place exacte, en vraie matière
   python film.py vrai   <photo.png> <vraie.png> "la même scène, décrite comme une photo" [--part 0.45]  la lumière, la saleté, le désordre d'un vrai lieu
   python film.py film   <profondeur.mp4> <film.mp4> "ce qui se passe" --modele <vraie.png> --image <son n°> [--cle 0 <mur.jpg> --cle 123 <mur.jpg>] [--graine 21] [--force 0.9]
   python film.py finir  <film.mp4> <grand.mp4>                     presque deux fois plus grand (1408 × 1056) et plus net

   ComfyUI ailleurs que sur cet ordinateur : COMFYUI=http://adresse:8188"""
import json, mimetypes, os, sys, time, urllib.error, urllib.parse, urllib.request, uuid
from pathlib import Path
C = os.environ.get("COMFYUI", "http://127.0.0.1:8188").rstrip("/"); A = sys.argv[1:]; opt = lambda k, d: type(d)(A[A.index(k) + 1]) if k in A else d
HF = "https://huggingface.co/"; W22, W21, ZI, QE, QI, SV = [HF + x + "/resolve/main/" for x in ("Comfy-Org/Wan_2.2_ComfyUI_Repackaged", "Comfy-Org/Wan_2.1_ComfyUI_repackaged", "Comfy-Org/z_image_turbo", "Comfy-Org/Qwen-Image-Edit_ComfyUI", "Comfy-Org/Qwen-Image_ComfyUI", "Comfy-Org/SeedVR2")]; S = "split_files/"
MODELES = {"photo": [("diffusion_models", QE + S + "diffusion_models/qwen_image_edit_2511_fp8mixed.safetensors"), ("text_encoders", QI + S + "text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors"), ("vae", QI + S + "vae/qwen_image_vae.safetensors"), ("loras", HF + "lightx2v/Qwen-Image-Edit-2511-Lightning/resolve/main/Qwen-Image-Edit-2511-Lightning-8steps-V1.0-bf16.safetensors")],
           "vrai": [("diffusion_models", ZI + S + "diffusion_models/z_image_turbo_bf16.safetensors"), ("text_encoders", ZI + S + "text_encoders/qwen_3_4b.safetensors"), ("vae", ZI + S + "vae/ae.safetensors")],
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
def sauve(images, ips): return {"v": N("CreateVideo", images=images, fps=ips), "s": N("SaveVideo", video=["v", 0], filename_prefix="maquette/film", format="auto", codec="auto")}
def photo(image, texte, graine):
    e = dict(clip=["c", 0], vae=["v", 0], image1=["r", 0]); return {"m": N("UNETLoader", unet_name=nom("photo", 0), weight_dtype="default"), "l": N("LoraLoaderModelOnly", model=["m", 0], lora_name=nom("photo", 3), strength_model=1.0), "d": N("ModelSamplingAuraFlow", model=["l", 0], shift=3.1), "n": N("CFGNorm", model=["d", 0], strength=1.0),
        "c": N("CLIPLoader", clip_name=nom("photo", 1), type="qwen_image", device="default"), "v": N("VAELoader", vae_name=nom("photo", 2)), "i": N("LoadImage", image=image), "r": N("FluxKontextImageScale", image=["i", 0]), "p": N("TextEncodeQwenImageEditPlus", prompt=texte, **e), "x": N("TextEncodeQwenImageEditPlus", prompt="", **e), "z": N("VAEEncode", pixels=["r", 0], vae=["v", 0]),
        "k": N("KSampler", model=["n", 0], positive=["p", 0], negative=["x", 0], latent_image=["z", 0], seed=graine, steps=8, cfg=1.0, sampler_name="euler", scheduler="simple", denoise=1.0), "o": N("VAEDecode", samples=["k", 0], vae=["v", 0]), "s": N("SaveImage", images=["o", 0], filename_prefix="maquette/photo")}
def vrai(image, texte, part, graine, w=1344, h=1008):          # au-delà de 0.5, l'IA change le décor et ajoute des meubles que la maquette n'a pas
    return {"u": N("UNETLoader", unet_name=nom("vrai", 0), weight_dtype="default"), "d": N("ModelSamplingAuraFlow", model=["u", 0], shift=3.0), "c": N("CLIPLoader", clip_name=nom("vrai", 1), type="lumina2", device="default"), "v": N("VAELoader", vae_name=nom("vrai", 2)), "i": N("LoadImage", image=image), "r": N("ImageScale", image=["i", 0], upscale_method="lanczos", width=w, height=h, crop="center"), "e": N("VAEEncode", pixels=["r", 0], vae=["v", 0]),
        "p": N("CLIPTextEncode", clip=["c", 0], text=texte), "x": N("ConditioningZeroOut", conditioning=["p", 0]), "k": N("KSampler", model=["d", 0], positive=["p", 0], negative=["x", 0], latent_image=["e", 0], seed=graine, steps=10, cfg=1.0, sampler_name="euler", scheduler="simple", denoise=part), "o": N("VAEDecode", samples=["k", 0], vae=["v", 0]), "s": N("SaveImage", images=["o", 0], filename_prefix="maquette/vraie")}
def film(guide, modele, image, cles, texte, graine, force=0.9, n=124, w=832, h=624):          # la profondeur est adoucie (ImageBlur) : nette, l'IA suit le bord des formes de la maquette, et un trait traverse la crinière du lion. n : les images de la maquette, 24 par seconde. Wan compte 4 par 4, plus une : on lui en donne 125, la dernière est jetée
    non = "blurry, low quality, jpeg artifacts, oversaturated, still image, grey flat shading, wireframe, 3d render, 3d placeholder shapes, plastic, toy, cartoon, subtitles, text, watermark, logo, deformed, extra limbs"
    m = (n + 2) // 4 * 4 + 1; g = {"5": N("CLIPLoader", clip_name=nom("film", 4), type="wan", device="default"), "6": N("VAELoader", vae_name=nom("film", 5)), "7": N("CLIPTextEncode", clip=["5", 0], text=texte), "8": N("CLIPTextEncode", clip=["5", 0], text=non), "9": N("LoadVideo", file=guide), "gv": N("GetVideoComponents", video=["9", 0]), "g0": N("ImageScale", image=["gv", 0], upscale_method="bilinear", width=w, height=h, crop="disabled"), "g": N("ImageBlur", image=["g0", 0], blur_radius=17, sigma=5.7),
         "m1": N("SolidMask", value=1.0, width=w, height=h), "m0": N("SolidMask", value=0.0, width=w, height=h), "n1": N("MaskToImage", mask=["m1", 0]), "n0": N("MaskToImage", mask=["m0", 0])}
    vite = VITE in demande("/object_info/ModelAttentionBackend").decode()          # un calcul plus rapide, dans les ComfyUI récents
    for q, (p, l) in (("h", (0, 2)), ("b", (1, 3))): g |= {q + "1": N("UNETLoader", unet_name=nom("film", p), weight_dtype="default"), q + "2": N("LoraLoaderModelOnly", model=[q + "1", 0], lora_name=nom("film", l), strength_model=1.0), q + "4": N("ModelAttentionBackend", model=[q + "2", 0], attention=VITE), q + "3": N("ModelSamplingSD3", model=[q + ("4" if vite else "2"), 0], shift=5.0)}
    if not vite: del g["h4"], g["b4"]
    # --cle : cette image-là prend sa place exacte dans le film (le mur du début et de la fin). La photo de la scène, elle, sert de modèle : posée telle quelle, ce qu'elle a inventé apparaît puis disparaît d'un coup
    bouts, u = [], 0
    for k, (i, f) in enumerate(sorted(cles)):
        g |= {f"i{k}": N("LoadImage", image=f), f"p{k}": N("ImageScale", image=[f"i{k}", 0], upscale_method="lanczos", width=w, height=h, crop="center")}
        if i > u: g |= {f"a{k}": N("ImageFromBatch", image=["g", 0], batch_index=u, length=i - u), f"r{k}": N("RepeatImageBatch", image=["n1", 0], amount=i - u)}; bouts.append((f"a{k}", f"r{k}"))
        bouts.append((f"p{k}", "n0")); u = i + 1
    if u < n: g |= {"az": N("ImageFromBatch", image=["g", 0], batch_index=u, length=n - u), "rz": N("RepeatImageBatch", image=["n1", 0], amount=n - u)}; bouts.append(("az", "rz"))
    fin = "az2" if u < n else bouts[-1][0]
    if u < n: g["az2"] = N("ImageFromBatch", image=["g", 0], batch_index=n - 1, length=1)
    bouts += [(fin, "n1" if u < n else "n0")] * (m - n); d = [bouts[0][0], bouts[0][1]]
    for k, (x, y) in enumerate(bouts[1:]): g |= {f"e{k}": N("ImageBatch", image1=[d[0], 0], image2=[x, 0]), f"f{k}": N("ImageBatch", image1=[d[1], 0], image2=[y, 0])}; d = [f"e{k}", f"f{k}"]
    g |= {"pm": N("LoadImage", image=modele), "pt": N("ImageScale", image=["pm", 0], upscale_method="lanczos", width=w, height=h, crop="center")}
    g |= {"mm": N("ImageToMask", image=[d[1], 0], channel="red"), "w": N("WanVaceToVideo", positive=["7", 0], negative=["8", 0], vae=["6", 0], width=w, height=h, length=m, batch_size=1, strength=force, control_video=[d[0], 0], control_masks=["mm", 0], reference_image=["pm", 0])}
    k = dict(noise_seed=graine, steps=4, cfg=1.0, sampler_name="euler", scheduler="simple", positive=["w", 0], negative=["w", 1])
    return g | {"k1": N("KSamplerAdvanced", model=["h3", 0], add_noise="enable", latent_image=["w", 2], start_at_step=0, end_at_step=2, return_with_leftover_noise="enable", **k), "k2": N("KSamplerAdvanced", model=["b3", 0], add_noise="disable", latent_image=["k1", 0], start_at_step=2, end_at_step=10000, return_with_leftover_noise="disable", **k), "t": N("TrimVideoLatent", samples=["k2", 0], trim_amount=["w", 3]),
        "o": N("VAEDecode", samples=["t", 0], vae=["6", 0]), "oz": N("ImageFromBatch", image=["o", 0], batch_index=0, length=n),
        "ct": N("ColorTransfer", **{"image_target": ["oz", 0], "image_ref": ["pt", 0], "method": "reinhard_lab", "source_stats": "target_frame", "source_stats.target_index": image, "strength": 1.0})} | sauve(["ct", 0], 24.0)          # Wan tire vers le rouge : les couleurs de la photo sont rendues à tout le film
def finir(f):
    t = dict(tile_size=512, overlap=64, temporal_size=64, temporal_overlap=8); return {"1": N("LoadVideo", file=f), "2": N("GetVideoComponents", video=["1", 0]), "3": N("ResizeImageMaskNode", **{"input": ["2", 0], "resize_type": "scale by multiplier", "resize_type.multiplier": 1.7, "scale_method": "lanczos"}), "4": N("SeedVR2Preprocess", resized_images=["3", 0]), "5": N("VAELoader", vae_name=nom("finir", 1)), "6": N("VAEEncodeTiled", pixels=["4", 0], vae=["5", 0], **t),
        "7": N("UNETLoader", unet_name=nom("finir", 0), weight_dtype="default"), "8": N("SeedVR2Conditioning", model=["7", 0], vae_conditioning=["6", 0]), "9": N("KSampler", model=["7", 0], positive=["8", 0], negative=["8", 1], latent_image=["6", 0], seed=7, steps=1, cfg=1.0, sampler_name="euler", scheduler="simple", denoise=1.0), "10": N("VAEDecodeTiled", samples=["9", 0], vae=["5", 0], **t), "11": N("SeedVR2PostProcessing", images=["10", 0], original_resized_images=["3", 0], color_correction_method="lab")} | sauve(["11", 0], ["2", 2])
if A[:1] == ["modeles"]: [print(f"\n{e} :\n" + "\n".join(f"  ComfyUI/models/{d}/   {u}" for d, u in L)) for e, L in MODELES.items()]
elif A[:1] == ["photo"] and len(A) > 3: fais(photo(envoie(A[1]), A[3], opt("--graine", 11)), A[2])
elif A[:1] == ["vrai"] and len(A) > 3: fais(vrai(envoie(A[1]), A[3], opt("--part", 0.45), opt("--graine", 5)), A[2])
elif A[:1] == ["film"] and len(A) > 3 and "--modele" in A: fais(film(envoie(A[1]), envoie(opt("--modele", "")), opt("--image", 62), [(int(A[i + 1]), envoie(A[i + 2])) for i, a in enumerate(A) if a == "--cle"], A[3], opt("--graine", 21), opt("--force", 0.9)), A[2])
elif A[:1] == ["finir"] and len(A) > 2: fais(finir(envoie(A[1])), A[2])
else: print(__doc__)
