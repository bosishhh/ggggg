import discord
from discord.ext import commands
import json
import os

# Bot configuration
ADMIN_ID = 1362023234718924994
TOKEN = "MTQxMTY0NjU4NDU3OTY4NjQ0Mg.G-WLzO.6Y3ZeAmm25elvcAj3eyzedimLWSw_FPoFcf3NE"

# Bot setup
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix='/pyz ', intents=intents, help_command=None)

# Load/save configuration
def load_config():
    try:
        with open('bot_config.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {
            "welcome_channel": None,
            "goodbye_channel": None,
            "boost_channel": None,
            "welcome_embed": {
                "title": "Welcome to the server!",
                "description": "Thanks for joining {mention}! Please read the rules.",
                "color": "0x00ff00",
                "thumbnail": True
            },
            "goodbye_embed": {
                "title": "Goodbye!",
                "description": "{user} has left the server. We'll miss you!",
                "color": "0xff0000",
                "thumbnail": True
            },
            "boost_embed": {
                "title": "Server Boosted! 🚀",
                "description": "Thanks {mention} for boosting the server!",
                "color": "0xff69b4",
                "thumbnail": True
            },
            "self_roles": {}
        }

def save_config(config):
    with open('bot_config.json', 'w') as f:
        json.dump(config, f, indent=2)

config = load_config()

# Admin check decorator
def is_admin():
    def predicate(ctx):
        return ctx.author.id == ADMIN_ID
    return commands.check(predicate)

@bot.event
async def on_ready():
    print(f'{bot.user} is online!')
    await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.watching, name="/pyz | discord.gg/ARgrQS2s55"))

    # Sync slash commands
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} command(s)")
    except Exception as e:
        print(f"Failed to sync commands: {e}")

# Welcome event
@bot.event
async def on_member_join(member):
    if config["welcome_channel"]:
        channel = bot.get_channel(config["welcome_channel"])
        if channel:
            embed_data = config["welcome_embed"]
            embed = discord.Embed(
                title=embed_data["title"],
                description=embed_data["description"].format(mention=member.mention, user=member.name),
                color=int(embed_data["color"], 16) if isinstance(embed_data["color"], str) else embed_data["color"],
                timestamp=discord.utils.utcnow()
            )



            if embed_data.get("image"):
                embed.set_image(url=embed_data["image"])
            if embed_data["thumbnail"]:
                embed.set_thumbnail(url=member.avatar.url if member.avatar else member.default_avatar.url)

            embed.set_footer(text=f"{member.guild.name}", icon_url=bot.user.avatar.url)
            await channel.send(embed=embed)

# Goodbye event
@bot.event
async def on_member_remove(member):
    if config["goodbye_channel"]:
        channel = bot.get_channel(config["goodbye_channel"])
        if channel:
            embed_data = config["goodbye_embed"]
            embed = discord.Embed(
                title=embed_data["title"],
                description=embed_data["description"].format(mention=member.mention, user=member.name),
                color=int(embed_data["color"], 16) if isinstance(embed_data["color"], str) else embed_data["color"],
                timestamp=discord.utils.utcnow()
            )

            if embed_data.get("image"):
                embed.set_image(url=embed_data["image"])
            if embed_data["thumbnail"]:
                embed.set_thumbnail(url=member.avatar.url if member.avatar else member.default_avatar.url)

            embed.set_footer(text=f"{member.guild.name}", icon_url=bot.user.avatar.url)
            await channel.send(embed=embed)

# Boost event
@bot.event
async def on_member_update(before, after):
    if after.premium_since and not before.premium_since: # Check if member just started boosting
        if config["boost_channel"]:
            channel = bot.get_channel(config["boost_channel"])
            if channel:
                embed_data = config["boost_embed"]
                embed = discord.Embed(
                    title=embed_data["title"],
                    description=embed_data["description"].format(mention=after.mention, user=after.name),
                    color=int(embed_data["color"], 16) if isinstance(embed_data["color"], str) else embed_data["color"],
                    timestamp=discord.utils.utcnow()
                )

                if embed_data.get("image"):
                    embed.set_image(url=embed_data["image"])
                if embed_data["thumbnail"]:
                    embed.set_thumbnail(url=after.avatar.url if after.avatar else after.default_avatar.url)

                embed.set_footer(text=f"{after.guild.name}", icon_url=bot.user.avatar.url)
                await channel.send(embed=embed)

