token = "fuckyou"

import discord
from discord.ext import commands
from discord import app_commands
import time
from datetime import date, timedelta
import sqlite3
import asyncio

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
cursor.execute('''
    CREATE TABLE IF NOT EXISTS guild_settings (
        guild_id INTEGER PRIMARY KEY,
        language TEXT DEFAULT 'fr'
    )
''')
db.commit()


intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

# --- TRADUCTIONS ---
translations = {
    'ping': {'fr': 'Pong! 🏓', 'en': 'Pong! 🏓'},
    'rick': {'fr': 'Miam.\nhttps://www.youtube.com/watch?v=dQw4w9WgXcQ', 'en': 'Yum.\nhttps://www.youtube.com/watch?v=dQw4w9WgXcQ'},
    'announcement': {'fr': 'TWITTER.COM ANNOUNCEMENT???.\nhttps://youtu.be/fueRUi5AWWQ', 'en': 'TWITTER.COM ANNOUNCEMENT???.\nhttps://youtu.be/fueRUi5AWWQ'},
    'calinsophie': {'fr': 'Gros câlin pour <@598434779804860419>! 💕', 'en': 'Big hug for <@598434779804860419>! 💕'},
    'calingustave': {'fr': 'Gros câlin pour <@1197278593865220108>! 🧸', 'en': 'Big hug for <@1197278593865220108>! 🧸'},
    'hug_none': {'fr': '💝 {user} a besoin d\'un câlin... Je t\'en fais un énorme ! *calin*', 'en': '💝 {user} needs a hug... Here\'s a huge one! *hug*'},
    'hug_bot': {'fr': 'Oh... Merci {user} ! *gros calin*', 'en': 'Oh... Thank you {user}! *big hug*'},
    'hug_user': {'fr': '🤗 {user} fait un gros câlin à {target}!', 'en': '🤗 {user} gives a big hug to {target}!'},
    'boop_none': {'fr': '✨ {user} P\'tit boop sur ton p\'tit snout! *boop*', 'en': '✨ {user} Little boop on your snout! *boop*'},
    'boop_bot': {'fr': '💕 Oh! Boop pour toi aussi, {user} ! *boop*', 'en': '💕 Oh! Boop for you too, {user}! *boop*'},
    'boop_user': {'fr': '⭐︎ {user} fait un boop à {target}!', 'en': '⭐︎ {user} boops {target}!'},
    'sophie_me_success': {'fr': 'Rôle Sophie attribué ! ✨', 'en': 'Sophie role assigned! ✨'},
    'sophie_me_error': {'fr': 'Erreur : Mon rôle est trop bas dans la liste !', 'en': 'Error: My role is too low in the list!'},
    'sophie_me_notfound': {'fr': 'Le rôle \'Sophie\' n\'existe pas.', 'en': 'The \'Sophie\' role doesn\'t exist.'},
    'sophie_me_noperms': {'fr': 'Désolé, tu n\'es pas l\'élu(e). ⛔', 'en': 'Sorry, you\'re not the chosen one. ⛔'},
    'no_permission': {'fr': '❌ Tu n\'as pas la permission.', 'en': '❌ You don\'t have permission.'},
    'no_permission_manage_guild': {'fr': '❌ Tu n\'as pas la permission pour gérer le serveur.', 'en': '❌ You don\'t have permission to manage the server.'},
    'language_invalid': {'fr': '❌ Langue invalide. Utilise \'fr\' ou \'en\'.', 'en': '❌ Invalid language. Use \'fr\' or \'en\'.'},
    'language_fr': {'fr': '🇫🇷 Langue changée en français !', 'en': '🇫🇷 Language changed to French!'},
    'language_en': {'fr': '🇬🇧 Language changed to English!', 'en': '🇬🇧 Language changed to English!'},
    'no_emoji_perms': {'fr': '❌ Tu n\'as pas la permission pour gérer les emojis.', 'en': '❌ You don\'t have permission to manage emojis.'},
    'no_image': {'fr': '❌ Ce message n\'a pas d\'image attachée.', 'en': '❌ This message doesn\'t have an image attached.'},
    'not_image': {'fr': '❌ L\'attachement n\'est pas une image.', 'en': '❌ The attachment is not an image.'},
    'emoji_created': {'fr': '✨ Emoji {emoji} créé avec succès !', 'en': '✨ Emoji {emoji} created successfully!'},
    'no_sticker_perms': {'fr': '❌ Tu n\'as pas la permission pour gérer les stickers.', 'en': '❌ You don\'t have permission to manage stickers.'},
    'sticker_created': {'fr': '✨ Sticker **{name}** créé avec succès !', 'en': '✨ Sticker **{name}** created successfully!'},
    'no_streak': {'fr': 'Tu n\'as pas encore de série. Parle un peu pour commencer ! ✨', 'en': 'You don\'t have a streak yet. Start chatting! ✨'},
    'streak_info': {'fr': '🔥 Ta série actuelle : **{curr} jours** !\n🏆 Ton record : {best} jours.', 'en': '🔥 Your current streak: **{curr} days**!\n🏆 Your record: {best} days.'},
    'streak_first': {'fr': '✨ {user}, ta toute première série commence aujourd\'hui ! Bonne chance !', 'en': '✨ {user}, your very first streak starts today! Good luck!'},
    'streak_continue': {'fr': '🔥 Bravo {user} ! Ta série passe à **{days} jours** !', 'en': '🔥 Congrats {user}! Your streak is now **{days} days**!'},
    'streak_broken': {'fr': '💔 Oh non {user}... Ta série de **{days} jours** s\'est arrêtée. On repart à zéro !', 'en': '💔 Oh no {user}... Your streak of **{days} days** is broken. Starting over!'},
}

