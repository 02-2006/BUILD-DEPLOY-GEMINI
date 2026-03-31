import json
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from tools import get_wikipedia_tool
from state import WorkflowState
import os

# Ensure API Key is available in environment
llm = ChatGoogleGenerativeAI(model="gemini-1.5-pro", temperature=0)

def root_agent(state: WorkflowState) -> WorkflowState:
    """
    Entry point. Captures user input, greets implicitly internally,
    and decides whether it is a Food Safety or Productivity workflow.
    """
    prompt_text = state["PROMPT"]
    
    classification_prompt = ChatPromptTemplate.from_messages([
        ("system", "You classify user queries. Classify the following query into either 'FOOD_SAFETY' or 'PRODUCTIVITY'. Output ONLY the exact word."),
        ("human", "{query}")
    ])
    
    chain = classification_prompt | llm
    mode = chain.invoke({"query": prompt_text}).content.strip().upper()
    
    if mode not in ["FOOD_SAFETY", "PRODUCTIVITY"]:
        mode = "FOOD_SAFETY" # Default
        
    return {"mode": mode, "research_data": None, "inspection_result": None, "final_response": None}

def comprehensive_researcher(state: WorkflowState) -> WorkflowState:
    """
    Gathers relevant factual context based on the PROMPT.
    """
    prompt_text = state["PROMPT"]
    wiki = get_wikipedia_tool()
    
    research_prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a research agent. Use the tools or your knowledge to output structured key facts relevant to the problem."),
        ("human", "{query}")
    ])
    
    # Try Wikipedia for context if it's searchable, else LLM knowledge
    try:
        wiki_results = wiki.run(prompt_text)
    except Exception:
        wiki_results = "No direct Wiki hits found."
    
    chain = research_prompt | llm
    analysis = chain.invoke({"query": f"Input: {prompt_text}\nContext: {wiki_results}"}).content
    
    return {"research_data": f"Wiki Data: {wiki_results}\n\nAnalysis: {analysis}"}

def food_safety_inspector(state: WorkflowState) -> WorkflowState:
    """
    Analyzes research data. 
    If FOOD_SAFETY, detects risks.
    If PRODUCTIVITY, converts to tasks.
    """
    mode = state.get("mode", "FOOD_SAFETY")
    research_info = state.get("research_data", "")
    prompt_text = state["PROMPT"]
    
    if mode == "FOOD_SAFETY":
        inspector_prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a Food Safety Inspector. Analyze the research data and the user query to detect risks (contamination, hygiene, storage, unsafe handling, expiry). Assign severity: LOW | MEDIUM | HIGH. Output strictly valid JSON with keys: issue, risk_level, explanation, recommendation."),
            ("human", "Query: {query}\nResearch: {research}")
        ])
    else:
        inspector_prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a Productivity Assistant. Convert the user query into a structured task list based on the research context. Output strictly valid JSON with keys: issue (summary of task), risk_level (priority: LOW|MEDIUM|HIGH), explanation (step-by-step), recommendation (scheduling/actions)."),
            ("human", "Query: {query}\nResearch: {research}")
        ])
        
    chain = inspector_prompt | llm
    response = chain.invoke({"query": prompt_text, "research": research_info}).content.strip()
    
    # Clean standard LLM markdown wrapper
    if response.startswith("```json"):
        response = response[7:-3]
    elif response.startswith("```"):
        response = response[3:-3]
        
    try:
        result_dict = json.loads(response)
    except Exception as e:
        result_dict = {
            "issue": "Error parsing inspector output.",
            "risk_level": "UNKNOWN",
            "explanation": f"Raw: {response}",
            "recommendation": "Manual review required."
        }
        
    return {"inspection_result": result_dict}

def response_formatter(state: WorkflowState) -> WorkflowState:
    """
    Takes inspection results and converts into clean user-facing response.
    Must not expose internal state. Removes system traces.
    """
    result = state.get("inspection_result", {})
    
    issue = result.get("issue", "N/A")
    risk = result.get("risk_level", "N/A")
    explanation = result.get("explanation", "N/A")
    rec = result.get("recommendation", "N/A")
    
    mode = state.get("mode", "FOOD_SAFETY")
    
    if mode == "PRODUCTIVITY":
        final_text = f"### Productivity & Task Plan\n\n**Task Summary:** {issue}\n**Priority Level:** {risk}\n\n**Step-by-Step Breakdown:**\n{explanation}\n\n**Recommended Actions/Schedule:**\n{rec}"
    else:
        final_text = f"### Food Safety Inspection Report\n\n**Detected Issue:** {issue}\n**Risk Severity:** {risk}\n\n**Detailed Explanation:**\n{explanation}\n\n**Recommended Action:**\n{rec}"
        
    return {"final_response": final_text}

def build_workflow():
    """Compiles the LangGraph state graph."""
    from langgraph.graph import StateGraph, END
    
    workflow = StateGraph(WorkflowState)
    
    workflow.add_node("root_agent", root_agent)
    workflow.add_node("comprehensive_researcher", comprehensive_researcher)
    workflow.add_node("food_safety_inspector", food_safety_inspector)
    workflow.add_node("response_formatter", response_formatter)
    
    workflow.set_entry_point("root_agent")
    workflow.add_edge("root_agent", "comprehensive_researcher")
    workflow.add_edge("comprehensive_researcher", "food_safety_inspector")
    workflow.add_edge("food_safety_inspector", "response_formatter")
    workflow.add_edge("response_formatter", END)
    
    return workflow.compile()
