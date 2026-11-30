from logging.config import fileConfig

from sqlalchemy import engine_from_config
from sqlalchemy import pool 
from app.core.database import DATABASE_URL, Base 
from alembic import context


# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config
config.set_main_option("sqlalchemy.url", DATABASE_URL)
# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# add your model's MetaData object here
# for 'autogenerate' support
# from myapp import mymodel
# target_metadata = mymodel.Base.metadata
from app.models.user import User
from app.models.role import Role
from app.models.otp_code import OtpCode
from app.models.StudentProfile import StudentProfile
from app.models.TeacherProfile import TeacherProfile
from app.models.teacher_payment_profile import TeacherPaymentProfile
from app.models.teacher_transaction import TeacherTransaction
from app.models.course import Course
from app.models.payment import Payment
from app.models.discount import Discount
from app.models.cart import Cart
from app.models.cart_course import CartCourse
from app.models.category import Category
from app.models.coupon_usage import CouponUsage
from app.models.coupon import Coupon 
from app.models.course_access import CourseAccess
from app.models.discount_course import DiscountCourse
from app.models.hero_section import HeroSection 
from app.models.section import CourseSection
from app.models.lesson import Lesson


target_metadata = Base.metadata

# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
