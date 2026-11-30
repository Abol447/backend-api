from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from fastapi import HTTPException

from app.Schema.course import CoursePublished
from app.service.course_service import CourseService


def test_unverified_teacher_cannot_publish_course():
    repository = Mock()
    repository.get.return_value = SimpleNamespace(
        teacher=SimpleNamespace(user_id=10, is_verified=False)
    )
    service = CourseService(teacher_service=Mock(), repo=repository, access_repo=Mock())

    with pytest.raises(HTTPException) as error:
        service.publish_course(Mock(), CoursePublished(course_id=5), user_id=10)

    assert error.value.status_code == 403
    assert "هویت مدرس" in error.value.detail
    repository.update.assert_not_called()
