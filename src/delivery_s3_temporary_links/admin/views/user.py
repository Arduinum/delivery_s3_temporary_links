from sqladmin import ModelView

from delivery_s3_temporary_links.database.models.users import User, Group


class UserAdmin(ModelView, model=User):
    """Администрирование пользователей."""

    name = 'User'
    name_plural = 'Users'
    can_create = False

    column_list = [
        User.username,
        User.email,
        User.is_admin,
        User.is_active,
        User.group_id,
        User.created_at
    ]

    form_excluded_columns = [
        User.passwd_hash,
        User.updated_at,
        User.user_projects
    ]

    column_details_list = [
        User.username,
        User.email,
        User.is_admin,
        User.is_active,
        User.group_id,
        User.created_at,
        User.user_projects
    ]


class GroupAdmin(ModelView, model=Group):
    """Администрирование групп."""

    name = 'Group'
    name_plural = 'Groups'

    column_list = [
        Group.name,
        Group.is_active,
        Group.created_at
    ]

    form_excluded_columns = [
        Group.updated_at,
        Group.file_groups
    ]

    column_details_list = [
        Group.name,
        Group.is_active,
        Group.created_at,
        Group.file_groups
    ]
