"""Genera imágenes editoriales locales usando ComfyUI (Flux.2 Klein 4B) y las guarda como JPG optimizados.

Uso:
    python generar_imagen_comfy.py --cluster-ingles
    python generar_imagen_comfy.py --prompt "..." --out public/editorial-images/mi-imagen.jpg
"""
import argparse
import io
import json
import random
import time
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image

COMFY_URL = "http://127.0.0.1:8188"
STYLE_PREFIX = (
    "Rich editorial illustration and cinematic photography, vibrant natural colors, "
    "unmistakable British and English-speaking cultural atmosphere, warm golden hour lighting, "
    "high detail, magazine cover composition, completely free of any text, signs, letters, or typography. "
)

INGLES_IMAGES = [
    (
        "public/editorial-images/ingles/aprender-ingles-leyendo.jpg",
        "Iconic London Thames riverside view at golden sunrise with Big Ben and Westminster Palace silhouettes "
        "across the water, a cozy foreground stone terrace table with a steaming porcelain teacup, spectacles, "
        "and a closed leather-bound journal with plain embossed cover, shallow depth of field, no signs or text."
    ),
    (
        "public/editorial-images/ingles/libros-por-niveles.jpg",
        "Architectural editorial photograph of Oxford's iconic Radcliffe Camera dome and honey-colored stone college "
        "courtyard in crisp golden morning light, wide sunlit stone steps ascending toward a grand arched wooden doorway "
        "framed by ivy and autumn leaves, clean foreground, high-end travel magazine photography, no books, no text, no signs."
    ),
    (
        "public/editorial-images/ingles/lecturas-faciles-principiantes.jpg",
        "Charming bright Notting Hill London pastel townhouse street view from a sunlit windowsill breakfast table, "
        "a ceramic teapot with Earl Grey tea, fresh scones on a plate, eucalyptus sprigs, and a closed pastel "
        "hardcover book with a silk ribbon bookmark, soft airy morning light, no signs or text."
    ),
    (
        "public/editorial-images/ingles/libros-nivel-b1-b2.jpg",
        "Atmospheric rainy evening on a historic cobblestone London street with Victorian wrought-iron streetlamps "
        "glowing in the mist, warm golden light spilling from Georgian bay windows, and a classic red double-decker "
        "bus silhouette softly blurred in the distance, cinematic mood, no readable signs or lettering."
    ),
    (
        "public/editorial-images/ingles/cuentos-traduccion-vocabulario.jpg",
        "Vibrant editorial gouache and ink illustration blending iconic London and New York landmarks—Big Ben, "
        "red double-decker bus, Brooklyn Bridge, yellow cab—framing two open books side by side with golden "
        "bookmarks and autumn leaves on warm cream paper."
    ),
    (
        "public/editorial-images/ingles/mejorar-reading-ingles.jpg",
        "Sunlit historic Cambridge college courtyard with manicured green lawn, honey-colored stone arches, "
        "a classic vintage bicycle with a woven basket holding books, and an open study notebook with glasses "
        "on a wooden bench in golden afternoon light."
    ),
]

INGLES_INTERIORES = [
    ("public/editorial-images/ingles/int-pilar-1.jpg", "Golden hour view of Tower Bridge over the River Thames in London, warm amber reflections on calm water, classic sailboats, atmospheric editorial photography, no text or signs."),
    ("public/editorial-images/ingles/int-pilar-2.jpg", "Sunlit wooden bench beneath golden autumn trees in Hyde Park London, a warm wool scarf, porcelain coffee cup, and a closed leather notebook resting beside fallen leaves, peaceful reading mood, no text."),
    ("public/editorial-images/ingles/int-niveles-1.jpg", "Grand circular reading room inspired by the British Museum library with domed ceiling, soft natural light, curved oak desks and warm brass reading lamps, architectural photography, no text."),
    ("public/editorial-images/ingles/int-niveles-2.jpg", "Picturesque Cotswolds honey-stone cottage garden in England with climbing roses, stone pathway, and a rustic wooden garden table with tea service in morning light, no text."),
    ("public/editorial-images/ingles/int-faciles-1.jpg", "Quiet morning punt boat gliding along the River Cam behind historic Cambridge stone bridges and willow trees in soft golden mist, serene English pastoral scene, no text."),
    ("public/editorial-images/ingles/int-faciles-2.jpg", "Minimalist sunlit breakfast nook by a Georgian sash window overlooking a leafy London square, ceramic mug of tea, croissant, and tortoiseshell glasses on pale oak, no text."),
    ("public/editorial-images/ingles/int-b1b2-1.jpg", "Dramatic view of Edinburgh Old Town stone rooftops and historic spire in misty twilight, warm glowing windows, atmospheric British literary mystery mood, no text or signs."),
    ("public/editorial-images/ingles/int-b1b2-2.jpg", "Cozy classic armchair beside a crackling stone fireplace in an English country house library, tartan throw blanket, warm lamp light, rain on windowpanes outside, no text."),
    ("public/editorial-images/ingles/int-vocab-1.jpg", "Sunlit Central Park New York stone bridge and autumn trees reflected in calm lake water with classic Manhattan skyline silhouettes softly glowing in the distance, editorial illustration, no text."),
    ("public/editorial-images/ingles/int-vocab-2.jpg", "Flat-lay on warm cream linen of an open blank cream sketchbook, brass fountain pen, pressed oak leaf, and vintage brass compass in soft morning light, completely blank pages, no text."),
    ("public/editorial-images/ingles/int-reading-1.jpg", "Historic ivy-covered red-brick New England university library courtyard in crisp autumn sunlight, stone walkway and warm afternoon shadows, serene academic atmosphere, no text."),
    ("public/editorial-images/ingles/int-reading-2.jpg", "Dramatic white chalk cliffs of Dover meeting the deep teal English Channel under golden-hour clouds, wild coastal grass in foreground, cinematic landscape photography, no text."),
]


