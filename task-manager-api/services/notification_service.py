import logging
import smtplib

from utils.clock import utcnow

logger = logging.getLogger(__name__)


class NotificationService:
    """Envio de e-mails. A configuração SMTP é injetada; ainda não é chamado por nenhuma rota."""

    def __init__(self, host, port, user, password, smtp_factory=smtplib.SMTP):
        self.email_host = host
        self.email_port = port
        self.email_user = user
        self.email_password = password
        self.smtp_factory = smtp_factory
        self.notifications = []

    def send_email(self, to, subject, body):
        if not self.email_user or not self.email_password:
            logger.warning('SMTP não configurado; e-mail não enviado')
            return False
        try:
            with self.smtp_factory(self.email_host, self.email_port) as server:
                server.starttls()
                server.login(self.email_user, self.email_password)
                server.sendmail(self.email_user, to, f'Subject: {subject}\n\n{body}')
        except (smtplib.SMTPException, OSError):
            logger.exception('erro ao enviar e-mail')
            return False
        logger.info('e-mail enviado')
        return True

    def notify_task_assigned(self, user, task):
        subject = f'Nova task atribuída: {task.title}'
        body = (f"Olá {user.name},\n\nA task '{task.title}' foi atribuída a você.\n\n"
                f'Prioridade: {task.priority}\nStatus: {task.status}')
        self.send_email(user.email, subject, body)
        self.notifications.append({
            'type': 'task_assigned',
            'user_id': user.id,
            'task_id': task.id,
            'timestamp': utcnow(),
        })

    def notify_task_overdue(self, user, task):
        subject = f'Task atrasada: {task.title}'
        body = f"Olá {user.name},\n\nA task '{task.title}' está atrasada!\n\nData limite: {task.due_date}"
        self.send_email(user.email, subject, body)

    def get_notifications(self, user_id):
        return [item for item in self.notifications if item['user_id'] == user_id]
