# %% [markdown]
# # TD 5 : Analyse vidéo — Détection de mouvement par soustraction de fond
#
# Ce notebook charge une vidéo, la décime, calcule le fond par médiane temporelle puis exporte la vidéo des différences.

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

# %%
# Adapter le chemin vers votre fichier vidéo source
input_video = 'video/veh2.mp4'
decim = 2
video = decim_video(input_video, f'veh_{decim}.avi', decim=decim)
print("Dimensions d'une image décimée :", video[0].shape)

# %% [markdown]
# ### 2. Calcul et affichage du fond (image médiane)

# %%
median_image = np.median(video, axis=0)

# %%
implot(median_image[...,[2,1,0]].astype(np.uint8))

# %% [markdown]
# ### 3. Soustraction du fond et sauvegarde du résultat

# %%
new_video = np.absolute(np.asarray(video,dtype=np.int32) - median_image.astype(np.int32)).astype(np.uint8)

# %%
write_video(list(new_video), f'veh_{decim}_diff.avi')
