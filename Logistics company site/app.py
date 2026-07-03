from flask import *
from psycopg2.extras import RealDictCursor

from database import Database
from config import Config

app = Flask(__name__)
app.config['SECRET_KEY'] = Config.SECRET_KEY

# Инициализация базы данных
db = Database()


@app.route('/')
def index():
    return render_template('home.html', active_page='home')


@app.route('/staff')
def staff():
    # Получаем данные из БД
    # staff_data = db.get_staff()
    # staff_count = db.get_staff_count()

    # Получаем номер страницы из URL (по умолчанию 1)
    page = request.args.get('page', 1, type=int)
    per_page = 7  # количество записей на странице

    # Получаем данные с пагинацией
    paginated = db.get_staff_pag(page=page, per_page=per_page)

    # Преобразуем словари в списки для table.html
    rows = []
    for employee in paginated['data']:
        rows.append([
            employee['id'],
            employee['фио'],
            employee.get('должность', '—'),
            employee['отдел'],
            employee['дата'],
            employee['номер_телефона'],
            employee['email']
        ])

    return render_template('staff.html',
                           rows=rows,  # передаем rows
                           pagination=paginated,
                           search_placeholder='сотрудника',
                           info_text=f'Всего: {paginated["total"]}',
                           active_page='staff')


@app.route('/staff/add')
def add_staff():
    """Страница добавления сотрудника"""
    departments = db.get_departments()
    return render_template('forms/staff_form.html',  # ← Прямо используем staff_form.html
                         title='Добавить сотрудника',
                         button_text='Добавить',
                         form_action=url_for('save_staff'),
                        cancel_url=url_for('staff'),
                         departments=departments,
                         employee=None,  # Нет сотрудника
                         positions=[],   # Пустой список должностей
                         active_page='staff')


@app.route('/api/departments/<int:department_id>/positions')
def get_positions_api(department_id):
    """API для получения должностей по отделу"""
    positions = db.get_positions_by_department(department_id)

    # Преобразуем для JSON
    positions_list = [{'id': p['id_должности'], 'name': p['наименование']}
                      for p in positions]

    return jsonify(positions_list)


@app.route('/staff/save', methods=['POST'])
def save_staff():
    """Сохранение нового сотрудника"""
    try:
        # Получаем данные из формы
        фио = request.form.get('фио')
        номер_телефона = request.form.get('номер_телефона', '')
        email = request.form.get('email', '')
        паспорт_серия_номер = request.form.get('паспорт_серия_номер', '')
        паспорт_дата = request.form.get('паспорт_дата', '')
        паспорт_кем = request.form.get('паспорт_кем', '')
        id_отдел = request.form.get('id_отдел')
        id_должности = request.form.get('id_должности')

        # Валидация
        errors = []
        if not фио:
            errors.append("ФИО обязательно")
        if not номер_телефона:
            errors.append("Введите номер телефона")
        if not email:
            errors.append("Введите email")
        if not паспорт_серия_номер:
            errors.append("Серия и номер паспорта обязательны")
        if not паспорт_дата:
            errors.append("Дата выдачи паспорта обязательна")
        if not паспорт_кем:
            errors.append("Поле 'Кем выдан' обязательно")
        if not id_отдел:
            errors.append("Выберите отдел")
        if not id_должности:
            errors.append("Выберите должность")

        # Валидация формата даты
        if errors:
            return render_template('forms/staff_form.html',
                                   title='Добавить сотрудника',
                                   button_text='Добавить',
                                   form_action=url_for('save_staff'),
                                   cancel_url=url_for('staff'),
                                   departments=db.get_departments(),
                                   employee={
                                       'фио': фио,
                                       'номер_телефона': номер_телефона,
                                       'email': email,
                                       'паспорт_серия_номер': паспорт_серия_номер,
                                       'паспорт_дата': паспорт_дата,
                                       'паспорт_кем': паспорт_кем,
                                       'отдел_id': id_отдел,
                                       'id_должности': id_должности
                                   },
                                   positions=db.get_positions_by_department(id_отдел) if id_отдел else [],
                                   errors=errors,
                                   active_page='staff')

        # Сохраняем в БД
        success = db.add_staff(
            фио=фио,
            номер_телефона=номер_телефона,
            email=email,
            паспорт_серия_номер=паспорт_серия_номер,
            паспорт_дата=паспорт_дата,
            паспорт_кем=паспорт_кем,
            id_должности=id_должности
        )

        if success:
            flash('Сотрудник успешно добавлен!', 'success')
            return redirect(url_for('staff'))
        else:
            flash('Ошибка при сохранении сотрудника', 'error')
            return redirect(url_for('add_staff'))

    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'error')
        return redirect(url_for('add_staff'))


@app.route('/staff/edit/<int:staff_id>')
def edit_staff(staff_id):
    """Страница редактирования сотрудника"""
    employee = db.get_staff_by_id(staff_id)
    if not employee:
        flash('Сотрудник не найден', 'error')
        return redirect(url_for('staff'))

    departments = db.get_departments()
    positions = db.get_positions_by_department(employee['отдел_id'])

    return render_template('forms/staff_form.html',  # ← Прямо используем staff_form.html
                           title='Редактировать сотрудника',
                           button_text='Сохранить',
                           form_action=url_for('update_staff', staff_id=staff_id),
                           cancel_url=url_for('staff'),
                           departments=departments,
                           positions=positions,
                           employee=employee,
                           active_page='staff')


