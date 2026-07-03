import psycopg2
from psycopg2.extras import RealDictCursor
from config import Config
import json

class Database:
    def __init__(self):
        self.config = Config.DB_CONFIG

    def get_connection(self):
        """Получаем соединение с БД"""
        return psycopg2.connect(**self.config)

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

    def get_staff(self):
        """Получаем список всех сотрудников с отделами и должностями"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            query = """
             SELECT 
                 id_сотрудники as id,
                 Лица.фио AS фио,
                 Должности.наименование AS должность,
                 Отдел.наименование AS отдел,
                 TO_CHAR(Сотрудники.Дата_приема, 'DD.MM.YYYY') AS дата,
                 Лица.номер_телефона,
                 Лица.email
             FROM Сотрудники
             JOIN Лица ON Сотрудники.id_лица = Лица.id_лица
             JOIN Должности ON Сотрудники.id_должности = Должности.id_должности
             JOIN Отдел ON Должности.отдел = Отдел.id_отдел
             ORDER BY Сотрудники.id_сотрудники;
             """

            cur.execute(query)
            staff_list = cur.fetchall()

            cur.close()
            conn.close()

            return staff_list

        except Exception as e:
            print(f"Ошибка при получении сотрудников: {e}")
            return []

    def get_staff_paginated(self, page=1, per_page=7):
        """Получаем список сотрудников с пагинацией"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            # Сначала получаем общее количество
            cur.execute("SELECT COUNT(*) as total FROM Сотрудники")
            total = cur.fetchone()['total']

            # Получаем данные с пагинацией
            offset = (page - 1) * per_page
            query = """
            SELECT 
                id_сотрудники as id,
                Лица.фио AS фио,
                Должности.наименование AS должность,
                Отдел.наименование AS отдел,
                TO_CHAR(Сотрудники.Дата_приема, 'DD.MM.YYYY') AS дата,
                Лица.номер_телефона,
                Лица.email
            FROM Сотрудники
            JOIN Лица ON Сотрудники.id_лица = Лица.id_лица
            JOIN Должности ON Сотрудники.id_должности = Должности.id_должности
            JOIN Отдел ON Должности.отдел = Отдел.id_отдел
            ORDER BY Сотрудники.id_сотрудники
            LIMIT %s OFFSET %s
            """

            cur.execute(query, (per_page, offset))
            data = cur.fetchall()

            cur.close()
            conn.close()

            return {
                'data': data,
                'total': total,
                'page': page,
                'per_page': per_page,
                'total_pages': (total + per_page - 1) // per_page,
                'has_prev': page > 1,
                'has_next': page < ((total + per_page - 1) // per_page)
            }

        except Exception as e:
            print(f"Ошибка: {e}")
            return {
                'data': [],
                'total': 0,
                'page': 1,
                'per_page': per_page,
                'total_pages': 0,
                'has_prev': False,
                'has_next': False
            }

    def get_staff_count(self):
        """Получаем количество сотрудников"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            cur.execute("SELECT COUNT(*) as count FROM Сотрудники")
            result = cur.fetchone()

            cur.close()
            conn.close()

            return result['count'] if result else 0

        except Exception as e:
            print(f"Ошибка при подсчете сотрудников: {e}")
            return 0


    def get_departments(self):
        """Получить список всех отделов"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            cur.execute("SELECT id_отдел, наименование FROM Отдел ORDER BY наименование")
            departments = cur.fetchall()

            cur.close()
            conn.close()
            return departments

        except Exception as e:
            print(f"Ошибка при получении отделов: {e}")
            return []


    def get_positions_by_department(self, department_id):
        """Получить должности по ID отдела"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            cur.execute("""
                SELECT id_должности, наименование 
                FROM Должности 
                WHERE отдел = %s 
                ORDER BY наименование
            """, (department_id,))

            positions = cur.fetchall()

            cur.close()
            conn.close()
            return positions

        except Exception as e:
            print(f"Ошибка при получении должностей: {e}")
            return []


    def add_staff(self, фио, номер_телефона, email, паспорт_серия_номер, паспорт_дата, паспорт_кем, id_должности):
        """Добавление нового сотрудника"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            # 1. Получаем название должности по id
            cur.execute("""
                        SELECT наименование FROM Должности WHERE id_должности = %s
                    """, (id_должности,))

            должность_результат = cur.fetchone()
            if not должность_результат:
                print(f"Ошибка: Должность с id {id_должности} не найдена")
                return False

            должность_название = должность_результат['наименование']

            # 2. Преобразуем дату паспорта из DD.MM.YYYY в YYYY-MM-DD
            try:
                if паспорт_дата:
                    # Формат: ДД.ММ.ГГГГ -> ГГГГ-ММ-ДД
                    date_parts = паспорт_дата.split('.')
                    if len(date_parts) == 3:
                        паспорт_дата_sql = f"{date_parts[2]}-{date_parts[1]}-{date_parts[0]}"
                    else:
                        паспорт_дата_sql = None
                else:
                    паспорт_дата_sql = None
            except:
                паспорт_дата_sql = None

            # 3. Добавляем в таблицу Лица (с должностью)
            cur.execute("""
                       INSERT INTO Лица (
                           лицо, 
                           фио, 
                           паспорт_серия_номер, 
                           паспорт_дата, 
                           паспорт_кем, 
                           должность,  
                           номер_телефона, 
                           email
                       )
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                       RETURNING id_лица
                   """, (
                'физическое',
                фио,
                паспорт_серия_номер,
                паспорт_дата_sql,
                паспорт_кем,
                должность_название,
                номер_телефона,
                email
            ))

            id_лица = cur.fetchone()['id_лица']

            # 2. Добавляем в таблицу Сотрудники
            cur.execute("""
                INSERT INTO Сотрудники (id_лица, id_должности, Дата_приема)
                VALUES (%s, %s, CURRENT_DATE)
            """, (id_лица, id_должности))

            conn.commit()

            print(f"Сотрудник добавлен: id_лица={id_лица}, id_должности={id_должности}")

            cur.close()
            conn.close()
            return True

        except Exception as e:
            print(f"Ошибка при добавлении сотрудника: {e}")
            if conn:
                conn.rollback()
            return False


    def delete_staff(self, staff_ids):
        """Удаление сотрудников по их ID"""
        global conn
        try:
            conn = self.get_connection()
            cur = conn.cursor()

            # Преобразуем список ID в кортеж для SQL
            if isinstance(staff_ids, (list, tuple)):
                ids_tuple = tuple(staff_ids)
            else:
                ids_tuple = (staff_ids,)

            placeholders = ','.join(['%s'] * len(ids_tuple))

            # Удаляем из Сотрудники
            cur.execute(f"""
                DELETE FROM Сотрудники 
                WHERE id_сотрудники IN ({placeholders})
            """, ids_tuple)


            conn.commit()
            deleted_count = cur.rowcount

            cur.close()
            conn.close()

            print(f"Удалено сотрудников: {deleted_count}")
            return deleted_count

        except Exception as e:
            print(f"Ошибка при удалении сотрудников: {e}")
            if conn:
                conn.rollback()
            return 0


    def get_staff_by_id(self, staff_id):
        """Получить данные сотрудника по ID для редактирования"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            query = """
            SELECT 
                Сотрудники.id_сотрудники as id,
                Лица.фио,
                Лица.номер_телефона,
                Лица.email,
                Лица.паспорт_серия_номер,
                TO_CHAR(Лица.паспорт_дата, 'DD.MM.YYYY') as паспорт_дата,
                Лица.паспорт_кем,
                Должности.id_должности,
                Отдел.id_отдел as отдел_id
            FROM Сотрудники
            JOIN Лица ON Сотрудники.id_лица = Лица.id_лица
            JOIN Должности ON Сотрудники.id_должности = Должности.id_должности
            JOIN Отдел ON Должности.отдел = Отдел.id_отдел
            WHERE Сотрудники.id_сотрудники = %s
            """

            cur.execute(query, (staff_id,))
            employee = cur.fetchone()

            cur.close()
            conn.close()
            return employee

        except Exception as e:
            print(f"Ошибка при получении сотрудника: {e}")
            return None


    def update_staff(self, staff_id, фио, номер_телефона, email,
                     паспорт_серия_номер, паспорт_дата, паспорт_кем, id_должности):
        """Обновление данных сотрудника"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            # 1. Получаем id_лица по id сотрудника
            cur.execute("""
                SELECT id_лица FROM Сотрудники WHERE id_сотрудники = %s
            """, (staff_id,))

            result = cur.fetchone()
            if not result:
                print(f"Сотрудник с id {staff_id} не найден")
                return False

            id_лица = result['id_лица']

            # 2. Получаем название должности
            cur.execute("""
                SELECT наименование FROM Должности WHERE id_должности = %s
            """, (id_должности,))

            должность_результат = cur.fetchone()
            if not должность_результат:
                print(f"Должность с id {id_должности} не найдена")
                return False

            должность_название = должность_результат['наименование']

            # 3. Преобразуем дату паспорта
            try:
                if паспорт_дата:
                    date_parts = паспорт_дата.split('.')
                    if len(date_parts) == 3:
                        паспорт_дата_sql = f"{date_parts[2]}-{date_parts[1]}-{date_parts[0]}"
                    else:
                        паспорт_дата_sql = None
                else:
                    паспорт_дата_sql = None
            except:
                паспорт_дата_sql = None

            # 4. Обновляем таблицу Лица
            cur.execute("""
                UPDATE Лица SET
                    фио = %s,
                    номер_телефона = %s,
                    email = %s,
                    паспорт_серия_номер = %s,
                    паспорт_дата = %s,
                    паспорт_кем = %s,
                    должность = %s
                WHERE id_лица = %s
            """, (
                фио,
                номер_телефона,
                email,
                паспорт_серия_номер,
                паспорт_дата_sql,
                паспорт_кем,
                должность_название,
                id_лица
            ))

            # 5. Обновляем таблицу Сотрудники
            cur.execute("""
                UPDATE Сотрудники SET
                    id_должности = %s
                WHERE id_сотрудники = %s
            """, (id_должности, staff_id))

            conn.commit()
            print(f"Сотрудник {staff_id} обновлен")

            cur.close()
            conn.close()
            return True

        except Exception as e:
            print(f"Ошибка при обновлении сотрудника: {e}")
            if conn:
                conn.rollback()
            return False


    def get_consultations(self):
        """Получить список запросов на консультацию (обращений)"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            query = """
            SELECT 
                Обращения.id_обращения as id,
                Лица.фио,
                Лица.номер_телефона,
                Обращения.статус
            FROM Обращения
            JOIN Лица ON Обращения.id_лица = Лица.id_лица
            ORDER BY Обращения.дата_создания DESC
            """

            cur.execute(query)
            consultations = cur.fetchall()

            cur.close()
            conn.close()
            return consultations

        except Exception as e:
            print(f"Ошибка при получении запросов на консультацию: {e}")
            return []


    def update_consultation(self, consultation_id, status):
        """Обновить статус обращения"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()

            cur.execute("""
                UPDATE Обращения 
                SET статус = %s, 
                дата_обновления = CURRENT_TIMESTAMP
                WHERE id_обращения = %s
            """, (status, consultation_id))

            conn.commit()
            cur.close()
            conn.close()
            return True

        except Exception as e:
            print(f"Ошибка при обновлении статуса: {e}")
            return False

    def get_consultation_by_id(self, consultation_id):
        """Получить данные обращения по ID"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            query = """
            SELECT 
                Обращения.id_обращения as id,
                Лица.фио,
                Лица.номер_телефона,
                Обращения.статус
            FROM Обращения
            JOIN Лица ON Обращения.id_лица = Лица.id_лица
            WHERE Обращения.id_обращения = %s
            """

            cur.execute(query, (consultation_id,))
            consultation = cur.fetchone()

            cur.close()
            conn.close()
            return consultation

        except Exception as e:
            print(f"Ошибка при получении запроса: {e}")
            return None

    def get_client_statuses(self):
        """Получить все возможные статусы клиентов из enum"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()

            # Получаем значения из enum типа статус_клиента
            cur.execute("""
                SELECT unnest(enum_range(NULL::статус_клиента)) as status
            """)

            statuses = [row[0] for row in cur.fetchall()]

            cur.close()
            conn.close()
            return statuses

        except Exception as e:
            print(f"Ошибка при получении статусов: {e}")

    def get_applications(self):
        """Получить список заявок на грузоперевозку"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            query = """
            SELECT 
                З.id_заявка_на_грузоперевозку as id,
                Л.фио as клиент,
                Д.номер as договор,
                TO_CHAR(З.дата_подписания, 'DD.MM.YYYY') as дата_подписания,
                С.сумма,
                З.статус
            FROM "Заявка_на_грузоперевозку" З
            LEFT JOIN "Договор" Д ON З.id_договор = Д.id_договор
            LEFT JOIN "Счет" С ON Д.id_договор = С.id_договор
            LEFT JOIN "Клиенты" К ON Д.id_договор = К.id_договор
            LEFT JOIN "Лица" Л ON К.id_лица = Л.id_лица
            ORDER BY З.дата_подписания DESC
            """

            cur.execute(query)
            applications = cur.fetchall()

            cur.close()
            conn.close()
            return applications

        except Exception as e:
            print(f"Ошибка при получении заявок: {e}")
            return []

    def get_application_by_id(self, app_id):
        """Получить данные заявки по ID"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            query = """
            SELECT 
                З.id_заявка_на_грузоперевозку as id,
                Л.фио as клиент,
				Л.номер_телефона,
                Д.номер as договор,
                TO_CHAR(З.дата_подписания, 'DD.MM.YYYY') as дата_подписания,
                С.сумма,
                З.статус
            FROM "Заявка_на_грузоперевозку" З
            LEFT JOIN "Договор" Д ON З.id_договор = Д.id_договор
            LEFT JOIN "Счет" С ON Д.id_договор = С.id_договор
            LEFT JOIN "Клиенты" К ON Д.id_договор = К.id_договор
            LEFT JOIN "Лица" Л ON К.id_лица = Л.id_лица
            WHERE З.id_заявка_на_грузоперевозку = %s
            """

            cur.execute(query, (app_id,))
            application = cur.fetchone()

            cur.close()
            conn.close()
            return application

        except Exception as e:
            print(f"Ошибка при получении заявки: {e}")
            return None

    def update_application_status(self, app_id, new_status):
        """Обновить статус заявки"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()

            cur.execute("""
                UPDATE "Заявка_на_грузоперевозку" 
                SET статус = %s 
                WHERE id_заявка_на_грузоперевозку = %s
            """, (new_status, app_id))

            conn.commit()
            cur.close()
            conn.close()
            return True

        except Exception as e:
            print(f"Ошибка при обновлении статуса заявки: {e}")
            return False

    def get_application_statuses(self):
        """Получить список возможных статусов заявок из ENUM в БД"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()

            # Получаем все значения из ENUM типа статус_заявки
            cur.execute("""
                SELECT unnest(enum_range(NULL::статус_заявки)) as status
            """)

            statuses = [row[0] for row in cur.fetchall()]

            cur.close()
            conn.close()
            return statuses

        except Exception as e:
            print(f"Ошибка при получении статусов заявок: {e}")
            # Возвращаем значения по умолчанию на случай ошибки
            return ['В обработке', 'Завершена']

    def add_application(self, фио, номер_телефона, договор, дата, статус):
        """Добавление новой заявки (создание клиента если его нет)"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()

            # Преобразуем дату
            try:
                if дата:
                    parts = дата.split('.')
                    if len(parts) == 3:
                        дата_sql = f"{parts[2]}-{parts[1]}-{parts[0]}"
                    else:
                        дата_sql = None
                else:
                    дата_sql = None
            except:
                дата_sql = None

            # 1. Проверяем, есть ли уже такое лицо
            cur.execute("""
                SELECT id_лица FROM Лица 
                WHERE фио = %s AND номер_телефона = %s
            """, (фио, номер_телефона))

            existing_person = cur.fetchone()

            if existing_person:
                id_лица = existing_person[0]
                print(f"Найдено существующее лицо: id_лица={id_лица}")

                # ★ ВАЖНО: ВСЕГДА создаем НОВЫЙ договор для новой заявки
                id_договора = self.create_contract(conn, договор, дата_sql)

                # Проверяем, является ли это лицо клиентом
                cur.execute("""
                    SELECT id_клиенты FROM Клиенты 
                    WHERE id_лица = %s
                """, (id_лица,))

                existing_client = cur.fetchone()

                if existing_client:
                    # Клиент существует, просто добавляем новый договор к нему
                    id_клиента = existing_client[0]

                    # Добавляем связь клиента с новым договором
                    cur.execute("""
                        INSERT INTO Клиенты (id_лица, id_договор, is_active)
                        VALUES (%s, %s, true)
                    """, (id_лица, id_договора))
                else:
                    # Создаем нового клиента
                    cur.execute("""
                        INSERT INTO Клиенты (id_лица, id_договор, is_active)
                        VALUES (%s, %s, true)
                        RETURNING id_клиенты
                    """, (id_лица, id_договора))
                    id_клиента = cur.fetchone()[0]
            else:
                # Создаем новое лицо
                cur.execute("""
                    INSERT INTO Лица (фио, номер_телефона)
                    VALUES (%s, %s)
                    RETURNING id_лица
                """, (фио, номер_телефона))

                id_лица = cur.fetchone()[0]
                print(f"Создано новое лицо: id_лица={id_лица}")

                # Создаем договор
                id_договора = self.create_contract(conn, договор, дата_sql)

                # Создаем клиента
                cur.execute("""
                    INSERT INTO Клиенты (id_лица, id_договор, is_active)
                    VALUES (%s, %s, true)
                    RETURNING id_клиенты
                """, (id_лица, id_договора))

                id_клиента = cur.fetchone()[0]
                print(f"Создан новый клиент: id_клиента={id_клиента}")

            # Создаем заявку
            cur.execute("""
                INSERT INTO "Заявка_на_грузоперевозку" 
                (id_договор, дата_подписания, статус)
                VALUES (%s, %s, %s)
                RETURNING id_заявка_на_грузоперевозку
            """, (id_договора, дата_sql, статус))

            id_заявки = cur.fetchone()[0]

            conn.commit()
            print(f"Создана заявка: id_заявки={id_заявки}, id_договора={id_договора}")

            cur.close()
            conn.close()
            return True

        except Exception as e:
            print(f"Ошибка при добавлении заявки: {e}")
            if conn:
                conn.rollback()
            return False

    def create_contract(self, conn, номер, дата):
        """Создать новый договор"""
        try:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO "Договор" (номер, дата)
                VALUES (%s, %s)
                RETURNING id_договор
            """, (номер, дата))

            conn.commit()

            id_договора = cur.fetchone()[0]
            cur.close()
            return id_договора

        except Exception as e:
            print(f"Ошибка при создании договора: {e}")
            raise

    def update_application_with_contract(self, app_id, status, contract_id, фио, телефон):
        """Обновить статус и договор заявки (используя существующий договор)"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()

            # Сначала обновляем данные лица
            # Получаем id_лица из заявки
            cur.execute("""
                SELECT К.id_лица
                FROM "Заявка_на_грузоперевозку" З
                JOIN "Договор" Д ON З.id_договор = Д.id_договор
                JOIN "Клиенты" К ON Д.id_договор = К.id_договор
                WHERE З.id_заявка_на_грузоперевозку = %s
            """, (app_id,))

            result = cur.fetchone()
            if result:
                id_лица = result[0]
                # Обновляем ФИО и телефон
                cur.execute("""
                    UPDATE Лица SET фио = %s, номер_телефона = %s
                    WHERE id_лица = %s
                """, (фио, телефон, id_лица))

            # Обновляем статус и договор заявки
            cur.execute("""
                UPDATE "Заявка_на_грузоперевозку" 
                SET статус = %s, id_договор = %s
                WHERE id_заявка_на_грузоперевозку = %s
            """, (status, contract_id, app_id))

            conn.commit()
            cur.close()
            conn.close()
            return True

        except Exception as e:
            print(f"Ошибка: {e}")
            return False

    def update_application_with_new_contract(self, app_id, status, contract_number, contract_date, фио, телефон):
        """Обновить статус и договор заявки (создавая новый договор)"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()

            # Получаем id_лица из заявки
            cur.execute("""
                SELECT К.id_лица
                FROM "Заявка_на_грузоперевозку" З
                JOIN "Договор" Д ON З.id_договор = Д.id_договор
                JOIN "Клиенты" К ON Д.id_договор = К.id_договор
                WHERE З.id_заявка_на_грузоперевозку = %s
            """, (app_id,))

            result = cur.fetchone()
            if result:
                id_лица = result[0]
                # Обновляем ФИО и телефон
                cur.execute("""
                    UPDATE Лица SET фио = %s, номер_телефона = %s
                    WHERE id_лица = %s
                """, (фио, телефон, id_лица))

            # Преобразуем дату
            try:
                if contract_date:
                    parts = contract_date.split('.')
                    if len(parts) == 3:
                        date_sql = f"{parts[2]}-{parts[1]}-{parts[0]}"
                    else:
                        date_sql = None
                else:
                    date_sql = None
            except:
                date_sql = None

            # Создаем новый договор
            cur.execute("""
                INSERT INTO "Договор" (номер, дата)
                VALUES (%s, %s)
                RETURNING id_договор
            """, (contract_number, date_sql))

            new_contract_id = cur.fetchone()[0]

            # Обновляем заявку
            cur.execute("""
                UPDATE "Заявка_на_грузоперевозку" 
                SET статус = %s, id_договор = %s
                WHERE id_заявка_на_грузоперевозку = %s
            """, (status, new_contract_id, app_id))

            conn.commit()
            cur.close()
            conn.close()
            return True

        except Exception as e:
            print(f"Ошибка: {e}")
            return False

    def get_all_contracts(self):
        """Получить все договоры всех клиентов для выбора"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            cur.execute("""
                SELECT Д.id_договор, Д.номер, Д.дата, Л.фио as клиент
                FROM "Договор" Д
                JOIN Клиенты К ON Д.id_договор = К.id_договор
                JOIN Лица Л ON К.id_лица = Л.id_лица
                ORDER BY Л.фио, Д.номер
            """)

            contracts = cur.fetchall()
            cur.close()
            conn.close()
            return contracts

        except Exception as e:
            print(f"Ошибка при получении договоров: {e}")
            return []

    def get_contract_by_id(self, contract_id):
        """Получить полный договор по ID со всеми полями"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            query = """
            SELECT 
                Д.id_договор as id,
                Д.номер,
                TO_CHAR(Д.дата, 'DD.MM.YYYY') as дата,
                Л.фио as клиент,
                Д.пункт_2_1_10,
                Д.пункт_2_1_11,
                Д.пункт_2_5_2,
                Д.пункт_3_2,
                Д.пункт_3_4,
                Д.пункт_3_5,
                Д.пункт_3_9,
                Д.пункт_4_2,
                Д.пункт_4_4,
                Д.пункт_5_3_пеня,
                Д.пункт_5_3_не_более,
                Д.пункт_5_4_пеня,
                Д.пункт_5_4_не_более,
                TO_CHAR(Д.пункт_8_1, 'DD.MM.YYYY') as пункт_8_1,
                TO_CHAR(Д.дата_подписания, 'DD.MM.YYYY') as дата_подписания
            FROM "Договор" Д
            LEFT JOIN "Клиенты" К ON Д.id_договор = К.id_договор
            LEFT JOIN "Лица" Л ON К.id_лица = Л.id_лица
            WHERE Д.id_договор = %s
            """

            cur.execute(query, (contract_id,))
            contract = cur.fetchone()

            cur.close()
            conn.close()
            return contract

        except Exception as e:
            print(f"Ошибка при получении договора: {e}")
            return None


    def get_checks(self):
        """Получить список чеков с данными из связанных таблиц"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            query = """
            SELECT 
                С.id_счет as id,
                Д.номер as номер_договора,
                К.фио as плательщик,
                С.сумма,
                TO_CHAR(С.срок_оплаты, 'DD.MM.YYYY') as срок_оплаты,
                Л_сотр.фио as ответственное_лицо
            FROM "Счет" С
            LEFT JOIN "Договор" Д ON С.id_договор = Д.id_договор
            LEFT JOIN "Клиенты" Кл ON Д.id_договор = Кл.id_договор
            LEFT JOIN "Лица" К ON Кл.id_лица = К.id_лица
            LEFT JOIN "Ответственные_лица" О ON О.id_счет = С.id_счет
            LEFT JOIN "Сотрудники" Сотр ON О.id_сотрудники = Сотр.id_сотрудники
            LEFT JOIN "Лица" Л_сотр ON Сотр.id_лица = Л_сотр.id_лица
            ORDER BY С.срок_оплаты ASC
            """

            cur.execute(query)
            checks = cur.fetchall()

            cur.close()
            conn.close()
            return checks

        except Exception as e:
            print(f"Ошибка при получении чеков: {e}")
            return []

    def get_check_by_id(self, check_id):
        """Получить данные чека по ID"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            query = """
            SELECT 
                С.id_счет as id,
                Д.номер as номер_договора,
                Д.id_договор as id_договора,
                К.фио as плательщик,
                С.сумма,
                TO_CHAR(С.срок_оплаты, 'DD.MM.YYYY') as срок_оплаты,
                С.срок_оплаты as срок_оплаты_raw,
                Л_сотр.фио as ответственное_лицо,
                Сотр.id_сотрудники as id_сотрудника
            FROM "Счет" С
            LEFT JOIN "Договор" Д ON С.id_договор = Д.id_договор
            LEFT JOIN "Клиенты" Кл ON Д.id_договор = Кл.id_договор
            LEFT JOIN "Лица" К ON Кл.id_лица = К.id_лица
            LEFT JOIN "Ответственные_лица" О ON О.id_счет = С.id_счет
            LEFT JOIN "Сотрудники" Сотр ON О.id_сотрудники = Сотр.id_сотрудники
            LEFT JOIN "Лица" Л_сотр ON Сотр.id_лица = Л_сотр.id_лица
            WHERE С.id_счет = %s
            """

            cur.execute(query, (check_id,))
            check = cur.fetchone()

            cur.close()
            conn.close()
            return check

        except Exception as e:
            print(f"Ошибка при получении чека: {e}")
            return None

    def add_check(self, договор_id, сумма, срок_оплаты):
        """Добавление нового чека"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()

            # Преобразуем дату
            try:
                if срок_оплаты:
                    parts = срок_оплаты.split('.')
                    if len(parts) == 3:
                        date_sql = f"{parts[2]}-{parts[1]}-{parts[0]}"
                    else:
                        date_sql = None
                else:
                    date_sql = None
            except:
                date_sql = None

            print(f"date_sql: {date_sql}")

            # Сначала получаем следующий ID
            cur.execute("SELECT nextval('\"Счет_id_счет_seq\"')")
            next_id = cur.fetchone()[0]

            # Создаем чек сразу с номером = id
            cur.execute("""
                INSERT INTO "Счет" (id_счет, номер, id_договор, сумма, срок_оплаты)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id_счет
            """, (next_id, next_id, договор_id, сумма, date_sql))

            check_id = cur.fetchone()[0]

            # Добавляем связь с ответственным лицом
            cur.execute("""
                INSERT INTO "Ответственные_лица" (id_счет)
                VALUES (%s)
            """, (check_id,))

            conn.commit()
            print("COMMIT выполнен")

            cur.close()
            conn.close()
            return True

        except Exception as e:
            print(f"Ошибка при добавлении чека: {e}")
            import traceback
            traceback.print_exc()
            if conn:
                conn.rollback()
            return False

    def update_check(self, check_id, договор_id, сумма, срок_оплаты):
        """Обновление чека"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()

            # Преобразуем дату
            try:
                if срок_оплаты:
                    parts = срок_оплаты.split('.')
                    if len(parts) == 3:
                        date_sql = f"{parts[2]}-{parts[1]}-{parts[0]}"
                    else:
                        date_sql = None
                else:
                    date_sql = None
            except:
                date_sql = None

            # Обновляем чек
            cur.execute("""
                UPDATE "Счет" 
                SET id_договор = %s, сумма = %s, срок_оплаты = %s
                WHERE id_счет = %s
            """, (договор_id, сумма, date_sql, check_id))

            conn.commit()
            cur.close()
            conn.close()
            return True

        except Exception as e:
            print(f"Ошибка при обновлении чека: {e}")
            return False

    def get_contracts_by_client_name(self, client_name):
        """Получить договоры клиента по ФИО (поиск по части имени)"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            cur.execute("""
                SELECT Д.id_договор, Д.номер, TO_CHAR(Д.дата, 'DD.MM.YYYY') as дата
                FROM "Договор" Д
                JOIN Клиенты К ON Д.id_договор = К.id_договор
                JOIN Лица Л ON К.id_лица = Л.id_лица
                WHERE Л.фио ILIKE %s
                ORDER BY Д.номер
            """, (f'%{client_name}%',))

            contracts = cur.fetchall()
            cur.close()
            conn.close()
            return contracts

        except Exception as e:
            print(f"Ошибка: {e}")
            return []

    def get_client_contracts(self, client_name, phone):
        """Получить все договоры клиента для выбора"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            cur.execute("""
                   SELECT Д.id_договор, Д.номер, Д.дата
                   FROM "Договор" Д
                   JOIN Клиенты К ON Д.id_договор = К.id_договор
                   JOIN Лица Л ON К.id_лица = Л.id_лица
                   WHERE Л.фио = %s AND Л.номер_телефона = %s
               """, (client_name, phone))

            contracts = cur.fetchall()
            cur.close()
            conn.close()
            return contracts

        except Exception as e:
            print(f"Ошибка при получении договоров клиента: {e}")
            return []

    def update_contract(self, contract_id, data):
        """Обновление договора"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()

            # Преобразуем даты
            def format_date(date_str):
                if date_str:
                    parts = date_str.split('.')
                    if len(parts) == 3:
                        return f"{parts[2]}-{parts[1]}-{parts[0]}"
                return None

            cur.execute("""
                UPDATE "Договор" SET
                    номер = %s,
                    дата = %s,
                    пункт_2_1_10 = %s,
                    пункт_2_1_11 = %s,
                    пункт_2_5_2 = %s,
                    пункт_3_2 = %s,
                    пункт_3_4 = %s,
                    пункт_3_5 = %s,
                    пункт_3_9 = %s,
                    пункт_4_2 = %s,
                    пункт_4_4 = %s,
                    пункт_5_3_пеня = %s,
                    пункт_5_3_не_более = %s,
                    пункт_5_4_пеня = %s,
                    пункт_5_4_не_более = %s,
                    пункт_8_1 = %s,
                    дата_подписания = %s
                WHERE id_договор = %s
            """, (
                data.get('номер'),
                format_date(data.get('дата')),
                data.get('пункт_2_1_10'),
                data.get('пункт_2_1_11'),
                data.get('пункт_2_5_2'),
                data.get('пункт_3_2'),
                data.get('пункт_3_4'),
                data.get('пункт_3_5'),
                data.get('пункт_3_9'),
                data.get('пункт_4_2'),
                data.get('пункт_4_4'),
                data.get('пункт_5_3_пеня'),
                data.get('пункт_5_3_не_более'),
                data.get('пункт_5_4_пеня'),
                data.get('пункт_5_4_не_более'),
                format_date(data.get('пункт_8_1')),
                format_date(data.get('дата_подписания')),
                contract_id
            ))

            conn.commit()
            cur.close()
            conn.close()
            return True

        except Exception as e:
            print(f"Ошибка при обновлении договора: {e}")
            return False

    def add_contract(self, фио, номер_телефона, данные_договора):
        """Добавление нового договора (создание клиента если его нет)"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()

            # Преобразуем даты
            def format_date(date_str):
                if date_str:
                    parts = date_str.split('.')
                    if len(parts) == 3:
                        return f"{parts[2]}-{parts[1]}-{parts[0]}"
                return None

            # 1. Проверяем, есть ли уже такое лицо
            cur.execute("""
                SELECT id_лица FROM Лица 
                WHERE фио = %s AND номер_телефона = %s
            """, (фио, номер_телефона))

            existing_person = cur.fetchone()
            id_клиента = None

            if existing_person:
                id_лица = existing_person[0]
                print(f"Найдено существующее лицо: id_лица={id_лица}")

                # Проверяем, является ли это лицо клиентом
                cur.execute("""
                    SELECT id_клиенты FROM Клиенты 
                    WHERE id_лица = %s
                """, (id_лица,))

                existing_client = cur.fetchone()

                if existing_client:
                    id_клиента = existing_client[0]
                    print(f"Клиент уже существует: id_клиента={id_клиента}")
                else:
                    # Создаем клиента (пока без договора)
                    cur.execute("""
                        INSERT INTO Клиенты (id_лица, is_active)
                        VALUES (%s, true)
                        RETURNING id_клиенты
                    """, (id_лица,))
                    id_клиента = cur.fetchone()[0]
                    print(f"Создан новый клиент: id_клиента={id_клиента}")
            else:
                # Создаем новое лицо
                cur.execute("""
                    INSERT INTO Лица (фио, номер_телефона)
                    VALUES (%s, %s)
                    RETURNING id_лица
                """, (фио, номер_телефона))

                id_лица = cur.fetchone()[0]
                print(f"Создано новое лицо: id_лица={id_лица}")

                # Создаем клиента (пока без договора)
                cur.execute("""
                    INSERT INTO Клиенты (id_лица, is_active)
                    VALUES (%s, true)
                    RETURNING id_клиенты
                """, (id_лица,))
                id_клиента = cur.fetchone()[0]
                print(f"Создан новый клиент: id_клиента={id_клиента}")

            # 2. Создаем договор
            cur.execute("""
                INSERT INTO "Договор" (
                    номер, дата,
                    пункт_2_1_10, пункт_2_1_11, пункт_2_5_2,
                    пункт_3_2, пункт_3_4, пункт_3_5, пункт_3_9,
                    пункт_4_2, пункт_4_4,
                    пункт_5_3_пеня, пункт_5_3_не_более,
                    пункт_5_4_пеня, пункт_5_4_не_более,
                    пункт_8_1, дата_подписания
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id_договор
            """, (
                данные_договора.get('номер'),
                format_date(данные_договора.get('дата')),
                данные_договора.get('пункт_2_1_10'),
                данные_договора.get('пункт_2_1_11'),
                данные_договора.get('пункт_2_5_2'),
                данные_договора.get('пункт_3_2'),
                данные_договора.get('пункт_3_4'),
                данные_договора.get('пункт_3_5'),
                данные_договора.get('пункт_3_9'),
                данные_договора.get('пункт_4_2'),
                данные_договора.get('пункт_4_4'),
                данные_договора.get('пункт_5_3_пеня'),
                данные_договора.get('пункт_5_3_не_более'),
                данные_договора.get('пункт_5_4_пеня'),
                данные_договора.get('пункт_5_4_не_более'),
                format_date(данные_договора.get('пункт_8_1')),
                format_date(данные_договора.get('дата_подписания'))
            ))

            contract_id = cur.fetchone()[0]
            print(f"Создан договор: id_договор={contract_id}")

            # 3. Обновляем клиента: добавляем id_договор
            cur.execute("""
                UPDATE Клиенты 
                SET id_договор = %s 
                WHERE id_клиенты = %s
            """, (contract_id, id_клиента))

            conn.commit()
            print(f"Клиент {id_клиента} привязан к договору {contract_id}")

            cur.close()
            conn.close()
            return True

        except Exception as e:
            print(f"Ошибка при добавлении договора: {e}")
            if conn:
                conn.rollback()
            return False

    def get_application_details(self, app_id):
        """Получить полную информацию о заявке со всеми связанными данными"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            # 1. Используем существующий метод для основной информации
            application = self.get_application_by_id(app_id)
            if not application:
                return None

            # 2. Информация о грузе (через перечень_груза и груз)
            cur.execute("""
                SELECT 
                    ПГ.количество,
                    ПГ.вес_и_габариты,
                    ПГ.сумма,
                    Г.наименование_груза,
                    Г.характеристики_груза,
                    Г.единица_измерения,
                    Г.особые_свойства,
                    Г.цена_за_единицу
                FROM "Перечень_груза" ПГ
                LEFT JOIN "Груз" Г ON ПГ.id_груз = Г.id_груз
                WHERE ПГ.id_заявка_на_грузоперевозку = %s
            """, (app_id,))
            goods = cur.fetchall()

            # 3. Условия перевозки
            cur.execute("""
            SELECT 
                TO_CHAR(УП.дата_погрузки, 'DD.MM.YYYY') as дата_погрузки,
                TO_CHAR(УП.время_подачи_транспортного_средст, 'DD.MM.YYYY HH24:MI') as время_подачи_транспорта,
                TO_CHAR(УП.погрузка_с, 'DD.MM.YYYY') as погрузка_с,
                TO_CHAR(УП.погрузка_по, 'DD.MM.YYYY') as погрузка_по,
                УП.погрузка_осуществляется,
                TO_CHAR(УП.перевозка_с, 'DD.MM.YYYY') as перевозка_с,
                TO_CHAR(УП.перевозка_по, 'DD.MM.YYYY') as перевозка_по,
                TO_CHAR(УП.разгрузка_с, 'DD.MM.YYYY') as разгрузка_с,
                TO_CHAR(УП.разгрузка_по, 'DD.MM.YYYY') as разгрузка_по,
                УП.разгрузка_осуществляется,
                TO_CHAR(УП.срок_согласования, 'DD.MM.YYYY') as срок_согласования,
                УП.примечания as особые_условия
            FROM "Условия_перевозки" УП
            JOIN "Заявка_на_грузоперевозку" З ON З.id_условия_перевозки = УП.id_условия_перевозки
            WHERE З.id_заявка_на_грузоперевозку = %s
        """, (app_id,))
            conditions = cur.fetchone()

            # 4. Транспортные средства
            cur.execute("""
                SELECT 
                    ТТ.id_типы_транспортных_средств as id_типа,
                    ТТ.наименование as тип_транспорта
                FROM "Заявка_на_грузоперевозку" З
                LEFT JOIN "Условия_перевозки" УП ON З.id_условия_перевозки = УП.id_условия_перевозки
                LEFT JOIN "Список_типов_транспортных_средств" СТ ON УП.id_условия_перевозки = СТ.id_условия_перевозки
                LEFT JOIN "Типы_транспортных_средств" ТТ ON СТ.id_типы_транспортных_средств = ТТ.id_типы_транспортных_средств
                WHERE З.id_заявка_на_грузоперевозку = %s
            """, (app_id,))
            vehicles = cur.fetchall()

            # 5. Адреса перевозки
            cur.execute("""
                SELECT 
                    АП.наименование,
                    Р.наименование as регион,
                    НП.наименование as населенный_пункт,
                    У.наименование as улица,
                    АП.уточнение_адреса
                FROM "Заявка_на_грузоперевозку" З
                LEFT JOIN "Условия_перевозки" УП ON З.id_условия_перевозки = УП.id_условия_перевозки
                LEFT JOIN "Адреса_перевозки" АП ON УП.id_условия_перевозки = АП.id_условия_перевозки
                LEFT JOIN "Улица" У ON У.id_улица = АП.id_улица
                LEFT JOIN "Населенный_пункт" НП ON У.id_населенный_пункт = НП.id_населенный_пункт
                LEFT JOIN "Регион" Р ON НП.id_регион = Р.id_регион
                WHERE З.id_заявка_на_грузоперевозку = %s
            """, (app_id,))
            addresses = cur.fetchall()

            cur.close()
            conn.close()

            return {
                'application': application,
                'goods': goods,
                'conditions': conditions,
                'vehicles': vehicles,
                'addresses': addresses
            }

        except Exception as e:
            print(f"Ошибка при получении деталей заявки: {e}")
            return None

    def save_application_full(self, data):
        """Сохранить заявку со всеми связанными данными"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()

            print(f"transport_data: {data.get('transport_data')}")

            # 1. Сохраняем основную заявку
            app_id = data.get('application_id')

            if app_id:
                # Обновление существующей заявки
                self.update_application_status(app_id, data.get('статус'))
                cur.execute("""
                    SELECT id_условия_перевозки FROM "Заявка_на_грузоперевозку" 
                    WHERE id_заявка_на_грузоперевозку = %s
                """, (app_id,))
                result = cur.fetchone()
                conditions_id = result[0] if result else None
            else:
                # Создание новой заявки
                success = self.add_application(
                    data.get('фио'),
                    data.get('номер_телефона'),
                    data.get('договор'),
                    data.get('дата'),
                    data.get('статус', 'В обработке')
                )
                if not success:
                    return False
                cur.execute("SELECT LASTVAL()")
                app_id = cur.fetchone()[0]
                conditions_id = None

            # 2. Удаляем старые грузы
            cur.execute("DELETE FROM \"Перечень_груза\" WHERE id_заявка_на_грузоперевозку = %s", (app_id,))

            # 3. Сохраняем грузы из массивов
            goods_names = data.get('goods_name', [])
            goods_characteristics = data.get('goods_characteristics', [])
            goods_units = data.get('goods_unit', [])
            goods_properties = data.get('goods_properties', [])
            goods_prices = data.get('goods_price', [])
            goods_quantities = data.get('goods_quantity', [])
            goods_weights = data.get('goods_weight', [])
            goods_sums = data.get('goods_sum', [])

            print(f"Сохраняем грузов: {len(goods_names)}")

            for i in range(len(goods_names)):
                if not goods_names[i]:
                    continue  # пропускаем пустые грузы

                # Создаем запись в "Груз"
                cur.execute("""
                    INSERT INTO "Груз" (
                        наименование_груза, 
                        характеристики_груза, 
                        единица_измерения, 
                        особые_свойства, 
                        цена_за_единицу
                    ) VALUES (%s, %s, %s, %s, %s)
                    RETURNING id_груз
                """, (
                    goods_names[i] if i < len(goods_names) else None,
                    goods_characteristics[i] if i < len(goods_characteristics) else None,
                    goods_units[i] if i < len(goods_units) else None,
                    goods_properties[i] if i < len(goods_properties) else None,
                    goods_prices[i] if i < len(goods_prices) else None
                ))

                id_груза = cur.fetchone()[0]

                # Создаем запись в "Перечень_груза"
                cur.execute("""
                    INSERT INTO "Перечень_груза" (
                        id_заявка_на_грузоперевозку, 
                        id_груз, 
                        количество, 
                        вес_и_габариты, 
                        сумма
                    ) VALUES (%s, %s, %s, %s, %s)
                """, (
                    app_id,
                    id_груза,
                    goods_quantities[i] if i < len(goods_quantities) else None,
                    goods_weights[i] if i < len(goods_weights) else None,
                    goods_sums[i] if i < len(goods_sums) else None
                ))

            # 4. Получаем данные о транспорте
            transport_json = data.get('transport_data', '[]')
            print(f"transport_json: {transport_json}")  # отладка
            transport_list = json.loads(transport_json) if transport_json else []
            print(f"transport_list: {transport_list}")  # отладка

            # 5. Условия перевозки (оставляем без изменений)
            def format_date(date_str):
                if not date_str:
                    return None
                if '-' in date_str and len(date_str.split('-')) == 3:
                    return date_str
                if '.' in date_str:
                    parts = date_str.split('.')
                    if len(parts) == 3:
                        return f"{parts[2]}-{parts[1]}-{parts[0]}"
                return None

            if conditions_id:
                # Обновление существующих условий
                cur.execute("""
                    UPDATE "Условия_перевозки" SET
                        дата_погрузки = %s,
                        время_подачи_транспортного_средст = %s,
                        погрузка_с = %s,
                        погрузка_по = %s,
                        погрузка_осуществляется = %s,
                        перевозка_с = %s,
                        перевозка_по = %s,
                        разгрузка_с = %s,
                        разгрузка_по = %s,
                        разгрузка_осуществляется = %s,
                        срок_согласования = %s,
                        примечания = %s
                    WHERE id_условия_перевозки = %s
                """, (
                    format_date(data.get('дата_погрузки')),
                    data.get('время_подачи_транспорта'),
                    format_date(data.get('погрузка_с')),
                    format_date(data.get('погрузка_по')),
                    data.get('погрузка_осуществляется'),
                    format_date(data.get('перевозка_с')),
                    format_date(data.get('перевозка_по')),
                    format_date(data.get('разгрузка_с')),
                    format_date(data.get('разгрузка_по')),
                    data.get('разгрузка_осуществляется'),
                    format_date(data.get('срок_согласования')),
                    data.get('особые_условия'),
                    conditions_id
                ))

                # Обновляем транспорт для существующих условий
                cur.execute("DELETE FROM \"Список_типов_транспортных_средств\" WHERE id_условия_перевозки = %s",
                            (conditions_id,))
                for transport in transport_list:
                    type_id = transport.get('type_id')
                    if type_id:
                        cur.execute("""
                                        INSERT INTO "Список_типов_транспортных_средств" 
                                        (id_условия_перевозки, id_типы_транспортных_средств)
                                        VALUES (%s, %s)
                                    """, (conditions_id, type_id))
            else:
                # Создаем новые условия перевозки
                cur.execute("""
                    INSERT INTO "Условия_перевозки" (
                        дата_погрузки, время_подачи_транспортного_средст,
                        погрузка_с, погрузка_по, погрузка_осуществляется,
                        перевозка_с, перевозка_по, разгрузка_с, разгрузка_по,
                        разгрузка_осуществляется, срок_согласования, примечания
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING id_условия_перевозки
                """, (
                    format_date(data.get('дата_погрузки')),
                    data.get('время_подачи_транспорта'),
                    format_date(data.get('погрузка_с')),
                    format_date(data.get('погрузка_по')),
                    data.get('погрузка_осуществляется'),
                    format_date(data.get('перевозка_с')),
                    format_date(data.get('перевозка_по')),
                    format_date(data.get('разгрузка_с')),
                    format_date(data.get('разгрузка_по')),
                    data.get('разгрузка_осуществляется'),
                    format_date(data.get('срок_согласования')),
                    data.get('особые_условия')
                ))

                new_conditions_id = cur.fetchone()[0]

                # # УДАЛЯЕМ старые записи о транспорте (если вдруг они есть)
                # cur.execute("DELETE FROM \"Список_типов_транспортных_средств\" WHERE id_условия_перевозки = %s",
                #             (new_conditions_id,))

                # Сохраняем транспорт для новых условий
                for transport in transport_list:
                    type_id = transport.get('type_id')
                    if type_id:
                        cur.execute("""
                                        INSERT INTO "Список_типов_транспортных_средств" 
                                        (id_условия_перевозки, id_типы_транспортных_средств)
                                        VALUES (%s, %s)
                                    """, (new_conditions_id, type_id))

                # Обновляем заявку: связываем с условиями перевозки
                cur.execute("""
                    UPDATE "Заявка_на_грузоперевозку" 
                    SET id_условия_перевозки = %s 
                    WHERE id_заявка_на_грузоперевозку = %s
                """, (new_conditions_id, app_id))

            # 6. Сохраняем адреса перевозки
            if conditions_id:
                self.save_address(conditions_id, 'отправления',
                                  data.get('from_region'), data.get('from_settlement'),
                                  data.get('from_street'), data.get('from_detail'))
                self.save_address(conditions_id, 'назначения',
                                  data.get('to_region'), data.get('to_settlement'),
                                  data.get('to_street'), data.get('to_detail'))
            else:
                # Для новых условий — сохраняем после создания new_conditions_id
                # (в блоке else после INSERT в Условия_перевозки)
                self.save_address(new_conditions_id, 'отправления',
                                  data.get('from_region'), data.get('from_settlement'),
                                  data.get('from_street'), data.get('from_detail'))
                self.save_address(new_conditions_id, 'назначения',
                                  data.get('to_region'), data.get('to_settlement'),
                                  data.get('to_street'), data.get('to_detail'))

            conn.commit()
            cur.close()
            conn.close()
            return True

        except Exception as e:
            print(f"Ошибка при сохранении заявки: {e}")
            if conn:
                conn.rollback()
            return False

    def get_enum_values(self, enum_name):
        """Получить значения ENUM из БД"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()

            cur.execute(f"SELECT unnest(enum_range(NULL::{enum_name})) as value")
            values = [row[0] for row in cur.fetchall()]

            cur.close()
            conn.close()
            return values

        except Exception as e:
            print(f"Ошибка при получении значений ENUM: {e}")
            return []

    def get_all_transport_types(self):
        """Получить все типы транспортных средств"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            cur.execute("""
                SELECT id_типы_транспортных_средств as id, наименование
                FROM "Типы_транспортных_средств"
                ORDER BY наименование
            """)

            transport_types = cur.fetchall()
            cur.close()
            conn.close()
            return transport_types

        except Exception as e:
            print(f"Ошибка при получении типов транспорта: {e}")
            return []

    def save_address(self, conditions_id, address_type, region, settlement, street, detail):
        """Сохранить адрес с проверкой существующих записей"""
        if not region and not settlement and not street:
            return  # ничего не сохраняем

        try:
            conn = self.get_connection()
            cur = conn.cursor()

            # 1. Получаем или создаем регион
            region_id = None
            if region:
                cur.execute("SELECT id_регион FROM \"Регион\" WHERE наименование = %s", (region,))
                result = cur.fetchone()
                if result:
                    region_id = result[0]
                else:
                    cur.execute("INSERT INTO \"Регион\" (наименование) VALUES (%s) RETURNING id_регион", (region,))
                    region_id = cur.fetchone()[0]

            # 2. Получаем или создаем населенный пункт
            settlement_id = None
            if settlement:
                if region_id:
                    cur.execute("""
                        SELECT id_населенный_пункт FROM "Населенный_пункт" 
                        WHERE наименование = %s AND id_регион = %s
                    """, (settlement, region_id))
                else:
                    cur.execute("""
                        SELECT id_населенный_пункт FROM "Населенный_пункт" 
                        WHERE наименование = %s AND id_регион IS NULL
                    """, (settlement,))

                result = cur.fetchone()
                if result:
                    settlement_id = result[0]
                else:
                    cur.execute("""
                        INSERT INTO "Населенный_пункт" (наименование, id_регион) 
                        VALUES (%s, %s) RETURNING id_населенный_пункт
                    """, (settlement, region_id))
                    settlement_id = cur.fetchone()[0]

            # 3. Получаем или создаем улицу
            street_id = None
            if street:
                if settlement_id:
                    cur.execute("""
                        SELECT id_улица FROM "Улица" 
                        WHERE наименование = %s AND id_населенный_пункт = %s
                    """, (street, settlement_id))
                else:
                    cur.execute("""
                        SELECT id_улица FROM "Улица" 
                        WHERE наименование = %s AND id_населенный_пункт IS NULL
                    """, (street,))

                result = cur.fetchone()
                if result:
                    street_id = result[0]
                else:
                    cur.execute("""
                        INSERT INTO "Улица" (наименование, id_населенный_пункт) 
                        VALUES (%s, %s) RETURNING id_улица
                    """, (street, settlement_id))
                    street_id = cur.fetchone()[0]

            # 4. Проверяем, есть ли уже такой адрес
            cur.execute("""
                SELECT id_адреса_перевозки FROM "Адреса_перевозки" 
                WHERE id_условия_перевозки = %s AND наименование = %s
            """, (conditions_id, address_type))

            existing = cur.fetchone()

            if existing:
                # Обновляем существующий адрес
                cur.execute("""
                    UPDATE "Адреса_перевозки" 
                    SET id_улица = %s, уточнение_адреса = %s
                    WHERE id_адреса_перевозки = %s
                """, (street_id, detail, existing[0]))
            else:
                # Создаем новый адрес
                cur.execute("""
                    INSERT INTO "Адреса_перевозки" 
                    (id_условия_перевозки, наименование, id_улица, уточнение_адреса)
                    VALUES (%s, %s, %s, %s)
                """, (conditions_id, address_type, street_id, detail))

            conn.commit()
            cur.close()
            conn.close()

        except Exception as e:
            print(f"Ошибка в save_address: {e}")
            if conn:
                conn.rollback()

    def get_transport_change_requests(self):
        """Получить список всех заявлений о смене транспорта или пункта получения"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            query = """
            SELECT 
                З.id_заявление_о_смене_транспорта_или as id,
                Д.номер as договор,
                ЗГ.номер_заявки as заявка,
                ТТ.наименование as новый_транспорт,
                CASE 
                    WHEN З.требуется_изменение_грузополучателя = 'да' THEN 'Да'
                    ELSE 'Нет'
                END as смена_получателя,
                -- Формируем новый адрес (из Новые_адреса)
                CASE 
                    WHEN НА.id_улица IS NOT NULL THEN 
                        CONCAT_WS(', ',
                            Р_нов.наименование,
                            НП_нов.наименование,
                            У_нов.наименование,
                            НА.уточнение_адреса
                        )
                    ELSE NULL
                END as новый_адрес,
                CASE 
                    WHEN З.заказать_доставку = 'да' THEN 'Да'
                    ELSE 'Нет'
                END as доставка,
                -- Формируем адрес доставки (из основной таблицы)
                CASE 
                    WHEN З.заказать_доставку = 'да' AND З.id_улица IS NOT NULL THEN 
                        CONCAT_WS(', ',
                            Р_дост.наименование,
                            НП_дост.наименование,
                            У_дост.наименование,
                            З.уточнение_адреса
                        )
                    ELSE NULL
                END as адрес_доставки,
                TO_CHAR(З.дата, 'DD.MM.YYYY') as дата
            FROM "Заявление_о_смене_транспорта_или_п" З
            LEFT JOIN "Договор" Д ON З.id_договор = Д.id_договор
            LEFT JOIN "Заявка_на_грузоперевозку" ЗГ ON ЗГ.id_договор = Д.id_договор
            LEFT JOIN "Типы_транспортных_средств" ТТ ON З.id_типы_транспортных_средств = ТТ.id_типы_транспортных_средств
            -- Адрес доставки (из основной таблицы)
            LEFT JOIN "Улица" У_дост ON З.id_улица = У_дост.id_улица
            LEFT JOIN "Населенный_пункт" НП_дост ON У_дост.id_населенный_пункт = НП_дост.id_населенный_пункт
            LEFT JOIN "Регион" Р_дост ON НП_дост.id_регион = Р_дост.id_регион
            -- Новый адрес (из таблицы Новые_адреса)
            LEFT JOIN "Новые_адреса" НА ON З.id_заявление_о_смене_транспорта_или = НА.id_заявление_о_смене_транспорта_или
            LEFT JOIN "Улица" У_нов ON НА.id_улица = У_нов.id_улица
            LEFT JOIN "Населенный_пункт" НП_нов ON У_нов.id_населенный_пункт = НП_нов.id_населенный_пункт
            LEFT JOIN "Регион" Р_нов ON НП_нов.id_регион = Р_нов.id_регион
            ORDER BY З.дата DESC
            """

            cur.execute(query)
            requests = cur.fetchall()

            cur.close()
            conn.close()
            return requests

        except Exception as e:
            print(f"Ошибка при получении заявлений: {e}")
            return []

    def get_transport_change_by_id(self, request_id):
        """Получить заявление по ID для редактирования (с обоими адресами)"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            query = """
            SELECT 
                З.id_заявление_о_смене_транспорта_или as id,
                З.id_договор,
                Д.номер as договор,
                З.id_типы_транспортных_средств as id_транспорта,
                З.требуется_изменение_грузополучателя,
                З.заказать_доставку,
                TO_CHAR(З.дата, 'DD.MM.YYYY') as дата,
                -- Адрес доставки (из основной таблицы)
                З.id_улица as id_улица_доставки,
                З.уточнение_адреса as уточнение_адреса_доставки,
                -- Адрес пункта получения (из Новые_адреса)
                НА.id_улица as id_улица_получения,
                НА.уточнение_адреса as уточнение_адреса_получения,
                -- Для отображения полных адресов
                У_дост.наименование as улица_доставки,
                НП_дост.наименование as населенный_пункт_доставки,
                Р_дост.наименование as регион_доставки,
                У_пол.наименование as улица_получения,
                НП_пол.наименование as населенный_пункт_получения,
                Р_пол.наименование as регион_получения
            FROM "Заявление_о_смене_транспорта_или_п" З
            LEFT JOIN "Договор" Д ON З.id_договор = Д.id_договор
            LEFT JOIN "Новые_адреса" НА ON З.id_заявление_о_смене_транспорта_или = НА.id_заявление_о_смене_транспорта_или
            -- Адрес доставки
            LEFT JOIN "Улица" У_дост ON З.id_улица = У_дост.id_улица
            LEFT JOIN "Населенный_пункт" НП_дост ON У_дост.id_населенный_пункт = НП_дост.id_населенный_пункт
            LEFT JOIN "Регион" Р_дост ON НП_дост.id_регион = Р_дост.id_регион
            -- Адрес получения
            LEFT JOIN "Улица" У_пол ON НА.id_улица = У_пол.id_улица
            LEFT JOIN "Населенный_пункт" НП_пол ON У_пол.id_населенный_пункт = НП_пол.id_населенный_пункт
            LEFT JOIN "Регион" Р_пол ON НП_пол.id_регион = Р_пол.id_регион
            WHERE З.id_заявление_о_смене_транспорта_или = %s
            """

            cur.execute(query, (request_id,))
            request = cur.fetchone()

            cur.close()
            conn.close()
            return request

        except Exception as e:
            print(f"Ошибка при получении заявления: {e}")
            return None

    def add_transport_change(self, data):
        """Добавление нового заявления"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()

            def format_date(date_str):
                if date_str:
                    parts = date_str.split('.')
                    if len(parts) == 3:
                        return f"{parts[2]}-{parts[1]}-{parts[0]}"
                return None

            # 1. Проверяем договор по номеру
            номер_договора = data.get('номер_договора')
            cur.execute("SELECT id_договор FROM \"Договор\" WHERE номер = %s", (номер_договора,))
            договор = cur.fetchone()

            if not договор:
                print(f"Ошибка: Договор с номером {номер_договора} не найден")
                return False

            id_договор = договор[0]

            # 2. Проверяем заявку (если указана)
            номер_заявки = data.get('номер_заявки')
            id_заявки = None
            if номер_заявки:
                cur.execute("""
                    SELECT id_заявка_на_грузоперевозку, id_договор 
                    FROM "Заявка_на_грузоперевозку" 
                    WHERE id_заявка_на_грузоперевозку = %s
                """, (номер_заявки,))
                заявка = cur.fetchone()

                if not заявка:
                    print(f"Ошибка: Заявка с номером {номер_заявки} не найдена")
                    return False

                if заявка[1] != id_договор:
                    print(f"Ошибка: Заявка {номер_заявки} не принадлежит договору {номер_договора}")
                    return False

                id_заявки = заявка[0]  # ← ID заявки для поля "индексы"

            # 3. Сохраняем адрес доставки (если заказана доставка)
            id_улица_доставки = None
            if data.get('заказать_доставку') == 'true':
                id_улица_доставки = self.save_transport_change_address(
                    data.get('регион_доставки'),
                    data.get('населенный_пункт_доставки'),
                    data.get('улица_доставки'),
                    data.get('уточнение_адреса_доставки')
                )

            # 4. Преобразуем булевы значения в строки 'да'/'нет' для ENUM типа
            требуется_изменение_грузополучателя = 'да' if data.get(
                'требуется_изменение_грузополучателя') == 'true' else 'нет'
            заказать_доставку = 'да' if data.get('заказать_доставку') == 'true' else 'нет'
            требуется_изменение_адреса = 'да' if data.get('требуется_изменение_адреса') == 'true' else 'нет'

            # 5. Вставляем основное заявление
            cur.execute("""
                INSERT INTO "Заявление_о_смене_транспорта_или_п" (
                    id_договор,
                    id_типы_транспортных_средств,
                    индексы,
                    требуется_изменение_грузополучателя,
                    заказать_доставку,
                    дата,
                    id_улица,
                    уточнение_адреса
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id_заявление_о_смене_транспорта_или
            """, (
                id_договор,
                data.get('id_транспорта') if data.get('id_транспорта') else None,
                str(id_заявки) if id_заявки else None,  # ← поле "индексы" (id заявки как строка)
                требуется_изменение_грузополучателя,  # ← 'да' или 'нет'
                заказать_доставку,  # ← 'да' или 'нет'
                format_date(data.get('дата')),
                id_улица_доставки,
                data.get('уточнение_адреса_доставки')
            ))

            request_id = cur.fetchone()[0]

            # 6. Если требуется изменение адреса пункта получения, сохраняем в Новые_адреса
            if требуется_изменение_адреса == 'да':
                id_улица_получения = self.save_transport_change_address(
                    data.get('регион_получения'),
                    data.get('населенный_пункт_получения'),
                    data.get('улица_получения'),
                    data.get('уточнение_адреса_получения')
                )

                if id_улица_получения:
                    cur.execute("""
                        INSERT INTO "Новые_адреса" (
                            id_заявление_о_смене_транспорта_или,
                            id_улица,
                            уточнение_адреса,
                            наименование
                        ) VALUES (%s, %s, %s, 'назначения')
                    """, (
                        request_id,
                        id_улица_получения,
                        data.get('уточнение_адреса_получения')
                    ))

            conn.commit()
            cur.close()
            conn.close()
            return True

        except Exception as e:
            print(f"Ошибка при добавлении заявления: {e}")
            if conn:
                conn.rollback()
            return False

    def update_transport_change(self, request_id, data):
        """Обновление заявления"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()

            def format_date(date_str):
                if date_str:
                    parts = date_str.split('.')
                    if len(parts) == 3:
                        return f"{parts[2]}-{parts[1]}-{parts[0]}"
                return None

            id_договор = data.get('id_договор')
            if not id_договор:
                print("Ошибка: id_договор не передан")
                return False

            # 1. Проверяем заявку (если указана)
            номер_заявки = data.get('номер_заявки')
            id_заявки = None
            if номер_заявки:
                cur.execute("""
                    SELECT id_заявка_на_грузоперевозку, id_договор 
                    FROM "Заявка_на_грузоперевозку" 
                    WHERE id_заявка_на_грузоперевозку = %s
                """, (номер_заявки,))
                заявка = cur.fetchone()

                if not заявка:
                    print(f"Ошибка: Заявка с номером {номер_заявки} не найдена")
                    return False

                if заявка[1] != id_договор:
                    print(f"Ошибка: Заявка {номер_заявки} не принадлежит договору")
                    return False

                id_заявки = заявка[0]

            # 2. Сохраняем адрес доставки (если заказана доставка)
            id_улица_доставки = None
            if data.get('заказать_доставку') == 'true':
                id_улица_доставки = self.save_transport_change_address(
                    data.get('регион_доставки'),
                    data.get('населенный_пункт_доставки'),
                    data.get('улица_доставки'),
                    data.get('уточнение_адреса_доставки')
                )

            # 3. Преобразуем булевы значения
            требуется_изменение_грузополучателя = 'да' if data.get(
                'требуется_изменение_грузополучателя') == 'true' else 'нет'
            заказать_доставку = 'да' if data.get('заказать_доставку') == 'true' else 'нет'

            # 4. Обновляем основное заявление
            cur.execute("""
                UPDATE "Заявление_о_смене_транспорта_или_п" SET
                    id_договор = %s,
                    id_типы_транспортных_средств = %s,
                    индексы = %s,
                    требуется_изменение_грузополучателя = %s,
                    заказать_доставку = %s,
                    дата = %s,
                    id_улица = %s,
                    уточнение_адреса = %s
                WHERE id_заявление_о_смене_транспорта_или = %s
            """, (
                id_договор,
                data.get('id_транспорта') if data.get('id_транспорта') else None,
                str(id_заявки) if id_заявки else None,
                требуется_изменение_грузополучателя,
                заказать_доставку,
                format_date(data.get('дата')),
                id_улица_доставки,
                data.get('уточнение_адреса_доставки'),
                request_id
            ))

            # 5. Обновляем адрес получения (если требуется)
            # Сначала удаляем старый
            cur.execute("""
                DELETE FROM "Новые_адреса" 
                WHERE id_заявление_о_смене_транспорта_или = %s
            """, (request_id,))

            # Затем добавляем новый, если требуется
            if data.get('требуется_изменение_адреса') == 'true':
                id_улица_получения = self.save_transport_change_address(
                    data.get('регион_получения'),
                    data.get('населенный_пункт_получения'),
                    data.get('улица_получения'),
                    data.get('уточнение_адреса_получения')
                )

                if id_улица_получения:
                    cur.execute("""
                        INSERT INTO "Новые_адреса" (
                            id_заявление_о_смене_транспорта_или,
                            id_улица,
                            уточнение_адреса,
                            наименование
                        ) VALUES (%s, %s, %s, 'назначения')
                    """, (
                        request_id,
                        id_улица_получения,
                        data.get('уточнение_адреса_получения')
                    ))

            conn.commit()
            cur.close()
            conn.close()
            return True

        except Exception as e:
            print(f"Ошибка при обновлении заявления: {e}")
            if conn:
                conn.rollback()
            return False

    def get_contract_by_number(self, contract_number):
        """Получить договор по номеру"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            cur.execute("""
                SELECT id_договор, номер
                FROM "Договор"
                WHERE номер = %s
            """, (contract_number,))

            contract = cur.fetchone()

            cur.close()
            conn.close()
            return contract

        except Exception as e:
            print(f"Ошибка при поиске договора: {e}")
            return None

    def save_transport_change_address(self, region, settlement, street, detail):
        """Сохранить адрес с проверкой существующих записей (возвращает id_улица)"""
        if not region and not settlement and not street:
            return None

        try:
            conn = self.get_connection()
            cur = conn.cursor()

            # 1. Регион
            region_id = None
            if region:
                cur.execute("SELECT id_регион FROM \"Регион\" WHERE наименование = %s", (region,))
                result = cur.fetchone()
                if result:
                    region_id = result[0]
                else:
                    cur.execute("INSERT INTO \"Регион\" (наименование) VALUES (%s) RETURNING id_регион", (region,))
                    region_id = cur.fetchone()[0]

            # 2. Населенный пункт
            settlement_id = None
            if settlement:
                if region_id:
                    cur.execute("""
                        SELECT id_населенный_пункт FROM "Населенный_пункт" 
                        WHERE наименование = %s AND id_регион = %s
                    """, (settlement, region_id))
                else:
                    cur.execute("""
                        SELECT id_населенный_пункт FROM "Населенный_пункт" 
                        WHERE наименование = %s AND id_регион IS NULL
                    """, (settlement,))

                result = cur.fetchone()
                if result:
                    settlement_id = result[0]
                else:
                    cur.execute("""
                        INSERT INTO "Населенный_пункт" (наименование, id_регион) 
                        VALUES (%s, %s) RETURNING id_населенный_пункт
                    """, (settlement, region_id))
                    settlement_id = cur.fetchone()[0]

            # 3. Улица
            street_id = None
            if street:
                if settlement_id:
                    cur.execute("""
                        SELECT id_улица FROM "Улица" 
                        WHERE наименование = %s AND id_населенный_пункт = %s
                    """, (street, settlement_id))
                else:
                    cur.execute("""
                        SELECT id_улица FROM "Улица" 
                        WHERE наименование = %s AND id_населенный_пункт IS NULL
                    """, (street,))

                result = cur.fetchone()
                if result:
                    street_id = result[0]
                else:
                    cur.execute("""
                        INSERT INTO "Улица" (наименование, id_населенный_пункт) 
                        VALUES (%s, %s) RETURNING id_улица
                    """, (street, settlement_id))
                    street_id = cur.fetchone()[0]

            conn.commit()
            cur.close()
            conn.close()
            return street_id

        except Exception as e:
            print(f"Ошибка: {e}")
            if conn:
                conn.rollback()
            return None

    # def get_transport_change_by_id(self, request_id):
    #     """Получить заявление по ID для редактирования"""
    #     try:
    #         conn = self.get_connection()
    #         cur = conn.cursor(cursor_factory=RealDictCursor)
    #
    #         query = """
    #         SELECT
    #             З.id_заявление_о_смене_транспорта_или as id,
    #             Д.номер as номер_договора,
    #             З.индексы as номер_заявки,
    #             З.id_типы_транспортных_средств as id_транспорта,
    #             З.требуется_изменение_грузополучателя,
    #             З.заказать_доставку,
    #             TO_CHAR(З.дата, 'DD.MM.YYYY') as дата,
    #             -- Адрес доставки (из основной таблицы)
    #             З.id_улица as id_улица_доставки,
    #             З.уточнение_адреса as уточнение_адреса_доставки,
    #             -- Адрес пункта получения (из Новые_адреса)
    #             НА.id_улица as id_улица_получения,
    #             НА.уточнение_адреса as уточнение_адреса_получения,
    #             -- Для отображения полных адресов в форме
    #             У_дост.наименование as улица_доставки,
    #             НП_дост.наименование as населенный_пункт_доставки,
    #             Р_дост.наименование as регион_доставки,
    #             У_пол.наименование as улица_получения,
    #             НП_пол.наименование as населенный_пункт_получения,
    #             Р_пол.наименование as регион_получения,
    #             -- Флаг для изменения адреса
    #             CASE WHEN НА.id_улица IS NOT NULL THEN 'true' ELSE 'false' END as требуется_изменение_адреса
    #         FROM "Заявление_о_смене_транспорта_или_п" З
    #         LEFT JOIN "Договор" Д ON З.id_договор = Д.id_договор
    #         LEFT JOIN "Новые_адреса" НА ON З.id_заявление_о_смене_транспорта_или = НА.id_заявление_о_смене_транспорта_или
    #         -- Адрес доставки
    #         LEFT JOIN "Улица" У_дост ON З.id_улица = У_дост.id_улица
    #         LEFT JOIN "Населенный_пункт" НП_дост ON У_дост.id_населенный_пункт = НП_дост.id_населенный_пункт
    #         LEFT JOIN "Регион" Р_дост ON НП_дост.id_регион = Р_дост.id_регион
    #         -- Адрес получения
    #         LEFT JOIN "Улица" У_пол ON НА.id_улица = У_пол.id_улица
    #         LEFT JOIN "Населенный_пункт" НП_пол ON У_пол.id_населенный_пункт = НП_пол.id_населенный_пункт
    #         LEFT JOIN "Регион" Р_пол ON НП_пол.id_регион = Р_пол.id_регион
    #         WHERE З.id_заявление_о_смене_транспорта_или = %s
    #         """
    #
    #         cur.execute(query, (request_id,))
    #         request = cur.fetchone()
    #
    #         cur.close()
    #         conn.close()
    #         return request
    #
    #     except Exception as e:
    #         print(f"Ошибка при получении заявления: {e}")
    #         return None

    def get_dashboard_stats(self):
        """Получить основную статистику для дашборда"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            stats = {}

            # 1. Количество активных заявок по статусам
            cur.execute("""
                SELECT 
                    статус,
                    COUNT(*) as количество
                FROM "Заявка_на_грузоперевозку"
                GROUP BY статус
                ORDER BY количество DESC
            """)
            stats['applications_by_status'] = cur.fetchall()

            # 2. Топ-5 клиентов по сумме заявок
            cur.execute("""
                SELECT 
                    Л.фио as клиент,
                    COUNT(З.id_заявка_на_грузоперевозку) as количество_заявок,
                    COALESCE(SUM(С.сумма), 0) as общая_сумма
                FROM "Заявка_на_грузоперевозку" З
                LEFT JOIN "Договор" Д ON З.id_договор = Д.id_договор
                LEFT JOIN "Клиенты" К ON Д.id_договор = К.id_договор
                LEFT JOIN "Лица" Л ON К.id_лица = Л.id_лица
                LEFT JOIN "Счет" С ON Д.id_договор = С.id_договор
                GROUP BY Л.фио
                ORDER BY общая_сумма DESC
                LIMIT 5
            """)
            stats['top_clients'] = cur.fetchall()

            # 3. Статистика по счетам (по дате оплаты)
            cur.execute("""
            SELECT 
                TO_CHAR(С.срок_оплаты, 'YYYY-MM') as месяц,
                COUNT(*) as количество_счетов,
                COALESCE(SUM(С.сумма), 0) as общая_сумма,
                COALESCE(ROUND(AVG(С.сумма)::numeric, 2), 0) as средняя_сумма
            FROM "Счет" С
            WHERE С.срок_оплаты >= CURRENT_DATE - INTERVAL '12 months'
            GROUP BY TO_CHAR(С.срок_оплаты, 'YYYY-MM')
            ORDER BY месяц DESC
            """)
            stats['invoice_by_month'] = cur.fetchall()

            # 4. Самые популярные типы транспорта
            cur.execute("""
                SELECT 
                    ТТ.наименование as тип_транспорта,
                    COUNT(*) as количество_использований
                FROM "Список_типов_транспортных_средств" СТ
                JOIN "Типы_транспортных_средств" ТТ ON СТ.id_типы_транспортных_средств = ТТ.id_типы_транспортных_средств
                GROUP BY ТТ.наименование
                ORDER BY количество_использований DESC
                LIMIT 5
            """)
            stats['popular_transport'] = cur.fetchall()

            # 5. Загрузка по отделам (количество сотрудников)
            cur.execute("""
                SELECT 
                    Отдел.наименование as отдел,
                    COUNT(Сотрудники.id_сотрудники) as сотрудников
                FROM Отдел
                LEFT JOIN Должности ON Отдел.id_отдел = Должности.отдел
                LEFT JOIN Сотрудники ON Должности.id_должности = Сотрудники.id_должности
                GROUP BY Отдел.наименование
                ORDER BY сотрудников DESC
            """)
            stats['departments_load'] = cur.fetchall()

            # 6. Средняя стоимость перевозки по месяцам
            cur.execute("""
            SELECT 
                TO_CHAR(С.срок_оплаты, 'YYYY-MM') as месяц,
                COALESCE(ROUND(AVG(С.сумма)::numeric, 2), 0) as средняя_стоимость,
                COUNT(*) as количество_счетов,
                COALESCE(SUM(С.сумма)::numeric, 0) as общая_сумма
            FROM "Счет" С
            WHERE С.срок_оплаты >= CURRENT_DATE - INTERVAL '12 months'
              AND С.сумма IS NOT NULL
            GROUP BY TO_CHAR(С.срок_оплаты, 'YYYY-MM')
            ORDER BY месяц DESC
            """)
            stats['avg_cost_by_month'] = cur.fetchall()

            # 7. Статусы заявлений о смене транспорта
            cur.execute("""
                SELECT 
                    CASE 
                        WHEN заказать_доставку = 'да' THEN 'С доставкой'
                        ELSE 'Без доставки'
                    END as тип_заявления,
                    COUNT(*) as количество,
                    COUNT(CASE WHEN требуется_изменение_грузополучателя = 'да' THEN 1 END) as с_изменением_получателя
                FROM "Заявление_о_смене_транспорта_или_п"
                GROUP BY заказать_доставку
            """)
            stats['transport_change_stats'] = cur.fetchall()

            # 8. Общая статистика
            cur.execute("""
                SELECT 
                    (SELECT COUNT(*) FROM "Заявка_на_грузоперевозку") as всего_заявок,
                    (SELECT COUNT(*) FROM "Договор") as всего_договоров,
                    (SELECT COUNT(*) FROM "Клиенты") as всего_клиентов,
                    (SELECT COALESCE(SUM(сумма), 0) FROM "Счет") as общая_сумма_счетов
            """)
            stats['total_counts'] = cur.fetchone()

            cur.close()
            conn.close()
            return stats

        except Exception as e:
            print(f"Ошибка при получении статистики: {e}")
            return {}

    def get_application_details_report(self):
        """Детальный отчет по заявкам (сложный запрос с несколькими JOIN)"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            query = """
            WITH application_stats AS (
                SELECT 
                    З.id_заявка_на_грузоперевозку,
                    Л.фио as клиент,
                    Д.номер as договор,
                    TO_CHAR(З.дата_подписания, 'DD.MM.YYYY') as дата,
                    З.статус,
                    COUNT(DISTINCT ПГ.id_груз) as количество_грузов,
                    COALESCE(SUM(ПГ.сумма), 0) as общая_сумма_груза
                FROM "Заявка_на_грузоперевозку" З
                LEFT JOIN "Договор" Д ON З.id_договор = Д.id_договор
                LEFT JOIN "Клиенты" К ON Д.id_договор = К.id_договор
                LEFT JOIN "Лица" Л ON К.id_лица = Л.id_лица
                LEFT JOIN "Перечень_груза" ПГ ON З.id_заявка_на_грузоперевозку = ПГ.id_заявка_на_грузоперевозку
                GROUP BY З.id_заявка_на_грузоперевозку, Л.фио, Д.номер, З.дата_подписания, З.статус
            )
            SELECT 
                *,
                CASE 
                    WHEN статус = 'В обработке' THEN '🟡'
                    WHEN статус = 'Завершена' THEN '🟢'
                    ELSE '⚪'
                END as индикатор
            FROM application_stats
            ORDER BY дата DESC
            LIMIT 10
            """

            cur.execute(query)
            report = cur.fetchall()

            cur.close()
            conn.close()
            return report

        except Exception as e:
            print(f"Ошибка при получении отчета: {e}")
            return []

    def add_transport_type(self, наименование):
        """Добавление нового типа транспорта"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()

            cur.execute("""
                INSERT INTO "Типы_транспортных_средств" (наименование)
                VALUES (%s)
            """, (наименование,))

            conn.commit()
            cur.close()
            conn.close()
            return True

        except Exception as e:
            print(f"Ошибка при добавлении типа транспорта: {e}")
            return False

    def get_transport_type_by_id(self, transport_id):
        """Получить тип транспорта по ID"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            cur.execute("""
                SELECT id_типы_транспортных_средств as id, наименование
                FROM "Типы_транспортных_средств"
                WHERE id_типы_транспортных_средств = %s
            """, (transport_id,))

            transport = cur.fetchone()
            cur.close()
            conn.close()
            return transport

        except Exception as e:
            print(f"Ошибка: {e}")
            return None

    def update_transport_type(self, transport_id, наименование):
        """Обновление типа транспорта"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()

            cur.execute("""
                UPDATE "Типы_транспортных_средств"
                SET наименование = %s
                WHERE id_типы_транспортных_средств = %s
            """, (наименование, transport_id))

            conn.commit()
            cur.close()
            conn.close()
            return True

        except Exception as e:
            print(f"Ошибка при обновлении: {e}")
            return False

    def delete_transport_types(self, transport_ids):
        """Удаление типов транспорта"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()

            placeholders = ','.join(['%s'] * len(transport_ids))
            cur.execute(f"""
                DELETE FROM "Типы_транспортных_средств"
                WHERE id_типы_транспортных_средств IN ({placeholders})
            """, transport_ids)

            conn.commit()
            cur.close()
            conn.close()
            return True

        except Exception as e:
            print(f"Ошибка при удалении: {e}")
            return False

    # ==================== АКТЫ ОКАЗАНИЯ УСЛУГ ====================

    def get_service_acts(self):
        """Получить список актов оказания услуг"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            query = """
            SELECT 
                А.id_акт_об_оказании_услуг as id,
                А.номер,
                TO_CHAR(А.дата, 'DD.MM.YYYY') as дата,
                Д.номер as договор
            FROM "Акт_об_оказании_услуг" А
            LEFT JOIN "Договор" Д ON А.id_договор = Д.id_договор
            ORDER BY А.дата DESC
            """

            cur.execute(query)
            acts = cur.fetchall()
            cur.close()
            conn.close()
            return acts

        except Exception as e:
            print(f"Ошибка при получении актов: {e}")
            return []

    def get_service_act_by_id(self, act_id):
        """Получить акт оказания услуг по ID"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            query = """
            SELECT 
                А.id_акт_об_оказании_услуг as id,
                А.номер,
                TO_CHAR(А.дата, 'DD.MM.YYYY') as дата,
                А.id_договор,
                Д.номер as договор_номер
            FROM "Акт_об_оказании_услуг" А
            LEFT JOIN "Договор" Д ON А.id_договор = Д.id_договор
            WHERE А.id_акт_об_оказании_услуг = %s
            """

            cur.execute(query, (act_id,))
            act = cur.fetchone()
            cur.close()
            conn.close()
            return act

        except Exception as e:
            print(f"Ошибка при получении акта: {e}")
            return None

    def add_service_act(self, номер, дата, id_договор):
        """Добавление акта оказания услуг"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()

            # Преобразуем дату
            try:
                if дата:
                    parts = дата.split('.')
                    if len(parts) == 3:
                        date_sql = f"{parts[2]}-{parts[1]}-{parts[0]}"
                    else:
                        date_sql = None
                else:
                    date_sql = None
            except:
                date_sql = None

            cur.execute("""
                INSERT INTO "Акт_об_оказании_услуг" (id_договор, номер, дата)
                VALUES (%s, %s, %s)
                RETURNING id_акт_об_оказании_услуг
            """, (id_договор, номер, date_sql))

            act_id = cur.fetchone()[0]
            conn.commit()
            cur.close()
            conn.close()
            return True

        except Exception as e:
            print(f"Ошибка при добавлении акта: {e}")
            return False

    def update_service_act(self, act_id, номер, дата):
        """Обновление акта оказания услуг"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()

            # Преобразуем дату
            try:
                if дата:
                    parts = дата.split('.')
                    if len(parts) == 3:
                        date_sql = f"{parts[2]}-{parts[1]}-{parts[0]}"
                    else:
                        date_sql = None
                else:
                    date_sql = None
            except:
                date_sql = None

            cur.execute("""
                UPDATE "Акт_об_оказании_услуг" 
                SET номер = %s, дата = %s
                WHERE id_акт_об_оказании_услуг = %s
            """, (номер, date_sql, act_id))

            conn.commit()
            cur.close()
            conn.close()
            return True

        except Exception as e:
            print(f"Ошибка при обновлении акта: {e}")
            return False

    # ==================== АКТЫ О ПОВРЕЖДЕНИИ ГРУЗА ====================

    def get_damage_acts(self):
        """Получить список актов о повреждении груза"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            query = """
            SELECT 
                А.id_акт_о_повреждении_груза as id,
                Д.номер as договор,
                А.описание_груза_по_факту,
                А.сумма_претензий,
                TO_CHAR(А.дата_составления, 'DD.MM.YYYY') as дата_составления,
                А.акт_экспертизы_составлен
            FROM "Акт_о_повреждении_груза" А
            LEFT JOIN "Договор" Д ON А.id_договор = Д.id_договор
            ORDER BY А.дата_составления DESC
            """

            cur.execute(query)
            acts = cur.fetchall()
            cur.close()
            conn.close()
            return acts

        except Exception as e:
            print(f"Ошибка при получении актов: {e}")
            return []

    def get_damage_act_by_id(self, act_id):
        """Получить полный акт о повреждении груза по ID"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            # Основная информация
            cur.execute("""
                SELECT 
                    А.id_акт_о_повреждении_груза as id,
                    А.id_договор,
                    Д.номер as договор_номер,
                    А.описание_груза_по_факту,
                    А.сведения,
                    А.описание,
                    А.причины,
                    А.акт_экспертизы_составлен,
                    А.сумма_претензий,
                    TO_CHAR(А.дата_составления, 'DD.MM.YYYY') as дата_составления
                FROM "Акт_о_повреждении_груза" А
                LEFT JOIN "Договор" Д ON А.id_договор = Д.id_договор
                WHERE А.id_акт_о_повреждении_груза = %s
            """, (act_id,))

            act = cur.fetchone()

            if act:
                # Получаем список материалов с id_типы_материалов
                cur.execute("""
                    SELECT 
                        М.id_материалы,
                        Т.наименование as тип_материала,
                        Т.id_типы_материалов,  -- ← ДОБАВИТЬ ЭТУ СТРОКУ
                        М.материал
                    FROM "Материалы" М
                    JOIN "Типы_материалов" Т ON М.id_типы_материалов = Т.id_типы_материалов
                    WHERE М.id_акт_о_повреждении_груза = %s
                """, (act_id,))

                act['материалы'] = cur.fetchall()

            cur.close()
            conn.close()
            return act

        except Exception as e:
            print(f"Ошибка при получении акта: {e}")
            return None

    def add_damage_act(self, data, материалы):
        """Добавление акта о повреждении груза"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()

            # Преобразуем дату
            try:
                if data.get('дата_составления'):
                    parts = data['дата_составления'].split('.')
                    if len(parts) == 3:
                        date_sql = f"{parts[2]}-{parts[1]}-{parts[0]}"
                    else:
                        date_sql = None
                else:
                    date_sql = None
            except:
                date_sql = None

            # Обработка суммы — убираем возможные проблемы с плавающей точкой
            сумма = data.get('сумма_претензий')
            if сумма:
                # Если пришло как строка с запятой, заменяем на точку
                if isinstance(сумма, str):
                    сумма = сумма.replace(',', '.')
                # Преобразуем в Decimal через строку для точности
                from decimal import Decimal
                сумма = Decimal(str(сумма))

            # Создаем акт
            cur.execute("""
                INSERT INTO "Акт_о_повреждении_груза" (
                    id_договор, описание_груза_по_факту, сведения, описание,
                    причины, акт_экспертизы_составлен, сумма_претензий, дата_составления
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id_акт_о_повреждении_груза
            """, (
                data.get('id_договор'),
                data.get('описание_груза_по_факту'),
                data.get('сведения'),
                data.get('описание'),
                data.get('причины'),
                data.get('акт_экспертизы_составлен'),
                сумма,
                date_sql
            ))

            act_id = cur.fetchone()[0]

            # Добавляем материалы
            for материал in материалы:
                cur.execute("""
                    INSERT INTO "Материалы" (id_типы_материалов, id_акт_о_повреждении_груза, материал)
                    VALUES (%s, %s, %s)
                """, (материал['тип_id'], act_id, материал['наименование']))

            conn.commit()
            cur.close()
            conn.close()
            return True

        except Exception as e:
            print(f"Ошибка при добавлении акта: {e}")
            if conn:
                conn.rollback()
            return False

    def get_material_types(self):
        """Получить типы материалов для выбора"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            cur.execute("SELECT id_типы_материалов, наименование FROM Типы_материалов ORDER BY наименование")
            types = cur.fetchall()
            cur.close()
            conn.close()
            return types

        except Exception as e:
            print(f"Ошибка при получении типов материалов: {e}")
            return []

    def update_damage_act(self, act_id, data, материалы):
        """Обновление акта о повреждении груза"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()

            # Преобразуем дату
            try:
                if data.get('дата_составления'):
                    parts = data['дата_составления'].split('.')
                    if len(parts) == 3:
                        date_sql = f"{parts[2]}-{parts[1]}-{parts[0]}"
                    else:
                        date_sql = None
                else:
                    date_sql = None
            except:
                date_sql = None

            # Обновляем акт
            cur.execute("""
                UPDATE "Акт_о_повреждении_груза" SET
                    id_договор = %s,
                    описание_груза_по_факту = %s,
                    сведения = %s,
                    описание = %s,
                    причины = %s,
                    акт_экспертизы_составлен = %s,
                    сумма_претензий = %s,
                    дата_составления = %s
                WHERE id_акт_о_повреждении_груза = %s
            """, (
                data.get('id_договор'),
                data.get('описание_груза_по_факту'),
                data.get('сведения'),
                data.get('описание'),
                data.get('причины'),
                data.get('акт_экспертизы_составлен'),
                data.get('сумма_претензий'),
                date_sql,
                act_id
            ))

            # Удаляем старые материалы
            cur.execute("""
                DELETE FROM "Материалы" 
                WHERE id_акт_о_повреждении_груза = %s
            """, (act_id,))

            # Добавляем новые материалы
            for материал in материалы:
                cur.execute("""
                    INSERT INTO "Материалы" (id_типы_материалов, id_акт_о_повреждении_груза, материал)
                    VALUES (%s, %s, %s)
                """, (материал['тип_id'], act_id, материал['наименование']))

            conn.commit()
            cur.close()
            conn.close()
            return True

        except Exception as e:
            print(f"Ошибка при обновлении акта: {e}")
            if conn:
                conn.rollback()
            return False

    def get_all_contracts_simple(self):
        """Получить все договоры для выбора (только id и номер)"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            cur.execute("""
                SELECT id_договор, номер
                FROM "Договор"
                ORDER BY номер
            """)

            contracts = cur.fetchall()
            cur.close()
            conn.close()
            return contracts

        except Exception as e:
            print(f"Ошибка при получении договоров: {e}")
            return []

    def get_paginated_data(self, base_query, count_query=None, params=None, page=1, per_page=7, order_by=None):
        """
        Универсальный метод для получения данных с пагинацией

        Параметры:
        - base_query: основной SQL запрос (без ORDER BY, LIMIT, OFFSET)
        - count_query: запрос для подсчета количества (если None, будет построен автоматически)
        - params: параметры для запросов
        - page: номер страницы
        - per_page: записей на странице
        - order_by: поле для сортировки (например "id DESC")
        """
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            # 1. Получаем общее количество записей
            if count_query:
                cur.execute(count_query, params or [])
            else:
                # Автоматически строим COUNT запрос
                clean_query = base_query
                # Убираем ORDER BY из count запроса (не нужен и может вызвать ошибку)
                import re
                clean_query = re.sub(r'ORDER BY.*$', '', clean_query, flags=re.IGNORECASE)
                count_query_sql = f"SELECT COUNT(*) as total FROM ({clean_query}) as subquery"
                cur.execute(count_query_sql, params or [])

            total = cur.fetchone()['total']

            # 2. Если нет записей, возвращаем пустой результат
            if total == 0:
                return {
                    'data': [],
                    'total': 0,
                    'page': page,
                    'per_page': per_page,
                    'total_pages': 0,
                    'has_prev': False,
                    'has_next': False
                }

            # 3. Получаем данные с пагинацией
            offset = (page - 1) * per_page

            # Добавляем ORDER BY если указан
            query_with_order = base_query
            if order_by:
                query_with_order += f" ORDER BY {order_by}"

            paginated_query = f"{query_with_order} LIMIT %s OFFSET %s"

            if params:
                paginated_params = list(params) + [per_page, offset]
            else:
                paginated_params = [per_page, offset]

            cur.execute(paginated_query, paginated_params)
            data = cur.fetchall()

            cur.close()
            conn.close()

            total_pages = (total + per_page - 1) // per_page

            return {
                'data': data,
                'total': total,
                'page': page,
                'per_page': per_page,
                'total_pages': total_pages,
                'has_prev': page > 1,
                'has_next': page < total_pages
            }

        except Exception as e:
            print(f"Ошибка при пагинации: {e}")
            import traceback
            traceback.print_exc()
            return {
                'data': [],
                'total': 0,
                'page': 1,
                'per_page': per_page,
                'total_pages': 0,
                'has_prev': False,
                'has_next': False
            }

    def get_staff_pag(self, page=1, per_page=7):
        """Получить сотрудников с пагинацией"""
        query = """
        SELECT 
            id_сотрудники as id,
            Лица.фио AS фио,
            Должности.наименование AS должность,
            Отдел.наименование AS отдел,
            TO_CHAR(Сотрудники.Дата_приема, 'DD.MM.YYYY') AS дата,
            Лица.номер_телефона,
            Лица.email
        FROM Сотрудники
        JOIN Лица ON Сотрудники.id_лица = Лица.id_лица
        JOIN Должности ON Сотрудники.id_должности = Должности.id_должности
        JOIN Отдел ON Должности.отдел = Отдел.id_отдел
        """
        return self.get_paginated_data(query, page=page, per_page=per_page, order_by="Сотрудники.id_сотрудники")

    def get_consultations_pag(self, page=1, per_page=7):
        """Получить список запросов на консультацию (обращений)"""
        query = """
        SELECT 
            Обращения.id_обращения as id,
            Лица.фио,
            Лица.номер_телефона,
            Обращения.статус
        FROM Обращения
        JOIN Лица ON Обращения.id_лица = Лица.id_лица
        ORDER BY 
            CASE WHEN Обращения.статус = 'новый' THEN 0 ELSE 1 END,
            Лица.фио ASC
        """

        return self.get_paginated_data(query, page=page, per_page=per_page)

    def get_applications_pag(self, page=1, per_page=7):
        """Получить список заявок на грузоперевозку"""
        query = """
        SELECT 
            З.id_заявка_на_грузоперевозку as id,
            Л.фио as клиент,
            Д.номер as договор,
            TO_CHAR(З.дата_подписания, 'DD.MM.YYYY') as дата_подписания,
            С.сумма,
            З.статус
        FROM "Заявка_на_грузоперевозку" З
        LEFT JOIN "Договор" Д ON З.id_договор = Д.id_договор
        LEFT JOIN "Счет" С ON Д.id_договор = С.id_договор
        LEFT JOIN "Клиенты" К ON Д.id_договор = К.id_договор
        LEFT JOIN "Лица" Л ON К.id_лица = Л.id_лица
        """

        return self.get_paginated_data(query, page=page, per_page=per_page, order_by="З.дата_подписания DESC")

    def get_damage_acts_pag(self, page=1, per_page=7):
        """Получить список актов о повреждении груза"""
        query = """
        SELECT 
            А.id_акт_о_повреждении_груза as id,
            Д.номер as договор,
            А.описание_груза_по_факту,
            А.сумма_претензий,
            TO_CHAR(А.дата_составления, 'DD.MM.YYYY') as дата_составления,
            А.акт_экспертизы_составлен
        FROM "Акт_о_повреждении_груза" А
        LEFT JOIN "Договор" Д ON А.id_договор = Д.id_договор
        """

        return self.get_paginated_data(query, page=page, per_page=per_page, order_by="А.дата_составления DESC")

    def get_service_acts_pag(self, page=1, per_page=7):
        """Получить список актов оказания услуг"""
        query = """
        SELECT 
            А.id_акт_об_оказании_услуг as id,
            А.номер,
            TO_CHAR(А.дата, 'DD.MM.YYYY') as дата,
            Д.номер as договор
        FROM "Акт_об_оказании_услуг" А
        LEFT JOIN "Договор" Д ON А.id_договор = Д.id_договор
        """

        return self.get_paginated_data(query, page=page, per_page=per_page, order_by="А.дата DESC")

    def get_checks_pag(self, page=1, per_page=7):
        """Получить список чеков с данными из связанных таблиц"""
        query = """
        SELECT 
            С.id_счет as id,
            Д.номер as номер_договора,
            К.фио as плательщик,
            С.сумма,
            TO_CHAR(С.срок_оплаты, 'DD.MM.YYYY') as срок_оплаты,
            Л_сотр.фио as ответственное_лицо
        FROM "Счет" С
        LEFT JOIN "Договор" Д ON С.id_договор = Д.id_договор
        LEFT JOIN "Клиенты" Кл ON Д.id_договор = Кл.id_договор
        LEFT JOIN "Лица" К ON Кл.id_лица = К.id_лица
        LEFT JOIN "Ответственные_лица" О ON О.id_счет = С.id_счет
        LEFT JOIN "Сотрудники" Сотр ON О.id_сотрудники = Сотр.id_сотрудники
        LEFT JOIN "Лица" Л_сотр ON Сотр.id_лица = Л_сотр.id_лица
        """

        return self.get_paginated_data(query, page=page, per_page=per_page, order_by="С.срок_оплаты ASC")

    def get_all_contracts_pag(self, page=1, per_page=7):
        """Получить все договоры всех клиентов для выбора"""
        query = """
        SELECT Д.id_договор, Д.номер, Д.дата, Л.фио as клиент
        FROM "Договор" Д
        JOIN Клиенты К ON Д.id_договор = К.id_договор
        JOIN Лица Л ON К.id_лица = Л.id_лица
        ORDER BY Л.фио, Д.номер
        """

        return self.get_paginated_data(query, page=page, per_page=per_page)

    def get_all_transport_types_pag(self, page=1, per_page=7):
        """Получить все типы транспортных средств"""
        query = """
        SELECT id_типы_транспортных_средств as id, наименование
        FROM "Типы_транспортных_средств"
        ORDER BY наименование
        """

        return self.get_paginated_data(query, page=page, per_page=per_page)

    def get_positions(self, page=1, per_page=7):
        """Получить список всех должностей с пагинацией"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            # Получаем общее количество
            cur.execute("SELECT COUNT(*) as total FROM Должности")
            total = cur.fetchone()['total']

            # Получаем данные с пагинацией
            offset = (page - 1) * per_page
            cur.execute("""
                SELECT 
                    Д.id_должности as id,
                    Д.наименование,
                    Отдел.наименование as отдел
                FROM Должности Д
                LEFT JOIN Отдел ON Д.отдел = Отдел.id_отдел
                ORDER BY Д.наименование
                LIMIT %s OFFSET %s
            """, (per_page, offset))

            positions = cur.fetchall()

            cur.close()
            conn.close()

            return {
                'data': positions,
                'total': total,
                'page': page,
                'per_page': per_page,
                'total_pages': (total + per_page - 1) // per_page,
                'has_prev': page > 1,
                'has_next': page < ((total + per_page - 1) // per_page)
            }

        except Exception as e:
            print(f"Ошибка при получении должностей: {e}")
            return {
                'data': [],
                'total': 0,
                'page': 1,
                'per_page': per_page,
                'total_pages': 0,
                'has_prev': False,
                'has_next': False
            }

    def get_all_positions(self):
        """Получить все должности без пагинации (для выпадающих списков)"""
        try:
            conn = self.get_connection()
            cur = conn.cursor(cursor_factory=RealDictCursor)

            cur.execute("""
                SELECT Д.id_должности, Д.наименование, Отдел.наименование as отдел
                FROM Должности Д
                LEFT JOIN Отдел ON Д.отдел = Отдел.id_отдел
                ORDER BY Д.наименование
            """)

            positions = cur.fetchall()
            cur.close()
            conn.close()
            return positions

        except Exception as e:
            print(f"Ошибка: {e}")
            return []

    def add_position(self, наименование, отдел_id):
        """Добавление новой должности"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()

            cur.execute("""
                INSERT INTO Должности (наименование, отдел)
                VALUES (%s, %s)
            """, (наименование, отдел_id))

            conn.commit()
            cur.close()
            conn.close()
            return True

        except Exception as e:
            print(f"Ошибка при добавлении должности: {e}")
            return False

    def update_position(self, position_id, наименование, отдел_id):
        """Обновление должности"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()

            cur.execute("""
                UPDATE Должности 
                SET наименование = %s, отдел = %s
                WHERE id_должности = %s
            """, (наименование, отдел_id, position_id))

            conn.commit()
            cur.close()
            conn.close()
            return True

        except Exception as e:
            print(f"Ошибка при обновлении должности: {e}")
            return False

    def delete_positions(self, position_ids):
        """Удаление должностей"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()

            placeholders = ','.join(['%s'] * len(position_ids))
            cur.execute(f"""
                DELETE FROM Должности 
                WHERE id_должности IN ({placeholders})
            """, position_ids)

            conn.commit()
            cur.close()
            conn.close()
            return True

        except Exception as e:
            print(f"Ошибка при удалении должностей: {e}")
            return False

# Для обратной совместимости оставляем функцию
def test_connection():
    db = Database()
    return db.test_connection()


if __name__ == "__main__":
    test_connection()