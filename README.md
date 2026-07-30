# 🛡️ SentinelBot - Bot Twitch de Modération ML & Punchlines par IA

SentinelBot est un bot Twitch hybride intelligent conçu pour assainir automatiquement le tchat d'un stream. Il combine un **modérateur basé sur le Machine Learning (ML)** pour détecter en temps réel la toxicité, le spam et les insultes, ainsi qu'un **modèle de langage local (Qwen 3.5 via Ollama)** pour envoyer une réplique cinglante personnalisée à l'utilisateur au moment de son bannissement.

---

## 🏗️ Architecture & Fonctionnement

Voici le flux de traitement lorsqu'un utilisateur envoie un message dans le tchat Twitch :

```
[ Viewer sur Twitch ]
         │
         ▼
[ 📩 bot.py (TwitchIO) ]
         │
         ▼
[ ⚙️ TextModerator (ML / RegEx) ]
         │
         ├── 🟢 ALLOW ──────────► (Message autorisé, rien ne se passe)
         ├── ⚠️ WARNING ────────► (Log de comportement limite)
         └── ⛔ BAN_DIRECT
                 │
                 ├── 1. 🔨 Exécution de la commande /ban sur Twitch
                 │
                 └── 2. 🤖 LLMResponder (Qwen 3.5 via Ollama)
                         │
                         ▼
                [ 📢 Envoi de la réplique salée sur Twitch ]
```

1. **Interception du message** : `TwitchIO` écoute en continu les messages du salon IRC Twitch.
2. **Analyse de Modération** : Le module `TextModerator` analyse le texte avec des règles et patterns ML.
3. **Action & Réaction** : Si le message est identifié comme toxique (`BAN_DIRECT`), la commande `/ban` est transmise à Twitch et le module `LLMResponder` génère une réponse humoristique/cassante via le LLM local.

---

## 📋 Prérequis matériels & logiciels

Pour exécuter SentinelBot en local, la machine doit disposer de :

- **Système d'exploitation** : Windows 10/11, macOS ou Linux.
- **Python** : Version 3.10 ou supérieure.
- **Ollama** : Serveur LLM local ([https://ollama.com](https://ollama.com)).
- **RAM** : 8 Go minimum (16 Go recommandés pour une exécution fluide du modèle).
- **Comptes Twitch** :
  - Le compte du streamer (le salon de destination).
  - Le compte du bot (qui enverra les messages et exécutera la modération).

---

## 🚀 Guide d'installation pas à pas

### Étape 1 : Cloner ou télécharger le projet

Ouvre un terminal et déplace-toi dans le répertoire du projet :

```bash
cd Sentinel
```

### Étape 2 : Créer et activer l'environnement virtuel Python

Il est fortement recommandé d'utiliser un environnement virtuel isolé :

- **Sous Windows :**
  ```powershell
  python -m venv venv
  .venv\Scripts\Activate.ps1
  ```
- **Sous macOS / Linux :**
  ```bash
  python3 -m venv venv
  source venv/bin/activate
  ```

### Étape 3 : Installer les dépendances Python
/!\ VERIFIEZ QUE VOUS ÊTES BIEN DANS L'ENVIRONNEMENT (.venv) DANS LA CONSOLE
Exécute la commande suivante pour installer les paquets requis :

```bash
pip install "twitchio<3.0.0" python-dotenv requests scikit-learn joblib numpy
```

> **Note :** Nous utilisons `twitchio<3.0.0` (gamme v2.x) afin d'assurer une stabilité optimale avec l'API IRC Twitch et éviter les erreurs de chemin d'URI.

---

### Étape 4 : Installer Ollama et télécharger le modèle Qwen 3.5

1. Télécharge et installe **Ollama** depuis [https://ollama.com](https://ollama.com).
2. Lance l'application Ollama.
   2.1 NE PAS OUBLIER DE SE CONNECTER A OLLAMA ! HEIN...
3. Dans ton terminal, exécute la commande suivante pour récupérer le modèle `qwen3.5:4b` :

```bash
ollama run qwen3.5:4b
```

_(Laisse le téléchargement se terminer. Une fois l'invite d'Ollama affichée, tu peux taper `/bye` pour quitter. L'application Ollama doit continuer à tourner en arrière-plan)._

LANCER EN LOCAL
lancer python simulate.py depuis le dossier Sentinel dans la console VScode
attendre les instructions dans la console :3

## 🧪 Lancement et Tests

### 1. Démarrer le bot

Dans ton terminal (avec l'environnement virtuel activé) :

```bash
python simulate.py
```

Console au démarrage :

```text
⚙️ Chargement du Modérateur ML...
🤖 Chargement du module LLM Qwen...

==================================================
✅ BOT CONNECTÉ ! Pseudo : nom_de_ton_bot
📺 Connecté au tchat de : nom_de_la_chaine
💬 En attente de messages dans le tchat...
==================================================
```

### 2. Validation des comportements dans le tchat

- **Message normal** (`salut la guilde`) :
  ```text
  💬 [TCHAT] @viewer: salut la guilde
     🟢 -> Statut: Autorisé (Sain)
  ```
- **Insulte / Message toxique** :
  ```text
  💬 [TCHAT] @viewer: <insulte>
     ⛔ -> Statut: BAN DÉTECTÉ ! Motif: BAN DIRECT : Insulte grave
     🔨 [TWITCH BAN] Ordre de ban envoyé pour @viewer
     🤖 -> Génération de la réplique Qwen...
     📢 [ENVOI CHAT] @viewer <Réplique générée par Qwen>
  ```

---

## ⚠️ Remarques importantes pour les tests

1. **Protection des comptes privilégiés** :
   Twitch **n'autorise pas** le bannissement du propriétaire du salon (Broadcaster) ou des Modérateurs. Si un test est effectué depuis le compte du streamer ou d'un modérateur, le bot affichera l'intention de ban dans la console mais Twitch ignorera l'ordre. Effectue les tests de ban avec un **compte viewer standard**.

2. **Temps de réponse du LLM** :
   Lors du tout premier appel, Ollama peut prendre quelques secondes pour charger `qwen3.5:4b` en mémoire RAM/VRAM. Les réponses suivantes seront générées rapidement.
