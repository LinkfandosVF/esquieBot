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
        bot.tree.copy_global_to(guild=MY_GUILD)
        synced = await bot.tree.sync(guild=MY_GUILD)
        print(f"🔗 {len(synced)} slash commandes synchronisées !")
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


bot.run(token)