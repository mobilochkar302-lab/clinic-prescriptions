from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import date


def _normalize(value: str) -> str:
    return value.strip().casefold()


@dataclass(frozen=True)
class Allergy:
    """Сутність алергії пацієнта на певну діючу речовину (алерген)."""

    allergen: str
    recorded_at: date
    reaction: str = "Не вказано"

    def __post_init__(self) -> None:
        if not self.allergen or not self.allergen.strip():
            raise ValueError("Назва алергену не може бути порожньою")

    def matches(self, substance: str) -> bool:
        """Перевіряє точний збіг діючої речовини з алергеном без урахування регістру."""
        return _normalize(self.allergen) == _normalize(substance)


@dataclass
class Patient:
    """Сутність пацієнта у контексті призначення ліків."""

    patient_id: str
    full_name: str
    _allergies: list[Allergy] = field(default_factory=list, repr=False)

    def __post_init__(self) -> None:
        if not self.patient_id or not self.patient_id.strip():
            raise ValueError("Ідентифікатор пацієнта не може бути порожнім")
        if not self.full_name or not self.full_name.strip():
            raise ValueError("ПІБ пацієнта не може бути порожнім")

    @property
    def allergies(self) -> tuple[Allergy, ...]:
        return tuple(self._allergies)

    def add_allergy(
        self,
        allergen: str,
        recorded_at: date,
        reaction: str = "Не вказано",
    ) -> Allergy:
        """Додає алергію пацієнту (без дублювання того самого алергену)."""
        for existing in self._allergies:
            if existing.matches(allergen):
                return existing
        allergy = Allergy(
            allergen=allergen.strip(),
            recorded_at=recorded_at,
            reaction=reaction.strip(),
        )
        self._allergies.append(allergy)
        return allergy

    def has_allergy_to(self, substances: Iterable[str]) -> str | None:
        """Повертає назву першого знайденого алергену зі списку речовин або None."""
        for substance in substances:
            for allergy in self._allergies:
                if allergy.matches(substance):
                    return allergy.allergen
        return None


@dataclass(frozen=True)
class Prescription:
    """Сутність призначення лікарського препарату."""

    patient_id: str
    medication_name: str
    active_substances: tuple[str, ...]
    dosage: str
    duration_days: int
    prescribed_at: date

    def __post_init__(self) -> None:
        if not self.medication_name or not self.medication_name.strip():
            raise ValueError("Назва препарату не може бути порожньою")
        if not self.active_substances:
            raise ValueError("Препарат повинен містити хоча б одну діючу речовину")
        if self.duration_days <= 0:
            raise ValueError("Тривалість прийому має бути більшою за 0 днів")