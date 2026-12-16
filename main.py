from flet import *
import flet_permission_handler as fph
import flet_webview as fwv
from datetime import datetime
import webbrowser
import platform
import sqlite3
import asyncio
import getpass
# import locale
import sys
import os
import re

# locale.setlocale(locale.LC_TIME, "ar_EG.UTF-8")


BASE_DIR = None
DIR_APPDATA = None
URL = None

if platform.system().lower() == "windows":

    if getattr(sys, "frozen", False):
        BASE_DIR = sys._MEIPASS
    else:
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))

    DIR_APPDATA = os.path.join( f"C:\\Users\\{getpass.getuser()}\\AppData\\Local", "dawam" )

else:

    DIR_APPDATA = os.path.join( "/storage/emulated/0/", "dawam" )

DIR_DATABASE = os.path.join( DIR_APPDATA, "database" )

######## Colors
COLOR_PRIMARY = "#ef9900"
COLOR_PRIMARY_CONTAINER = "#332000"
COLOR_SURFACE = "#121212"
COLOR_SURFACE_CONTAIENR = "#1E1E1E"
COLOR_OUTLINE = "#2E2E2E"

######## Options
BORDER_RADIUS = 12

################################# Edit Date
EN_TO_AR_TIME = {
    # الأيام الكاملة
    "monday": "الإثنين",
    "tuesday": "الثلاثاء",
    "wednesday": "الأربعاء",
    "thursday": "الخميس",
    "friday": "الجمعة",
    "saturday": "السبت",
    "sunday": "الأحد",
    # الأيام المختصرة
    "mon": "الإثنين",
    "tue": "الثلاثاء",
    "wed": "الأربعاء",
    "thu": "الخميس",
    "fri": "الجمعة",
    "sat": "السبت",
    "sun": "الأحد",
    # الشهور الكاملة
    "january": "يناير",
    "february": "فبراير",
    "march": "مارس",
    "april": "أبريل",
    "may": "مايو",
    "june": "يونيو",
    "july": "يوليو",
    "august": "أغسطس",
    "september": "سبتمبر",
    "october": "أكتوبر",
    "november": "نوفمبر",
    "december": "ديسمبر",
    # الشهور المختصرة
    "jan": "يناير",
    "feb": "فبراير",
    "mar": "مارس",
    "apr": "أبريل",
    "jun": "يونيو",
    "jul": "يوليو",
    "aug": "أغسطس",
    "sep": "سبتمبر",
    "sept": "سبتمبر",
    "oct": "أكتوبر",
    "nov": "نوفمبر",
    "dec": "ديسمبر",
}

# يطابق الكلمات الإنجليزية فقط (حدود الكلمات \b) لتجنب استبدال أجزاء من كلمات أخرى
_TIME_PATTERN = re.compile(
    r"\b(" + "|".join(sorted(EN_TO_AR_TIME.keys(), key=len, reverse=True)) + r")\b",
    flags=re.IGNORECASE,
)

def translate_date_text(text: str) -> str:
    return _TIME_PATTERN.sub(
        lambda match: EN_TO_AR_TIME[match.group(0).lower()],
        str(text),
    )

################################# Database
class Database:

    def __init__(self):
        self.__createTables()

    def __connect(self):
        connect = sqlite3.connect(os.path.join(DIR_DATABASE, "data.sqlite3"))
        cursor = connect.cursor()
        return connect, cursor

    def __createTables(self):
        connect, cursor = self.__connect()
        sql = """
            CREATE TABLE IF NOT EXISTS dawam(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at date,
                orders INTEGER,
                price_order FLOAT,
                price_bons FLOAT
        );
        """
        cursor.execute(sql)
        cursor.close()
        connect.close()

    def command(self, sql: str, *values):
        connect, cursor = self.__connect()
        last_opartion = cursor.execute(sql, values)
        connect.commit()
        cursor.close()
        connect.close()
        return last_opartion.lastrowid

    def select(self, sql, *values):
        connect, cursor = self.__connect()
        cursor.execute(sql, values)
        data = cursor.fetchall()
        cursor.close()
        connect.close()
        return data

################################# Appbar
def createAppbar(title: str):
    today = translate_date_text(datetime.now().strftime("%A %d %B %Y"))
    return AppBar(
        elevation_on_scroll=0,
        shadow_color=COLOR_SURFACE,
        bgcolor=COLOR_SURFACE,
        toolbar_height=75,
        title=Column(
            spacing=5,
            controls=[
                Text(
                    title,
                    font_family="Cairo",
                    weight=FontWeight.W_500,
                    size=24
                ),
                Text(
                    today,
                    size=13,
                    opacity=.5
                ),
            ]
        ),

        actions=[
            Container(
                content=Text(
                    u"دوام",
                    color=COLOR_PRIMARY,
                    font_family="cairo",
                    weight=FontWeight.W_500,
                    size=13,
                ),
                margin=Margin.only(left=16),
                bgcolor=COLOR_PRIMARY_CONTAINER,
                padding=Padding.symmetric(vertical=5, horizontal=10),
                border_radius=100,
                border=Border.all(1, COLOR_OUTLINE)
            )
        ]
    )

