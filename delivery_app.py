import mysql.connector


# ==================== КЛАСС ДЛЯ РАБОТЫ С БАЗОЙ ДАННЫХ ====================

class DeliveryDB:
    """Класс для управления подключением и операциями с БД курьерской доставки."""

    def __init__(self):
        self.conn = None

    def connect(self):
        """Устанавливает соединение с MySQL."""
        try:
            self.conn = mysql.connector.connect(
                host="localhost",
                port=3306,
                database="mydb",
                user="root",
                password="root"   # <-- замени на свой пароль
            )
            print("[OK] Подключено к базе данных!")
            return True
        except Exception as e:
            print(f"[ERROR] Ошибка подключения: {e}")
            return False

    def close(self):
        if self.conn:
            self.conn.close()
            print("[INFO] Соединение закрыто")

    # ==================== ВСПОМОГАТЕЛЬНЫЕ МЕТОДЫ ====================

    def get_tariff_list(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT tariff_id, name, price_per_km FROM tariff ORDER BY tariff_id")
        result = cursor.fetchall()
        cursor.close()
        return result

    def get_warehouse_list(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT warehouse_id, name, city FROM warehouse ORDER BY warehouse_id")
        result = cursor.fetchall()
        cursor.close()
        return result

    def get_courier_list(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT courier_id, full_name, status, rating FROM courier ORDER BY courier_id LIMIT 50")
        result = cursor.fetchall()
        cursor.close()
        return result

    def get_order_list(self):
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT o.order_id, c.full_name, o.delivery_status, o.total_cost
            FROM `order` o
            LEFT JOIN client c ON o.client_id = c.client_id
            ORDER BY o.order_id DESC LIMIT 50
        """)
        result = cursor.fetchall()
        cursor.close()
        return result

    # ==================== CRUD: client (КЛИЕНТЫ) ====================

    def get_all_clients(self):
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT client_id, full_name, phone_number, email, city
            FROM client ORDER BY client_id DESC LIMIT 100
        """)
        result = cursor.fetchall()
        cursor.close()
        return result

    def get_client_by_id(self, client_id):
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT client_id, full_name, phone_number, email, city, street, building, postal_code
            FROM client WHERE client_id = %s
        """, (client_id,))
        result = cursor.fetchone()
        cursor.close()
        return result

    def add_client(self, full_name, phone_number, email, city, street, building, postal_code):
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO client (full_name, phone_number, email, city, street, building, postal_code)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (full_name, phone_number, email, city, street, building, postal_code))
        self.conn.commit()
        cursor.close()
        print(f"[OK] Клиент '{full_name}' добавлен!")

    def update_client(self, client_id, full_name, phone_number, email, city):
        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE client SET full_name=%s, phone_number=%s, email=%s, city=%s
            WHERE client_id=%s
        """, (full_name, phone_number, email, city, client_id))
        self.conn.commit()
        cursor.close()
        print(f"[OK] Клиент с ID={client_id} обновлён!")

    def delete_client(self, client_id):
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM client WHERE client_id=%s", (client_id,))
        self.conn.commit()
        cursor.close()
        print(f"[OK] Клиент с ID={client_id} удалён!")

    # ==================== CRUD: order (ЗАКАЗЫ) ====================

    def get_all_orders(self):
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT o.order_id, c.full_name, o.delivery_status,
                   o.weight, o.total_cost, t.name AS tariff
            FROM `order` o
            LEFT JOIN client c ON o.client_id = c.client_id
            LEFT JOIN tariff t ON o.tariff_id  = t.tariff_id
            ORDER BY o.order_id DESC LIMIT 100
        """)
        result = cursor.fetchall()
        cursor.close()
        return result

    def get_order_by_id(self, order_id):
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT order_id, delivery_status, weight, total_cost,
                   client_id, tariff_id, warehouse_id
            FROM `order` WHERE order_id = %s
        """, (order_id,))
        result = cursor.fetchone()
        cursor.close()
        return result

    def add_order(self, delivery_status, weight, total_cost, client_id, tariff_id, warehouse_id):
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO `order` (delivery_status, weight, total_cost, client_id, tariff_id, warehouse_id)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (delivery_status, weight, total_cost, client_id, tariff_id, warehouse_id))
        self.conn.commit()
        last_id = cursor.lastrowid
        cursor.close()
        print(f"[OK] Заказ добавлен! ID нового заказа: {last_id}")
        return last_id

    def update_order(self, order_id, delivery_status, weight, total_cost):
        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE `order` SET delivery_status=%s, weight=%s, total_cost=%s
            WHERE order_id=%s
        """, (delivery_status, weight, total_cost, order_id))
        self.conn.commit()
        cursor.close()
        print(f"[OK] Заказ с ID={order_id} обновлён!")

    def delete_order(self, order_id):
        cursor = self.conn.cursor()
        # Сначала удаляем связанные доставки (внешний ключ)
        cursor.execute("DELETE FROM delivery WHERE order_id=%s", (order_id,))
        cursor.execute("DELETE FROM `order` WHERE order_id=%s", (order_id,))
        self.conn.commit()
        cursor.close()
        print(f"[OK] Заказ с ID={order_id} и его доставки удалены!")

    # ==================== CRUD: courier (КУРЬЕРЫ) ====================

    def get_all_couriers(self):
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT c.courier_id, c.full_name, c.phone_number,
                   c.rating, c.status, w.name AS warehouse
            FROM courier c
            LEFT JOIN warehouse w ON c.warehouse_id = w.warehouse_id
            ORDER BY c.courier_id DESC LIMIT 100
        """)
        result = cursor.fetchall()
        cursor.close()
        return result

    def get_courier_by_id(self, courier_id):
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT courier_id, full_name, phone_number, rating, status, warehouse_id
            FROM courier WHERE courier_id = %s
        """, (courier_id,))
        result = cursor.fetchone()
        cursor.close()
        return result

    def add_courier(self, full_name, phone_number, rating, status, warehouse_id):
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO courier (full_name, phone_number, rating, status, warehouse_id)
            VALUES (%s, %s, %s, %s, %s)
        """, (full_name, phone_number, rating, status, warehouse_id))
        self.conn.commit()
        cursor.close()
        print(f"[OK] Курьер '{full_name}' добавлен!")

    def update_courier(self, courier_id, full_name, phone_number, rating, status):
        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE courier SET full_name=%s, phone_number=%s, rating=%s, status=%s
            WHERE courier_id=%s
        """, (full_name, phone_number, rating, status, courier_id))
        self.conn.commit()
        cursor.close()
        print(f"[OK] Курьер с ID={courier_id} обновлён!")

    def delete_courier(self, courier_id):
        cursor = self.conn.cursor()
        # Сначала удаляем связанные доставки
        cursor.execute("DELETE FROM delivery WHERE courier_id=%s", (courier_id,))
        cursor.execute("DELETE FROM courier WHERE courier_id=%s", (courier_id,))
        self.conn.commit()
        cursor.close()
        print(f"[OK] Курьер с ID={courier_id} удалён!")

    # ==================== МНОГИЕ-КО-МНОГИМ: delivery (ДОСТАВКИ) ====================
    # delivery — связующая таблица между order и courier

    def get_deliveries_for_order(self, order_id):
        """Получить всех курьеров назначенных на заказ."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT d.delivery_id, c.full_name AS courier, c.phone_number,
                   d.status, d.departure_time, d.arrival_time
            FROM delivery d
            LEFT JOIN courier c ON d.courier_id = c.courier_id
            WHERE d.order_id = %s
            ORDER BY d.delivery_id
        """, (order_id,))
        result = cursor.fetchall()
        cursor.close()
        return result

    def get_deliveries_for_courier(self, courier_id):
        """Получить все заказы назначенные на курьера."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT d.delivery_id, o.order_id, cl.full_name AS client,
                   o.delivery_status, o.total_cost, d.status AS delivery_status
            FROM delivery d
            LEFT JOIN `order` o  ON d.order_id  = o.order_id
            LEFT JOIN client cl  ON o.client_id  = cl.client_id
            WHERE d.courier_id = %s
            ORDER BY d.delivery_id DESC
        """, (courier_id,))
        result = cursor.fetchall()
        cursor.close()
        return result

    def assign_courier_to_order(self, order_id, courier_id, status='Назначена'):
        """Назначить курьера на заказ (добавить запись в delivery)."""
        cursor = self.conn.cursor()
        # Проверяем — не назначен ли уже этот курьер на этот заказ
        cursor.execute("""
            SELECT delivery_id FROM delivery
            WHERE order_id=%s AND courier_id=%s
        """, (order_id, courier_id))
        existing = cursor.fetchone()
        if existing:
            print(f"[WARN] Этот курьер уже назначен на заказ #{order_id}!")
            cursor.close()
            return
        cursor.execute("""
            INSERT INTO delivery (status, order_id, courier_id)
            VALUES (%s, %s, %s)
        """, (status, order_id, courier_id))
        self.conn.commit()
        cursor.close()
        print(f"[OK] Курьер #{courier_id} назначен на заказ #{order_id}!")

    def update_delivery_status(self, delivery_id, status):
        """Обновить статус доставки."""
        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE delivery SET status=%s WHERE delivery_id=%s
        """, (status, delivery_id))
        self.conn.commit()
        cursor.close()
        print(f"[OK] Статус доставки #{delivery_id} обновлён на '{status}'!")

    def remove_courier_from_order(self, delivery_id):
        """Убрать курьера с заказа (удалить запись из delivery)."""
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM delivery WHERE delivery_id=%s", (delivery_id,))
        self.conn.commit()
        cursor.close()
        print(f"[OK] Доставка #{delivery_id} удалена!")

    # ==================== АНАЛИТИЧЕСКИЕ ЗАПРОСЫ ====================

    def query_top_clients_by_spending(self, limit):
        """Топ клиентов по сумме заказов."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT c.full_name, c.city,
                   COUNT(o.order_id)  AS orders_count,
                   SUM(o.total_cost)  AS total_spent
            FROM client c
            LEFT JOIN `order` o ON c.client_id = o.client_id
            GROUP BY c.client_id, c.full_name, c.city
            HAVING total_spent IS NOT NULL
            ORDER BY total_spent DESC
            LIMIT %s
        """, (limit,))
        result = cursor.fetchall()
        cursor.close()
        return result

    def query_orders_by_status_and_city(self, status, city):
        """Заказы по статусу и городу клиента."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT o.order_id, c.full_name, c.city,
                   o.delivery_status, o.weight, o.total_cost,
                   t.name AS tariff
            FROM `order` o
            LEFT JOIN client c ON o.client_id = c.client_id
            LEFT JOIN tariff t ON o.tariff_id  = t.tariff_id
            WHERE o.delivery_status = %s AND c.city = %s
            ORDER BY o.total_cost DESC
        """, (status, city))
        result = cursor.fetchall()
        cursor.close()
        return result

    def query_courier_stats(self, min_rating):
        """Статистика курьеров: количество доставок и средняя стоимость заказов.
        Параметр: минимальный рейтинг курьера."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT c.full_name,
                   c.rating,
                   c.status,
                   COUNT(d.delivery_id)       AS total_deliveries,
                   ROUND(AVG(o.total_cost),2) AS avg_order_cost,
                   w.name                     AS warehouse
            FROM courier c
            LEFT JOIN delivery  d ON c.courier_id = d.courier_id
            LEFT JOIN `order`   o ON d.order_id   = o.order_id
            LEFT JOIN warehouse w ON c.warehouse_id = w.warehouse_id
            WHERE c.rating >= %s
            GROUP BY c.courier_id, c.full_name, c.rating, c.status, w.name
            ORDER BY total_deliveries DESC
            LIMIT 20
        """, (min_rating,))
        result = cursor.fetchall()
        cursor.close()
        return result

    def query_orders_by_weight_range(self, min_weight, max_weight):
        """Аналитика: заказы в заданном диапазоне веса с информацией о клиенте и тарифе.
        Параметры: минимальный и максимальный вес."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT o.order_id,
                   c.full_name        AS client,
                   c.city,
                   o.weight,
                   o.total_cost,
                   o.delivery_status,
                   t.name             AS tariff,
                   t.price_per_km
            FROM `order` o
            LEFT JOIN client  c ON o.client_id = c.client_id
            LEFT JOIN tariff  t ON o.tariff_id  = t.tariff_id
            WHERE o.weight BETWEEN %s AND %s
            ORDER BY o.weight DESC
            LIMIT 50
        """, (min_weight, max_weight))
        result = cursor.fetchall()
        cursor.close()
        return result

    def query_warehouse_load(self):
        """Аналитика: загруженность складов — количество заказов и курьеров по каждому складу.
        Без параметров — показывает полную картину по всем складам."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT w.name                        AS warehouse,
                   w.city,
                   COUNT(DISTINCT o.order_id)    AS orders_count,
                   COUNT(DISTINCT c.courier_id)  AS couriers_count,
                   ROUND(SUM(o.total_cost), 2)   AS total_revenue,
                   ROUND(AVG(o.total_cost), 2)   AS avg_order_cost
            FROM warehouse w
            LEFT JOIN `order`  o ON w.warehouse_id = o.warehouse_id
            LEFT JOIN courier  c ON w.warehouse_id = c.warehouse_id
            GROUP BY w.warehouse_id, w.name, w.city
            ORDER BY orders_count DESC
        """)
        result = cursor.fetchall()
        cursor.close()
        return result


