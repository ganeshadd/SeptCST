from langgraph.graph import StateGraph
from openai import OpenAI

client =OpenAI(api_key="Your API KEY")

def call_llm(prompt):
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role":"user","content":prompt}
        ]
    )
    return response.choices[0].message.content

#Step 1: Research -Data
def research(state):
    query=state["query"]
    prompt=f"Find the top compettiros of Tesla in :{query}"
    print("Reseach is Done!")
    return{"data":call_llm(prompt)}

#Step 2: Analyze -Intelligence

def analyze(state):
    prompt=f"Analyze the strenghts and weakness of:{state['data']}"
    print("Analysis is Done!")
    return{"Analysis":call_llm(prompt)}

# Step 3 :Summarize 
def summarize(state):
    prompt=f"Summarize key Mobile market trends based on the folowwing analysis:{state['Analysis']}"
    print("Summarization is Done!")
    return{"Summary":call_llm(prompt)}

#Step 4 : Building the Graph
graph= StateGraph(dict)

# Adding the NOdes
graph.add_node("Research",research)
graph.add_node("Analyze",analyze)
graph.add_node("Summary",summarize)

#Define the flow
graph.set_entry_point("Research")
graph.add_edge("Research","Analyze")
graph.add_edge("Analyze","Summary")


#Step 5 : Execution
app = graph.compile()
result= app.invoke({"query":"Mobile Phones"})
print(result)