@app.route('/staff/update/<int:staff_id>', methods=['POST'])
def update_staff(staff_id):
    """Сохранение изменений сотрудника"""
    try:
        # Получаем данные из формы
        фио = request.form.get('фио')
        номер_телефона = request.form.get('номер_телефона', '')
        email = request.form.get('email', '')
        паспорт_серия_номер = request.form.get('паспорт_серия_номер', '')
        паспорт_дата = request.form.get('паспорт_дата', '')
        паспорт_кем = request.form.get('паспорт_кем', '')
        id_отдел = request.form.get('id_отдел')
        id_должности = request.form.get('id_должности')

        # Валидация (такая же как при добавлении)
        errors = []
        if not фио:
            errors.append("ФИО обязательно")
        if not номер_телефона:
            errors.append("Введите номер телефона")
        if not email:
            errors.append("Введите email")
        if not паспорт_серия_номер:
            errors.append("Серия и номер паспорта обязательны")
        if not паспорт_дата:
            errors.append("Дата выдачи паспорта обязательна")
        if not паспорт_кем:
            errors.append("Поле 'Кем выдан' обязательно")
        if not id_отдел:
            errors.append("Выберите отдел")
        if not id_должности:
            errors.append("Выберите должность")

        if errors:
            # Если ошибки, показываем форму снова
            employee = {
                'id': staff_id,
                'фио': фио,
                'номер_телефона': номер_телефона,
                'email': email,
                'паспорт_серия_номер': паспорт_серия_номер,
                'паспорт_дата': паспорт_дата,
                'паспорт_кем': паспорт_кем,
                'отдел_id': id_отдел,
                'id_должности': id_должности
            }
            departments = db.get_departments()
            positions = db.get_positions_by_department(id_отдел)
            return render_template('forms/staff_form.html',
                                   title='Редактировать сотрудника',
                                   button_text='Сохранить',
                                   form_action=url_for('update_staff', staff_id=staff_id),
                                   departments=departments,
                                   positions=positions,
                                   employee=employee,
                                   errors=errors,
                                   active_page='staff')

        # Обновляем в БД
        success = db.update_staff(
            staff_id=staff_id,
            фио=фио,
            номер_телефона=номер_телефона,
            email=email,
            паспорт_серия_номер=паспорт_серия_номер,
            паспорт_дата=паспорт_дата,
            паспорт_кем=паспорт_кем,
            id_должности=id_должности
        )

        if success:
            flash('Данные сотрудника обновлены!', 'success')
        else:
            flash('Ошибка при обновлении данных', 'error')

        return redirect(url_for('staff'))

    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'error')
        return redirect(url_for('staff'))


@app.route('/staff/delete', methods=['POST'])
def delete_staff():
    """Удаление сотрудников"""
    try:
        staff_ids = request.form.getlist('staff_ids')
        if staff_ids:
            staff_ids = [int(id) for id in staff_ids]
            db.delete_staff(staff_ids)
    except Exception as e:
        print(f"Ошибка: {e}")

    return redirect(url_for('staff'))


@app.route('/consultations')
def consultations():
    """Страница запросов на консультацию (история обращений)"""
    # consultations = db.get_consultations()

    # Получаем номер страницы из URL (по умолчанию 1)
    page = request.args.get('page', 1, type=int)
    per_page = 7  # количество записей на странице

    # Получаем данные с пагинацией
    paginated = db.get_consultations_pag(page=page, per_page=per_page)

    # Считаем новые для информации
    # new_count = len([c for c in consultations if c['статус'] == 'новый'])
    new_count = len([c for c in paginated['data'] if c['статус'] == 'новый'])

    # Преобразуем в списки для таблицы
    rows = []
    for consultation in paginated['data']:
        rows.append([
            consultation.get('id', '—'),
            consultation.get('фио', '—'),
            consultation.get('номер_телефона', '—'),
            consultation.get('статус', '—')
        ])

    return render_template('consultations.html',
                           rows=rows,  # ← передаем rows
                           pagination=paginated,
                           search_placeholder='запрос',
                           info_text=f'Всего: {paginated["total"]} | Новых: {new_count}',
                           active_page='customers')


@app.route('/consultations/edit/<int:consultation_id>')
def edit_consultation(consultation_id):
    """Страница редактирования запроса на консультацию"""
    consultation = db.get_consultation_by_id(consultation_id)
    if not consultation:
        flash('Запрос не найден', 'error')
        return redirect(url_for('consultations'))

    # Получаем статусы из БД
    available_statuses = db.get_client_statuses()

    return render_template('forms/consultation_form.html',
                           title='Редактирование запроса',
                           button_text='Сохранить изменения',
                           form_action=url_for('update_consultation', consultation_id=consultation_id),
                           cancel_url=url_for('consultations'),
                           consultation=consultation,
                           available_statuses=available_statuses,
                           active_page='customers')


@app.route('/consultations/update/<int:consultation_id>', methods=['POST'])
def update_consultation(consultation_id):
    """Сохранение изменений запроса"""
    try:
        status = request.form.get('статус')

        errors = []
        if not status:
            errors.append("Выберите статус")

        if errors:
            consultation = db.get_consultation_by_id(consultation_id)
            available_statuses = db.get_client_statuses()
            return render_template('forms/consultation_form.html',
                                   title='Редактирование запроса',
                                   button_text='Сохранить изменения',
                                   form_action=url_for('update_consultation', consultation_id=consultation_id),
                                   cancel_url=url_for('consultations'),
                                   consultation=consultation,
                                   available_statuses=available_statuses,
                                   errors=errors,
                                   active_page='customers')

        success = db.update_consultation(consultation_id, status)

        if success:
            flash('Статус запроса успешно обновлен!', 'success')
        else:
            flash('Ошибка при обновлении запроса', 'error')

        return redirect(url_for('consultations'))

    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'error')
        return redirect(url_for('consultations'))

@app.route('/applications')
def applications():
    # Получаем данные из БД
    page = request.args.get('page', 1, type=int)
    per_page = 7
    paginated = db.get_applications_pag(page=page, per_page=per_page)

    # Получаем данные из словаря paginated
    applications_data = paginated['data']

    in_progress_count = len([a for a in applications_data if a.get('статус') == 'В обработке'])
    rows = []
    for app in applications_data:
        rows.append([
            app.get('id', '—'),
            app.get('клиент', '—'),
            app.get('договор', '—'),
            app.get('дата_подписания', '—'),
            app.get('сумма', '—'),
            app.get('статус', '—')
        ])

    return render_template('applications.html',
                           rows=rows,
                           applications=applications_data,
                           pagination=paginated,
                           search_placeholder='заявку',
                           info_text=f'Всего: {len(applications_data)} | В обработке: {in_progress_count}',
                           active_page='applications')


@app.route('/applications/add')
def add_application():
    """Страница добавления новой заявки"""
    return render_template('forms/applications_form.html',
                           title='Новая заявка на грузоперевозку',
                           form_action=url_for('save_application'),
                           button_text='Создать заявку',
                           cancel_url=url_for('applications'),
                           active_page='applications',
                           contracts=[],  # Пустой список для новой заявки
                           show_contract_choice=False) # Скрываем выбор договора


@app.route('/applications/save', methods=['POST'])
def save_application():
    """Сохранение новой заявки"""
    try:
        фио = request.form.get('фио')
        номер_телефона = request.form.get('номер_телефона')
        договор = request.form.get('договор')
        дата = request.form.get('дата')
        статус = request.form.get('статус', 'В обработке')

        # Валидация
        errors = []
        if not фио:
            errors.append('Введите ФИО клиента')
        if not номер_телефона:
            errors.append('Введите номер телефона')
        if not договор:
            errors.append('Введите номер договора')
        if not дата:
            errors.append('Введите дату подписания')

        if errors:
            return render_template('forms/application_form.html',
                                   errors=errors,
                                   title='Новая заявка на грузоперевозку',
                                   form_action=url_for('save_application'),
                                   button_text='Создать заявку',
                                   cancel_url=url_for('applications'),
                                   active_page='applications')

        # Сохраняем в БД
        success = db.add_application(фио, номер_телефона, договор, дата, статус)

        if success:
            flash('Заявка успешно создана!', 'success')
            return redirect(url_for('applications'))
        else:
            flash('Ошибка при создании заявки', 'error')
            return redirect(url_for('add_application'))

    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'error')
        return redirect(url_for('add_application'))

