"""Validação de usuários, compartilhada entre cadastro, atualização e login."""
import re

from constants import EMAIL_PATTERN, MIN_PASSWORD_LENGTH, USER_ROLES
from exceptions import ConflictError, ValidationError

EMAIL_TAKEN_MESSAGE = 'Email já cadastrado'


def _is_valid_email(email):
    return isinstance(email, str) and re.match(EMAIL_PATTERN, email) is not None


def validate_role(role):
    if role not in USER_ROLES:
        raise ValidationError('Role inválido')
    return role


def validate_create(data, is_email_taken):
    if not data:
        raise ValidationError('Dados inválidos')
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    role = data.get('role', USER_ROLES[0])
    if not name:
        raise ValidationError('Nome é obrigatório')
    if not email:
        raise ValidationError('Email é obrigatório')
    if not password:
        raise ValidationError('Senha é obrigatória')
    if not isinstance(name, str):
        raise ValidationError('Nome inválido')
    if not _is_valid_email(email):
        raise ValidationError('Email inválido')
    if not isinstance(password, str) or len(password) < MIN_PASSWORD_LENGTH:
        raise ValidationError(f'Senha deve ter no mínimo {MIN_PASSWORD_LENGTH} caracteres')
    if is_email_taken(email):
        raise ConflictError(EMAIL_TAKEN_MESSAGE)
    validate_role(role)
    return {'name': name, 'email': email, 'password': password, 'role': role}


def validate_update(data, is_email_taken):
    """Devolve só os campos presentes; a ordem das checagens é a original."""
    if not data:
        raise ValidationError('Dados inválidos')
    changes = {}
    if 'name' in data:
        if not isinstance(data['name'], str):
            raise ValidationError('Nome inválido')
        changes['name'] = data['name']
    if 'email' in data:
        if not _is_valid_email(data['email']):
            raise ValidationError('Email inválido')
        if is_email_taken(data['email']):
            raise ConflictError(EMAIL_TAKEN_MESSAGE)
        changes['email'] = data['email']
    if 'password' in data:
        if not isinstance(data['password'], str) or len(data['password']) < MIN_PASSWORD_LENGTH:
            raise ValidationError('Senha muito curta')
        changes['password'] = data['password']
    if 'role' in data:
        changes['role'] = validate_role(data['role'])
    if 'active' in data:
        if not isinstance(data['active'], bool):
            raise ValidationError('Valor de active inválido')
        changes['active'] = data['active']
    return changes


def validate_login(data):
    if not data:
        raise ValidationError('Dados inválidos')
    email = data.get('email')
    password = data.get('password')
    if not email or not password or not isinstance(email, str) or not isinstance(password, str):
        raise ValidationError('Email e senha são obrigatórios')
    return email, password
