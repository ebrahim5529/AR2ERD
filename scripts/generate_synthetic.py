#!/usr/bin/env python3
"""
Hybrid template-based AR2ERD sample generator.

Builds Arabic requirement text incrementally so evidence offsets stay exact.
"""

from __future__ import annotations

import argparse
import json
import random
from copy import deepcopy
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "data" / "annotated"
EXAMPLES_DIR = ROOT / "examples"


class TextBuilder:
    def __init__(self) -> None:
        self._parts: list[str] = []
        self._len = 0

    def add(self, s: str) -> tuple[int, int]:
        start = self._len
        self._parts.append(s)
        self._len += len(s)
        return start, self._len

    def text(self) -> str:
        return "".join(self._parts)


def evidence(
    source_text: str,
    start: int,
    end: int,
    method: str = "explicit",
    rule: str | None = None,
) -> dict[str, Any]:
    return {
        "source_text": source_text,
        "start_char": start,
        "end_char": end,
        "extraction_method": method,
        "inference_rule": rule,
        "confidence": None,
    }


@dataclass
class AttrSpec:
    name_ar: str
    name_en: str
    mention: str
    data_type: str = "string"
    is_pk: bool = False
    connector: str = ""  # prefix before mention inside attribute list


@dataclass
class EntitySpec:
    name_ar: str
    name_en: str
    plural: str
    attributes: list[AttrSpec]


@dataclass
class RelSpec:
    name_ar: str
    name_en: str
    cardinality: str  # 1:N or M:N
    src_idx: int
    tgt_idx: int
    phrase: str
    reverse_phrase: str | None = None


@dataclass
class Scenario:
    scenario_id: str
    domain: str
    complexity: str
    system_ar: str
    entities: list[EntitySpec]
    relationships: list[RelSpec] = field(default_factory=list)
    underspecified: bool = False  # no invented PK / sparse attrs


# ---------------------------------------------------------------------------
# Domain scenarios (base templates)
# ---------------------------------------------------------------------------

