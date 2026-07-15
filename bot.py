import json
import random
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler, ConversationHandler

# ============= إعدادات =============

ADMIN_PASSWORD = "00664501984831"  # غير كلمة المرور
DATA_FILE = "vehicle-registry-export-2026-07-15.json"

def load_cars():
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return []

def save_cars(cars):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(cars, f, indent=2, ensure_ascii=False)
    print("✅ تم حفظ البيانات")

cars = load_cars()
TOKEN = "8885365379:AAGDrXamwhBSimOX7RY8PmXLRtVHKGOc9bY"

# حالات المحادثة
(ADD_NAME, ADD_GAME, ADD_CATEGORY, ADD_SPAWN, ADD_URL,
 EDIT_SELECT, EDIT_FIELD, EDIT_VALUE,
 DELETE_CONFIRM, EDIT_FROM_CARD) = range(10)

# ============= الأوامر الرئيسية =============

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📂 تصفح بالفئات", callback_data="categories")],
        [InlineKeyboardButton("🎲 سيارة عشوائية", callback_data="random")],
        [InlineKeyboardButton("📊 إحصائيات", callback_data="stats")],
        [InlineKeyboardButton("👑 لوحة المشرف", callback_data="admin_panel")],
        [InlineKeyboardButton("❓ مساعدة", callback_data="help")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    message = (
        "🚗 **بوت سيارات GTA V - النسخة الاحترافية**\n\n"
        f"✅ **{len(cars)} سيارة** مود\n"
        "✅ **20 فئة** مختلفة\n"
        "✅ **بحث شامل** (الاسم - الرقم - الفئة)\n"
        "✅ **لوحة تحكم مشرف** كاملة\n"
        "✅ **تعديل أي سيارة** بضغطة زر\n\n"
        "📌 **الأوامر:**\n"
        "/start - القائمة\n"
        "/search [كلمة] - بحث شامل\n"
        "/random - سيارة عشوائية\n"
        "/stats - إحصائيات\n"
        "/admin - لوحة المشرف"
    )
    
    if update.callback_query:
        await update.callback_query.edit_message_text(message, reply_markup=reply_markup, parse_mode='Markdown')
        await update.callback_query.answer()
    else:
        await update.message.reply_text(message, reply_markup=reply_markup, parse_mode='Markdown')

# ============= لوحة المشرف =============

async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🔐 إدخال كلمة المرور", callback_data="admin_password")],
        [InlineKeyboardButton("🔙 رجوع", callback_data="back")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    if update.callback_query:
        await update.callback_query.edit_message_text(
            "👑 **لوحة تحكم المشرف**\n\n"
            "🔐 **الرجاء إدخال كلمة المرور**\n"
            "اكتب: `/password 1234`\n\n"
            "💡 كلمة المرور الافتراضية: `1234`",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
        await update.callback_query.answer()
    else:
        await update.message.reply_text(
            "👑 **لوحة تحكم المشرف**\n\n"
            "🔐 **الرجاء إدخال كلمة المرور**\n"
            "اكتب: `/password 1234`\n\n"
            "💡 كلمة المرور الافتراضية: `1234`",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )

async def admin_password(update: Update, context: ContextTypes.DEFAULT_TYPE):
    password = ' '.join(context.args)
    
    if not password:
        await update.message.reply_text("❌ اكتب: `/password 1234`")
        return
    
    if password == ADMIN_PASSWORD:
        context.user_data['is_admin'] = True
        await show_admin_menu(update, context)
    else:
        await update.message.reply_text("❌ كلمة المرور خطأ! حاول مرة ثانية.")

async def show_admin_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("➕ إضافة سيارة جديدة", callback_data="admin_add")],
        [InlineKeyboardButton("✏️ تعديل سيارة", callback_data="admin_edit")],
        [InlineKeyboardButton("🗑️ حذف سيارة", callback_data="admin_delete")],
        [InlineKeyboardButton("📋 عرض جميع السيارات", callback_data="admin_list")],
        [InlineKeyboardButton("💾 حفظ التغييرات", callback_data="admin_save")],
        [InlineKeyboardButton("🔙 رجوع", callback_data="back")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    message = (
        "👑 **لوحة تحكم المشرف**\n\n"
        f"📂 **عدد السيارات:** {len(cars)}\n"
        f"📊 **عدد الفئات:** {len(set(c['Category'] for c in cars))}\n\n"
        "🔹 **اختر الإجراء:**"
    )
    
    if update.callback_query:
        await update.callback_query.edit_message_text(message, reply_markup=reply_markup, parse_mode='Markdown')
        await update.callback_query.answer()
    else:
        await update.message.reply_text(message, reply_markup=reply_markup, parse_mode='Markdown')

# ============= إضافة سيارة =============

async def admin_add_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.user_data.get('is_admin'):
        await update.callback_query.answer("❌ غير مصرح", show_alert=True)
        return
    
    await update.callback_query.edit_message_text(
        "➕ **إضافة سيارة جديدة**\n\n"
        "📝 **أدخل اسم السيارة الحقيقي:**\n"
        "مثال: `Ferrari F8 Tributo`\n\n"
        "🛑 **اكتب /cancel** للإلغاء"
    )
    await update.callback_query.answer()
    return ADD_NAME

async def add_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['new_car'] = {'Real Name': update.message.text}
    await update.message.reply_text(
        "🎮 **أدخل اسم السيارة في اللعبة:**\n"
        "مثال: `Grotti Itali RSX`\n\n"
        "🛑 **اكتب /cancel** للإلغاء"
    )
    return ADD_GAME

async def add_game(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['new_car']['In-Game Name'] = update.message.text
    await update.message.reply_text(
        "📂 **أدخل الفئة:**\n"
        "الفئات: Super, Sports, Muscle, SUV, Sedan, Coupes, Compacts, Off-Road, Vans, Emergency, Military, Planes, Helicopters, Motorcycles, Service, Commercial, Industrial, Utility, Sports Classic, Open Wheel\n\n"
        "🛑 **اكتب /cancel** للإلغاء"
    )
    return ADD_CATEGORY

async def add_category(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['new_car']['Category'] = update.message.text
    await update.message.reply_text(
        "📝 **أدخل اسم التشغيل (Spawn Name):**\n"
        "مثال: `italirsx`\n\n"
        "🛑 **اكتب /cancel** للإلغاء"
    )
    return ADD_SPAWN

async def add_spawn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['new_car']['Spawn Name'] = update.message.text
    await update.message.reply_text(
        "🔗 **أدخل رابط التحميل (URL):**\n"
        "مثال: `https://www.gta5-mods.com/vehicles/ferrari-f8-tributo`\n\n"
        "🛑 **اكتب /cancel** للإلغاء"
    )
    return ADD_URL

async def add_url(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['new_car']['URL'] = update.message.text
    
    max_id = max([c['ID'] for c in cars]) if cars else 0
    context.user_data['new_car']['ID'] = max_id + 1
    
    cars.append(context.user_data['new_car'])
    save_cars(cars)
    
    car = context.user_data['new_car']
    keyboard = [[InlineKeyboardButton("🔙 رجوع للوحة", callback_data="admin_panel")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        f"✅ **تمت الإضافة بنجاح!**\n\n"
        f"🚘 **{car['Real Name']}**\n"
        f"🎮 {car['In-Game Name']}\n"
        f"📂 {car['Category']}\n"
        f"🆔 {car['ID']}\n"
        f"📝 `{car['Spawn Name']}`\n\n"
        f"🔗 [رابط التحميل]({car['URL']})",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )
    
    context.user_data['new_car'] = {}
    return ConversationHandler.END

# ============= حذف سيارة =============

async def admin_delete_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.user_data.get('is_admin'):
        await update.callback_query.answer("❌ غير مصرح", show_alert=True)
        return
    
    keyboard = []
    for car in cars[:20]:
        keyboard.append([InlineKeyboardButton(
            f"{car['ID']} - {car['Real Name']}", 
            callback_data=f"delete_{car['ID']}"
        )])
    keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="admin_panel")])
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.callback_query.edit_message_text(
        "🗑️ **حذف سيارة**\n\n"
        f"اختر السيارة للحذف (عرض {min(20, len(cars))} من {len(cars)}):\n\n"
        "⚠️ **تحذير: لا يمكن التراجع!**",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )
    await update.callback_query.answer()

async def admin_delete_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    car_id = int(update.callback_query.data.replace("delete_", ""))
    car = next((c for c in cars if c['ID'] == car_id), None)
    
    if not car:
        await update.callback_query.answer("❌ السيارة غير موجودة", show_alert=True)
        return
    
    keyboard = [
        [InlineKeyboardButton("✅ نعم, احذف", callback_data=f"confirm_delete_{car_id}")],
        [InlineKeyboardButton("❌ إلغاء", callback_data="admin_panel")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.callback_query.edit_message_text(
        f"⚠️ **تأكيد الحذف**\n\n"
        f"🚘 **{car['Real Name']}**\n"
        f"🎮 {car['In-Game Name']}\n"
        f"🆔 {car['ID']}\n\n"
        f"هل أنت متأكد من حذف هذه السيارة؟",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )
    await update.callback_query.answer()

async def admin_delete_execute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    car_id = int(update.callback_query.data.replace("confirm_delete_", ""))
    car = next((c for c in cars if c['ID'] == car_id), None)
    
    if car:
        cars.remove(car)
        save_cars(cars)
        await update.callback_query.edit_message_text(
            f"✅ **تم حذف السيارة بنجاح!**\n\n"
            f"🚘 {car['Real Name']}\n"
            f"🆔 {car['ID']}"
        )
        await update.callback_query.answer("🗑️ تم الحذف!", show_alert=True)
    else:
        await update.callback_query.answer("❌ السيارة غير موجودة", show_alert=True)

# ============= تعديل سيارة (من البطاقة) =============

async def edit_from_card(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """تعديل السيارة من بطاقتها مباشرة"""
    if not context.user_data.get('is_admin'):
        await update.callback_query.answer("❌ غير مصرح! استخدم /password", show_alert=True)
        return
    
    car_id = int(update.callback_query.data.replace("edit_card_", ""))
    car = next((c for c in cars if c['ID'] == car_id), None)
    
    if not car:
        await update.callback_query.answer("❌ السيارة غير موجودة", show_alert=True)
        return
    
    context.user_data['edit_car_id'] = car_id
    
    keyboard = [
        [InlineKeyboardButton("📝 تعديل الاسم", callback_data=f"edit_field_Real Name")],
        [InlineKeyboardButton("🎮 تعديل اسم اللعبة", callback_data=f"edit_field_In-Game Name")],
        [InlineKeyboardButton("📂 تعديل الفئة", callback_data=f"edit_field_Category")],
        [InlineKeyboardButton("📝 تعديل اسم التشغيل", callback_data=f"edit_field_Spawn Name")],
        [InlineKeyboardButton("🔗 تعديل الرابط", callback_data=f"edit_field_URL")],
        [InlineKeyboardButton("🔙 رجوع", callback_data="back")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.callback_query.edit_message_text(
        f"✏️ **تعديل السيارة**\n\n"
        f"🚘 **{car['Real Name']}**\n"
        f"🎮 {car['In-Game Name']}\n"
        f"📂 {car['Category']}\n"
        f"🆔 {car['ID']}\n\n"
        "اختر الحقل للتعديل:",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )
    await update.callback_query.answer()
    return EDIT_FROM_CARD

# ============= تعديل سيارة (من لوحة المشرف) =============

async def admin_edit_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.user_data.get('is_admin'):
        await update.callback_query.answer("❌ غير مصرح", show_alert=True)
        return
    
    keyboard = []
    for car in cars[:20]:
        keyboard.append([InlineKeyboardButton(
            f"{car['ID']} - {car['Real Name']}", 
            callback_data=f"edit_select_{car['ID']}"
        )])
    keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="admin_panel")])
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.callback_query.edit_message_text(
        "✏️ **تعديل سيارة**\n\n"
        f"اختر السيارة للتعديل (عرض {min(20, len(cars))} من {len(cars)}):",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )
    await update.callback_query.answer()

async def admin_edit_select(update: Update, context: ContextTypes.DEFAULT_TYPE):
    car_id = int(update.callback_query.data.replace("edit_select_", ""))
    car = next((c for c in cars if c['ID'] == car_id), None)
    
    if not car:
        await update.callback_query.answer("❌ السيارة غير موجودة", show_alert=True)
        return
    
    context.user_data['edit_car_id'] = car_id
    
    keyboard = [
        [InlineKeyboardButton("📝 تعديل الاسم", callback_data=f"edit_field_Real Name")],
        [InlineKeyboardButton("🎮 تعديل اسم اللعبة", callback_data=f"edit_field_In-Game Name")],
        [InlineKeyboardButton("📂 تعديل الفئة", callback_data=f"edit_field_Category")],
        [InlineKeyboardButton("📝 تعديل اسم التشغيل", callback_data=f"edit_field_Spawn Name")],
        [InlineKeyboardButton("🔗 تعديل الرابط", callback_data=f"edit_field_URL")],
        [InlineKeyboardButton("🔙 رجوع", callback_data="admin_edit")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.callback_query.edit_message_text(
        f"✏️ **تعديل السيارة**\n\n"
        f"🚘 **{car['Real Name']}**\n"
        f"🎮 {car['In-Game Name']}\n"
        f"📂 {car['Category']}\n"
        f"🆔 {car['ID']}\n\n"
        "اختر الحقل للتعديل:",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )
    await update.callback_query.answer()

async def admin_edit_field(update: Update, context: ContextTypes.DEFAULT_TYPE):
    field = update.callback_query.data.replace("edit_field_", "")
    context.user_data['edit_field'] = field
    
    await update.callback_query.edit_message_text(
        f"✏️ **تعديل {field}**\n\n"
        f"أدخل القيمة الجديدة:\n\n"
        "🛑 **اكتب /cancel** للإلغاء"
    )
    await update.callback_query.answer()
    return EDIT_VALUE

async def admin_edit_value(update: Update, context: ContextTypes.DEFAULT_TYPE):
    car_id = context.user_data.get('edit_car_id')
    field = context.user_data.get('edit_field')
    new_value = update.message.text
    
    car = next((c for c in cars if c['ID'] == car_id), None)
    
    if car:
        car[field] = new_value
        save_cars(cars)
        
        keyboard = [[InlineKeyboardButton("🔙 رجوع", callback_data="back")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            f"✅ **تم التعديل بنجاح!**\n\n"
            f"📝 **{field}:** `{new_value}`\n"
            f"🚘 **{car['Real Name']}**\n"
            f"🆔 {car['ID']}",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    
    return ConversationHandler.END

# ============= عرض جميع السيارات =============

async def admin_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.user_data.get('is_admin'):
        await update.callback_query.answer("❌ غير مصرح", show_alert=True)
        return
    
    text = "📋 **جميع السيارات**\n\n"
    for car in cars[:30]:
        text += f"🆔 {car['ID']} - {car['Real Name']} ({car['Category']})\n"
    
    if len(cars) > 30:
        text += f"\n... وعرض {len(cars) - 30} سيارة أخرى"
    
    keyboard = [[InlineKeyboardButton("🔙 رجوع", callback_data="admin_panel")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.callback_query.edit_message_text(
        text,
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )
    await update.callback_query.answer()

# ============= حفظ البيانات =============

async def admin_save(update: Update, context: ContextTypes.DEFAULT_TYPE):
    save_cars(cars)
    await update.callback_query.edit_message_text(
        "✅ **تم حفظ جميع التغييرات بنجاح!**\n\n"
        f"📂 عدد السيارات: {len(cars)}"
    )
    await update.callback_query.answer("💾 تم الحفظ!", show_alert=True)

# ============= أوامر البوت الأساسية =============

async def categories(update: Update, context: ContextTypes.DEFAULT_TYPE):
    category_list = sorted(set(c["Category"] for c in cars))
    keyboard = []
    
    for i in range(0, len(category_list), 2):
        row = []
        row.append(InlineKeyboardButton(category_list[i], callback_data=f"cat_{category_list[i]}"))
        if i + 1 < len(category_list):
            row.append(InlineKeyboardButton(category_list[i+1], callback_data=f"cat_{category_list[i+1]}"))
        keyboard.append(row)
    
    keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="back")])
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    if update.callback_query:
        await update.callback_query.edit_message_text(
            f"📂 **الفئات** ({len(category_list)})",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
        await update.callback_query.answer()
    else:
        await update.message.reply_text(
            f"📂 **الفئات** ({len(category_list)})",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )

async def send_car_card(update: Update, context: ContextTypes.DEFAULT_TYPE, car: dict, index: int, total: int, results: list = None):
    if results:
        context.user_data['results'] = results
    else:
        results = context.user_data.get('results', [])
    
    # أزرار البطاقة
    keyboard = [
        [
            InlineKeyboardButton("⬅️", callback_data=f"prev_{index}"),
            InlineKeyboardButton(f"{index+1}/{total}", callback_data="none"),
            InlineKeyboardButton("➡️", callback_data=f"next_{index}")
        ],
        [
            InlineKeyboardButton("🔗 تحميل", url=car['URL']),
            InlineKeyboardButton("🎲 عشوائي", callback_data="random")
        ]
    ]
    
    # إضافة زر التعديل للمشرفين فقط
    if context.user_data.get('is_admin'):
        keyboard.append([InlineKeyboardButton("✏️ تعديل السيارة", callback_data=f"edit_card_{car['ID']}")])
    
    keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="back")])
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    message = (
        f"🚘 **{car['Real Name']}**\n\n"
        f"🎮 **اسم اللعبة:** {car['In-Game Name']}\n"
        f"📂 **الفئة:** {car['Category']}\n"
        f"🆔 **المعرف:** {car['ID']}\n"
        f"📝 **اسم التشغيل:** `{car['Spawn Name']}`\n\n"
        f"🔗 **رابط التحميل:** [اضغط هنا]({car['URL']})"
    )
    
    if update.callback_query:
        await update.callback_query.edit_message_text(
            message,
            reply_markup=reply_markup,
            parse_mode='Markdown',
            disable_web_page_preview=True
        )
        await update.callback_query.answer()
    else:
        await update.message.reply_text(
            message,
            reply_markup=reply_markup,
            parse_mode='Markdown',
            disable_web_page_preview=True
        )

async def show_category(update: Update, context: ContextTypes.DEFAULT_TYPE, category: str):
    category_cars = [c for c in cars if c["Category"] == category]
    if not category_cars:
        await update.callback_query.answer("❌ لا توجد سيارات")
        return
    
    context.user_data['results'] = category_cars
    await send_car_card(update, context, category_cars[0], 0, len(category_cars), category_cars)

async def search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.message.text.lower()
    if query.startswith('/search'):
        query = query.replace('/search', '').strip()
    
    if not query:
        await update.message.reply_text("❌ اكتب: `/search Ferrari`")
        return
    
    results = []
    for car in cars:
        if (query in car["Real Name"].lower() or 
            query in car["In-Game Name"].lower() or
            query in car["Category"].lower() or
            query == str(car["ID"]) or
            query in car["Spawn Name"].lower()):
            results.append(car)
    
    if not results:
        await update.message.reply_text(f"❌ ما لقيت: `{query}`", parse_mode='Markdown')
        return
    
    context.user_data['results'] = results
    
    if len(results) == 1:
        await send_car_card(update, context, results[0], 0, 1, results)
    else:
        keyboard = []
        for car in results[:10]:
            keyboard.append([InlineKeyboardButton(
                f"{car['ID']} - {car['Real Name']}", 
                callback_data=f"select_{car['ID']}"
            )])
        keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="back")])
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            f"🔍 **نتائج البحث:** {len(results)} سيارة",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )

async def random_car(update: Update, context: ContextTypes.DEFAULT_TYPE):
    car = random.choice(cars)
    context.user_data['results'] = [car]
    await send_car_card(update, context, car, 0, 1, [car])

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    cats = set(c["Category"] for c in cars)
    text = f"📊 **الإحصائيات**\n\n🚗 السيارات: {len(cars)}\n📂 الفئات: {len(cats)}\n\n"
    
    for cat in sorted(cats):
        count = len([c for c in cars if c["Category"] == cat])
        text += f"• {cat}: {count}\n"
    
    keyboard = [[InlineKeyboardButton("🔙 رجوع", callback_data="back")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    if update.callback_query:
        await update.callback_query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')
        await update.callback_query.answer()
    else:
        await update.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("❌ تم الإلغاء")
    return ConversationHandler.END

# ============= معالجة الأزرار =============

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data
    
    if data == "back":
        await start(update, context)
    elif data == "categories":
        await categories(update, context)
    elif data == "random":
        await random_car(update, context)
    elif data == "stats":
        await stats(update, context)
    elif data == "help":
        help_text = (
            "❓ **المساعدة**\n\n"
            "/start - القائمة\n"
            "/search [كلمة] - بحث شامل\n"
            "/random - سيارة عشوائية\n"
            "/stats - إحصائيات\n"
            "/admin - لوحة المشرف\n\n"
            f"✅ {len(cars)} سيارة\n"
            "📂 20 فئة\n\n"
            "👑 **للمشرفين:**\n"
            "• اضغط /password 1234 للدخول\n"
            "• يظهر زر تعديل في كل سيارة"
        )
        keyboard = [[InlineKeyboardButton("🔙 رجوع", callback_data="back")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(help_text, reply_markup=reply_markup, parse_mode='Markdown')
        await query.answer()
    elif data == "admin_panel":
        await admin_panel(update, context)
    elif data == "admin_add":
        await admin_add_start(update, context)
    elif data == "admin_edit":
        await admin_edit_start(update, context)
    elif data == "admin_delete":
        await admin_delete_start(update, context)
    elif data == "admin_list":
        await admin_list(update, context)
    elif data == "admin_save":
        await admin_save(update, context)
    elif data.startswith("delete_"):
        await admin_delete_confirm(update, context)
    elif data.startswith("confirm_delete_"):
        await admin_delete_execute(update, context)
    elif data.startswith("edit_select_"):
        await admin_edit_select(update, context)
    elif data.startswith("edit_card_"):
        return await edit_from_card(update, context)
    elif data.startswith("edit_field_"):
        return await admin_edit_field(update, context)
    elif data.startswith("cat_"):
        await show_category(update, context, data.replace("cat_", ""))
    elif data.startswith("next_"):
        index = int(data.replace("next_", "")) + 1
        results = context.user_data.get('results', [])
        if index < len(results):
            await send_car_card(update, context, results[index], index, len(results), results)
        else:
            await query.answer("🏁 آخر سيارة")
    elif data.startswith("prev_"):
        index = int(data.replace("prev_", "")) - 1
        results = context.user_data.get('results', [])
        if index >= 0:
            await send_car_card(update, context, results[index], index, len(results), results)
        else:
            await query.answer("🏁 أول سيارة")
    elif data.startswith("select_"):
        car_id = int(data.replace("select_", ""))
        results = context.user_data.get('results', [])
        car = next((c for c in results if c["ID"] == car_id), None)
        if car:
            await send_car_card(update, context, car, results.index(car), len(results), results)
    else:
        await query.answer()

# ============= تشغيل البوت =============

def main():
    app = Application.builder().token(TOKEN).build()
    
    # محادثة الإضافة
    add_conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(admin_add_start, pattern="admin_add")],
        states={
            ADD_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_name)],
            ADD_GAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_game)],
            ADD_CATEGORY: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_category)],
            ADD_SPAWN: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_spawn)],
            ADD_URL: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_url)],
        },
        fallbacks=[CommandHandler("cancel", cancel)]
    )
    
    # محادثة التعديل
    edit_conv = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(admin_edit_field, pattern="edit_field_"),
            CallbackQueryHandler(edit_from_card, pattern="edit_card_")
        ],
        states={
            EDIT_VALUE: [MessageHandler(filters.TEXT & ~filters.COMMAND, admin_edit_value)],
        },
        fallbacks=[CommandHandler("cancel", cancel)]
    )
    
    app.add_handler(add_conv)
    app.add_handler(edit_conv)
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("categories", categories))
    app.add_handler(CommandHandler("random", random_car))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CommandHandler("search", search))
    app.add_handler(CommandHandler("admin", admin_panel))
    app.add_handler(CommandHandler("password", admin_password))
    app.add_handler(CommandHandler("cancel", cancel))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, search))
    app.add_handler(CallbackQueryHandler(button_handler))
    
    print("=" * 50)
    print("👑 بوت GTA V - نسخة التعديل الشامل")
    print(f"🚗 عدد السيارات: {len(cars)}")
    print(f"📂 عدد الفئات: {len(set(c['Category'] for c in cars))}")
    print("🔐 كلمة المرور:", ADMIN_PASSWORD)
    print("=" * 50)
    print("📌 المميزات:")
    print("✅ تعديل أي سيارة من بطاقتها")
    print("✅ إضافة سيارة جديدة")
    print("✅ حذف سيارة")
    print("✅ بحث شامل")
    print("=" * 50)
    app.run_polling()

if __name__ == "__main__":
    main()
