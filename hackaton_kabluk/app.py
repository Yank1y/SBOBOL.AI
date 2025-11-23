from flask import Flask, render_template, request, jsonify, session
import sqlite3
from datetime import datetime
import os
from knowledge_base import BankingKnowledgeBase

app = Flask(__name__)
app.secret_key = 'sber_ai_agent_secret_key_2025'

# Инициализация базы знаний
knowledge_base = BankingKnowledgeBase()

class SberAIDatabase:
    def __init__(self, db_name="sber_ai_database.db"):
        self.db_name = db_name
        self.create_tables()
    
    def create_tables(self):
        """Создание таблиц в базе данных"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Таблица для чатов
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                title TEXT NOT NULL,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Таблица для сообщений
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id INTEGER,
                content TEXT NOT NULL,
                sender TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (chat_id) REFERENCES chats (id)
            )
        ''')
        
        # Таблица для задач
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                title TEXT NOT NULL,
                description TEXT,
                progress INTEGER DEFAULT 0,
                priority TEXT DEFAULT 'medium',
                completed BOOLEAN DEFAULT FALSE,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Таблица для подзадач
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS subtasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER,
                title TEXT NOT NULL,
                description TEXT,
                completed BOOLEAN DEFAULT FALSE,
                completed_time TIMESTAMP,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (task_id) REFERENCES tasks (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    # Методы для работы с чатами
    def create_chat(self, session_id, title="Новый диалог"):
        """Создание нового чата"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO chats (session_id, title)
            VALUES (?, ?)
        ''', (session_id, title))
        
        chat_id = cursor.lastrowid
        
        # Добавляем приветственное сообщение
        cursor.execute('''
            INSERT INTO messages (chat_id, content, sender)
            VALUES (?, ?, ?)
        ''', (chat_id, "Здравствуйте! Я ИИ-ассистент Сбербанка для анализа банковских продуктов. Могу помочь с анализом конкурентов и генерацией предложений по улучшению продуктов Сбера.", "bot"))
        
        conn.commit()
        conn.close()
        
        return chat_id
    
    def add_message(self, chat_id, content, sender):
        """Добавление сообщения в чат"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO messages (chat_id, content, sender)
            VALUES (?, ?, ?)
        ''', (chat_id, content, sender))
        
        # Обновляем время изменения чата
        cursor.execute('''
            UPDATE chats 
            SET updated_date = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (chat_id,))
        
        conn.commit()
        conn.close()
    
    def get_user_chats(self, session_id):
        """Получение всех чатов пользователя"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, title, created_date, updated_date 
            FROM chats 
            WHERE session_id = ?
            ORDER BY updated_date DESC
        ''', (session_id,))
        
        chats = cursor.fetchall()
        conn.close()
        
        return [{
            'id': chat[0],
            'title': chat[1],
            'created_date': chat[2],
            'updated_date': chat[3]
        } for chat in chats]
    
    def get_chat_messages(self, chat_id):
        """Получение сообщений чата"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT content, sender, timestamp 
            FROM messages 
            WHERE chat_id = ?
            ORDER BY timestamp ASC
        ''', (chat_id,))
        
        messages = cursor.fetchall()
        conn.close()
        
        return [{
            'content': msg[0],
            'sender': msg[1],
            'time': msg[2][11:16] if msg[2] else "00:00"
        } for msg in messages]
    
    def update_chat_title(self, chat_id, title):
        """Обновление заголовка чата"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE chats 
            SET title = ?, updated_date = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (title, chat_id))
        
        conn.commit()
        conn.close()
    
    def delete_chat(self, chat_id):
        """Удаление чата и всех его сообщений"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Удаляем сообщения
        cursor.execute('DELETE FROM messages WHERE chat_id = ?', (chat_id,))
        # Удаляем чат
        cursor.execute('DELETE FROM chats WHERE id = ?', (chat_id,))
        
        conn.commit()
        conn.close()
    
    # Методы для работы с задачами
    def create_task(self, session_id, title, description="", priority="medium"):
        """Создание новой задачи"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO tasks (session_id, title, description, priority)
            VALUES (?, ?, ?, ?)
        ''', (session_id, title, description, priority))
        
        task_id = cursor.lastrowid
        
        # Создаем первую подзадачу по умолчанию
        cursor.execute('''
            INSERT INTO subtasks (task_id, title, description)
            VALUES (?, ?, ?)
        ''', (task_id, "Первая подзадача", "Описание подзадачи"))
        
        conn.commit()
        conn.close()
        
        return task_id
    
    def add_subtask(self, task_id, title, description=""):
        """Добавление подзадачи"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO subtasks (task_id, title, description)
            VALUES (?, ?, ?)
        ''', (task_id, title, description))
        
        subtask_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return subtask_id
    
    def get_user_tasks(self, session_id, completed=False):
        """Получение задач пользователя"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, title, description, progress, priority, completed
            FROM tasks 
            WHERE session_id = ? AND completed = ?
            ORDER BY created_date DESC
        ''', (session_id, completed))
        
        tasks = cursor.fetchall()
        
        result = []
        for task in tasks:
            # Получаем подзадачи для каждой задачи
            cursor.execute('''
                SELECT id, title, description, completed, completed_time
                FROM subtasks 
                WHERE task_id = ?
                ORDER BY id ASC
            ''', (task[0],))
            
            subtasks_data = cursor.fetchall()
            subtasks = [{
                'id': st[0],
                'title': st[1],
                'description': st[2] or "",
                'completed': bool(st[3]),
                'completed_time': st[4]
            } for st in subtasks_data]
            
            result.append({
                'id': task[0],
                'title': task[1],
                'description': task[2] or "",
                'progress': task[3],
                'priority': task[4],
                'completed': bool(task[5]),
                'subtasks': subtasks
            })
        
        conn.close()
        return result
    
    def update_task_progress(self, task_id):
        """Обновление прогресса задачи"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Получаем количество выполненных подзадач
        cursor.execute('''
            SELECT COUNT(*) FROM subtasks 
            WHERE task_id = ? AND completed = TRUE
        ''', (task_id,))
        completed_count = cursor.fetchone()[0]
        
        # Получаем общее количество подзадач
        cursor.execute('''
            SELECT COUNT(*) FROM subtasks 
            WHERE task_id = ?
        ''', (task_id,))
        total_count = cursor.fetchone()[0]
        
        # Вычисляем прогресс
        progress = 0
        if total_count > 0:
            progress = int((completed_count / total_count) * 100)
        
        # Обновляем прогресс задачи
        cursor.execute('''
            UPDATE tasks 
            SET progress = ?, completed = ?, updated_date = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (progress, progress == 100, task_id))
        
        conn.commit()
        conn.close()
        
        return progress
    
    def toggle_subtask(self, task_id, subtask_id, completed):
        """Переключение статуса подзадачи"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        completed_time = datetime.now().isoformat() if completed else None
        
        cursor.execute('''
            UPDATE subtasks 
            SET completed = ?, completed_time = ?
            WHERE id = ? AND task_id = ?
        ''', (completed, completed_time, subtask_id, task_id))
        
        conn.commit()
        conn.close()
        
        # Обновляем прогресс задачи
        return self.update_task_progress(task_id)
    
    def update_task_title(self, task_id, title):
        """Обновление названия задачи"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE tasks 
            SET title = ?, updated_date = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (title, task_id))
        
        conn.commit()
        conn.close()
    
    def update_subtask_title(self, subtask_id, title):
        """Обновление названия подзадачи"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE subtasks 
            SET title = ?
            WHERE id = ?
        ''', (title, subtask_id))
        
        conn.commit()
        conn.close()
    
    def update_task_priority(self, task_id, priority):
        """Обновление приоритета задачи"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE tasks 
            SET priority = ?, updated_date = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (priority, task_id))
        
        conn.commit()
        conn.close()
    
    def delete_task(self, task_id):
        """Удаление задачи и всех ее подзадач"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Удаляем подзадачи
        cursor.execute('DELETE FROM subtasks WHERE task_id = ?', (task_id,))
        # Удаляем задачу
        cursor.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
        
        conn.commit()
        conn.close()
    
    def delete_subtask(self, subtask_id):
        """Удаление подзадачи"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Получаем task_id для обновления прогресса
        cursor.execute('SELECT task_id FROM subtasks WHERE id = ?', (subtask_id,))
        result = cursor.fetchone()
        task_id = result[0] if result else None
        
        # Удаляем подзадачу
        cursor.execute('DELETE FROM subtasks WHERE id = ?', (subtask_id,))
        
        conn.commit()
        conn.close()
        
        # Обновляем прогресс задачи
        if task_id:
            self.update_task_progress(task_id)
        
        return task_id

# Инициализация базы данных
db = SberAIDatabase()

def generate_ai_response(message):
    """Генерация ответа с помощью базы знаний"""
    return knowledge_base.analyze_query(message)

# Маршруты Flask (остаются без изменений)
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/send', methods=['POST'])
def send_message():
    try:
        data = request.json
        message = data.get('message', '')
        
        # Получаем или создаем session_id
        if 'session_id' not in session:
            session['session_id'] = str(datetime.now().timestamp())
        
        session_id = session['session_id']
        
        # Получаем текущий чат или создаем новый
        if 'current_chat_id' not in session:
            chat_id = db.create_chat(session_id)
            session['current_chat_id'] = chat_id
        else:
            chat_id = session['current_chat_id']
        
        # Добавляем сообщение пользователя
        db.add_message(chat_id, message, 'user')
        
        # Обновляем заголовок чата, если это первое сообщение пользователя
        chat_messages = db.get_chat_messages(chat_id)
        if len(chat_messages) == 2:  # Приветствие + первое сообщение пользователя
            new_title = message[:30] + "..." if len(message) > 30 else message
            db.update_chat_title(chat_id, new_title)
        
        # Генерируем ответ через базу знаний
        ai_response = generate_ai_response(message)
        
        # Добавляем ответ ИИ
        db.add_message(chat_id, ai_response, 'bot')
        
        return jsonify({
            'response': ai_response,
            'chat_id': chat_id
        })
    
    except Exception as e:
        print(f"Error in send_message: {e}")
        return jsonify({'error': str(e)}), 500

# ... остальные маршруты остаются без изменений ...

if __name__ == '__main__':
    # Создаем папки если их нет
    if not os.path.exists('templates'):
        os.makedirs('templates')
    if not os.path.exists('static'):
        os.makedirs('static')
    
    print("🚀 Запуск Сбер ИИ Агента с собственной базой знаний...")
    print("📊 База знаний содержит:")
    print("   • 8 банков")
    print("   • 15+ продуктов") 
    print("   • 50+ параметров сравнения")
    print("   • 6 типов анализа")
    print("🌐 Доступно по адресу: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)