# ==================== ФУНКЦИИ ВЫВОДА ====================

def print_clients(clients):
    if not clients:
        print("\n[INFO] Нет данных"); return
    id_w=4; name_w=35; phone_w=18; email_w=28; city_w=20
    sep = "-" * (id_w+name_w+phone_w+email_w+city_w+10)
    print("\n"+sep)
    print(f"{'ID':<{id_w}} {'ФИО':<{name_w}} {'Телефон':<{phone_w}} {'Email':<{email_w}} {'Город':<{city_w}}")
    print(sep)
    for c in clients:
        print(f"{c[0]:<{id_w}} {str(c[1])[:32]:<{name_w}} {str(c[2] or '-')[:15]:<{phone_w}} "
              f"{str(c[3] or '-')[:25]:<{email_w}} {str(c[4] or '-')[:17]:<{city_w}}")
    print(sep)

def print_orders(orders):
    if not orders:
        print("\n[INFO] Нет данных"); return
    id_w=6; name_w=30; status_w=18; weight_w=10; cost_w=12; tariff_w=20
    sep = "-" * (id_w+name_w+status_w+weight_w+cost_w+tariff_w+12)
    print("\n"+sep)
    print(f"{'ID':<{id_w}} {'Клиент':<{name_w}} {'Статус':<{status_w}} "
          f"{'Вес(кг)':<{weight_w}} {'Стоимость':<{cost_w}} {'Тариф':<{tariff_w}}")
    print(sep)
    for o in orders:
        print(f"{o[0]:<{id_w}} {str(o[1] or '-')[:27]:<{name_w}} {str(o[2] or '-')[:15]:<{status_w}} "
              f"{str(o[3] or '-'):<{weight_w}} {str(o[4] or '-'):<{cost_w}} {str(o[5] or '-')[:17]:<{tariff_w}}")
    print(sep)

