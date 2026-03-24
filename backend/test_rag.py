
import asyncio
import os
from dotenv import load_dotenv
load_dotenv()
from app.modules.job_coach.rag_engine import RAGEngine

async def test():
    print('Starting test')
    engine = RAGEngine()
    try:
        async for chunk in engine.answer_query_stream('what you give source reference in it .'):
            print('CHUNK:', chunk)
    except Exception as e:
        print('EXCEPTION:', e)
    print('Finished test')

asyncio.run(test())

