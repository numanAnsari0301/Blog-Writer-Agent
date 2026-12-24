from pydantic import BaseModel

class BlogState(BaseModel):
    #user input
    topic : str = ""
    audience : str = "general readers"
    
    ## researcher field
    research : str =  ""
    research_feedback  : str = ""
    
    
    ## Writer
    draft : str = ""
    draft_feedback : str =  ""
    
    
    ## Editor Output
    final_blog : str =  ""
    
    
    ## metadata
    revision_count  : int = 0
    
    
    
    ## Graph ----------------------------------------------------
    #           START
    #             |
    #             v
    #        RESEARCHER
    #             |
    #             v
    #     HUMAN REVIEW (Research)
    #             |
    #       +-----+------+
    #       |            |
    #    Feedback      Approve
    #       |            |
    #       v            v
    #   RESEARCHER     WRITER
    #       |            |
    #       +            v
    #               HUMAN REVIEW
    
    #                 (Draft)
    #                    |
    #              +-----+------+
    #              |            |
    #           Feedback      Approve
    #              |            |
    #              v            v
    #            WRITER       EDITOR
    #                           |
    #                           v
    #                          END