@app.route('/applications/edit/<int:app_id>')
def edit_application(app_id):
    """Страница редактирования заявки"""
    # Получаем данные заявки
    application = db.get_application_by_id(app_id)

    if not application:
        flash('Заявка не найдена', 'error')
        return redirect(url_for('applications'))

    # Получаем договоры клиента для выбора
    contracts = db.get_client_contracts(application['клиент'], application['номер_телефона'])

    # Получаем список возможных статусов
    available_statuses = db.get_application_statuses()

    return render_template('forms/applications_form.html',
                           application=application,
                           available_statuses=available_statuses,
                           contracts=contracts,
                           show_contract_choice=True,  # Показываем выбор договора
                           title=f'Редактирование заявки №{application["id"]}',
                           form_action=url_for('update_application', app_id=app_id),
                           button_text='Сохранить',
                           cancel_url=url_for('applications'),
                           active_page='applications')


@app.route('/applications/update/<int:app_id>', methods=['POST'])
def update_application(app_id):
    """Обновление заявки (статус и договор)"""
    try:
        new_status = request.form.get('статус')
        selected_contract_id = request.form.get('id_договор')
        new_contract_number = request.form.get('договор')
        фио = request.form.get('фио')  # ← ДОБАВИТЬ
        телефон = request.form.get('номер_телефона')  # ← ДОБАВИТЬ

        if not new_status:
            flash('Выберите статус заявки', 'error')
            return redirect(url_for('edit_application', app_id=app_id))

        # Если выбран существующий договор
        if selected_contract_id:
            success = db.update_application_with_contract(app_id, new_status, selected_contract_id, фио, телефон)
        # Если указан новый договор
        elif new_contract_number:
            дата = request.form.get('дата')
            success = db.update_application_with_new_contract(app_id, new_status, new_contract_number, дата, фио, телефон)
        else:
            flash('Выберите договор или укажите новый', 'error')
            return redirect(url_for('edit_application', app_id=app_id))

        if success:
            flash('Заявка успешно обновлена!', 'success')
        else:
            flash('Ошибка при обновлении заявки', 'error')

        return redirect(url_for('applications'))

    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'error')
        return redirect(url_for('applications'))


@app.route('/checks')
def checks():
    """Страница чеков и платежей"""
    # checks_data = db.get_checks()
    page = request.args.get('page', 1, type=int)
    per_page = 7

    paginated = db.get_checks_pag(page=page, per_page=per_page)
    checks_data = paginated['data']

    # Преобразуем в список для таблицы
    rows = []
    for check in checks_data:
        rows.append([
            check.get('id', '—'),
            check.get('номер_договора', '—'),
            check.get('плательщик', '—'),
            check.get('сумма', '—'),
            check.get('срок_оплаты', '—'),
            check.get('ответственное_лицо', '—')
        ])

    return render_template('checks.html',
                           rows=rows,
                           checks=checks_data,
                           pagination=paginated,
                           search_placeholder='чек или договор',
                           info_text=f'Всего: {paginated["total"]}',
                           active_page='customers')


@app.route('/checks/add')
def add_check():
    """Страница добавления чека"""
    return render_template('forms/check_form.html',
                           title='Новый чек',
                           button_text='Создать чек',
                           form_action=url_for('save_check'),
                           cancel_url=url_for('checks'),
                           active_page='customers')


@app.route('/checks/save', methods=['POST'])
def save_check():
    """Сохранение нового чека"""
    try:
        договор_id = request.form.get('договор_id')
        сумма = request.form.get('сумма')
        срок_оплаты = request.form.get('срок_оплаты')

        errors = []
        if not договор_id:
            errors.append('Выберите договор')
        if not сумма:
            errors.append('Введите сумму')
        if not срок_оплаты:
            errors.append('Введите срок оплаты')

        if errors:
            return render_template('forms/check_form.html',
                                   errors=errors,
                                   title='Новый чек',
                                   button_text='Создать чек',
                                   form_action=url_for('save_check'),
                                   cancel_url=url_for('checks'),
                                   active_page='customers')

        success = db.add_check(договор_id, сумма, срок_оплаты)

        if success:
            flash('Чек успешно создан!', 'success')
        else:
            flash('Ошибка при создании чека', 'error')

        return redirect(url_for('checks'))

    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'error')
        return redirect(url_for('add_check'))


@app.route('/checks/edit/<int:check_id>')
def edit_check(check_id):
    """Страница редактирования чека"""
    check = db.get_check_by_id(check_id)

    if not check:
        flash('Чек не найден', 'error')
        return redirect(url_for('checks'))

    return render_template('forms/check_form.html',
                           check=check,
                           title=f'Редактирование чека №{check["id"]}',
                           button_text='Сохранить',
                           form_action=url_for('update_check', check_id=check_id),
                           cancel_url=url_for('checks'),
                           active_page='customers')


@app.route('/checks/update/<int:check_id>', methods=['POST'])
def update_check(check_id):
    """Обновление чека"""
    try:
        договор_id = request.form.get('договор_id')
        сумма = request.form.get('сумма')
        срок_оплаты = request.form.get('срок_оплаты')

        success = db.update_check(check_id, договор_id, сумма, срок_оплаты)

        if success:
            flash('Чек успешно обновлен!', 'success')
        else:
            flash('Ошибка при обновлении чека', 'error')

        return redirect(url_for('checks'))

    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'error')
        return redirect(url_for('checks'))


@app.route('/api/clients/<string:client_name>/contracts')
def get_client_contracts_by_name(client_name):
    """API для получения договоров клиента по ФИО"""
    # Используем существующий метод, но нужно его адаптировать для поиска по ФИО
    contracts = db.get_contracts_by_client_name(client_name)
    return jsonify(contracts)


@app.route('/contracts')
def contracts():
    """Страница договоров"""
    # contracts_data = db.get_all_contracts()  # ← используем существующий метод
    page = request.args.get('page', 1, type=int)
    per_page = 7

    paginated = db.get_all_contracts_pag(page=page, per_page=per_page)

    # Берем данные из ключа 'data'
    contracts_list = paginated['data']

    rows = []
    for contract in contracts_list:
        rows.append([
            contract.get('id_договор', '—'),
            contract.get('номер', '—'),
            contract.get('дата', '—'),
            contract.get('клиент', '—')
        ])

    return render_template('contracts.html',
                           rows=rows,
                           contracts=contracts_list,
                           pagination = paginated,
                           search_placeholder='договор',
                           info_text=f'Всего: {paginated["total"]}',
                           active_page='customers')


