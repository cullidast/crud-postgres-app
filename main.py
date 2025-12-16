import psycopg2
from psycopg2 import OperationalError, extras 
from psycopg2 import OperationalError 

DB_CONFIG = {
    "host": "",
    "database": "myapp",
    "user": "     ",                 
    "password": "    "       
}


def get_db_connection():
    """Attempt to connect to the PostgreSQL database."""
    try:
        connection = psycopg2.connect(**DB_CONFIG)
        return connection
    except OperationalError as e:
        print(f"Ошибка подключения: '{e}'")
        sys.exit(1) 

# --- Вспомогательная функция для инициализации таблицы products ---
def setup_products_table():
    """Создает таблицу products, если она не существует."""
    conn = get_db_connection()
    cursor = conn.cursor()
    create_products_query = """
    CREATE TABLE IF NOT EXISTS products (
        id SERIAL PRIMARY KEY,
        name VARCHAR(45),
        price NUMERIC(10, 2),
        in_stock BOOLEAN DEFAULT TRUE
    );
    """
    try:
        cursor.execute(create_products_query)
        conn.commit()
        print("Таблица 'products' готова.")
    except Exception as e:
        print(f"Не удалось создать таблицу products: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

# --- 2. Реализация CRUD-операций для таблицы 'products' ---

def create(name, price, in_stock=True):
    """Добавляет новый продукт."""
    conn = get_db_connection()
    insert_query = """
    INSERT INTO products (name, price, in_stock) 
    VALUES (%s, %s, %s) RETURNING id;
    """
    try:
        cursor = conn.cursor()
        cursor.execute(insert_query, (name, price, in_stock))
        product_id = cursor.fetchone()[0]
        conn.commit()
        print(f"Продукт '{name}' добавлен с ID: {product_id}")
    except psycopg2.Error as e:
        print(f"Ошибка при добавлении продукта: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()


def read_all():
    """Возвращает все продукты в виде списка словарей."""
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=extras.RealDictCursor)
    select_query = "SELECT * FROM products ORDER BY id ASC;"
    records = []
    try:
        cursor.execute(select_query)
        records = cursor.fetchall()
        # print(f"Получено {len(records)} продуктов.")
    except psycopg2.Error as e:
        print(f"Ошибка при чтении продуктов: {e}")
    finally:
        cursor.close()
        conn.close()
    
    return records


def update(product_id, fields: dict):
    """Обновляет указанные поля у продукта с заданным id."""
    conn = get_db_connection()
    # Динамически создаем SET часть запроса
    set_clause = ', '.join([f"{key} = %s" for key in fields.keys()])
    values = list(fields.values())
    values.append(product_id) 

    update_query = f"""
    UPDATE products SET {set_clause} WHERE id = %s;
    """
    try:
        cursor = conn.cursor()
        cursor.execute(update_query, values)
        conn.commit()
        if cursor.rowcount:
            print(f"Продукт с ID {product_id} успешно обновлен.")
        else:
            print(f"Продукт с ID {product_id} не найден.")
    except psycopg2.Error as e:
        print(f"Ошибка при обновлении продукта: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()


def delete(product_id):
    """Удаляет продукт по id."""
    conn = get_db_connection()
    delete_query = "DELETE FROM products WHERE id = %s;"
    try:
        cursor = conn.cursor()
        cursor.execute(delete_query, (product_id,))
        conn.commit()
        if cursor.rowcount:
            print(f"Продукт с ID {product_id} успешно удален.")
        else:
            print(f"Продукт с ID {product_id} не найден.")
    except psycopg2.Error as e:
        print(f"Ошибка при удалении продукта: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

# --- 3. Демонстрация использования функций ---
if __name__ == "__main__":
    setup_products_table() # Убеждаемся, что таблица 'products' создана в БД 'myapp'

    print("\n--- Демо: CREATE ---")
    create("Laptop A", 999.99, True)
    create("Mouse B", 25.50, True)
    create("Keyboard C", 49.00, False)

    print("\n--- Демо: READ ALL ---")
    products_list = read_all()
    for product in products_list:
        print(product)

    print("\n--- Демо: UPDATE (ID 1) ---")
    # Обновляем цену и статус для продукта с ID 1 ("Laptop A")
    update(1, {"price": 899.99, "in_stock": False})

    print("\n--- Демо: READ ALL (После обновления) ---")
    for product in read_all():
        print(product)
        
    print("\n--- Демо: DELETE (ID 3) ---")
    delete(3)

    print("\n--- Демо: READ ALL (После удаления) ---")
    for product in read_all():
        print(product)