def print_couriers(couriers):
    if not couriers:
        print("\n[INFO] Нет данных"); return
    id_w=6; name_w=33; phone_w=18; rating_w=8; status_w=15; wh_w=20
    sep = "-" * (id_w+name_w+phone_w+rating_w+status_w+wh_w+12)
    print("\n"+sep)
    print(f"{'ID':<{id_w}} {'ФИО':<{name_w}} {'Телефон':<{phone_w}} "
          f"{'Рейтинг':<{rating_w}} {'Статус':<{status_w}} {'Склад':<{wh_w}}")
    print(sep)
    for c in couriers:
        print(f"{c[0]:<{id_w}} {str(c[1])[:30]:<{name_w}} {str(c[2] or '-')[:15]:<{phone_w}} "
              f"{str(c[3] or '-'):<{rating_w}} {str(c[4] or '-')[:12]:<{status_w}} {str(c[5] or '-')[:17]:<{wh_w}}")
    print(sep)

def print_deliveries(deliveries):
    if not deliveries:
        print("\n[INFO] Доставок нет"); return
    id_w=6; name_w=30; phone_w=18; status_w=15; dep_w=22; arr_w=22
    sep = "-" * (id_w+name_w+phone_w+status_w+dep_w+arr_w+12)
    print("\n"+sep)
    print(f"{'Дост.ID':<{id_w}} {'Курьер':<{name_w}} {'Телефон':<{phone_w}} "
          f"{'Статус':<{status_w}} {'Отправление':<{dep_w}} {'Прибытие':<{arr_w}}")
    print(sep)
    for d in deliveries:
        print(f"{d[0]:<{id_w}} {str(d[1] or '-')[:27]:<{name_w}} {str(d[2] or '-')[:15]:<{phone_w}} "
              f"{str(d[3] or '-')[:12]:<{status_w}} {str(d[4] or '-'):<{dep_w}} {str(d[5] or '-'):<{arr_w}}")
    print(sep)

