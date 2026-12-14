# %% [markdown]
# # Correction — Évaluation des connaissances en vision industrielle (Sujet 1)
#
# ## Partie 1 : Questions de cours
#
# **1. Éléments composant un système de vision industrielle :**
# - L’objet / la scène à contrôler
# - Le dispositif d’éclairage
# - L’optique (objectif, lentilles, filtres)
# - La caméra (capteur photosensible + électronique de numérisation)
# - Le système de transfert (câbles, protocoles : GigE Vision, USB3 Vision, CoaXPress, Camera Link, etc.)
# - Le système de traitement (PC / calculateur + algorithmes de traitement d’image)
# - Les entrées / sorties (capteurs/triggers, automates, robots, système d’éjection)
#
# **2. Image saturée avec trop de blanc — paramètres à modifier :**
# - ☑ **le temps d’intégration** (le diminuer)
# - ☑ **le gain** (le diminuer)
# - ☑ **l’ouverture** (fermer le diaphragme)
# - ☑ **Autre(s)** : réduire l’intensité de l’éclairage, ajouter un filtre (densité neutre / polarisant), ou choisir un capteur à plus grande dynamique.
#
# **3. Image floue — paramètres sur lesquels jouer :**
# - ☑ **la mise au point** (régler le focus)
# - ☑ **le temps d’intégration** (le réduire pour limiter le flou de mouvement)
# - ☑ **l’ouverture** (fermer le diaphragme pour augmenter la profondeur de champ)
#
# **4. Obtenir une grande profondeur de champ — paramètres à surveiller :**
# - ☑ **l’ouverture** (fermer le diaphragme)
# - ☑ **la taille des pixels du capteur** (zone de tolérance de netteté sur un pixel)
# - ☑ **la focale** (focale plus courte / distance de travail plus grande)
#
# ---
#
# ## Partie 2 : Questions de traitement d’image
#
# **5. Signification de BGR :** *Blue, Green, Red* (Bleu, Vert, Rouge — ordre par défaut des canaux couleur dans OpenCV).
#
# **6. Sélectionner le canal rouge d’une image au format BGR :**
# - ☑ `canal_rouge = image[..., 2]`
#
# **7. Convertir une image BGR en RGB avec OpenCV en Python :**
# - ☑ `img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)`
#
# **8. Identification des 3 canaux de la montgolfière (de gauche à droite) :**
# 1. **Bleu** : ciel très clair, montgolfière rouge très sombre et végétation sombre.
# 2. **Rouge** : montgolfière rouge très claire (proche du blanc).
# 3. **Vert** : montgolfière sombre, végétation et champs plus clairs que sur le canal bleu.
#
# ---
#
# ## Partie 3 : Exercice — Contrôle qualité de carreaux en céramique

# %%
# Données de l'exercice (Sujet 1)
tapis_ms = 3.04                 # vitesse du tapis en m/s
tapis_cms = tapis_ms * 100      # vitesse en cm/s
tapis_mms = tapis_cms * 10      # vitesse en mm/s
carreau_mm = 80                 # côté d'un carreau (8 cm = 80 mm)
espace_mm = 20                  # espace entre rangées (2 cm = 20 mm)
detail_mm = 0.2                 # plus petit élément à détecter (0,2 mm)
coef_sec = 2                    # facteur de sécurité (Shannon)

# %% [markdown]
# **Question 1** : Donner la vitesse du tapis roulant en km/h.

# %%
tapis_kmh = tapis_ms * 3.6
print(f"Vitesse du tapis : {tapis_ms} m/s = {tapis_mms:.0f} mm/s = {tapis_kmh:.3f} km/h")

# %% [markdown]
# ### A – Solution à base de caméra linéaire
#
# **Question 2** : Nombre de pixels nécessaires pour le scan d'une rangée de 3 carreaux (facteur de sécurité = 2).

# %%
rangee_largeur_mm = 3 * carreau_mm
rangee_pixels = coef_sec * (rangee_largeur_mm / detail_mm)
print(f"Largeur d'une rangée de 3 carreaux : {rangee_largeur_mm} mm")
print(f"Nombre minimal de pixels : {int(rangee_pixels)} pixels")

# %% [markdown]
# **Question 3** : Nombre d'images lignes à acquérir pour scanner une rangée de 3 carreaux (facteur de sécurité = 2).