@app.route('/contracts/<int:contract_id>/detail')
def contract_detail(contract_id):
    """Детальная страница договора"""
    contract = db.get_contract_by_id(contract_id)

    if not contract:
        flash('Договор не найден', 'error')
        return redirect(url_for('contracts'))

    return render_template('contract_detail.html',
                           contract=contract,
                           active_page='customers')


@app.route('/contracts/edit/<int:contract_id>')
def edit_contract(contract_id):
    """Страница редактирования договора"""
    contract = db.get_contract_by_id(contract_id)

    if not contract:
        flash('Договор не найден', 'error')
        return redirect(url_for('contracts'))

    # Убираем clients — они не нужны
    return render_template('forms/contract_form.html',
                           contract=contract,
                           title=f'Редактирование договора №{contract["номер"]}',
                           button_text='Сохранить изменения',
                           form_action=url_for('update_contract', contract_id=contract_id),
                           cancel_url=url_for('contract_detail', contract_id=contract_id),
                           active_page='customers')


@app.route('/contracts/update/<int:contract_id>', methods=['POST'])
def update_contract(contract_id):
    """Сохранение изменений договора"""
    try:
        # Получаем существующий договор, чтобы взять неизменяемые поля
        # existing_contract = db.get_contract_by_id(contract_id)

        data = {
            # 'номер': existing_contract['номер'],  # берем из существующего
            # 'дата': existing_contract['дата'],    # берем из существующего
            # 'id_компания': existing_contract['id_компания'],  # берем из существующего
            'номер': request.form.get('номер'),
            'дата': request.form.get('дата'),
            # 'id_компания': request.form.get('id_компания'),
            'дата_подписания': request.form.get('дата_подписания'),
            'пункт_8_1': request.form.get('пункт_8_1'),
            'пункт_2_1_10': request.form.get('пункт_2_1_10'),
            'пункт_2_1_11': request.form.get('пункт_2_1_11'),
            'пункт_2_5_2': request.form.get('пункт_2_5_2'),
            'пункт_3_2': request.form.get('пункт_3_2'),
            'пункт_3_4': request.form.get('пункт_3_4'),
            'пункт_3_5': request.form.get('пункт_3_5'),
            'пункт_3_9': request.form.get('пункт_3_9'),
            'пункт_4_2': request.form.get('пункт_4_2'),
            'пункт_4_4': request.form.get('пункт_4_4'),
            'пункт_5_3_пеня': request.form.get('пункт_5_3_пеня'),
            'пункт_5_3_не_более': request.form.get('пункт_5_3_не_более'),
            'пункт_5_4_пеня': request.form.get('пункт_5_4_пеня'),
            'пункт_5_4_не_более': request.form.get('пункт_5_4_не_более')
        }

        success = db.update_contract(contract_id, data)

        if success:
            flash('Договор успешно обновлен!', 'success')
        else:
            flash('Ошибка при обновлении договора', 'error')

        return redirect(url_for('contract_detail', contract_id=contract_id))

    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'error')
        return redirect(url_for('edit_contract', contract_id=contract_id))


@app.route('/contracts/add')
def add_contract():
    """Страница добавления нового договора"""
    return render_template('forms/contract_form.html',
                           contract=None,
                           title='Новый договор',
                           button_text='Создать договор',
                           form_action=url_for('save_contract'),
                           cancel_url=url_for('contracts'),
                           active_page='customers')


@app.route('/contracts/save', methods=['POST'])
def save_contract():
    """Сохранение нового договора"""
    try:
        фио = request.form.get('фио')
        номер_телефона = request.form.get('номер_телефона')

        данные_договора = {
            'номер': request.form.get('номер'),
            'дата': request.form.get('дата'),
            'пункт_2_1_10': request.form.get('пункт_2_1_10'),
            'пункт_2_1_11': request.form.get('пункт_2_1_11'),
            'пункт_2_5_2': request.form.get('пункт_2_5_2'),
            'пункт_3_2': request.form.get('пункт_3_2'),
            'пункт_3_4': request.form.get('пункт_3_4'),
            'пункт_3_5': request.form.get('пункт_3_5'),
            'пункт_3_9': request.form.get('пункт_3_9'),
            'пункт_4_2': request.form.get('пункт_4_2'),
            'пункт_4_4': request.form.get('пункт_4_4'),
            'пункт_5_3_пеня': request.form.get('пункт_5_3_пеня'),
            'пункт_5_3_не_более': request.form.get('пункт_5_3_не_более'),
            'пункт_5_4_пеня': request.form.get('пункт_5_4_пеня'),
            'пункт_5_4_не_более': request.form.get('пункт_5_4_не_более'),
            'пункт_8_1': request.form.get('пункт_8_1'),
            'дата_подписания': request.form.get('дата_подписания')
        }

        # Валидация
        errors = []
        if not фио:
            errors.append('Введите ФИО клиента')
        if not номер_телефона:
            errors.append('Введите номер телефона')
        if not данные_договора.get('номер'):
            errors.append('Введите номер договора')
        if not данные_договора.get('дата'):
            errors.append('Введите дату договора')

        if errors:
            return render_template('forms/contract_form.html',
                                   errors=errors,
                                   title='Новый договор',
                                   button_text='Создать договор',
                                   form_action=url_for('save_contract'),
                                   cancel_url=url_for('contracts'),
                                   active_page='customers')

        success = db.add_contract(фио, номер_телефона, данные_договора)

        if success:
            flash('Договор успешно создан!', 'success')
            return redirect(url_for('contracts'))
        else:
            flash('Ошибка при создании договора', 'error')
            return redirect(url_for('add_contract'))

    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'error')
        return redirect(url_for('add_contract'))


@app.route('/applications/<int:app_id>/detail')
def application_detail(app_id):
    """Детальная страница заявки"""
    data = db.get_application_details(app_id)

    if not data or not data['application']:
        flash('Заявка не найдена', 'error')
        return redirect(url_for('applications'))

    return render_template('application_detail.html',
                           application=data['application'],
                           goods=data['goods'],
                           conditions=data['conditions'],
                           vehicles=data['vehicles'],
                           addresses=data['addresses'],
                           active_page='applications')