################################# NavigationBar
def createNavigationBar(page, index: int=0, route: str='/'):
    async def on_change(event):
        index = event.control.selected_index
        if index == 0:
            await page.push_route("/")
        elif index == 1:
            await page.push_route("/add_orders")
        elif index == 2:
            await page.push_route("/history")
        elif index == 3:
            await page.push_route("/about")

    return NavigationBar(
        bgcolor=COLOR_SURFACE_CONTAIENR,
        indicator_color=Colors.TRANSPARENT,
        selected_index=index,
        on_change=on_change,
        destinations=[
            NavigationBarDestination(
                icon=Icons.HOME_OUTLINED,
                selected_icon=Icon(Icons.HOME, COLOR_PRIMARY),
                label="الرائيسية",
            ),
            NavigationBarDestination(
                icon=Icons.ADD_CIRCLE_OUTLINE,
                selected_icon=Icon(Icons.ADD_CIRCLE, COLOR_PRIMARY),
                label="التسجيل",
            ),
            NavigationBarDestination(
                icon=Icons.HISTORY,
                selected_icon=Icon(Icons.HISTORY, COLOR_PRIMARY),
                label="السجل",
            ),
            NavigationBarDestination(
                icon=Icons.HELP_OUTLINE,
                selected_icon=Icon(Icons.HELP_OUTLINE, COLOR_PRIMARY),
                label="حول",
            ),
        ]
    )

################################# Pages

