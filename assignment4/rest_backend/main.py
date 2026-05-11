from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, Response  # FastAPI API, hata ve WebSocket sınıflarını içe aktarır.
from fastapi.middleware.cors import CORSMiddleware  # Frontend'in backend'e bağlanabilmesi için CORS desteği sağlar.
from pydantic import BaseModel  # İstek gövdelerini doğrulamak için Pydantic model sınıfını kullanır.

from database import ALLOWED_STATUSES, create_task, delete_task, get_all_tasks, get_task, init_db, update_task_status  # Veritabanı yardımcı fonksiyonlarını içe aktarır.

app = FastAPI(title="REST Task API")  # REST backend için FastAPI uygulamasını oluşturur.
connected_clients = []  # Aktif WebSocket istemcilerini saklayan global listeyi oluşturur.

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)  # Basit ödev ortamında HTML dosyasının API'ye sorunsuz istek atmasını sağlar.


class TaskCreate(BaseModel):
    title: str  # Yeni görev için zorunlu başlık alanını tanımlar.
    description: str | None = None  # Yeni görev için isteğe bağlı açıklama alanını tanımlar.


class TaskStatusUpdate(BaseModel):
    status: str  # PATCH isteğinde gönderilecek yeni status değerini tanımlar.


@app.on_event("startup")
def startup_event():
    init_db()  # Sunucu başlarken tasks tablosunun otomatik oluşturulmasını sağlar.


async def broadcast(message: dict):
    disconnected_clients = []  # Gönderim sırasında kopmuş istemcileri geçici olarak saklar.
    for client in connected_clients:  # Bağlı tüm WebSocket istemcileri üzerinde döner.
        try:
            await client.send_json(message)  # Bildirim mesajını JSON formatında istemciye gönderir.
        except Exception:
            disconnected_clients.append(client)  # Hata alınan istemciyi silinmek üzere listeye ekler.
    for client in disconnected_clients:  # Kopmuş istemcileri ana listeden temizlemek için döner.
        if client in connected_clients:  # İstemci hâlâ listede mi diye kontrol eder.
            connected_clients.remove(client)  # Kopmuş istemciyi aktif istemci listesinden çıkarır.


@app.post("/tasks", status_code=201)
async def create_task_endpoint(task_data: TaskCreate):
    task = create_task(task_data.title, task_data.description)  # Gelen başlık ve açıklama ile yeni görevi veritabanına ekler.
    await broadcast({"event": "task_created", "task": task})  # Yeni görev oluşturulduğunu tüm WebSocket istemcilerine bildirir.
    return task  # Oluşturulan görevi HTTP cevabı olarak döndürür.


@app.get("/tasks")
def get_tasks_endpoint():
    return get_all_tasks()  # Veritabanındaki tüm görevleri JSON listesi olarak döndürür.


@app.get("/tasks/{task_id}")
def get_task_endpoint(task_id: int):
    task = get_task(task_id)  # URL'den gelen id değerine göre görevi arar.
    if task is None:  # Görev bulunamazsa hata üretir.
        raise HTTPException(status_code=404, detail="Task not found")  # REST kuralına uygun 404 cevabı döndürür.
    return task  # Bulunan görevi HTTP cevabı olarak döndürür.


@app.patch("/tasks/{task_id}")
async def update_task_endpoint(task_id: int, status_data: TaskStatusUpdate):
    if status_data.status not in ALLOWED_STATUSES:  # Gönderilen status değerinin izinli olup olmadığını kontrol eder.
        raise HTTPException(status_code=400, detail="Invalid status")  # Geçersiz status için 400 Bad Request döndürür.
    task = update_task_status(task_id, status_data.status)  # Görev durumunu veritabanında günceller.
    if task is None:  # Güncellenecek görev yoksa hata üretir.
        raise HTTPException(status_code=404, detail="Task not found")  # Bulunmayan görev için 404 cevabı döndürür.
    await broadcast({"event": "task_updated", "task": task})  # Görev güncellemesini tüm WebSocket istemcilerine bildirir.
    return task  # Güncellenmiş görevi HTTP cevabı olarak döndürür.


@app.delete("/tasks/{task_id}", status_code=204)
async def delete_task_endpoint(task_id: int):
    task = delete_task(task_id)  # Görevi veritabanından siler ve silinen görevi geri alır.
    if task is None:  # Silinecek görev bulunamazsa hata üretir.
        raise HTTPException(status_code=404, detail="Task not found")  # Bulunmayan görev için 404 cevabı döndürür.
    await broadcast({"event": "task_deleted", "task": task})  # Silme olayını tüm WebSocket istemcilerine bildirir.
    return Response(status_code=204)  # REST kuralına uygun olarak gövdesiz 204 cevabı döndürür.


@app.websocket("/ws/notifications")
async def websocket_notifications(websocket: WebSocket):
    await websocket.accept()  # Gelen WebSocket bağlantısını kabul eder.
    connected_clients.append(websocket)  # Kabul edilen istemciyi aktif istemci listesine ekler.
    try:
        while True:  # Bağlantı açık kaldığı sürece döngüyü sürdürür.
            await websocket.receive_text()  # İstemciden gelen mesajları bekleyerek bağlantıyı canlı tutar.
    except WebSocketDisconnect:
        connected_clients.remove(websocket)  # İstemci ayrıldığında aktif listeden çıkarır.
