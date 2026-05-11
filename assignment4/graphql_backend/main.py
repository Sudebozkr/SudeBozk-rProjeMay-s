from fastapi import FastAPI  # FastAPI uygulamasını oluşturmak için kullanılır.
from fastapi.middleware.cors import CORSMiddleware  # Frontend veya GraphQL araçlarının erişimi için CORS desteği sağlar.
from strawberry.fastapi import GraphQLRouter  # Strawberry GraphQL şemasını FastAPI içine bağlar.

from database import init_db  # Sunucu başlarken veritabanı tablosunu oluşturmak için kullanılır.
from schema import schema  # GraphQL Query, Mutation ve Subscription tanımlarını içeren şemayı içe aktarır.

app = FastAPI(title="GraphQL Task API")  # GraphQL backend için FastAPI uygulamasını oluşturur.
graphql_app = GraphQLRouter(schema)  # Strawberry şemasını FastAPI router haline getirir.

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)  # Geliştirme ortamında farklı originlerden gelen isteklere izin verir.


@app.on_event("startup")
def startup_event():
    init_db()  # Sunucu başlarken GraphQL veritabanı tablosunun var olduğundan emin olur.


app.include_router(graphql_app, prefix="/graphql")  # GraphQL endpoint'ini /graphql adresine bağlar.