# Slash commands for configuration
@bot.tree.command(name="welcome", description="Send a welcome message to someone or set up welcome messages")
async def welcome_slash(interaction: discord.Interaction, user: discord.Member = None, channel: discord.TextChannel = None, title: str = None, description: str = None, color: str = None):
    # If user is provided, send welcome message to them
    if user:
        embed_data = config["welcome_embed"]
        embed = discord.Embed(
            title=embed_data["title"],
            description=embed_data["description"].format(mention=user.mention, user=user.name),
            color=int(embed_data["color"], 16) if isinstance(embed_data["color"], str) else embed_data["color"],
            timestamp=discord.utils.utcnow()
        )


        if embed_data.get("image"):
            embed.set_image(url=embed_data["image"])
        if embed_data["thumbnail"]:
            embed.set_thumbnail(url=user.avatar.url if user.avatar else user.default_avatar.url)

        embed.set_footer(text=f"{interaction.guild.name}", icon_url=bot.user.avatar.url)
        await interaction.response.send_message(embed=embed)
        return

    # Admin-only configuration options
    if interaction.user.id != ADMIN_ID:
        await interaction.response.send_message("❌ You don't have permission to use this command!", ephemeral=True)
        return

    if channel:
        config["welcome_channel"] = channel.id
        save_config(config)
        await interaction.response.send_message(f"Welcome channel set to {channel.mention}", ephemeral=True)
    elif title or description or color:
        if title:
            config["welcome_embed"]["title"] = title
        if description:
            config["welcome_embed"]["description"] = description
        if color:
            try:
                if color.startswith('#'):
                    color = color[1:]
                config["welcome_embed"]["color"] = color
            except:
                pass
        save_config(config)
        await interaction.response.send_message("Welcome embed updated!", ephemeral=True)
    else:
        embed_data = config["welcome_embed"]
        embed = discord.Embed(
            title=embed_data["title"],
            description=embed_data["description"].format(mention=interaction.user.mention, user=interaction.user.name),
            color=int(embed_data["color"], 16) if isinstance(embed_data["color"], str) else embed_data["color"],
            timestamp=discord.utils.utcnow()
        )
        if embed_data.get("image"):
            embed.set_image(url=embed_data["image"])
        if embed_data["thumbnail"]:
            embed.set_thumbnail(url=interaction.user.avatar.url if interaction.user.avatar else interaction.user.default_avatar.url)

        embed.set_footer(text=f"{interaction.guild.name}", icon_url=bot.user.avatar.url)
        await interaction.response.send_message("**Preview of Welcome Embed:**", embed=embed, ephemeral=True)

@bot.tree.command(name="set_welcome_channel", description="Set the welcome channel for new members")
@is_admin()
async def set_welcome_channel_slash(interaction: discord.Interaction, channel: discord.TextChannel):
    config["welcome_channel"] = channel.id
    save_config(config)
    await interaction.response.send_message(f"Welcome channel set to {channel.mention}", ephemeral=True)

@bot.tree.command(name="test_welcome", description="Test welcome message in configured channel")
@is_admin()
async def test_welcome_slash(interaction: discord.Interaction):
    if config["welcome_channel"]:
        channel = bot.get_channel(config["welcome_channel"])
        if channel:
            embed_data = config["welcome_embed"]
            embed = discord.Embed(
                title=embed_data["title"],
                description=embed_data["description"].format(mention=interaction.user.mention, user=interaction.user.name),
                color=int(embed_data["color"], 16) if isinstance(embed_data["color"], str) else embed_data["color"],
                timestamp=discord.utils.utcnow()
            )

            if embed_data.get("image"):
                embed.set_image(url=embed_data["image"])
            if embed_data["thumbnail"]:
                embed.set_thumbnail(url=interaction.user.avatar.url if interaction.user.avatar else interaction.user.default_avatar.url)

            embed.set_footer(text=f"{interaction.guild.name}", icon_url=bot.user.avatar.url)
            await channel.send(embed=embed)
            await interaction.response.send_message(f"Welcome message sent to {channel.mention}", ephemeral=True)
        else:
            await interaction.response.send_message("Welcome channel not found!", ephemeral=True)
    else:
        await interaction.response.send_message("Welcome channel is not configured!", ephemeral=True)

@bot.tree.command(name="set_goodbye_channel", description="Set the goodbye channel for leaving members")
@is_admin()
async def set_goodbye_channel_slash(interaction: discord.Interaction, channel: discord.TextChannel):
    config["goodbye_channel"] = channel.id
    save_config(config)
    await interaction.response.send_message(f"Goodbye channel set to {channel.mention}", ephemeral=True)

@bot.tree.command(name="test_goodbye", description="Test goodbye message in configured channel")
@is_admin()
async def test_goodbye_slash(interaction: discord.Interaction):
    if config["goodbye_channel"]:
        channel = bot.get_channel(config["goodbye_channel"])
        if channel:
            embed_data = config["goodbye_embed"]
            embed = discord.Embed(
                title=embed_data["title"],
                description=embed_data["description"].format(mention=interaction.user.mention, user=interaction.user.name),
                color=int(embed_data["color"], 16) if isinstance(embed_data["color"], str) else embed_data["color"],
                timestamp=discord.utils.utcnow()
            )

            if embed_data.get("image"):
                embed.set_image(url=embed_data["image"])
            if embed_data["thumbnail"]:
                embed.set_thumbnail(url=interaction.user.avatar.url if interaction.user.avatar else interaction.user.default_avatar.url)

            embed.set_footer(text=f"{interaction.guild.name}", icon_url=bot.user.avatar.url)
            await channel.send(embed=embed)
            await interaction.response.send_message(f"Goodbye message sent to {channel.mention}", ephemeral=True)
        else:
            await interaction.response.send_message("Goodbye channel not found!", ephemeral=True)
    else:
        await interaction.response.send_message("Goodbye channel is not configured!", ephemeral=True)

