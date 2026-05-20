import telebot
import random
from datetime import datetime
from telebot.types import ReplyKeyboardMarkup, KeyboardButton
from database import (
    load_quotes,
    load_favorites,
    save_favorites,
    update_stats,
    get_stats,
    get_daily_quote
)

quotes_data = load_quotes()
user_favorites = load_favorites()
user_last_quote = {}
waiting_delete = {}
waiting_author = {}
waiting_create = {}

moods = {
    "happy": [
        "Happiness is a choice, not a result.",
        "Smile every day and watch your life change.",
        "Joy comes from within, not from outside.",
        "Be the reason someone smiles today.",
        "Choose happiness every morning you wake up.",
        "A happy heart is the best medicine.",
        "Happiness blooms where you plant it.",
        "Your smile can change someone's entire day.",
        "Find joy in the little things.",
        "Happiness is not by chance, but by choice."
    ],
    "sad": [
        "This difficult moment will pass like clouds.",
        "Better days are waiting for you ahead.",
        "You are much stronger than you believe.",
        "After every storm comes beautiful sunshine.",
        "Don't give up. Better days are coming.",
        "Your sadness is temporary, your strength is forever.",
        "Every sunset brings the promise of a new dawn.",
        "Tough times never last, but tough people do.",
        "Let your tears water the seeds of happiness.",
        "You have survived every bad day so far."
    ],
    "tired": [
        "Rest your body, but never give up.",
        "Take a break, then continue your journey.",
        "Fatigue is temporary. Your strength is forever.",
        "You truly deserve a peaceful rest now.",
        "Sleep well tonight and dream big dreams.",
        "Rest and recharge your energy fully.",
        "Being tired means you worked very hard.",
        "Take a deep breath and rest peacefully.",
        "Don't burn out. Take breaks often.",
        "Your body needs rest to be strong."
    ],
    "motivated": [
        "You absolutely can do anything you want.",
        "Keep pushing forward every single day.",
        "Success is much closer than you think.",
        "Don't stop moving until you feel proud.",
        "Your only limit is the one in your mind.",
        "Small progress every day is still progress.",
        "Believe in yourself when no one else does.",
        "Every expert was once a complete beginner.",
        "Dream big dreams and work hard daily.",
        "Success does not come easily or quickly."
    ]
}

def menu_keyboard():
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = KeyboardButton("🎲 Random Quote")
    btn2 = KeyboardButton("😊 Mood Quote")
    btn3 = KeyboardButton("⭐ Favorites")
    btn4 = KeyboardButton("💾 Save Quote")
    btn5 = KeyboardButton("📅 Daily Quote")
    btn6 = KeyboardButton("👨 Author")
    btn7 = KeyboardButton("🧠 Create Quote")
    btn8 = KeyboardButton("🗑 Delete Favorite")
    btn9 = KeyboardButton("📊 Statistics")
    btn10 = KeyboardButton("ℹ️ Help")
    markup.row(btn1, btn2)
    markup.row(btn3, btn4)
    markup.row(btn5, btn6)
    markup.row(btn7, btn8)
    markup.row(btn9, btn10)
    return markup

def mood_keyboard():
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = KeyboardButton("😊 Happy")
    btn2 = KeyboardButton("😢 Sad")
    btn3 = KeyboardButton("😴 Tired")
    btn4 = KeyboardButton("💪 Motivated")
    btn5 = KeyboardButton("🔙 Back")
    markup.row(btn1, btn2)
    markup.row(btn3, btn4)
    markup.row(btn5)
    return markup

