from app.core.database import Base, engine
import app.models
from fastapi import FastAPI
from app.routers import access_router, user_router
from app.routers.role_router import router as role_router
from app.routers.user_router import router as user_router
from app.routers.auth_router import router as auth_router
from app.routers.otp_router import router as otp_router
from app.routers.student_router import router as student_router
from app.routers.teacher_router import router as teacher_router
from app.routers.category_router import router as category_router
from app.routers.course_router import router as course_router
from app.routers.upload import router as upload_router
from fastapi.staticfiles import StaticFiles
from app.routers.review_router import router as review_router
from app.routers.section_router import router as section_router
from app.routers.lesson import router as lesson_router
from app.routers.access_router import router as access_router
from app.routers.cart_course_router import router as cart_course_router
from app.routers.payment_route import router as payment_router
from app.routers.wishlist_router import router as whishlist_router
from app.routers.hero_router import router as hero_router
from app.routers.discount_router import router as discount_router
from app.routers.teacher_req_router import router as teacher_req_router
from app.routers.discount_course_router import router as discount_course_router
from app.routers.admin.course_router import router as admin_course_router
from app.routers.coupon_router import router as coupon_router
from app.routers.CourseFile_router import router as course_file_router
from app.routers.cart_router import router as cart_router
from app.routers.video_router import router as video_router

from app.routers.order_item_router import router as order_item_router
from app.routers.order_router import router as order_router
from app.routers.teacher_payment_profile_router import router as teacher_payment_profile_router
from app.routers.teacher_transaction_router import router as teacher_transaction_router
from app.routers.notification_router import router as notification_router

print("course_router imported")
from fastapi.middleware.cors import CORSMiddleware

Base.metadata.create_all(bind=engine)


app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(role_router)
app.include_router(user_router)
app.include_router(auth_router)
app.include_router(otp_router)
app.include_router(student_router)
app.include_router(teacher_router)
app.include_router(teacher_payment_profile_router)
app.include_router(teacher_transaction_router)
app.include_router(notification_router)
app.include_router(category_router)
app.include_router(course_router)
app.include_router(upload_router)
app.include_router(review_router)

app.include_router(section_router)
app.include_router(lesson_router)
app.include_router(access_router)
app.include_router(cart_course_router)
app.include_router(payment_router)
app.include_router(whishlist_router)
app.include_router(hero_router)
app.include_router(discount_router)
app.include_router(discount_course_router)
app.include_router(coupon_router)
app.include_router(course_file_router)
app.include_router(cart_router)
app.include_router(order_router)
app.include_router(order_item_router)
app.include_router(video_router)
app.include_router(admin_course_router)
app.include_router(teacher_req_router)