@bot.tree.command(name="set_boost_channel", description="Set the boost channel for server boosts")
@is_admin()
async def set_boost_channel_slash(interaction: discord.Interaction, channel: discord.TextChannel):
    config["boost_channel"] = channel.id
    save_config(config)
    await interaction.response.send_message(f"Boost channel set to {channel.mention}", ephemeral=True)

@bot.tree.command(name="test_boost", description="Test boost message in configured channel")
@is_admin()
async def test_boost_slash(interaction: discord.Interaction):
    if config["boost_channel"]:
        channel = bot.get_channel(config["boost_channel"])
        if channel:
            embed_data = config["boost_embed"]
            embed = discord.Embed(
                title=embed_data["title"],
                description=embed_data["description"].format(mention=interaction.user.mention, user=interaction.user.name),
                color=int(embed_data["color"], 16) if isinstance(embed_data["color"], str) else embed_data["color"],
                timestamp=discord.utils.utcnow()
            )

            if embed_data.get("image"):
                embed.set_image(url=embed_data["image"])
            if embed_data["thumbnail"]:
                embed.set_thumbnail(url=interaction.user.avatar.url if interaction.user.avatar else interaction.user.default_avatar.url)

            embed.set_footer(text=f"{interaction.guild.name}", icon_url=bot.user.avatar.url)
            await channel.send(embed=embed)
            await interaction.response.send_message(f"Boost message sent to {channel.mention}", ephemeral=True)
        else:
            await interaction.response.send_message("Boost channel not found!", ephemeral=True)
    else:
        await interaction.response.send_message("Boost channel is not configured!", ephemeral=True)


@bot.tree.command(name="set_welcome_image", description="Set the welcome embed image")
@is_admin()
async def set_welcome_image_slash(interaction: discord.Interaction, url: str = None):
    if url:
        config["welcome_embed"]["image"] = url
        save_config(config)
        await interaction.response.send_message("✅ Welcome embed image updated!", ephemeral=True)
    else:
        config["welcome_embed"].pop("image", None)
        save_config(config)
        await interaction.response.send_message("✅ Welcome embed image removed!", ephemeral=True)

@bot.tree.command(name="set_goodbye_image", description="Set the goodbye embed image")
@is_admin()
async def set_goodbye_image_slash(interaction: discord.Interaction, url: str = None):
    if url:
        config["goodbye_embed"]["image"] = url
        save_config(config)
        await interaction.response.send_message("✅ Goodbye embed image updated!", ephemeral=True)
    else:
        config["goodbye_embed"].pop("image", None)
        save_config(config)
        await interaction.response.send_message("✅ Goodbye embed image removed!", ephemeral=True)

@bot.tree.command(name="create_embed", description="Create a custom embed with interactive buttons")
async def create_embed_slash(interaction: discord.Interaction):
    if interaction.user.id != ADMIN_ID:
        await interaction.response.send_message("❌ You don't have permission to use this command!", ephemeral=True)
        return

    creator = EmbedCreator()
    embed = creator.create_embed()
    view = EmbedCreatorView(creator, None)

    await interaction.response.send_message(embed=embed, view=view, ephemeral=True)

@bot.tree.command(name="selfroles", description="Show self-assignable roles")
async def selfroles_slash(interaction: discord.Interaction):
    if not config["self_roles"]:
        await interaction.response.send_message("No self roles available", ephemeral=True)
        return

    embed = discord.Embed(title="Select Your Roles", description="Use the dropdown below to select your roles", color=0x0099ff)

    for role_id, role_data in config["self_roles"].items():
        role = interaction.guild.get_role(int(role_id))
        if role:
            embed.add_field(
                name=f"{role_data['emoji']} {role.name}",
                value="Available for selection",
                inline=True
            )

    view = SelfRoleView()
    await interaction.response.send_message(embed=embed, view=view)

# Configuration commands (keeping prefix commands for admin convenience)
@bot.command(name="set_welcome_channel")
@is_admin()
async def set_welcome_channel(ctx, channel: discord.TextChannel):
    config["welcome_channel"] = channel.id
    save_config(config)
    await ctx.send(f"Welcome channel set to {channel.mention}")

@bot.command(name="set_boost_channel")
@is_admin()
async def set_boost_channel(ctx, channel: discord.TextChannel):
    config["boost_channel"] = channel.id
    save_config(config)
    await ctx.send(f"Boost channel set to {channel.mention}")

