# Reflection

## 1. Where did you find the REST implementation more natural than the GraphQL implementation, and where did GraphQL feel more expressive or convenient?

REST implementation felt more natural for basic CRUD operations because each action matched clearly with an HTTP method and URL. For example, creating a task with `POST /tasks`, listing tasks with `GET /tasks`, updating status with `PATCH /tasks/{id}`, and deleting with `DELETE /tasks/{id}` was easy to understand. The structure is very direct because the client knows which endpoint represents which resource. This made debugging easier too, because I could test each endpoint separately in the browser, Postman, or FastAPI documentation page. REST also felt simpler for the frontend because normal `fetch()` calls are enough to communicate with the backend.

GraphQL felt more expressive when the client needed to choose exactly which fields it wanted. Instead of receiving a fixed response from an endpoint, the client can ask for only `id`, `title`, and `status`, or include other fields when needed. This makes GraphQL more flexible for larger applications. Mutations also put related operations in one schema, so the API feels organized around capabilities instead of many separate URLs. However, GraphQL required more setup and type definitions, so it felt less natural at the beginning for a small task system.

## 2. Your GraphQL subscription and your REST WebSocket notification serve a similar purpose. How are they different in terms of what the client can control?

The REST WebSocket notification approach sends a fixed message format from the server to every connected client. In this project, when a task is created, updated, or deleted, the backend broadcasts a JSON object containing the event name and task data. The client does not have much control over the shape of this message. It simply connects to `/ws/notifications` and receives whatever the server decides to send. This approach is simple and works well for small real-time features, but it is less flexible because every client receives the same structure.

GraphQL subscriptions are more client-controlled because the client writes a subscription query and chooses which fields it wants to receive. For example, one client may subscribe to only the event name and task title, while another may ask for id, title, status, and created_at. This makes subscriptions feel more consistent with the rest of GraphQL, because queries, mutations, and subscriptions all use the same typed schema. The main difference is that REST WebSocket is usually message-based and server-defined, while GraphQL subscription is schema-based and client-selected.

## 3. If this task management system needed to scale to 10,000 simultaneous users, what specific technical challenges would your WebSocket broadcast approach face, and how might you address them?

If the system needed to support 10,000 simultaneous WebSocket users, the simple broadcast approach would face several technical challenges. The current implementation stores connected clients in a normal in-memory Python list. This works for a small assignment, but it would not scale well across multiple server processes or multiple machines. If one server has some clients and another server has other clients, a notification created on one server would not automatically reach users connected to the other server. Also, sending a message one by one to thousands of clients can become slow and can block resources if some clients have poor connections.

Another issue is reliability. If disconnected clients are not cleaned correctly, the server may waste memory and processing time. SQLite may also become a bottleneck for high write concurrency because it is not designed for many simultaneous writes. To address these problems, I would use a message broker such as Redis Pub/Sub, RabbitMQ, or Kafka so all backend instances can receive and forward events. I would also run multiple application instances behind a load balancer, use a production database such as PostgreSQL, add heartbeat/ping handling for WebSocket connections, and monitor memory, CPU, and connection counts.






# Reflection Türkçesi

## 1. REST uygulamasını GraphQL uygulamasına göre nerede daha doğal buldum? GraphQL bana nerede daha kullanışlı geldi?

Bu projeyi yaparken REST API kısmı bana özellikle temel işlemler için daha doğal ve anlaşılır geldi. Çünkü görev oluşturma, görevleri listeleme, durum güncelleme ve görev silme işlemleri HTTP metodlarıyla doğrudan eşleşiyordu. Örneğin yeni görev eklemek için `POST /tasks`, görevleri listelemek için `GET /tasks`, görevin durumunu güncellemek için `PATCH /tasks/{id}` ve görev silmek için `DELETE /tasks/{id}` kullandım. Bu yapı bana daha basit geldi çünkü her endpoint’in hangi işi yaptığını kolayca takip edebildim. Ayrıca FastAPI’nin `/docs` sayfası üzerinden endpointleri tek tek test etmek de hata bulmamı kolaylaştırdı. Frontend tarafında da `fetch()` kullanarak REST backend’e istek göndermek oldukça anlaşılırdı.

