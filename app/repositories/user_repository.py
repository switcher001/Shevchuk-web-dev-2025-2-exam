from app.models import db, User, Role
from sqlalchemy.exc import IntegrityError


class UserRepository:

    @staticmethod
    def get_user_by_id(user_id):
        return User.query.get(user_id)

    @staticmethod
    def get_user_by_login(login):
        return User.query.filter_by(login=login).first()

    @staticmethod
    def create_user(login, password, last_name, first_name, middle_name=None, role_name='user'):
        try:
            role = Role.query.filter_by(name=role_name).first()
            if not role:
                return None, "Role not found"

            user = User(
                login=login,
                last_name=last_name,
                first_name=first_name,
                middle_name=middle_name,
                role_id=role.id
            )
            user.set_password(password)

            db.session.add(user)
            db.session.commit()
            return user, None
        except IntegrityError:
            db.session.rollback()
            return None, "User with this login already exists"
        except Exception as e:
            db.session.rollback()
            return None, str(e)

    @staticmethod
    def update_user(user_id, **kwargs):
        user = User.query.get(user_id)
        if not user:
            return None, "User not found"

        try:
            for key, value in kwargs.items():
                if hasattr(user, key) and key != 'id':
                    if key == 'password':
                        user.set_password(value)
                    else:
                        setattr(user, key, value)

            db.session.commit()
            return user, None
        except Exception as e:
            db.session.rollback()
            return None, str(e)

    @staticmethod
    def get_users_by_role(role_name):
        role = Role.query.filter_by(name=role_name).first()
        if not role:
            return []
        return User.query.filter_by(role_id=role.id).all()

    @staticmethod
    def get_role_by_name(role_name):
        return Role.query.filter_by(name=role_name).first()