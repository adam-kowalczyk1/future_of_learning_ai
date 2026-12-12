#!/bin/zsh
# Kopiuje na maszynę tylko to, czego potrzebuje E14 (kod + przestrzeń praw + banki), i instaluje brakujące pakiety.
#   wyslij_kod.sh ADRES_IP
set -euo pipefail
H=ubuntu@$1; K=~/.ssh/e14.pem
cd "$(dirname $0)/../.."
rsync -az -e "ssh -i $K -o StrictHostKeyChecking=accept-new" --relative scripts src requirements.txt logs/PRAC/przestrzen_b12.npz logs/PRAC/e3/bank2_r2.npz logs/PRAC/e3/bank2_r3.npz logs/PRAC/e3/bank2_r4.npz $H:~/fol/
ssh -i $K $H 'cd ~/fol && source /opt/pytorch/bin/activate 2>/dev/null || true; pip install -q psutil numpy && python -c "import torch;print(torch.__version__, torch.cuda.is_available(), torch.cuda.get_device_name(0))"'
