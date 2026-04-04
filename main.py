token = "fuckyou"

import discord
from discord.ext import commands
from discord import app_commands
import time
from datetime import date, timedelta
import sqlite3

# Connexion et création de la table
db = sqlite3.connect('data.db')
cursor = db.cursor()
cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY,
        streak INTEGER DEFAULT 0,
        last_date TEXT,
        best_streak INTEGER DEFAULT 0
    )
''')
db.commit()


intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

# ID de ton serveur pour la synchro instantanée
MY_GUILD = discord.Object(id=1443022655359029374)
@bot.event
async def on_message(message):
    if message.author.bot: return

    user_id = message.author.id
    today = date.today()
    yesterday = today - timedelta(days=1)

    cursor.execute("SELECT streak, last_date, best_streak FROM users WHERE user_id = ?", (user_id,))
    data = cursor.fetchone()

    if data is None:
        cursor.execute("INSERT INTO users (user_id, streak, last_date, best_streak) VALUES (?, ?, ?, ?)",
                       (user_id, 1, str(today), 1))
        # Optionnel : petit message de bienvenue pour la première streak
        await message.channel.send(f"✨ {message.author.mention}, ta toute première série commence aujourd'hui ! Bonne chance !")
    else:
        current_streak, last_date_str, best_streak = data
        
        if last_date_str == str(today):
            pass 
        elif last_date_str == str(yesterday):
            new_streak = current_streak + 1
            new_best = max(new_streak, best_streak)
            cursor.execute("UPDATE users SET streak = ?, last_date = ?, best_streak = ? WHERE user_id = ?",
                           (new_streak, str(today), new_best, user_id))
            
            # Annonce du renouvellement
            await message.channel.send(f"🔥 Bravo {message.author.mention} ! Ta série passe à **{new_streak} jours** !")
        else:
            # Streak brisée
            cursor.execute("UPDATE users SET streak = 1, last_date = ? WHERE user_id = ?",
                           (str(today), user_id))
            await message.channel.send(f"💔 Oh non {message.author.mention}... Ta série de **{current_streak} jours** s'est arrêtée. On repart à zéro !")

    db.commit()
    await bot.process_commands(message)

@bot.event
async def on_ready():
    print(f'✅ Connecté : {bot.user.name}')
    try:
        # Synchroniser globalement (tous les serveurs)
        synced_global = await bot.tree.sync()
        print(f"🌍 {len(synced_global)} commandes globales synchronisées !")
        
        # Synchroniser aussi pour le serveur spécifique (pour les changements immédiats)
        bot.tree.copy_global_to(guild=MY_GUILD)
        synced_guild = await bot.tree.sync(guild=MY_GUILD)
        print(f"🔗 {len(synced_guild)} commandes pour le serveur synchronisées !")
    except Exception as e:
        print(f"Erreur synchro : {e}")

@bot.event
async def on_member_join(member):
    channel = bot.get_partial_messageable(1443022656528973972)
    if channel:
        await channel.send(f"Bienvenue {member.name}!!!!! Pense à passer par les ⁠𝙑𝙚𝙨𝙩𝙞𝙖𝙞𝙧𝙚𝙨 pour compléter tes rôles !! Et profites-en pour faire un tour du serveur, on espère que tu te plairas ici! =)")

# --- SLASH COMMANDS ---

@bot.tree.command(name="ping", description="Répond par Pong!")
async def ping(interaction: discord.Interaction):
    await interaction.response.send_message("Pong! 🏓")

@bot.tree.command(name="rick", description="Miam.")
async def rick(interaction: discord.Interaction):
    await interaction.response.send_message("Miam.\nhttps://www.youtube.com/watch?v=dQw4w9WgXcQ")

@bot.tree.command(name="announcement", description="TWITTER.COM ANNOUNCEMENT???")
async def announcement(interaction: discord.Interaction):
    await interaction.response.send_message("TWITTER.COM ANNOUNCEMENT???.\nhttps://youtu.be/fueRUi5AWWQ")

@bot.tree.command(name="calinsophie", description="Un gros câlin pour Sophie")
async def calinsophie(interaction: discord.Interaction):
    await interaction.response.send_message("Gros câlin pour <@598434779804860419>! 💕")

@bot.tree.command(name="calingustave", description="Un gros câlin pour Gustave")
async def calingustave(interaction: discord.Interaction):
    await interaction.response.send_message("Gros câlin pour <@1197278593865220108>! 🧸")

@bot.tree.command(name="calin", description="Faire un câlin à quelqu'un")
@app_commands.describe(membre="La personne à qui faire un câlin")
async def calin(interaction: discord.Interaction, membre: discord.Member = None):
    if membre is None:
        await interaction.response.send_message(f"💝 {interaction.user.mention} a besoin d'un câlin... Je t'en fais un énorme ! *calin*")
    elif membre == bot.user:
        await interaction.response.send_message(f"Oh... Merci {interaction.user.mention} ! *gros calin*")
    else:
        await interaction.response.send_message(f"🤗 {interaction.user.mention} fait un gros câlin à {membre.mention} !")

@bot.tree.command(name="boop", description="Faire un boop !")
@app_commands.describe(membre="La personne à booper")
async def boop(interaction: discord.Interaction, membre: discord.Member = None):
    if membre is None:
        await interaction.response.send_message(f"✨ {interaction.user.mention} P'tit boop sur ton p'tit snout! *boop*")
    elif membre == bot.user:
        await interaction.response.send_message(f"💕 Oh! Boop pour toi aussi, {interaction.user.mention} ! *boop*")
    else:
        await interaction.response.send_message(f"⭐︎ {interaction.user.mention} fait un boop à {membre.mention}!")

@bot.tree.command(name="sophie_me", description="Donne le rôle Sophie (Réservé et non fonctionel, pour les modos uniquement)")
async def sophie_me(interaction: discord.Interaction):
    if interaction.user.id == 1281960819327893524:
        role = discord.utils.get(interaction.guild.roles, name="Sophie")
        if role:
            try:
                await interaction.user.add_roles(role)
                await interaction.response.send_message("Rôle Sophie attribué ! ✨", ephemeral=True)
            except discord.Forbidden:
                await interaction.response.send_message("Erreur : Mon rôle est trop bas dans la liste !", ephemeral=True)
        else:
            await interaction.response.send_message("Le rôle 'Sophie' n'existe pas.", ephemeral=True)
    else:
        await interaction.response.send_message("Désolé, tu n'es pas l'élu(e). ⛔", ephemeral=True)

@bot.tree.command(name="cmds", description="Liste des commandes")
async def cmds(interaction: discord.Interaction):
    await interaction.response.send_message("Voici les commandes : `ping, rick, announcement, calinsophie, calingustave, calin, boop, sophie_me`")


import asyncio # N'oublie pas d'importer ça en haut de ton fichier !

@bot.tree.command(name="itstartswith", description="IT STARTS WITH")
async def itstartswith(interaction: discord.Interaction):
    # Première réponse obligatoire
    await interaction.response.send_message("One thing,")
    
    # Pour les suivantes, on utilise followup et asyncio.sleep
    await asyncio.sleep(0.5)
    await interaction.followup.send("I don't know why")
    
    await asyncio.sleep(1)
    await interaction.followup.send("It doesn't even matter how hard you try")
    
    await asyncio.sleep(1.5)
    await interaction.followup.send("Keep that in mind, I designed this rhyme")
    
    await asyncio.sleep(3)
    await interaction.followup.send("To explain in due time")
    
    await asyncio.sleep(0.6)
    await interaction.followup.send("### ALL I KNOW")

@bot.tree.command(name="streak", description="Affiche ta série de messages actuelle !")
async def streak(interaction: discord.Interaction):
    cursor.execute("SELECT streak, best_streak FROM users WHERE user_id = ?", (interaction.user.id,))
    data = cursor.fetchone()
    
    if data:
        curr, best = data
        await interaction.response.send_message(f"🔥 Ta série actuelle : **{curr} jours** !\n🏆 Ton record : {best} jours.")
    else:
        await interaction.response.send_message("Tu n'as pas encore de série. Parle un peu pour commencer ! ✨")


# --- GESTION DES EMOJIS ET STICKERS ---

@bot.tree.command(name="addemoji", description="Ajouter un emoji personnalisé à partir d'une image")
@app_commands.describe(
    nom="Le nom de l'emoji",
    image="L'image ou l'URL pour créer l'emoji"
)
async def addemoji(interaction: discord.Interaction, nom: str, image: str = None):
    # Vérifier les permissions
    if not interaction.user.guild_permissions.manage_guild:
        await interaction.response.send_message("❌ Tu n'as pas la permission pour gérer les emojis.", ephemeral=True)
        return
    
    await interaction.response.defer(ephemeral=True)
    
    image_data = None
    
    # Essayer de récupérer l'image depuis une URL
    if image:
        try:
            import aiohttp
            async with aiohttp.ClientSession() as session:
                async with session.get(image) as resp:
                    if resp.status == 200:
                        image_data = await resp.read()
                    else:
                        await interaction.followup.send("❌ Impossible de télécharger l'image depuis cette URL.", ephemeral=True)
                        return
        except Exception as e:
            await interaction.followup.send(f"❌ Erreur lors du téléchargement : {e}", ephemeral=True)
            return
    
    if not image_data:
        await interaction.followup.send("❌ Aucune image fournie. Ajoute une URL.", ephemeral=True)
        return
    
    # Vérifier le format d'image (PNG ou JPG)
    if not (image_data[:8] == b'\x89PNG\r\n\x1a\n' or image_data[:3] == b'\xff\xd8\xff'):
        await interaction.followup.send("❌ Format d'image invalide. Utilise PNG ou JPG.", ephemeral=True)
        return
    
    # Créer l'emoji
    try:
        emoji = await interaction.guild.create_custom_emoji(name=nom, image=image_data)
        await interaction.followup.send(f"✨ Emoji {emoji} créé avec succès !", ephemeral=True)
    except ValueError as e:
        await interaction.followup.send(f"❌ Erreur image : {str(e)}", ephemeral=True)
    except discord.errors.InvalidArgument:
        await interaction.followup.send("❌ Erreur : le nom de l'emoji doit être entre 2 et 32 caractères.", ephemeral=True)
    except discord.Forbidden:
        await interaction.followup.send("❌ Je n'ai pas la permission pour créer des emojis.", ephemeral=True)
    except Exception as e:
        await interaction.followup.send(f"❌ Erreur : {e}", ephemeral=True)


@bot.tree.command(name="renameemoji", description="Renommer un emoji personnalisé")
@app_commands.describe(
    emoji="L'emoji à renommer (ex: :emoji:)",
    nouveau_nom="Le nouveau nom"
)
async def renameemoji(interaction: discord.Interaction, emoji: str, nouveau_nom: str):
    # Vérifier les permissions
    if not interaction.user.guild_permissions.manage_guild:
        await interaction.response.send_message("❌ Tu n'as pas la permission pour gérer les emojis.", ephemeral=True)
        return
    
    await interaction.response.defer(ephemeral=True)
    
    # Parser l'emoji (format: <:name:id> ou :name:)
    emoji_obj = None
    
    # Essayer de parser depuis le format Discord
    if emoji.startswith('<:') and emoji.endswith('>'):
        emoji_id = int(emoji.split(':')[2].rstrip('>'))
        emoji_obj = discord.utils.get(interaction.guild.emojis, id=emoji_id)
    elif emoji.startswith(':') and emoji.endswith(':'):
        emoji_name = emoji[1:-1]
        emoji_obj = discord.utils.get(interaction.guild.emojis, name=emoji_name)
    else:
        # Essayer comme simple ID
        try:
            emoji_id = int(emoji)
            emoji_obj = discord.utils.get(interaction.guild.emojis, id=emoji_id)
        except ValueError:
            pass
    
    if not emoji_obj:
        await interaction.followup.send("❌ Cet emoji n'existe pas ou n'appartient pas à ce serveur.", ephemeral=True)
        return
    
    # Renommer
    try:
        await emoji_obj.edit(name=nouveau_nom)
        await interaction.followup.send(f"✨ L'emoji a été renommé en **{nouveau_nom}** !", ephemeral=True)
    except discord.errors.InvalidArgument:
        await interaction.followup.send("❌ Le nouveau nom doit être entre 2 et 32 caractères.", ephemeral=True)
    except discord.Forbidden:
        await interaction.followup.send("❌ Je n'ai pas la permission pour modifier cet emoji.", ephemeral=True)
    except Exception as e:
        await interaction.followup.send(f"❌ Erreur : {e}", ephemeral=True)


@bot.tree.command(name="deleteemoji", description="Supprimer un emoji personnalisé")
@app_commands.describe(emoji="L'emoji à supprimer (ex: :emoji:)")
async def deleteemoji(interaction: discord.Interaction, emoji: str):
    # Vérifier les permissions
    if not interaction.user.guild_permissions.manage_guild:
        await interaction.response.send_message("❌ Tu n'as pas la permission pour gérer les emojis.", ephemeral=True)
        return
    
    await interaction.response.defer(ephemeral=True)
    
    # Parser l'emoji (format: <:name:id> ou :name:)
    emoji_obj = None
    
    # Essayer de parser depuis le format Discord
    if emoji.startswith('<:') and emoji.endswith('>'):
        emoji_id = int(emoji.split(':')[2].rstrip('>'))
        emoji_obj = discord.utils.get(interaction.guild.emojis, id=emoji_id)
    elif emoji.startswith(':') and emoji.endswith(':'):
        emoji_name = emoji[1:-1]
        emoji_obj = discord.utils.get(interaction.guild.emojis, name=emoji_name)
    else:
        # Essayer comme simple ID
        try:
            emoji_id = int(emoji)
            emoji_obj = discord.utils.get(interaction.guild.emojis, id=emoji_id)
        except ValueError:
            pass
    
    if not emoji_obj:
        await interaction.followup.send("❌ Cet emoji n'existe pas ou n'appartient pas à ce serveur.", ephemeral=True)
        return
    
    # Supprimer
    try:
        emoji_name = emoji_obj.name
        await emoji_obj.delete()
        await interaction.followup.send(f"✨ L'emoji **{emoji_name}** a été supprimé.", ephemeral=True)
    except discord.Forbidden:
        await interaction.followup.send("❌ Je n'ai pas la permission pour supprimer cet emoji.", ephemeral=True)
    except Exception as e:
        await interaction.followup.send(f"❌ Erreur : {e}", ephemeral=True)


@bot.tree.command(name="addsticker", description="Ajouter un sticker personnalisé au serveur")
@app_commands.describe(
    nom="Le nom du sticker",
    emoji_tag="L'emoji associé au sticker",
    image="L'URL pour créer le sticker"
)
async def addsticker(interaction: discord.Interaction, nom: str, emoji_tag: str, image: str):
    # Vérifier les permissions
    if not interaction.user.guild_permissions.manage_guild:
        await interaction.response.send_message("❌ Tu n'as pas la permission pour gérer les stickers.", ephemeral=True)
        return
    
    await interaction.response.defer(ephemeral=True)
    
    image_data = None
    
    # Récupérer l'image depuis l'URL
    try:
        import aiohttp
        async with aiohttp.ClientSession() as session:
            async with session.get(image) as resp:
                if resp.status == 200:
                    image_data = await resp.read()
                else:
                    await interaction.followup.send("❌ Impossible de télécharger l'image depuis cette URL.", ephemeral=True)
                    return
    except Exception as e:
        await interaction.followup.send(f"❌ Erreur lors du téléchargement : {e}", ephemeral=True)
        return
    
    if not image_data:
        await interaction.followup.send("❌ Aucune image valide trouvée.", ephemeral=True)
        return
    
    # Vérifier le format d'image (PNG ou JPG)
    if not (image_data[:8] == b'\x89PNG\r\n\x1a\n' or image_data[:3] == b'\xff\xd8\xff'):
        await interaction.followup.send("❌ Format d'image invalide. Utilise PNG ou JPG.", ephemeral=True)
        return
    
    # Créer le sticker
    try:
        sticker = await interaction.guild.create_sticker(
            name=nom,
            description="Sticker personnalisé",
            emoji=emoji_tag,
            file=discord.File(fp=__import__('io').BytesIO(image_data), filename="sticker.png")
        )
        await interaction.followup.send(f"✨ Sticker **{nom}** créé avec succès !", ephemeral=True)
    except ValueError as e:
        await interaction.followup.send(f"❌ Erreur image : {str(e)}", ephemeral=True)
    except discord.errors.InvalidArgument as e:
        await interaction.followup.send(f"❌ Erreur : {e}", ephemeral=True)
    except discord.Forbidden:
        await interaction.followup.send("❌ Je n'ai pas la permission pour créer des stickers.", ephemeral=True)
    except Exception as e:
        await interaction.followup.send(f"❌ Erreur : {e}", ephemeral=True)


@bot.tree.command(name="deletesticker", description="Supprimer un sticker personnalisé")
@app_commands.describe(nom_sticker="Le nom du sticker à supprimer")
async def deletesticker(interaction: discord.Interaction, nom_sticker: str):
    # Vérifier les permissions
    if not interaction.user.guild_permissions.manage_guild:
        await interaction.response.send_message("❌ Tu n'as pas la permission pour gérer les stickers.", ephemeral=True)
        return
    
    await interaction.response.defer(ephemeral=True)
    
    # Trouver le sticker
    sticker_to_delete = None
    for sticker in await interaction.guild.stickers():
        if sticker.name.lower() == nom_sticker.lower():
            sticker_to_delete = sticker
            break
    
    if not sticker_to_delete:
        await interaction.followup.send(f"❌ Aucun sticker nommé **{nom_sticker}** trouvé.", ephemeral=True)
        return
    
    # Supprimer le sticker
    try:
        await sticker_to_delete.delete()
        await interaction.followup.send(f"✨ Le sticker **{nom_sticker}** a été supprimé.", ephemeral=True)
    except discord.Forbidden:
        await interaction.followup.send("❌ Je n'ai pas la permission pour supprimer ce sticker.", ephemeral=True)
    except Exception as e:
        await interaction.followup.send(f"❌ Erreur : {e}", ephemeral=True)


# --- CONTEXT MENUS ---

@bot.tree.context_menu(name="Créer emoji")
async def create_emoji_context(interaction: discord.Interaction, message: discord.Message):
    # Vérifier les permissions
    if not interaction.user.guild_permissions.manage_guild:
        await interaction.response.send_message("❌ Tu n'as pas la permission pour gérer les emojis.", ephemeral=True)
        return
    
    # Vérifier qu'il y a des attachments
    if not message.attachments:
        await interaction.response.send_message("❌ Ce message n'a pas d'image attachée.", ephemeral=True)
        return
    
    # Récupérer la première image
    attachment = message.attachments[0]
    
    # Vérifier que c'est une image
    if not attachment.content_type or not attachment.content_type.startswith('image/'):
        await interaction.response.send_message("❌ L'attachement n'est pas une image.", ephemeral=True)
        return
    
    # Modal pour demander le nom
    class EmojiNameModal(discord.ui.Modal, title="Nom de l'emoji"):
        emoji_name = discord.ui.TextInput(label="Nom", placeholder="Entre 2 et 32 caractères", max_length=32, min_length=2)
        
        async def on_submit(self, modal_interaction: discord.Interaction):
            await modal_interaction.response.defer(ephemeral=True)
            
            nom = self.emoji_name.value
            image_data = await attachment.read()
            
            # Vérifier le format
            if not (image_data[:8] == b'\x89PNG\r\n\x1a\n' or image_data[:3] == b'\xff\xd8\xff'):
                await modal_interaction.followup.send("❌ Format d'image invalide. Utilise PNG ou JPG.", ephemeral=True)
                return
            
            # Créer l'emoji
            try:
                emoji = await interaction.guild.create_custom_emoji(name=nom, image=image_data)
                await modal_interaction.followup.send(f"✨ Emoji {emoji} créé avec succès !", ephemeral=True)
            except ValueError as e:
                await modal_interaction.followup.send(f"❌ Erreur image : {str(e)}", ephemeral=True)
            except discord.errors.InvalidArgument:
                await modal_interaction.followup.send("❌ Le nom doit être entre 2 et 32 caractères.", ephemeral=True)
            except discord.Forbidden:
                await modal_interaction.followup.send("❌ Je n'ai pas la permission pour créer des emojis.", ephemeral=True)
            except Exception as e:
                await modal_interaction.followup.send(f"❌ Erreur : {e}", ephemeral=True)
    
    await interaction.response.send_modal(EmojiNameModal())


bot.run(token)