def print_courier_deliveries(rows):
    if not rows:
        print("\n[INFO] Доставок нет"); return
    id_w=6; ord_w=8; client_w=28; ostatus_w=18; cost_w=12; dstatus_w=15
    sep = "-" * (id_w+ord_w+client_w+ostatus_w+cost_w+dstatus_w+12)
    print("\n"+sep)
    print(f"{'Дост.ID':<{id_w}} {'Заказ':<{ord_w}} {'Клиент':<{client_w}} "
          f"{'Ст.заказа':<{ostatus_w}} {'Стоимость':<{cost_w}} {'Ст.доставки':<{dstatus_w}}")
    print(sep)
    for r in rows:
        print(f"{r[0]:<{id_w}} {r[1]:<{ord_w}} {str(r[2] or '-')[:25]:<{client_w}} "
              f"{str(r[3] or '-')[:15]:<{ostatus_w}} {str(r[4] or '-'):<{cost_w}} {str(r[5] or '-')[:12]:<{dstatus_w}}")
    print(sep)

def print_tariffs(tariffs):
    if not tariffs:
        print("\n[INFO] Нет тарифов"); return
    print("\nДоступные тарифы:")
    print("-" * 45)
    for t in tariffs:
        print(f"  {t[0]:<4} {t[1]:<22} {t[2]} руб/км")
    print("-" * 45)

def print_warehouses(warehouses):
    if not warehouses:
        print("\n[INFO] Нет складов"); return
    print("\nДоступные склады:")
    print("-" * 45)
    for w in warehouses:
        print(f"  {w[0]:<4} {w[1]:<25} {w[2]}")
    print("-" * 45)

def print_courier_list(couriers):
    if not couriers:
        print("\n[INFO] Нет курьеров"); return
    print("\nДоступные курьеры:")
    print("-" * 55)
    for c in couriers:
        print(f"  {c[0]:<4} {str(c[1])[:28]:<30} {str(c[2]):<12} рейтинг: {c[3]}")
    print("-" * 55)

def print_order_list(orders):
    if not orders:
        print("\n[INFO] Нет заказов"); return
    print("\nПоследние заказы:")
    print("-" * 65)
    for o in orders:
        print(f"  {o[0]:<6} {str(o[1] or '-')[:25]:<27} {str(o[2]):<18} {o[3]} руб.")
    print("-" * 65)

def print_top_clients(clients):
    if not clients:
        print("\n[INFO] Нет данных"); return
    name_w=35; city_w=20; count_w=10; total_w=15
    sep = "-" * (name_w+city_w+count_w+total_w+8)
    print("\n"+sep)
    print(f"{'ФИО клиента':<{name_w}} {'Город':<{city_w}} {'Заказов':<{count_w}} {'Сумма (руб)':<{total_w}}")
    print(sep)
    for c in clients:
        print(f"{str(c[0])[:32]:<{name_w}} {str(c[1] or '-')[:17]:<{city_w}} "
              f"{str(c[2]):<{count_w}} {str(c[3]):<{total_w}}")
    print(sep)

def print_orders_analytics(orders):
    if not orders:
        print("\n[INFO] Нет заказов по заданным параметрам"); return
    id_w=6; name_w=28; city_w=18; status_w=18; weight_w=9; cost_w=12; tariff_w=18
    sep = "-" * (id_w+name_w+city_w+status_w+weight_w+cost_w+tariff_w+12)
    print("\n"+sep)
    print(f"{'ID':<{id_w}} {'Клиент':<{name_w}} {'Город':<{city_w}} {'Статус':<{status_w}} "
          f"{'Вес':<{weight_w}} {'Стоимость':<{cost_w}} {'Тариф':<{tariff_w}}")
    print(sep)
    for o in orders:
        print(f"{o[0]:<{id_w}} {str(o[1] or '-')[:25]:<{name_w}} {str(o[2] or '-')[:15]:<{city_w}} "
              f"{str(o[3] or '-')[:15]:<{status_w}} {str(o[4] or '-'):<{weight_w}} "
              f"{str(o[5] or '-'):<{cost_w}} {str(o[6] or '-')[:15]:<{tariff_w}}")
    print(sep)

def print_courier_stats(rows):
    if not rows:
        print("\n[INFO] Нет данных"); return
    name_w=33; rating_w=9; status_w=13; del_w=12; avg_w=14; wh_w=20
    sep = "-" * (name_w+rating_w+status_w+del_w+avg_w+wh_w+12)
    print("\n"+sep)
    print(f"{'Курьер':<{name_w}} {'Рейтинг':<{rating_w}} {'Статус':<{status_w}} "
          f"{'Доставок':<{del_w}} {'Ср.стоим.':<{avg_w}} {'Склад':<{wh_w}}")
    print(sep)
    for r in rows:
        print(f"{str(r[0])[:30]:<{name_w}} {str(r[1] or '-'):<{rating_w}} {str(r[2] or '-')[:10]:<{status_w}} "
              f"{str(r[3]):<{del_w}} {str(r[4] or '-'):<{avg_w}} {str(r[5] or '-')[:17]:<{wh_w}}")
    print(sep)

def print_orders_by_weight(rows):
    if not rows:
        print("\n[INFO] Нет заказов в заданном диапазоне веса"); return
    id_w=6; client_w=28; city_w=18; weight_w=10; cost_w=12; status_w=16; tariff_w=18; price_w=12
    sep = "-" * (id_w+client_w+city_w+weight_w+cost_w+status_w+tariff_w+price_w+14)
    print("\n"+sep)
    print(f"{'ID':<{id_w}} {'Клиент':<{client_w}} {'Город':<{city_w}} {'Вес(кг)':<{weight_w}} "
          f"{'Стоимость':<{cost_w}} {'Статус':<{status_w}} {'Тариф':<{tariff_w}} {'руб/км':<{price_w}}")
    print(sep)
    for r in rows:
        print(f"{r[0]:<{id_w}} {str(r[1] or '-')[:25]:<{client_w}} {str(r[2] or '-')[:15]:<{city_w}} "
              f"{str(r[3] or '-'):<{weight_w}} {str(r[4] or '-'):<{cost_w}} "
              f"{str(r[5] or '-')[:13]:<{status_w}} {str(r[6] or '-')[:15]:<{tariff_w}} "
              f"{str(r[7] or '-'):<{price_w}}")
    print(sep)

