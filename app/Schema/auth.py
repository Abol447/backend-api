from pydantic import BaseModel

class user_login(BaseModel):
    user_name : str 
    password : str

class refreshToken(BaseModel):
    refreshToken : str | None = None

class OtpRequest(BaseModel):
    phone_number: str
class Pass(BaseModel):
    pre_pass : str | None = None
    new_pass : str

class reset_password (BaseModel) : 
    new_pass : str