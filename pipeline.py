from agents import build_search_agent, build_reader_agent, writer_chain, critic_chain
def run_research_pipeline(topic:str) ->dict:
     state={}

     #search agent working
     print("\n"+" ="*50)
     print("step 1 =search agent working")
     print("="*50+"\n")

     search_agent=build_search_agent()
     search_result=search_agent.invoke({
          "messages":[("user",f"search for recent and reliable information on the topic: {topic}")]

     })
     state['search_result']=search_result['messages'][-1].content


     print("\n search_result",state['search_result'])

     #step 2 = reader agent working
     print("\n"+" ="*50)
     print("step 2 =reader agent working")
     print("="*50+"\n")

     reader_agent=build_reader_agent()
     reader_result=reader_agent.invoke({
          "messages":[("user",f"based on the following search results, extract relevant information and summarize it in a structured format. Search Results: {state['search_result'][:1000]}"
                       )]
     })
     state['scraped_content']=reader_result['messages'][-1].content
     print("\n reader_result",state['scraped_content'])

     #step 3 = writer chain working
     print("\n"+" ="*50)
     print("step 3 =writer chain working")
     print("="*50+"\n")

     research_combined=(
          
          f"Search Results:\n{state['search_result']}\n\n"
          f"Scraped Content:\n{state['scraped_content']}"
     )

     state['report']=writer_chain.invoke({
            "topic":topic,
            "research":research_combined
         })
     print("\n report",state['report'])

     #critic chain working
     print("\n"+" ="*50)
     print("step 4 =critic chain working")
     print("="*50+"\n")

     state['feedback']=critic_chain.invoke({
          "report":state['report'],
          "topic":topic
     })

     print("\n feedback",state['feedback'])

     return state

if __name__=="__main__":
    topic=input("Enter the topic for research: ")
    run_research_pipeline(topic)