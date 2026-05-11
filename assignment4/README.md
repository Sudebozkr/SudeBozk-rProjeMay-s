# Web Programming Assignment Final I

Bu proje, aynı görev yönetimi uygulamasını iki farklı backend yaklaşımıyla uygular:

- REST API + WebSocket bildirimleri
- GraphQL Query/Mutation + Subscription bildirimleri

## Kurulum

Önce proje klasörüne girin:

```bash
cd assignment4
```

Gerekli paketleri yükleyin:

```bash
pip install -r requirements.txt
```

## REST Backend Çalıştırma

REST backend 8000 portunda çalışmalıdır.

```bash
cd rest_backend
uvicorn main:app --reload --port 8000
```

REST API adresi:

```text
http://localhost:8000
```

WebSocket adresi:

```text
ws://localhost:8000/ws/notifications
```

REST backend otomatik olarak `tasks.db` dosyasını ve `tasks` tablosunu oluşturur.

## GraphQL Backend Çalıştırma

Yeni bir terminal açın ve proje klasöründen GraphQL backend klasörüne girin:

```bash
cd graphql_backend
uvicorn main:app --reload --port 8001
```

GraphQL endpoint adresi:

```text
http://localhost:8001/graphql
```

GraphQL backend otomatik olarak `tasks_graphql.db` dosyasını ve `tasks` tablosunu oluşturur.

## Frontend Çalıştırma

`frontend/index.html` dosyasını tarayıcıda açın.

Frontend varsayılan olarak REST backend'e bağlanır:

```javascript
const API_BASE_URL = "http://localhost:8000";
const WS_URL = "ws://localhost:8000/ws/notifications";
```

## REST Endpointleri

### Yeni görev oluşturma

```http
POST /tasks
```

Örnek JSON:

```json
{
  "title": "Ödev yap",
  "description": "REST backend kısmını tamamla"
}
```

### Tüm görevleri listeleme

```http
GET /tasks
```

### Tek görev getirme

```http
GET /tasks/{id}
```

### Görev durumunu güncelleme

```http
PATCH /tasks/{id}
```

Örnek JSON:

```json
{
  "status": "done"
}
```

Geçerli status değerleri:

- pending
- in_progress
- done

### Görev silme

```http
DELETE /tasks/{id}
```

## GraphQL Örnekleri

### Tüm görevleri listeleme

```graphql
query {
  tasks {
    id
    title
    description
    status
    createdAt
  }
}
```

### Yeni görev oluşturma

```graphql
mutation {
  createTask(title: "GraphQL ödevi", description: "Mutation test") {
    id
    title
    status
    createdAt
  }
}
```

### Status güncelleme

```graphql
mutation {
  updateTaskStatus(id: 1, status: "done") {
    id
    title
    status
  }
}
```

### Görev silme

```graphql
mutation {
  deleteTask(id: 1)
}
```

### Subscription

```graphql
subscription {
  taskUpdates {
    event
    task {
      id
      title
      status
    }
  }
}
```

## Notlar

Kod içinde önemli satırlara yorum eklenmiştir. Bu yorumlar, sözlü sunum sırasında kodu açıklamayı kolaylaştırmak için yazılmıştır.