SCENARIOS: list[Scenario] = [
    Scenario(
        "EDU_REG",
        "education",
        "beginner",
        "نظام الجامعة",
        [
            EntitySpec(
                "طالب",
                "Student",
                "الطلاب",
                [
                    AttrSpec("الرقم الجامعي", "student_id", "رقماً جامعياً", "integer", True),
                    AttrSpec("الاسم", "name", "اسماً", "string", False, "و"),
                    AttrSpec("البريد الإلكتروني", "email", "بريداً إلكترونياً", "string", False, "و"),
                ],
            ),
            EntitySpec(
                "مقرر",
                "Course",
                "المقررات",
                [
                    AttrSpec("رقم المقرر", "course_id", "رقماً", "integer", True),
                    AttrSpec("اسم المقرر", "course_name", "اسماً", "string", False, "و"),
                ],
            ),
        ],
        [RelSpec("التسجيل في", "Enrolls", "M:N", 0, 1, "التسجيل في عدة", "ويضم كل مقرر عدة")],
    ),
    Scenario(
        "EDU_TEACH",
        "education",
        "intermediate",
        "نظام الكلية",
        [
            EntitySpec(
                "أستاذ",
                "Instructor",
                "الأساتذة",
                [
                    AttrSpec("الرقم الوظيفي", "instructor_id", "رقماً وظيفياً", "integer", True),
                    AttrSpec("الاسم", "name", "اسماً", "string", False, "و"),
                ],
            ),
            EntitySpec(
                "مقرر",
                "Course",
                "المقررات",
                [
                    AttrSpec("رمز المقرر", "course_code", "رمزاً", "string", True),
                    AttrSpec("عنوان المقرر", "title", "عنواناً", "string", False, "و"),
                ],
            ),
            EntitySpec(
                "قسم",
                "Department",
                "الأقسام",
                [
                    AttrSpec("رمز القسم", "dept_code", "رمزاً", "string", True),
                    AttrSpec("اسم القسم", "dept_name", "اسماً", "string", False, "و"),
                ],
            ),
        ],
        [
            RelSpec("يدرس", "Teaches", "1:N", 0, 1, "تدريس عدة", None),
            RelSpec("ينتمي إلى", "BelongsTo", "N:1", 0, 2, "الانتماء إلى", None),
        ],
    ),
    Scenario(
        "MED_APPT",
        "healthcare",
        "beginner",
        "نظام العيادة",
        [
            EntitySpec(
                "مريض",
                "Patient",
                "المرضى",
                [
                    AttrSpec("رقم الملف", "patient_id", "رقم ملف", "integer", True),
                    AttrSpec("الاسم", "name", "اسماً", "string", False, "و"),
                ],
            ),
            EntitySpec(
                "طبيب",
                "Doctor",
                "الأطباء",
                [
                    AttrSpec("رقم الطبيب", "doctor_id", "رقماً", "integer", True),
                    AttrSpec("التخصص", "specialty", "تخصصاً", "string", False, "و"),
                ],
            ),
        ],
        [RelSpec("يحجز موعداً مع", "BooksAppointment", "M:N", 0, 1, "حجز مواعيد مع عدة", "ويستقبل كل طبيب عدة")],
    ),
    Scenario(
        "MED_WARD",
        "healthcare",
        "intermediate",
        "نظام المستشفى",
        [
            EntitySpec(
                "مريض",
                "Patient",
                "المرضى",
                [
                    AttrSpec("رقم المريض", "patient_id", "رقماً", "integer", True),
                    AttrSpec("الاسم", "name", "اسماً", "string", False, "و"),
                    AttrSpec("تاريخ الميلاد", "birth_date", "تاريخ ميلاد", "date", False, "و"),
                ],
            ),
            EntitySpec(
                "جناح",
                "Ward",
                "الأجنحة",
                [
                    AttrSpec("رمز الجناح", "ward_code", "رمزاً", "string", True),
                    AttrSpec("اسم الجناح", "ward_name", "اسماً", "string", False, "و"),
                ],
            ),
            EntitySpec(
                "ممرض",
                "Nurse",
                "الممرضون",
                [
                    AttrSpec("رقم الممرض", "nurse_id", "رقماً", "integer", True),
                    AttrSpec("الاسم", "name", "اسماً", "string", False, "و"),
                ],
            ),
        ],
        [
            RelSpec("يُدخل إلى", "AdmittedTo", "N:1", 0, 1, "الإدخال إلى", None),
            RelSpec("يعمل في", "WorksIn", "N:1", 2, 1, "العمل في", None),
        ],
    ),
    Scenario(
        "ECOM_ORDER",
        "ecommerce",
        "beginner",
        "نظام المتجر الإلكتروني",
        [
            EntitySpec(
                "عميل",
                "Customer",
                "العملاء",
                [
                    AttrSpec("رقم العميل", "customer_id", "رقماً", "integer", True),
                    AttrSpec("الاسم", "name", "اسماً", "string", False, "و"),
                    AttrSpec("البريد", "email", "بريداً", "string", False, "و"),
                ],
            ),
            EntitySpec(
                "منتج",
                "Product",
                "المنتجات",
                [
                    AttrSpec("رمز المنتج", "product_id", "رمزاً", "string", True),
                    AttrSpec("اسم المنتج", "product_name", "اسماً", "string", False, "و"),
                    AttrSpec("السعر", "price", "سعراً", "decimal", False, "و"),
                ],
            ),
        ],
        [RelSpec("يطلب", "Orders", "M:N", 0, 1, "طلب عدة", "ويظهر كل منتج في طلبات عدة")],
    ),
    Scenario(
        "ECOM_CART",
        "ecommerce",
        "intermediate",
        "منصة التجارة",
        [
            EntitySpec(
                "بائع",
                "Seller",
                "البائعون",
                [
                    AttrSpec("رقم البائع", "seller_id", "رقماً", "integer", True),
                    AttrSpec("اسم المتجر", "store_name", "اسم متجر", "string", False, "و"),
                ],
            ),
            EntitySpec(
                "منتج",
                "Product",
                "المنتجات",
                [
                    AttrSpec("رمز المنتج", "sku", "رمزاً", "string", True),
                    AttrSpec("العنوان", "title", "عنواناً", "string", False, "و"),
                ],
            ),
            EntitySpec(
                "تصنيف",
                "Category",
                "التصنيفات",
                [
                    AttrSpec("رمز التصنيف", "category_id", "رمزاً", "string", True),
                    AttrSpec("اسم التصنيف", "category_name", "اسماً", "string", False, "و"),
                ],
            ),
        ],
        [
            RelSpec("يعرض", "Sells", "1:N", 0, 1, "عرض عدة", None),
            RelSpec("يصنَّف تحت", "CategorizedUnder", "N:1", 1, 2, "التصنيف تحت", None),
        ],
    ),
    Scenario(
        "HR_EMP",
        "hr",
        "beginner",
        "نظام الموارد البشرية",
        [
            EntitySpec(
                "موظف",
                "Employee",
                "الموظفون",
                [
                    AttrSpec("الرقم الوظيفي", "employee_id", "رقماً وظيفياً", "integer", True),
                    AttrSpec("الاسم", "name", "اسماً", "string", False, "و"),
                ],
            ),
            EntitySpec(
                "قسم",
                "Department",
                "الأقسام",
                [
                    AttrSpec("رمز القسم", "dept_id", "رمزاً", "string", True),
                    AttrSpec("اسم القسم", "dept_name", "اسماً", "string", False, "و"),
                ],
            ),
        ],
        [RelSpec("يعمل في", "WorksIn", "N:1", 0, 1, "العمل في", None)],
    ),
    Scenario(
        "HR_LEAVE",
        "hr",
        "advanced",
        "نظام شؤون الموظفين",
        [
            EntitySpec(
                "موظف",
                "Employee",
                "الموظفين",
                [
                    AttrSpec("رقم الموظف", "employee_id", "رقماً", "integer", True),
                    AttrSpec("الاسم", "name", "اسماً", "string", False, "و"),
                    AttrSpec("الراتب", "salary", "راتباً", "decimal", False, "و"),
                ],
            ),
            EntitySpec(
                "إجازة",
                "Leave",
                "الإجازات",
                [
                    AttrSpec("رقم الإجازة", "leave_id", "رقماً", "integer", True),
                    AttrSpec("نوع الإجازة", "leave_type", "نوعاً", "string", False, "و"),
                    AttrSpec("تاريخ البداية", "start_date", "تاريخ بداية", "date", False, "و"),
                ],
            ),
            EntitySpec(
                "مدير",
                "Manager",
                "المديرون",
                [
                    AttrSpec("رقم المدير", "manager_id", "رقماً", "integer", True),
                    AttrSpec("الاسم", "name", "اسماً", "string", False, "و"),
                ],
            ),
        ],
        [
            RelSpec("يتقدم بـ", "AppliesFor", "1:N", 0, 1, "تقديم عدة", None),
            RelSpec("يعتمد", "Approves", "1:N", 2, 1, "اعتماد عدة", None),
        ],
    ),
    Scenario(
        "BANK_ACC",
        "banking",
        "beginner",
        "نظام البنك",
        [
            EntitySpec(
                "عميل",
                "Customer",
                "العملاء",
                [
                    AttrSpec("رقم العميل", "customer_id", "رقماً", "integer", True),
                    AttrSpec("الاسم", "name", "اسماً", "string", False, "و"),
                ],
            ),
            EntitySpec(
                "حساب",
                "Account",
                "الحسابات",
                [
                    AttrSpec("رقم الحساب", "account_no", "رقماً", "string", True),
                    AttrSpec("نوع الحساب", "account_type", "نوعاً", "string", False, "و"),
                    AttrSpec("الرصيد", "balance", "رصيداً", "decimal", False, "و"),
                ],
            ),
        ],
        [RelSpec("يملك", "Owns", "1:N", 0, 1, "امتلاك عدة", None)],
    ),
    Scenario(
        "BANK_TX",
        "banking",
        "advanced",
        "نظام المدفوعات",
        [
            EntitySpec(
                "حساب",
                "Account",
                "الحسابات",
                [
                    AttrSpec("رقم الحساب", "account_no", "رقماً", "string", True),
                    AttrSpec("العملة", "currency", "عملة", "string", False, "و"),
                ],
            ),
            EntitySpec(
                "معاملة",
                "Transaction",
                "المعاملات",
                [
                    AttrSpec("رقم المعاملة", "tx_id", "رقماً", "string", True),
                    AttrSpec("المبلغ", "amount", "مبلغاً", "decimal", False, "و"),
                    AttrSpec("التاريخ", "tx_date", "تاريخاً", "date", False, "و"),
                ],
            ),
            EntitySpec(
                "فرع",
                "Branch",
                "الفروع",
                [
                    AttrSpec("رمز الفرع", "branch_code", "رمزاً", "string", True),
                    AttrSpec("اسم الفرع", "branch_name", "اسماً", "string", False, "و"),
                ],
            ),
        ],
        [
            RelSpec("يُنفَّذ على", "PostedOn", "N:1", 1, 0, "التنفيذ على", None),
            RelSpec("يتبع", "BelongsTo", "N:1", 0, 2, "التبعية لـ", None),
        ],
    ),
    Scenario(
        "INV_STOCK",
        "inventory",
        "beginner",
        "نظام المخزون",
        [
            EntitySpec(
                "صنف",
                "Item",
                "الأصناف",
                [
                    AttrSpec("رمز الصنف", "item_code", "رمزاً", "string", True),
                    AttrSpec("اسم الصنف", "item_name", "اسماً", "string", False, "و"),
                ],
            ),
            EntitySpec(
                "مستودع",
                "Warehouse",
                "المستودعات",
                [
                    AttrSpec("رمز المستودع", "warehouse_id", "رمزاً", "string", True),
                    AttrSpec("الموقع", "location", "موقعاً", "string", False, "و"),
                ],
            ),
        ],
        [RelSpec("يُخزَّن في", "StoredIn", "M:N", 0, 1, "التخزين في عدة", "ويحتوي كل مستودع على عدة")],
    ),
    Scenario(
        "INV_SUP",
        "inventory",
        "intermediate",
        "نظام التوريد",
        [
            EntitySpec(
                "مورد",
                "Supplier",
                "الموردون",
                [
                    AttrSpec("رقم المورد", "supplier_id", "رقماً", "integer", True),
                    AttrSpec("الاسم", "name", "اسماً", "string", False, "و"),
                ],
            ),
            EntitySpec(
                "صنف",
                "Item",
                "الأصناف",
                [
                    AttrSpec("رمز الصنف", "item_sku", "رمزاً", "string", True),
                    AttrSpec("الوصف", "description", "وصفاً", "string", False, "و"),
                ],
            ),
            EntitySpec(
                "أمر شراء",
                "PurchaseOrder",
                "أوامر الشراء",
                [
                    AttrSpec("رقم الأمر", "po_id", "رقماً", "integer", True),
                    AttrSpec("التاريخ", "po_date", "تاريخاً", "date", False, "و"),
                ],
            ),
        ],
        [
            RelSpec("يوفر", "Supplies", "M:N", 0, 1, "توفير عدة", "ويأتي كل صنف من عدة"),
            RelSpec("يصدر", "Issues", "1:N", 0, 2, "إصدار عدة", None),
        ],
    ),
    Scenario(
        "LIB_LOAN",
        "library",
        "beginner",
        "نظام المكتبة",
        [
            EntitySpec(
                "عضو",
                "Member",
                "الأعضاء",
                [
                    AttrSpec("رقم العضوية", "member_id", "رقم عضوية", "integer", True),
                    AttrSpec("الاسم", "name", "اسماً", "string", False, "و"),
                ],
            ),
            EntitySpec(
                "كتاب",
                "Book",
                "الكتب",
                [
                    AttrSpec("الرقم الدولي", "isbn", "رقماً دولياً", "string", True),
                    AttrSpec("العنوان", "title", "عنواناً", "string", False, "و"),
                ],
            ),
        ],
        [RelSpec("يستعير", "Borrows", "M:N", 0, 1, "استعارة عدة", None)],
    ),
    Scenario(
        "LIB_AUTH",
        "library",
        "intermediate",
        "فهرس المكتبة",
        [
            EntitySpec(
                "مؤلف",
                "Author",
                "المؤلفون",
                [
                    AttrSpec("رقم المؤلف", "author_id", "رقماً", "integer", True),
                    AttrSpec("الاسم", "name", "اسماً", "string", False, "و"),
                ],
            ),
            EntitySpec(
                "كتاب",
                "Book",
                "الكتب",
                [
                    AttrSpec("رمز الكتاب", "book_id", "رمزاً", "string", True),
                    AttrSpec("العنوان", "title", "عنواناً", "string", False, "و"),
                ],
            ),
            EntitySpec(
                "ناشر",
                "Publisher",
                "الناشرون",
                [
                    AttrSpec("رمز الناشر", "publisher_id", "رمزاً", "string", True),
                    AttrSpec("الاسم", "name", "اسماً", "string", False, "و"),
                ],
            ),
        ],
        [
            RelSpec("يؤلف", "Writes", "M:N", 0, 1, "تأليف عدة", "ويُؤلَّف كل كتاب بواسطة عدة"),
            RelSpec("ينشر", "Publishes", "1:N", 2, 1, "نشر عدة", None),
        ],
    ),
    Scenario(
        "GEN_USER",
        "general",
        "beginner",
        "النظام الإداري",
        [
            EntitySpec(
                "مستخدم",
                "User",
                "المستخدمون",
                [
                    AttrSpec("اسم المستخدم", "username", "اسم مستخدم", "string", True),
                    AttrSpec("البريد", "email", "بريداً", "string", False, "و"),
                ],
            ),
            EntitySpec(
                "دور",
                "Role",
                "الأدوار",
                [
                    AttrSpec("رمز الدور", "role_id", "رمزاً", "string", True),
                    AttrSpec("اسم الدور", "role_name", "اسماً", "string", False, "و"),
                ],
            ),
        ],
        [RelSpec("يُمنح", "Assigned", "M:N", 0, 1, "منح عدة", "ويُسند كل دور إلى عدة")],
    ),
    Scenario(
        "GEN_TICKET",
        "general",
        "advanced",
        "نظام التذاكر",
        [
            EntitySpec(
                "مستخدم",
                "User",
                "المستخدمين",
                [
                    AttrSpec("رقم المستخدم", "user_id", "رقماً", "integer", True),
                    AttrSpec("الاسم", "name", "اسماً", "string", False, "و"),
                ],
            ),
            EntitySpec(
                "تذكرة",
                "Ticket",
                "التذاكر",
                [
                    AttrSpec("رقم التذكرة", "ticket_id", "رقماً", "integer", True),
                    AttrSpec("العنوان", "title", "عنواناً", "string", False, "و"),
                    AttrSpec("الحالة", "status", "حالة", "string", False, "و"),
                ],
            ),
            EntitySpec(
                "قسم",
                "Department",
                "الأقسام",
                [
                    AttrSpec("رمز القسم", "dept_id", "رمزاً", "string", True),
                    AttrSpec("الاسم", "name", "اسماً", "string", False, "و"),
                ],
            ),
        ],
        [
            RelSpec("يفتح", "Opens", "1:N", 0, 1, "فتح عدة", None),
            RelSpec("تُحوَّل إلى", "AssignedTo", "N:1", 1, 2, "التحويل إلى", None),
        ],
    ),
    # Underspecified: no PK invention
    Scenario(
        "GEN_SPARSE",
        "general",
        "beginner",
        "النظام",
        [
            EntitySpec(
                "عميل",
                "Customer",
                "العملاء",
                [
                    AttrSpec("الاسم", "name", "الاسم", "string", False),
                    AttrSpec("رقم الهاتف", "phone", "رقم الهاتف", "string", False, "و"),
                ],
            ),
        ],
        [],
        underspecified=True,
    ),
    Scenario(
        "HR_SPARSE",
        "hr",
        "beginner",
        "نظام الموظفين",
        [
            EntitySpec(
                "موظف",
                "Employee",
                "الموظفين",
                [
                    AttrSpec("الاسم", "name", "الاسم", "string", False),
                    AttrSpec("المسمى الوظيفي", "job_title", "المسمى الوظيفي", "string", False, "و"),
                ],
            ),
        ],
        [],
        underspecified=True,
    ),
]


