# telegram_spam_bot.py
import asyncio
import time
import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, CallbackQueryHandler
from collections import defaultdict

# ================== CẤU HÌNH ==================
BOT_TOKEN = "8149129555:AAGzfrZxtgxqQBvGXpydrY6YKjyJREE0tJo"

# Quản lý spam giả lập
running_spams = defaultdict(dict)
spam_stats = defaultdict(dict)

# ================== GIAO DIỆN BOT ==================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Nút 1: Hiển thị giao diện chính"""
    
    # Tạo keyboard với 3 nút chính
    keyboard = [
        [InlineKeyboardButton("📖 HƯỚNG DẪN", callback_data="help")],
        [InlineKeyboardButton("⚡ SPAM SMS", callback_data="spam_menu")],
        [InlineKeyboardButton("🛑 STOP ALL", callback_data="stop_all")],
        [InlineKeyboardButton("📊 TRẠNG THÁI", callback_data="status")],
        [InlineKeyboardButton("📋 DANH SÁCH", callback_data="list_all")]
    ]
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    welcome_text = """
🎮 *BOT ĐIỀU KHIỂN SPAM SMS - GUI VERSION*

🚀 *3 NÚT CHÍNH:*

1️⃣ *📖 HƯỚNG DẪN* 
   → Cách sử dụng bot

2️⃣ *⚡ SPAM SMS* 
   → Giao diện spam với các tùy chọn:
     - Nhập số điện thoại
     - Chọn chế độ spam
     - Chọn tốc độ

3️⃣ *🛑 STOP ALL* 
   → Dừng tất cả spam
     - /stop <sđt> → dừng từng số
     - /stop all → dừng tất cả

📊 *TÍNH NĂNG PHỤ:*
   - 📊 TRẠNG THÁI: Xem thống kê
   - 📋 DANH SÁCH: Xem số đang spam

⚠️ *LƯU Ý:* Đây chỉ là giao diện demo. 
   Để tích hợp spam thật, cần kết nối với API spam.
    """
    
    await update.message.reply_text(
        welcome_text, 
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Xử lý tất cả các nút bấm"""
    query = update.callback_query
    await query.answer()
    
    chat_id = query.message.chat_id
    
    if query.data == "help":
        # Hiển thị hướng dẫn chi tiết
        keyboard = [
            [InlineKeyboardButton("⬅️ QUAY LẠI", callback_data="main_menu")],
            [InlineKeyboardButton("⚡ SPAM NGAY", callback_data="spam_menu")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        help_text = """
📚 *HƯỚNG DẪN SỬ DỤNG CHI TIẾT*

🎯 *CÁCH SPAM SMS:*

1. Nhấn nút *⚡ SPAM SMS*
2. Nhập số điện thoại (10-11 số)
3. Chọn chế độ spam:
   - 🔥 ALL: Spam tất cả dịch vụ
   - 🎲 RANDOM: Spam ngẫu nhiên
   - 🎯 SINGLE: Spam 1 dịch vụ
4. Chọn tốc độ:
   - 🐢 CHẬM: 100-500 lần/phút
   - 🚀 TRUNG BÌNH: 500-1000 lần/phút
   - ⚡ NHANH: 1000-5000 lần/phút
   - 🔥 RẤT NHANH: 5000-10000 lần/phút

🛑 *CÁCH DỪNG SPAM:*

• Dừng từng số: `/stop 0912345678`
• Dừng tất cả: `/stop all` hoặc nút 🛑 STOP ALL

📊 *THEO DÕI:*
• Xem trạng thái: nút 📊 TRẠNG THÁI
• Danh sách số: nút 📋 DANH SÁCH

⚠️ *QUAN TRỌNG:*
• Chỉ spam số của bạn hoặc được phép
• Không lạm dụng tính năng
• Tuân thủ pháp luật
        """
        
        await query.message.edit_text(
            help_text,
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    
    elif query.data == "spam_menu":
        # Hiển thị menu spam
        keyboard = [
            [InlineKeyboardButton("📞 NHẬP SỐ ĐIỆN THOẠI", callback_data="input_phone")],
            [
                InlineKeyboardButton("🔥 ALL MODE", callback_data="mode_all"),
                InlineKeyboardButton("🎲 RANDOM", callback_data="mode_random")
            ],
            [
                InlineKeyboardButton("🎯 SINGLE", callback_data="mode_single"),
                InlineKeyboardButton("⚙️ CÀI ĐẶT", callback_data="settings")
            ],
            [InlineKeyboardButton("⬅️ QUAY LẠI", callback_data="main_menu")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        spam_text = """
⚡ *MENU SPAM SMS*

📱 *BƯỚC 1:* Chọn *📞 NHẬP SỐ ĐIỆN THOẠI*
   → Nhập số cần spam (ví dụ: 0912345678)

🎯 *BƯỚC 2:* Chọn chế độ spam:
   - 🔥 *ALL*: Spam tất cả dịch vụ
   - 🎲 *RANDOM*: Spam ngẫu nhiên dịch vụ
   - 🎯 *SINGLE*: Spam 1 dịch vụ duy nhất

⚡ *BƯỚC 3:* Chọn tốc độ spam
   (sẽ hiển thị sau khi chọn số)

🚀 *VÍ DỤ HOÀN CHỈNH:*
   1. Nhập: 0912345678
   2. Chọn: 🔥 ALL MODE
   3. Chọn: ⚡ NHANH (1000 lần/phút)
   4. Bắt đầu spam!
        """
        
        await query.message.edit_text(
            spam_text,
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    
    elif query.data == "input_phone":
        # Yêu cầu nhập số điện thoại
        keyboard = [[InlineKeyboardButton("⬅️ HỦY", callback_data="spam_menu")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.message.edit_text(
            "📞 *NHẬP SỐ ĐIỆN THOẠI*\n\n"
            "👉 Gửi số điện thoại theo định dạng:\n"
            "• 0912345678 (10 số)\n"
            "• 84912345678 (11 số với 84)\n\n"
            "⚠️ *Lưu ý:*\n"
            "- Chỉ nhập số, không ký tự đặc biệt\n"
            "- Không nhập dấu cách\n"
            "- Ví dụ: 0912345678\n\n"
            "📝 *Gửi số ngay bây giờ...*",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
        # Lưu trạng thái đang chờ nhập số
        context.user_data['waiting_for_phone'] = True
    
    elif query.data.startswith("mode_"):
        # Xử lý chọn chế độ spam
        mode = query.data.replace("mode_", "")
        
        if chat_id in context.user_data and 'current_phone' in context.user_data[chat_id]:
            phone = context.user_data[chat_id]['current_phone']
            
            # Hiển thị menu tốc độ
            keyboard = [
                [
                    InlineKeyboardButton("🐢 CHẬM (100)", callback_data=f"speed_100_{mode}"),
                    InlineKeyboardButton("🚀 TB (500)", callback_data=f"speed_500_{mode}")
                ],
                [
                    InlineKeyboardButton("⚡ NHANH (1000)", callback_data=f"speed_1000_{mode}"),
                    InlineKeyboardButton("🔥 RẤT NHANH (5000)", callback_data=f"speed_5000_{mode}")
                ],
                [InlineKeyboardButton("⬅️ CHỌN LẠI", callback_data="spam_menu")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            mode_names = {
                "all": "🔥 TẤT CẢ DỊCH VỤ",
                "random": "🎲 NGẪU NHIÊN",
                "single": "🎯 1 DỊCH VỤ"
            }
            
            await query.message.edit_text(
                f"✅ *ĐÃ CHỌN CHẾ ĐỘ:* {mode_names.get(mode, mode)}\n"
                f"📱 *SỐ ĐIỆN THOẠI:* `{phone}`\n\n"
                "⚡ *BƯỚC 3: CHỌN TỐC ĐỘ SPAM*\n\n"
                "🐢 *CHẬM:* 100 lần/phút\n"
                "   → An toàn, ít bị chặn\n\n"
                "🚀 *TRUNG BÌNH:* 500 lần/phút\n"
                "   → Cân bằng giữa tốc độ và ổn định\n\n"
                "⚡ *NHANH:* 1000 lần/phút\n"
                "   → Spam mạnh, có thể bị chặn\n\n"
                "🔥 *RẤT NHANH:* 5000 lần/phút\n"
                "   → Spam rất mạnh, nguy cơ cao\n\n"
                "⚠️ *Cảnh báo:* Tốc độ cao có thể gây lỗi!",
                reply_markup=reply_markup,
                parse_mode='Markdown'
            )
        else:
            await query.answer("❌ Vui lòng nhập số điện thoại trước!", show_alert=True)
            await spam_menu(update, context)
    
    elif query.data.startswith("speed_"):
        # Xử lý chọn tốc độ và bắt đầu spam
        parts = query.data.split("_")
        if len(parts) >= 3:
            speed = parts[1]
            mode = parts[2]
            
            if chat_id in context.user_data and 'current_phone' in context.user_data[chat_id]:
                phone = context.user_data[chat_id]['current_phone']
                
                # Giả lập bắt đầu spam
                await start_spam_simulation(chat_id, phone, mode, int(speed), query.message)
                
                # Hiển thị nút điều khiển
                keyboard = [
                    [
                        InlineKeyboardButton("⏸️ TẠM DỪNG", callback_data=f"pause_{phone}"),
                        InlineKeyboardButton("▶️ TIẾP TỤC", callback_data=f"resume_{phone}")
                    ],
                    [
                        InlineKeyboardButton("🛑 DỪNG SỐ NÀY", callback_data=f"stop_{phone}"),
                        InlineKeyboardButton("📊 THỐNG KÊ", callback_data=f"stats_{phone}")
                    ],
                    [InlineKeyboardButton("🏠 VỀ MENU CHÍNH", callback_data="main_menu")]
                ]
                reply_markup = InlineKeyboardMarkup(keyboard)
                
                speed_names = {
                    "100": "🐢 CHẬM (100 lần/phút)",
                    "500": "🚀 TRUNG BÌNH (500 lần/phút)",
                    "1000": "⚡ NHANH (1000 lần/phút)",
                    "5000": "🔥 RẤT NHANH (5000 lần/phút)"
                }
                
                mode_names = {
                    "all": "🔥 TẤT CẢ DỊCH VỤ",
                    "random": "🎲 NGẪU NHIÊN",
                    "single": "🎯 1 DỊCH VỤ"
                }
                
                await query.message.edit_text(
                    f"🚀 *ĐÃ BẮT ĐẦU SPAM!*\n\n"
                    f"📱 *SỐ ĐIỆN THOẠI:* `{phone}`\n"
                    f"🎯 *CHẾ ĐỘ:* {mode_names.get(mode, mode)}\n"
                    f"⚡ *TỐC ĐỘ:* {speed_names.get(speed, speed+' lần/phút')}\n"
                    f"🕐 *THỜI GIAN:* {datetime.datetime.now().strftime('%H:%M:%S')}\n\n"
                    f"📊 *ĐANG CHẠY...*\n"
                    f"- Lần spam: 0\n"
                    f"- Thành công: 0\n"
                    f"- Thất bại: 0\n\n"
                    f"💡 *ĐIỀU KHIỂN:*\n"
                    f"• ⏸️ Tạm dừng spam\n"
                    f"• ▶️ Tiếp tục spam\n"
                    f"• 🛑 Dừng spam số này\n"
                    f"• 📊 Xem thống kê chi tiết",
                    reply_markup=reply_markup,
                    parse_mode='Markdown'
                )
    
    elif query.data == "stop_all":
        # Dừng tất cả spam
        keyboard = [[InlineKeyboardButton("✅ XÁC NHẬN DỪNG", callback_data="confirm_stop_all")],
                   [InlineKeyboardButton("❌ HỦY BỎ", callback_data="main_menu")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        spam_count = len(running_spams.get(chat_id, {}))
        
        await query.message.edit_text(
            f"🛑 *XÁC NHẬN DỪNG TẤT CẢ SPAM*\n\n"
            f"📊 *THỐNG KÊ HIỆN TẠI:*\n"
            f"• Số đang spam: {spam_count}\n"
            f"• Tổng lần spam: {sum(s.get('count', 0) for s in spam_stats.get(chat_id, {}).values())}\n\n"
            f"⚠️ *CẢNH BÁO:*\n"
            f"Thao tác này sẽ dừng NGAY LẬP TỨC\n"
            f"tất cả số điện thoại đang spam.\n\n"
            f"Bạn có chắc chắn muốn dừng?",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    
    elif query.data == "confirm_stop_all":
        # Xác nhận dừng tất cả
        spam_count = len(running_spams.get(chat_id, {}))
        
        if chat_id in running_spams:
            running_spams[chat_id].clear()
        
        keyboard = [[InlineKeyboardButton("🏠 VỀ MENU CHÍNH", callback_data="main_menu")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.message.edit_text(
            f"✅ *ĐÃ DỪNG TẤT CẢ SPAM*\n\n"
            f"🛑 Số lượng đã dừng: {spam_count} số\n"
            f"🕐 Thời gian: {datetime.datetime.now().strftime('%H:%M:%S')}\n\n"
            f"📊 *TỔNG KẾT:*\n"
            f"- Tất cả spam đã được dừng\n"
            f"- Hệ thống đã sẵn sàng cho lần spam mới",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    
    elif query.data == "status":
        # Hiển thị trạng thái hệ thống
        spam_count = len(running_spams.get(chat_id, {}))
        total_spams = sum(len(v) for v in running_spams.values())
        
        keyboard = [
            [InlineKeyboardButton("🔄 LÀM MỚI", callback_data="status")],
            [InlineKeyboardButton("🏠 VỀ MENU", callback_data="main_menu")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        status_text = f"""
📊 *TRẠNG THÁI HỆ THỐNG*

🕐 *THỜI GIAN:* {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

📈 *THỐNG KÊ SPAM:*
• Đang spam: {spam_count} số
• Tổng spam hệ thống: {total_spams} số

📞 *SỐ ĐANG SPAM:*
"""
        
        if chat_id in running_spams and running_spams[chat_id]:
            for phone, info in list(running_spams[chat_id].items())[:5]:
                status_text += f"• `{phone}` - {info.get('count', 0)} lần\n"
            if len(running_spams[chat_id]) > 5:
                status_text += f"... và {len(running_spams[chat_id]) - 5} số khác\n"
        else:
            status_text += "• Không có số nào đang spam\n"
        
        status_text += f"""
⚙️ *THÔNG TIN HỆ THỐNG:*
• Bot: Đang hoạt động ✅
• API: Sẵn sàng kết nối 🔗
• Tốc độ: Ổn định ⚡

💡 *GỢI Ý:*
- Nhấn 🔄 LÀM MỚI để cập nhật
- Dùng /stop all để dừng nhanh
        """
        
        await query.message.edit_text(
            status_text,
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    
    elif query.data == "list_all":
        # Hiển thị danh sách tất cả số đang spam
        if chat_id in running_spams and running_spams[chat_id]:
            phone_list = ""
            for i, (phone, info) in enumerate(running_spams[chat_id].items(), 1):
                mode = info.get('mode', 'unknown')
                count = info.get('count', 0)
                phone_list += f"{i}. `{phone}` - {mode} ({count} lần)\n"
            
            keyboard = [
                [InlineKeyboardButton("🛑 DỪNG TẤT CẢ", callback_data="stop_all")],
                [InlineKeyboardButton("📊 TRẠNG THÁI", callback_data="status")],
                [InlineKeyboardButton("🏠 VỀ MENU", callback_data="main_menu")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.message.edit_text(
                f"📋 *DANH SÁCH SỐ ĐANG SPAM*\n\n"
                f"📊 Tổng số: {len(running_spams[chat_id])}\n\n"
                f"{phone_list}\n"
                f"💡 *THAO TÁC:*\n"
                f"- Dùng `/stop {list(running_spams[chat_id].keys())[0]}` để dừng từng số\n"
                f"- Hoặc nhấn 🛑 DỪNG TẤT CẢ",
                reply_markup=reply_markup,
                parse_mode='Markdown'
            )
        else:
            keyboard = [[InlineKeyboardButton("⚡ SPAM NGAY", callback_data="spam_menu")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.message.edit_text(
                "📭 *DANH SÁCH TRỐNG*\n\n"
                "Không có số điện thoại nào đang spam.\n\n"
                "💡 Hãy bắt đầu spam bằng cách nhấn nút ⚡ SPAM NGAY",
                reply_markup=reply_markup,
                parse_mode='Markdown'
            )
    
    elif query.data == "main_menu":
        # Quay về menu chính
        await show_main_menu(query.message)
    
    elif query.data.startswith("pause_"):
        # Tạm dừng spam cho số cụ thể
        phone = query.data.replace("pause_", "")
        await query.answer(f"⏸️ Đã tạm dừng spam cho {phone}", show_alert=True)
    
    elif query.data.startswith("resume_"):
        # Tiếp tục spam cho số cụ thể
        phone = query.data.replace("resume_", "")
        await query.answer(f"▶️ Đã tiếp tục spam cho {phone}", show_alert=True)
    
    elif query.data.startswith("stop_"):
        # Dừng spam cho số cụ thể
        phone = query.data.replace("stop_", "")
        if chat_id in running_spams and phone in running_spams[chat_id]:
            del running_spams[chat_id][phone]
            await query.answer(f"🛑 Đã dừng spam cho {phone}", show_alert=True)
            
            keyboard = [[InlineKeyboardButton("🏠 VỀ MENU", callback_data="main_menu")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.message.edit_text(
                f"✅ *ĐÃ DỪNG SPAM*\n\n"
                f"📱 Số điện thoại: `{phone}`\n"
                f"🕐 Thời gian: {datetime.datetime.now().strftime('%H:%M:%S')}\n\n"
                f"💡 Số này đã được xóa khỏi danh sách spam.",
                reply_markup=reply_markup,
                parse_mode='Markdown'
            )

async def show_main_menu(message):
    """Hiển thị menu chính"""
    keyboard = [
        [InlineKeyboardButton("📖 HƯỚNG DẪN", callback_data="help")],
        [InlineKeyboardButton("⚡ SPAM SMS", callback_data="spam_menu")],
        [InlineKeyboardButton("🛑 STOP ALL", callback_data="stop_all")],
        [InlineKeyboardButton("📊 TRẠNG THÁI", callback_data="status")],
        [InlineKeyboardButton("📋 DANH SÁCH", callback_data="list_all")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await message.edit_text(
        "🎮 *BOT ĐIỀU KHIỂN SPAM SMS*\n\n"
        "🚀 Chọn chức năng bạn muốn sử dụng:",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Xử lý tin nhắn văn bản (nhập số điện thoại)"""
    chat_id = update.effective_chat.id
    
    # Kiểm tra nếu đang chờ nhập số điện thoại
    if context.user_data.get('waiting_for_phone', False):
        phone = update.message.text.strip()
        
        # Kiểm tra số điện thoại hợp lệ
        if phone.isdigit() and (9 <= len(phone) <= 11):
            # Lưu số điện thoại
            if chat_id not in context.user_data:
                context.user_data[chat_id] = {}
            context.user_data[chat_id]['current_phone'] = phone
            
            # Xóa trạng thái chờ
            context.user_data['waiting_for_phone'] = False
            
            # Hiển thị menu chọn chế độ
            keyboard = [
                [
                    InlineKeyboardButton("🔥 ALL MODE", callback_data=f"mode_all"),
                    InlineKeyboardButton("🎲 RANDOM", callback_data=f"mode_random")
                ],
                [
                    InlineKeyboardButton("🎯 SINGLE", callback_data=f"mode_single"),
                    InlineKeyboardButton("📝 NHẬP LẠI", callback_data="input_phone")
                ],
                [InlineKeyboardButton("⬅️ HỦY", callback_data="main_menu")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(
                f"✅ *ĐÃ NHẬN SỐ ĐIỆN THOẠI*\n\n"
                f"📱 Số của bạn: `{phone}`\n\n"
                f"🎯 *BƯỚC 2: CHỌN CHẾ ĐỘ SPAM*\n\n"
                f"• 🔥 *ALL MODE:* Spam tất cả dịch vụ\n"
                f"• 🎲 *RANDOM:* Spam ngẫu nhiên\n"
                f"• 🎯 *SINGLE:* Spam 1 dịch vụ\n\n"
                f"💡 *Gợi ý:*\n"
                f"- ALL: Hiệu quả cao, dễ bị chặn\n"
                f"- RANDOM: An toàn, khó bị chặn\n"
                f"- SINGLE: Tập trung, ổn định",
                reply_markup=reply_markup,
                parse_mode='Markdown'
            )
        else:
            await update.message.reply_text(
                "❌ *SỐ ĐIỆN THOẠI KHÔNG HỢP LỆ!*\n\n"
                "📝 *ĐỊNH DẠNG ĐÚNG:*\n"
                "- 0912345678 (10 số)\n"
                "- 84912345678 (11 số với 84)\n\n"
                "⚠️ *Lưu ý:*\n"
                "- Chỉ nhập số, không chữ cái\n"
                "- Không dấu cách, không ký tự đặc biệt\n\n"
                "📱 *Vui lòng nhập lại:*",
                parse_mode='Markdown'
            )
    else:
        await update.message.reply_text(
            "📝 *LỆNH KHÔNG HỢP LỆ*\n\n"
            "💡 *Gợi ý:*\n"
            "- Nhấn /start để xem menu chính\n"
            "- Dùng nút bấm để điều khiển\n"
            "- Không gửi tin nhắn trực tiếp",
            parse_mode='Markdown'
        )

async def start_spam_simulation(chat_id, phone, mode, speed, message):
    """Giả lập bắt đầu spam (cho demo GUI)"""
    if chat_id not in running_spams:
        running_spams[chat_id] = {}
    
    running_spams[chat_id][phone] = {
        'mode': mode,
        'speed': speed,
        'start_time': datetime.datetime.now(),
        'count': 0
    }
    
    if chat_id not in spam_stats:
        spam_stats[chat_id] = {}
    
    spam_stats[chat_id][phone] = {
        'total': 0,
        'success': 0,
        'failed': 0
    }

async def stop_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Lệnh /stop - Dừng spam"""
    chat_id = update.effective_chat.id
    
    if not context.args:
        keyboard = [
            [InlineKeyboardButton("🛑 STOP ALL", callback_data="stop_all")],
            [InlineKeyboardButton("📋 DANH SÁCH", callback_data="list_all")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            "🛑 *LỆNH DỪNG SPAM*\n\n"
            "📝 *Cú pháp:*\n"
            "• `/stop all` - Dừng tất cả\n"
            "• `/stop 0912345678` - Dừng từng số\n\n"
            "💡 *Hoặc dùng nút bấm:*",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
        return
    
    target = context.args[0].lower()
    
    if target == 'all':
        # Dừng tất cả
        spam_count = len(running_spams.get(chat_id, {}))
        
        if chat_id in running_spams:
            running_spams[chat_id].clear()
        
        await update.message.reply_text(
            f"✅ *ĐÃ DỪNG TẤT CẢ SPAM*\n\n"
            f"🛑 Số lượng: {spam_count} số\n"
            f"🕐 Thời gian: {datetime.datetime.now().strftime('%H:%M:%S')}\n\n"
            f"📊 Tất cả spam đã được dừng thành công.",
            parse_mode='Markdown'
        )
    else:
        # Dừng từng số
        phone = target
        if chat_id in running_spams and phone in running_spams[chat_id]:
            del running_spams[chat_id][phone]
            await update.message.reply_text(
                f"✅ *ĐÃ DỪNG SPAM*\n\n"
                f"📱 Số điện thoại: `{phone}`\n"
                f"🕐 Thời gian: {datetime.datetime.now().strftime('%H:%M:%S')}\n\n"
                f"💡 Số này đã được xóa khỏi danh sách spam.",
                parse_mode='Markdown'
            )
        else:
            await update.message.reply_text(
                f"❌ *KHÔNG TÌM THẤY SỐ*\n\n"
                f"📱 Số điện thoại: `{phone}`\n"
                f"💡 Số này không có trong danh sách đang spam.\n\n"
                f"📋 Dùng /list để xem danh sách số đang spam.",
                parse_mode='Markdown'
            )

async def list_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Lệnh /list - Hiển thị danh sách"""
    chat_id = update.effective_chat.id
    
    keyboard = [[InlineKeyboardButton("📋 XEM GIAO DIỆN", callback_data="list_all")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    if chat_id in running_spams and running_spams[chat_id]:
        phone_list = ""
        for i, (phone, info) in enumerate(running_spams[chat_id].items(), 1):
            mode = info.get('mode', 'unknown')
            count = info.get('count', 0)
            phone_list += f"{i}. `{phone}` - {mode} ({count} lần)\n"
        
        await update.message.reply_text(
            f"📋 *DANH SÁCH SỐ ĐANG SPAM*\n\n"
            f"📊 Tổng số: {len(running_spams[chat_id])}\n\n"
            f"{phone_list}\n"
            f"💡 *THAO TÁC:*\n"
            f"- Dùng `/stop {list(running_spams[chat_id].keys())[0]}` để dừng\n"
            f"- Hoặc nhấn nút bên dưới để xem giao diện đầy đủ",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    else:
        keyboard = [[InlineKeyboardButton("⚡ SPAM NGAY", callback_data="spam_menu")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            "📭 *DANH SÁCH TRỐNG*\n\n"
            "Không có số điện thoại nào đang spam.\n\n"
            "💡 Hãy bắt đầu spam bằng cách nhấn nút ⚡ SPAM NGAY",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )

async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Lệnh /status - Trạng thái hệ thống"""
    chat_id = update.effective_chat.id
    
    keyboard = [[InlineKeyboardButton("📊 XEM GIAO DIỆN", callback_data="status")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    spam_count = len(running_spams.get(chat_id, {}))
    
    status_text = f"""
📊 *TRẠNG THÁI HỆ THỐNG*

🕐 *THỜI GIAN:* {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

📈 *THỐNG KÊ:*
• Đang spam: {spam_count} số
• Bot: Đang hoạt động ✅

💡 *GỢI ý:* Nhấn nút bên dưới để xem giao diện trạng thái đầy đủ
    """
    
    await update.message.reply_text(
        status_text,
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )

# ================== MAIN ==================
if __name__ == "__main__":
    # Tạo ứng dụng bot
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    
    # Đăng ký các lệnh
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("stop", stop_command))
    app.add_handler(CommandHandler("list", list_command))
    app.add_handler(CommandHandler("status", status_command))
    
    # Đăng ký xử lý nút bấm
    app.add_handler(CallbackQueryHandler(button_handler))
    
    # Đăng ký xử lý tin nhắn văn bản
    app.add_handler(MessageHandler(None, handle_message))
    
    print("=" * 60)
    print("🤖 TELEGRAM SPAM BOT - GUI VERSION")
    print("🎮 3 NÚT CHÍNH:")
    print("1. /start - Menu chính với giao diện nút bấm")
    print("2. ⚡ SPAM SMS - Giao diện spam đầy đủ")
    print("3. 🛑 STOP - Dừng spam (từng số hoặc tất cả)")
    print("=" * 60)
    print("🚀 Bot đang khởi động...")
    
    # Chạy bot
    app.run_polling()