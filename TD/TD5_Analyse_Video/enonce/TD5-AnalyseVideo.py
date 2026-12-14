# %% [markdown]
# # TD 5 : Analyse vidéo — Détection de mouvement par soustraction de fond
#
# Ce notebook fournit les fonctions utilitaires de lecture, décimation et écriture vidéo.
# Complétez les étapes 1 à 3 pour calculer l'image de fond (médiane temporelle), la soustraire à chaque image et sauvegarder la vidéo des différences.

# %%
import cv2
import numpy as np
from matplotlib import pyplot as plt

def load_video(path, decim=2, cvtColor=None):
    frames = []
    cap = cv2.VideoCapture(path)
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        if cvtColor is not None:
            frame = cv2.cvtColor(frame, cvtColor)
        for _ in range(decim):
            rows, cols = frame.shape[0], frame.shape[1]
            frame = cv2.pyrDown(frame, dstsize=(cols // 2, rows // 2))
        frames.append(frame)
    cap.release()
    return frames

def read_video(path, fps=60, winname="video"):
    cap = cv2.VideoCapture(path)
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            print("Fin du flux vidéo.")
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        cv2.imshow(winname, gray)
        if cv2.waitKey(1000 // fps) == ord('q'):
            break
        if not cv2.getWindowProperty(winname, cv2.WND_PROP_VISIBLE):
            break
    cap.release()
    cv2.destroyAllWindows()

def write_video(video, path, fps=24, codec='XVID'):
    if not video:
        raise ValueError("La liste d'images vidéo est vide.")
    dsize = (video[0].shape[1], video[0].shape[0])
    is_color = (video[0].ndim == 3)
    fourcc = cv2.VideoWriter_fourcc(*codec)
    out = cv2.VideoWriter(path, fourcc, fps, dsize, isColor=is_color)
    for frame in video:
        out.write(frame)
    out.release()

def decim_video(input_path, output_path, decim=2) -> list:
    frames = load_video(input_path, decim=decim)
    if frames:
        write_video(frames, output_path)
    return frames

def implot(img, title=None, cmap="gray", **kwargs):
    plt.imshow(img, cmap=cmap, **kwargs)
    if title:
        plt.title(title)
    plt.axis('off')
    plt.show()

# %% [markdown]
# ### 1. Chargement et décimation de la vidéo
#
# Utilisez `decim_video` (ou `load_video`) pour charger la vidéo source avec un facteur de décimation `decim = 2`, puis affichez les dimensions d'une frame.

# %%
# TODO : charger et décimer la vidéo
input_video = 'video/veh2.mp4'
decim = 2

# %% [markdown]
# ### 2. Calcul et affichage du fond (image médiane)
#
# Calculez la médiane temporelle avec `np.median(video, axis=0)` puis affichez l'image de fond avec `implot` (pensez à convertir BGR → RGB et `uint8`).

# %%
# TODO : calculer et afficher median_image

# %% [markdown]
# ### 3. Soustraction du fond et sauvegarde du résultat
#
# Calculez la valeur absolue de la différence entre chaque image et `median_image` (en passant par `np.int32` avant de revenir en `np.uint8`), puis sauvegardez le résultat dans un fichier `.avi` avec `write_video`.

# %%
# TODO : calculer la vidéo des différences et l'enregistrer avec write_video
