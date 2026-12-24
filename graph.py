from langgraph.types import interrupt

from states import BlogState
from agents import writer_agent,researcher_agent,editor_agent,get_llm
from typing import Literal


MAX_REVISION = 3

##### 
def researcher_node(state: BlogState):
    """Researcher Agent generates (or revises) the research outline """
    llm = get_llm()
    research_data = researcher_agent(
        llm=llm,
        topic=state.topic,
        audience=state.audience, 
        feedback=state.research_feedback
        )
    # state.research = research_data.content[0]['text']
    state.research = research_data.content
    state.research_feedback = ""
    return state
    
    
def Human_review_research_node(state: BlogState):
    """Pause and ask the human to approve the research or send the feedback"""
    decision = interrupt({
        "stage": " researcher_review" ,
        "research": state.research,
        "instructions": (
            "Reply with 'approve' to continue to writing"
            "or describe what to change to send it back to the researcher."
        )
    })
    if isinstance(decision,dict):
        action = decision.get("action","approve")
        feedback = decision.get("feedback", "")
    else:
        text = str(decision)
        action = 'approve' if  text.lower() in ['approve', 'approved', 'ok', 'yes','continue', 'process', ""] else "revise"
        feedback = "" if action == 'approve' else text
        
    state.research_feedback = feedback
    return state



def writer_node(state: BlogState):
    """Writer Agent produce the full draft blog (or revise it) """
    llm = get_llm()
    draft_data = writer_agent(
        llm=llm,
        topic=state.topic,
        audience=state.audience, 
        feedback=state.draft_feedback
        )
    # state.draft = draft_data.content[0]['text']
    state.draft = draft_data.content
    state.draft_feedback = ""
    return state


def Human_review_draft_node(state: BlogState):
    """Pause and ask the human to approve the draft or send the feedback"""
    
    decision = interrupt({
        "stage": " draft_review" ,
        "draft": state.draft,
        "instructions": (
            "Reply with 'approve' to continue to send  the editor"
            "or describe what to change to send it back to the writer."
        )
    })
    if isinstance(decision,dict):
        action = decision.get("action","approve")
        feedback = decision.get("feedback", "")
    else:
        text = str(decision)
        action = 'approve' if  text.lower() in ['approve', 'approved', 'ok', 'yes','continue', 'process', ""] else "revise"
        feedback = "" if action == 'approve' else text
        
    state.draft_feedback = feedback
    if feedback:
        state.revision_count += 1
    return state



def editor_node(state: BlogState):
    llm = get_llm()
    final = editor_agent(
        llm = llm,
        topic=state.topic,
        draft = state.draft
    )
    
    # state.final_blog = final.content[0]['text']
    state.final_blog = final.content
    return state



## conditional edges

# route after the researcher review node
def route_after_research_review(state: BlogState)-> Literal['research', 'writer']:
    if state.research_feedback:
        return "research"
    else:
        return "writer"


# route after the draft review node
def route_after_draft_review(state: BlogState)-> Literal['writer', 'edit']:
    if state.draft_feedback and state.revision_count < MAX_REVISION:
            return "writer"
    else:
        return "edit"