def build_workflow(prompt: str, width: int, height: int, seed: int, steps: int = 4) -> dict:
    return {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "flux-2-klein-4b-fp8.safetensors", "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_4b.safetensors", "type": "flux2", "device": "default"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "flux2-vae.safetensors"}},
        "4": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["2", 0]}},
        "5": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["4", 0]}},
        "6": {"class_type": "EmptyFlux2LatentImage", "inputs": {"width": width, "height": height, "batch_size": 1}},
        "7": {"class_type": "RandomNoise", "inputs": {"noise_seed": seed}},
        "8": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler"}},
        "9": {"class_type": "Flux2Scheduler", "inputs": {"steps": steps, "width": width, "height": height}},
        "10": {"class_type": "CFGGuider", "inputs": {"cfg": 1.0, "model": ["1", 0], "positive": ["4", 0], "negative": ["5", 0]}},
        "11": {
            "class_type": "SamplerCustomAdvanced",
            "inputs": {"noise": ["7", 0], "guider": ["10", 0], "sampler": ["8", 0], "sigmas": ["9", 0], "latent_image": ["6", 0]},
        },
        "12": {"class_type": "VAEDecode", "inputs": {"samples": ["11", 0], "vae": ["3", 0]}},
        "13": {"class_type": "SaveImage", "inputs": {"filename_prefix": "biblioteca_editorial", "images": ["12", 0]}},
    }


def queue_and_wait(workflow: dict, timeout_s: int = 180) -> bytes:
    payload = json.dumps({"prompt": workflow}).encode("utf-8")
    req = urllib.request.Request(f"{COMFY_URL}/prompt", data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        prompt_id = json.loads(resp.read())["prompt_id"]

    deadline = time.time() + timeout_s
    while time.time() < deadline:
        with urllib.request.urlopen(f"{COMFY_URL}/history/{prompt_id}", timeout=10) as resp:
            history = json.loads(resp.read())
        if prompt_id in history:
            entry = history[prompt_id]
            if entry.get("status", {}).get("status_str") == "error":
                raise RuntimeError(f"ComfyUI error: {entry['status']}")
            outputs = entry.get("outputs", {})
            for node_out in outputs.values():
                images = node_out.get("images") or []
                if images:
                    img = images[0]
                    qs = urllib.parse.urlencode({"filename": img["filename"], "subfolder": img.get("subfolder", ""), "type": img.get("type", "output")})
                    with urllib.request.urlopen(f"{COMFY_URL}/view?{qs}", timeout=15) as r:
                        return r.read()
        time.sleep(0.8)
    raise TimeoutError(f"ComfyUI tardó más de {timeout_s}s para {prompt_id}")


def generate(prompt: str, out_path: Path, width: int = 1200, height: int = 800, seed: int | None = None, steps: int = 8):
    seed = seed if seed is not None else random.randint(1, 2**31 - 1)
    raw = queue_and_wait(build_workflow(STYLE_PREFIX + prompt, width, height, seed, steps=steps))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    im.save(out_path, format="JPEG", quality=88, optimize=True)
    print(f"OK {out_path} ({im.size[0]}x{im.size[1]}, {out_path.stat().st_size // 1024} KB)")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cluster-ingles", action="store_true")
    parser.add_argument("--ingles-interiores", action="store_true")
    parser.add_argument("--only", type=str, help="Lista separada por comas de subcadenas de archivo")
    parser.add_argument("--prompt", type=str)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--width", type=int, default=1200)
    parser.add_argument("--height", type=int, default=800)
    args = parser.parse_args()

    if args.cluster_ingles or args.ingles_interiores:
        source = INGLES_INTERIORES if args.ingles_interiores else INGLES_IMAGES
        filters = [s.strip() for s in args.only.split(",")] if args.only else None
        for rel, prompt in source:
            if filters and not any(f in rel for f in filters):
                continue
            generate(prompt, Path(rel), width=args.width, height=args.height, steps=4)
    elif args.prompt and args.out:
        generate(args.prompt, args.out, width=args.width, height=args.height)
    else:
        parser.error("Usa --cluster-ingles o --prompt + --out")


if __name__ == "__main__":
    main()
