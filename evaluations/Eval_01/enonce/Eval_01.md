<style>
  body { font-size: 9.2pt; line-height: 1.32; }
  h1 { font-size: 14.5pt; margin-bottom: 6px; padding-bottom: 3px; }
  h2 { font-size: 11.5pt; margin-top: 8px; margin-bottom: 4px; }
  p { margin: 4px 0 4px 0; }
  hr { margin: 6px 0; }
  .qcm { margin: 2px 0 6px 14px; }
</style>

<div style="display:flex; justify-content:space-between; margin-bottom:6px; font-weight:600;">
  <span>Prénom : ____________________________</span>
  <span>Nom : ____________________________</span>
</div>

# Évaluation des connaissances en vision industrielle — Sujet 1

## Questions de cours

**1.** Citer les éléments composant un système de vision industrielle :

<div style="height:36px;"></div>

**2.** Si une image est saturée avec trop de blanc, on peut améliorer la prise d’image en modifiant le/les critères de la caméra/objectif *(cocher la/les bonne(s) réponse(s))* :

<div class="qcm">
☐ le temps d’intégration &emsp; ☐ le gain &emsp; ☐ l’efficacité quantique &emsp; ☐ la taille des pixels du capteur<br/>
☐ la focale &emsp; ☐ l’ouverture &emsp; ☐ la mise au point &emsp; ☐ la dynamique du capteur<br/>
☐ Autre(s) <em>(préciser)</em> : ________________________________________________
</div>

**3.** Si une image est floue, on peut améliorer la prise d’image en jouant sur le/les paramètres de la caméra/objectif :

<div class="qcm">
☐ le temps d’intégration &emsp; ☐ le gain &emsp; ☐ l’efficacité quantique &emsp; ☐ la taille des pixels du capteur<br/>
☐ la focale &emsp; ☐ l’ouverture &emsp; ☐ la mise au point &emsp; ☐ la dynamique du capteur<br/>
☐ Autre(s) <em>(préciser)</em> : ________________________________________________
</div>

**4.** Lorsque je choisis ma caméra et effectue son paramétrage, si je veux une grande profondeur de champ, je dois faire attention aux paramètres suivants :

<div class="qcm">
☐ le temps d’intégration &emsp; ☐ le gain &emsp; ☐ l’efficacité quantique &emsp; ☐ la taille des pixels du capteur<br/>
☐ la focale &emsp; ☐ l’ouverture &emsp; ☐ la mise au point &emsp; ☐ la dynamique du capteur<br/>
☐ Autre(s) <em>(préciser)</em> : ________________________________________________
</div>

---

## Questions de traitement d’image

**5.** Que signifie BGR ? ________________________________________________

**6.** Si mon image est au format BGR et que je souhaite sélectionner le canal rouge, je dois faire :

<div class="qcm">
☐ <code>canal_rouge = image[..., 1]</code> &emsp;&emsp; ☐ <code>canal_rouge = image[..., 4]</code><br/>
☐ <code>canal_rouge = image[..., 0]</code> &emsp;&emsp; ☐ <code>canal_rouge = image[..., 2]</code>
</div>

**7.** En langage de programmation Python, mon image est au format BGR. Je souhaite la passer en RGB. Cocher la bonne réponse :

<div class="qcm">
☐ <code>img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_RGB2BGR)</code><br/>
☐ <code>img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)</code><br/>
☐ <code>img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_GRAY2BGR)</code>
</div>

**8.** Voici l’affichage dans le désordre des 3 canaux de couleur d’une image. Sachant que la montgolfière est rouge et la végétation plutôt verte, identifier les canaux rouge, vert et bleu *(annoter sous chaque image : rouge, vert ou bleu)*.

<div style="display:flex; justify-content:space-around; align-items:flex-start; gap:8px; margin-top:4px;">
  <div style="text-align:center; width:28%;"><img src="images/canal_1.png" style="max-height:135px; width:auto; margin:0 auto;"/><p style="margin-top:3px;">Canal : ____________</p></div>
  <div style="text-align:center; width:28%;"><img src="images/canal_2.png" style="max-height:135px; width:auto; margin:0 auto;"/><p style="margin-top:3px;">Canal : ____________</p></div>
  <div style="text-align:center; width:28%;"><img src="images/canal_3.png" style="max-height:135px; width:auto; margin:0 auto;"/><p style="margin-top:3px;">Canal : ____________</p></div>
</div>

<div style="page-break-before: always;"></div>

## Exercice

Une entreprise spécialisée dans la fabrication de carreaux en céramique souhaite mettre en place un système de contrôle qualité directement sur sa ligne de production. Le tapis transporte les carreaux à une vitesse de **3,04 m/s**. Ceux-ci sont disposés en **rangées de trois carreaux**, alignées sans espacement, et orientées perpendiculairement à la direction de déplacement du tapis. Les rangées de trois carreaux sont séparées par un espace de **2 cm**. Chaque carreau mesure **8 × 8 cm**, et le plus petit élément à détecter sur un carreau a une taille de **0,2 mm**.

