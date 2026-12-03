from flask import Flask, render_template, jsonify
import redis, random, time, logging
from threading import Lock
import os

app = Flask(__name__)
db = redis.Redis(host=os.getenv('REDIS_HOST', 'redis'), decode_responses=True)
logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
lock = Lock()
planes = []
score = 0
busy_until = 0
last_spawn = 0
counter = 100

def log(message, level='INFO'):
    logging.log(getattr(logging, level), message)
    now = time.time()
    with db.pipeline() as pipe:
        pipe.zadd('game:logs', {f'{time.time_ns()}|{time.strftime("%H:%M:%S")} [{level}] {message}': now})
        pipe.zremrangebyscore('game:logs', '-inf', now - 300)
        pipe.zremrangebyrank('game:logs', 0, -101)
        pipe.expire('game:logs', 300)
        pipe.execute()

@app.post('/logs/clear')
def clear_logs():
    with lock:
        db.delete('game:logs', 'logs')
    return jsonify(ok=True)

def recent_logs(now):
    db.zremrangebyscore('game:logs', '-inf', now - 300)
    return [entry.split('|', 1)[1] for entry in db.zrevrange('game:logs', 0, 49)]

@app.get('/')
def index():
    return render_template('index.html')

@app.get('/state')
def state():
    global last_spawn, counter
    with lock:
        now = time.time()
        if now - last_spawn >= 8 and len(planes) < 8:
            counter += 1
            kind = random.choice(['Посадка', 'Взлёт'])
            planes.append({'id': f'AT-{counter}', 'kind': kind})
            last_spawn = now
            log(f'AT-{counter}: ' + random.choice(['рыбка поймана', 'рыбка на радаре 🐟', 'птичка прилетела', 'борт просит внимания']) + f' — {kind}')
        return jsonify(planes=planes, score=score, busy=now < busy_until,
                       logs=recent_logs(now))

@app.post('/approve/<flight>')
def approve(flight):
    global score, busy_until
    with lock:
        plane = next((p for p in planes if p['id'] == flight), None)
        if not plane:
            return jsonify(error='Рейс не найден'), 404
        if time.time() < busy_until:
            score -= 25
            log(f'{flight}: ' + random.choice(['самолет упаль 😂😂😂😂😂', 'ой ой ой диспетчер момент', 'рыбки не поделили полосу', 'полоса сказала нет']) + ' | -25 очков', 'WARNING')
            return jsonify(error='Полоса занята'), 409
        busy_until = time.time() + 4
        planes.remove(plane)
        score += 100
        messages = ['рыбка уплыла', 'улетел в закат 🐟', 'птичка на свободе'] if plane['kind'] == 'Взлёт' else ['рыбка приплыла', 'самолет сел как родной', 'мягкая посадочка, шеф 😎']
        log(f'{flight}: {random.choice(messages)} | +100 очков')
        return jsonify(ok=True)

if __name__ == '__main__':
    db.delete('logs', 'game:logs')
    app.run(host='0.0.0.0', port=8080)