def print_warehouse_load(rows):
    if not rows:
        print("\n[INFO] Нет данных"); return
    wh_w=25; city_w=20; ord_w=10; cour_w=10; rev_w=16; avg_w=14
    sep = "-" * (wh_w+city_w+ord_w+cour_w+rev_w+avg_w+12)
    print("\n"+sep)
    print(f"{'Склад':<{wh_w}} {'Город':<{city_w}} {'Заказов':<{ord_w}} "
          f"{'Курьеров':<{cour_w}} {'Выручка (руб)':<{rev_w}} {'Ср.заказ':<{avg_w}}")
    print(sep)
    for r in rows:
        print(f"{str(r[0] or '-')[:22]:<{wh_w}} {str(r[1] or '-')[:17]:<{city_w}} "
              f"{str(r[2]):<{ord_w}} {str(r[3]):<{cour_w}} "
              f"{str(r[4] or 0):<{rev_w}} {str(r[5] or 0):<{avg_w}}")
    print(sep)


# ==================== ПОДМЕНЮ ====================

DELIVERY_STATUSES = ['Назначена', 'В пути', 'Доставлена', 'Отменена']
ORDER_STATUSES    = ['Новый', 'Обрабатывается', 'В пути', 'Доставлен', 'Отменен']
COURIER_STATUSES  = ['Свободен', 'Занят', 'Недоступен']


def menu_clients(db):
    while True:
        print("\n--- КЛИЕНТЫ ---")
        print("  1 - Показать (последние 100)")
        print("  2 - Добавить")
        print("  3 - Редактировать")
        print("  4 - Удалить")
        print("  0 - Назад")
        ch = input("Действие: ").strip()

        if ch == "1":
            print_clients(db.get_all_clients())

        elif ch == "2":
            print("\n[ДОБАВЛЕНИЕ КЛИЕНТА]")
            full_name   = input("ФИО: ")
            phone       = input("Телефон: ")
            email       = input("Email: ")
            city        = input("Город: ")
            street      = input("Улица: ")
            building    = input("Дом: ")
            postal_code = input("Индекс: ")
            db.add_client(full_name, phone, email, city, street, building, postal_code)

        elif ch == "3":
            print("\n[РЕДАКТИРОВАНИЕ КЛИЕНТА]")
            try:
                cid = int(input("ID клиента: "))
                c = db.get_client_by_id(cid)
                if c:
                    print(f"Текущие: {c[1]}, тел: {c[2]}, email: {c[3]}, город: {c[4]}")
                    fn   = input("Новое ФИО (Enter — оставить): ")    or c[1]
                    ph   = input("Новый телефон (Enter — оставить): ") or c[2]
                    em   = input("Новый email (Enter — оставить): ")   or c[3]
                    ct   = input("Новый город (Enter — оставить): ")   or c[4]
                    db.update_client(cid, fn, ph, em, ct)
                else:
                    print("[ERROR] Клиент не найден!")
            except ValueError:
                print("[ERROR] Некорректный ID!")

        elif ch == "4":
            try:
                cid = int(input("ID клиента для удаления: "))
                c = db.get_client_by_id(cid)
                if c:
                    print(f"Будет удалён: {c[1]}")
                    if input("Подтвердить? (y/n): ").lower() == 'y':
                        db.delete_client(cid)
                else:
                    print("[ERROR] Клиент не найден!")
            except ValueError:
                print("[ERROR] Некорректный ID!")

        elif ch == "0":
            break


def menu_orders(db):
    while True:
        print("\n--- ЗАКАЗЫ ---")
        print("  1 - Показать (последние 100)")
        print("  2 - Добавить")
        print("  3 - Редактировать")
        print("  4 - Удалить")
        print("  0 - Назад")
        ch = input("Действие: ").strip()

        if ch == "1":
            print_orders(db.get_all_orders())

        elif ch == "2":
            print("\n[ДОБАВЛЕНИЕ ЗАКАЗА]")
            try:
                print("Статусы: " + ", ".join(ORDER_STATUSES))
                status = input("Статус: ")
                weight = float(input("Вес (кг): "))
                cost   = float(input("Стоимость (руб): "))
                cid    = int(input("ID клиента: "))
                print_tariffs(db.get_tariff_list())
                tid = int(input("ID тарифа: "))
                print_warehouses(db.get_warehouse_list())
                wid = int(input("ID склада: "))
                db.add_order(status, weight, cost, cid, tid, wid)
            except ValueError:
                print("[ERROR] Некорректные данные!")

        elif ch == "3":
            try:
                oid = int(input("ID заказа: "))
                o = db.get_order_by_id(oid)
                if o:
                    print(f"Текущие: статус={o[1]}, вес={o[2]}, стоимость={o[3]}")
                    print("Статусы: " + ", ".join(ORDER_STATUSES))
                    st  = input("Новый статус (Enter — оставить): ") or o[1]
                    w_s = input("Новый вес (Enter — оставить): ")
                    wt  = float(w_s) if w_s else o[2]
                    c_s = input("Новая стоимость (Enter — оставить): ")
                    cs  = float(c_s) if c_s else o[3]
                    db.update_order(oid, st, wt, cs)
                else:
                    print("[ERROR] Заказ не найден!")
            except ValueError:
                print("[ERROR] Некорректные данные!")

        elif ch == "4":
            try:
                oid = int(input("ID заказа для удаления: "))
                o = db.get_order_by_id(oid)
                if o:
                    print(f"Заказ #{oid}: статус={o[1]}, стоимость={o[3]}")
                    if input("Подтвердить удаление? (y/n): ").lower() == 'y':
                        db.delete_order(oid)
                else:
                    print("[ERROR] Заказ не найден!")
            except ValueError:
                print("[ERROR] Некорректный ID!")

        elif ch == "0":
            break


