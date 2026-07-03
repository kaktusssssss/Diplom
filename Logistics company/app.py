from flask import Flask, render_template, request, jsonify
from database import Database
from config import Config

app = Flask(__name__)
app.config['SECRET_KEY'] = Config.SECRET_KEY

# Инициализация базы данных
db = Database()


@app.route('/')
def index():
    return render_template('index.html',
                           yandex_suggest_key=Config.YANDEX_SUGGEST_API_KEY)


@app.route('/submit_consultation', methods=['POST'])
def submit_consultation():
    try:
        data = request.get_json()
        name = data.get('name')
        phone = data.get('phone')

        # Валидация данных
        if not name or not phone:
            return jsonify({'success': False, 'message': 'Все поля обязательны для заполнения'})

        # Сохраняем заявку в БД
        result = db.save_consultation_request(name, phone)

        if result:
            return jsonify({'success': True, 'message': 'Заявка успешно отправлена!'})
        else:
            return jsonify({'success': False, 'message': 'Ошибка при сохранении заявки'})

    except Exception as e:
        print(f"Ошибка: {e}")
        return jsonify({'success': False, 'message': 'Внутренняя ошибка сервера'})


@app.route('/api/calculate_cost', methods=['POST'])
def calculate_cost():
    """API для расчета стоимости перевозки"""
    try:
        data = request.json
        from_address = data.get('from')
        to_address = data.get('to')
        weight = float(data.get('weight', 0))
        volume = float(data.get('volume', 0))

        # Валидация
        if not from_address or not to_address:
            return jsonify({
                'success': False,
                'error': 'Укажите пункты отправления и назначения'
            })

        if weight <= 0 and volume <= 0:
            return jsonify({
                'success': False,
                'error': 'Укажите вес или объем груза'
            })

        # Расчет
        result = db.calculate_shipping_cost(from_address, to_address, weight, volume)

        if result['success']:
            return jsonify({
                'success': True,
                'distance': result['distance'],
                'total': result['total'],
                'breakdown': {
                    'за_километры': result['base_cost'],
                    'за_вес': result['weight_cost'],
                    'за_объем': result['volume_cost']
                }
            })
        else:
            return jsonify(result)

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

if __name__ == '__main__':
    app.run(debug=True)