from langchain_ollama import ChatOllama

llm = ChatOllama(model="llama3.2:3b", temperature=0.1)
try:
    res = llm.invoke("Hello")
    print('SUCCESS:', res)
except Exception as e:
    import traceback
    traceback.print_exc()
    print('EXCEPTION:', e)