def menu_couriers(db):
    while True:
        print("\n--- КУРЬЕРЫ ---")
        print("  1 - Показать (последние 100)")
        print("  2 - Добавить")
        print("  3 - Редактировать")
        print("  4 - Удалить")
        print("  0 - Назад")
        ch = input("Действие: ").strip()

        if ch == "1":
            print_couriers(db.get_all_couriers())

        elif ch == "2":
            print("\n[ДОБАВЛЕНИЕ КУРЬЕРА]")
            try:
                full_name = input("ФИО: ")
                phone     = input("Телефон: ")
                rating    = float(input("Рейтинг (0.0 - 5.0): "))
                print("Статусы: " + ", ".join(COURIER_STATUSES))
                status    = input("Статус: ")
                print_warehouses(db.get_warehouse_list())
                wid = int(input("ID склада: "))
                db.add_courier(full_name, phone, rating, status, wid)
            except ValueError:
                print("[ERROR] Некорректные данные!")

        elif ch == "3":
            try:
                cid = int(input("ID курьера: "))
                c = db.get_courier_by_id(cid)
                if c:
                    print(f"Текущие: {c[1]}, тел: {c[2]}, рейтинг: {c[3]}, статус: {c[4]}")
                    fn  = input("Новое ФИО (Enter — оставить): ")     or c[1]
                    ph  = input("Новый телефон (Enter — оставить): ")  or c[2]
                    r_s = input("Новый рейтинг (Enter — оставить): ")
                    rt  = float(r_s) if r_s else c[3]
                    print("Статусы: " + ", ".join(COURIER_STATUSES))
                    st  = input("Новый статус (Enter — оставить): ") or c[4]
                    db.update_courier(cid, fn, ph, rt, st)
                else:
                    print("[ERROR] Курьер не найден!")
            except ValueError:
                print("[ERROR] Некорректные данные!")

        elif ch == "4":
            try:
                cid = int(input("ID курьера для удаления: "))
                c = db.get_courier_by_id(cid)
                if c:
                    print(f"Будет удалён: {c[1]}")
                    if input("Подтвердить? (y/n): ").lower() == 'y':
                        db.delete_courier(cid)
                else:
                    print("[ERROR] Курьер не найден!")
            except ValueError:
                print("[ERROR] Некорректный ID!")

        elif ch == "0":
            break


def menu_deliveries(db):
    """Подменю для работы с доставками (многие-ко-многим: order <-> courier)."""
    while True:
        print("\n--- ДОСТАВКИ (заказ ↔ курьер) ---")
        print("  1 - Показать курьеров заказа")
        print("  2 - Показать заказы курьера")
        print("  3 - Назначить курьера на заказ")
        print("  4 - Изменить статус доставки")
        print("  5 - Снять курьера с заказа (удалить доставку)")
        print("  0 - Назад")
        ch = input("Действие: ").strip()

        if ch == "1":
            try:
                oid = int(input("ID заказа: "))
                rows = db.get_deliveries_for_order(oid)
                print(f"\nКурьеры назначенные на заказ #{oid}:")
                print_deliveries(rows)
            except ValueError:
                print("[ERROR] Некорректный ID!")

        elif ch == "2":
            try:
                cid = int(input("ID курьера: "))
                rows = db.get_deliveries_for_courier(cid)
                print(f"\nЗаказы курьера #{cid}:")
                print_courier_deliveries(rows)
            except ValueError:
                print("[ERROR] Некорректный ID!")

        elif ch == "3":
            try:
                print_order_list(db.get_order_list())
                oid = int(input("ID заказа: "))
                print_courier_list(db.get_courier_list())
                cid = int(input("ID курьера: "))
                print("Статусы доставки: " + ", ".join(DELIVERY_STATUSES))
                st  = input("Статус доставки (Enter — 'Назначена'): ") or 'Назначена'
                db.assign_courier_to_order(oid, cid, st)
            except ValueError:
                print("[ERROR] Некорректные данные!")

        elif ch == "4":
            try:
                did = int(input("ID доставки: "))
                print("Статусы: " + ", ".join(DELIVERY_STATUSES))
                st  = input("Новый статус: ")
                db.update_delivery_status(did, st)
            except ValueError:
                print("[ERROR] Некорректный ID!")

        elif ch == "5":
            try:
                did = int(input("ID доставки для удаления: "))
                if input(f"Удалить доставку #{did}? (y/n): ").lower() == 'y':
                    db.remove_courier_from_order(did)
            except ValueError:
                print("[ERROR] Некорректный ID!")

        elif ch == "0":
            break


def menu_analytics(db):
    while True:
        print("\n--- АНАЛИТИКА ---")
        print("  1 - Топ клиентов по сумме заказов")
        print("  2 - Заказы по статусу и городу клиента")
        print("  3 - Статистика курьеров по минимальному рейтингу")
        print("  4 - Заказы в диапазоне веса")
        print("  5 - Загруженность складов")
        print("  0 - Назад")
        ch = input("Действие: ").strip()

        if ch == "1":
            try:
                limit = int(input("Сколько клиентов показать? (например 10): "))
                print_top_clients(db.query_top_clients_by_spending(limit))
            except ValueError:
                print("[ERROR] Введите число!")

        elif ch == "2":
            print("Статусы: " + ", ".join(ORDER_STATUSES))
            status = input("Введите статус: ")
            city   = input("Введите город клиента: ")
            print_orders_analytics(db.query_orders_by_status_and_city(status, city))

        elif ch == "3":
            try:
                min_r = float(input("Минимальный рейтинг курьера (например 4.0): "))
                print_courier_stats(db.query_courier_stats(min_r))
            except ValueError:
                print("[ERROR] Введите число!")

        elif ch == "4":
            try:
                min_w = float(input("Минимальный вес заказа (кг, например 1.0): "))
                max_w = float(input("Максимальный вес заказа (кг, например 10.0): "))
                print_orders_by_weight(db.query_orders_by_weight_range(min_w, max_w))
            except ValueError:
                print("[ERROR] Введите числа!")

        elif ch == "5":
            print_warehouse_load(db.query_warehouse_load())

        elif ch == "0":
            break


