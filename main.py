from datetime import date

from prescriptions import AllergyConflictError, Patient, PrescriptionService


def main() -> None:
    service = PrescriptionService()
    patient = Patient(patient_id="P-109", full_name="Коваленко Олена Сергіївна")
    today = date(2026, 11, 29)

    print(f"=== Пацієнт: {patient.full_name} (ID: {patient.patient_id}) ===\n")

    # Юз-кейс 1: Додати алергію пацієнту
    print("1. Реєстрація алергії пацієнту:")
    allergy = service.add_patient_allergy(
        patient=patient,
        allergen="Пеніцилін",
        recorded_at=date(2026, 5, 14),
        reaction="Кропив'янка",
    )
    print(
        f"   Додано алергію: {allergy.allergen} "
        f"(реакція: {allergy.reaction}, дата: {allergy.recorded_at})\n"
    )

    # Юз-кейс 2 (успішний): Призначити безпечний препарат
    print("2. Призначення безпечного препарату:")
    p1 = service.prescribe(
        patient=patient,
        medication_name="Азитроміцин-Дарниця",
        active_substances=["азитроміцин"],
        dosage="500 мг 1 раз на добу",
        duration_days=5,
        prescribed_at=today,
    )
    print(f"   Успішно призначено: {p1.medication_name} ({p1.dosage}, {p1.duration_days} дн.)\n")

    # Юз-кейс 2 (порушення правила): Спроба призначити препарат з алергеном
    print("3. Спроба призначити препарат, що містить алерген пацієнта:")
    try:
        service.prescribe(
            patient=patient,
            medication_name="Аугментин",
            active_substances=["амоксицилін", "пеніцилін", "клавуланова кислота"],
            dosage="875 мг / 125 мг 2 рази на добу",
            duration_days=7,
            prescribed_at=today,
        )
    except AllergyConflictError as err:
        print(f"   ВІДМОВА (очікуване порушення правила): {err}\n")

    # Юз-кейс 3: Показати призначення пацієнта
    print("4. Перелік чинних призначень пацієнта:")
    prescriptions = service.get_patient_prescriptions(patient)
    for idx, item in enumerate(prescriptions, start=1):
        substances = ", ".join(item.active_substances)
        print(
            f"   {idx}. {item.medication_name} [{substances}] — "
            f"{item.dosage}, курс {item.duration_days} дн. (від {item.prescribed_at})"
        )


if __name__ == "__main__":
    main()