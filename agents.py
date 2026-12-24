import os
from langchain_groq import ChatGroq
# from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate

MODEL_NAME = "openai/gpt-oss-20b"
# MODEL_NAME = 'gemini-3.5-flash'

## get LLM
def get_llm(model_name : str = MODEL_NAME , temp : float = 0.5):
    
    api_key = os.getenv("GROQ_API_KEY")
    # api_key = os.getenv("GOOGLE_API_KEY")
    
    llm  = ChatGroq(model=model_name, temperature=temp)
    # llm  = ChatGoogleGenerativeAI(model=model_name, temperature=temp)
    return llm

## Research Agent
RESEARCHER_PROMPT = ChatPromptTemplate.from_messages([
    {"role" : "system",
     "content" : """
       you are a Researcher Agent. Given a blog topic and target audience, produce a clear,structured research Include-
       1. 5-7 key points the blog should cover\n.
       2. Important facts, stats or examples for each point\n.
       3. Suggested angle or hook\n.
       Be concise. Use Bullwt points. Do NOT write the full blog yet
     """},
    {"role": "user",
     "content" : "Topic :{topic},  Audience : {audience}, {revision_hints}, write the research outline now."}
])


def researcher_agent(llm : ChatGroq , topic : str, audience: str, feedback : str = "")-> str:
    revision_hint = f"The Human provided this feedback on your previous research. please address it: {feedback}"
    
    if not feedback:
        revision_hint = "This is Your first attempt"
        
    chain = RESEARCHER_PROMPT | llm
    
    result = chain.invoke({
        "topic": topic,
        "audience": audience,
        "revision_hints" : revision_hint
    })
    
    return result


## writer prompt

WRITER_PROMPT = ChatPromptTemplate.from_messages([
    {"role" : "system",
     "content" : """
       you are a Blog writer Agent.Using the researcher notes provided , write a complete engaging blog post.
       Rules:
       1. Length: 500-800 words\n.
       2. structure: catchy title, intro hook, 3-5 sections with H2 headings, conclusion\n.
       3.Tone : clear, friendly, suited to the targeted audience\n.
       4. Use markdown formatting.
       5. Do not add a 'word count' line at the end
     """},
    {"role": "user",
     "content" : """
        Topic :{topic},  
        Audience : {audience},
        Research Notes :{research}
        Revision Hints : {revision_hints}.
        write the full blog now.
    """}
])

def writer_agent(llm : ChatGroq , topic : str, audience: str, research: str = "", feedback : str = "")-> str:
    revision_hint = f"The Human provided this feedback on your previous draft and asked for these changes: {feedback}. please apply these changes during writing the blog"
    
    if not feedback:
        revision_hint = "This is Your first attempt"
        
    chain = WRITER_PROMPT | llm
    
    result = chain.invoke({
        "topic": topic,
        "audience": audience,
        "research" : research,
        "revision_hints" : revision_hint
    })
    
    return result


EDITOR_PROMPT = ChatPromptTemplate.from_messages([
    {"role" : "system",
     "content" : """
       you are an Editor Agent-The final quality gate before publication.\n
       Take the draft anf produce the FINAL polished version. Specifically:\n
       -fix grammar, apelling, and awkward phrasing.\n
       -Tighten wordy sentences.\n
       - imporve flow and Transactions between sections.\n
       -make the Title and Intro more compelling if needed.\n
       -keep the same structure and markdown formatting.\n
       Output only the final polished blog post - no commentary.
       Rules:
      
     """},
    {"role": "user",
     "content" : """
        Topic :{topic},  
        Draft :{draft}
        
        Return the published blog post
    """}
])

def editor_agent(llm : ChatGroq, topic : str, draft: str = "")-> str:

    chain = EDITOR_PROMPT | llm
    
    result = chain.invoke({
        "topic": topic,
        "draft" : draft
    })
    
    return result