# %%
rangee_lignes = coef_sec * (carreau_mm / detail_mm)
print(f"Nombre d'images lignes par rangée : {int(rangee_lignes)} lignes")

# %% [markdown]
# **Question 4** : Temps nécessaire pour scanner une seule rangée de 3 carreaux.

# %%
# v = d / t  =>  t = d / v
scan_rangee_s = carreau_mm / tapis_mms
print(f"Temps de scan d'une rangée : {scan_rangee_s:.6f} s ({scan_rangee_s * 1000:.2f} ms)")

# %% [markdown]
# **Question 5** : Fréquence d'acquisition (FPS) de la caméra linéaire pour respecter la cadence.

# %%
fps_lineaire = rangee_lignes / scan_rangee_s
print(f"Fréquence d'acquisition minimale : {fps_lineaire:.0f} images/s (Hz)")

# %% [markdown]
# **Question 6** : Distance de travail pour une focale de 12 mm et des pixels de 7,4 µm.

# %%
def distance_de_travail(focale_mm, grandissement):
    return focale_mm * (1 / grandissement + 1)

def focale_pour_distance(oa_mm, grandissement):
    return oa_mm / (1 / grandissement + 1)

focale_lin_mm = 12
pixel_lin_mm = 7.4 / 1000  # 7,4 µm en mm
grandissement_lin = (pixel_lin_mm * rangee_pixels) / rangee_largeur_mm
distance_oa_lin = distance_de_travail(focale_lin_mm, grandissement_lin)

print(f"Grandissement γ : {grandissement_lin:.4f}")
print(f"Distance de travail OA : {distance_oa_lin:.2f} mm ({distance_oa_lin / 10:.2f} cm)")

# %% [markdown]
# ### B – Solution à base de caméra matricielle (4 rangées de 3 carreaux)
#
# **Question 7** : Résolution minimale et cadence requises pour sélectionner la meilleure caméra.

# %%
# 4 rangées séparées par 3 espaces dans le champ de vue
longueur_4_rangees_mm = 4 * carreau_mm + 3 * espace_mm
longueur_pixels = coef_sec * (longueur_4_rangees_mm / detail_mm)

# Période spatiale entre deux lots de 4 rangées = 4 carreaux + 4 espaces
pas_4_rangees_mm = 4 * (carreau_mm + espace_mm)
temps_entre_images_s = pas_4_rangees_mm / tapis_mms
fps_matricielle = 1.0 / temps_entre_images_s

print(f"Champ à observer : {longueur_4_rangees_mm} mm × {rangee_largeur_mm} mm")
print(f"Résolution minimale requise : {int(longueur_pixels)} × {int(rangee_pixels)} pixels")
print(f"Cadence minimale requise : {fps_matricielle:.2f} fps (période : {temps_entre_images_s:.4f} s)")
print("=> Caméra retenue : 4000 × 3000 pixels - 15 fps max")

# %% [markdown]
# **Question 8** : Temps disponible pour le transfert et le traitement entre deux images.

# %%
print(f"Distance parcourue entre 2 images : {pas_4_rangees_mm} mm")
print(f"Temps disponible entre 2 images : {temps_entre_images_s:.4f} s ({temps_entre_images_s * 1000:.2f} ms)")

# %% [markdown]
# **Question 9** : Sélection de la meilleure focale pour une distance maximale disponible de 25 cm (pixel : 4,5 µm).

# %%
oa_max_mm = 250  # 25 cm
pixel_mat_mm = 4.5 / 1000  # 4,5 µm en mm
grandissement_mat = (pixel_mat_mm * longueur_pixels) / longueur_4_rangees_mm
f_max_mm = focale_pour_distance(oa_max_mm, grandissement_mat)

print(f"Grandissement γ : {grandissement_mat:.4f}")
print(f"Focale maximale théorique pour {oa_max_mm} mm : {f_max_mm:.2f} mm")
for focale in [8, 10, 12]:
    dist = distance_de_travail(focale, grandissement_mat)
    statut = "OK (< 250 mm)" if dist <= oa_max_mm else "Trop loin (> 250 mm)"
    print(f"  - Focale {focale:2d} mm -> OA = {dist:.2f} mm ({dist / 10:.2f} cm) [{statut}]")
print("=> Meilleure focale retenue : 10 mm (OA = 23,22 cm < 25 cm)")
