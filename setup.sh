#!/usr/bin/env bash
set -e
# 1) Seed-VC ডাউনলোড
if [ ! -d seed-vc ]; then
  git clone https://github.com/Plachtaa/seed-vc.git
fi
# 2) ডিপেন্ডেন্সি
pip install -r seed-vc/requirements.txt
pip install gradio
# 3) ffmpeg (Colab/Ubuntu-তে সাধারণত থাকে)
command -v ffmpeg >/dev/null || (apt-get update -y && apt-get install -y ffmpeg)
echo "সেটআপ শেষ। এখন চালান: python app.py"
