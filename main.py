import discord
from discord.ext import commands
from discord import app_commands
import json
import os
from datetime import datetime, timedelta

DATA_FILE = "esoda_exoda.json"

if not os.path.exists(DATA_FILE):
    with open(DATA_FILE, "w") as f:
        json.dump([], f)

def load_data():
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

class EsodaExodaButtons(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="ΕΣΟΔΑ", style=discord.ButtonStyle.green)
    async def esoda(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("Γράψε πόσα € θέλεις να καταχωρήσεις ως ΕΣΟΔΑ:", ephemeral=True)
        def check(msg):
            return msg.author == interaction.user and msg.channel == interaction.channel
        msg = await bot.wait_for("message", check=check)
        try:
            amount = float(msg.content)
        except ValueError:
            await interaction.followup.send("Δεν είναι έγκυρο ποσό.", ephemeral=True)
            return
        data = load_data()
        data.append({"type": "income", "amount": amount, "time": datetime.now().isoformat()})
        save_data(data)
        await interaction.followup.send(f"Καταχωρήθηκαν {amount} € ως έσοδα.", ephemeral=True)

    @discord.ui.button(label="ΕΞΟΔΑ", style=discord.ButtonStyle.red)
    async def exoda(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("Γράψε πόσα € θέλεις να καταχωρήσεις ως ΕΞΟΔΑ:", ephemeral=True)
        def check(msg):
            return msg.author == interaction.user and msg.channel == interaction.channel
        msg = await bot.wait_for("message", check=check)
        try:
            amount = float(msg.content)
        except ValueError:
            await interaction.followup.send("Δεν είναι έγκυρο ποσό.", ephemeral=True)
            return
        data = load_data()
        data.append({"type": "expense", "amount": amount, "time": datetime.now().isoformat()})
        save_data(data)
        await interaction.followup.send(f"Καταχωρήθηκαν {amount} € ως έξοδα.", ephemeral=True)

def calculate_summary(days):
    data = load_data()
    now = datetime.now()
    filter_time = now - timedelta(days=days)
    income = 0
    expense = 0
    for entry in data:
        t = datetime.fromisoformat(entry["time"])
        if t >= filter_time:
            if entry["type"] == "income":
                income += entry["amount"]
            else:
                expense += entry["amount"]
    return income, expense, income - expense

@bot.tree.command(name="summary", description="Σύνοψη εσόδων/εξόδων για συγκεκριμένο διάστημα")
@app_commands.describe(period="1d, 1w, 1m, 3m, 6m, 1y")
async def summary(interaction: discord.Interaction, period: str):
    mapping = {"1d":1, "1w":7, "1m":30, "3m":90, "6m":180, "1y":365}
    if period not in mapping:
        await interaction.response.send_message("Επιλογές: 1d, 1w, 1m, 3m, 6m, 1y")
        return
    income, expense, total = calculate_summary(mapping[period])
    embed = discord.Embed(title="Σύνοψη", description=f"Περίοδος: {period}", color=discord.Color.blue())
    embed.add_field(name="ΕΣΟΔΑ", value=f"{income} €", inline=False)
    embed.add_field(name="ΕΞΟΔΑ", value=f"{expense} €", inline=False)
    embed.add_field(name="ΚΑΘΑΡΟ", value=f"{total} €", inline=False)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="panel", description="Εμφανίζει το πάνελ καταχώρησης εσόδων/εξόδων")
async def panel(interaction: discord.Interaction):
    await interaction.response.send_message("Επιλέξτε τι θέλετε να καταχωρήσετε:", view=EsodaExodaButtons(), ephemeral=False)

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"Bot logged in as {bot.user}")

import os
bot.run(os.getenv("TOKEN"))
