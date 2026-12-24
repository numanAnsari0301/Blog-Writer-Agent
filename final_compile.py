from graph import (
    researcher_node,
    Human_review_research_node,
    writer_node, Human_review_draft_node,
    editor_node, route_after_draft_review,
    route_after_research_review
    )
from states import BlogState
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver


### build and complite the graph

def Build_blog_graph():
    builder = StateGraph(BlogState)
    
    ## add nodes
    builder.add_node('research', researcher_node)
    builder.add_node('review_research', Human_review_research_node)
    builder.add_node('writer', writer_node)
    builder.add_node('review_draft', Human_review_draft_node)
    builder.add_node('edit', editor_node)
    
    ## add edges
    builder.add_edge(START, 'research')
    builder.add_edge('research', 'review_research')
    builder.add_conditional_edges('review_research', route_after_research_review,{'research':'research', 'writer': 'writer'})
    builder.add_edge('writer', 'review_draft')
    builder.add_conditional_edges('review_draft', route_after_draft_review,{'writer': 'writer', 'edit': 'edit'})
    builder.add_edge('edit', END)
    
    
    ## add conditional edges
    
    graph = builder.compile(checkpointer=InMemorySaver())
    return graph