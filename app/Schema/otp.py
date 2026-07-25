from pydantic import BaseModel , Field
from enum import Enum
from typing import Optional
class OtpPurpose(str, Enum):
    LOGIN = "LOGIN"
    CHANGE_PHONE = "CHANGE_PHONE"
    VERIFY_EMAIL = "VERIFY_EMAIL"
    RESET_PASSWORD = "RESET_PASSWORD"
class OtpLogin(BaseModel) :
    phone_number : str = Field(min_length=11 , max_length= 15) 
    otp_code : Optional[str] = Field(min_length=6 , max_length=6)
    purpose : OtpPurpose


class CreateOtp(BaseModel):
    phone_number : str = Field(min_length=11 , max_length= 15) 
    purpose : OtpPurpose

class OtpRequest(BaseModel):
    phone_number : str = Field(min_length=11 , max_length= 15) 
    otp_code : Optional[str] = Field(min_length=6 , max_length=6)
    
