from datetime import date

import pytest

from prescriptions import (
    AllergyConflictError,
    Patient,
    PrescriptionService,
)


def test_add_allergy_to_patient():
    """Юз-кейс 1: успішне додавання алергії пацієнту."""
    service = PrescriptionService()
    patient = Patient(patient_id="P-1", full_name="Іваненко Петро")
    recorded = date(2026, 3, 10)

    allergy = service.add_patient_allergy(
        patient=patient,
        allergen="Лідокаїн",
        recorded_at=recorded,
        reaction="Набряк",
    )

    assert len(patient.allergies) == 1
    assert allergy.allergen == "Лідокаїн"
    assert allergy.recorded_at == recorded


def test_prescribe_safe_medication():
    """Юз-кейс 2: успішне призначення препарату, якщо алергенів немає."""
    service = PrescriptionService()
    patient = Patient(patient_id="P-2", full_name="Сидоренко Марія")
    service.add_patient_allergy(patient, "Пеніцилін", date(2026, 1, 15))

    prescription = service.prescribe(
        patient=patient,
        medication_name="Ібупрофен",
        active_substances=["ібупрофен"],
        dosage="400 мг при болю",
        duration_days=3,
        prescribed_at=date(2026, 11, 29),
    )

    assert prescription.medication_name == "Ібупрофен"
    assert prescription.patient_id == "P-2"


def test_get_patient_prescriptions_filters_by_patient():
    """Юз-кейс 3: показ призначень повертає записи лише обраного пацієнта."""
    service = PrescriptionService()
    patient_a = Patient(patient_id="P-10", full_name="Мельник Андрій")
    patient_b = Patient(patient_id="P-20", full_name="Бойко Оксана")
    dt = date(2026, 11, 29)

    service.prescribe(patient_a, "Парацетамол", ["парацетамол"], "500 мг", 3, dt)
    service.prescribe(patient_b, "Цефтріаксон", ["цефтріаксон"], "1 г", 7, dt)
    service.prescribe(patient_a, "Лоратадин", ["лоратадин"], "10 мг", 10, dt)

    result_a = service.get_patient_prescriptions(patient_a)

    assert len(result_a) == 2
    assert [p.medication_name for p in result_a] == ["Парацетамол", "Лоратадин"]


def test_prescribe_with_allergen_raises_conflict_error():
    """Порушення правила: призначення препарату з алергеном викликає AllergyConflictError."""
    service = PrescriptionService()
    patient = Patient(patient_id="P-3", full_name="Ткаченко Ігор")
    service.add_patient_allergy(patient, "Аспірин", date(2026, 2, 20))

    with pytest.raises(AllergyConflictError) as exc_info:
        service.prescribe(
            patient=patient,
            medication_name="Цитрамон",
            active_substances=["парацетамол", "аспірин", "кофеїн"],
            dosage="1 таблетка",
            duration_days=2,
            prescribed_at=date(2026, 11, 29),
        )

    assert exc_info.value.allergen == "Аспірин"
    assert service.get_patient_prescriptions(patient) == []


def test_boundary_case_insensitive_and_whitespace_allergen_match():
    """Граничний випадок: однаковий алерген у різному регістрі та з пробілами блокується."""
    service = PrescriptionService()
    patient = Patient(patient_id="P-4", full_name="Кравчук Наталія")
    service.add_patient_allergy(patient, "  Пеніцилін ", date(2026, 4, 1))

    with pytest.raises(AllergyConflictError):
        service.prescribe(
            patient=patient,
            medication_name="Амоксил",
            active_substances=["амоксицилін", "ПЕНІЦИЛІН"],
            dosage="500 мг",
            duration_days=5,
            prescribed_at=date(2026, 11, 29),
        )


def test_boundary_similar_substance_name_is_not_blocked():
    """Граничний випадок: схожа назва речовини ('пеніциламін' vs 'пеніцилін') не є алергеном."""
    service = PrescriptionService()
    patient = Patient(patient_id="P-5", full_name="Лисенко Олег")
    service.add_patient_allergy(patient, "пеніцилін", date(2026, 4, 1))

    prescription = service.prescribe(
        patient=patient,
        medication_name="Купреніл",
        active_substances=["пеніциламін"],
        dosage="250 мг",
        duration_days=30,
        prescribed_at=date(2026, 11, 29),
    )

    assert prescription.medication_name == "Купреніл"