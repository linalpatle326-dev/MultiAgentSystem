from langchain.agents import create_agent
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from tools import web_search ,scrape_website
import os
from dotenv import load_dotenv
load_dotenv()

llm=ChatGroq(model="openai/gpt-oss-20b",temperature=0)

#first agent

def build_search_agent():
    return create_agent(

        model=llm,
        tools=[web_search]
    )

#2nd agent


def build_reader_agent():
    return create_agent(
        model=llm,
        tools=[scrape_website]
    )

#writer chain

writer_prompt=ChatPromptTemplate.from_messages([
    ("system","You are a helpful AI assistant. You will be provided with context and a question. Use ONLY the provided context to answer the question. If the answer is not present in the context, say: 'I could not find the answer in the document.'"),

    ("human","""write a detailed research report on following topic below
    Topic:{topic}
    Research Gathered:{research}
    
    Structure the report as:
    -introduction
    -key findings
    -conclusion
    -sources(list of URLs used for research)
    be detailed ,factual and professional in your writing style. Use the research gathered to support your findings and conclusions. Ensure that the report is well-organized, coherent, and free of plagiarism. Use proper citations for any sources referenced in the report.
    """),
    ])
writer_chain=writer_prompt | llm | StrOutputParser()

#critic chain

critic_prompt =ChatPromptTemplate.from_messages([
    ("system","you are a sharp and constructive critic.be honest. You will be provided with a research report and a topic. Your task is to evaluate the report based on the following criteria: accuracy, clarity, depth of analysis, organization, and relevance to the topic. Provide specific feedback on each criterion, highlighting strengths and areas for improvement. If the report meets all criteria satisfactorily, acknowledge its quality. If there are deficiencies, provide actionable suggestions for enhancement."),
("human","""review the following research report and provide constructive feedback based on the criteria mentioned above.
Report:{report}

respond in this exact format:

Score:x/10
Strengths:
- ...
-...
Areas to improve:
- ...
-...
one line verdict:...
"""),
])

critic_chain=critic_prompt | llm | StrOutputParser()
