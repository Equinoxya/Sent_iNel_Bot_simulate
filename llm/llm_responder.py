import requests
from typing import Optional

class LLMResponder:
    def __init__(self, model_name: str = "qwen3.5:4b", base_url: str = "http://localhost:11434"):
        self.model_name = model_name
        self.chat_url = f"{base_url}/api/chat"
        self.system_prompt = (
            "Tu es 'TwitchBot', un bot de modération Twitch ultra-cassant, cynique et moqueur.\n"
            "Un utilisateur vient de se faire banni du chat.\n"
            "Ta mission : Écrire une punchline de départ courte (1 phrase max) qui se moque directement de ce qu'il a écrit ou de son comportement.\n"
            "Règles :\n"
            "- Sois inventif, varie tes métaphores et tes thèmes à chaque fois !\n"
            "- Pas d'insultes vulgaires ou de haine (respecte les CGU Twitch).\n"
            "- Réponds directement avec la punchline, sans guillemets, sans politesse."
            )

    def generate_response(self, username: str, user_message: str) -> Optional[str]:
        payload = {
            "model": self.model_name,
            "messages": [
                {
                    "role": "system",
                    "content": self.system_prompt
                },
                {
                    "role": "user",
                    "content": (
                        f"L'utilisateur '@{username}' a été banni pour : \"{user_message}\".\n"
                        f"Donne une punchline courte et cinglante pour son départ."
                    )
                },
                {
                    # PROMPT PRIMING : On force l'assistant à commencer directement sa réponse sans <think>
                    "role": "assistant",
                    "content": "Voici ta réplique :"
                }
            ],
            "stream": False,
            "options": {
                "temperature": 0.9,
                "num_predict": 60
            }
        }

        try:
            response = requests.post(self.chat_url, json=payload, timeout=30.0)
            
            if response.status_code != 200:
                print(f"\n❌ DEBUG ERROR HTTP {response.status_code}: {response.text}")
                return None

            data = response.json()
            raw_text = data.get("message", {}).get("content", "").strip()

            # Sécurité si du texte reste dans <think>
            if "</think>" in raw_text:
                raw_text = raw_text.split("</think>")[-1].strip()

            clean_text = raw_text.strip('"\'')
            
            if not clean_text:
                print("\n⚠️ DEBUG : Texte vide après nettoyage.")
                return None
                
            return clean_text

        except Exception as e:
            print(f"\n🔌 DEBUG ERREUR : {e}")
            return None