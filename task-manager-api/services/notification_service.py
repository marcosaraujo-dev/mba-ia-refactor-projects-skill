import logging
import smtplib

from utils.clock import utc_now

logger = logging.getLogger(__name__)


class NotificationService:
    """Envio de e-mail de notificações. Credenciais vêm da configuração, nunca do código."""

    def __init__(self, settings):
        self.notifications = []
        self.email_host = settings.email_host
        self.email_port = settings.email_port
        self.email_user = settings.email_user
        self.email_password = settings.email_password

    def send_email(self, to, subject, body):
        try:
            with smtplib.SMTP(self.email_host, self.email_port) as server:
                server.starttls()
                server.login(self.email_user, self.email_password)
                server.sendmail(self.email_user, to, f'Subject: {subject}\n\n{body}')
            logger.info('Email enviado para %s', to)
            return True
        except (smtplib.SMTPException, OSError):
            logger.exception('Erro ao enviar email')
            return False

    def notify_task_assigned(self, user, task):
        subject = f'Nova task atribuída: {task.title}'
        body = (f"Olá {user.name},\n\nA task '{task.title}' foi atribuída a você.\n\n"
                f'Prioridade: {task.priority}\nStatus: {task.status}')
        self.send_email(user.email, subject, body)
        self.notifications.append({'type': 'task_assigned', 'user_id': user.id, 'task_id': task.id,
                                   'timestamp': utc_now()})

    def notify_task_overdue(self, user, task):
        subject = f'Task atrasada: {task.title}'
        body = f"Olá {user.name},\n\nA task '{task.title}' está atrasada!\n\nData limite: {task.due_date}"
        self.send_email(user.email, subject, body)

    def get_notifications(self, user_id):
        return [n for n in self.notifications if n['user_id'] == user_id]
