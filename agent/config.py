from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_community.utilities import SQLDatabase
from langchain_deepseek import ChatDeepSeek

load_dotenv()

db = SQLDatabase.from_uri("sqlite:///bank_database.db")
model = init_chat_model(temperature=0 , model="deepseek-v4-flash", model_provider="deepseek")