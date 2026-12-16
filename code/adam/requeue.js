// Requeue remaining Adam & Eve Wan clips after ComfyUI restart (Dec 15 night).
// Run in a built-in browser tab at http://127.0.0.1:8188 . Core clips first, b-clips last
// (if time is short, skip the b-clips: adam_edit.py slows the single clip instead).
(async () => {
  const M = await fetch('https://raw.githubusercontent.com/angacebiz-dev/gnf-media/main/code/adam/motion.json').then(r => r.json());
  const AMOT = {}; for (const [k, v] of M) { AMOT[k] = v; AMOT[k + 'b'] = v; }
  AMOT.a51b = AMOT.a01;
  AMOT.a29r = 'the two penguins stand side by side looking at the glowing fruit, the male penguin looks at her and does nothing, the serpent watches quietly from the branch above, no other characters enter the frame, nothing passes in front of the camera, camera holds steady';
  AMOT.a29br = AMOT.a29r;
  const NEG = 'blurry, low quality, distorted, deformed, morphing, melting, extra limbs, extra heads, bad anatomy, flicker, jittery motion, static frame, text, watermark, subtitles, ugly, changing character design, extra characters, humans, people';
  async function q(out, file, seed, len, motionKey) {
    const b = await fetch('/view?filename=' + encodeURIComponent(file) + '&subfolder=gnf_adam&type=output').then(r => r.blob());
    const fd = new FormData(); fd.append('image', new File([b], out + '_start.png', { type: 'image/png' })); fd.append('subfolder', 'adam'); fd.append('overwrite', 'true');
    const up = await fetch('/upload/image', { method: 'POST', body: fd }).then(r => r.json());
    const g = {
      "1": { class_type: "UNETLoader", inputs: { unet_name: "wan2.2_ti2v_5B_fp16.safetensors", weight_dtype: "default" } },
      "2": { class_type: "ModelSamplingSD3", inputs: { model: ["1", 0], shift: 8 } },
      "3": { class_type: "CLIPLoader", inputs: { clip_name: "umt5_xxl_fp8_e4m3fn_scaled.safetensors", type: "wan" } },
      "4": { class_type: "VAELoader", inputs: { vae_name: "wan2.2_vae.safetensors" } },
      "5": { class_type: "CLIPTextEncode", inputs: { clip: ["3", 0], text: AMOT[motionKey || out] } },
      "6": { class_type: "CLIPTextEncode", inputs: { clip: ["3", 0], text: NEG } },
      "7": { class_type: "LoadImage", inputs: { image: up.subfolder + '/' + up.name } },
      "8": { class_type: "Wan22ImageToVideoLatent", inputs: { vae: ["4", 0], start_image: ["7", 0], width: 1280, height: 704, length: len, batch_size: 1 } },
      "9": { class_type: "KSampler", inputs: { model: ["2", 0], positive: ["5", 0], negative: ["6", 0], latent_image: ["8", 0], seed, steps: 20, cfg: 5, sampler_name: "uni_pc", scheduler: "simple", denoise: 1 } },
      "10": { class_type: "VAEDecodeTiled", inputs: { samples: ["9", 0], vae: ["4", 0], tile_size: 512, overlap: 64, temporal_size: 32, temporal_overlap: 8 } },
      "11": { class_type: "SaveWEBM", inputs: { images: ["10", 0], filename_prefix: "gnf_adam_vid/" + out, codec: "vp9", fps: 24, crf: 24 } }
    };
    const r = await fetch('/prompt', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ prompt: g }) }).then(r => r.json());
    return out + ':' + (r.prompt_id ? 'ok' : JSON.stringify(r).slice(0, 120));
  }
  const L = [
    ['a29r', 'a29_00001_.png', 2929, 121], ['a36', 'r_a36_00001_.png', 36, 121], ['a37', 'a37_00001_.png', 37, 97],
    ['a38', 'a38_00001_.png', 38, 121], ['a39', 'a39_00001_.png', 39, 121], ['a40', 'a40_00001_.png', 40, 121],
    ['a41', 'a41_00001_.png', 41, 121], ['a42', 'a42_00001_.png', 42, 121], ['a43', 'a43_00002_.png', 43, 121],
    ['a44', 'a44_00001_.png', 44, 121], ['a45', 'a45_00002_.png', 45, 121], ['a46', 'a46_00001_.png', 46, 121],
    ['a47', 'a47_00001_.png', 47, 121], ['a48', 'a48_00001_.png', 48, 121], ['a49', 'r_a49_00002_.png', 49, 121],
    ['a50', 'a50_00001_.png', 50, 121], ['a51', 'a52_00002_.png', 51, 121], ['a52', 'a52_00001_.png', 52, 121],
    ['a53', 'a53_00001_.png', 53, 121],
    // b-clips (optional)
    ['a29br', 'a29_00002_.png', 2930, 121], ['a39b', 'a39_00001_.png', 21, 121], ['a41b', 'a41_00002_.png', 141, 121],
    ['a43b', 'a43_00002_.png', 21, 121], ['a44b', 'a44_00002_.png', 144, 121], ['a45b', 'a45_00001_.png', 145, 121],
    ['a46b', 'a46_00002_.png', 146, 121], ['a49b', 'r_a49_00001_.png', 149, 121], ['a51b', 'a01_00002_.png', 151, 121],
    ['a53b', 'a53_00002_.png', 153, 121]
  ];
  const res = []; for (const [o, f, s, l] of L) res.push(await q(o, f, s, l));
  window._requeued = res; console.log(res);
})();
