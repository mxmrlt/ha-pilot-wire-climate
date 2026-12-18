# README - Intégration Fil Pilote pour Home Assistant

[![en](https://img.shields.io/badge/lang-en-red.svg)](https://github.com/mxmrlt/ha-pilot-wire-climate/blob/master/README.md)
[![fr](https://img.shields.io/badge/lang-fr-blue.svg)](https://github.com/mxmrlt/ha-pilot-wire-climate/blob/master/README-fr.md)

## Vue d'ensemble
Cette intégration pour Home Assistant simplifie l'installation de modules fil pilote pour les systèmes de chauffage, en convertissant automatiquement plusieurs entités (`select` et `power`) en une seule entité `climate`. Une entité `sensor` de température peut également être ajoutée en option. Cette intégration est idéale pour contrôler et surveiller les modules fil pilote de chauffage.

### Caractéristiques principales
- Convertit les entités `select` et `power` en une seule entité `climate`.
- Utilise l'entité `select` pour ajuster les modes prédéfinis du fil pilote.
- Utilise l'entité `power` pour détecter si le chauffage est actif.
- Mode par défaut à l'allumage configurable.
- Seuil de puissance configurable pour déterminer l'état de chauffe.
- Prise en charge optionnelle pour des entité `sensor` de température et d'humidité.

### Compatibilité
L'intégration est compatible avec les appareils suivants ou tout thermostat contrôlable avec une entité de type select:
- **Equation** : SIN-4-FP-21_EQU
- **Legrand** : 064882
- **NodOn** : SIN-4-FP-20, SIN-4-FP-21

## Installation

> [!IMPORTANT]
> Nécessite Home Assistant 2026.8.0 ou plus récent.

### Dépôt personnalisé

Ce fork de [faizpuru/ha-pilot-wire-climate](https://github.com/faizpuru/ha-pilot-wire-climate) utilise le même domaine `pilot_wire_climate`. Si la version d’origine est installée, sauvegardez Home Assistant avant de changer de source. Évitez de gérer ce dossier avec deux dépôts en parallèle.

1. Dans **Paramètres → Marketplace**, choisissez **Ajouter grâce à un lien GitHub** et connectez GitHub si nécessaire. Avec HACS sur les versions antérieures à 2026.11, ouvrez **Dépôts personnalisés** et choisissez **Intégration**.
2. Saisissez `https://github.com/mxmrlt/ha-pilot-wire-climate`.
3. Pour une nouvelle installation, téléchargez la version stable du fork et redémarrez Home Assistant.

### Installation manuelle
1. Copiez les fichiers de l'intégration dans le répertoire des composants personnalisés de Home Assistant.
2. Redémarrez Home Assistant.
3. Ajoutez l'intégration via l'interface utilisateur de Home Assistant ou en modifiant le fichier `configuration.yaml`.

## Configuration
Pour configurer cette intégration, vous pouvez l'ajouter via l'interface utilisateur de Home Assistant ou configurer manuellement via YAML.

> [!IMPORTANT]  
> Cette intégration est implémentée comme un **Helper** dans Home Assistant et non comme une intégration personnalisée classique.
> 
> Pour initialiser ce helper, suivez ce chemin dans votre interface Home Assistant :
> 1. Paramètres
> 2. Appareils et Services
> 3. Entrées
> 4. Créer une entrée
> 5. Thermostat Fil Pilote
>
> Une fois configuré, l'entité climate apparaîtra dans l'onglet Entrées. Elle sera également automatiquement liée à l'appareil de l'entité select choisie lors de la configuration.

### Consignes indicatives et retours du sélecteur

Dans le formulaire de création ou les options, renseignez uniquement les températures que vous connaissez. Avec Confort à 20,5 °C, Confort −1 °C affiche 19,5 °C et Confort −2 °C affiche 18,5 °C. Éco et Hors gel sont indépendants. Arrêt et les modes sans valeur configurée n’ont pas de consigne.

Dès qu’une température est renseignée, Home Assistant propose sa jauge native. La déplacer republie la consigne du préréglage sans enregistrer la valeur saisie ni commander les relais. Le thermostat du radiateur assure seul la régulation. Les attributs `indicative_temperature`, `comfort_temperature`, `eco_temperature` et `frost_temperature` donnent respectivement la consigne active et les trois réglages en °C.

Pour deux relais Matter qui commutent successivement, essayez un délai de stabilisation de 0,5 s. Chaque changement du `select` ou de l’`input_select` relance le délai avant relecture. L’indisponibilité et les commandes restent immédiates. Les changements externes, y compris depuis Apple Home, sont ainsi reflétés après stabilisation. Au démarrage, l’intégration lit le sélecteur sans envoyer d’ordre.

## Configuration YAML

Bien que vous puissiez utiliser `yaml`, il est recommandé d'utiliser l'interface utilisateur, car de plus en plus d'intégrations sont adaptées à cette méthode. Toutes les options sont disponibles dans l'interface utilisateur.

| Clé                | Type    | Requis   | Description                                                                                                                     |
| :----------------- | :------ | :------- | :------------------------------------------------------------------------------------------------------------------------------ |
| `platform`         | string  | oui      | `pilot_wire_climate`                                                                                                            |
| `presets`          | string  | oui      | ID de l'entité select pour ajuster les modes prédéfinis du fil pilote                                                           |
| `power`            | string  | non      | ID de l'entité pour détecter si le chauffage est actif ou non                                                                   |
| `temperature`      | string  | non      | ID du capteur de température (pour l'affichage)                                                                                 |
| `humidity`         | string  | non      | ID du capteur d'humidité (pour l'affichage)                                                                                     |
| `comfort_temp` | nombre | non | Consigne indicative Confort (°C) |
| `eco_temp` | nombre | non | Consigne indicative Éco (°C) |
| `frost_temp` | nombre | non | Consigne indicative Hors gel (°C) |
| `state_debounce` | nombre | non | Délai de stabilisation en secondes (≥ 0, désactivé par défaut avec 0) |
| `additional_modes` | boolean | non      | Prise en charge des 6 ordres (ajoute les modes Confort -1 et Confort -2)                                                        |
| `power_threshold`  | integer | non      | Seuil de puissance (en watts) à partir duquel le radiateur est considéré en chauffe                                             |
| `default_preset`   | string  | no       | Mode par défaut à l'allumage:  "frost_protection", "eco", "comfort-2", "comfort-1" "comfort"                                                                             |
| `name`             | string  | non      | Nom à afficher dans l'interface utilisateur.                                                                                    |
| `unique_id`        | string  | non      | Un identifiant unique pour ce climat. Si deux climats ont le même identifiant unique, Home Assistant renverra une erreur.       |

L’identifiant unique est recommandé pour permettre des modifications de l'icône, de l'ID d'entité ou du nom via l'interface utilisateur.

```yaml
climate:
  - platform: pilot_wire_climate
    name: Radiateur Salon
    unique_id: radiateur_salon_climate
    presets: select.radiateur_mode
    power: sensor.radiateur_puissance
    power_threshold: 10
    temperature: sensor.salon_temperature
    humidity: sensor.salon_humidite
    default_preset: eco
    additional_modes: true
    comfort_temp: 20.5
    eco_temp: 17
    frost_temp: 7
    state_debounce: 0.5
```

## 🤝 Contributions
Les contributions sont les bienvenues ! N'hésitez pas à :

- 🐛 Signaler des bugs
- 💡 Suggérer des améliorations
- 🔀 Soumettre des pull requests

## 📄 Licence
Ce projet est sous licence MIT. Consultez le fichier LICENSE pour plus de détails.

---
Si vous trouvez cette intégration utile, pensez à lui donner une ⭐️ sur GitHub !
