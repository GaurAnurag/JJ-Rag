
import asyncio
import os
from dotenv import load_dotenv
load_dotenv()
from app.modules.job_coach.rag_engine import RAGEngine

async def test():
    engine = RAGEngine()
    async for chunk in engine.answer_query_stream('what you give source reference in it .'):
        print('CHUNK:', chunk)

asyncio.run(test())

