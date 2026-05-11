import sqlite3  # Python'un yerleşik SQLite kütüphanesini kullanır.
from datetime import datetime  # Görev oluşturulma zamanını üretmek için kullanılır.

DATABASE_NAME = "tasks_graphql.db"  # GraphQL backend için ayrı SQLite veritabanı dosyasını belirler.
ALLOWED_STATUSES = {"pending", "in_progress", "done"}  # Kullanılabilecek geçerli görev durumlarını tanımlar.


def get_connection():
    connection = sqlite3.connect(DATABASE_NAME)  # SQLite veritabanına bağlantı açar; dosya yoksa otomatik oluşturur.
    connection.row_factory = sqlite3.Row  # Satırlara alan isimleriyle erişmeyi sağlar.
    return connection  # Açılan veritabanı bağlantısını döndürür.


def init_db():
    connection = get_connection()  # Tablo oluşturmak için veritabanı bağlantısı açar.
    cursor = connection.cursor()  # SQL komutları için cursor oluşturur.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)  # tasks tablosunu ödevde istenen yapıyla oluşturur.
    connection.commit()  # Tablo oluşturma işlemini kaydeder.
    connection.close()  # Veritabanı bağlantısını kapatır.


def row_to_dict(row):
    if row is None:  # Satır bulunamadığında kontrol yapar.
        return None  # Bulunmayan kayıtlar için None döndürür.
    return {
        "id": row["id"],
        "title": row["title"],
        "description": row["description"],
        "status": row["status"],
        "created_at": row["created_at"],
    }  # SQLite satırını Python sözlüğüne çevirir.


def create_task(title, description=None):
    created_at = datetime.utcnow().isoformat()  # Yeni görevin oluşturulma zamanını ISO formatında üretir.
    connection = get_connection()  # Veritabanına bağlantı açar.
    cursor = connection.cursor()  # INSERT işlemi için cursor oluşturur.
    cursor.execute(
        "INSERT INTO tasks (title, description, status, created_at) VALUES (?, ?, ?, ?)",
        (title, description, "pending", created_at),
    )  # Yeni görevi varsayılan pending durumuyla veritabanına ekler.
    task_id = cursor.lastrowid  # Eklenen görevin otomatik oluşturulan id değerini alır.
    connection.commit()  # Yeni kayıt işlemini kaydeder.
    cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))  # Eklenen görevi veritabanından tekrar okur.
    task = row_to_dict(cursor.fetchone())  # Okunan satırı sözlüğe çevirir.
    connection.close()  # Bağlantıyı kapatır.
    return task  # Oluşturulan görevi döndürür.


def get_all_tasks():
    connection = get_connection()  # Tüm görevleri okumak için bağlantı açar.
    cursor = connection.cursor()  # SELECT işlemi için cursor oluşturur.
    cursor.execute("SELECT * FROM tasks ORDER BY id")  # Görevleri id sırasına göre getirir.
    tasks = [row_to_dict(row) for row in cursor.fetchall()]  # Bütün satırları sözlük listesine dönüştürür.
    connection.close()  # Bağlantıyı kapatır.
    return tasks  # Görev listesini döndürür.


def get_task(task_id):
    connection = get_connection()  # Tek görev aramak için bağlantı açar.
    cursor = connection.cursor()  # SELECT işlemi için cursor oluşturur.
    cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))  # Verilen id değerindeki görevi arar.
    task = row_to_dict(cursor.fetchone())  # Bulunan satırı sözlüğe çevirir.
    connection.close()  # Bağlantıyı kapatır.
    return task  # Bulunan görevi veya None değerini döndürür.


def update_task_status(task_id, status):
    connection = get_connection()  # Güncelleme için bağlantı açar.
    cursor = connection.cursor()  # UPDATE işlemi için cursor oluşturur.
    cursor.execute("UPDATE tasks SET status = ? WHERE id = ?", (status, task_id))  # Status alanını günceller.
    connection.commit()  # Güncelleme işlemini kaydeder.
    cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))  # Güncellenen görevi tekrar okur.
    task = row_to_dict(cursor.fetchone())  # Okunan satırı sözlüğe çevirir.
    connection.close()  # Bağlantıyı kapatır.
    return task  # Güncellenen görevi veya None değerini döndürür.


def delete_task(task_id):
    task = get_task(task_id)  # Silmeden önce görevin mevcut olup olmadığını kontrol eder.
    if task is None:  # Görev yoksa silme işlemi yapılmaz.
        return None  # Başarısız silme için None döndürür.
    connection = get_connection()  # Silme için veritabanı bağlantısı açar.
    cursor = connection.cursor()  # DELETE işlemi için cursor oluşturur.
    cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))  # Verilen id değerindeki görevi siler.
    connection.commit()  # Silme işlemini kaydeder.
    connection.close()  # Bağlantıyı kapatır.
    return task  # Silinen görevi bildirim için döndürür.
