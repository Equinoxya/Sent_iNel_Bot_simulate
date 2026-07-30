import os
import asyncio
from dotenv import load_dotenv
from twitchio.ext import commands

from moderator import TextModerator
from llm.llm_responder import LLMResponder

load_dotenv()

raw_token = os.getenv("TWITCH_TOKEN", "").strip()
channel_name = os.getenv("TWITCH_CHANNEL", "").strip().lower()
clean_token = raw_token.replace("oauth:", "").strip()

if not channel_name:
    print("❌ ERREUR : La variable TWITCH_CHANNEL est vide dans le fichier .env !")
    exit(1)

class TwitchBot(commands.Bot):
    def __init__(self):
        super().__init__(
            token=clean_token,
            prefix="!",
            initial_channels=[channel_name]
        )

        print("⚙️ Chargement du Modérateur ML...")
        self.moderator = TextModerator()

        print("🤖 Chargement du module LLM Qwen...")
        self.llm = LLMResponder(model_name="qwen2.5:3b")

    async def event_ready(self):
        print("\n==================================================")
        print(f"✅ BOT CONNECTÉ ! Pseudo : {self.nick}")
        print(f"📺 Connecté au tchat de : {channel_name}")
        print("💬 En attente de messages dans le tchat...")
        print("==================================================\n")

    async def event_message(self, message):
        # ⚠️ NOTE : Si tu testes depuis le compte du bot lui-même, message.echo sera True
        # Pour voir tes propres tests si tu utilises le compte du bot, commente temporairement la ligne ci-dessous :
        if message.echo:
            return

        username = message.author.name
        content = message.content.strip()

        if not content:
            return

        # 📩 LOG DE CHACUN DES MESSAGES REÇUS
        print(f"💬 [TCHAT] @{username}: {content}")

        # 1. ANALYSE ML DU MESSAGE
        mod_result = self.moderator.analyze(content)
        action = mod_result["action"]
        reason = mod_result.get("reason", "N/A")

        # LOG DÉTAILLÉ DE L'ACTION DU MODÉRATEUR
        if action == "ALLOW":
            print(f"   🟢 -> Statut: Autorisé (Sain)")

        elif action == "WARNING":
            print(f"   ⚠️ -> Statut: Avertissement ({reason})")

        elif action == "SPAM":
            print(f"   🚫 -> Statut: Spam détecté ({reason})")

        elif action == "BAN_DIRECT":
            print(f"   ⛔ -> Statut: BAN DÉTECTÉ ! Motif: {reason}")

            # 1. APPLICATION DU BAN SUR TWITCH
            try:
                # Envoi de la commande de ban native Twitch via le tchat
                await message.channel.send(f"/ban {username} {reason}")
                print(f"   🔨 [TWITCH BAN] Ordre de ban envoyé pour @{username}")

                # Si tu préfères un Timeout de 24h à la place :
                # await message.channel.send(f"/timeout {username} 86400 {reason}")
            except Exception as e:
                print(f"   ⚠️ Impossible d'envoyer l'ordre de ban pour @{username} : {e}")

            # 2. GÉNÉRATION ET ENVOI DE LA VANNE SALÉE PAR QWEN
            print(f"   🤖 -> Génération de la réplique Qwen...")

            loop = asyncio.get_event_loop()
            ban_reply = await loop.run_in_executor(
                None, self.llm.generate_response, username, content
            )

            if ban_reply:
                reply_msg = f"@{username} {ban_reply}"
                print(f"   📢 [ENVOI CHAT] {reply_msg}")
                await message.channel.send(reply_msg)
            else:
                fallback = f"@{username} Direction le compost ! 🗑️"
                print(f"   📢 [ENVOI CHAT FALLBACK] {fallback}")
                await message.channel.send(fallback)

        await self.handle_commands(message)

if __name__ == "__main__":
    bot = TwitchBot()
    bot.run()