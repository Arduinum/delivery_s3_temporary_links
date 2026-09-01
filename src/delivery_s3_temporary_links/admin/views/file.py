from sqladmin import ModelView

from delivery_s3_temporary_links.database.models.buckets import FileGroups, FileProjects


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


class FileProjectsAdmin(ModelView, model=FileProjects):
    """Администрирование проектов файлов."""

    name = 'FileProject'
    name_plural = 'FileProjects'

    column_list = [
        FileProjects.file_id,
        FileProjects.project_id,
        FileProjects.created_at
    ]

    form_excluded_columns = [
        FileGroups.updated_at
    ]

    column_details_list = [
        FileProjects.file_id,
        FileProjects.project_id,
        FileProjects.created_at,
        FileProjects.file,
        FileProjects.project
    ]
