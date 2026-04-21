import re


def is_valid_cpf(cpf: str) -> bool:
    """Validate a Brazilian CPF number (format + check digits)."""
    cpf = re.sub(r"\D", "", cpf)

    if len(cpf) != 11 or cpf in [str(i) * 11 for i in range(10)]:
        return False

    # First check digit
    soma = sum(int(cpf[i]) * (10 - i) for i in range(9))
    digito1 = (soma * 10 % 11) % 10

    # Second check digit
    soma = sum(int(cpf[i]) * (11 - i) for i in range(10))
    digito2 = (soma * 10 % 11) % 10

    return digito1 == int(cpf[9]) and digito2 == int(cpf[10])


def is_valid_phone(phone: str) -> bool:
    """Validate a Brazilian phone number (11 digits, no formatting)."""
    return bool(re.fullmatch(r"\d{11}", phone))


def is_valid_email(email: str) -> bool:
    """Basic email format validation."""
    return bool(re.fullmatch(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$", email))
