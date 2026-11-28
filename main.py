# ============ TICKET POLOS - BUAT RISET ============

class TicketPolosModal(discord.ui.Modal, title="Order"):
    jumlah = discord.ui.TextInput(label="Jumlah Robux", placeholder="250")
    nama = discord.ui.TextInput(label="Nama Roblox", placeholder="nama_roblox_kamu")
    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.send_message(f"✅ Tes berhasil!\nJumlah: {self.jumlah.value}\nNama: {self.nama.value}", ephemeral=True)

class TicketPolosView(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label="VISEND", style=discord.ButtonStyle.primary, custom_id="polos_visend")
    async def visend(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(TicketPolosModal())

    @discord.ui.button(label="VILOG", style=discord.ButtonStyle.secondary, custom_id="polos_vilog")
    async def vilog(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(TicketPolosModal())

@bot.tree.command(name="tes_ticket", description="Tes ticket polos")
async def tes_ticket(interaction: discord.Interaction):
    await interaction.response.send_message("Panel tes ticket:", ephemeral=True)
    await interaction.channel.send("Ini panel ticket polos - coba pencet tombol dibawah:", view=TicketPolosView())