@app.route('/applications/add_full')
def add_application_full():
    """Страница добавления новой заявки со всеми деталями"""
    available_statuses = db.get_application_statuses()
    return render_template('forms/application_full_form.html',
                           title='Новая заявка',
                           button_text='Создать заявку',
                           form_action=url_for('save_application_full'),
                           cancel_url=url_for('applications'),
                           available_statuses=available_statuses,
                           active_page='applications')


@app.route('/applications/edit_full/<int:app_id>')
def edit_application_full(app_id):
    """Страница редактирования заявки со всеми деталями"""
    data = db.get_application_details(app_id)

    if not data or not data['application']:
        flash('Заявка не найдена', 'error')
        return redirect(url_for('applications'))

    available_statuses = db.get_application_statuses()
    transport_types = db.get_all_transport_types()

    # Получаем значения из ENUM
    loading_options = db.get_enum_values('осуществляется_кем')

    # Разделяем адреса из data['addresses']
    address_from = None
    address_to = None
    for addr in data.get('addresses', []):
        addr_dict = {
            'region': addr.get('регион'),
            'settlement': addr.get('населенный_пункт'),
            'street': addr.get('улица'),
            'detail': addr.get('уточнение_адреса')
        }
        if addr.get('наименование') == 'отправления':
            address_from = addr_dict
        elif addr.get('наименование') == 'назначения':
            address_to = addr_dict

    return render_template('forms/application_full_form.html',
                           application=data['application'],
                           goods=data['goods'],
                           conditions=data['conditions'],
                           vehicles=data['vehicles'],
                           address_from=address_from,
                           address_to=address_to,
                           available_statuses=available_statuses,
                           transport_types=transport_types,
                           loading_options=loading_options,  # ← передаем в шаблон
                           title=f'Редактирование заявки №{data["application"]["id"]}',
                           button_text='Сохранить',
                           form_action=url_for('save_application_full'),
                           cancel_url=url_for('application_detail', app_id=app_id),
                           active_page='applications')


@app.route('/applications/save_full', methods=['POST'])
def save_application_full():
    """Сохранение заявки со всеми деталями"""
    try:
        # Получаем данные из формы напрямую
        data = {
            'application_id': request.form.get('application_id'),
            'фио': request.form.get('фио'),
            'номер_телефона': request.form.get('номер_телефона'),
            'договор': request.form.get('договор'),
            'дата': request.form.get('дата'),
            'статус': request.form.get('статус'),
            'дата_погрузки': request.form.get('дата_погрузки'),
            'время_подачи_транспорта': request.form.get('время_подачи_транспорта'),
            'погрузка_с': request.form.get('погрузка_с'),
            'погрузка_по': request.form.get('погрузка_по'),
            'погрузка_осуществляется': request.form.get('погрузка_осуществляется'),
            'перевозка_с': request.form.get('перевозка_с'),
            'перевозка_по': request.form.get('перевозка_по'),
            'разгрузка_с': request.form.get('разгрузка_с'),
            'разгрузка_по': request.form.get('разгрузка_по'),
            'разгрузка_осуществляется': request.form.get('разгрузка_осуществляется'),
            'срок_согласования': request.form.get('срок_согласования'),
            'особые_условия': request.form.get('особые_условия'),
            'goods_name': request.form.getlist('goods_name[]'),
            'goods_characteristics': request.form.getlist('goods_characteristics[]'),
            'goods_unit': request.form.getlist('goods_unit[]'),
            'goods_properties': request.form.getlist('goods_properties[]'),
            'goods_price': request.form.getlist('goods_price[]'),
            'goods_quantity': request.form.getlist('goods_quantity[]'),
            'goods_weight': request.form.getlist('goods_weight[]'),
            'goods_sum': request.form.getlist('goods_sum[]'),
            'transport_data': request.form.get('transport_data'),
            # Адреса отправления
            'from_region': request.form.get('from_region'),
            'from_settlement': request.form.get('from_settlement'),
            'from_street': request.form.get('from_street'),
            'from_detail': request.form.get('from_detail'),
            # Адреса назначения
            'to_region': request.form.get('to_region'),
            'to_settlement': request.form.get('to_settlement'),
            'to_street': request.form.get('to_street'),
            'to_detail': request.form.get('to_detail')
        }

        # Вызов метода сохранения
        success = db.save_application_full(data)
        app_id = data.get('application_id')

        if success:
            flash('Заявка успешно сохранена!', 'success')
            if app_id:
                return redirect(url_for('application_detail', app_id=app_id))
            else:
                return redirect(url_for('applications'))
        else:
            flash('Ошибка при сохранении заявки', 'error')
            # Возвращаемся на страницу редактирования
            app_id = data.get('application_id')
            if app_id:
                return redirect(url_for('edit_application_full', app_id=app_id))
            else:
                return redirect(url_for('add_application_full'))

    except Exception as e:
        print(f"Ошибка: {e}")
        flash(f'Ошибка: {str(e)}', 'error')
        app_id = request.form.get('application_id')
        if app_id:
            return redirect(url_for('edit_application_full', app_id=app_id))
        else:
            return redirect(url_for('add_application_full'))


@app.route('/transport-change')
def transport_change_requests():
    """Страница заявлений о смене транспорта/пункта получения"""
    requests_data = db.get_transport_change_requests()

    rows = []
    for req in requests_data:
        rows.append([
            req.get('id', '—'),
            req.get('договор', '—'),
            req.get('id_заявки', '—'),
            req.get('новый_транспорт', '—'),
            req.get('смена_получателя', '—'),
            req.get('новый_адрес', '—'),
            req.get('доставка', '—'),
            req.get('адрес_доставки', '—'),
            req.get('дата', '—')
        ])

    return render_template('transport_change_requests.html',
                           rows=rows,
                           requests=requests_data,
                           search_placeholder='заявление',
                           info_text=f'Всего: {len(requests_data)}',
                           active_page='customers')


@app.route('/transport-change/add')
def add_transport_change():
    """Страница добавления заявления"""
    transport_types = db.get_all_transport_types()

    return render_template('forms/transport_change_form.html',
                           title='Новое заявление о смене транспорта',
                           button_text='Создать заявление',
                           form_action=url_for('save_transport_change'),
                           cancel_url=url_for('transport_change_requests'),
                           transport_types=transport_types,
                           active_page='transport_change')


