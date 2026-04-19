import threading
from smtplib import SMTP
from email.mime.text import MIMEText

class EmailFrame: 
    def __init__(self, to: str, subject, text):
        self.to = to
        self.subject = subject
        self.text = text

class EmailQueue:
    def __init__(self):
        self.queue = []
    
    def enqueue(self, item: EmailFrame):
        self.queue.append(item)
    
    def dequeue(self):
        if self.is_empty():
            return None
        return self.queue.pop(0)
    
    def is_empty(self):
        return len(self.queue) == 0
    
    def peek(self):
        if self.is_empty():
            return None
        return self.queue[0]
    
    def size(self):
        return len(self.queue)

class EmailService:
    def __init__(self):
        self.emailQueue = EmailQueue()
        self.MAX_QUEUE_LIMIT = 10
        self.smtpProvider = "smtp.ethereal.email"
        self.smtpPort = 587
        self.smtpPassword = "yZPheQkMGZGewcpDrM"
        self.smtpUserName = "yvette.fadel@ethereal.email"
        self.isProcessing = False

    def addToQueue(self, to: str, subject: str, text: str):
        if self.emailQueue.size() >= self.MAX_QUEUE_LIMIT:
            print("A fila esta muito grande. Tente novamente mais tarde.")
            return 
        
        mail = EmailFrame(to, subject, text)
        self.emailQueue.enqueue(mail)
        
        threading.Thread(target=self.processMail).start()

    def processMail(self):
        if self.isProcessing:
            print("Já processando cadeia de e-mails")
            return
        self.isProcessing = True
        try:
            while not self.emailQueue.is_empty():
                email = self.emailQueue.peek()
                if email is None:
                    raise Exception("Objeto de e-mail nulo")
                self.sendMail(email.to, email.subject, email.text)
                self.emailQueue.dequeue()

        except Exception as err:
            print(f"Erro no processamento: {err}")
        finally:
            self.isProcessing = False

    def sendMail(self, to: str, subject: str, body: str):
        try: 
            smtpObject = SMTP(self.smtpProvider, self.smtpPort)
            smtpObject.ehlo()
            smtpObject.starttls()
            smtpObject.login(self.smtpUserName, self.smtpPassword)
            message = MIMEText(body, "plain", "utf-8")
            message["Subject"] = subject
            message["From"] = self.smtpUserName
            message["To"] = to
            smtpObject.sendmail(self.smtpUserName, to, message.as_string())
            smtpObject.quit()

            print("E-mail enviado com sucesso")
        except Exception as err: 
            print(f"Erro ao tentar enviar o e-mail: {err}")