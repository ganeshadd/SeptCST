## start  local LLM
## PDF Reader -100 Pages
## Chunking - 10*10
## Convert to Embeddings
## Vector DB
## LLM for processing extracted text
## conversation loop

from langchain_ollama import ChatOllama
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import HumanMessage, AIMessage

## 1.Start  local LLM
llm = ChatOllama(
    model="llama3.2:1b"
)
print ("Local LLM Started")

## 2. PDF Reader 
loader=PyPDFLoader("rag_intro.pdf")
pages=loader.load()
print(f"Total number of Pages:{len(pages)}")

## 3. Chunking 
text_splitter =RecursiveCharacterTextSplitter(chunk_size=100,chunk_overlap=50)
chunks =text_splitter.split_documents(pages)
print(f"Total number of chunks:{len(chunks)}")


## 4. Convert to Embeddings
embeddings = OllamaEmbeddings(model="nomic-embed-text")

## 5. Vector DB
vectorstore =Chroma.from_documents(documents=chunks,embedding=embeddings,persist_directory="./rag_demo")
retriever=vectorstore.as_retriever(
    #Maxima Marginal Retrieval/relevance
    search_type="mmr",
    search_kwargs={"k":3 ,
                   "fetch_k":20 ,
                   "lambda_mult":1.0
                   })
print("Vector DB created")



## 6. LLM for processing extracted text
prompt =ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant who provides the information in a structured way from the uploaded documents"),
    ("system","history:{history}"),
    ("system","context:{context}"),
    ("human","{input}")
])

chat_history=[]
print("\n PDF conversation RAG,(Type 'exit' to end the conversation)")

## conversation loop
while True:
    user_input=input("User: ")
    if user_input.lower()=="bye":
        print("Conversation Ended, See you soon.")
        break

    results = vectorstore.similarity_search_with_relevance_scores(
    user_input,
    k=3
    )

    
    for doc, score in results:
        print("\n Score:",round(score,3))
        print("Content",doc.page_content)

    relevant_docs=[
        doc
        for doc,score in results 
        if score>=0.50
    ]    

    retrieved_docs=retriever.invoke(user_input)    
    context ="\n".join([doc.page_content for doc in retrieved_docs])
    print(f"Retieved Context: \n {context}")

    chat_history.append(HumanMessage(content=user_input))
    response=llm.invoke(prompt.format(history=chat_history,context=context,input=user_input))
    chat_history.append(AIMessage(content=response.content))
    print(f"Assitant: {response.content}")

    