OPENERS = [
    "يجب أن يدير {system} بيانات {plural0}",
    "يتيح {system} إدارة {plural0}",
    "يحتاج {system} إلى حفظ بيانات {plural0}",
    "يهدف {system} إلى تنظيم معلومات {plural0}",
]

ATTR_INTROS = [
    "بحيث يمتلك كل {ent} ",
    "حيث يكون لكل {ent} ",
    "على أن يتضمن كل {ent} ",
]

REL_INTROS_MN = [
    "كما يمكن لـ{ent_src} {phrase} {plural_tgt}",
    "ويستطيع كل {ent_src} {phrase} {plural_tgt}",
]

REL_INTROS_1N = [
    "ويمكن لكل {ent_src} {phrase} {plural_tgt}",
    "ويرتبط كل {ent_src} عبر {phrase} {plural_tgt}",
]

REL_INTROS_N1 = [
    "ويرتبط كل {ent_src} بـ{phrase} {ent_tgt} واحد",
    "وينتمي كل {ent_src} من خلال {phrase} إلى {ent_tgt}",
]


def _attr_phrase(attrs: list[AttrSpec]) -> tuple[str, list[tuple[AttrSpec, int, int]]]:
    """Build attribute mention string and local offsets within the returned string."""
    chunks: list[str] = []
    spans: list[tuple[AttrSpec, int, int]] = []
    pos = 0
    for i, a in enumerate(attrs):
        prefix = a.connector if i > 0 else ""
        if prefix:
            chunks.append(prefix)
            pos += len(prefix)
        start = pos
        chunks.append(a.mention)
        pos += len(a.mention)
        spans.append((a, start, pos))
    return "".join(chunks), spans