# ==================== ГЛАВНОЕ МЕНЮ ====================

def main():
    db = DeliveryDB()
    if not db.connect():
        return

    while True:
        print("\n" + "=" * 55)
        print("      УПРАВЛЕНИЕ КУРЬЕРСКОЙ ДОСТАВКОЙ")
        print("=" * 55)
        print("\n[КЛИЕНТЫ]")
        print("  1 - Показать клиентов (последние 100)")
        print("  2 - Добавить клиента")
        print("  3 - Редактировать клиента")
        print("  4 - Удалить клиента")
        print("\n[ЗАКАЗЫ]")
        print("  5 - Показать заказы (последние 100)")
        print("  6 - Добавить заказ")
        print("  7 - Редактировать заказ")
        print("  8 - Удалить заказ")
        print("\n[КУРЬЕРЫ]")
        print("  9 - Показать курьеров (последние 100)")
        print(" 10 - Добавить курьера")
        print(" 11 - Редактировать курьера")
        print(" 12 - Удалить курьера")
        print("\n[ДОСТАВКИ (заказ - курьер)]")
        print(" 13 - Показать курьеров заказа")
        print(" 14 - Показать заказы курьера")
        print(" 15 - Назначить курьера на заказ")
        print(" 16 - Изменить статус доставки")
        print(" 17 - Снять курьера с заказа")
        print("\n[АНАЛИТИКА]")
        print(" 18 - Топ клиентов по сумме заказов")
        print(" 19 - Заказы по статусу и городу клиента")
        print(" 20 - Статистика курьеров по рейтингу")
        print(" 21 - Заказы в диапазоне веса")
        print("\n  0 - Выход")
        print("=" * 55)

        ch = input("Выберите действие: ").strip()

        # ===== КЛИЕНТЫ =====
        if ch == "1":
            print_clients(db.get_all_clients())

        elif ch == "2":
            print("\n[ДОБАВЛЕНИЕ КЛИЕНТА]")
            full_name   = input("ФИО: ")
            phone       = input("Телефон: ")
            email       = input("Email: ")
            city        = input("Город: ")
            street      = input("Улица: ")
            building    = input("Дом: ")
            postal_code = input("Индекс: ")
            db.add_client(full_name, phone, email, city, street, building, postal_code)

        elif ch == "3":
            print("\n[РЕДАКТИРОВАНИЕ КЛИЕНТА]")
            try:
                cid = int(input("ID клиента: "))
                c = db.get_client_by_id(cid)
                if c:
                    print(f"Текущие данные: {c[1]}, тел: {c[2]}, email: {c[3]}, город: {c[4]}")
                    fn = input("Новое ФИО (Enter — оставить): ")    or c[1]
                    ph = input("Новый телефон (Enter — оставить): ") or c[2]
                    em = input("Новый email (Enter — оставить): ")   or c[3]
                    ct = input("Новый город (Enter — оставить): ")   or c[4]
                    db.update_client(cid, fn, ph, em, ct)
                else:
                    print("[ERROR] Клиент не найден!")
            except ValueError:
                print("[ERROR] Некорректный ID!")

        elif ch == "4":
            print("\n[УДАЛЕНИЕ КЛИЕНТА]")
            try:
                cid = int(input("ID клиента для удаления: "))
                c = db.get_client_by_id(cid)
                if c:
                    print(f"Будет удалён: {c[1]}")
                    if input("Подтвердить? (y/n): ").lower() == 'y':
                        db.delete_client(cid)
                else:
                    print("[ERROR] Клиент не найден!")
            except ValueError:
                print("[ERROR] Некорректный ID!")

        # ===== ЗАКАЗЫ =====
        elif ch == "5":
            print_orders(db.get_all_orders())

        elif ch == "6":
            print("\n[ДОБАВЛЕНИЕ ЗАКАЗА]")
            try:
                print("Статусы: " + ", ".join(ORDER_STATUSES))
                status = input("Статус: ")
                weight = float(input("Вес (кг): "))
                cost   = float(input("Стоимость (руб): "))
                cid    = int(input("ID клиента: "))
                print_tariffs(db.get_tariff_list())
                tid = int(input("ID тарифа из списка: "))
                print_warehouses(db.get_warehouse_list())
                wid = int(input("ID склада из списка: "))
                db.add_order(status, weight, cost, cid, tid, wid)
            except ValueError:
                print("[ERROR] Некорректные данные!")

        elif ch == "7":
            print("\n[РЕДАКТИРОВАНИЕ ЗАКАЗА]")
            try:
                oid = int(input("ID заказа: "))
                o = db.get_order_by_id(oid)
                if o:
                    print(f"Текущие данные: статус={o[1]}, вес={o[2]}, стоимость={o[3]}")
                    print("Статусы: " + ", ".join(ORDER_STATUSES))
                    st  = input("Новый статус (Enter — оставить): ") or o[1]
                    w_s = input("Новый вес (Enter — оставить): ")
                    wt  = float(w_s) if w_s else o[2]
                    c_s = input("Новая стоимость (Enter — оставить): ")
                    cs  = float(c_s) if c_s else o[3]
                    db.update_order(oid, st, wt, cs)
                else:
                    print("[ERROR] Заказ не найден!")
            except ValueError:
                print("[ERROR] Некорректные данные!")

        elif ch == "8":
            print("\n[УДАЛЕНИЕ ЗАКАЗА]")
            try:
                oid = int(input("ID заказа для удаления: "))
                o = db.get_order_by_id(oid)
                if o:
                    print(f"Заказ #{oid}: статус={o[1]}, стоимость={o[3]}")
                    if input("Подтвердить удаление? (y/n): ").lower() == 'y':
                        db.delete_order(oid)
                else:
                    print("[ERROR] Заказ не найден!")
            except ValueError:
                print("[ERROR] Некорректный ID!")

        # ===== КУРЬЕРЫ =====
        elif ch == "9":
            print_couriers(db.get_all_couriers())

        elif ch == "10":
            print("\n[ДОБАВЛЕНИЕ КУРЬЕРА]")
            try:
                full_name = input("ФИО: ")
                phone     = input("Телефон: ")
                rating    = float(input("Рейтинг (0.0 - 5.0): "))
                print("Статусы: " + ", ".join(COURIER_STATUSES))
                status    = input("Статус: ")
                print_warehouses(db.get_warehouse_list())
                wid = int(input("ID склада: "))
                db.add_courier(full_name, phone, rating, status, wid)
            except ValueError:
                print("[ERROR] Некорректные данные!")

        elif ch == "11":
            print("\n[РЕДАКТИРОВАНИЕ КУРЬЕРА]")
            try:
                cid = int(input("ID курьера: "))
                c = db.get_courier_by_id(cid)
                if c:
                    print(f"Текущие данные: {c[1]}, тел: {c[2]}, рейтинг: {c[3]}, статус: {c[4]}")
                    fn  = input("Новое ФИО (Enter — оставить): ")     or c[1]
                    ph  = input("Новый телефон (Enter — оставить): ")  or c[2]
                    r_s = input("Новый рейтинг (Enter — оставить): ")
                    rt  = float(r_s) if r_s else c[3]
                    print("Статусы: " + ", ".join(COURIER_STATUSES))
                    st  = input("Новый статус (Enter — оставить): ") or c[4]
                    db.update_courier(cid, fn, ph, rt, st)
                else:
                    print("[ERROR] Курьер не найден!")
            except ValueError:
                print("[ERROR] Некорректные данные!")

        elif ch == "12":
            print("\n[УДАЛЕНИЕ КУРЬЕРА]")
            try:
                cid = int(input("ID курьера для удаления: "))
                c = db.get_courier_by_id(cid)
                if c:
                    print(f"Будет удалён: {c[1]}")
                    if input("Подтвердить? (y/n): ").lower() == 'y':
                        db.delete_courier(cid)
                else:
                    print("[ERROR] Курьер не найден!")
            except ValueError:
                print("[ERROR] Некорректный ID!")

        # ===== ДОСТАВКИ =====
        elif ch == "13":
            try:
                oid = int(input("ID заказа: "))
                rows = db.get_deliveries_for_order(oid)
                print(f"\nКурьеры назначенные на заказ #{oid}:")
                print_deliveries(rows)
            except ValueError:
                print("[ERROR] Некорректный ID!")

        elif ch == "14":
            try:
                cid = int(input("ID курьера: "))
                rows = db.get_deliveries_for_courier(cid)
                print(f"\nЗаказы курьера #{cid}:")
                print_courier_deliveries(rows)
            except ValueError:
                print("[ERROR] Некорректный ID!")

        elif ch == "15":
            print("\n[НАЗНАЧИТЬ КУРЬЕРА НА ЗАКАЗ]")
            try:
                print_order_list(db.get_order_list())
                oid = int(input("ID заказа: "))
                print_courier_list(db.get_courier_list())
                cid = int(input("ID курьера: "))
                print("Статусы доставки: " + ", ".join(DELIVERY_STATUSES))
                st  = input("Статус доставки (Enter — 'Назначена'): ") or 'Назначена'
                db.assign_courier_to_order(oid, cid, st)
            except ValueError:
                print("[ERROR] Некорректные данные!")

        elif ch == "16":
            print("\n[ИЗМЕНИТЬ СТАТУС ДОСТАВКИ]")
            try:
                did = int(input("ID доставки: "))
                print("Статусы: " + ", ".join(DELIVERY_STATUSES))
                st  = input("Новый статус: ")
                db.update_delivery_status(did, st)
            except ValueError:
                print("[ERROR] Некорректный ID!")

        elif ch == "17":
            print("\n[СНЯТЬ КУРЬЕРА С ЗАКАЗА]")
            try:
                did = int(input("ID доставки для удаления: "))
                if input(f"Удалить доставку #{did}? (y/n): ").lower() == 'y':
                    db.remove_courier_from_order(did)
            except ValueError:
                print("[ERROR] Некорректный ID!")

        # ===== АНАЛИТИКА =====
        elif ch == "18":
            try:
                limit = int(input("Сколько клиентов показать? (например 10): "))
                print_top_clients(db.query_top_clients_by_spending(limit))
            except ValueError:
                print("[ERROR] Введите число!")

        elif ch == "19":
            print("Статусы: " + ", ".join(ORDER_STATUSES))
            status = input("Введите статус: ")
            city   = input("Введите город клиента: ")
            print_orders_analytics(db.query_orders_by_status_and_city(status, city))

        elif ch == "20":
            try:
                min_r = float(input("Минимальный рейтинг курьера (например 4.0): "))
                print_courier_stats(db.query_courier_stats(min_r))
            except ValueError:
                print("[ERROR] Введите число!")

        elif ch == "21":
            try:
                min_w = float(input("Минимальный вес (кг, например 1.0): "))
                max_w = float(input("Максимальный вес (кг, например 10.0): "))
                print_orders_by_weight(db.query_orders_by_weight_range(min_w, max_w))
            except ValueError:
                print("[ERROR] Введите числа!")

        elif ch == "0":
            print("До свидания!")
            break
        else:
            print("[ERROR] Неверный выбор, попробуйте снова!")

    db.close()


if __name__ == "__main__":
    main()
