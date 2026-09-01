from sqladmin import Admin

from delivery_s3_temporary_links.admin.views.user import UserAdmin, GroupAdmin
from delivery_s3_temporary_links.admin.views.project import ProjectAdmin, UserProjectAdmin
from delivery_s3_temporary_links.admin.views.file import FileGroupsAdmin, FileProjectsAdmin
from delivery_s3_temporary_links.database.session import get_db
from delivery_s3_temporary_links.admin.auth_admin import AdminAuth
from delivery_s3_temporary_links.core.settings import settings


def setup_admin(app) -> None:
    """Создаёт админку и добавляет нужные view"""

    authentication_backend = AdminAuth(secret_key=settings.settings_app.secret.get_secret_value())

    admin = Admin(
        app,
        get_db().async_engine,
        authentication_backend=authentication_backend
    )

    admin.add_view(UserAdmin)
    admin.add_view(GroupAdmin)
    admin.add_view(ProjectAdmin)
    admin.add_view(UserProjectAdmin)
    admin.add_view(FileGroupsAdmin)
    admin.add_view(FileProjectsAdmin)
