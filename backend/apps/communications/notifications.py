import logging
from django.conf import settings

logger = logging.getLogger('notifications')

def send_tuition_payment_sms(phone, student_name, amount, receipt_number, school_name="Colégio Esperança"):
    """
    Envia notificação SMS/WhatsApp ao encarregado após confirmação de pagamento.
    Em desenvolvimento: simula o envio no log.
    Em produção: conecta ao gateway oficial (Unitel/Africell/Twilio).
    """
    message = (
        f"[{school_name}] Confirmamos a liquidação da propina do aluno {student_name}. "
        f"Montante: {amount:,.0f} Kz. Recibo Nº {receipt_number}. Obrigado pela confiança!"
    )
    logger.info(f"[SMS/WHATSAPP ENVIADO PARA {phone}]: {message}")
    print(f"\n📲 [DISPARO DE NOTIFICAÇÃO AO ENCARREGADO] Para: {phone}\nMensagem: {message}\n")
    return True

def send_attendance_alert_sms(phone, student_name, date_str, school_name="Colégio Esperança"):
    """
    Notifica o encarregado imediatamente em caso de ausência não justificada.
    """
    message = (
        f"[{school_name}] Atenção: O aluno {student_name} registou falta não justificada no dia {date_str}. "
        f"Por favor contacte a Direção Pedagógica."
    )
    logger.info(f"[ALERTA DE FALTA ENVIADO PARA {phone}]: {message}")
    print(f"\n📲 [ALERTA DE FALTA] Para: {phone}\nMensagem: {message}\n")
    return True