def build_sample(scenario: Scenario, sample_idx: int, rng: random.Random) -> dict[str, Any]:
    tb = TextBuilder()
    entity_ev: list[tuple[int, int, str]] = []
    attr_records: list[dict[str, Any]] = []
    rel_records: list[dict[str, Any]] = []

    e0 = scenario.entities[0]
    opener = rng.choice(OPENERS).format(system=scenario.system_ar, plural0=e0.plural)
    # Mark plural evidence inside opener
    # Find plural offset within opener after we add it
    start, end = tb.add(opener)
    # evidence for first entity: its plural substring
    p_start = opener.find(e0.plural)
    if p_start < 0:
        raise RuntimeError(f"plural not in opener: {e0.plural}")
    entity_ev.append((start + p_start, start + p_start + len(e0.plural), e0.plural))

    # Mention other entity plurals early for multi-entity scenarios
    if len(scenario.entities) > 1 and not scenario.underspecified:
        tb.add(" و")
        for i, ent in enumerate(scenario.entities[1:], start=1):
            if i > 1:
                tb.add(" و")
            s, e = tb.add(ent.plural)
            entity_ev.append((s, e, ent.plural))
        tb.add(".")
    else:
        tb.add(".")

    # Attributes per entity
    for ei, ent in enumerate(scenario.entities):
        if scenario.underspecified:
            intro = f" وتشمل {rng.choice(['', ''])}".rstrip()
            # simpler: "وتشمل الاسم ورقم الهاتف."
            tb.add(" وتشمل ")
            phrase, local_spans = _attr_phrase(ent.attributes)
            base, _ = tb.add(phrase)
            tb.add(".")
            for a, ls, le in local_spans:
                attr_records.append(
                    {
                        "entity_idx": ei,
                        "attr": a,
                        "span": (base + ls, base + le, a.mention),
                        "pk_inferred": False,
                    }
                )
            continue

        intro_t = rng.choice(ATTR_INTROS).format(ent=ent.name_ar)
        tb.add(" ")
        tb.add(intro_t)
        phrase, local_spans = _attr_phrase(ent.attributes)
        base, _ = tb.add(phrase)
        tb.add(".")
        for a, ls, le in local_spans:
            attr_records.append(
                {
                    "entity_idx": ei,
                    "attr": a,
                    "span": (base + ls, base + le, a.mention),
                    "pk_inferred": a.is_pk,
                }
            )

    # Relationships
    for rel in scenario.relationships:
        src = scenario.entities[rel.src_idx]
        tgt = scenario.entities[rel.tgt_idx]
        tb.add(" ")
        if rel.cardinality == "M:N":
            tmpl = rng.choice(REL_INTROS_MN)
            sentence = tmpl.format(
                ent_src=src.name_ar,
                phrase=rel.phrase,
                plural_tgt=tgt.plural.replace("ال", "", 1) if tgt.plural.startswith("ال") else tgt.plural,
            )
            # normalize: phrase already includes "عدة" style — keep simple
            sentence = f"كما يمكن لكل {src.name_ar} {rel.phrase} {tgt.plural}."
            if rel.reverse_phrase:
                sentence = (
                    f"كما يمكن لكل {src.name_ar} {rel.phrase} {tgt.plural}، "
                    f"{rel.reverse_phrase} {src.plural}."
                )
        elif rel.cardinality == "1:N":
            sentence = f"ويمكن لكل {src.name_ar} {rel.phrase} {tgt.plural}."
        else:  # N:1
            sentence = f"ويرتبط كل {src.name_ar} بـ{tgt.name_ar} واحد عبر {rel.name_ar}."

        s0, _ = tb.add(sentence)
        # evidence on relationship name_ar if present else phrase fragment
        key = rel.name_ar if rel.name_ar in sentence else rel.phrase.split()[0]
        k = sentence.find(key)
        if k < 0:
            k = 0
            key = sentence[: min(8, len(sentence))]
        rel_records.append(
            {
                "rel": rel,
                "span": (s0 + k, s0 + k + len(key), key),
            }
        )

    text = tb.text()

    # Build JSON structure
    entities_out = []
    for i, ent in enumerate(scenario.entities):
        s, e, src = entity_ev[i]
        entities_out.append(
            {
                "entity_id": f"E{i+1:03d}",
                "name_ar": ent.name_ar,
                "name_en": ent.name_en,
                "entity_type": "strong",
                "owner_entity_id": None,
                "certainty": "EXPLICIT",
                "notes": None,
                "evidence": evidence(src, s, e),
            }
        )

    entity_attributes = []
    aid = 1
    attr_id_map: dict[tuple[int, str], str] = {}
    for ei, ent in enumerate(scenario.entities):
        items = []
        for rec in [r for r in attr_records if r["entity_idx"] == ei]:
            a: AttrSpec = rec["attr"]
            s, e, src = rec["span"]
            aid_str = f"A{aid:03d}"
            aid += 1
            attr_id_map[(ei, a.name_en)] = aid_str
            key_type = "PK" if a.is_pk and not scenario.underspecified else "none"
            items.append(
                {
                    "attribute_id": aid_str,
                    "name_ar": a.name_ar,
                    "name_en": a.name_en,
                    "data_type": a.data_type,
                    "data_type_certainty": "INFERRED",
                    "key_type": key_type,
                    "is_candidate_key": bool(a.is_pk and not scenario.underspecified),
                    "is_unique": bool(a.is_pk and not scenario.underspecified),
                    "nullable": False if a.is_pk and not scenario.underspecified else None,
                    "nullable_certainty": (
                        "INFERRED" if a.is_pk and not scenario.underspecified else "NOT_SPECIFIED"
                    ),
                    "is_composite": False,
                    "is_multivalued": False,
                    "is_derived": False,
                    "components": [],
                    "derived_from": None,
                    "references": None,
                    "certainty": "EXPLICIT",
                    "notes": (
                        "PK inferred via identifier_phrase_as_pk"
                        if a.is_pk and not scenario.underspecified
                        else None
                    ),
                    "evidence": evidence(
                        src,
                        s,
                        e,
                        method="explicit",
                        rule="identifier_phrase_as_pk" if a.is_pk and not scenario.underspecified else None,
                    ),
                }
            )
        entity_attributes.append({"entity_id": f"E{ei+1:03d}", "attributes": items})

    relationships_out = []
    for ri, rec in enumerate(rel_records):
        rel: RelSpec = rec["rel"]
        s, e, src = rec["span"]
        card_cert = "EXPLICIT" if rel.cardinality in ("1:N", "N:1") or rel.reverse_phrase else "AMBIGUOUS"
        relationships_out.append(
            {
                "relationship_id": f"R{ri+1:03d}",
                "source_entity_id": f"E{rel.src_idx+1:03d}",
                "target_entity_id": f"E{rel.tgt_idx+1:03d}",
                "name_ar": rel.name_ar,
                "name_en": rel.name_en,
                "cardinality": rel.cardinality,
                "cardinality_certainty": card_cert,
                "participation": {
                    f"E{rel.src_idx+1:03d}": "optional",
                    f"E{rel.tgt_idx+1:03d}": "optional",
                },
                "is_identifying": False,
                "certainty": "EXPLICIT",
                "notes": None,
                "evidence": evidence(src, s, e),
            }
        )

    # Stage 4 Logical ERD
    erd_entities = []
    for ei, ent in enumerate(scenario.entities):
        attrs = []
        for a in ent.attributes:
            aid_str = attr_id_map.get((ei, a.name_en))
            key = "PK" if a.is_pk and not scenario.underspecified else "none"
            attrs.append(
                {
                    "name": a.name_en,
                    "data_type": a.data_type,
                    "key": key,
                    "nullable": False if key == "PK" else None,
                    "source_attribute_id": aid_str,
                    "references": None,
                }
            )
        erd_entities.append(
            {
                "name": ent.name_en,
                "source_entity_id": f"E{ei+1:03d}",
                "is_junction": False,
                "attributes": attrs,
            }
        )

    erd_rels = []
    notes = None
    for ri, rec in enumerate(rel_records):
        rel = rec["rel"]
        if rel.cardinality == "M:N":
            src_e = scenario.entities[rel.src_idx]
            tgt_e = scenario.entities[rel.tgt_idx]
            src_pk = next(a for a in src_e.attributes if a.is_pk)
            tgt_pk = next(a for a in tgt_e.attributes if a.is_pk)
            jname = f"{src_e.name_en}{tgt_e.name_en}Link"
            erd_entities.append(
                {
                    "name": jname,
                    "source_entity_id": None,
                    "is_junction": True,
                    "attributes": [
                        {
                            "name": src_pk.name_en,
                            "data_type": src_pk.data_type,
                            "key": "PK_FK",
                            "nullable": False,
                            "source_attribute_id": None,
                            "references": {
                                "entity": src_e.name_en,
                                "attribute": src_pk.name_en,
                            },
                        },
                        {
                            "name": tgt_pk.name_en,
                            "data_type": tgt_pk.data_type,
                            "key": "PK_FK",
                            "nullable": False,
                            "source_attribute_id": None,
                            "references": {
                                "entity": tgt_e.name_en,
                                "attribute": tgt_pk.name_en,
                            },
                        },
                    ],
                }
            )
            erd_rels.append(
                {
                    "from": src_e.name_en,
                    "to": jname,
                    "cardinality": "1:N",
                    "source_relationship_id": f"R{ri+1:03d}",
                    "name": rel.name_en,
                }
            )
            erd_rels.append(
                {
                    "from": tgt_e.name_en,
                    "to": jname,
                    "cardinality": "1:N",
                    "source_relationship_id": f"R{ri+1:03d}",
                    "name": rel.name_en,
                }
            )
            notes = "M:N resolved via junction entity for Logical ERD"
        elif rel.cardinality == "1:N":
            erd_rels.append(
                {
                    "from": scenario.entities[rel.src_idx].name_en,
                    "to": scenario.entities[rel.tgt_idx].name_en,
                    "cardinality": "1:N",
                    "source_relationship_id": f"R{ri+1:03d}",
                    "name": rel.name_en,
                }
            )
        else:  # N:1 stored as 1:N reversed for ERD clarity
            erd_rels.append(
                {
                    "from": scenario.entities[rel.tgt_idx].name_en,
                    "to": scenario.entities[rel.src_idx].name_en,
                    "cardinality": "1:N",
                    "source_relationship_id": f"R{ri+1:03d}",
                    "name": rel.name_en,
                }
            )

    sample_id = f"AR2ERD_{sample_idx:06d}"
    return {
        "schema_version": "1.0",
        "sample_id": sample_id,
        "scenario_id": f"{scenario.scenario_id}_{sample_idx:04d}",
        "metadata": {
            "domain": scenario.domain,
            "language": "ar",
            "complexity": scenario.complexity,
            "source_type": "hybrid",
            "erd_level": "logical",
        },
        "input": {"requirement_text": text},
        "outputs": {
            "stage_1_entities": {"entities": entities_out},
            "stage_2_attributes": {"entity_attributes": entity_attributes},
            "stage_3_relationships": {"relationships": relationships_out},
            "stage_4_erd": {
                "erd_level": "logical",
                "entities": erd_entities,
                "relationships": erd_rels,
                "notes": notes,
            },
        },
        "provenance": {
            "generation_method": "hybrid",
            "template_id": scenario.scenario_id,
            "annotator_id": "generator_v1",
            "reviewer_id": None,
            "review_status": "pending",
            "guidelines_version": "0.1-draft",
        },
        "validation": {
            "structural_valid": True,
            "semantic_valid": None,
            "human_reviewed": False,
            "notes": "template-generated pilot sample",
        },
    }


