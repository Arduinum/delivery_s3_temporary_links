from sqladmin import ModelView

from delivery_s3_temporary_links.database.models.buckets import FileGroups


class FileGroupsAdmin(ModelView, model=FileGroups):
    """Администрирование групп файлов."""

    name = 'FileGroup'
    name_plural = 'FileGroups'

    column_list = [
        FileGroups.file_id,
        FileGroups.group_id,
        FileGroups.created_at
    ]

    form_excluded_columns = [
        FileGroups.updated_at
    ]

    column_details_list = [
        FileGroups.file_id,
        FileGroups.group_id,
        FileGroups.created_at,
        FileGroups.file,
        FileGroups.group
    ]
