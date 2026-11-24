## start  local LLM
## PDF Reader,Word,txt,.md
## Chunking - 10*10
## Convert to Embeddings
## Vector DB
## LLM for processing extracted text
## conversation loop

import os
from langchain_ollama import ChatOllama
from langchain_community.document_loaders import PyPDFLoader, TextLoader,UnstructuredWordDocumentLoader,UnstructuredFileLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import HumanMessage, AIMessage

## 1.Start  local LLM
llm = ChatOllama(
    model="deepseek-r1:1.5b"
)
print ("Local LLM Started")

## 2. Load all the files from the folder
DATA_PATH ="./Knowledge"
documents=[]
for file in os.listdir(DATA_PATH):
    print(f"Processing file :{file}")

    #For Processing the PDF
    if file.endswith(".pdf"):
        loader=PyPDFLoader(os.path.join(DATA_PATH,file))
        documents.extend(loader.load())
    #For Processing the text
    if file.endswith(".txt"):
        loader=TextLoader(os.path.join(DATA_PATH,file))
        documents.extend(loader.load()) 

    #For Processing the docx
    if file.endswith(".docx"):
        loader=UnstructuredWordDocumentLoader(os.path.join(DATA_PATH,file))
        documents.extend(loader.load()) 
     #For Processing the .md
    if file.endswith(".md"):
        loader=UnstructuredFileLoader(os.path.join(DATA_PATH,file))
        documents.extend(loader.load())
    else:
        print(f"Unsupported file format: {file}")
print(f"loaded {len(documents)} documents from the folder")

## 3. Chunking 
text_splitter =RecursiveCharacterTextSplitter(chunk_size=100,chunk_overlap=50)
chunks =text_splitter.split_documents(documents)
print(f"Total number of chunks:{len(chunks)} from {len(documents)} documents")

noOfDocuments= len(documents)

## 4. Convert to Embeddings
embeddings = OllamaEmbeddings(model="nomic-embed-text")

## 5. Vector DB
vectorstore =Chroma.from_documents(documents=chunks,embedding=embeddings,persist_directory="./multiRAG_demo")
retriever=vectorstore.as_retriever(search_kwargs={"k":2})
print("Vector DB created")

## 6. LLM for processing extracted text
prompt =ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant who provides the information in a structured way from the uploaded documents"),
    ("system","history:{history}"),
    ("system","context:{context}"),
    ("human","{input}")
])

chat_history=[]
print("\n Multiple files conversation RAG,(Type 'exit' to end the conversation)")

## 7. Conversation loop
while True:
    #Take User Input
    user_input=input("User: ")
    if user_input.lower()=="bye":
        print("Conversation Ended, See you soon.")
        break
    #Building Context
    retrieved_docs=retriever.invoke(user_input)
    context ="\n".join([doc.page_content for doc in retrieved_docs])
    print(f"Retieved Context: \n {context}")

    #Building chat history with user input
    chat_history.append(HumanMessage(content=user_input))
    
    #Building input for prompt chat template
    response=llm.invoke(prompt.format(history=chat_history,context=context,input=user_input))

    #Building chat history with LLM response
    chat_history.append(AIMessage(content=response.content))

    #Print response content
    print(f"Assitant: {response.content}")
