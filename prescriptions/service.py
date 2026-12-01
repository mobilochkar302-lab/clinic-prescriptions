from collections.abc import Iterable
from datetime import date

from prescriptions.models import Allergy, Patient, Prescription


class AllergyConflictError(Exception):
    """Виняток: спроба призначити препарат, що містить алерген пацієнта."""

    def __init__(self, patient_name: str, medication_name: str, allergen: str) -> None:
        self.patient_name = patient_name
        self.medication_name = medication_name
        self.allergen = allergen
        super().__init__(
            f"Неможливо призначити '{medication_name}' пацієнту {patient_name}: "
            f"виявлено алергію на компонент '{allergen}'."
        )


class PrescriptionService:
    """Сервіс управління алергіями та призначеннями препаратів."""

    def __init__(self) -> None:
        self._prescriptions: list[Prescription] = []

    def add_patient_allergy(
        self,
        patient: Patient,
        allergen: str,
        recorded_at: date,
        reaction: str = "Не вказано",
    ) -> Allergy:
        """Юз-кейс 1: Додати алергію пацієнту."""
        return patient.add_allergy(
            allergen=allergen,
            recorded_at=recorded_at,
            reaction=reaction,
        )

    def prescribe(
        self,
        patient: Patient,
        medication_name: str,
        active_substances: Iterable[str],
        dosage: str,
        duration_days: int,
        prescribed_at: date,
    ) -> Prescription:
        """Юз-кейс 2: Призначити препарат з перевіркою правила алергенів."""
        substances_tuple = tuple(s.strip() for s in active_substances if s.strip())
        conflict_allergen = patient.has_allergy_to(substances_tuple)
        if conflict_allergen is not None:
            raise AllergyConflictError(
                patient_name=patient.full_name,
                medication_name=medication_name,
                allergen=conflict_allergen,
            )

        prescription = Prescription(
            patient_id=patient.patient_id,
            medication_name=medication_name.strip(),
            active_substances=substances_tuple,
            dosage=dosage.strip(),
            duration_days=duration_days,
            prescribed_at=prescribed_at,
        )
        self._prescriptions.append(prescription)
        return prescription

    def get_patient_prescriptions(self, patient: Patient) -> list[Prescription]:
        """Юз-кейс 3: Показати всі призначення конкретного пацієнта."""
        return [
            p for p in self._prescriptions if p.patient_id == patient.patient_id
        ]