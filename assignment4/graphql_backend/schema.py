import asyncio  # Subscription bildirimlerini asenkron kuyruklarla yönetmek için kullanılır.
from typing import AsyncGenerator  # Subscription fonksiyonunun dönüş tipini belirtmek için kullanılır.

import strawberry  # GraphQL schema, type, query, mutation ve subscription tanımlamak için kullanılır.

from database import ALLOWED_STATUSES, create_task, delete_task, get_all_tasks, get_task, update_task_status  # Veritabanı fonksiyonlarını içe aktarır.

subscribers: list[asyncio.Queue] = []  # Aktif GraphQL subscription dinleyicilerinin kuyruklarını saklar.


@strawberry.type
class Task:
    id: int  # Görevin otomatik artan benzersiz id değeridir.
    title: str  # Görevin zorunlu başlık alanıdır.
    description: str | None  # Görevin isteğe bağlı açıklama alanıdır.
    status: str  # Görevin pending, in_progress veya done durumudur.
    created_at: str  # Görevin ISO 8601 formatındaki oluşturulma zamanıdır.


@strawberry.type
class TaskUpdate:
    event: str  # Gerçekleşen olayın adını tutar.
    task: Task | None  # Olaydan etkilenen görevi tutar.


def dict_to_task(data: dict | None) -> Task | None:
    if data is None:  # Veritabanından görev bulunamadıysa kontrol yapar.
        return None  # GraphQL tarafında null döndürülmesini sağlar.
    return Task(
        id=data["id"],
        title=data["title"],
        description=data["description"],
        status=data["status"],
        created_at=data["created_at"],
    )  # Python sözlüğünü Strawberry Task nesnesine dönüştürür.


async def publish_update(event: str, task: Task | None):
    update = TaskUpdate(event=event, task=task)  # Abonelere gönderilecek TaskUpdate nesnesini oluşturur.
    for queue in subscribers:  # Aktif tüm subscription kuyruklarında döner.
        await queue.put(update)  # Olay bilgisini her abonenin kuyruğuna ekler.


@strawberry.type
class Query:
    @strawberry.field
    def tasks(self) -> list[Task]:
        return [dict_to_task(task) for task in get_all_tasks()]  # Veritabanındaki tüm görevleri GraphQL Task listesine çevirir.

    @strawberry.field
    def task(self, id: int) -> Task | None:
        return dict_to_task(get_task(id))  # Verilen id değerindeki görevi bulur veya null döndürür.


@strawberry.type
class Mutation:
    @strawberry.mutation
    async def create_task(self, title: str, description: str | None = None) -> Task:
        task = dict_to_task(create_task(title, description))  # Yeni görevi veritabanına ekler ve GraphQL nesnesine çevirir.
        await publish_update("task_created", task)  # createTask mutation çalışınca abonelere bildirim gönderir.
        return task  # Oluşturulan görevi GraphQL cevabı olarak döndürür.

    @strawberry.mutation
    async def update_task_status(self, id: int, status: str) -> Task | None:
        if status not in ALLOWED_STATUSES:  # Gelen status değerinin geçerli olup olmadığını kontrol eder.
            raise ValueError("Invalid status")  # Geçersiz status için GraphQL hatası üretir.
        task = dict_to_task(update_task_status(id, status))  # Görevin durumunu günceller ve Task nesnesine çevirir.
        await publish_update("task_updated", task)  # Güncelleme olayını abonelere bildirir.
        return task  # Güncellenen görevi veya null değerini döndürür.

    @strawberry.mutation
    async def delete_task(self, id: int) -> bool:
        task = dict_to_task(delete_task(id))  # Görevi siler ve silinen görevi bildirim için saklar.
        if task is None:  # Silinecek görev yoksa kontrol yapar.
            return False  # Başarısız silme için false döndürür.
        await publish_update("task_deleted", task)  # Silme olayını abonelere bildirir.
        return True  # Silme başarılı olduğunda true döndürür.


@strawberry.type
class Subscription:
    @strawberry.subscription
    async def task_updates(self) -> AsyncGenerator[TaskUpdate, None]:
        queue = asyncio.Queue()  # Bu abonelik bağlantısına özel bir kuyruk oluşturur.
        subscribers.append(queue)  # Kuyruğu aktif aboneler listesine ekler.
        try:
            while True:  # Abonelik açık kaldığı sürece çalışır.
                update = await queue.get()  # Yeni görev olayı gelene kadar bekler.
                yield update  # Gelen olayı GraphQL subscription cevabı olarak gönderir.
        finally:
            subscribers.remove(queue)  # Bağlantı kapanınca kuyruğu aktif aboneler listesinden çıkarır.


schema = strawberry.Schema(query=Query, mutation=Mutation, subscription=Subscription)  # Query, Mutation ve Subscription sınıflarını tek GraphQL schema içinde birleştirir.
