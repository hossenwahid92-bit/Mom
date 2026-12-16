"""
আমার ভয়েস চেঞ্জার
যেকোনো অডিও আপলোড করুন -> বেছে নেওয়া ভয়েসে (voices/ ফোল্ডার) কনভার্ট হবে।
ইঞ্জিন: Seed-VC (zero-shot voice conversion)
"""
import os
import subprocess
import sys
import time
from pathlib import Path

import gradio as gr

ROOT = Path(__file__).parent.resolve()
SEED = ROOT / "seed-vc"
VOICES = ROOT / "voices"
OUT = ROOT / "outputs"
VOICES.mkdir(exist_ok=True)
OUT.mkdir(exist_ok=True)


def list_voices():
    return sorted(p.stem for p in VOICES.glob("*.wav"))


def convert(audio_path, voice_name, steps, cfg, pitch):
    if not audio_path:
        raise gr.Error("আগে আপনার অডিও আপলোড করুন।")
    if not voice_name:
        raise gr.Error("একটি ভয়েস বেছে নিন।")
    target = VOICES / f"{voice_name}.wav"
    if not target.exists():
        raise gr.Error("এই ভয়েস ফাইলটি পাওয়া যায়নি।")
    if not (SEED / "inference.py").exists():
        raise gr.Error("seed-vc পাওয়া যায়নি। আগে `bash setup.sh` চালান।")

    run_dir = OUT / str(int(time.time()))
    run_dir.mkdir(parents=True, exist_ok=True)

    cmd = [
        sys.executable, "inference.py",
        "--source", str(Path(audio_path).resolve()),
        "--target", str(target),
        "--output", str(run_dir),
        "--diffusion-steps", str(int(steps)),
        "--length-adjust", "1.0",
        "--inference-cfg-rate", str(cfg),
        "--f0-condition", "False",
        "--auto-f0-adjust", "False",
        "--semi-tone-shift", str(int(pitch)),
        "--fp16", "True",
    ]
    proc = subprocess.run(cmd, cwd=SEED, capture_output=True, text=True)

    results = sorted(
        list(run_dir.glob("*.wav")) + list(run_dir.glob("*.mp3")),
        key=os.path.getmtime,
    )
    if proc.returncode != 0 or not results:
        err = (proc.stderr or proc.stdout)[-1500:]
        raise gr.Error(f"কনভার্সন ব্যর্থ হয়েছে:\n{err}")
    return str(results[-1])


def save_voice(audio_path, name):
    if not audio_path or not name.strip():
        raise gr.Error("অডিও আর ভয়েসের নাম দুটোই দিন।")
    safe = "".join(c for c in name.strip() if c.isalnum() or c in "-_") or "voice"
    dest = VOICES / f"{safe}.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", audio_path,
         "-ar", "22050", "-ac", "1", str(dest)],
        check=True,
    )
    voices = list_voices()
    return gr.update(choices=voices, value=safe), f"'{safe}' সেভ হয়েছে।"


with gr.Blocks(title="আমার ভয়েস চেঞ্জার") as demo:
    gr.Markdown("# আমার ভয়েস চেঞ্জার")

    with gr.Tab("ভয়েস কনভার্ট"):
        voices = list_voices()
        voice = gr.Dropdown(
            choices=voices,
            value=voices[0] if voices else None,
            label="কোন ভয়েসে কনভার্ট হবে",
        )
        audio_in = gr.Audio(label="আপনার অডিও", type="filepath", sources=["upload", "microphone"])
        with gr.Accordion("অ্যাডভান্সড সেটিং", open=False):
            steps = gr.Slider(10, 50, value=30, step=1, label="Diffusion steps (বেশি = ভালো মান, ধীর)")
            cfg = gr.Slider(0.0, 1.0, value=0.7, step=0.05, label="Inference CFG rate")
            pitch = gr.Slider(-12, 12, value=0, step=1, label="পিচ শিফট (semitone)")
        btn = gr.Button("কনভার্ট করুন", variant="primary")
        audio_out = gr.Audio(label="কনভার্টেড অডিও", type="filepath")
        btn.click(convert, [audio_in, voice, steps, cfg, pitch], audio_out)

    with gr.Tab("নতুন ভয়েস যোগ করুন"):
        gr.Markdown("পরিষ্কার, নয়েজহীন ৩০ সেকেন্ড থেকে ২ মিনিটের রেকর্ডিং দিন।")
        new_audio = gr.Audio(label="ভয়েসের নমুনা", type="filepath", sources=["upload", "microphone"])
        new_name = gr.Textbox(label="ভয়েসের নাম (যেমন voice2)")
        save_btn = gr.Button("সেভ করুন")
        status = gr.Markdown()
        save_btn.click(save_voice, [new_audio, new_name], [voice, status])

if __name__ == "__main__":
    # share=True দিলে Colab-এ পাবলিক লিংক পাবেন
    demo.launch(share=True)
