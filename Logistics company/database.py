import psycopg2
from config import Config
from services.geocoder import YandexGeocoder


class Database:
    def __init__(self):
        self.config = Config.DB_CONFIG
        self.geocoder = YandexGeocoder(Config.YANDEX_API_KEY)

    def get_connection(self):
        """Получаем соединение с БД"""
        return psycopg2.connect(**self.config)

    def save_consultation_request(self, name, phone):
        """Сохраняем заявку на консультацию (создаем новое обращение)"""
        conn = None
        try:
            conn = self.get_connection()
            cur = conn.cursor()

            # 1. Проверяем существование лица по телефону
            cur.execute("""
                SELECT id_лица FROM Лица 
                WHERE номер_телефона = %s
            """, (phone,))

            existing_person = cur.fetchone()

            if existing_person:
                person_id = existing_person[0]
                print(f"Найдено существующее лицо с ID: {person_id}")
            else:
                # 2. Создаем новую запись в таблице Лица
                cur.execute("""
                    INSERT INTO Лица (фио, номер_телефона) 
                    VALUES (%s, %s)
                    RETURNING id_лица
                """, (name, phone))
                person_id = cur.fetchone()[0]
                print(f"Создано новое лицо с ID: {person_id}")

            # 3. Создаем обращение (НЕ создаем клиента)
            cur.execute("""
                INSERT INTO Обращения (
                    id_лица, 
                    статус, 
                    дата_создания
                ) VALUES (
                    %s, 
                    'новый'::статус_клиента,
                    CURRENT_TIMESTAMP
                )
                RETURNING id_обращения
            """, (person_id,))

            consultation_id = cur.fetchone()[0]
            print(f"Создано новое обращение ID: {consultation_id} для лица ID: {person_id}")

            # Фиксируем транзакцию
            conn.commit()
            print(f"Заявка на консультацию успешно сохранена для {name} ({phone})")
            return True

        except Exception as e:
            print(f"Ошибка при сохранении заявки: {e}")
            if conn:
                conn.rollback()
            return False
        finally:
            if conn:
                conn.close()

    def test_connection(self):
        """Проверяем подключение к БД"""
        try:
            conn = self.get_connection()
            print("Успешно подключились к PostgreSQL!")

            cur = conn.cursor()
            cur.execute("SELECT version();")
            version = cur.fetchone()
            print(f"Версия PostgreSQL: {version[0]}")

            cur.close()
            conn.close()
            return True

        except Exception as e:
            print(f"Ошибка подключения: {e}")
            return False

    def calculate_shipping_cost(self, from_address, to_address, weight, volume):
        """Рассчитать стоимость перевозки"""
        # Получаем расстояние
        distance = self.geocoder.calculate_distance(from_address, to_address)

        if not distance:
            return {
                'success': False,
                'error': 'Не удалось определить расстояние между пунктами'
            }

        # Тарифы (можно настроить)
        base_rate = 50  # руб/км
        weight_rate = 10  # руб/кг
        volume_rate = 1000  # руб/м3

        # Расчет
        base_cost = distance * base_rate
        weight_cost = weight * weight_rate
        volume_cost = volume * volume_rate
        total = base_cost + weight_cost + volume_cost

        # Минимальная стоимость
        if total < 1500:
            total = 1500

        return {
            'success': True,
            'distance': distance,
            'base_cost': int(base_cost),
            'weight_cost': int(weight_cost),
            'volume_cost': int(volume_cost),
            'total': int(total)
        }


# Для обратной совместимости оставляем функцию
def test_connection():
    db = Database()
    return db.test_connection()


if __name__ == "__main__":
    test_connection()