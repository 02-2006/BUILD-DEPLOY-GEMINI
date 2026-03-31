from langchain_community.utilities import WikipediaAPIWrapper
from langchain_community.tools.wikipedia.tool import WikipediaQueryRun

def get_wikipedia_tool():
    """Initializes and returns the Wikipedia search tool."""
    api_wrapper = WikipediaAPIWrapper(top_k_results=3, doc_content_chars_max=1000)
    return WikipediaQueryRun(api_wrapper=api_wrapper)
