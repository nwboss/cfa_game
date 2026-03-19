import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.api import api_router
from app.core.config import settings
from app.database import Base, engine
from app.models import Concept, Question

app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


def seed_demo_data() -> None:
    session = None
    try:
        from app.database import SessionLocal

        session = SessionLocal()
        concept_specs = [
            (
                "Inventory Valuation Basics",
                "FSA",
                "Compare inventory accounting methods and their statement impact.",
            ),
            (
                "Valuation Multiples",
                "Equity",
                "Understand how valuation ratios reflect market expectations.",
            ),
            (
                "Code And Standards",
                "Ethics",
                "Apply the CFA Code and Standards in ambiguous scenarios.",
            ),
            (
                "Option Payoff Basics",
                "Derivatives",
                "Identify directional exposure and payoff asymmetry.",
            ),
        ]
        concept_map: dict[str, int] = {}
        for name, subject, summary in concept_specs:
            concept = session.query(Concept).filter(Concept.name == name).first()
            if not concept:
                concept = Concept(name=name, subject=subject, summary=summary)
                session.add(concept)
                session.flush()
            concept_map[subject] = concept.id

        questions = [
            Question(
                subject="FSA",
                difficulty="Easy",
                content="A company using FIFO during rising prices will usually report what inventory effect?",
                options={
                    "A": "Higher ending inventory",
                    "B": "Lower gross profit",
                    "C": "Higher cost of sales than LIFO",
                },
                answer="A",
                concept_id=concept_map["FSA"],
            ),
            Question(
                subject="FSA",
                difficulty="Medium",
                content=(
                    "Under rising prices, which inventory method usually results in a "
                    "higher ending inventory value?"
                ),
                options={
                    "A": "LIFO",
                    "B": "FIFO",
                    "C": "Weighted Average Cost",
                },
                answer="B",
                concept_id=concept_map["FSA"],
            ),
            Question(
                subject="Equity",
                difficulty="Easy",
                content="A lower P/E multiple most often suggests what, all else equal?",
                options={
                    "A": "Higher expected growth",
                    "B": "Lower valuation relative to earnings",
                    "C": "Guaranteed outperformance",
                },
                answer="B",
                concept_id=concept_map["Equity"],
            ),
            Question(
                subject="Equity",
                difficulty="Medium",
                content="Which valuation metric is generally most useful when earnings are temporarily depressed but revenue remains stable?",
                options={
                    "A": "Price-to-sales",
                    "B": "Price-to-book",
                    "C": "Dividend yield",
                },
                answer="A",
                concept_id=concept_map["Equity"],
            ),
            Question(
                subject="Ethics",
                difficulty="Easy",
                content="According to CFA Standards, members must place which interest first?",
                options={
                    "A": "Their employer's personal preferences",
                    "B": "Client interests",
                    "C": "Social media reputation",
                },
                answer="B",
                concept_id=concept_map["Ethics"],
            ),
            Question(
                subject="Ethics",
                difficulty="Medium",
                content="An analyst receives material nonpublic information. The most appropriate action is to:",
                options={
                    "A": "Trade quickly before the market notices",
                    "B": "Share it with top clients only",
                    "C": "Refrain from acting or causing others to act",
                },
                answer="C",
                concept_id=concept_map["Ethics"],
            ),
            Question(
                subject="Derivatives",
                difficulty="Easy",
                content="The buyer of a call option benefits most when the underlying asset price:",
                options={
                    "A": "Falls sharply",
                    "B": "Rises above the strike price",
                    "C": "Stays unchanged forever",
                },
                answer="B",
                concept_id=concept_map["Derivatives"],
            ),
            Question(
                subject="Derivatives",
                difficulty="Medium",
                content="A long forward contract on an asset generally gains value when the asset price at expiration is:",
                options={
                    "A": "Above the forward price",
                    "B": "Exactly zero",
                    "C": "Below the forward price",
                },
                answer="A",
                concept_id=concept_map["Derivatives"],
            ),
        ]
        for question in questions:
            existing = session.query(Question).filter(Question.content == question.content).first()
            if not existing:
                session.add(question)
        parsed_bank_path = Path("docs/parsed/cfa_question_bank.json")
        if parsed_bank_path.exists():
            parsed_questions = json.loads(parsed_bank_path.read_text(encoding="utf-8"))
            concept_cache = concept_map.copy()
            for item in parsed_questions:
                concept_name = item.get("concept") or f"{item['subject']} Imported Bank"
                concept_id = concept_cache.get(concept_name)
                if not concept_id:
                    concept = (
                        session.query(Concept).filter(Concept.name == concept_name).first()
                    )
                    if not concept:
                        concept = Concept(
                            name=concept_name,
                            subject=item["subject"],
                            summary="Imported from local CFA PDF bank.",
                        )
                        session.add(concept)
                        session.flush()
                    concept_id = concept.id
                    concept_cache[concept_name] = concept_id

                existing = (
                    session.query(Question)
                    .filter(
                        Question.subject == item["subject"],
                        Question.content == item["content"],
                    )
                    .first()
                )
                if existing:
                    continue

                session.add(
                    Question(
                        subject=item["subject"],
                        difficulty=item.get("difficulty", "Medium"),
                        content=item["content"],
                        options=item["options"],
                        answer=item["answer"],
                        concept_id=concept_id,
                    )
                )

        session.commit()
    finally:
        if session:
            session.close()


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)
    seed_demo_data()


@app.get("/health", tags=["health"])
def healthcheck():
    return {"status": "ok"}


app.include_router(api_router, prefix=settings.api_v1_prefix)
