from sqladmin import ModelView

from delivery_s3_temporary_links.database.models.project import Project, UserProject


class ProjectAdmin(ModelView, model=Project):
    """Администрирование проектов."""

    name = 'Project'
    name_plural = 'Projects'

    column_list = [
        Project.name,
        Project.description,
        Project.is_active,
        Project.created_at
    ]

    form_excluded_columns = [
        Project.updated_at,
        Project.user_projects
    ]

    column_details_list = [
        Project.name,
        Project.description,
        Project.is_active,
        Project.user_projects,
        Project.created_at
    ]



class UserProjectAdmin(ModelView, model=UserProject):
    """Администрирование проектов пользователя"""

    name = 'UserProject'
    name_plural = 'UserProjects'

    column_list = [
        UserProject.user_id,
        UserProject.project_id,
        UserProject.project,
        UserProject.user
    ]

    form_excluded_columns = [
        UserProject.updated_at
    ]