@app.route('/transport-change/save', methods=['POST'])
def save_transport_change():
    """Сохранение нового заявления"""
    try:
        data = {
            'номер_договора': request.form.get('номер_договора'),
            'номер_заявки': request.form.get('номер_заявки'),
            'id_транспорта': request.form.get('id_транспорта'),
            'требуется_изменение_грузополучателя': request.form.get('требуется_изменение_грузополучателя'),
            'требуется_изменение_адреса': request.form.get('требуется_изменение_адреса'),  # ← добавить!
            'заказать_доставку': request.form.get('заказать_доставку'),
            'дата': request.form.get('дата'),
            # Адрес доставки
            'регион_доставки': request.form.get('регион_доставки'),
            'населенный_пункт_доставки': request.form.get('населенный_пункт_доставки'),
            'улица_доставки': request.form.get('улица_доставки'),
            'уточнение_адреса_доставки': request.form.get('уточнение_адреса_доставки'),
            # Адрес получения (новый адрес пункта получения)
            'регион_получения': request.form.get('регион_получения'),
            'населенный_пункт_получения': request.form.get('населенный_пункт_получения'),
            'улица_получения': request.form.get('улица_получения'),
            'уточнение_адреса_получения': request.form.get('уточнение_адреса_получения')
        }

        success = db.add_transport_change(data)

        if success:
            flash('Заявление успешно создано!', 'success')
        else:
            flash('Ошибка при создании заявления', 'error')

        return redirect(url_for('transport_change_requests'))

    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'error')
        return redirect(url_for('add_transport_change'))

@app.route('/transport-change/edit/<int:request_id>')
def edit_transport_change(request_id):
    """Страница редактирования заявления"""
    request_data = db.get_transport_change_by_id(request_id)

    if not request_data:
        flash('Заявление не найдено', 'error')
        return redirect(url_for('transport_change_requests'))

    transport_types = db.get_all_transport_types()

    return render_template('forms/transport_change_form.html',
                           request=request_data,
                           transport_types=transport_types,
                           title=f'Редактирование заявления №{request_data["id"]}',
                           button_text='Сохранить изменения',
                           form_action=url_for('update_transport_change', request_id=request_id),
                           cancel_url=url_for('transport_change_requests'),
                           active_page='transport_change')


@app.route('/transport-change/update/<int:request_id>', methods=['POST'])
def update_transport_change(request_id):
    """Обновление заявления"""
    try:
        # Получаем существующее заявление
        existing = db.get_transport_change_by_id(request_id)

        if not existing:
            flash('Заявление не найдено', 'error')
            return redirect(url_for('edit_transport_change', request_id=request_id))

        # Получаем данные из формы
        номер_договора = request.form.get('номер_договора')
        if номер_договора:
            договор = db.get_contract_by_number(номер_договора)
            if not договор:
                flash(f'Договор с номером {номер_договора} не найден', 'error')
                return redirect(url_for('edit_transport_change', request_id=request_id))
            id_договор = договор['id_договор']
        else:
            id_договор = existing.get('id_договор')

        data = {
            'id_договор': id_договор,
            'номер_заявки': request.form.get('номер_заявки'),
            'id_транспорта': request.form.get('id_транспорта'),
            'требуется_изменение_грузополучателя': request.form.get('требуется_изменение_грузополучателя'),
            'требуется_изменение_адреса': request.form.get('требуется_изменение_адреса'),
            'заказать_доставку': request.form.get('заказать_доставку'),
            'дата': request.form.get('дата'),
            # Адрес доставки
            'регион_доставки': request.form.get('регион_доставки'),
            'населенный_пункт_доставки': request.form.get('населенный_пункт_доставки'),
            'улица_доставки': request.form.get('улица_доставки'),
            'уточнение_адреса_доставки': request.form.get('уточнение_адреса_доставки'),
            # Адрес получения
            'регион_получения': request.form.get('регион_получения'),
            'населенный_пункт_получения': request.form.get('населенный_пункт_получения'),
            'улица_получения': request.form.get('улица_получения'),
            'уточнение_адреса_получения': request.form.get('уточнение_адреса_получения')
        }

        success = db.update_transport_change(request_id, data)

        if success:
            flash('Заявление успешно обновлено!', 'success')
        else:
            flash('Ошибка при обновлении заявления', 'error')

        return redirect(url_for('transport_change_requests'))

    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'error')
        return redirect(url_for('edit_transport_change', request_id=request_id))


@app.route('/dashboard')
def dashboard():
    """Страница дашборда со статистикой"""
    stats = db.get_dashboard_stats()
    report = db.get_application_details_report()

    return render_template('dashboard.html',
                           stats=stats,
                           report=report,
                           active_page='documents')


@app.route('/transport')
def transport():
    """Страница справочника транспортных средств"""
    page = request.args.get('page', 1, type=int)
    per_page = 7
    paginated = db.get_all_transport_types_pag(page=page, per_page=per_page)

    # Берем данные из ключа 'data' — это список
    vehicles_list = paginated['data']

    # Преобразуем в список для таблицы
    rows = []
    for vehicle in vehicles_list:
        rows.append([
            vehicle.get('id', '—'),
            vehicle.get('наименование', '—')
        ])

    return render_template('transport.html',
                           rows=rows,
                           vehicles=vehicles_list,
                           pagination=paginated,
                           search_placeholder='тип транспорта',
                           info_text=f'Всего: {paginated["total"]}',
                           active_page='transport')


@app.route('/transport/add')
def add_transport():
    """Страница добавления типа транспорта"""
    return render_template('forms/transport_form.html',
                           title='Добавить тип транспорта',
                           button_text='Создать',
                           form_action=url_for('save_transport'),
                           cancel_url=url_for('transport'),
                           active_page='transport')


@app.route('/transport/save', methods=['POST'])
def save_transport():
    """Сохранение нового типа транспорта"""
    try:
        наименование = request.form.get('наименование')

        errors = []
        if not наименование:
            errors.append('Введите наименование типа транспорта')

        if errors:
            return render_template('forms/transport_form.html',
                                   errors=errors,
                                   title='Добавить тип транспорта',
                                   button_text='Создать',
                                   form_action=url_for('save_transport'),
                                   cancel_url=url_for('transport'),
                                   active_page='transport')

        success = db.add_transport_type(наименование)

        if success:
            flash('Тип транспорта успешно добавлен!', 'success')
        else:
            flash('Ошибка при добавлении', 'error')

        return redirect(url_for('transport'))

    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'error')
        return redirect(url_for('add_transport'))


@app.route('/transport/edit/<int:transport_id>')
def edit_transport(transport_id):
    """Страница редактирования типа транспорта"""
    transport = db.get_transport_type_by_id(transport_id)

    if not transport:
        flash('Тип транспорта не найден', 'error')
        return redirect(url_for('transport'))

    return render_template('forms/transport_form.html',
                           transport=transport,
                           title='Редактировать тип транспорта',
                           button_text='Сохранить',
                           form_action=url_for('update_transport', transport_id=transport_id),
                           cancel_url=url_for('transport'),
                           active_page='transport')