def get_message(key, guild_id, **kwargs):
    """Récupère un message traduit pour un serveur"""
    lang = get_server_language(guild_id)
    message = translations.get(key, {}).get(lang, translations.get(key, {}).get('fr', ''))
    # Remplacer les placeholders
    for k, v in kwargs.items():
        message = message.replace('{' + k + '}', str(v))
    return message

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
        await message.channel.send(get_message('streak_first', message.guild.id, user=message.author.mention))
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
            await message.channel.send(get_message('streak_continue', message.guild.id, user=message.author.mention, days=new_streak))
        else:
            # Streak brisée
            cursor.execute("UPDATE users SET streak = 1, last_date = ? WHERE user_id = ?",
                           (str(today), user_id))
            await message.channel.send(get_message('streak_broken', message.guild.id, user=message.author.mention, days=current_streak))

    db.commit()
    await bot.process_commands(message)

@bot.event
async def on_ready():
    print(f'✅ Connecté : {bot.user.name}')
    try:
        # Nettoyer les anciennes commandes
        import aiohttp
        headers = {"Authorization": f"Bot {token}"}
        
        # Supprimer les commandes de serveur obsolètes
        async with aiohttp.ClientSession() as session:
            # Récupérer les commandes actuelles du serveur
            url = f"https://discord.com/api/v10/applications/{bot.application_id}/guilds/{MY_GUILD.id}/commands"
            async with session.get(url, headers=headers) as resp:
                if resp.status == 200:
                    old_commands = await resp.json()
                    # Obtenir les noms des commandes actuelles du bot
                    current_command_names = {cmd.name for cmd in bot.tree.get_commands()}
                    
                    # Supprimer les commandes qui n'existent plus
                    for cmd in old_commands:
                        if cmd['name'] not in current_command_names:
                            delete_url = f"https://discord.com/api/v10/applications/{bot.application_id}/guilds/{MY_GUILD.id}/commands/{cmd['id']}"
                            async with session.delete(delete_url, headers=headers) as del_resp:
                                if del_resp.status == 204:
                                    print(f"🗑️ Commande obsolète supprimée : {cmd['name']}")
        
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
    await interaction.response.send_message(get_message('ping', interaction.guild.id))

@bot.tree.command(name="rick", description="Miam.")
async def rick(interaction: discord.Interaction):
    await interaction.response.send_message(get_message('rick', interaction.guild.id))

@bot.tree.command(name="announcement", description="TWITTER.COM ANNOUNCEMENT???")
async def announcement(interaction: discord.Interaction):
    await interaction.response.send_message(get_message('announcement', interaction.guild.id))

@bot.tree.command(name="calinsophie", description="Un gros câlin pour Sophie")
async def calinsophie(interaction: discord.Interaction):
    await interaction.response.send_message(get_message('calinsophie', interaction.guild.id))

@bot.tree.command(name="calingustave", description="Un gros câlin pour Gustave")
async def calingustave(interaction: discord.Interaction):
    await interaction.response.send_message(get_message('calingustave', interaction.guild.id))

@bot.tree.command(name="hug", description="Faire un câlin à quelqu'un")
@app_commands.describe(membre="La personne à qui faire un câlin")
async def hug(interaction: discord.Interaction, membre: discord.Member = None):
    if membre is None:
        await interaction.response.send_message(get_message('hug_none', interaction.guild.id, user=interaction.user.mention))
    elif membre == bot.user:
        await interaction.response.send_message(get_message('hug_bot', interaction.guild.id, user=interaction.user.mention))
    else:
        await interaction.response.send_message(get_message('hug_user', interaction.guild.id, user=interaction.user.mention, target=membre.mention))

@bot.tree.command(name="boop", description="Faire un boop !")
@app_commands.describe(membre="La personne à booper")
async def boop(interaction: discord.Interaction, membre: discord.Member = None):
    if membre is None:
        await interaction.response.send_message(get_message('boop_none', interaction.guild.id, user=interaction.user.mention))
    elif membre == bot.user:
        await interaction.response.send_message(get_message('boop_bot', interaction.guild.id, user=interaction.user.mention))
    else:
        await interaction.response.send_message(get_message('boop_user', interaction.guild.id, user=interaction.user.mention, target=membre.mention))