def register_handlers(bot):

    @bot.message_handler(commands=['start'])
    def start_command(message):
        text = """
🌟 *Welcome to Quote Bot*

Your personal space for inspiration,
motivation and beautiful quotes.

✨ Features:
• Mood quotes
• Favorites collection
• Daily inspiration
• Statistics system

Choose an option below 👇
"""
        bot.send_message(message.chat.id, text, parse_mode="Markdown", reply_markup=menu_keyboard())

    @bot.message_handler(func=lambda m: True)
    def handle_buttons(message):
        user_id = str(message.from_user.id)
        text = message.text

        if text == "🎲 Random Quote":
            try:
                if not quotes_data:
                    bot.send_message(message.chat.id, "❌ No quotes available.")
                    return
                q = random.choice(quotes_data)
                user_last_quote[user_id] = {"text": q["text"], "author": q["author"]}
                update_stats(user_id, "random")
                bot.send_message(message.chat.id, f'📖 *"{q["text"]}"*\n\n— {q["author"]}', parse_mode="Markdown")
            except Exception as e:
                bot.send_message(message.chat.id, "❌ Failed to get random quote.")
        elif text == "😊 Mood Quote":
            try:
                bot.send_message(message.chat.id, "✨ Choose your mood:", reply_markup=mood_keyboard())
            except Exception as e:
                bot.send_message(message.chat.id, "❌ Failed to show mood menu.")
        elif text == "😊 Happy":
            try:
                quote = random.choice(moods["happy"])
                user_last_quote[user_id] = {"text": quote, "author": "Unknown"}
                bot.send_message(message.chat.id, f'📖 *"{quote}"*\n\n— Unknown', parse_mode="Markdown")
            except Exception as e:
                bot.send_message(message.chat.id, "❌ Failed to get happy quote.")

        elif text == "😢 Sad":
            try:
                quote = random.choice(moods["sad"])
                user_last_quote[user_id] = {"text": quote, "author": "Unknown"}
                bot.send_message(message.chat.id, f'📖 *"{quote}"*\n\n— Unknown', parse_mode="Markdown")
            except Exception as e:
                bot.send_message(message.chat.id, "❌ Failed to get sad quote.")

        elif text == "😴 Tired":
            try:
                quote = random.choice(moods["tired"])
                user_last_quote[user_id] = {"text": quote, "author": "Unknown"}
                bot.send_message(message.chat.id, f'📖 *"{quote}"*\n\n— Unknown', parse_mode="Markdown")
            except Exception as e:
                bot.send_message(message.chat.id, "❌ Failed to get tired quote.")

        elif text == "💪 Motivated":
            try:
                quote = random.choice(moods["motivated"])
                user_last_quote[user_id] = {"text": quote, "author": "Unknown"}
                bot.send_message(message.chat.id, f'📖 *"{quote}"*\n\n— Unknown', parse_mode="Markdown")
            except Exception as e:
                bot.send_message(message.chat.id, "❌ Failed to get motivated quote.")

        elif text == "👨 Author":
            waiting_author[user_id] = True
            bot.send_message(
                message.chat.id,
                "✍️ *Send author name in this format:*\n\n`Author Einstein`\n`Author Gandhi`\n\nType `Cancel` to exit.",
                parse_mode="Markdown"
            )
        elif user_id in waiting_author:
            try:
                original_text = text.strip()
                
                if original_text.lower() in ["cancel", "exit", "back"]:
                    waiting_author.pop(user_id, None)
                    bot.send_message(message.chat.id, "🔙 Author search cancelled.", reply_markup=menu_keyboard())
                    return
                
                if not original_text.lower().startswith("author "):
                    bot.send_message(
                        message.chat.id,
                        "❌ *Wrong format!*\nPlease write:\n`Author Name`\n\nExample: `Author Einstein`\n\nType `Cancel` to exit.",
                        parse_mode="Markdown"
                    )
                    return
                
                author_name = original_text[7:].strip()
                
                if not author_name:
                    bot.send_message(
                        message.chat.id,
                        "❌ *Empty name!*\n\nPlease write an author name after 'Author'.\n\nExample: `Author Einstein`\n\nType `Cancel` to exit.",
                        parse_mode="Markdown"
                    )
                    return
                if len(author_name) < 2:
                    bot.send_message(
                        message.chat.id,
                        "❌ *Name too short!*\n\nPlease enter at least 2 characters.\n\nExample: `Author Einstein`\n\nType `Cancel` to exit.",
                        parse_mode="Markdown"
                    )
                    return
                author_lower = author_name.lower()
                found = [q for q in quotes_data if author_lower in q["author"].lower()]
                
                if found:
                    q = random.choice(found)
                    user_last_quote[user_id] = {"text": q["text"], "author": q["author"]}
                    bot.send_message(
                        message.chat.id,
                        f'📖 *"{q["text"]}"*\n\n— {q["author"]}',
                        parse_mode="Markdown"
                    )
                else:
                    all_authors = list(set([q["author"] for q in quotes_data]))
                    similar = [a for a in all_authors if author_lower in a.lower()]
                    
                    if similar:
                        suggestions = "\n• " + "\n• ".join(similar[:5])
                        bot.send_message(
                            message.chat.id,
                            f"❌ *No quotes found for '{author_name}'*\n\n💡 *Did you mean?*{suggestions}\n\nTry again with correct format:\n`Author CorrectName`\n\nType `Cancel` to exit.",
                            parse_mode="Markdown"
                        )
                    else:
                        bot.send_message(
                            message.chat.id,
                            f"❌ *No quotes found for '{author_name}'*\n\n📌 *Example authors in our database:*\n• Mahatma Gandhi\n• John Lennon\n• Steve Jobs\n• Confucius\n\nTry again 👇\n\nType `Cancel` to exit.",
                            parse_mode="Markdown"
                        )
            
            except Exception as e:
                bot.send_message(
                    message.chat.id,
                    "❌ *Error!* Please try again with `Author Name` format.\n\nType `Cancel` to exit.",
                    parse_mode="Markdown"
                )
            
            finally:
                waiting_author.pop(user_id, None)

        elif text == "🧠 Create Quote":
            waiting_create[user_id] = True
            bot.send_message(message.chat.id, "✨ Send a topic or keyword:\n\nExample: love\n\nType `Cancel` to exit.", parse_mode="Markdown")

        elif user_id in waiting_create:
            try:
                topic = text.strip()
                
                if topic.lower() in ["cancel", "exit", "back"]:
                    waiting_create.pop(user_id, None)
                    bot.send_message(message.chat.id, "🔙 Quote creation cancelled.", reply_markup=menu_keyboard())
                    return
                
                if not topic:
                    bot.send_message(message.chat.id, "❌ Please enter a topic.\n\nType `Cancel` to exit.")
                    return
                
                if len(topic) < 2:
                    bot.send_message(message.chat.id, "❌ Topic is too short. Please enter at least 2 characters.\n\nType `Cancel` to exit.")
                    return
                
                quotes_by_topic = {
                    "love": "Love is patient, love is kind.",
                    "success": "Success is not final, failure is not fatal.",
                    "life": "Life is what happens when you're busy making plans.",
                    "happiness": "Happiness is a journey, not a destination.",
                    "dream": "Dream big and dare to fail.",
                    "friend": "A true friend is the greatest gift.",
                    "family": "Family is where life begins and love never ends."
                }
                
                if topic.lower() in quotes_by_topic:
                    quote = quotes_by_topic[topic.lower()]
                else:
                    quote = f"Believe in yourself and keep moving forward. This is your moment to shine about {topic}."
                
                user_last_quote[user_id] = {"text": quote, "author": "Unknown"}
                bot.send_message(message.chat.id, f'🧠 *Quote about {topic}*\n\n"{quote}"\n\n— Unknown', parse_mode="Markdown")
            
            except Exception as e:
                bot.send_message(message.chat.id, "❌ Failed to create quote.")
            
            finally:
                waiting_create.pop(user_id, None)

        elif text == "💾 Save Quote":
            try:
                if user_id not in user_last_quote:
                    bot.send_message(message.chat.id, "⭐ First get a quote you like.")
                    return
                
                if user_id not in user_favorites:
                    user_favorites[user_id] = []
                
                q = user_last_quote[user_id]
                
                for fav in user_favorites[user_id]:
                    if fav["text"] == q["text"]:
                        bot.send_message(message.chat.id, "⚠️ This quote is already in favorites.")
                        return
                
                user_favorites[user_id].append({
                    "text": q["text"],
                    "author": q["author"],
                    "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })
                
                save_favorites(user_favorites)
                update_stats(user_id, "saved")
                bot.send_message(message.chat.id, "✅ Quote saved to favorites.")
            except Exception as e:
                bot.send_message(message.chat.id, "❌ Failed to save quote.")

        elif text == "⭐ Favorites":
            try:
                if user_id not in user_favorites or not user_favorites[user_id]:
                    bot.send_message(message.chat.id, "⭐ Your favorites list is empty.\n\nSave quotes you love and they will appear here.")
                    return
                
                msg = "⭐ *Your Favorite Quotes*\n\n"
                for i, q in enumerate(user_favorites[user_id], 1):
                    msg += f"*{i}.* \"{q['text']}\"\n— {q['author']}\n\n"
                
                bot.send_message(message.chat.id, msg[:4000], parse_mode="Markdown")
            except Exception as e:
                bot.send_message(message.chat.id, "❌ Failed to show favorites.")

        elif text == "🗑 Delete Favorite":
            try:
                if user_id not in user_favorites or not user_favorites[user_id]:
                    bot.send_message(message.chat.id, "⭐ Favorites list is empty.")
                    return
                
                msg = "🗑 *Your Saved Quotes*\n\n"
                for i, q in enumerate(user_favorites[user_id], 1):
                    msg += f"{i}. {q['text'][:40]}...\n"
                msg += "\nSend the quote number you want to delete.\n\nType `Cancel` to exit."
                
                waiting_delete[user_id] = True
                bot.send_message(message.chat.id, msg, parse_mode="Markdown")
            except Exception as e:
                bot.send_message(message.chat.id, "❌ Failed to show delete menu.")

        elif user_id in waiting_delete:
            try:
                if text.lower() in ["cancel", "exit", "back"]:
                    waiting_delete.pop(user_id, None)
                    bot.send_message(message.chat.id, "🔙 Deletion cancelled.", reply_markup=menu_keyboard())
                    return
                
                if not text.isdigit():
                    bot.send_message(message.chat.id, "❌ Please enter a valid number.\n\nType `Cancel` to exit.")
                    return
                
                index = int(text) - 1
                
                if index < 0 or index >= len(user_favorites[user_id]):
                    bot.send_message(message.chat.id, f"❌ Quote number not found. You have {len(user_favorites[user_id])} saved quotes.\n\nType `Cancel` to exit.")
                    return
                
                deleted = user_favorites[user_id].pop(index)
                save_favorites(user_favorites)
                bot.send_message(message.chat.id, f'🗑 Deleted:\n\n"{deleted["text"]}"')
            
            except ValueError:
                bot.send_message(message.chat.id, "❌ Please enter a valid number.")
            except Exception as e:
                bot.send_message(message.chat.id, "❌ Failed to delete quote.")
            
            finally:
                waiting_delete.pop(user_id, None)

        elif text == "📅 Daily Quote":
            try:
                if not quotes_data:
                    bot.send_message(message.chat.id, "❌ No quotes available.")
                    return
                q = get_daily_quote(quotes_data)
                user_last_quote[user_id] = {"text": q["text"], "author": q["author"]}
                bot.send_message(message.chat.id, f'📅 *Daily Quote*\n\n"{q["text"]}"\n\n— {q["author"]}', parse_mode="Markdown")
            except Exception as e:
                bot.send_message(message.chat.id, "❌ Failed to get daily quote.")

        elif text == "📊 Statistics":
            try:
                data = get_stats(user_id)
                if not data:
                    bot.send_message(message.chat.id, "📊 No statistics yet.")
                    return
                random_count, saved_count = data
                text_stats = f"""
📊 *Your Statistics*

🎲 Random Quotes: *{random_count}*
⭐ Saved Quotes: *{saved_count}*
"""
                bot.send_message(message.chat.id, text_stats, parse_mode="Markdown")
            except Exception as e:
                bot.send_message(message.chat.id, "❌ Failed to get statistics.")

        elif text == "ℹ️ Help":
            try:
                help_text = """
🌟 *QUOTE BOT GUIDE*

🎲 Random Quote
Get a random inspirational quote.

😊 Mood Quote
Receive quotes based on your mood.

⭐ Favorites
See your saved quotes collection.

💾 Save Quote
Save the latest quote you liked.

🗑 Delete Favorite
Remove quotes from favorites.

📅 Daily Quote
Get today's special quote.

👨 Author
Type: Author Einstein

🧠 Create Quote
Send any topic to get a quote

📊 Statistics
See your activity statistics.
"""
                bot.send_message(message.chat.id, help_text, parse_mode="Markdown")
            except Exception as e:
                bot.send_message(message.chat.id, "❌ Failed to show help.")

        elif text == "🔙 Back":
            try:
                bot.send_message(message.chat.id, "🏠 Main menu", reply_markup=menu_keyboard())
            except Exception as e:
                bot.send_message(message.chat.id, "❌ Failed to return to menu.")

        else:
            if user_id not in waiting_delete and user_id not in waiting_author and user_id not in waiting_create:
                bot.send_message(message.chat.id, "❌ Please use the menu buttons below.", reply_markup=menu_keyboard())