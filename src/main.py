from fastapi import FastAPI
from routes import base, data,nlp
from helpers.config import get_settings
from motor.motor_asyncio import AsyncIOMotorClient
from stores.llm.LLMProviderFactory import LLMFactory
from stores.llm.templates.locales.template_parser import TemplateParser
from stores.vectordb.vectordbProviderFactory import VectorDBProviderFactory
from stores.llm.templates.locales.template_parser import TemplateParser
app = FastAPI()


@app.on_event('startup')
async def startup_spam():
    app.mongo_conn= AsyncIOMotorClient(get_settings().MONGODB_URL)
    app.db_client=app.mongo_conn[get_settings().MONGODB_DATABASE]
    
    app.llm_factory = LLMFactory(config=get_settings())
    app.vectordb_factory = VectorDBProviderFactory(config=get_settings())

    app.generation_client = app.llm_factory.create(
        provider=get_settings().GENERATION_BACKEND)
    app.generation_client.set_generation_model(get_settings().GENERATION_MODEL)

    app.embedding_client = app.llm_factory.create(
        provider=get_settings().EMBEDDING_BACKEND)
    app.embedding_client.set_embedding_model(get_settings().EMBEDDING_MODEL)


    app.template_parser=TemplateParser(get_settings().PRIMARY_LANG
                                       ,get_settings().DEFAULT_LANG)

    app.vector_db_client = app.vectordb_factory.create(
        provider_name=get_settings().VECTORDB_BACKEND)
    app.vector_db_client.connect()  # Connect to the vector database
    
@app.on_event('shutdown')
async def shutdown_spam():
    app.mongo_conn.close()
    app.vector_db_client.disconnect()  # Disconnect from the vector database

app.include_router(base.base_router)
app.include_router(data.data_router)  # Include the data router
app.include_router(nlp.nlp_router)  # Include the nlp router