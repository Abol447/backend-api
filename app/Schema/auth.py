from pydantic import BaseModel

class user_login(BaseModel):
    user_name : str 
    password : str

class refreshToken(BaseModel):
    refreshToken : str

class Pass(BaseModel):
    pre_pass : str
    new_pass : str