GraphQL kısmı ise ilk başta REST’e göre biraz daha karışık geldi. Çünkü type tanımları, query, mutation ve subscription yapısını ayrı ayrı kurmak gerekiyordu. Fakat mantığını anladıktan sonra GraphQL’in bazı yönlerinin daha esnek olduğunu gördüm. Özellikle client’ın hangi alanları almak istediğini kendisinin seçebilmesi kullanışlıydı. Mesela sadece `id`, `title` ve `status` alanlarını istemek mümkün oldu. REST’te backend hangi veriyi gönderirse genellikle onu alıyoruz, ama GraphQL’de ihtiyacımız olan veriyi daha net seçebiliyoruz. Bu yüzden bu projede REST bana küçük ve net CRUD işlemleri için daha doğal geldi, GraphQL ise veri seçimi ve esneklik açısından daha kullanışlı geldi.

## 2. GraphQL subscription ile REST WebSocket notification arasındaki farkı nasıl gördüm?

Bu projede hem REST WebSocket notification hem de GraphQL subscription yapısını gerçek zamanlı bildirim göndermek için kullandım. İkisinin amacı benzerdi: bir görev oluşturulduğunda, güncellendiğinde veya silindiğinde client tarafına anlık bilgi göndermek. REST tarafında WebSocket bağlantısı açtım ve `/ws/notifications` endpoint’i üzerinden bağlı olan istemcilere bildirim gönderdim. Örneğin bir görev eklendiğinde backend `task_created` olayıyla birlikte görev bilgisini JSON formatında frontend’e gönderdi. Frontend de bu gelen mesajı bildirim alanına yazdırdı.

REST WebSocket yapısı bana daha basit ve doğrudan geldi. Çünkü client sadece bağlantıyı açıyor ve sunucudan gelen mesajları dinliyor. Ancak burada mesajın formatını daha çok sunucu belirliyor. Yani client, gelen verinin şeklini çok fazla seçemiyor. Sunucu ne gönderirse client onu alıyor.

GraphQL subscription tarafında ise client’ın daha fazla kontrolü olduğunu gördüm. Çünkü subscription sorgusunda hangi alanların alınacağını client belirleyebiliyor. Örneğin sadece event adı ve task title istenebilir ya da id, status ve created_at gibi başka alanlar da eklenebilir. Bu yönüyle GraphQL subscription daha esnek bir yapı sağlıyor. Kısaca REST WebSocket daha basit ve mesaj tabanlı çalışırken, GraphQL subscription daha düzenli, şemaya bağlı ve client’ın seçim yapabildiği bir yapı sundu.

## 3. Bu sistem 10.000 eş zamanlı kullanıcıya çıksaydı WebSocket broadcast yaklaşımında ne gibi sorunlar olurdu?

Bu projede WebSocket bildirimlerini basit bir broadcast mantığıyla yaptım. Yani bağlı olan client’ları bir liste içinde tuttum ve görev oluşturma, güncelleme veya silme işlemlerinde bu listedeki kullanıcılara mesaj gönderdim. Bu yöntem küçük bir proje ve ödev için yeterli oldu. Fakat sistem 10.000 eş zamanlı kullanıcıya çıkarsa bu yapı ciddi sorunlar yaşayabilir.

İlk sorun, tek bir sunucunun çok fazla açık WebSocket bağlantısını yönetmek zorunda kalmasıdır. Her kullanıcı için açık bağlantı tutulduğu için bellek kullanımı artar. Ayrıca bir görev değiştiğinde mesajın binlerce kullanıcıya gönderilmesi gerekir. Bu da hem işlemciyi hem de ağ trafiğini zorlayabilir. Bazı kullanıcıların internet bağlantısı yavaşsa mesaj gönderme işlemleri gecikebilir ve sistem performansı düşebilir.

Bir diğer problem de birden fazla sunucu kullanıldığında ortaya çıkar. Eğer kullanıcıların bir kısmı farklı sunuculara bağlıysa, bir sunucuda oluşan bildirimin diğer sunuculardaki kullanıcılara da ulaşması gerekir. Basit Python listesiyle bunu yapmak mümkün değildir. Ayrıca bağlantısı kopan kullanıcılar doğru temizlenmezse sunucuda gereksiz bellek kullanımı oluşabilir. SQLite da çok fazla eş zamanlı yazma işlemi için uygun olmayabilir.

Bu sorunları çözmek için Redis Pub/Sub, RabbitMQ veya Kafka gibi mesajlaşma sistemleri kullanılabilir. Böylece bir sunucuda oluşan olay diğer sunuculara da iletilebilir. Ayrıca uygulama bir load balancer arkasında birden fazla sunucu ile çalıştırılabilir. Veritabanı olarak SQLite yerine PostgreSQL gibi daha güçlü bir sistem tercih edilebilir. WebSocket bağlantıları için de ping veya heartbeat mekanizması eklenerek kopan bağlantılar temizlenebilir. Bu şekilde proje daha fazla kullanıcıya hizmet verebilecek hale getirilebilir.





