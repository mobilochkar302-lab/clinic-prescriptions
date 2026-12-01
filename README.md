# Практикум 04. Проєктування модуля медичної системи
**Дисципліна:** Принципи побудови програмних систем  
**Варіант:** 9 — Призначення препаратів  

---

## 1. Постановка задачі та предметна область
Модуль забезпечує ведення алергологічного анамнезу пацієнта та контроль безпеки під час призначення лікарських препаратів.

* **Сутності:** Пацієнт (`Patient`), Алергія (`Allergy`), Призначення (`Prescription`), Сервіс призначень (`PrescriptionService`).
* **Бізнес-правило:** Препарат, що містить алерген пацієнта, не призначається (генерується виняток `AllergyConflictError`).
* **Юз-кейси:**
  1. Додати алергію пацієнту.
  2. Призначити препарат.
  3. Показати призначення пацієнта.

---

## 2. Діаграма класів UML

```mermaid
classDiagram
    class AllergyConflictError {
        <<Exception>>
    }

    class Allergy {
        +allergen: str
        +reaction: str
        +recorded_at: date
        +matches(substance: str) bool
    }

    class Patient {
        +patient_id: str
        +full_name: str
        -_allergies: list~Allergy~
        +allergies() tuple~Allergy, ...~
        +add_allergy(allergen: str, recorded_at: date, reaction: str) Allergy
        +has_allergy_to(substances: Iterable~str~) str | None
    }

    class Prescription {
        +patient_id: str
        +medication_name: str
        +active_substances: tuple~str, ...~
        +dosage: str
        +duration_days: int
        +prescribed_at: date
    }

    class PrescriptionService {
        -_prescriptions: list~Prescription~
        +add_patient_allergy(patient: Patient, allergen: str, recorded_at: date, reaction: str) Allergy
        +prescribe(patient: Patient, medication_name: str, active_substances: Iterable~str~, dosage: str, duration_days: int, prescribed_at: date) Prescription
        +get_patient_prescriptions(patient: Patient) list~Prescription~
    }

    Patient "1" *-- "0..*" Allergy : має алергії
    Prescription "*" --> "1" Patient : виписано для
    PrescriptionService "1" o-- "0..*" Prescription : зберігає
    PrescriptionService ..> Patient : перевіряє
    PrescriptionService ..> AllergyConflictError : генерує