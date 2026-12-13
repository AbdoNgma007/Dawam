import os
import sys
from flet import *
from datetime import datetime

######## Colors
COLOR_PRIMARY = "#ef9900"
COLOR_PRIMARY_CONTAINER = "#332000"
COLOR_SURFACE = "#121212"
COLOR_SURFACE_CONTAIENR = "#1E1E1E"
COLOR_OUTLINE = "#2E2E2E"

######## Options
BORDER_RADIUS = 12

################################# Appbar
def createAppbar(title: str, text: str=''):
    return AppBar(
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
                    text,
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
        self.appbar = createAppbar(u"اهلاً بيك 👋", "الثلاثه 8 ديسمبر 2026")
        self.navigation_bar = createNavigationBar(self.__page, 0)
        self.scroll = ScrollMode.HIDDEN

        ######## Controls
        self.control_total_day = Row(
            spacing=5,
            controls=[
                Text(
                    "135",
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
            "15",
            font_family="cairo",
            weight=FontWeight.W_500,
            size=24,
        )
        self.control_order_price = Row(
            spacing=5,
            controls=[
                Text(
                    "9",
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
                border_radius=BORDER_RADIUS,
                bgcolor=COLOR_PRIMARY,
                padding=20,
                ink=True,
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
                                                "85",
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
                                                        "765",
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

                                self.createCardDay(22, "السبت"),
                                self.createCardDay(126, "الجمعه"),
                                self.createCardDay(162, "الخميس"),
                                self.createCardDay(50, "الاربعاء"),
                                self.createCardDay(144, "الثلاث"),
                                self.createCardDay(108, "الاثنين"),
                                self.createCardDay(135, "اليوم", True),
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
        ####################### Controls
        def handle_change(e: Event[DatePicker]):
            val = e.control.value
            if val:
                # لو val فيها timezone، حوّلها للتوقيت المحلي أولًا
                if val.tzinfo is not None:
                    val = val.astimezone()
                self.control_select_date.value = val.strftime("%Y-%m-%d")
                self.control_select_date.update()  # تأكد من تحديث العنصر في الواجهة

        self.control_picker = DatePicker(
            on_change=handle_change,
            locale=Locale("ar", "EG")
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
                        "سعر البونص (ج.م)",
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
                content=Text(
                    u"حفظ التسجيل",
                    font_family="cairo",
                    color=Colors.BLACK,
                    weight=FontWeight.W_700,
                    text_align=TextAlign.CENTER,
                ),
            ),

        ]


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

        ######################### Controls
        self.contorl_text_orders = Text(
            "85",
            weight=FontWeight.W_600,
            size=16,
        )
        self.contorl_text_total = Text(
            "765",
            weight=FontWeight.W_600,
            size=16,
            color=COLOR_PRIMARY,
        )
        self.contorl_text_middl_total = Text(
            "127.5",
            weight=FontWeight.W_600,
            size=16,
        )

        self.controls = [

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
                height=self.__page.height,
                spacing=10,
                controls=[
                    self.createCardHistory(
                        135,
                        15,
                        9,
                        "الثلاثاء 8 ديسمبر",
                    )
                    for i in range(20)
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
                                f"عدد الأوردرات: {orders}",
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

############## Main Function
async def main( page: Page ):

    page.title = "Dawam"
    page.window.left = 1000
    page.window.top = 200
    page.window.width = 393
    page.window.height = 720
    page.rtl = True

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

        page.update()


    page.on_view_pop = viewPop
    page.on_route_change = routeChange


    await page.push_route("/history")

    await routeChange()


if __name__ == "__main__":
    run(main)