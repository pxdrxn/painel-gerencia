"""
Employees Schemas — Modelos de request/response.
===================================================
"""

from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, field_validator


def _validate_cpf(v: str | None) -> str | None:
    """
    Valida o CPF e devolve no formato 000.000.000-00.

    Aceita com ou sem máscara (ex.: "12345678909" ou "123.456.789-09").
    String vazia vira None (remove o CPF).
    """
    if not v or not v.strip():
        return None

    import re

    v = v.strip()
    if not re.match(r"^(\d{3}\.\d{3}\.\d{3}-\d{2}|\d{11})$", v):
        raise ValueError("CPF deve estar no formato 000.000.000-00")

    # Algoritmo de validação de CPF
    cpf_digits = [int(digit) for digit in v if digit.isdigit()]
    if len(cpf_digits) != 11 or len(set(cpf_digits)) == 1:
        raise ValueError("CPF inválido")

    # Primeiro dígito
    soma1 = sum(cpf_digits[i] * (10 - i) for i in range(9))
    digito1 = (soma1 * 10) % 11
    if digito1 == 10:
        digito1 = 0
    if digito1 != cpf_digits[9]:
        raise ValueError("CPF inválido")

    # Segundo dígito
    soma2 = sum(cpf_digits[i] * (11 - i) for i in range(10))
    digito2 = (soma2 * 10) % 11
    if digito2 == 10:
        digito2 = 0
    if digito2 != cpf_digits[10]:
        raise ValueError("CPF inválido")

    d = "".join(str(x) for x in cpf_digits)
    return f"{d[:3]}.{d[3:6]}.{d[6:9]}-{d[9:]}"


class EmployeeCreate(BaseModel):
    """Dados para cadastrar um funcionário."""
    name: str
    position: str  # atendente | panfletista | analista | gerente | supervisor
    hire_date: date
    cpf: str | None = None
    phone: str | None = None
    email: str | None = None
    unit_id: UUID | None = None
    start_date: date | None = None
    termination_date: date | None = None
    status: str = "ativo"
    observations: str | None = None
    absences: int = 0
    medical_leaves: int = 0
    cnpj: str | None = None
    rescision_value: float | None = None
    rescision_type: str | None = None
    rescision_status: str | None = None
    rescision_notes: str | None = None

    @field_validator("cpf")
    @classmethod
    def validate_cpf(cls, v: str | None) -> str | None:
        """Valida formato do CPF (000.000.000-00) e os dígitos verificadores."""
        return _validate_cpf(v)

    @field_validator("position")
    @classmethod
    def validate_position(cls, v: str) -> str:
        """Valida que o cargo é um dos valores permitidos."""
        allowed = {"atendente", "panfletista", "analista", "gerente", "supervisor"}
        if v not in allowed:
            raise ValueError(f"Cargo inválido. Permitidos: {allowed}")
        return v


class EmployeeUpdate(BaseModel):
    """Dados para atualizar um funcionário (todos opcionais)."""
    name: str | None = None
    phone: str | None = None
    email: str | None = None
    position: str | None = None
    cpf: str | None = None
    unit_id: UUID | None = None
    start_date: date | None = None
    hire_date: date | None = None
    termination_date: date | None = None
    status: str | None = None
    observations: str | None = None
    absences: int | None = None
    medical_leaves: int | None = None
    available_unit_ids: list[UUID] | None = None
    cnpj: str | None = None
    rescision_value: float | None = None
    rescision_type: str | None = None
    rescision_status: str | None = None
    rescision_notes: str | None = None

    @field_validator("cpf")
    @classmethod
    def validate_cpf(cls, v: str | None) -> str | None:
        return _validate_cpf(v)

    @field_validator("position")
    @classmethod
    def validate_position(cls, v: str | None) -> str | None:
        if v is None:
            return v
        allowed = {"atendente", "panfletista", "analista", "gerente", "supervisor"}
        if v not in allowed:
            raise ValueError(f"Cargo inválido. Permitidos: {allowed}")
        return v

    @field_validator("status")
    @classmethod
    def validate_status(cls, v: str | None) -> str | None:
        if v is None:
            return v
        allowed = {"ativo", "inativo", "ferias", "afastado"}
        if v not in allowed:
            raise ValueError(f"Status inválido. Permitidos: {allowed}")
        return v


class EmployeeResponse(BaseModel):
    """Dados completos do funcionário."""
    id: UUID
    name: str
    position: str
    hire_date: date
    status: str
    created_at: datetime
    updated_at: datetime
    cpf: str | None = None
    phone: str | None = None
    email: str | None = None
    unit_id: UUID | None = None
    unit_name: str | None = None  # Populated via join
    start_date: date | None = None
    termination_date: date | None = None
    observations: str | None = None
    absences: int = 0
    medical_leaves: int = 0
    available_unit_ids: list[str] = []
    cnpj: str | None = None
    rescision_value: float | None = None
    rescision_type: str | None = None
    rescision_status: str | None = None
    rescision_notes: str | None = None

    model_config = {"from_attributes": True}


class EmployeeListResponse(BaseModel):
    """Item da lista de funcionários (resumido para tabela)."""
    id: UUID
    name: str
    position: str
    status: str
    hire_date: date
    cpf: str | None = None
    unit_id: UUID | None = None
    unit_name: str | None = None
    start_date: date | None = None
    termination_date: date | None = None
    absences: int = 0
    medical_leaves: int = 0
    available_unit_ids: list[str] = []
    observations: str | None = None
    cnpj: str | None = None
    rescision_value: float | None = None
    rescision_type: str | None = None
    rescision_status: str | None = None
    rescision_notes: str | None = None

    model_config = {"from_attributes": True}


class EmployeeStatusCount(BaseModel):
    """Contagem de funcionários por status (para dashboard)."""
    ativo: int = 0
    inativo: int = 0
    ferias: int = 0
    afastado: int = 0
    total: int = 0