@bot.command(name="edit_welcome")
@is_admin()
async def edit_welcome(ctx, *, args):
    try:
        parts = args.split(" | ")
        if len(parts) >= 2:
            config["welcome_embed"]["title"] = parts[0]
            config["welcome_embed"]["description"] = parts[1]
            if len(parts) >= 3:
                config["welcome_embed"]["color"] = parts[2]
            save_config(config)
            await ctx.send("Welcome embed updated!")
        else:
            await ctx.send("Usage: `/pyz edit_welcome Title | Description | Color(hex)`")
    except:
        await ctx.send("Error updating welcome embed. Check your format.")

@bot.command(name="edit_goodbye")
@is_admin()
async def edit_goodbye(ctx, *, args):
    try:
        parts = args.split(" | ")
        if len(parts) >= 2:
            config["goodbye_embed"]["title"] = parts[0]
            config["goodbye_embed"]["description"] = parts[1]
            if len(parts) >= 3:
                config["goodbye_embed"]["color"] = parts[2]
            save_config(config)
            await ctx.send("Goodbye embed updated!")
        else:
            await ctx.send("Usage: `/pyz edit_goodbye Title | Description | Color(hex)`")
    except:
        await ctx.send("Error updating goodbye embed. Check your format.")

@bot.command(name="edit_boost")
@is_admin()
async def edit_boost(ctx, *, args):
    try:
        parts = args.split(" | ")
        if len(parts) >= 2:
            config["boost_embed"]["title"] = parts[0]
            config["boost_embed"]["description"] = parts[1]
            if len(parts) >= 3:
                config["boost_embed"]["color"] = parts[2]
            save_config(config)
            await ctx.send("Boost embed updated!")
        else:
            await ctx.send("Usage: `/pyz edit_boost Title | Description | Color(hex)`")
    except:
        await ctx.send("Error updating boost embed. Check your format.")

# Image commands for embeds
@bot.command(name="set_welcome_image")
@is_admin()
async def set_welcome_image(ctx, url: str = None):
    if url:
        config["welcome_embed"]["image"] = url
        save_config(config)
        await ctx.send("✅ Welcome embed image updated!")
    else:
        config["welcome_embed"].pop("image", None)
        save_config(config)
        await ctx.send("✅ Welcome embed image removed!")

@bot.command(name="set_goodbye_image")
@is_admin()
async def set_goodbye_image(ctx, url: str = None):
    if url:
        config["goodbye_embed"]["image"] = url
        save_config(config)
        await ctx.send("✅ Goodbye embed image updated!")
    else:
        config["goodbye_embed"].pop("image", None)
        save_config(config)
        await ctx.send("✅ Goodbye embed image removed!")

@bot.command(name="set_boost_image")
@is_admin()
async def set_boost_image(ctx, url: str = None):
    if url:
        config["boost_embed"]["image"] = url
        save_config(config)
        await ctx.send("✅ Boost embed image updated!")
    else:
        config["boost_embed"].pop("image", None)
        save_config(config)
        await ctx.send("✅ Boost embed image removed!")

# Preview embed commands
@bot.command(name="preview_welcome")
@is_admin()
async def preview_welcome(ctx):
    embed_data = config["welcome_embed"]
    embed = discord.Embed(
        title=embed_data["title"],
        description=embed_data["description"].format(mention=ctx.author.mention, user=ctx.author.name),
        color=int(embed_data["color"], 16) if isinstance(embed_data["color"], str) else embed_data["color"],
        timestamp=discord.utils.utcnow()
    )



    if embed_data.get("image"):
        embed.set_image(url=embed_data["image"])
    if embed_data["thumbnail"]:
        embed.set_thumbnail(url=ctx.author.avatar.url if ctx.author.avatar else ctx.author.default_avatar.url)

    embed.set_footer(text=f"{ctx.guild.name}", icon_url=bot.user.avatar.url)
    await ctx.send("**Preview of Welcome Embed:**", embed=embed)

@bot.command(name="preview_goodbye")
@is_admin()
async def preview_goodbye(ctx):
    embed_data = config["goodbye_embed"]
    embed = discord.Embed(
        title=embed_data["title"],
        description=embed_data["description"].format(mention=ctx.author.mention, user=ctx.author.name),
        color=int(embed_data["color"], 16) if isinstance(embed_data["color"], str) else embed_data["color"],
        timestamp=discord.utils.utcnow()
    )

    embed.add_field(name="Member Count", value=f"{ctx.guild.member_count}", inline=True)
    embed.add_field(name="Joined Server", value=f"<t:{int(ctx.author.joined_at.timestamp())}:R>" if ctx.author.joined_at else "Unknown", inline=True)

    if embed_data.get("image"):
        embed.set_image(url=embed_data["image"])
    if embed_data["thumbnail"]:
        embed.set_thumbnail(url=ctx.author.avatar.url if ctx.author.avatar else ctx.author.default_avatar.url)

    embed.set_footer(text=f"{ctx.guild.name}", icon_url=bot.user.avatar.url)
    await ctx.send("**Preview of Goodbye Embed:**", embed=embed)