<div style="display:flex; justify-content:space-between; align-items:center; gap:12px; margin:10px 0;">
  <svg width="430" height="145" viewBox="0 0 430 145" xmlns="http://www.w3.org/2000/svg" style="flex-shrink:0;">
    <!-- Légende carreau / espacement -->
    <rect x="8" y="42" width="46" height="46" fill="#dbeafe" stroke="#1e40af" stroke-width="1.5"/>
    <text x="31" y="61" font-size="9" text-anchor="middle" fill="#1e3a8a">Rangée</text>
    <text x="31" y="73" font-size="9" text-anchor="middle" fill="#1e3a8a">N+1</text>
    <rect x="74" y="42" width="46" height="46" fill="#dbeafe" stroke="#1e40af" stroke-width="1.5"/>
    <text x="97" y="61" font-size="9" text-anchor="middle" fill="#1e3a8a">Rangée</text>
    <text x="97" y="73" font-size="9" text-anchor="middle" fill="#1e3a8a">N</text>
    <text x="64" y="28" font-size="10" font-weight="bold" text-anchor="middle" fill="#1f2937">8 × 8 cm</text>
    <line x1="55" y1="98" x2="73" y2="98" stroke="#1f2937" stroke-width="1.5"/>
    <text x="64" y="114" font-size="10" font-weight="bold" text-anchor="middle" fill="#1f2937">2 cm</text>
    <!-- Tapis roulant -->
    <rect x="145" y="34" width="215" height="92" fill="#e5e7eb" stroke="#6b7280" stroke-width="1.5"/>
    <!-- 5 rangées de 3 carreaux -->
    <g fill="#dbeafe" stroke="#1e40af" stroke-width="1.2">
      <rect x="155" y="42" width="26" height="25"/><rect x="155" y="67" width="26" height="25"/><rect x="155" y="92" width="26" height="25"/>
      <rect x="193" y="42" width="26" height="25"/><rect x="193" y="67" width="26" height="25"/><rect x="193" y="92" width="26" height="25"/>
      <rect x="231" y="42" width="26" height="25"/><rect x="231" y="67" width="26" height="25"/><rect x="231" y="92" width="26" height="25"/>
      <rect x="269" y="42" width="26" height="25"/><rect x="269" y="67" width="26" height="25"/><rect x="269" y="92" width="26" height="25"/>
      <rect x="307" y="42" width="26" height="25"/><rect x="307" y="67" width="26" height="25"/><rect x="307" y="92" width="26" height="25"/>
    </g>
    <!-- Flèche vitesse -->
    <line x1="175" y1="22" x2="275" y2="22" stroke="#1e40af" stroke-width="2"/>
    <polygon points="275,18 285,22 275,26" fill="#1e40af"/>
    <text x="230" y="15" font-size="10" font-weight="bold" text-anchor="middle" fill="#1f2937">3,04 m/s</text>
    <!-- Ligne caméra linéaire -->
    <line x1="295" y1="28" x2="295" y2="132" stroke="#dc2626" stroke-width="3"/>
    <text x="366" y="24" font-size="10" font-weight="bold" fill="#dc2626">Caméra</text>
    <text x="366" y="36" font-size="10" font-weight="bold" fill="#dc2626">linéaire</text>
  </svg>
  <div style="text-align:center; font-size:10pt;">
    <img src="images/lentille.png" style="max-width:190px; margin:0 auto 4px auto;"/>
    <div><b>γ = A'B' / AB = OA' / OA</b></div>
    <div><b>f = OA / (1/γ + 1)</b></div>
  </div>
</div>

**1.** Donner la vitesse du tapis roulant en km/h :

### A – Solution à base de caméra linéaire

**2.** Combien de pixels sont nécessaires pour le scan d’une rangée de 3 carreaux à l’aide d’une caméra linéaire disposée comme sur le schéma et en considérant un facteur de sécurité à 2 ?

**3.** Combien d’images la caméra linéaire doit-elle acquérir pour scanner le passage d’une rangée de 3 carreaux avec un facteur de sécurité à 2 ?

**4.** Combien de temps faut-il pour le scan d’une seule rangée de 3 carreaux ?

**5.** Calculer le nombre d'images par seconde (ou fréquence) de la caméra linéaire pour respecter la cadence.

**6.** Un objectif de 12 mm a été fourni avec la caméra linéaire. Calculer la distance de travail de la caméra sachant que la taille d’un pixel du capteur fait 7,4 µm.

### B – Solution à base de caméra matricielle

Finalement, l’industriel préfère utiliser une caméra matricielle pour l’acquisition simultanée de **4 rangées de 3 carreaux**.

**7.** Parmi les caméras ci-dessous, sélectionner la caméra répondant le mieux au besoin (facteur de sécurité à 2) :

<div class="qcm">
☐ 3500 × 2500 pixels - 20 fps max &emsp; ☐ 4000 × 3000 pixels - 15 fps max &emsp; ☐ 4000 × 4000 pixels - 10 fps max
</div>

**8.** Combien avons-nous de temps pour le transfert et le traitement entre deux images ?

**9.** La distance maximale disponible au-dessus du tapis est de **25 cm**. Sélectionner la meilleure focale dans la liste disponible pour ce capteur (taille d’un pixel : 4,5 µm) : &emsp; ☐ 8 mm &emsp; ☐ 10 mm &emsp; ☐ 12 mm