@app.route('/transport/update/<int:transport_id>', methods=['POST'])
def update_transport(transport_id):
    """Обновление типа транспорта"""
    try:
        наименование = request.form.get('наименование')

        success = db.update_transport_type(transport_id, наименование)

        if success:
            flash('Тип транспорта обновлен!', 'success')
        else:
            flash('Ошибка при обновлении', 'error')

        return redirect(url_for('transport'))

    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'error')
        return redirect(url_for('transport'))


@app.route('/transport/delete', methods=['POST'])
def delete_transport():
    """Удаление типов транспорта"""
    try:
        transport_ids = request.form.getlist('transport_ids')
        if transport_ids:
            transport_ids = [int(id) for id in transport_ids]
            db.delete_transport_types(transport_ids)
            flash(f'Удалено {len(transport_ids)} типов', 'success')
    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'error')

    return redirect(url_for('transport'))


@app.route('/acts')
def acts():
    """Страница актов (оба типа)"""
    # service_acts = db.get_service_acts()
    # damage_acts = db.get_damage_acts()

    page = request.args.get('page', 1, type=int)
    per_page = 7

    paginated_service_acts = db.get_service_acts_pag(page=page, per_page=per_page)
    paginated_damage_acts = db.get_damage_acts_pag(page=page, per_page=per_page)

    # Преобразуем в списки для таблицы
    service_rows = []
    for act in paginated_service_acts['data']:
        service_rows.append([
            act.get('id', '—'),
            act.get('номер', '—'),
            act.get('дата', '—'),
            act.get('договор', '—')
        ])

    damage_rows = []
    for act in paginated_damage_acts['data']:
        damage_rows.append([
            act.get('id', '—'),
            act.get('договор', '—'),
            act.get('описание_груза_по_факту', '—'),
            act.get('сумма_претензий', '—'),
            act.get('дата_составления', '—')
        ])

    return render_template('acts.html',
                           service_acts=service_rows,
                           damage_acts=damage_rows,
                           paginated_service_acts = paginated_service_acts,
                           paginated_damage_acts = paginated_damage_acts,
                           search_placeholder='акт',
                           info_text='Акты',
                           active_page='customers')

@app.route('/acts/service/add')
def add_service_act():
    """Страница добавления акта оказания услуг"""
    contracts = db.get_all_contracts_simple()

    return render_template('forms/service_act_form.html',
                         contracts=contracts,
                         title='Новый акт оказания услуг',
                         button_text='Создать акт',
                         form_action=url_for('save_service_act'),
                         cancel_url=url_for('acts'),
                         active_page='acts')

@app.route('/acts/damage/<int:act_id>/detail')
def damage_act_detail(act_id):
    """Детальная страница акта о повреждении груза"""
    act = db.get_damage_act_by_id(act_id)

    if not act:
        flash('Акт не найден', 'error')
        return redirect(url_for('acts'))

    return render_template('act_damage_detail.html',
                           act=act,
                           active_page='clients')


@app.route('/api/contracts/by-number/<string:contract_number>')
def get_contract_by_number_api(contract_number):
    """API для проверки существования договора по номеру"""
    contract = db.get_contract_by_number(contract_number)

    if contract:
        return jsonify({'exists': True, 'id': contract['id_договор']})
    else:
        return jsonify({'exists': False})


@app.route('/acts/service/save', methods=['POST'])
def save_service_act():
    """Сохранение нового акта оказания услуг"""
    try:
        номер = request.form.get('номер')
        дата = request.form.get('дата')
        id_договор = request.form.get('id_договор')

        errors = []
        if not номер:
            errors.append('Введите номер акта')
        if not дата:
            errors.append('Введите дату акта')
        if not id_договор:
            errors.append('Договор не найден')

        if errors:
            return render_template('forms/service_act_form.html',
                                   errors=errors,
                                   title='Новый акт оказания услуг',
                                   button_text='Создать акт',
                                   form_action=url_for('save_service_act'),
                                   cancel_url=url_for('acts'),
                                   active_page='acts')

        success = db.add_service_act(номер, дата, id_договор)

        if success:
            flash('Акт успешно создан!', 'success')
        else:
            flash('Ошибка при создании акта', 'error')

        return redirect(url_for('acts'))

    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'error')
        return redirect(url_for('add_service_act'))


@app.route('/acts/service/edit/<int:act_id>')
def edit_service_act(act_id):
    """Страница редактирования акта оказания услуг"""
    act = db.get_service_act_by_id(act_id)

    if not act:
        flash('Акт не найден', 'error')
        return redirect(url_for('acts'))

    contracts = db.get_all_contracts_simple()

    return render_template('forms/service_act_form.html',
                           act=act,
                           contracts=contracts,
                           title=f'Редактирование акта №{act["номер"]}',
                           button_text='Сохранить изменения',
                           form_action=url_for('update_service_act', act_id=act_id),
                           cancel_url=url_for('acts'),
                           active_page='acts')


@app.route('/acts/service/update/<int:act_id>', methods=['POST'])
def update_service_act(act_id):
    """Обновление акта оказания услуг"""
    try:
        номер = request.form.get('номер')
        дата = request.form.get('дата')

        success = db.update_service_act(act_id, номер, дата)

        if success:
            flash('Акт успешно обновлен!', 'success')
        else:
            flash('Ошибка при обновлении акта', 'error')

        return redirect(url_for('acts'))

    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'error')
        return redirect(url_for('edit_service_act', act_id=act_id))


# ==================== АКТЫ О ПОВРЕЖДЕНИИ ГРУЗА ====================

@app.route('/acts/damage/add')
def add_damage_act():
    """Страница добавления акта о повреждении груза"""
    contracts = db.get_all_contracts_simple()
    material_types = db.get_material_types()

    return render_template('forms/damage_act_form.html',
                           contracts=contracts,
                           material_types=material_types,
                           title='Новый акт о повреждении груза',
                           button_text='Создать акт',
                           form_action=url_for('save_damage_act'),
                           cancel_url=url_for('acts'),
                           active_page='acts')