@bot.command(name="preview_boost")
@is_admin()
async def preview_boost(ctx):
    embed_data = config["boost_embed"]
    embed = discord.Embed(
        title=embed_data["title"],
        description=embed_data["description"].format(mention=ctx.author.mention, user=ctx.author.name),
        color=int(embed_data["color"], 16) if isinstance(embed_data["color"], str) else embed_data["color"],
        timestamp=discord.utils.utcnow()
    )

    if embed_data.get("image"):
        embed.set_image(url=embed_data["image"])
    if embed_data["thumbnail"]:
        embed.set_thumbnail(url=ctx.author.avatar.url if ctx.author.avatar else ctx.author.default_avatar.url)

    embed.set_footer(text=f"{ctx.guild.name}", icon_url=bot.user.avatar.url)
    await ctx.send("**Preview of Boost Embed:**", embed=embed)

# Self roles
@bot.command(name="add_selfrole")
@is_admin()
async def add_selfrole(ctx, role: discord.Role, *, emoji):
    config["self_roles"][str(role.id)] = {"emoji": emoji, "name": role.name}
    save_config(config)
    await ctx.send(f"Self role {role.name} added with emoji {emoji}")

@bot.command(name="remove_selfrole")
@is_admin()
async def remove_selfrole(ctx, role: discord.Role):
    if str(role.id) in config["self_roles"]:
        del config["self_roles"][str(role.id)]
        save_config(config)
        await ctx.send(f"Self role {role.name} removed")
    else:
        await ctx.send("Role not found in self roles")

# Self roles view with dropdown
class SelfRoleView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(SelfRoleSelect())

class SelfRoleSelect(discord.ui.Select):
    def __init__(self):
        options = []
        for role_id, role_data in config["self_roles"].items():
            options.append(discord.SelectOption(
                label=role_data["name"],
                description=f"Get the {role_data['name']} role",
                emoji=role_data["emoji"],
                value=role_id
            ))

        super().__init__(
            placeholder="Select your role here",
            min_values=0,
            max_values=len(options) if options else 1,
            options=options if options else [discord.SelectOption(label="No roles", value="none")]
        )

    async def callback(self, interaction: discord.Interaction):
        if not config["self_roles"]:
            await interaction.response.send_message("No self roles available!", ephemeral=True)
            return

        user = interaction.user
        guild = interaction.guild

        # Get all self role objects
        self_role_objects = []
        for role_id in config["self_roles"].keys():
            role = guild.get_role(int(role_id))
            if role:
                self_role_objects.append(role)

        # Remove all existing self roles from user
        roles_to_remove = [role for role in user.roles if role in self_role_objects]
        if roles_to_remove:
            await user.remove_roles(*roles_to_remove)

        # Add selected roles
        selected_roles = []
        for role_id in self.values:
            if role_id != "none":
                role = guild.get_role(int(role_id))
                if role:
                    selected_roles.append(role)

        if selected_roles:
            await user.add_roles(*selected_roles)
            role_names = [role.name for role in selected_roles]
            await interaction.response.send_message(f"✅ You've been given the following roles: {', '.join(role_names)}", ephemeral=True)
        else:
            await interaction.response.send_message("✅ All self roles have been removed!", ephemeral=True)

@bot.command(name="selfroles")
async def show_selfroles(ctx):
    if not config["self_roles"]:
        await ctx.send("No self roles available")
        return

    embed = discord.Embed(title="Select Your Roles", description="Use the dropdown below to select your roles", color=0x0099ff)

    for role_id, role_data in config["self_roles"].items():
        role = ctx.guild.get_role(int(role_id))
        if role:
            embed.add_field(
                name=f"{role_data['emoji']} {role.name}",
                value="Available for selection",
                inline=True
            )

    view = SelfRoleView()
    await ctx.send(embed=embed, view=view)

# Interactive Embed Creator
class EmbedCreator:
    def __init__(self):
        self.title = "New Embed"
        self.description = "Click the buttons below to customize this embed!"
        self.color = 0x0099ff
        self.author_name = None
        self.author_icon = None
        self.footer_text = None
        self.footer_icon = None
        self.thumbnail = None
        self.image = None
        self.fields = []

    def create_embed(self):
        embed = discord.Embed(
            title=self.title,
            description=self.description,
            color=self.color,
            timestamp=discord.utils.utcnow()
        )

        if self.author_name:
            embed.set_author(name=self.author_name, icon_url=self.author_icon)

        if self.footer_text:
            embed.set_footer(text=self.footer_text, icon_url=self.footer_icon)

        if self.thumbnail:
            embed.set_thumbnail(url=self.thumbnail)

        if self.image:
            embed.set_image(url=self.image)

        for field in self.fields:
            embed.add_field(
                name=field['name'],
                value=field['value'],
                inline=field['inline']
            )

        return embed

