"""Inverse UN bit de poids faible dans la zone du chiffré (démo d'intégrité GCM).

    python demo/falsifier.py secret_seq.png secret_falsifie.png

À utiliser avec une image produite en mode --sequentiel (positions connues).
"""
import sys

import numpy as np
from PIL import Image

a = np.array(Image.open(sys.argv[1]).convert("RGB"))
f = a.reshape(-1)
f[(6 + 40) * 8] ^= 1  # 6 octets de trame + 40 octets dans le bloc AES-GCM
Image.fromarray(f.reshape(a.shape)).save(sys.argv[2])
print("1 bit modifié sur", f.size * 8, "bits de l'image")