class Dashboard( View ):

    def __init__(self, page):
        super(Dashboard, self).__init__()

        self.__page = page
        self.route = "/"
        self.bgcolor = COLOR_SURFACE
        self.horizontal_alignment = CrossAxisAlignment.CENTER
        self.vertical_alignment = MainAxisAlignment.CENTER
        self.padding = Padding.symmetric(horizontal=16, vertical=8)
        self.appbar = createAppbar(u"اهلاً بيك 👋")
        self.navigation_bar = createNavigationBar(self.__page, 0)
        self.scroll = ScrollMode.HIDDEN

        ######## Database
        self.db = Database()
        self.today = datetime.now().strftime("%Y-%m-%d")
        ######## Check Row day
        self.db.command(
            """
                INSERT INTO dawam (orders, price_order, price_bons, created_at)
                SELECT ?, ?, ?, ?
                WHERE NOT EXISTS (
                    SELECT 1
                    FROM dawam
                    WHERE created_at = ?
                );
            """,
            0, 0, 0, self.today, self.today
        )
        ######## Fechall Data
        self.data_dashboard = self.db.select(
        """
            SELECT 
            IFNULL(SUM( orders * ( price_order + price_bons ) ), 0) AS total_profits,
            IFNULL(orders, 0),
            IFNULL(price_order, 0),
            IFNULL(price_bons, 0)
            FROM dawam WHERE created_at=?
        """, self.today
        )[0]
        self.data_last_six_days_total = self.handleData()
        self.data_last_six_days = self.db.select(
            """
                SELECT ( orders * (price_order + price_bons) ), created_at
                FROM dawam
                WHERE date(created_at) BETWEEN
                    date(
                        'now', 'localtime',
                        '-' || strftime('%w', 'now', 'localtime') || ' days'
                    )
                    AND
                    date(
                        'now', 'localtime',
                        '-' || strftime('%w', 'now', 'localtime') || ' days',
                        '+6 days'
                    )
                ORDER BY created_at
            """
        )
        self.data_last_six_days.reverse()

        ######## Controls
        self.control_total_day = Row(
            spacing=5,
            controls=[
                Text(
                    str(self.data_dashboard[0]),
                    font_family="cairo",
                    weight=FontWeight.W_800,
                    size=28,
                ),
                Text(
                    u"ج.م",
                    font_family="cairo",
                    weight=FontWeight.W_800,
                    size=28,
                )
            ],
        )
        self.control_count_order = Text(
            str(self.data_dashboard[1]),
            font_family="cairo",
            weight=FontWeight.W_500,
            size=24,
        )
        self.control_order_price = Row(
            spacing=5,
            controls=[
                Text(
                    str(self.data_dashboard[2]),
                    font_family="cairo",
                    weight=FontWeight.W_500,
                    size=24,
                ),
                Text(
                    u"ج.م",
                    font_family="cairo",
                    weight=FontWeight.W_500,
                    size=24,
                )
            ],
        )
        self.control_price_bons = Row(
                spacing=5,
                controls=[
                    Text(
                        str(self.data_dashboard[3]),
                        font_family="cairo",
                        weight=FontWeight.W_800,
                        size=28,
                    ),
                    Text(
                        u"ج.م",
                        font_family="cairo",
                        weight=FontWeight.W_800,
                        size=28,
                    )
                ],
            )
        
        self.controls = [

            Container(
                border=Border.all(1, COLOR_OUTLINE),
                border_radius=BORDER_RADIUS,
                bgcolor=COLOR_SURFACE_CONTAIENR,
                padding=20,
                content=Column(
                    spacing=5,
                    controls=[

                        Row(
                            alignment=MainAxisAlignment.SPACE_BETWEEN,
                            controls=[
                                Text(
                                    u"أرباح النهارده",
                                    font_family="cairo",
                                    weight=FontWeight.W_500,
                                    opacity=.8,
                                ),
                                Icon(
                                    Icons.WALLET,
                                    color=COLOR_PRIMARY,
                                ),
                            ],
                        ),

                        self.control_total_day,

                    ],
                )
            ),

            Row(
                spacing=10,
                controls=[

                    Container(
                        border=Border.all(1, COLOR_OUTLINE),
                        border_radius=BORDER_RADIUS,
                        bgcolor=COLOR_SURFACE_CONTAIENR,
                        expand=True,
                        padding=20,
                        content=Column(
                            spacing=5,
                            controls=[
        
                                Row(
                                    alignment=MainAxisAlignment.SPACE_BETWEEN,
                                    controls=[
                                        Text(
                                            u"عدد الأوردرات",
                                            font_family="cairo",
                                            weight=FontWeight.W_500,
                                            opacity=.8,
                                            size=13
                                        ),
                                        Icon(
                                            Icons.LOCAL_SHIPPING_OUTLINED,
                                            color=COLOR_PRIMARY,
                                        ),
                                    ],
                                ),
        
                                self.control_count_order,
        
                            ],
                        )
                    ),

                    Container(
                        border=Border.all(1, COLOR_OUTLINE),
                        border_radius=BORDER_RADIUS,
                        bgcolor=COLOR_SURFACE_CONTAIENR,
                        expand=True,
                        padding=20,
                        content=Column(
                            spacing=5,
                            controls=[
        
                                Row(
                                    alignment=MainAxisAlignment.SPACE_BETWEEN,
                                    controls=[
                                        Text(
                                            u"سعر الأوردر",
                                            font_family="cairo",
                                            weight=FontWeight.W_500,
                                            opacity=.8,
                                            size=13
                                        ),
                                        Icon(
                                            Icons.MONEY,
                                            color=COLOR_PRIMARY,
                                        ),
                                    ],
                                ),
        
                                self.control_order_price,
        
                            ],
                        )
                    ),

                ]
            ),

            Container(
                border=Border.all(1, COLOR_OUTLINE),
                border_radius=BORDER_RADIUS,
                bgcolor=COLOR_SURFACE_CONTAIENR,
                padding=20,
                content=Column(
                    spacing=5,
                    controls=[

                        Row(
                            alignment=MainAxisAlignment.SPACE_BETWEEN,
                            controls=[
                                Text(
                                    u"سعر البونص",
                                    font_family="cairo",
                                    weight=FontWeight.W_500,
                                    opacity=.8,
                                ),
                                Icon(
                                    Icons.CARD_GIFTCARD,
                                    color=COLOR_PRIMARY,
                                ),
                            ],
                        ),

                        self.control_price_bons,

                    ],
                )
            ),

            Container(
                border_radius=BORDER_RADIUS,
                bgcolor=COLOR_PRIMARY,
                padding=20,
                ink=True,
                on_click=lambda: asyncio.create_task(self.__page.push_route("/add_orders")),
                content=Row(
                    spacing=10,
                    alignment=MainAxisAlignment.CENTER,
                    controls=[

                        Text(
                            u"+",
                            font_family="cairo",
                            color=Colors.BLACK,
                            weight=FontWeight.W_700
                        ),
                        Text(
                            u"تسجيل أوردرات",
                            font_family="cairo",
                            color=Colors.BLACK,
                            weight=FontWeight.W_500
                        ),
                    ]
                )
            ),

            Container(
                border_radius=BORDER_RADIUS,
                bgcolor=COLOR_SURFACE_CONTAIENR,
                padding=20,
                content=Column(
                    controls=[

                        Row(
                            alignment=MainAxisAlignment.SPACE_BETWEEN,
                            controls=[
                                Text(
                                    "ملخص أخر 6 أيام",
                                    font_family="cairo",
                                    weight=FontWeight.W_700,
                                    size=16
                                ),

                                Container(
                                    on_click=lambda: asyncio.create_task(self.__page.push_route("/history")),
                                    content=Row(
                                        spacing=5,
                                        controls=[
                                            Text(
                                                "عرض التفاصيل",
                                                color=COLOR_PRIMARY,
                                                font_family="cairo",
                                                size=12,
                                            ),
                                            Icon(
                                                Icons.ARROW_FORWARD_IOS,
                                                color=COLOR_PRIMARY,
                                                size=9,
                                            )
                                        ],
                                    ),
                                )
                            ],
                        ),

                        Container(
                            border_radius=BORDER_RADIUS,
                            bgcolor=COLOR_SURFACE,
                            padding=10,
                            content=Row(
                                alignment=MainAxisAlignment.SPACE_AROUND,
                                controls=[

                                    Column(
                                        spacing=5,
                                        horizontal_alignment=CrossAxisAlignment.CENTER,
                                        controls=[
                                            Text(
                                                "إجمالي الأوردرات",
                                                font_family="cairo",
                                                opacity=.5,
                                                size=13,
                                            ),
                                            Text(
                                                str(self.data_last_six_days_total["orders"]),
                                                font_family="cairo",
                                                size=16,
                                                weight=FontWeight.W_700,
                                            )
                                        ],
                                    ),

                                    Column(
                                        spacing=5,
                                        horizontal_alignment=CrossAxisAlignment.CENTER,
                                        controls=[
                                            Text(
                                                "إجمالي الأرباح",
                                                font_family="cairo",
                                                opacity=.5,
                                                size=13,
                                            ),
                                            Row(
                                                spacing=3,
                                                controls=[
                                                    Text(
                                                        str(self.data_last_six_days_total["total_profits"]),
                                                        font_family="cairo",
                                                        size=16,
                                                        weight=FontWeight.W_700,
                                                        color=COLOR_PRIMARY
                                                    ),
                                                    Text(
                                                        "ج.م",
                                                        font_family="cairo",
                                                        size=16,
                                                        weight=FontWeight.W_700,
                                                        color=COLOR_PRIMARY
                                                    ),
                                                ]
                                            ),
                                        ],
                                    ),

                                ],
                            ),
                        ),

                        Row(
                            margin=Margin.only(top=20),
                            spacing=5,
                            alignment=MainAxisAlignment.SPACE_BETWEEN,
                            vertical_alignment=CrossAxisAlignment.END,
                            controls=[

                                self.createCardDay(dt[0], *self.callbackNameMonth(dt[1]))
                                for dt in self.data_last_six_days
                            ],
                        ),

                    ],
                )
            )
            
        ]

    def createCardDay(self, price: float, day: str, selected=False):
        max_height = 58
        height = max_height * min(price / 100, 1)
        return Column(
            expand=1,
            spacing=5,
            horizontal_alignment=CrossAxisAlignment.STRETCH,
            controls=[
                Text(
                    str(price),
                    color=COLOR_PRIMARY,
                    size=10,
                    text_align=TextAlign.CENTER,
                ),
                Container(
                    height=height,
                    bgcolor=COLOR_PRIMARY if selected else "#181818",
                    border_radius=BORDER_RADIUS,
                    alignment=Alignment.CENTER,
                ),
                Text(
                    day,
                    color=COLOR_PRIMARY if selected else "#888888",
                    size=10,
                    text_align=TextAlign.CENTER,
                ),
            ],
        )

    def handleData(self):
        data = self.db.select(" SELECT orders, price_order, price_bons FROM dawam ")
        data = self.data_last_six_days = self.db.select(
            """
                SELECT orders, price_order, price_bons
                FROM dawam
                WHERE date(created_at) BETWEEN
                    date(
                        'now', 'localtime',
                        '-' || strftime('%w', 'now', 'localtime') || ' days'
                    )
                    AND
                    date(
                        'now', 'localtime',
                        '-' || strftime('%w', 'now', 'localtime') || ' days',
                        '+6 days'
                    )
                ORDER BY created_at
            """
        )
        new_data = {}
        total_profits = 0
        orders = 0
        for dt in data:
            orders += dt[0]
            total_profits += (dt[1] + dt[2]) * dt[0]

        new_data["total_profits"] = total_profits
        new_data["orders"] = orders
        return new_data

    def callbackNameMonth(self, date):
        handel_date = datetime.strptime(date, "%Y-%m-%d")
        if handel_date.strftime("%Y-%m-%d") == self.today:
            return "اليوم", True
        else:
            name_month = translate_date_text(handel_date.strftime("%A").lower())
            return name_month, False


