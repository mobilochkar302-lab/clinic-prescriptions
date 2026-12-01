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
```
### Опис архітектурних рішень
* **Принцип приховування інформації та SRP:** перевірка сумісності діючих речовин препарату з алергенами пацієнта інкапсульована в методах `Patient.has_allergy_to()` та `Allergy.matches()`. Класи модуля не залежать від консольного вводу/виводу та системного годинника (`date` передається явно).
* **Зв'язки між класами:** використано композицію (`Patient` — `Allergy`), агрегацію (`PrescriptionService` — `Prescription`), асоціацію (`Prescription` — `Patient`) та залежності (`PrescriptionService` від `Patient` та `AllergyConflictError`).

---

## 3. Структура проєкту
* `prescriptions/models.py` — доменні моделі `Allergy`, `Patient`, `Prescription`.
* `prescriptions/service.py` — клас винятку `AllergyConflictError` та сервіс `PrescriptionService`.
* `prescriptions/__init__.py` — публічний інтерфейс модуля.
* `main.py` — демонстрація виконання всіх трьох юз-кейсів та обробки порушення правила.
* `tests/test_prescriptions.py` — набір unit-тестів на `pytest`.
* `Dockerfile` та `.dockerignore` — опис збирання Docker-образу без тестових і службових файлів.
* `.github/workflows/ci.yml` — конвеєр неперервної інтеграції GitHub Actions.

---

## 4. Запуск та тестування

```bash
# Демонстрація роботи трьох юз-кейсів
py main.py

# Запуск unit-тестів
py -m pytest -v
```
---

## 5. CI

Для автоматичної перевірки коду та збирання контейнера в репозиторії налаштовано конвеєр неперервної інтеграції на базі **GitHub Actions** (`.github/workflows/ci.yml`), який запускається при кожному `push` та `pull_request` у гілку `main`.

### Контейнеризація (`Dockerfile` та `.dockerignore`)
* Образ базується на офіційному легкому образі `python:3-slim`.
* До образу копіюються лише пакет `prescriptions/` та демонстраційний скрипт `main.py` — тести (`tests/`), документація (`*.md`), конфігурація Git/GitHub та кеш виключені через `.dockerignore`.
* Точка входу (`CMD ["python", "main.py"]`) виконує демонстраційний сценарій і виводить результат у стандартний потік виводу.

Локальне збирання та запуск контейнера:
```bash
docker build -t clinic-prescriptions .
docker run --rm clinic-prescriptions
```

### Стадії конвеєра GitHub Actions
1. **`test`** — розгортає середовище Python 3.12 на `ubuntu-latest`, встановлює `pytest` і запускає модульні тести (`pytest -v`).
2. **`build`** — запускається лише після успішного завершення стадії `test` (`needs: test`), збирає Docker-образ з `Dockerfile` та виконує його одноразовий запуск (`docker run --rm clinic-prescriptions:ci`) для перевірки працездатності в контейнері.