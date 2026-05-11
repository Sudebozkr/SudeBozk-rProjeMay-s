import sqlite3  # Python'un yerleşik SQLite kütüphanesini projeye ekler.
from datetime import datetime  # Görev oluşturma zamanını ISO formatında üretmek için kullanılır.

DATABASE_NAME = "tasks.db"  # REST backend için kullanılacak SQLite veritabanı dosyasının adını belirler.
ALLOWED_STATUSES = {"pending", "in_progress", "done"}  # Kabul edilen görev durumlarını tek yerde tutar.


def get_connection():
    connection = sqlite3.connect(DATABASE_NAME)  # SQLite veritabanı dosyasına bağlantı açar; dosya yoksa oluşturur.
    connection.row_factory = sqlite3.Row  # SQL sonuçlarını sözlük gibi erişilebilir satırlar haline getirir.
    return connection  # Açılan bağlantıyı çağıran fonksiyona geri döndürür.


def init_db():
    connection = get_connection()  # Tablo oluşturmak için veritabanı bağlantısı açar.
    cursor = connection.cursor()  # SQL komutlarını çalıştırmak için cursor nesnesi oluşturur.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)  # tasks tablosu yoksa ödevde istenen alanlarla birlikte oluşturur.
    connection.commit()  # Tablo oluşturma işlemini veritabanına kaydeder.
    connection.close()  # Kullanılan veritabanı bağlantısını kapatır.


def row_to_task(row):
    if row is None:  # Satır bulunamadıysa None döndürmek için kontrol yapar.
        return None  # Bulunmayan görevler için boş değer döndürür.
    return {
        "id": row["id"],
        "title": row["title"],
        "description": row["description"],
        "status": row["status"],
        "created_at": row["created_at"],
    }  # SQLite satırını JSON olarak döndürülebilecek Python sözlüğüne çevirir.


def create_task(title, description=None):
    created_at = datetime.utcnow().isoformat()  # Yeni görevin oluşturulma zamanını ISO 8601 formatında üretir.
    connection = get_connection()  # Yeni görev eklemek için veritabanına bağlanır.
    cursor = connection.cursor()  # INSERT komutunu çalıştırmak için cursor oluşturur.
    cursor.execute(
        "INSERT INTO tasks (title, description, status, created_at) VALUES (?, ?, ?, ?)",
        (title, description, "pending", created_at),
    )  # Yeni görevi varsayılan pending durumuyla veritabanına ekler.
    task_id = cursor.lastrowid  # SQLite tarafından verilen otomatik id değerini alır.
    connection.commit()  # Yeni kayıt işlemini kalıcı hale getirir.
    cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))  # Eklenen görevi tekrar veritabanından okur.
    task = row_to_task(cursor.fetchone())  # Okunan satırı sözlük formatına çevirir.
    connection.close()  # Veritabanı bağlantısını kapatır.
    return task  # Oluşturulan görevi API cevabı için döndürür.


def get_all_tasks():
    connection = get_connection()  # Tüm görevleri okumak için veritabanına bağlanır.
    cursor = connection.cursor()  # SELECT komutu için cursor oluşturur.
    cursor.execute("SELECT * FROM tasks ORDER BY id")  # Görevleri id sırasına göre getirir.
    tasks = [row_to_task(row) for row in cursor.fetchall()]  # Tüm satırları sözlük listesine çevirir.
    connection.close()  # Veritabanı bağlantısını kapatır.
    return tasks  # Görev listesini döndürür.


def get_task(task_id):
    connection = get_connection()  # Tek görev okumak için veritabanına bağlanır.
    cursor = connection.cursor()  # SELECT komutu için cursor oluşturur.
    cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))  # Verilen id değerine sahip görevi arar.
    task = row_to_task(cursor.fetchone())  # Bulunan satırı sözlüğe çevirir veya None döndürür.
    connection.close()  # Veritabanı bağlantısını kapatır.
    return task  # Bulunan görevi veya None değerini döndürür.


def update_task_status(task_id, status):
    connection = get_connection()  # Güncelleme yapmak için veritabanına bağlanır.
    cursor = connection.cursor()  # UPDATE komutu için cursor oluşturur.
    cursor.execute("UPDATE tasks SET status = ? WHERE id = ?", (status, task_id))  # Görevin status alanını günceller.
    connection.commit()  # Güncelleme işlemini veritabanına kaydeder.
    cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))  # Güncellenmiş görevi tekrar okur.
    task = row_to_task(cursor.fetchone())  # Okunan satırı sözlük formatına çevirir.
    connection.close()  # Veritabanı bağlantısını kapatır.
    return task  # Güncellenmiş görevi veya None değerini döndürür.


def delete_task(task_id):
    task = get_task(task_id)  # Silmeden önce görevin var olup olmadığını kontrol eder.
    if task is None:  # Görev yoksa silme işlemi yapılmaz.
        return None  # Bulunmayan görev için None döndürür.
    connection = get_connection()  # Silme işlemi için veritabanına bağlanır.
    cursor = connection.cursor()  # DELETE komutu için cursor oluşturur.
    cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))  # Verilen id değerindeki görevi siler.
    connection.commit()  # Silme işlemini kalıcı hale getirir.
    connection.close()  # Veritabanı bağlantısını kapatır.
    return task  # Bildirimde kullanılabilmesi için silinen görevi döndürür.
