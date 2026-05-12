import telebot

BOT_TOKEN = "8773983093:AAH3DyT-pOuWtsTpFSWOaIMJG914PNfiZVs"

bot = telebot.TeleBot(BOT_TOKEN)

# Current live stock: {item_name: {"amount": int, "target": int, "rate": int}}
inventory = {}

# Saved stock history: list of snapshots (never cleared by /clear)
history = []


def calc_wl(amount, rate):
    if rate == 0:
        return 0
    if rate > 0:
        return amount * rate
    return round(amount / abs(rate), 2)


ITEM_EMOJIS = {
    "bacon":       "🥓",
    "dough":       "🍞",
    "egg":         "🥚",
    "onion":       "🧅",
    "pepper":      "🌶️",
    "corn":        "🌽",
    "carrot":      "🥕",
    "apple":       "🍎",
    "tomato":      "🍅",
    "bread":       "🍞",
    "cheese":      "🧀",
    "milk":        "🥛",
    "butter":      "🧈",
    "mushroom":    "🍄",
    "potato":      "🥔",
    "garlic":      "🧄",
    "fish":        "🐟",
    "meat":        "🥩",
    "chicken":     "🍗",
    "shrimp":      "🍤",
    "chocolate":   "🍫",
    "sugar":       "🍬",
    "honey":       "🍯",
    "salt":        "🧂",
    "rice":        "🍚",
    "wheat":       "🌾",
    "lemon":       "🍋",
    "orange":      "🍊",
    "grape":       "🍇",
    "strawberry":  "🍓",
    "watermelon":  "🍉",
    "pineapple":   "🍍",
    "mango":       "🥭",
    "coconut":     "🥥",
    "avocado":     "🥑",
    "broccoli":    "🥦",
    "lettuce":     "🥬",
    "pumpkin":     "🎃",
    "bean":        "🫘",
    "pea":         "🫛",
}


def format_inventory():
    if not inventory:
        return "Inventory is empty. Use /additem to add items."

    separator = "========================"
    lines = ["🟢 STOCK", separator, ""]
    total_wl = 0

    for name, data in inventory.items():
        wl = calc_wl(data["amount"], data["rate"])
        total_wl += wl
        display_name = name.capitalize()
        emoji = ITEM_EMOJIS.get(name.lower(), "")
        prefix = f"{emoji} " if emoji else ""
        lines.append(f"= {prefix}<b>{display_name}</b> : {data['amount']:,}/{data['target']:,} [ 💰 {wl:,} WL ]")

    lines.append("")
    lines.append(separator)
    lines.append(f"🔵 TOTAL : {total_wl:,} WL")
    return "\n".join(lines)


@bot.message_handler(commands=["start", "help"])
def handle_help(message):
    help_text = (
        "Stock Tracking Bot\n\n"
        "Commands:\n"
        "/additem <name> <target> — Add new item\n"
        "  Example: /additem dough 20000\n\n"
        "/add <name> <amount> <rate> — Update item amount and rate\n"
        "  Example: /add bacon 1200 3\n\n"
        "/remove <name> <amount> — Subtract amount from stock\n"
        "  Example: /remove bacon 100\n\n"
        "/show — Display full inventory\n\n"
        "/profit <sold_price> — Calculate profit vs sold price\n"
        "  Example: /profit 5000\n\n"
        "/reset — Clear all items and start fresh\n"
    )
    bot.reply_to(message, help_text)


@bot.message_handler(commands=["additem"])
def handle_additem(message):
    parts = message.text.split()

    if len(parts) < 2:
        bot.reply_to(message, "Usage: /additem <name> <target>\nExample: /additem dough 20000")
        return

    name = parts[1].lower()

    target = 20000
    if len(parts) >= 3:
        try:
            target = int(parts[2])
        except ValueError:
            bot.reply_to(message, "Error: target must be a number.\nExample: /additem dough 20000")
            return

    if name in inventory:
        bot.reply_to(message, f"Item '{name}' already exists. Use /add to update it.")
        return

    inventory[name] = {"amount": 0, "target": target, "rate": 0}
    bot.reply_to(message, format_inventory(), parse_mode="HTML")


@bot.message_handler(commands=["add"])
def handle_add(message):
    parts = message.text.split()

    if len(parts) < 4:
        bot.reply_to(message, "Usage: /add <name> <amount> <rate>\nExample: /add bacon 1200 3")
        return

    name = parts[1].lower()

    try:
        amount = int(parts[2])
        rate = int(parts[3])
    except ValueError:
        bot.reply_to(message, "Error: amount and rate must be numbers.\nExample: /add bacon 1200 3")
        return

    if amount < 0:
        bot.reply_to(message, "Error: amount must be non-negative.")
        return

    if name not in inventory:
        bot.reply_to(message, f"Item '{name}' not found. Use /additem {name} <target> to create it first.")
        return

    inventory[name]["amount"] = amount
    inventory[name]["rate"] = rate
    bot.reply_to(message, format_inventory(), parse_mode="HTML")


@bot.message_handler(commands=["remove"])
def handle_remove(message):
    parts = message.text.split()

    if len(parts) < 3:
        bot.reply_to(message, "Usage: /remove <name> <amount>\nExample: /remove bacon 100")
        return

    name = parts[1].lower()

    try:
        amount = int(parts[2])
    except ValueError:
        bot.reply_to(message, "Error: amount must be a number.\nExample: /remove bacon 100")
        return

    if amount < 0:
        bot.reply_to(message, "Error: amount must be non-negative.")
        return

    if name not in inventory:
        bot.reply_to(message, f"Item '{name}' not found. Use /additem {name} <target> to create it first.")
        return

    inventory[name]["amount"] = max(0, inventory[name]["amount"] - amount)
    bot.reply_to(message, "Updated ✔")


@bot.message_handler(commands=["reset"])
def handle_reset(message):
    inventory.clear()
    bot.reply_to(message, "Stock reset ✔")


@bot.message_handler(commands=["profit"])
def handle_profit(message):
    if not inventory:
        bot.reply_to(message, "❌ No stock found, add items first")
        return

    parts = message.text.split()

    if len(parts) < 2:
        bot.reply_to(message, "Usage: /profit <sold_price>\nExample: /profit 5000")
        return

    try:
        sold_price = int(parts[1])
    except ValueError:
        bot.reply_to(message, "Error: sold price must be a number.\nExample: /profit 5000")
        return

    if sold_price < 0:
        bot.reply_to(message, "Error: sold price must be non-negative.")
        return

    total_stock = sum(calc_wl(data["amount"], data["rate"]) for data in inventory.values())
    profit = total_stock - sold_price

    separator = "========================"
    profit_label = f"PROFIT      : {profit:,} WL"
    if profit < 0:
        profit_label = f"🔴 PROFIT   : {profit:,} WL (LOSS)"

    report = "\n".join([
        "PROFIT REPORT",
        separator,
        f"TOTAL STOCK : {total_stock:,} WL",
        f"SOLD PRICE  : {sold_price:,} WL",
        separator,
        profit_label,
    ])

    bot.reply_to(message, report)


@bot.message_handler(commands=["show"])
def handle_show(message):
    bot.reply_to(message, format_inventory(), parse_mode="HTML")


@bot.message_handler(func=lambda message: True)
def handle_unknown(message):
    bot.reply_to(message, "Unknown command. Use /help to see available commands.")


print("Bot is running...")
bot.polling(none_stop=True)