class EmbedCreatorView(discord.ui.View):
    def __init__(self, creator, original_message):
        super().__init__(timeout=300)
        self.creator = creator
        self.original_message = original_message

    @discord.ui.button(label='Edit Title', style=discord.ButtonStyle.primary)
    async def edit_title(self, interaction: discord.Interaction, button: discord.ui.Button):
        modal = EmbedTitleModal(self.creator, self)
        await interaction.response.send_modal(modal)

    @discord.ui.button(label='Edit Description', style=discord.ButtonStyle.primary)
    async def edit_description(self, interaction: discord.Interaction, button: discord.ui.Button):
        modal = EmbedDescriptionModal(self.creator, self)
        await interaction.response.send_modal(modal)

    @discord.ui.button(label='Edit Color', style=discord.ButtonStyle.primary)
    async def edit_color(self, interaction: discord.Interaction, button: discord.ui.Button):
        modal = EmbedColorModal(self.creator, self)
        await interaction.response.send_modal(modal)

    @discord.ui.button(label='Edit Author', style=discord.ButtonStyle.secondary)
    async def edit_author(self, interaction: discord.Interaction, button: discord.ui.Button):
        modal = EmbedAuthorModal(self.creator, self)
        await interaction.response.send_modal(modal)

    @discord.ui.button(label='Edit Footer', style=discord.ButtonStyle.secondary)
    async def edit_footer(self, interaction: discord.Interaction, button: discord.ui.Button):
        modal = EmbedFooterModal(self.creator, self)
        await interaction.response.send_modal(modal)

    @discord.ui.button(label='Set Thumbnail', style=discord.ButtonStyle.secondary)
    async def set_thumbnail(self, interaction: discord.Interaction, button: discord.ui.Button):
        modal = EmbedThumbnailModal(self.creator, self)
        await interaction.response.send_modal(modal)

    @discord.ui.button(label='Set Image', style=discord.ButtonStyle.secondary)
    async def set_image(self, interaction: discord.Interaction, button: discord.ui.Button):
        modal = EmbedImageModal(self.creator, self)
        await interaction.response.send_modal(modal)

    @discord.ui.button(label='Add Field', style=discord.ButtonStyle.success)
    async def add_field(self, interaction: discord.Interaction, button: discord.ui.Button):
        modal = EmbedFieldModal(self.creator, self)
        await interaction.response.send_modal(modal)

    @discord.ui.button(label='Clear Fields', style=discord.ButtonStyle.danger)
    async def clear_fields(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.creator.fields = []
        embed = self.creator.create_embed()
        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label='Send Embed', style=discord.ButtonStyle.success, row=2)
    async def send_embed(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = self.creator.create_embed()
        # Send the embed directly to the channel (not as a response)
        await interaction.channel.send(embed=embed)
        await interaction.response.send_message("✅ Embed sent successfully!", ephemeral=True)

    async def update_embed(self, interaction):
        embed = self.creator.create_embed()
        try:
            # First check if the interaction response is already done
            if interaction.response.is_done():
                # Use followup for already responded interactions
                await interaction.followup.edit_message(interaction.message.id, embed=embed, view=self)
            else:
                # Try to respond normally for new interactions
                await interaction.response.edit_message(embed=embed, view=self)
        except (discord.NotFound, discord.HTTPException) as e:
            # Handle expired interactions or other errors gracefully
            try:
                if not interaction.response.is_done():
                    await interaction.response.send_message("✅ Embed updated!", ephemeral=True)
            except Exception:
                # Silently fail if we can't respond at all
                pass

# Modal classes for editing embed components
class EmbedTitleModal(discord.ui.Modal, title='Edit Embed Title'):
    def __init__(self, creator, view):
        super().__init__()
        self.creator = creator
        self.view = view

    title_input = discord.ui.TextInput(
        label='Title',
        placeholder='Enter embed title...',
        max_length=256,
        required=False
    )

    async def on_submit(self, interaction: discord.Interaction):
        self.creator.title = self.title_input.value or "New Embed"
        try:
            await self.view.update_embed(interaction)
        except Exception:
            try:
                if not interaction.response.is_done():
                    await interaction.response.send_message("✅ Title updated!", ephemeral=True)
            except Exception:
                pass

class EmbedDescriptionModal(discord.ui.Modal, title='Edit Embed Description'):
    def __init__(self, creator, view):
        super().__init__()
        self.creator = creator
        self.view = view

    description_input = discord.ui.TextInput(
        label='Description',
        placeholder='Enter embed description...',
        style=discord.TextStyle.paragraph,
        max_length=4000,
        required=False
    )

    async def on_submit(self, interaction: discord.Interaction):
        self.creator.description = self.description_input.value or "No description"
        try:
            await self.view.update_embed(interaction)
        except Exception:
            try:
                if not interaction.response.is_done():
                    await interaction.response.send_message("✅ Description updated!", ephemeral=True)
            except Exception:
                pass

class EmbedColorModal(discord.ui.Modal, title='Edit Embed Color'):
    def __init__(self, creator, view):
        super().__init__()
        self.creator = creator
        self.view = view

    color_input = discord.ui.TextInput(
        label='Color (hex code)',
        placeholder='Example: #ff0000 or 0xff0000',
        max_length=8,
        required=False
    )

    async def on_submit(self, interaction: discord.Interaction):
        try:
            color_str = self.color_input.value.strip()
            if color_str.startswith('#'):
                color_str = color_str[1:]
            if color_str.startswith('0x'):
                color_str = color_str[2:]
            self.creator.color = int(color_str, 16)
        except:
            self.creator.color = 0x0099ff
        try:
            await self.view.update_embed(interaction)
        except Exception:
            try:
                if not interaction.response.is_done():
                    await interaction.response.send_message("✅ Color updated!", ephemeral=True)
            except Exception:
                pass

class EmbedAuthorModal(discord.ui.Modal, title='Edit Embed Author'):
    def __init__(self, creator, view):
        super().__init__()
        self.creator = creator
        self.view = view

    author_name = discord.ui.TextInput(
        label='Author Name',
        placeholder='Enter author name (leave empty to remove)',
        max_length=256,
        required=False
    )

    author_icon = discord.ui.TextInput(
        label='Author Icon URL',
        placeholder='Enter icon URL (optional)',
        required=False
    )

    async def on_submit(self, interaction: discord.Interaction):
        self.creator.author_name = self.author_name.value or None
        self.creator.author_icon = self.author_icon.value or None
        try:
            await self.view.update_embed(interaction)
        except Exception:
            try:
                if not interaction.response.is_done():
                    await interaction.response.send_message("✅ Author updated!", ephemeral=True)
            except Exception:
                pass

class EmbedFooterModal(discord.ui.Modal, title='Edit Embed Footer'):
    def __init__(self, creator, view):
        super().__init__()
        self.creator = creator
        self.view = view

    footer_text = discord.ui.TextInput(
        label='Footer Text',
        placeholder='Enter footer text (leave empty to remove)',
        max_length=2048,
        required=False
    )

    footer_icon = discord.ui.TextInput(
        label='Footer Icon URL',
        placeholder='Enter icon URL (optional)',
        required=False
    )

    async def on_submit(self, interaction: discord.Interaction):
        self.creator.footer_text = self.footer_text.value or None
        self.creator.footer_icon = self.footer_icon.value or None
        try:
            await self.view.update_embed(interaction)
        except Exception:
            try:
                if not interaction.response.is_done():
                    await interaction.response.send_message("✅ Footer updated!", ephemeral=True)
            except Exception:
                pass

class EmbedThumbnailModal(discord.ui.Modal, title='Set Embed Thumbnail'):
    def __init__(self, creator, view):
        super().__init__()
        self.creator = creator
        self.view = view

    thumbnail_url = discord.ui.TextInput(
        label='Thumbnail URL',
        placeholder='Enter image URL (leave empty to remove)',
        required=False
    )

    async def on_submit(self, interaction: discord.Interaction):
        url = self.thumbnail_url.value.strip() if self.thumbnail_url.value else None
        if url and not (url.startswith('http://') or url.startswith('https://')):
            url = None
        self.creator.thumbnail = url
        try:
            await self.view.update_embed(interaction)
        except Exception:
            try:
                if not interaction.response.is_done():
                    await interaction.response.send_message("✅ Thumbnail updated!", ephemeral=True)
            except Exception:
                pass

class EmbedImageModal(discord.ui.Modal, title='Set Embed Image'):
    def __init__(self, creator, view):
        super().__init__()
        self.creator = creator
        self.view = view

    image_url = discord.ui.TextInput(
        label='Image URL',
        placeholder='Enter image URL (leave empty to remove)',
        required=False
    )

    async def on_submit(self, interaction: discord.Interaction):
        url = self.image_url.value.strip() if self.image_url.value else None
        if url and not (url.startswith('http://') or url.startswith('https://')):
            url = None
        self.creator.image = url
        try:
            await self.view.update_embed(interaction)
        except Exception:
            try:
                if not interaction.response.is_done():
                    await interaction.response.send_message("✅ Image updated!", ephemeral=True)
            except Exception:
                pass

class EmbedFieldModal(discord.ui.Modal, title='Add Embed Field'):
    def __init__(self, creator, view):
        super().__init__()
        self.creator = creator
        self.view = view

    field_name = discord.ui.TextInput(
        label='Field Name',
        placeholder='Enter field name',
        max_length=256,
        required=True
    )

    field_value = discord.ui.TextInput(
        label='Field Value',
        placeholder='Enter field value',
        style=discord.TextStyle.paragraph,
        max_length=1024,
        required=True
    )

    field_inline = discord.ui.TextInput(
        label='Inline (true/false)',
        placeholder='true or false',
        max_length=5,
        required=False,
        default='true'
    )

    async def on_submit(self, interaction: discord.Interaction):
        inline = self.field_inline.value.lower() in ['true', 'yes', '1']
        self.creator.fields.append({
            'name': self.field_name.value,
            'value': self.field_value.value,
            'inline': inline
        })
        try:
            await self.view.update_embed(interaction)
        except Exception:
            try:
                if not interaction.response.is_done():
                    await interaction.response.send_message("✅ Field added!", ephemeral=True)
            except Exception:
                pass

@bot.command(name="create_embed")
@is_admin()
async def create_embed(ctx):
    creator = EmbedCreator()
    embed = creator.create_embed()
    view = EmbedCreatorView(creator, None)

    message = await ctx.send(embed=embed, view=view)
    view.original_message = message

# Help command
@bot.tree.command(name="help", description="Show bot commands")
async def help_slash(interaction: discord.Interaction):
    if interaction.user.id == ADMIN_ID:
        embed = discord.Embed(title="/pyz Bot Commands", color=0x0099ff, timestamp=discord.utils.utcnow())
        embed.add_field(name="🎨 Slash Commands", value="""
        `/welcome` - Set welcome channel or preview welcome embed
        `/set_welcome_channel` - Set the welcome channel for new members
        `/test_welcome` - Test welcome message in configured channel
        `/set_goodbye_channel` - Set the goodbye channel for leaving members
        `/test_goodbye` - Test goodbye message in configured channel
        `/set_boost_channel` - Set the boost channel for server boosts
        `/test_boost` - Test boost message in configured channel
        `/set_welcome_image` - Set the welcome embed image
        `/set_goodbye_image` - Set the goodbye embed image
        `/create_embed` - Interactive embed creator
        `/selfroles` - Show self role selection menu
        `/help` - Show this help menu
        """, inline=False)
        embed.add_field(name="📋 Prefix Commands (Admin)", value="""
        `/pyz set_welcome_channel #channel` - Set welcome/goodbye channel
        `/pyz set_boost_channel #channel` - Set boost channel
        `/pyz edit_welcome Title | Description | Color` - Edit welcome embed
        `/pyz edit_goodbye Title | Description | Color` - Edit goodbye embed  
        `/pyz edit_boost Title | Description | Color` - Edit boost embed
        `/pyz add_selfrole @role emoji` - Add self role
        `/pyz remove_selfrole @role` - Remove self role
        """, inline=False)
        embed.set_footer(text=f"{interaction.guild.name}", icon_url=bot.user.avatar.url)
    else:
        embed = discord.Embed(title="/pyz Bot Commands", color=0x0099ff, timestamp=discord.utils.utcnow())
        embed.add_field(name="Available Commands", value="""
        `/selfroles` - Show self role selection menu
        `/help` - Show this help menu
        """, inline=False)
        embed.set_footer(text=f"{interaction.guild.name}", icon_url=bot.user.avatar.url)

    await interaction.response.send_message(embed=embed, ephemeral=True)

@bot.command(name="help")
async def help_command(ctx):
    if ctx.author.id == ADMIN_ID:
        embed = discord.Embed(title="/pyz Bot Commands", color=0x0099ff, timestamp=discord.utils.utcnow())
        embed.add_field(name="🎨 Slash Commands", value="""
        `/welcome` - Set welcome channel or preview welcome embed
        `/set_welcome_channel` - Set the welcome channel for new members
        `/test_welcome` - Test welcome message in configured channel
        `/set_goodbye_channel` - Set the goodbye channel for leaving members
        `/test_goodbye` - Test goodbye message in configured channel
        `/set_boost_channel` - Set the boost channel for server boosts
        `/test_boost` - Test boost message in configured channel
        `/set_welcome_image` - Set the welcome embed image
        `/set_goodbye_image` - Set the goodbye embed image
        `/create_embed` - Interactive embed creator
        `/selfroles` - Show self role selection menu
        `/help` - Show this help menu
        """, inline=False)
        embed.add_field(name="📋 Prefix Commands (Admin)", value="""
        `/pyz set_welcome_channel #channel` - Set welcome/goodbye channel
        `/pyz set_boost_channel #channel` - Set boost channel
        `/pyz edit_welcome Title | Description | Color` - Edit welcome embed
        `/pyz edit_goodbye Title | Description | Color` - Edit goodbye embed  
        `/pyz edit_boost Title | Description | Color` - Edit boost embed
        `/pyz add_selfrole @role emoji` - Add self role
        `/pyz remove_selfrole @role` - Remove self role
        """, inline=False)
        embed.set_footer(text=f"{ctx.guild.name}", icon_url=bot.user.avatar.url)
    else:
        embed = discord.Embed(title="/pyz Bot Commands", color=0x0099ff, timestamp=discord.utils.utcnow())
        embed.add_field(name="Available Commands", value="""
        `/selfroles` - Show self role selection menu
        `/help` - Show this help menu
        """, inline=False)
        embed.set_footer(text=f"{ctx.guild.name}", icon_url=bot.user.avatar.url)

    await ctx.send(embed=embed)

# Error handling
@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CheckFailure):
        await ctx.send("❌ You don't have permission to use this command!")
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("❌ Missing required arguments. Use `/pyz help` for command usage.")
    else:
        await ctx.send("❌ An error occurred while processing the command.")

if __name__ == "__main__":
    bot.run(TOKEN)