class AddOrders( View ):

    def __init__(self, page):
        super(AddOrders, self).__init__()

        self.__page = page
        self.route = "/add_orders"
        self.bgcolor = COLOR_SURFACE
        self.horizontal_alignment = CrossAxisAlignment.CENTER
        self.vertical_alignment = MainAxisAlignment.CENTER
        self.padding = Padding.symmetric(horizontal=16, vertical=8)
        self.appbar = createAppbar(u"تسجيل أوردرات",)
        self.navigation_bar = createNavigationBar(self.__page, 1)
        self.scroll = ScrollMode.HIDDEN
        self.spacing = 12
        ####################### Database
        self.db = Database()

        ####################### Controls
        def handle_change(e: Event[DatePicker]):
            val = e.control.value
            
            if val:
                # لو val فيها timezone، حوّلها للتوقيت المحلي أولًا
                if val.tzinfo is not None:
                    val = val.astimezone()
                self.control_select_date.value = val.strftime("%Y-%m-%d")
        
        today = datetime.now()

        self.control_picker = DatePicker(
            on_change=handle_change,
            locale=Locale("ar", "EG"),
            current_date=today,
            value=today,
            first_date=datetime(year=today.year - 1, month=1, day=1),
            last_date=datetime(year=today.year + 1, month=today.month, day=20),
        )
        self.control_select_date = Text(
            datetime.now().strftime("%Y-%m-%d"),
        )

        def handle_total(e: Event[TextField]):
            orders = self.control_textfield_orders.value
            order_price = self.control_textfield_price_order.value
            bons = self.control_textfield_bons.value
            ####### check
            orders = orders if orders else 0
            order_price = order_price if order_price else 0
            bons = bons if bons else 0
            total = int(orders) * (int(order_price) + int(bons))
            handle_text = str(order_price) if not bons else f"( {order_price} + {bons} )"
            ### change
            self.control_text_total.value = str(total)
            self.control_text_orders.value = f"{orders} اوردر"
            self.control_text_order_price_and_bons.value = handle_text


        self.control_textfield_orders = TextField(
            hint_text="0",
            bgcolor=COLOR_SURFACE_CONTAIENR,
            border_width=1,
            border_color=COLOR_OUTLINE,
            expand=True,
            border_radius=BORDER_RADIUS,
            text_size=20,
            text_style=TextStyle(
                font_family="cairo",
                weight=FontWeight.W_700
            ),
            text_align=TextAlign.CENTER,
            keyboard_type=KeyboardType.NUMBER,
            on_change=handle_total,
        )

        self.control_textfield_price_order = TextField(
            "9",
            hint_text="0",
            bgcolor=COLOR_SURFACE_CONTAIENR,
            border_width=1,
            border_color=COLOR_OUTLINE,
            expand=True,
            border_radius=BORDER_RADIUS,
            text_size=20,
            text_style=TextStyle(
                font_family="cairo",
                weight=FontWeight.W_700
            ),
            text_align=TextAlign.CENTER,
            keyboard_type=KeyboardType.NUMBER,
            on_change=handle_total,
        )

        self.control_textfield_bons = TextField(
            hint_text="0",
            bgcolor=COLOR_SURFACE_CONTAIENR,
            border_width=1,
            border_color=COLOR_OUTLINE,
            expand=True,
            border_radius=BORDER_RADIUS,
            text_size=20,
            text_style=TextStyle(
                font_family="cairo",
                weight=FontWeight.W_700
            ),
            text_align=TextAlign.CENTER,
            keyboard_type=KeyboardType.NUMBER,
            on_change=handle_total,
        )

        self.control_text_total = Text(
            "0",
            font_family="cairo",
            color=COLOR_PRIMARY,
            weight=FontWeight.W_800,
            size=24
        )

        self.control_text_orders = Text(
            f"0 اوردر",
            font_family="cairo",
            weight=FontWeight.W_500,
            opacity=.8
        )

        self.control_text_order_price_and_bons = Text(
            "9",
            font_family="cairo",
            weight=FontWeight.W_500,
            opacity=.8
        )

        self.controls = [

            Column(
                controls=[
                    Text(
                        "التاريخ",
                        font_family="cairo",
                        text_align=TextAlign.END,
                    ),
                    Container(
                        border=Border.all(1, COLOR_OUTLINE),
                        border_radius=BORDER_RADIUS,
                        bgcolor=COLOR_SURFACE_CONTAIENR,
                        padding=10,
                        content=Row(
                            alignment=MainAxisAlignment.SPACE_BETWEEN,
                            controls=[
                                Container(
                                    on_click=lambda: self.__page.show_dialog(self.control_picker),
                                    content=Icon(
                                        Icons.CALENDAR_MONTH,
                                        color=COLOR_PRIMARY
                                    ),
                                ),
                                self.control_select_date,
                            ]
                        )
                    )
                ]
            ),

            Column(
                controls=[
                    Text(
                        "عدد الأوردرات المكتملة",
                        font_family="cairo",
                        text_align=TextAlign.END,
                    ),
                    self.control_textfield_orders,
                ]
            ),

            Column(
                controls=[
                    Text(
                        "سعر الأوردر (ج.م)",
                        font_family="cairo",
                        text_align=TextAlign.END,
                    ),
                    self.control_textfield_price_order,
                ]
            ),
            
            Column(
                controls=[
                    Text(
                        "سعر البونص (اختياري)",
                        font_family="cairo",
                        text_align=TextAlign.END,
                    ),
                    self.control_textfield_bons,
                ]
            ),

            Container(
                border=Border.all(1, COLOR_PRIMARY),
                border_radius=BORDER_RADIUS,
                bgcolor="#332000",
                padding=20,
                content=Column(
                    controls=[
                        Row(
                            alignment=MainAxisAlignment.CENTER,
                            spacing=5,
                            controls=[
                                Text(
                                    "الإجمالي :",
                                    font_family="cairo",
                                    color=COLOR_PRIMARY,
                                    weight=FontWeight.W_800,
                                    size=24
                                ),
                                self.control_text_total,
                                Text(
                                    "ج.م",
                                    font_family="cairo",
                                    color=COLOR_PRIMARY,
                                    weight=FontWeight.W_800,
                                    size=24
                                ),
                            ]
                        ),

                        Row(
                            alignment=MainAxisAlignment.CENTER,
                            spacing=5,
                            controls=[
                                self.control_text_orders,
                                Text(
                                    "x",
                                    font_family="cairo",
                                    weight=FontWeight.W_500,
                                    opacity=.8
                                ),
                                self.control_text_order_price_and_bons,
                                Text(
                                    "ج.م",
                                    font_family="cairo",
                                    weight=FontWeight.W_500,
                                    opacity=.8
                                ),
                            ]
                        ),
                    ]
                )
            ),

            Container(
                border_radius=BORDER_RADIUS,
                bgcolor=COLOR_PRIMARY,
                padding=20,
                width=float("inf"),
                ink=True,
                on_click=self.addNewRecord,
                content=Text(
                    u"حفظ التسجيل",
                    font_family="cairo",
                    color=Colors.BLACK,
                    weight=FontWeight.W_700,
                    text_align=TextAlign.CENTER,
                ),
            ),

        ]

    def addNewRecord(self, event):
        date = self.control_picker.value
        if date.tzinfo is not None:
            date = date.astimezone()
        date = date.strftime("%Y-%m-%d")
        print("Date is : ", date)
        orders = self.control_textfield_orders.value
        price_order = self.control_textfield_price_order.value
        price_bons = self.control_textfield_bons.value

        orders = int(orders) if orders else 0
        price_order = int(price_order) if price_order else 0
        price_bons = int(price_bons) if price_bons else 0

        for i in (orders, price_order):
            if not i:
                alert = AlertDialog(content=Text(
                    "برجاء ملاء البيانات المطلوبة",
                    text_align=TextAlign.CENTER
                    )
                )
                self.__page.show_dialog(alert)
                return


        check = self.db.select("SELECT id FROM dawam WHERE created_at=?", date)

        if check:
            sql = """
                UPDATE dawam SET orders=?, price_order=?, price_bons=? WHERE created_at=?
            """
            values = [orders, price_order, price_bons, date]
        else:
            sql = """
                INSERT INTO dawam(created_at, orders, price_order, price_bons)
                VALUES(?, ?, ?, ?)
            """
            values = [date, orders, price_order, price_bons]

        self.db.command(sql, *values)

        alert = AlertDialog(content=Text(u"😉 تم حفظ البيانات بنجاح", text_align=TextAlign.CENTER))
        self.__page.show_dialog(alert)


