from crewai import Agent,Task,Process,Crew
import os

os.environ["OPENAI_API_KEY"]="Api_Key"


#Step 1: Research Agent
researcher =Agent(
    role ="Market reasearcher",
    goal ="Find out the top competitors fo Tesla",
    backstory="Expert in EV Market analysis with 10 years of experience",
    llm ="gpt-6-luna",
    verbose=True
)

#Step 2: Analysis Agent
analyst =Agent(
    role ="Business Analyst",
    goal ="Analyse the strengths and weakness",
    backstory="Strategy consultant with focus on competative analysis in Automotive industry ",
    llm ="gpt-4o-mini",
    verbose=True
)

#Step 3: Analysis Agent
summarizer =Agent(
    role ="Report Writer",
    goal ="Create a comprehensive report on the competative automotice landscape ",
    backstory="Professionalbusiness writer with experience in compiling complex information into clear actionable insights",
    llm ="gpt-4o-mini",
    verbose=True
)

#Step 4: Creating the Task
Researcher_task=Task(
    description="Identify tesla competitors",
    expected_output ="""
    competitors list and their vehicle list
    """,
    agent=researcher
)


#Step 4: Create a task for Analyst
Analyst_task=Task(
    description="Analyze the copetitors identified by researcher task also evaluate their potential strenghs and weakness",
    expected_output ="""
    competitors comparison with strengths and weakness
    """,
    agent=analyst,
    context=[Researcher_task]
)

#Step 4: Create a task for summarizer
Writer_task =Task(
    description="Prepare a professional buisness report on Tesla's competitors,Clearly identify the limmitations based on avaiable models",
    expected_output="""
    Compile a structured business report suitable for management audience
""",
agent=summarizer,
context=[Researcher_task,Analyst_task]

)


crew= Crew(
    agents =[researcher,analyst,summarizer],
    tasks=[Researcher_task,Analyst_task,Writer_task],
    process= Process.sequential,
    verbose=True
)

results=crew.kickoff()
print(results)