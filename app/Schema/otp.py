from pydantic import BaseModel , Field

class OtpLogin(BaseModel) :
    phone_number : str = Field(min_length=11 , max_length= 15) 
    otp_code : str = Field(min_length=6 , max_length=6)


class CreateOtp(BaseModel):
    phone_number : str = Field(min_length=11 , max_length= 15) 