class History( View ):

    def __init__(self, page):
        super(History, self).__init__()

        self.__page = page
        self.route = "/history"
        self.bgcolor = COLOR_SURFACE
        self.padding = Padding.symmetric(horizontal=16, vertical=8)
        self.appbar = createAppbar(u"سجل اخر 6 أيام",)
        self.navigation_bar = createNavigationBar(self.__page, 2)
        self.spacing = 12

        ######################### Database
        self.db = Database()
        self.data_dashboard = self.db.select(
            """
                SELECT 
                    IFNULL(SUM(orders), 0) AS total_orders,
                    IFNULL( SUM(orders * ( price_order + price_bons) ), 0 ) AS total_profits,
                    IFNULL( SUM(orders * (price_order + price_bons) ) / SUM(orders), 0 ) AS avg_profit
                FROM dawam
                    WHERE date(created_at) BETWEEN
                        date(
                            'now', 'localtime',
                            '-' || strftime('%w', 'now', 'localtime') || ' days'
                        )
                        AND
                        date(
                            'now', 'localtime',
                            '-' || strftime('%w', 'now', 'localtime') || ' days',
                            '+6 days'
                        )
                ORDER BY created_at
            """
        )[0]
        self.data_orders = self.db.select(
            """
                SELECT 
                    orders,
                    price_order,
                    price_bons,
                    created_at
                FROM dawam
                    WHERE date(created_at) BETWEEN
                        date(
                            'now', 'localtime',
                            '-' || strftime('%w', 'now', 'localtime') || ' days'
                        )
                        AND
                        date(
                            'now', 'localtime',
                            '-' || strftime('%w', 'now', 'localtime') || ' days',
                            '+6 days'
                        )
                ORDER BY created_at
            """
        )

        ######################### Controls
        self.contorl_text_orders = Text(
            str(self.data_dashboard[0]),
            weight=FontWeight.W_600,
            size=16,
        )
        self.contorl_text_total = Text(
            str(self.data_dashboard[1]),
            weight=FontWeight.W_600,
            size=16,
            color=COLOR_PRIMARY,
        )
        self.contorl_text_middl_total = Text(
            str(round(self.data_dashboard[2], 2)),
            weight=FontWeight.W_600,
            size=16,
        )

        self.controls = [

            Container(
                border=Border.all(1, COLOR_OUTLINE),
                border_radius=BORDER_RADIUS,
                bgcolor=COLOR_SURFACE_CONTAIENR,
                width=float('inf'),
                padding=5,
                content=Dropdown(
                    value="last",
                    expand=True,
                    border_width=0,
                    on_select=self.eventDropdown,
                    options=[
                        DropdownOption(key="last", text=u"الأسبوع الحالي"),
                        DropdownOption(key="all", text=u"جميع الأسابيع"),
                    ]
                )
            ),


            Row(
                spacing=5,
                controls=[
                    Container(
                        border=Border.all(1, COLOR_OUTLINE),
                        border_radius=BORDER_RADIUS,
                        bgcolor=COLOR_SURFACE_CONTAIENR,
                        expand=True,
                        padding=10,
                        content=Column(
                            spacing=5,
                            controls=[
                                Text(
                                    "إجمالي الأوردرات",
                                    font_family="cairo",
                                    opacity=.5,
                                    size=10,
                                ),
                                self.contorl_text_orders,
                            ],
                        )
                    ),
        
                    Container(
                        border=Border.all(1, COLOR_OUTLINE),
                        border_radius=BORDER_RADIUS,
                        bgcolor=COLOR_SURFACE_CONTAIENR,
                        expand=True,
                        padding=10,
                        content=Column(
                            spacing=5,
                            controls=[
                                Text(
                                    "إجمالي الأرباح",
                                    font_family="cairo",
                                    opacity=.5,
                                    size=10,
                                ),
                                Row(
                                    spacing=5,
                                    controls=[
                                        self.contorl_text_total,
                                        Text(
                                            "ج.م",
                                            font_family="cairo",
                                            color=COLOR_PRIMARY,
                                            weight=FontWeight.W_800,
                                            size=16,
                                        ),
                                    ],
                                ),
                            ],
                        )
                    ),

                    Container(
                        border=Border.all(1, COLOR_OUTLINE),
                        border_radius=BORDER_RADIUS,
                        bgcolor=COLOR_SURFACE_CONTAIENR,
                        expand=True,
                        padding=10,
                        content=Column(
                            spacing=5,
                            controls=[
                                Text(
                                    "متوسط اليوم",
                                    font_family="cairo",
                                    opacity=.5,
                                    size=10,
                                ),
                                Row(
                                    spacing=5,
                                    controls=[
                                        self.contorl_text_middl_total,
                                        Text(
                                            "ج.م",
                                            font_family="cairo",
                                            weight=FontWeight.W_800,
                                            size=16,
                                        ),
                                    ],
                                ),
                            ],
                        )
                    ),
                ]
            ),

            ListView(
                auto_scroll=True,
                scroll=ScrollMode.HIDDEN,
                expand=True,
                spacing=10,
                controls=[
                    self.createCardHistory(
                        orders * (price_order + price_bons),
                        orders,
                        price_order,
                        created_at,
                        price_bons,
                    )
                    for orders, price_order, price_bons, created_at in self.data_orders
                ]
            ),

            
        ]

    def createCardHistory(self, 
                          total: float, 
                          orders: int, 
                          price_order: float,
                          date: str,
                          bons: float=0,
    ):
        date = translate_date_text(datetime.strptime(date, "%Y-%m-%d").strftime("%A %d %B"))
        return Container(
            border=Border.all(1, COLOR_OUTLINE),
            border_radius=BORDER_RADIUS,
            bgcolor=COLOR_SURFACE_CONTAIENR,
            expand=True,
            padding=10,
            content=Column(
                spacing=10,
                controls=[
                    Row(
                        alignment=MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            Text(
                                date,
                                font_family="cairo",
                                weight=FontWeight.W_500,
                            ),
                            Row(
                                spacing=5,
                                controls=[
                                    Text(
                                        str(total),
                                        font_family="cairo",
                                        weight=FontWeight.W_800,
                                        size=16,
                                        color=COLOR_PRIMARY,
                                    ),
                                    Text(
                                        "ج.م",
                                        font_family="cairo",
                                        weight=FontWeight.W_800,
                                        size=16,
                                        color=COLOR_PRIMARY,
                                    ),
                                ],
                            ),
                        ],
                    ),

                    Row(
                        spacing=5,
                        alignment=MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            Text(
                                f"الأوردرات: {orders}",
                                font_family="cairo",
                            ),
                            Text(
                                f"سعر الأوردر: {price_order} ج.م",
                                font_family="cairo",
                            ),
                            Text(
                                f"البونص: {bons} ج.م",
                                font_family="cairo",
                            ),
                        ],
                    ),
                ],
            ),
        )

    def eventDropdown(self, event: Event[Dropdown]):
        value = event.control.value
        data_dashboard = []
        data_orders = []

        if value == "last":
            data_dashboard = self.db.select(
                """
                    SELECT 
                        IFNULL(SUM(orders), 0) AS total_orders,
                        IFNULL( SUM(orders * ( price_order + price_bons) ), 0 ) AS total_profits,
                        IFNULL( SUM(orders * (price_order + price_bons) ) / SUM(orders), 0 ) AS avg_profit
                    FROM dawam
                        WHERE date(created_at) BETWEEN
                            date(
                                'now', 'localtime',
                                '-' || strftime('%w', 'now', 'localtime') || ' days'
                            )
                            AND
                            date(
                                'now', 'localtime',
                                '-' || strftime('%w', 'now', 'localtime') || ' days',
                                '+6 days'
                            )
                    ORDER BY created_at
                """
            )[0]
            data_orders = self.db.select(
                """
                    SELECT 
                        orders,
                        price_order,
                        price_bons,
                        created_at
                    FROM dawam
                        WHERE date(created_at) BETWEEN
                            date(
                                'now', 'localtime',
                                '-' || strftime('%w', 'now', 'localtime') || ' days'
                            )
                            AND
                            date(
                                'now', 'localtime',
                                '-' || strftime('%w', 'now', 'localtime') || ' days',
                                '+6 days'
                            )
                    ORDER BY created_at
                """
            )
        elif value == "all":
            data_dashboard = self.db.select(
                """
                    SELECT 
                        IFNULL(SUM(orders), 0) AS total_orders,
                        IFNULL( SUM(orders * ( price_order + price_bons) ), 0 ) AS total_profits,
                        IFNULL( SUM(orders * (price_order + price_bons) ) / SUM(orders), 0 ) AS avg_profit
                    FROM dawam
                    ORDER BY created_at
                """
            )[0]
            data_orders = self.db.select(
                """
                    SELECT 
                        orders,
                        price_order,
                        price_bons,
                        created_at
                    FROM dawam
                    ORDER BY created_at
                """
            )

        # change
        self.contorl_text_orders.value = str(data_dashboard[0])
        self.contorl_text_total.value = str(data_dashboard[1])
        self.contorl_text_middl_total.value = str(round(data_dashboard[2], 2))

        # format listview control
        contorl_listview = self.controls[-1]
        contorl_listview.controls.clear()

        # create cards in listview control
        for orders, price_order, price_bons, created_at in data_orders:
            contorl_listview.controls.append(
                self.createCardHistory(
                    orders * (price_order + price_bons),
                    orders,
                    price_order,
                    created_at,
                    price_bons,
                )
            )