def load_handcrafted() -> list[dict[str, Any]]:
    rows = []
    for p in sorted(EXAMPLES_DIR.glob("sample_AR2ERD_*.json")):
        rows.append(json.loads(p.read_text(encoding="utf-8")))
    return rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=1000, help="Total samples including handcrafted")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out-dir", type=Path, default=OUT_DIR)
    args = parser.parse_args()

    rng = random.Random(args.seed)
    args.out_dir.mkdir(parents=True, exist_ok=True)

    handcrafted = load_handcrafted()
    # Keep original sample_ids for first handcrafted ones
    samples: list[dict[str, Any]] = []
    for h in handcrafted:
        samples.append(h)

    start_idx = len(samples) + 1
    needed = max(0, args.count - len(samples))

    bases = SCENARIOS
    for i in range(needed):
        scenario = deepcopy(bases[i % len(bases)])
        # light complexity jitter for variety while keeping scenario id family
        if scenario.complexity == "beginner" and i % 7 == 0 and not scenario.underspecified:
            scenario.complexity = "intermediate"
        sample = build_sample(scenario, start_idx + i, rng)
        samples.append(sample)

    # Write individual files (optional subset) + jsonl
    jsonl_path = ROOT / "data" / "processed" / "master_dataset.jsonl"
    jsonl_path.parent.mkdir(parents=True, exist_ok=True)
    with jsonl_path.open("w", encoding="utf-8") as f:
        for s in samples:
            f.write(json.dumps(s, ensure_ascii=False) + "\n")

    # Also dump annotated copies for first N for inspection
    preview_n = min(20, len(samples))
    for s in samples[:preview_n]:
        path = args.out_dir / f"{s['sample_id']}.json"
        path.write_text(json.dumps(s, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Generated {len(samples)} samples -> {jsonl_path}")
    print(f"Handcrafted: {len(handcrafted)} | Synthetic: {needed}")
    print(f"Preview JSONs: {preview_n} in {args.out_dir}")


if __name__ == "__main__":
    main()
