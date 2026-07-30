import sys
from moderator import TextModerator
from llm.llm_responder import LLMResponder

def main():
    print("==================================================")
    print("🎮 SIMULATEUR TWITCH : BOT RÉPOND UNIQUEMENT SUR BAN")
    print("==================================================")

    # Initialisation - CORRECTION ICI : "qwen3.5:4b" au lieu de "llama3:8b"
    moderator = TextModerator()
    llm = LLMResponder(model_name="qwen3.5:4b")

    # On modifie le prompt du LLM pour l'adapter au contexte du BAN
    llm.system_prompt = (
        "### RÔLE\n"
        "Tu es 'TwitchBot', un bot de modération ultra-cassant, arrogant et méprisant.\n"
        "Un troll/hater vient d'être BANNIR du chat pour comportement toxique.\n\n"

        "### RÈGLES STRICTES (À RESPECTER ABSOLUMENT)\n"
        "1. LANGUE : Réponds 100% EN FRANÇAIS. Aucun mot en anglais (sauf le jargon gamer : lobby, ban, toxic).\n"
        "2. LONGUEUR : 1 à 2 phrases MAXIMUM (moins de 150 caractères au total).\n"
        "3. TON : Salé, condescendant, cynique et impitoyable. Humilie l'égo du banni sans retenue.\n"
        "4. RESPECT DES CGU TWITCH : Ne dis PAS d'insultes brutes, de propos haineux ou de discriminations. "
        "Sois hautain et moqueur, pas vulgaire.\n\n"

        "### EXEMPLES DE VANNES SALÉES (INSPIRATION)\n"
        "- 'Direction le compost. Ta seule contribution au chat, c'était de l'air pollué. 👋'\n"
        "- 'Cheh ! Même ta connexion internet avait honte de tes messages.'\n"
        "- 'Supprimé. L'intelligence te poursuivait, mais visiblement tu courais trop vite.'\n"
        "- 'Aïe... Se faire virer en 0.2 seconde, ça doit faire mal à ton petit égo. Allez, circule ! 🗑️'\n"
        "- 'Ton avis a été jeté au même endroit que ton talent : aux poubelles. Bon vent ! 🔨'"
    )

    current_user = "Troll_Du_Chat"

    print("\n✅ Prêt ! Envoie un message pour tester.\n" + "-"*50)

    while True:
        try:
            user_input = input(f"💬 [{current_user}]: ").strip()

            if not user_input:
                continue

            if user_input.lower() in ["exit", "quit"]:
                break

            if user_input.startswith("/user "):
                current_user = user_input.split(" ", 1)[1].strip()
                print(f"👤 Pseudo changé : {current_user}\n")
                continue

            # 1. Modération ML
            mod_result = moderator.analyze(user_input)
            action = mod_result["action"]
            reason = mod_result["reason"]

            # 2. Logique conditionnelle
            if action == "ALLOW":
                # Le bot reste totalement silencieux
                print(f"   🟢 [ALLOW] Message conforme -> (Le bot ne dit rien)")

            elif action == "WARNING":
                print(f"   ⚠️ [WARNING] Avertissement -> (Silence du bot)")

            elif action == "SPAM":
                print(f"   🚫 [SPAM] Supprimé silencieusement")

            elif action == "BAN_DIRECT":
                print(f"   ⛔ [BAN DIRECT] @{current_user} est banni ! ({reason})")

                # GÉNÉRATION DU MESSAGE PERSONNALISÉ VIA OLLAMA
                print("   🤖 [BOT] Génération du message de Ban...")
                ban_reply = llm.generate_response(current_user, user_input)

                if ban_reply:
                    print(f"   🤖 [BOT DANS LE CHAT]: @{current_user} {ban_reply}")
                else:
                    print(f"   🤖 [BOT DANS LE CHAT]: @{current_user} Bon voyage au lobby ! 🔨")

            print("-" * 50)

        except KeyboardInterrupt:
            break

if __name__ == "__main__":
    main()