class About(View):

    def __init__(self, page):
        super().__init__()
        self.__page = page
        self.route = "/about"
        self.padding = Padding.symmetric(horizontal=20, vertical=35)
        self.spacing = 20
        self.scroll = ScrollMode.HIDDEN
        self.navigation_bar = createNavigationBar(self.__page, 3)
        self.horizontal_alignment = CrossAxisAlignment.CENTER
        self.vertical_alignment = MainAxisAlignment.CENTER
        self.bgcolor = COLOR_SURFACE

        self.controls = [
            Container(
                content=Image(
                    "author.jpg",
                    width=185,
                    height=185,
                    border_radius=200,
                    fit=BoxFit.COVER
                ),
                border_radius=200,
                border=Border.all(2,COLOR_PRIMARY)
            ),

            Container(
                border_radius=10,
                border=Border.all(1, COLOR_SURFACE_CONTAIENR),
                padding=10,
                on_click=lambda e: self.open_url("www.linkedin.com/in/abdongma"),
                ink=True,
                on_hover=self.event_hover,
                content=Row(
                    alignment=MainAxisAlignment.CENTER,
                    controls=[
                        Image(
                            "socials/linkedin.png",
                            width=30,
                            height=25
                        ),
                        Text(
                            "Linked In",
                            font_family="font-bold",
                            size=20,
                            color="white"
                        )
                    ],
                )
            ),
            
            Container(
                border_radius=10,
                border=Border.all(1, COLOR_SURFACE_CONTAIENR),
                padding=10,
                on_click=lambda e: self.open_url("https://www.youtube.com/@ngmascript"),
                ink=True,
                on_hover=self.event_hover,
                content=Row(
                    alignment=MainAxisAlignment.CENTER,
                    controls=[
                        Image(
                            "socials/youtube.png",
                            width=30,
                            height=25
                        ),
                        Text(
                            "Youtube",
                            font_family="font-bold",
                            size=20,
                            color="white"
                        )
                    ],
                )
            ),

            Container(
                border_radius=10,
                border=Border.all(1, COLOR_SURFACE_CONTAIENR),
                padding=10,
                on_click=lambda e: self.open_url("https://github.com/AbdoNgma007"),
                ink=True,
                on_hover=self.event_hover,
                content=Row(
                    alignment=MainAxisAlignment.CENTER,
                    controls=[
                        Image(
                            "socials/github.png",
                            width=30,
                            height=25,
                            color="white"
                        ),
                        Text(
                            "Github",
                            font_family="font-bold",
                            size=20,
                            color="white"
                        )
                    ],
                )
            ),

            Container(
                border_radius=10,
                border=Border.all(1, COLOR_SURFACE_CONTAIENR),
                padding=10,
                on_click=lambda e: self.open_url("https://www.facebook.com/@ngmascript"),
                ink=True,
                on_hover=self.event_hover,
                content=Row(
                    alignment=MainAxisAlignment.CENTER,
                    controls=[
                        Image(
                            "socials/facebook.png",
                            width=30,
                            height=25
                        ),
                        Text(
                            "Facebook",
                            font_family="font-bold",
                            size=20,
                            color="white"
                        )
                    ],
                )
            ),

            Container(
                border_radius=10,
                border=Border.all(1, COLOR_SURFACE_CONTAIENR),
                padding=10,
                on_click=lambda e: self.open_url("https://www.instagram.com/abdo_ngma/"),
                ink=True,
                on_hover=self.event_hover,
                content=Row(
                    alignment=MainAxisAlignment.CENTER,
                    controls=[
                        Image(
                            "socials/instagram.png",
                            width=30,
                            height=25
                        ),
                        Text(
                            "Instagram",
                            font_family="font-bold",
                            size=20,
                            color="white"
                        )
                    ],
                )
            ),

        ]

    def open_url(self, url: str):
        global URL

        current_platform = platform.system()

        if current_platform.lower() == 'windows':
            webbrowser.open_new_tab(url)
        else:
            URL = url
            asyncio.create_task( self.__page.push_route("/openurl") )

    def event_hover(self, e):
        color = COLOR_PRIMARY
        e.control.bgcolor = color if e.control.bgcolor != color else "TRANSPARENT"


