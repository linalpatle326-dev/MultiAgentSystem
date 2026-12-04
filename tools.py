from langchain.tools import tool
import requests
from bs4 import BeautifulSoup
from tavily import TavilyClient
import os
from dotenv import load_dotenv
import tavily

load_dotenv()

tavily_client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
@tool

def web_search(query:str) -> str:
    """ Search the web for recent and reliable information on a given topic.returns title,URLs and snippets of the top results. """
    results= tavily_client.search(query=query,max_results=5)

    out=[]
    for r in results['results']:
        out.append(f"Title: {r['title']}\nURL: {r['url']}\nSnippet: {r['content'][:300]}\n")

    return "\n".join(out)



@tool
def scrape_website(url: str) -> str:
    """ Scrape the content of a website and return the text. """
    try:
      response = requests.get(url,timeout=10, headers={'User-Agent': 'Mozilla/5.0'})
      soup = BeautifulSoup(response.text, 'html.parser')
      for script in soup(["script", "style","nav","footer","header"]):
        script.decompose()  # Remove these tags from the soup
      return soup.get_text(separator="\n", strip=True)[:3000]
  # Return the first 1000 characters of the text

    except Exception as e:
     return f"An error occurred while scraping the website: {str(e)}"