@bot.tree.command(name="sophie_me", description="Donne le rôle Sophie (Réservé et non fonctionel, pour les modos uniquement)")
async def sophie_me(interaction: discord.Interaction):
    if interaction.user.id == 1281960819327893524:
        role = discord.utils.get(interaction.guild.roles, name="Sophie")
        if role:
            try:
                await interaction.user.add_roles(role)
                await interaction.response.send_message(get_message('sophie_me_success', interaction.guild.id), ephemeral=True)
            except discord.Forbidden:
                await interaction.response.send_message(get_message('sophie_me_error', interaction.guild.id), ephemeral=True)
        else:
            await interaction.response.send_message(get_message('sophie_me_notfound', interaction.guild.id), ephemeral=True)
    else:
        await interaction.response.send_message(get_message('sophie_me_noperms', interaction.guild.id), ephemeral=True)

@bot.tree.command(name="cmds", description="Liste des commandes")
async def cmds(interaction: discord.Interaction):
    await interaction.response.send_message("Voici les commandes : `ping, rick, announcement, calinsophie, calingustave, hug, boop, sophie_me, itstartswith, clairobscur, streak, addemoji, renameemoji, deleteemoji, addsticker, deletesticker, setlanguage`")


# --- UTILITAIRES ---

def get_server_language(guild_id):
    cursor.execute("SELECT language FROM guild_settings WHERE guild_id = ?", (guild_id,))
    result = cursor.fetchone()
    return result[0] if result else 'fr'

def set_server_language(guild_id, language):
    # Vérifier si le serveur existe déjà
    cursor.execute("SELECT guild_id FROM guild_settings WHERE guild_id = ?", (guild_id,))
    exists = cursor.fetchone()
    
    if exists:
        cursor.execute("UPDATE guild_settings SET language = ? WHERE guild_id = ?", (language, guild_id))
    else:
        cursor.execute("INSERT INTO guild_settings (guild_id, language) VALUES (?, ?)", (guild_id, language))
    
    db.commit()


@bot.tree.command(name="setlanguage", description="Changer la langue du bot")
@app_commands.describe(langue="fr pour français, en pour anglais")
async def setlanguage(interaction: discord.Interaction, langue: str):
    if not interaction.user.guild_permissions.manage_guild:
        await interaction.response.send_message(get_message('no_permission_manage_guild', interaction.guild.id), ephemeral=True)
        return
    
    if langue.lower() not in ['fr', 'en']:
        await interaction.response.send_message(get_message('language_invalid', interaction.guild.id), ephemeral=True)
        return
    
    set_server_language(interaction.guild.id, langue.lower())
    
    if langue.lower() == 'fr':
        await interaction.response.send_message(get_message('language_fr', interaction.guild.id), ephemeral=True)
    else:
        await interaction.response.send_message(get_message('language_en', interaction.guild.id), ephemeral=True)


@bot.tree.command(name="clairobscur", description="Là je suis OUAIIIIIIS...")
async def clairobscur(interaction: discord.Interaction):
    await interaction.response.send_message("Là je suis OUAIIIIIIS")
    
    await asyncio.sleep(1)
    await interaction.followup.send("mais parfois je suis BOUUUUUUH")
    
    await asyncio.sleep(1.5)
    await interaction.followup.send("mais le OUAIIIIIIS")
    
    await asyncio.sleep(0.8)
    await interaction.followup.send("contrebalance le BOUUUUUH")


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


# --- GESTION DES EMOJIS ET STICKERS ---

@bot.tree.command(name="streak", description="Affiche ta série de messages actuelle !")
async def streak(interaction: discord.Interaction):
    cursor.execute("SELECT streak, best_streak FROM users WHERE user_id = ?", (interaction.user.id,))
    data = cursor.fetchone()
    
    if data:
        curr, best = data
        await interaction.response.send_message(get_message('streak_info', interaction.guild.id, curr=curr, best=best))
    else:
        await interaction.response.send_message(get_message('no_streak', interaction.guild.id))


# --- GESTION DES EMOJIS ET STICKERS ---

@bot.tree.command(name="addemoji", description="Ajouter un emoji personnalisé à partir d'une image")
@app_commands.describe(
    nom="Le nom de l'emoji",
    image="L'image ou l'URL pour créer l'emoji"
)
async def addemoji(interaction: discord.Interaction, nom: str, image: str = None):
    # Vérifier les permissions
    if not interaction.user.guild_permissions.manage_guild:
        await interaction.response.send_message(get_message('no_emoji_perms', interaction.guild.id), ephemeral=True)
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
        await interaction.followup.send(get_message('emoji_created', interaction.guild.id, emoji=emoji), ephemeral=True)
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
        await interaction.response.send_message(get_message('no_sticker_perms', interaction.guild.id), ephemeral=True)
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
        await interaction.followup.send(get_message('sticker_created', interaction.guild.id, name=nom), ephemeral=True)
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