class OpenUrl(View):

    def __init__(self, page):
        super().__init__()
        self.__page = page
        self.route = "/openurl"
        self.scroll = ScrollMode.HIDDEN
        self.padding = 0
        self.horizontal_alignment = CrossAxisAlignment.CENTER
        self.vertical_alignment = MainAxisAlignment.CENTER
        self.navigation_bar = createNavigationBar(self.__page, 3)
        self.expand=True
        self.height = self.__page.height
        self.controls = [
            fwv.WebView(
                url=URL,
                expand=True,
                height=self.__page.height,
            )
        ]

       
############## Main Function
async def check_storage_permission(page):
    ph = fph.PermissionHandler()

    page.services.append(ph)

    status = await ph.get_status(fph.Permission.MANAGE_EXTERNAL_STORAGE)

    if status == fph.PermissionStatus.GRANTED:
        return True

    status = await ph.request(fph.Permission.MANAGE_EXTERNAL_STORAGE)

    if status == fph.PermissionStatus.GRANTED:
        return True

    page.show_dialog(
        SnackBar(
            Text("يجب السماح للتطبيق بالوصول إلى التخزين ل تخزين الكلمات و المعاني و النتائج و الاحصائيات", text_align=TextAlign.CENTER)
        )
    )

    return False


async def main( page: Page ):

    page.title = "Dawam"
    # page.window.left = 1000
    # page.window.top = 200
    # page.window.width = 393
    # page.window.height = 720
    page.rtl = True

    # ==============================
    # Permission
    # ==============================
    if platform.system().lower() != "windows":

        has_permission = await check_storage_permission(page)

        if not has_permission:
            os._exit(0)
    

    os.makedirs( DIR_DATABASE, exist_ok=True )

    async def viewPop(event):
        if page.views:
            page.views.remove(event.route)
            route = page.views[-1].route
            await page.push_route(route)

    async def routeChange(event=None):
        page.views.clear()

        if page.route == "/":
            page.views.append( Dashboard( page ) )

        elif page.route == "/add_orders":
            page.views.append( AddOrders( page ) )

        elif page.route == "/history":
            page.views.append( History( page ) )

        elif page.route == "/about":
            page.views.append( About( page ) )

        elif page.route == "/openurl":
            page.views.append( OpenUrl( page ) )

        page.update()


    page.on_view_pop = viewPop
    page.on_route_change = routeChange


    await page.push_route("/")

    await routeChange()


if __name__ == "__main__":
    run(main, assets_dir="assets")