@app.route('/acts/damage/save', methods=['POST'])
def save_damage_act():
    """Сохранение нового акта о повреждении груза"""
    try:
        data = {
            'id_договор': request.form.get('id_договор'),
            'дата_составления': request.form.get('дата_составления'),
            'описание_груза_по_факту': request.form.get('описание_груза_по_факту'),
            'сведения': request.form.get('сведения'),
            'описание': request.form.get('описание'),
            'причины': request.form.get('причины'),
            'акт_экспертизы_составлен': request.form.get('акт_экспертизы_составлен'),
            'сумма_претензий': request.form.get('сумма_претензий')
        }

        # Собираем материалы
        material_types = request.form.getlist('material_type[]')
        material_names = request.form.getlist('material_name[]')

        материалы = []
        for i in range(len(material_types)):
            if material_types[i] and material_names[i]:
                материалы.append({
                    'тип_id': material_types[i],
                    'наименование': material_names[i]
                })

        errors = []
        if not data['id_договор']:
            errors.append('Выберите договор')
        if not data['дата_составления']:
            errors.append('Введите дату составления')

        if errors:
            contracts = db.get_all_contracts_simple()
            material_types_list = db.get_material_types()
            return render_template('forms/damage_act_form.html',
                                   errors=errors,
                                   contracts=contracts,
                                   material_types=material_types_list,
                                   title='Новый акт о повреждении груза',
                                   button_text='Создать акт',
                                   form_action=url_for('save_damage_act'),
                                   cancel_url=url_for('acts'),
                                   active_page='acts')

        success = db.add_damage_act(data, материалы)

        if success:
            flash('Акт о повреждении груза успешно создан!', 'success')
        else:
            flash('Ошибка при создании акта', 'error')

        return redirect(url_for('acts'))

    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'error')
        return redirect(url_for('add_damage_act'))


@app.route('/acts/damage/edit/<int:act_id>')
def edit_damage_act(act_id):
    """Страница редактирования акта о повреждении груза"""
    act = db.get_damage_act_by_id(act_id)

    if not act:
        flash('Акт не найден', 'error')
        return redirect(url_for('acts'))

    contracts = db.get_all_contracts_simple()
    material_types = db.get_material_types()

    return render_template('forms/damage_act_form.html',
                           act=act,
                           contracts=contracts,
                           material_types=material_types,
                           title=f'Редактирование акта о повреждении груза №{act["id"]}',
                           button_text='Сохранить изменения',
                           form_action=url_for('update_damage_act', act_id=act_id),
                           cancel_url=url_for('acts'),
                           active_page='acts')


@app.route('/acts/damage/update/<int:act_id>', methods=['POST'])
def update_damage_act(act_id):
    """Обновление акта о повреждении груза"""
    try:
        data = {
            'id_договор': request.form.get('id_договор'),
            'дата_составления': request.form.get('дата_составления'),
            'описание_груза_по_факту': request.form.get('описание_груза_по_факту'),
            'сведения': request.form.get('сведения'),
            'описание': request.form.get('описание'),
            'причины': request.form.get('причины'),
            'акт_экспертизы_составлен': request.form.get('акт_экспертизы_составлен'),
            'сумма_претензий': request.form.get('сумма_претензий')
        }

        # Собираем материалы
        material_types = request.form.getlist('material_type[]')
        material_names = request.form.getlist('material_name[]')

        материалы = []
        for i in range(len(material_types)):
            if material_types[i] and material_names[i]:
                материалы.append({
                    'тип_id': material_types[i],
                    'наименование': material_names[i]
                })

        success = db.update_damage_act(act_id, data, материалы)

        if success:
            flash('Акт о повреждении груза успешно обновлен!', 'success')
        else:
            flash('Ошибка при обновлении акта', 'error')

        return redirect(url_for('acts'))

    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'error')
        return redirect(url_for('edit_damage_act', act_id=act_id))


@app.route('/positions')
def positions():
    """Страница должностей"""
    page = request.args.get('page', 1, type=int)
    per_page = 7

    paginated = db.get_positions(page=page, per_page=per_page)

    rows = []
    for position in paginated['data']:
        rows.append([
            position.get('id', '—'),
            position.get('наименование', '—'),
            position.get('отдел', '—')
        ])

    return render_template('positions.html',
                           rows=rows,
                           pagination=paginated,
                           search_placeholder='должность',
                           info_text=f'Всего: {paginated["total"]}',
                           active_page='staff')


@app.route('/positions/add')
def add_position():
    """Страница добавления должности"""
    departments = db.get_departments()
    return render_template('forms/position_form.html',
                           departments=departments,
                           title='Новая должность',
                           button_text='Создать',
                           form_action=url_for('save_position'),
                           cancel_url=url_for('positions'),
                           active_page='staff')


@app.route('/positions/save', methods=['POST'])
def save_position():
    """Сохранение новой должности"""
    try:
        наименование = request.form.get('наименование')
        отдел_id = request.form.get('отдел_id')

        errors = []
        if not наименование:
            errors.append('Введите наименование должности')
        if not отдел_id:
            errors.append('Выберите отдел')

        if errors:
            departments = db.get_departments()
            return render_template('forms/position_form.html',
                                   errors=errors,
                                   departments=departments,
                                   title='Новая должность',
                                   button_text='Создать',
                                   form_action=url_for('save_position'),
                                   cancel_url=url_for('positions'),
                                   active_page='staff')

        success = db.add_position(наименование, отдел_id)

        if success:
            flash('Должность успешно создана!', 'success')
        else:
            flash('Ошибка при создании должности', 'error')

        return redirect(url_for('positions'))

    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'error')
        return redirect(url_for('add_position'))


@app.route('/positions/edit/<int:position_id>')
def edit_position(position_id):
    """Страница редактирования должности"""
    # Получаем данные должности
    conn = db.get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("""
        SELECT id_должности as id, наименование, отдел as отдел_id
        FROM Должности WHERE id_должности = %s
    """, (position_id,))
    position = cur.fetchone()
    cur.close()
    conn.close()

    if not position:
        flash('Должность не найдена', 'error')
        return redirect(url_for('positions'))

    departments = db.get_departments()

    return render_template('forms/position_form.html',
                           position=position,
                           departments=departments,
                           title='Редактирование должности',
                           button_text='Сохранить',
                           form_action=url_for('update_position', position_id=position_id),
                           cancel_url=url_for('positions'),
                           active_page='staff')


@app.route('/positions/update/<int:position_id>', methods=['POST'])
def update_position(position_id):
    """Обновление должности"""
    try:
        наименование = request.form.get('наименование')
        отдел_id = request.form.get('отдел_id')

        success = db.update_position(position_id, наименование, отдел_id)

        if success:
            flash('Должность успешно обновлена!', 'success')
        else:
            flash('Ошибка при обновлении должности', 'error')

        return redirect(url_for('positions'))

    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'error')
        return redirect(url_for('edit_position', position_id=position_id))


@app.route('/positions/delete', methods=['POST'])
def delete_positions():
    """Удаление должностей"""
    try:
        position_ids = request.form.getlist('position_ids')
        if position_ids:
            position_ids = [int(id) for id in position_ids]
            db.delete_positions(position_ids)
            flash(f'Удалено {len(position_ids)} должностей', 'success')
    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'error')

    return redirect(url_for('positions'))

if __name__ == '__main__':
    app.run(debug=True)